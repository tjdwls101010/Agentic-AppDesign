#!/usr/bin/env python3
"""Apple Human Interface Guidelines(HIG) 영어판 전문을 로컬 markdown과 그림으로 받고, 다시 실행하면 바뀐 것만 갱신한다.

HTML 대신 페이지가 그려지는 원본 JSON을 변환한다. HTML 추출은 메모 상자와 선택되지 않은 탭의 내용을 잃는다.
받은 사본의 저작권은 Apple에 있으므로 공개 레포에 올리지 않는다.
"""

import argparse
import collections
import concurrent.futures
import datetime
import hashlib
import json
import os
import pathlib
import posixpath
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = "https://developer.apple.com"
ROOT = "/design/human-interface-guidelines"
INDEX = "/tutorials/data/index/design--human-interface-guidelines"
MANIFEST = "_manifest.json"
STAGING = ".hig_sync-"
WORKERS = 8
ATTEMPTS = 3
MAX_REMOVED = 0.2
VERDICTS = {"checkmark": "**✅ Correct**", "crossout": "**❌ Incorrect**"}
END_OF_TABS = "**[End of tabs]**"


class Refused(Exception):
    """기존 사본을 건드리지 않고 멈춰야 하는 이유."""


# ---- 원본 받기


def open_url(url, etag=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if etag:
        headers["If-None-Match"] = etag
    return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=":/@~%?&=+,()"), headers=headers), timeout=60)


def with_retries(action):
    for attempt in range(ATTEMPTS):
        try:
            return action()
        except (OSError, ValueError):
            if attempt == ATTEMPTS - 1:
                raise
            time.sleep(0.3 * (attempt + 1))


def fetch_json(url):
    def action():
        with open_url(url) as response:
            return json.load(response)

    try:
        return with_retries(action)
    except (OSError, ValueError) as error:
        raise Refused(f"{url}을 읽지 못했습니다: {error}") from error


def fetch_image(url, staged, current):
    """원격이 current(지금 파일의 기록)와 다를 때만 staged에 받는다. (기록, 새로 받았는지)를 준다."""

    def action():
        try:
            with open_url(url, current and current["etag"]) as response:
                data, etag = response.read(), response.headers["ETag"]
        except urllib.error.HTTPError as error:
            if error.code == 304 and current:
                return current, False
            raise
        record = {"url": url, "etag": etag, "sha256": digest(data)}
        if current and record["sha256"] == current["sha256"]:
            return record, False
        staged.write_bytes(data)
        return record, True

    return with_retries(action)


def digest(data):
    return hashlib.sha256(data).hexdigest()


# ---- 목차


class Layout:
    """목차 JSON이 정하는 페이지 계층과, 페이지마다의 파일 위치."""

    def __init__(self, index):
        try:
            tree = index["interfaceLanguages"]["swift"][0]
            usable = tree["path"].lower() == ROOT and tree["children"]
        except (KeyError, IndexError, TypeError, AttributeError):
            usable = False
        if not usable:
            raise Refused("목차의 구조가 예상과 다르거나 비어 있습니다.")
        self.files = {ROOT: "index.md"}
        self.entries = []
        self._walk(tree["children"], "", 0)
        self.by_slug = {path.rsplit("/", 1)[1]: path for path in self.files}
        if len({f.lower() for f in self.files.values()}) != len(self.files):
            raise Refused("목차에서 서로 다른 페이지가 같은 파일 이름을 씁니다.")

    def _walk(self, nodes, folder, depth):
        for node in nodes:
            path = str(node.get("path", "")).lower()
            slug = path.rsplit("/", 1)[-1]
            if path != f"{ROOT}/{slug}" or not re.fullmatch(r"[\w-]+", slug) or (slug in ("index", "assets") and not folder):
                raise Refused(f"목차에 예상하지 못한 항목이 있습니다: {node.get('title')} {path}")
            children = node.get("children")
            self.files.setdefault(path, f"{folder}{slug}/index.md" if children else f"{folder}{slug}.md")
            self.entries.append((depth, path))
            self._walk(children or [], f"{folder}{slug}/", depth + 1)

    def resolve(self, url):
        """HIG 페이지를 가리키는 URL이면 (경로, 앵커)를, 아니면 None을 준다. Apple 본문에는 절대 URL과 분류가 낀 옛 경로도 섞여 있다."""
        parts = urllib.parse.urlsplit(url)
        path = parts.path.lower().rstrip("/")
        if parts.netloc.lower() not in ("", "developer.apple.com") or not (path + "/").startswith(ROOT + "/"):
            return None
        return (path if path in self.files else self.by_slug.get(path.rsplit("/", 1)[1])), parts.fragment


