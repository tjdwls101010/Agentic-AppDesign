"""hig_sync.py를 file:// 원본으로 실제 실행해 확인한다. 원본 JSON은 Apple 형식을 본떠 직접 쓴 것이고, 기대값은 손으로 적었다."""

import functools
import hashlib
import http.server
import importlib.util
import json
import pathlib
import subprocess
import sys
import threading

import pytest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "hig_sync.py"
ROOT = "/design/human-interface-guidelines"
DOC = "doc://com.apple.HIG/design/Human-Interface-Guidelines/"


def t(text):
    return {"type": "text", "text": text}


def p(*inline):
    return {"type": "paragraph", "inlineContent": [t(i) if isinstance(i, str) else i for i in inline]}


def h(level, text):
    return {"type": "heading", "level": level, "text": text, "anchor": text.replace(" ", "-")}


def img(name, caption=None):
    node = {"type": "image", "identifier": name}
    if caption:
        node["metadata"] = {"abstract": [t(caption)]}
    return node


def ref(identifier, title=None):
    node = {"type": "reference", "identifier": identifier, "isActive": True}
    if title:
        node["overridingTitle"] = title
    return node


def row(*columns):
    return {"type": "row", "numberOfColumns": len(columns), "columns": [{"content": list(c)} for c in columns]}


def topic(url, title, abstract=None):
    return {"type": "topic", "url": url, "title": title, "abstract": [t(abstract)] if abstract else []}


COLOR = [
    p("Pick ", {"type": "strong", "inlineContent": [t("clear ")]}, "colors, like ", {"type": "codeVoice", "code": "systemRed"}, "."),
    h(2, "Best practices"),
    row([p(img("bad.png", "Too faint")), p(img("crossout.png", "Don’t fade labels."))], [p(img("good.png")), p(img("checkmark.png"))]),
    {"type": "aside", "style": "note", "name": "Note", "content": [p("Test in sunlight.")]},
    {"type": "tabNavigator", "tabs": [{"title": "Light", "content": [p("Light text")]}, {"title": "Dark", "content": [h(4, "Dark"), p("Dark text")]}]},
    p("Applies to every tab at 4.5:1."),
    h(2, "Specs"),
    p("4.5:1"),
    p("4.5:1"),
    {
        "type": "table",
        "header": "row",
        "rows": [
            [[p("Name")], [p("Use")], [p("Verdict")]],
            [[p("Red")], [p("a|b"), p("second")], [p(img("checkmark.png"))]],
            [[p("Blue")], [], [p(img("crossout.png"))]],
        ],
        "extendedData": {"1_1": {"colspan": 1, "rowspan": 2}, "2_1": {"colspan": 1, "rowspan": 0}},
    },
    row([row([p(img("one.png"))]), row([h(3, "One")])], [row([p(img("two.png"))]), row([h(3, "Two")])]),
    p("[Sort] by ", ref("motion"), ", ", ref("motion-abs", "ease"), ", ", ref("motion-old"), ", ", ref("dead"), ", ", ref("api"), ", ", ref("self"), ", ", ref("bare"), "."),
    {"type": "unorderedList", "items": [{"content": [p("First")]}, {"content": [p("Second at 4.5:1.")]}]},
    {"type": "video", "identifier": "clip.mp4"},
]

COLOR_REFS = {
    "motion": topic(ROOT + "/motion", "Motion"),
    "motion-abs": {"type": "link", "title": "unused", "url": "https://developer.apple.com/design/Human-Interface-Guidelines/motion#Ease-in"},
    "motion-old": topic(ROOT + "/foundations/motion", "Old path"),
    "dead": topic(ROOT + "/motion#Gone", "Dead anchor"),
    "api": topic("/documentation/swiftui/color", "Color API"),
    "self": topic(ROOT + "/color#Specs", "Specs"),
    "bare": {"type": "link", "title": "practices", "url": "#Best-practices"},
}