# ---- 변환


def walk(node):
    if isinstance(node, dict):
        yield node
        for key, value in node.items():
            # overridingTitle과 같은 글이 한 번 더 들어 있는 칸이다.
            if key != "overridingTitleInlineContent":
                yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def slugs(titles):
    """GitHub가 제목에 붙이는 앵커. 같은 제목은 -1, -2가 붙는다."""
    seen = collections.Counter()
    for title in titles:
        slug = re.sub(r"[^\w\- ]", "", one_line(title).lower()).replace(" ", "-")
        yield f"{slug}-{seen[slug]}" if seen[slug] else slug
        seen[slug] += 1


def escape(text):
    return re.sub(r"([\\*`<\[\]])", r"\\\1", re.sub(r"\s+", " ", text))


def verdict_name(node):
    name = node["identifier"].split(".")[0]
    return name if node["type"] == "image" and name in VERDICTS else None


def lone_verdict(block):
    """문단에 판정 표시 하나만 있으면 그 노드."""
    if block["type"] != "paragraph":
        return None
    inline = [n for n in block["inlineContent"] if n["type"] != "text" or n["text"].strip()]
    return inline[0] if len(inline) == 1 and inline[0]["type"] == "image" and verdict_name(inline[0]) else None


def media_of(block):
    """그림·영상 블록이면 그 안의 노드들. 판정 표시는 그림으로 치지 않는다."""
    inline = [block] if block["type"] in ("image", "video") else block["inlineContent"] if block["type"] == "paragraph" else []
    return [n for n in inline if n["type"] in ("image", "video") and not verdict_name(n)]


def variant_url(reference):
    variants = reference["variants"]
    light = [v for v in variants if "dark" not in v["traits"]] or variants
    return max(light, key=lambda v: v["traits"])["url"]


class Site:
    """받은 페이지 전체를 markdown으로 바꾼다."""

    def __init__(self, layout, docs):
        self.layout = layout
        self.docs = docs
        self.warnings = []
        self.images = {}
        self.anchors = {}
        for path, doc in docs.items():
            headings = [n for n in walk(doc["primaryContentSections"]) if n.get("type") == "heading"]
            names = list(slugs([doc["metadata"]["title"]] + [n["text"] for n in headings]))[1:]
            self.anchors[path] = {}
            for heading, name in zip(headings, names):
                self.anchors[path].setdefault(heading["anchor"].lower(), name)

    def render(self, remote=frozenset()):
        """파일 위치 → markdown. remote에 든 그림은 받지 못한 것이라 Apple URL로 연결한다."""
        self.warnings, self.images = [], {}
        rendered = {}
        for path, file in self.layout.files.items():
            try:
                rendered[file] = Page(self, path, remote).render()
            except (KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
                raise Refused(f"{path}를 변환하지 못했습니다: {type(error).__name__} {error}") from error
        return rendered


class Page:
    def __init__(self, site, path, remote):
        self.site, self.path, self.remote = site, path, remote
        self.doc = site.docs[path]
        self.references = self.doc["references"]
        self.folder = posixpath.dirname(site.layout.files[path])

    def render(self):
        title = self.doc["metadata"]["title"]
        custom = self.doc["metadata"].get("customMetadata", {})
        head = [f"title: {json.dumps(title, ensure_ascii=False)}", f"url: {SITE}{self.path}"]
        if self.platforms():
            head.append(f"platforms: [{self.platforms()}]")
        if custom.get("alert-date"):
            head.append(f"updated: {custom['alert-date']}")
        if custom.get("alert-text"):
            head.append(f"update_note: {json.dumps(custom['alert-text'], ensure_ascii=False)}")
        blocks = ["\n".join(["---", *head, "---"]), f"# {escape(title)}", self.summary()]
        for section in self.doc["primaryContentSections"]:
            blocks += self.blocks(section["content"])
        if self.path == ROOT:
            blocks += ["## All pages", self.contents()]
        return "\n\n".join(b for b in blocks if b) + "\n"

    def platforms(self):
        return self.doc["metadata"].get("customMetadata", {}).get("supported-platforms", "").replace(",", ", ")

    def summary(self):
        return self.inline(self.doc.get("abstract", [])).strip()

    def contents(self):
        lines = []
        for depth, path in self.site.layout.entries:
            page = Page(self.site, path, self.remote)
            line = f"{'  ' * depth}- [{escape(page.doc['metadata']['title'])}]({self.site.layout.files[path]})"
            lines.append(line + (f" — {page.summary()}" if page.summary() else "") + (f" ({page.platforms()})" if page.platforms() else ""))
        return "\n".join(lines)

    def blocks(self, nodes):
        out, media_at, after_tabs = [], None, False
        for node in nodes:
            verdict = lone_verdict(node)
            if verdict and media_at is not None:
                # 원본은 그림 뒤에 판정이 온다. 그대로 펴면 ❌가 다음의 올바른 예 앞에 붙어 거꾸로 읽힌다.
                out.insert(media_at, self.media(verdict))
                media_at = None
                continue
            block = self.block(node)
            if block and after_tabs and node["type"] != "heading":
                out.append(END_OF_TABS)
            if block:
                after_tabs = node["type"] == "tabNavigator"
            media_at = len(out) if media_of(node) else None
            out += block
        return out

    def block(self, node):
        kind = node["type"]
        if kind in ("paragraph", "small"):
            text = self.inline(node["inlineContent"]).strip()
            return [text] if text else []
        if kind in ("image", "video"):
            return [self.media(node)]
        if kind == "heading":
            return [f"{'#' * node['level']} {escape(node['text'])}"]
        if kind == "aside":
            body = "\n\n".join([f"**{escape(node['name'])}**", *self.blocks(node["content"])])
            return ["\n".join(f"> {line}".rstrip() for line in body.split("\n"))]
        if kind == "unorderedList":
            return ["\n".join(re.sub(r"\n(?=[^\n])", "\n  ", "- " + "\n\n".join(self.blocks(item["content"]))) for item in node["items"])]
        if kind == "links":
            return ["\n".join(self.link_item(self.references[i]) for i in node["items"])]
        if kind == "row":
            return [block for column in node["columns"] for block in self.column(column)]
        if kind == "tabNavigator":
            return [block for tab in node["tabs"] for block in self.tab(tab)]
        if kind == "table":
            return [self.table(node)]
        raise ValueError(f"처음 보는 블록 종류 {kind!r}")

    def column(self, column):
        """그림으로 시작하는 열은 제목을 앞으로 옮긴다. 그대로 두면 그림이 앞 열의 제목 아래에 들어간다."""
        blocks = self.blocks(column["content"])
        at = next((i for i, b in enumerate(blocks) if re.match(r"#{2,6} ", b)), 0)
        if at and all(b.startswith(("![", "[Video: ")) for b in blocks[:at]):
            blocks.insert(0, blocks.pop(at))
        return blocks

    def tab(self, tab):
        content = tab["content"]
        titled = content and content[0]["type"] == "heading" and content[0]["text"].strip() == tab["title"].strip()
        return ([] if titled else [f"**[Tab: {escape(tab['title'])}]**"]) + self.blocks(content)

    def table(self, node):
        rows = [[re.sub(r"\n+", " <br> ", "\n\n".join(self.blocks(cell))).replace("|", "\\|") for cell in row] for row in node["rows"]]
        for key, span in node.get("extendedData", {}).items():
            r, c = map(int, key.split("_"))
            # 병합된 칸은 값을 반복해 한 행만 읽어도 뜻이 통하게 한다. 가려진 칸의 span은 0이다.
            for row in rows[r : r + span["rowspan"]]:
                row[c : c + span["colspan"]] = [rows[r][c]] * span["colspan"]
        lines = [f"| {' | '.join(row)} |" for row in rows]
        return "\n".join([lines[0], "|" + " --- |" * len(rows[0]), *lines[1:]])

    def inline(self, nodes):
        out = ""
        for node in nodes:
            kind = node["type"]
            if kind == "text":
                out += escape(node["text"])
            elif kind == "codeVoice":
                out += f"`{node['code']}`"
            elif kind in ("strong", "emphasis", "small"):
                text = self.inline(node["inlineContent"])
                mark = {"strong": "**", "emphasis": "*", "small": ""}[kind]
                # 강조 기호 안쪽에 공백이 닿으면 markdown이 강조로 읽지 않는다.
                out += re.sub(r"^(\s*)(.*?)(\s*)$", lambda m: f"{m[1]}{mark}{m[2]}{mark}{m[3]}", text, flags=re.S) if text.strip() else text
            elif kind == "reference":
                target = self.references[node["identifier"]]
                out += f"[{escape(node.get('overridingTitle') or target['title'])}]({self.url(target['url'])})"
            elif kind in ("image", "video"):
                out += self.media(node)
            else:
                raise ValueError(f"처음 보는 글 종류 {kind!r}")
        return out

    def link_item(self, target):
        summary = self.inline(target.get("abstract", [])).strip()
        return f"- [{escape(target['title'])}]({self.url(target['url'])})" + (f" — {summary}" if summary else "")

    def media(self, node):
        caption = self.inline(node.get("metadata", {}).get("abstract", [])).strip()
        if verdict_name(node):
            return VERDICTS[verdict_name(node)] + (f" — *{caption}*" if caption else "")
        reference = self.references[node["identifier"]]
        alt, url = escape(reference.get("alt") or ""), "/tutorials" + variant_url(reference)
        if node["type"] == "video":
            text = f"[Video: {alt}]({SITE}{url})"
        else:
            text = f"![{alt}]({self.asset(url)})"
        return text + (f"\n\n*{caption}*" if caption else "")

    def asset(self, url):
        name = url.rsplit("/", 1)[1]
        file = f"assets/{name}"
        if not re.fullmatch(r"\w[\w.@~-]*", name) or self.site.images.setdefault(file, url) != url:
            raise ValueError(f"그림 이름을 파일로 쓸 수 없거나 다른 그림과 겹칩니다: {url}")
        return SITE + url if file in self.remote else self.relative(file)

    def relative(self, file):
        return posixpath.relpath(file, self.folder or ".")

    def url(self, url):
        if url.startswith("#"):
            url = self.path + url
        target = self.site.layout.resolve(url)
        if target is None:
            return url if re.match(r"[a-z]+:", url) else SITE + url
        path, fragment = target
        if path is None:
            self.site.warnings.append(f"{self.path}: Apple에 없는 페이지로 가는 링크 {url}")
            return url if url.startswith("http") else SITE + url
        anchor = self.site.anchors[path].get(fragment.lower())
        if fragment and not anchor:
            self.site.warnings.append(f"{self.path}: 대상에 없는 앵커 {url}")
        if anchor and path == self.path:
            return f"#{anchor}"
        return self.relative(self.site.layout.files[path]) + (f"#{anchor}" if anchor else "")


# ---- 누락 검사: 변환 코드의 판단을 믿지 않도록, 원본을 따로 훑어 markdown 글자와 비교한다


def audit(sources, rendered, assets):
    """sources와 rendered는 둘 다 파일 위치가 키다. 찾은 문제를 문장으로 돌려준다."""
    headings = {file: re.findall(r"^#{1,6} (.+)$", text, re.M)[1:] for file, text in rendered.items()}
    anchors = {file: list(slugs(plain(h) for h in [title_of(text), *headings[file]]))[1:] for file, text in rendered.items()}
    files = {slug_of(file): file for file in rendered}
    problems = []
    for file, doc in sources.items():
        text = rendered[file]
        body = plain(re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S))
        strings = [one_line(s) for s in source_strings(doc)]
        # 있는지만 보면, 같은 숫자가 표의 다른 칸에도 있을 때 하나가 망가져도 지나친다. 병합 칸은 값을 반복하므로 더 많은 것은 괜찮다.
        whole = "\0".join(strings)
        problems += [f"{file}: 빠진 글 {s[:80]!r}" for s in dict.fromkeys(strings) if s and body.count(s) < whole.count(s)]
        for name, expected, actual in (("그림 판정", source_verdicts(doc), markdown_verdicts(text)), ("표 판정", source_table_verdicts(doc), markdown_table_verdicts(text, doc))):
            if expected != actual:
                problems.append(f"{file}: {name}이 원본과 다름 {sorted(set(expected) ^ set(actual), key=str)[:4]}")

        expected = {(one_line(label), *source_target(url, file, files, sources)) for label, url in source_links(doc)}
        actual = {(one_line(plain(label)), *markdown_target(link, file, anchors)) for label, link in re.findall(LINK, without_code(text))}
        # 첫 페이지에는 원본에 없는 전체 목차가 붙는다.
        wrong = expected - actual if file == "index.md" else expected ^ actual
        problems += [f"{file}: 원본과 다른 링크 {link}" for link in sorted(wrong, key=str)]
        for link in re.findall(r"\]\(([^)\s]+)\)", without_code(text)):
            target = local_target(link, file)
            if target and target not in assets and target not in rendered:
                problems.append(f"{file}: 끊긴 링크 {link}")
    return problems