COLOR_MD = """\
---
title: "Color"
url: https://developer.apple.com/design/human-interface-guidelines/color
platforms: [ios, macos]
updated: 2025-12-16
update_note: "Updated \\"specs\\"."
---

# Color

Color helps people.

Pick **clear** colors, like `systemRed`.

## Best practices

**❌ Incorrect** — *Don’t fade labels.*

![Alt of bad](../assets/bad@2x.png)

*Too faint*

**✅ Correct**

![Alt of good](../assets/good@2x.png)

> **Note**
>
> Test in sunlight.

**[Tab: Light]**

Light text

#### Dark

Dark text

**[End of tabs]**

Applies to every tab at 4.5:1.

## Specs

4.5:1

4.5:1

| Name | Use | Verdict |
| --- | --- | --- |
| Red | a\\|b <br> second | **✅ Correct** |
| Blue | a\\|b <br> second | **❌ Incorrect** |

### One

![Alt of one](../assets/one@2x.png)

### Two

![Alt of two](../assets/two@2x.png)

\\[Sort\\] by [Motion](motion.md), [ease](motion.md#ease-in), [Old path](motion.md), [Dead anchor](motion.md), [Color API](https://developer.apple.com/documentation/swiftui/color), [Specs](#specs), [practices](#best-practices).

- First
- Second at 4.5:1.

[Video: Alt of clip](https://developer.apple.com/tutorials/videos/com.apple.HIG/clip.mp4)
"""


class Site:
    """Apple과 같은 경로로 놓인 file:// 원본."""

    def __init__(self, root):
        self.root = root
        self.children = [{"title": "Foundations", "path": ROOT + "/foundations", "children": []}]
        self.page("", "Human Interface Guidelines", [p("Welcome.")])
        self.page("foundations", "Foundations", [{"type": "links", "style": "compactGrid", "items": ["color"]}], {"color": topic(ROOT + "/color", "Color", "Color helps people.")})
        self.add("color", "Color", COLOR, COLOR_REFS, {"supported-platforms": "ios,macos", "alert-date": "2025-12-16", "alert-text": 'Updated "specs".'})
        self.add("motion", "Motion", [h(2, "Ease in"), p("Move gently.")])

    def file(self, path):
        f = self.root / "tutorials" / path
        f.parent.mkdir(parents=True, exist_ok=True)
        return f

    def index(self, tree):
        self.file("data/index/design--human-interface-guidelines").write_text(json.dumps({"interfaceLanguages": {"swift": [tree]}}))

    def add(self, slug, title, content, refs=None, custom=None):
        self.children[0]["children"].append({"title": title, "path": f"{ROOT}/{slug}"})
        self.page(slug, title, content, refs, custom)

    def page(self, slug, title, content, refs=None, custom=None):
        refs = dict(refs or {})
        for name in media_names(content):
            stem, ext = name.split(".")
            kind = "video" if ext == "mp4" else "image"
            url = f"/{kind}s/com.apple.HIG/" + (name if kind == "video" else f"{stem}@2x.{ext}")
            dark = [] if kind == "video" else [{"traits": ["2x", "dark"], "url": url.replace("@", "~dark@")}]
            refs[name] = {"type": kind, "alt": f"Alt of {stem}", "variants": dark + [{"traits": ["2x", "light"], "url": url}]}
            if kind == "image" and stem not in ("checkmark", "crossout"):
                self.file(url[1:]).write_bytes(f"pixels of {stem}".encode())
        doc = {"metadata": {"title": title, "customMetadata": custom or {}}, "primaryContentSections": [{"kind": "content", "content": content}], "references": refs}
        if custom:
            doc["abstract"] = [t("Color helps people.")]
        self.file(f"data{ROOT}{'/' + slug if slug else ''}.json").write_text(json.dumps(doc))
        self.index({"title": "HIG", "path": ROOT, "children": self.children})


def media_names(node):
    if isinstance(node, dict):
        if node.get("type") in ("image", "video"):
            yield node["identifier"]
        for value in node.values():
            yield from media_names(value)
    elif isinstance(node, list):
        for value in node:
            yield from media_names(value)


@pytest.fixture
def site(tmp_path):
    return Site(tmp_path / "site")


@pytest.fixture
def out(tmp_path):
    return tmp_path / "Apple Design Guide"


def sync(site, out, *options, base=None):
    return subprocess.run([sys.executable, str(SCRIPT), "--base", base or site.root.as_uri(), "--out", str(out), *options], capture_output=True, text=True)