# 그림이 아닌 링크. Apple 문서 URL에는 view/glasseffect(_:in:)처럼 괄호가 한 겹 들어간다.
LINK = r"(?<![!\\])\[((?:\\.|[^\[\]\\])*)\]\(((?:[^()\s]|\([^()\s]*\))*)\)"


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def plain(markdown):
    """이스케이프를 푼다. 코드 안의 역슬래시는 원문 그대로이고, 표를 위해 붙인 \\|만 예외다."""
    return re.sub(r"\\([\\*`<\[\]|])|(`[^`]*`)", lambda m: m[1] or m[2].replace("\\|", "|"), markdown)


def without_code(markdown):
    return re.sub(r"(\\.)|`[^`]*`", lambda m: m[1] or "", markdown)


def title_of(text):
    return re.search(r"^# (.+)$", text, re.M)[1]


def slug_of(file):
    return ROOT[8:] if file == "index.md" else posixpath.basename(file.removesuffix("/index.md").removesuffix(".md"))


def local_target(link, file):
    path = link.partition("#")[0]
    if re.match(r"[a-z]+:", link):
        return None
    return posixpath.normpath(posixpath.join(posixpath.dirname(file), path)) if path else file


def markdown_target(link, file, anchors):
    """(가리키는 곳, 그 페이지의 몇 번째 제목인지)."""
    target, anchor = local_target(link, file), link.partition("#")[2]
    if target is None:
        return link, None
    known = anchors.get(target, [])
    return target, (known.index(anchor) if anchor in known else f"없는 앵커 {anchor}") if anchor else None


def source_links(doc):
    references = doc["references"]
    for node in walk([doc.get("abstract", []), doc["primaryContentSections"]]):
        if node.get("type") == "reference":
            yield node.get("overridingTitle") or references[node["identifier"]]["title"], references[node["identifier"]]["url"]
        elif node.get("type") == "links":
            for item in (references[i] for i in node["items"]):
                yield item["title"], item["url"]
                yield from ((n.get("overridingTitle") or references[n["identifier"]]["title"], references[n["identifier"]]["url"]) for n in walk(item.get("abstract", [])) if n.get("type") == "reference")
        elif node.get("type") == "video":
            reference = references[node["identifier"]]
            yield f"Video: {reference.get('alt') or ''}", f"/tutorials{variant_url(reference)}"


def source_target(url, file, files, sources):
    address, _, fragment = url.partition("#")
    address = address.partition("?")[0]
    guide = re.fullmatch(rf"(?:https?://developer\.apple\.com)?{ROOT}(?:/.*?)?([\w-]+)?/?", address, re.I)
    target = file if not address else files.get(address.rstrip("/").rsplit("/", 1)[1].lower()) if guide else None
    if target is None:
        return url if re.match(r"[a-z]+:", url) else SITE + url, None
    names = [n["anchor"].lower() for n in walk(sources[target]["primaryContentSections"]) if n.get("type") == "heading"] if target in sources else []
    return target, names.index(fragment.lower()) if fragment.lower() in names else None