@pytest.fixture
def server(site):
    """Apple처럼 ETag와 304로 답하고, 본문을 보낸 그림을 sent에 적는 서버."""

    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            file = pathlib.Path(self.translate_path(self.path))
            if not file.is_file():
                return self.send_error(404)
            body = file.read_bytes()
            etag = f'"{hashlib.md5(body).hexdigest()}"'
            fresh = self.headers["If-None-Match"] == etag
            self.send_response(304 if fresh else 200)
            self.send_header("ETag", etag)
            if not fresh:
                self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not fresh:
                self.wfile.write(body)
                if "/images/" in self.path:
                    server.sent.append(file.name)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site.root)))
    server.sent = []
    server.base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()


def snapshot(out):
    return {f.relative_to(out).as_posix(): (f.read_bytes(), f.stat().st_mtime_ns) for f in out.rglob("*") if f.is_file()}


def test_page_becomes_the_markdown_a_reader_expects(site, out):
    r = sync(site, out)
    assert r.returncode == 0, r.stderr
    assert (out / "foundations/color.md").read_text() == COLOR_MD
    assert (out / "assets/bad@2x.png").read_bytes() == b"pixels of bad"
    assert sorted(f.name for f in (out / "assets").iterdir()) == ["bad@2x.png", "good@2x.png", "one@2x.png", "two@2x.png"]
    assert "Gone" in r.stdout


def test_index_lists_every_page_with_summary_and_platforms(site, out):
    assert sync(site, out).returncode == 0
    index = (out / "index.md").read_text()
    assert "Welcome." in index
    assert "- [Foundations](foundations/index.md)\n  - [Color](foundations/color.md) — Color helps people. (ios, macos)\n  - [Motion](foundations/motion.md)\n" in index
    assert "- [Color](color.md) — Color helps people." in (out / "foundations/index.md").read_text()


def test_second_run_changes_nothing(site, out):
    assert sync(site, out).returncode == 0
    before = snapshot(out)
    r = sync(site, out)
    assert r.returncode == 0
    assert "새로 생김 0 · 바뀜 0 · 사라짐 0" in r.stdout
    after = snapshot(out)
    del before["_manifest.json"], after["_manifest.json"]
    assert after == before


def test_refresh_reports_changes_and_keeps_the_users_file(site, out):
    for n in range(8):
        site.add(f"extra{n}", f"Extra {n}", [p("Filler.")])
    site.add("old", "Old", [p(img("old.png"))])
    assert sync(site, out).returncode == 0
    (out / "foundations/memo.md").write_text("mine")
    site.children[0]["children"] = [c for c in site.children[0]["children"] if c["title"] != "Old"]
    site.page("motion", "Motion", [h(2, "Ease in"), p("Move slowly.")])
    site.add("sound", "Sound", [p("Beep.")])
    site.file("images/com.apple.HIG/bad@2x.png").write_bytes(b"redrawn picture")
    r = sync(site, out)
    assert r.returncode == 0, r.stderr
    # 목차가 바뀌므로 index.md도 바뀐 페이지다.
    assert "새로 생김 1 · 바뀜 2 · 사라짐 1" in r.stdout
    for name in ("foundations/sound.md", "foundations/motion.md", "foundations/old.md"):
        assert name in r.stdout
    assert "Move slowly." in (out / "foundations/motion.md").read_text()
    assert not (out / "foundations/old.md").exists() and not (out / "assets/old@2x.png").exists()
    assert (out / "assets/bad@2x.png").read_bytes() == b"redrawn picture"
    assert (out / "foundations/memo.md").read_text() == "mine"


def test_only_changed_or_damaged_images_are_downloaded_again(site, out, server):
    assert sync(site, out, base=server.base).returncode == 0
    assert sorted(server.sent) == ["bad@2x.png", "good@2x.png", "one@2x.png", "two@2x.png"]
    server.sent.clear()
    assert sync(site, out, base=server.base).returncode == 0
    assert server.sent == []
    site.file("images/com.apple.HIG/good@2x.png").write_bytes(b"PIXELS of good")
    (out / "assets/one@2x.png").write_bytes(b"pixels of 0ne")
    r = sync(site, out, base=server.base)
    assert r.returncode == 0
    assert sorted(server.sent) == ["good@2x.png", "one@2x.png"]
    assert (out / "assets/good@2x.png").read_bytes() == b"PIXELS of good"
    assert (out / "assets/one@2x.png").read_bytes() == b"pixels of one"


def test_users_files_next_to_the_copy_survive(site, out):
    names = ["index.md.part", "assets/bad@2x.png.part"]
    for name in names:
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text("mine")
    assert sync(site, out).returncode == 0
    assert [(out / name).read_text() for name in names] == ["mine", "mine"]