def source_strings(doc):
    yield doc["metadata"]["title"]
    for node in walk([doc.get("abstract", []), doc["primaryContentSections"]]):
        if node.get("type") == "tabNavigator":
            # 탭 이름과 같은 제목으로 시작하는 탭은 제목만 남긴다.
            yield from (tab["title"] for tab in node["tabs"] if not (tab["content"] and tab["content"][0].get("text", "").strip() == tab["title"].strip()))
        yield from (node[key] for key in ("text", "code", "name") if isinstance(node.get(key), str))
        if node.get("type") in ("image", "video") and not verdict_name(node):
            yield doc["references"][node["identifier"]].get("alt") or ""


def outside_tables(node):
    """표 밖의 형제 블록 목록을 문서 순서로."""
    if isinstance(node, dict):
        if node.get("type") != "table":
            for value in node.values():
                yield from outside_tables(value)
    elif isinstance(node, list):
        if node and all(isinstance(n, dict) and "type" in n for n in node):
            yield node
        for value in node:
            yield from outside_tables(value)


def source_verdicts(doc):
    pairs = []
    for siblings in outside_tables(doc["primaryContentSections"]):
        for before, node in zip([None, *siblings], siblings):
            if node["type"] == "paragraph" and lone_verdict(node):
                media = media_of(before) if before else []
                name = posixpath.basename(variant_url(doc["references"][media[0]["identifier"]])) if media else None
                pairs.append((name, VERDICTS[verdict_name(lone_verdict(node))]))
    return sorted(pairs, key=str)


def markdown_verdicts(text):
    pairs = []
    blocks = [re.sub(r"^[>\s-]+", "", b) for b in re.split(r"\n(?:>?\s*)\n", text)]
    for block, following in zip(blocks, [*blocks[1:], ""]):
        for label in VERDICTS.values():
            if block.startswith(label):
                media = re.match(r"(?:!\[|\[Video: ).*?\]\(([^)\s]+)\)", following, re.S)
                pairs.append((posixpath.basename(media[1]) if media else None, label))
    return sorted(pairs, key=str)


def source_table_verdicts(doc):
    cells = []
    for t, table in enumerate(n for n in walk(doc["primaryContentSections"]) if n.get("type") == "table"):
        for r, row in enumerate(table["rows"]):
            for c, cell in enumerate(row):
                names = [verdict_name(n) for n in walk(cell) if n.get("type") == "image" and verdict_name(n)]
                if names and not covered(table, r, c):
                    cells.append((t, r, c, *(VERDICTS[n] for n in names)))
    return cells