def test_leftovers_of_a_killed_run_are_cleaned_up(site, out):
    (out / ".hig_sync-killed").mkdir(parents=True)
    (out / ".hig_sync-killed/half.png").write_text("half")
    assert sync(site, out).returncode == 0
    assert not list(out.glob(".hig_sync-*"))


def test_never_writes_or_deletes_through_a_symlink(site, out, tmp_path):
    assert sync(site, out).returncode == 0
    outside = tmp_path / "outside"
    (out / "foundations").rename(outside)
    (out / "foundations").symlink_to(outside)
    lose_most_pages(site)
    before = snapshot(outside)
    r = sync(site, out, "--accept-removals")
    assert r.returncode == 2
    assert "foundations" in r.stderr
    assert snapshot(outside) == before


def test_a_file_where_a_folder_is_needed_stops_before_writing(site, out):
    assert sync(site, out).returncode == 0
    (out / "foundations/motion").write_text("mine")
    site.children[0]["children"][1]["children"] = [{"title": "Ease", "path": ROOT + "/ease"}]
    site.page("ease", "Ease", [p("Ease.")])
    before = snapshot(out)
    r = sync(site, out, "--accept-removals")
    assert r.returncode == 2
    assert "foundations/motion:" in r.stderr
    assert snapshot(out) == before


def test_page_that_gains_children_moves_into_its_folder(site, out):
    assert sync(site, out).returncode == 0
    site.children[0]["children"][1]["children"] = [{"title": "Ease", "path": ROOT + "/ease"}]
    site.page("ease", "Ease", [p("Ease.")])
    assert sync(site, out, "--accept-removals").returncode == 0
    assert (out / "foundations/motion/index.md").exists() and (out / "foundations/motion/ease.md").exists()
    assert not (out / "foundations/motion.md").exists()


def test_users_file_in_the_place_of_a_failed_image_is_kept(site, out):
    source = site.file("images/com.apple.HIG/bad@2x.png")
    source.unlink()
    assert sync(site, out).returncode == 1
    (out / "assets/bad@2x.png").write_text("mine")
    source.write_bytes(b"pixels of bad")
    assert sync(site, out).returncode == 2
    assert (out / "assets/bad@2x.png").read_text() == "mine"


def test_damaged_manifest_stops_with_a_reason(site, out):
    assert sync(site, out).returncode == 0
    (out / "_manifest.json").write_text("{")
    before = snapshot(out)
    r = sync(site, out)
    assert r.returncode == 2
    assert "_manifest.json" in r.stderr
    assert snapshot(out) == before


CODE = {"type": "codeVoice", "code": r"\\n [a](b)"}
MOTION = "https://developer.apple.com/design/human-interface-guidelines/motion"


@pytest.mark.parametrize(
    "content, refs, line",
    [
        ([p(ref("x"))], {"x": topic(MOTION + "?language=objc", "Motion")}, "[Motion](motion.md)"),
        ([p(ref("x"))], {"x": topic(MOTION.replace("https", "http") + "#Ease-in", "Motion")}, "[Motion](motion.md#ease-in)"),
        ([{"type": "links", "items": ["x"]}], {"x": {**topic(ROOT + "/color", "Color"), "abstract": [t("See "), ref("y")]}, "y": topic(ROOT + "/motion", "Motion")}, "- [Color](color.md) — See [Motion](motion.md)"),
        ([p("Type ", CODE, ".")], {}, r"Type `\\n [a](b)`."),
        ([h(2, "Two  Spaces"), p(ref("x"))], {"x": topic("#Two--Spaces", "here")}, "[here](#two-spaces)"),
    ],
    ids=["query", "http", "link in summary", "code", "double space"],
)
def test_unusual_but_valid_source_does_not_block_the_refresh(site, out, content, refs, line):
    site.add("odd", "Odd", content, refs)
    r = sync(site, out)
    assert r.returncode == 0, r.stderr
    assert line in (out / "foundations/odd.md").read_text().split("\n")


def lose_children(site):
    site.index({"title": "HIG", "path": ROOT})


def break_page(site):
    site.file(f"data{ROOT}/motion.json").write_text("{")


def unknown_node(site):
    site.page("motion", "Motion", [{"type": "hologram", "content": []}])


def lose_most_pages(site):
    site.children[0]["children"] = site.children[0]["children"][:1]
    site.page("motion", "Motion", [p("x")])