def markdown_table_verdicts(text, doc):
    tables = [n for n in walk(doc["primaryContentSections"]) if n.get("type") == "table"]
    cells = []
    for t, lines in enumerate(re.findall(r"(?:^\|.*\|$\n?)+", text, re.M)):
        rows = [line for i, line in enumerate(lines.strip().split("\n")) if i != 1]
        for r, line in enumerate(rows):
            for c, cell in enumerate(re.split(r"(?<!\\)\|", line)[1:-1]):
                labels = re.findall("|".join(map(re.escape, VERDICTS.values())), cell)
                if labels and not (t < len(tables) and covered(tables[t], r, c)):
                    cells.append((t, r, c, *labels))
    return cells


def covered(table, r, c):
    span = table.get("extendedData", {}).get(f"{r}_{c}")
    return bool(span) and 0 in (span["rowspan"], span["colspan"])


# ---- 갱신


def sync(base, out, accept_removals=False):
    """out을 base의 현재 내용과 맞추고 (보고할 문장들, 받지 못한 그림들)을 준다. Refused가 나면 out은 그대로다."""
    layout = Layout(fetch_json(base + INDEX))
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        docs = dict(zip(layout.files, pool.map(lambda path: fetch_json(f"{base}/tutorials/data{path}.json"), layout.files)))
    site = Site(layout, docs)
    pages = site.render()
    problems = audit({layout.files[path]: doc for path, doc in docs.items()}, pages, set(site.images))
    if problems:
        raise Refused("변환 결과가 원본과 다릅니다.\n" + "\n".join(problems[:20]))
    warnings = list(dict.fromkeys(site.warnings))

    old = read_manifest(out)
    gone = sorted(set(old["pages"]) - set(pages))
    if len(gone) > MAX_REMOVED * len(old["pages"]) and not accept_removals:
        raise Refused(f"페이지 {len(old['pages'])}개 중 {len(gone)}개가 사라집니다. Apple이 정말 지운 것이면 --accept-removals를 붙여 다시 실행하세요.\n" + "\n".join(gone[:20]))
    owned = {*old["pages"], *old["images"]}
    blocked = obstacles(out, {*pages, *site.images}, owned)
    if blocked:
        raise Refused("쓸 자리에 이 스크립트가 만들지 않은 것이 있습니다. 옮긴 뒤 다시 실행하세요.\n" + "\n".join(blocked[:20]))

    # 받는 동안에는 기존 사본을 건드리지 않고, 다 받은 뒤 이름만 바꿔 한 번에 설치한다. 오래 걸리는 내려받기가 끊겨도 사본은 이전 상태로 온전하다.
    out.mkdir(parents=True, exist_ok=True)
    for leftover in out.glob(f"{STAGING}*"):  # 강제로 종료된 실행이 남긴 것
        shutil.rmtree(leftover, ignore_errors=True)
    with tempfile.TemporaryDirectory(prefix=STAGING, dir=out) as temporary:
        staging = pathlib.Path(temporary)
        images, fetched, failed = fetch_images(base, site.images, out, staging, old["images"])
        pages = site.render(remote=set(site.images) - set(images))
        digests = {file: digest(text.encode()) for file, text in pages.items()}
        new = {"synced_at": datetime.date.today().isoformat(), "pages": digests, "images": images}

        # 설치 도중 끊겨도 다음 실행이 새 파일과 지울 파일을 모두 자기 것으로 알아보도록, 합친 기록을 먼저 쓴다.
        install(manifest_text({**new, "pages": {**old["pages"], **digests}, "images": {**old["images"], **images}}), out / MANIFEST, staging)
        for file in fetched:
            (out / file).parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging / posixpath.basename(file), out / file)
        for file in sorted(pages, key=lambda f: f == "index.md"):
            install(pages[file], out / file, staging)
        for file in owned - set(pages) - set(images):
            remove(out, file)
        install(manifest_text(new), out / MANIFEST, staging)

    added = sorted(set(pages) - set(old["pages"]))
    changed = sorted(f for f in pages if f in old["pages"] and old["pages"][f] != digests[f])
    report = [f"페이지 {len(pages)}개: 새로 생김 {len(added)} · 바뀜 {len(changed)} · 사라짐 {len(gone)}", f"그림 {len(site.images)}개: 새로 받음 {len(fetched)} · 실패 {len(failed)}"]
    if old["pages"]:
        report += [f"  {label} {file}" for label, files in (("새로 생김", added), ("바뀜", changed), ("사라짐", gone)) for file in files]
    return report + [f"경고 {w}" for w in warnings], failed