@pytest.mark.parametrize("damage, reason", [(lose_children, "목차"), (break_page, "motion"), (unknown_node, "hologram"), (lose_most_pages, "--accept-removals")])
def test_bad_source_leaves_the_existing_copy_untouched(site, out, damage, reason):
    assert sync(site, out).returncode == 0
    before = snapshot(out)
    damage(site)
    r = sync(site, out)
    assert r.returncode == 2
    assert reason in r.stderr
    assert snapshot(out) == before


def test_large_removal_goes_through_when_accepted(site, out):
    assert sync(site, out).returncode == 0
    lose_most_pages(site)
    assert sync(site, out, "--accept-removals").returncode == 0
    assert not (out / "foundations/motion.md").exists()
    assert (out / "foundations/color.md").exists()


@pytest.mark.parametrize("name", ["foundations/color.md", "assets/bad@2x.png"])
def test_a_file_the_script_did_not_make_is_never_overwritten(site, out, name):
    (out / name).parent.mkdir(parents=True)
    (out / name).write_text("mine")
    r = sync(site, out)
    assert r.returncode == 2
    assert name in r.stderr
    assert list(snapshot(out)) == [name] and (out / name).read_text() == "mine"


def test_failed_image_is_reported_and_fetched_next_time(site, out):
    source = site.file("images/com.apple.HIG/bad@2x.png")
    source.unlink()
    r = sync(site, out)
    assert r.returncode == 1
    assert "bad@2x.png" in r.stderr
    assert "](https://developer.apple.com/tutorials/images/com.apple.HIG/bad@2x.png)" in (out / "foundations/color.md").read_text()
    source.write_bytes(b"pixels of bad")
    assert sync(site, out).returncode == 0
    assert (out / "foundations/color.md").read_text() == COLOR_MD
    assert (out / "assets/bad@2x.png").read_bytes() == b"pixels of bad"


def test_failed_image_refresh_keeps_the_old_file_and_retries(site, out):
    assert sync(site, out).returncode == 0
    source = site.file("images/com.apple.HIG/bad@2x.png")
    source.unlink()
    assert sync(site, out).returncode == 1
    assert (out / "assets/bad@2x.png").read_bytes() == b"pixels of bad"
    assert (out / "foundations/color.md").read_text() == COLOR_MD
    source.write_bytes(b"redrawn picture")
    assert sync(site, out).returncode == 0
    assert (out / "assets/bad@2x.png").read_bytes() == b"redrawn picture"


@pytest.mark.parametrize(
    "old, new",
    [
        ("Don’t fade labels.", ""),
        ("Test in sunlight.", ""),
        ("Alt of good", ""),
        ("**✅ Correct**\n\n![Alt of good]", "**❌ Incorrect**\n\n![Alt of good]"),
        ("second | **❌ Incorrect** |", "second | **✅ Correct** |"),
        ("(motion.md#ease-in)", "(motion.md#nowhere)"),
        ("(motion.md)", "(missing.md)"),
        ("\n\n4.5:1\n\n4.5:1\n", "\n\n4.5:1\n\n45:1\n"),
        ("[Specs](#specs)", "[Specs](#best-practices)"),
        ("[Old path](motion.md)", "[Old path](color.md)"),
        ("documentation/swiftui/color)", "documentation/swiftui/image)"),
    ],
)
def test_audit_catches_damaged_markdown(site, old, new):
    spec = importlib.util.spec_from_file_location("hig_sync", SCRIPT)
    hig_sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hig_sync)
    docs = {f"{ROOT}/{s}": json.loads(site.file(f"data{ROOT}/{s}.json").read_text()) for s in ("color", "motion")}
    files = {f"{ROOT}/color": "foundations/color.md", f"{ROOT}/motion": "foundations/motion.md"}
    motion = "# Motion\n\n## Ease in\n\nMove gently.\n"
    assets = {f"assets/{n}@2x.png" for n in ("bad", "good", "one", "two")}
    rendered = {"foundations/color.md": COLOR_MD, "foundations/motion.md": motion}
    sources = {files[path]: doc for path, doc in docs.items()}
    assert hig_sync.audit(sources, rendered, assets) == []
    assert old in COLOR_MD
    rendered["foundations/color.md"] = COLOR_MD.replace(old, new)
    assert hig_sync.audit(sources, rendered, assets) != []