def fetch_images(base, urls, out, staging, known):
    """(쓸 수 있는 그림의 기록, staging에 새로 받은 파일들, 실패한 파일과 이유). 실패해도 지금 파일이 온전하면 옛 기록을 남겨 다음 실행이 다시 확인한다."""

    def update(file):
        path, record = out / file, known.get(file)
        current = record if record and path.is_file() and digest(path.read_bytes()) == record["sha256"] else None
        try:
            return file, *fetch_image(base + urls[file], staging / posixpath.basename(file), current), None
        except (OSError, ValueError) as error:
            return file, current, False, str(error)

    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(update, urls))
    return {f: record for f, record, _, _ in results if record}, [f for f, _, new, _ in results if new], {f: error for f, _, _, error in results if error}


def read_manifest(out):
    path = out / MANIFEST
    if not path.exists():
        return {"pages": {}, "images": {}}
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        return {"pages": dict(manifest["pages"]), "images": dict(manifest["images"])}
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Refused(f"{path}를 읽을 수 없어 어느 파일이 이 스크립트의 것인지 알 수 없습니다. 사본 폴더를 다른 곳으로 옮기고 다시 실행하세요. ({error})") from error


def obstacles(out, targets, owned):
    """쓰거나 지울 자리에 있는 남의 파일과, 폴더 밖으로 새는 심볼릭 링크."""
    found = {}
    for file in sorted(targets | owned):
        path = out / file
        for folder in [out.joinpath(*path.relative_to(out).parts[:n]) for n in range(1, len(pathlib.PurePath(file).parts))]:
            if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
                found[folder.relative_to(out).as_posix()] = "폴더여야 하는 자리"
        if path.is_symlink() or path.is_dir() or (path.exists() and file not in owned):
            found[file] = "파일을 쓸 자리"
    return [f"{file}: {why}" for file, why in found.items()]


def install(text, target, staging):
    data = text.encode()
    if target.is_file() and target.read_bytes() == data:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    staged = staging / "page"
    staged.write_bytes(data)
    os.replace(staged, target)


def remove(out, file):
    (out / file).unlink(missing_ok=True)
    folder = (out / file).parent
    while folder != out and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def manifest_text(value):
    return json.dumps(value, ensure_ascii=False, indent=1) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Apple Human Interface Guidelines 영어판을 로컬 markdown으로 받고 갱신한다.", epilog="종료 코드: 0 모두 받음 | 1 글은 저장했으나 일부 그림을 받지 못함(다시 실행하면 재시도) | 2 아무것도 바꾸지 않고 멈춤 | 3 저장하다가 멈춤(다시 실행하면 이어서 맞춤)")
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1] / ".tmp" / "Apple Design Guide", help="저장할 폴더 (기본: 레포의 .tmp/Apple Design Guide)")
    parser.add_argument("--base", default=SITE, help="원본 주소. 같은 경로로 놓은 file:// 폴더도 된다 (기본: %(default)s)")
    parser.add_argument("--accept-removals", action="store_true", help="페이지가 한꺼번에 20%% 넘게 사라져도 진행한다")
    args = parser.parse_args()
    try:
        report, failed = sync(args.base.rstrip("/"), args.out, args.accept_removals)
    except Refused as error:
        print(f"멈춤: {error}\n기존 파일은 바꾸지 않았습니다.", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"저장하다가 멈췄습니다: {error}\n원인을 없앤 뒤 다시 실행하면 이어서 맞춥니다.", file=sys.stderr)
        return 3
    print("\n".join(report))
    for file, reason in failed.items():
        print(f"받지 못한 그림 {file}: {reason}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
