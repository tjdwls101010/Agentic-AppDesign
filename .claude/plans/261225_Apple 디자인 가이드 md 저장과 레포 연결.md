# Apple 디자인 가이드 md 저장과 레포 연결

## Context

성진은 이 폴더에서 에이전트에게 화면을 만들게 할 때, Apple Human Interface Guidelines(이하 HIG) 전문을 로컬에서 바로 검색하고 인용하게 하려 한다. 결과물은 `.tmp/Apple Design Guide/`(현재 빈 폴더)에 둔다. 계획 중에 이 폴더를 `https://github.com/tjdwls101010/Agentic-Frontend.git`에 저장해 달라는 요청이 더해졌다. 로컬은 아직 git 레포가 아니고, 원격은 비어 있는 **공개** 레포다.

경로는 모두 `/Users/seongjin/Coding/Agentic Frontend/` 기준이다.

## 성진이 정한 것 (2026-12-25)

| 결정 | 이유와 버린 대안 |
|---|---|
| 용도는 에이전트 참고용 | 목차만 읽고 필요한 페이지를 고를 수 있어야 한다. 사람 읽기용, 스킬 원자료용은 고르지 않았다. |
| 영어판만 | 한국어판(`/kr/`)도 173쪽이 있지만 그림 설명 1,565곳이 전부 비어 있고 색상 RGB 값도 그 설명에만 있다. 둘 다 받으면 검색에 같은 내용이 두 번 잡힌다. |
| 그림은 내려받고 영상은 링크 | 그림 1,292개, 247MB(HEAD 요청으로 전수 확인). 영상 56개(약 70MB)는 설명과 Apple 링크만 남긴다. |
| 갱신용 스크립트를 남김 | 명령 하나로 다시 받고 새로 생김·바뀜·사라짐을 알린다. |
| HIG 사본은 GitHub에 올리지 않고 스크립트는 올림 | 저작권이 Apple에 있고 레포가 공개다. 성진의 다른 레포들도 `.tmp/`를 올리지 않는다. 그래서 스크립트는 결과 폴더가 아니라 `scripts/hig_sync.py`에 둔다. 비공개로 바꿔 사본까지 올리는 안은 고르지 않았다. |

`.tmp/apple-design-skill/references/hig/`에 남이 만든 HIG md가 있지만 대신할 수 없다. 124쪽뿐이고, 있는 쪽에서도 글 9,282단위 중 1,313개와 그림 설명 1,193개 중 1,025개가 없다. 그 폴더는 건드리지 않는다.

## 핵심 접근: HTML이 아니라 원본 JSON을 변환한다

`ultra-search`의 `fetch`·`crawl`은 쓰지 않는다. 실측에서 메모 상자(aside)와 선택되지 않은 탭의 내용이 빠졌다(typography 페이지는 357단위 중 69개 누락, Dynamic Type 크기 표 포함). HIG 페이지는 아래 공개 JSON으로 그려지며 로그인 없이 받을 수 있고, robots.txt도 막지 않는다.

- 목차: `https://developer.apple.com/tutorials/data/index/design--human-interface-guidelines` → `interfaceLanguages.swift[0]`부터 `children`이 계층이다. 고유 경로는 173개(첫 페이지 1, 분류 14, 본문 158)다.
- 페이지: `https://developer.apple.com/tutorials/data<path>.json` (`<path>`는 `/design/human-interface-guidelines/buttons` 꼴)
- 그림·영상: `https://developer.apple.com/tutorials` + `references[identifier].variants[].url`. 파일 이름은 전체에서 겹치지 않고 ETag가 있다.

## 만들 파일

```
.gitignore                          .tmp/ .DS_Store .claude/histories .delegate-runs/ __pycache__/ .pytest_cache/
scripts/hig_sync.py                 변환·갱신 스크립트 (표준 라이브러리만)
tests/test_hig_sync.py              CLI를 실제로 실행하는 테스트 (직접 만든 작은 JSON 사용, Apple 원문은 넣지 않음)
.tmp/Apple Design Guide/            ← 커밋하지 않음
  index.md                          첫 페이지 내용 + 전체 목차(계층, 한 줄 요약, 플랫폼). 약 39KB
  foundations/index.md              분류 페이지는 모두 index.md
  foundations/color.md
  components/menus-and-actions/buttons.md
  assets/<원래 파일 이름>
  _manifest.json                    받은 날짜, 페이지별 파일과 해시, 그림별 URL·ETag·해시
```

각 md의 frontmatter는 `title`, `url`, `platforms`(`supported-platforms`), `updated`(`alert-date`), `update_note`(`alert-text`)이고 원본에 없는 항목은 뺀다. 받은 날짜는 페이지에 넣지 않는다. 넣으면 갱신마다 모든 페이지가 바뀐 것으로 잡힌다.

## 변환 규칙

173쪽 전체를 시제품으로 변환해 확인한 규칙이다. 시제품은 `/private/tmp/claude-501/s/387599258933/scratchpad/proto/build.py`, 검사기는 `/private/tmp/claude-501/s/387599258933/scratchpad/proto/check.py`, 받아 둔 원본은 `/private/tmp/claude-501/s/387599258933/scratchpad/hig-json/`이다. 남아 있으면 출발점으로 쓰고, 지워졌으면 아래 규칙으로 다시 쓴다.

- **본문:** 제목, `abstract`, `primaryContentSections[].content` 순서다. 문단은 줄바꿈 없이 한 줄이다. `topicSections`는 분류 14쪽에서 본문 목록과 같으므로 쓰지 않는다.
- **올바른 예/잘못된 예:** `checkmark.png`·`crossout.png`는 그림이 아니라 `**✅ Correct**`·`**❌ Incorrect**` 글로 바꾼다. 원본은 그림 뒤에 판정이 와서, 그대로 펴면 ❌가 다음의 올바른 예 앞에 붙는다. 바로 앞 블록이 그림·영상이면 판정을 그 앞으로 옮긴다(136곳). 판정 그림 자신의 캡션(`metadata.abstract`)도 ` — *캡션*`으로 붙인다. "Don’t include an option to cancel." 같은 권고가 여기에만 있다. 표 안의 판정(37곳)은 그 칸에 둔다.
- **탭(`tabNavigator`):** 탭마다 `**[Tab: 이름]**`을 쓰고 모든 탭의 내용을 편다. 탭의 첫 블록이 같은 이름의 제목이면 탭 이름은 생략한다. 탭 묶음 다음 블록이 제목이 아니면 `**[End of tabs]**`를 넣는다(36곳). 없으면 뒤 문단이 마지막 탭의 내용으로 읽힌다.
- **여러 열(`row`):** 열을 왼쪽부터 편다. 한 열이 그림으로 시작하고 그 뒤에 제목이 오면 제목을 그림 앞으로 옮긴다. 중첩된 `row`도 해당한다. 안 그러면 다음 열의 그림이 앞 열의 제목 아래에 들어간다(`design-principles`).
- **메모(`aside`)·목록(`links`):** 메모는 원본의 `name`을 쓴 `> **Note**` 꼴 인용문, `links`는 제목과 요약이 있는 목록이다.
- **표(`table`):** 첫 행이 머리글이다. `extendedData`의 병합 칸(9개 표)은 값을 해당 칸마다 반복해 한 행만 읽어도 뜻이 통하게 한다. 칸 안의 `|`는 이스케이프하고 여러 블록은 `<br>`로 잇는다.
- **그림:** 밝은 화면용 중 배율이 가장 큰 것을 `![alt](상대경로)`와 캡션으로 남긴다. 어두운 화면용 변형은 받지 않는다.
- **링크:** HIG 페이지는 상대 경로로 바꾼다. `https://developer.apple.com/design/human-interface-guidelines/…` 절대 URL과 대소문자 차이, `components/presentation/page-controls` 같은 옛 경로(마지막 조각으로 찾음)도 포함한다. `#앵커`는 대상 md 제목의 GitHub식 슬러그로 바꾼다. 그 밖은 Apple 절대 URL이다. `overridingTitle`이 있으면 그것을 링크 글로 쓴다. 대상에 없는 앵커는 앵커만 떼고, 없는 페이지는 Apple URL로 두며 둘 다 경고로 보고한다. 현재 경고는 3건이며 모두 Apple 원문의 끊긴 링크다.
- **처음 보는 노드 종류**는 건너뛰지 않고 페이지와 종류를 밝히며 실패한다.

## `hig_sync.py` 동작

`python3 scripts/hig_sync.py`로 실행한다. 옵션은 셋이다.

- `--out DIR`: 기본은 레포의 `.tmp/Apple Design Guide`
- `--base URL`: 기본은 `https://developer.apple.com`. 시험용 `file://` 폴더는 Apple과 같은 경로(`tutorials/data/…`, `tutorials/images/…`)로 둔다. ETag가 없으면 매번 받아 내용으로 비교한다.
- `--accept-removals`: 아래 1의 대량 삭제 차단을 푼다.

순서는 다음과 같다.

1. **받기와 변환(쓰기 전):** 목차와 모든 페이지를 동시 8개로 받아 메모리에서 변환한다. 다음 중 하나면 아무것도 쓰지 않고 실패한다: 목차 구조가 없거나 비었음, 페이지 하나라도 받기·변환 실패, 누락 검사 실패, 이전 manifest보다 페이지가 20% 넘게 줄었음(`--accept-removals` 없이), 쓸 자리에 manifest에 없는 파일이 이미 있음. 목차 일부만 와도 정상으로 보고 기존 파일을 지우는 사고를 막는다.
2. **그림:** 없거나, 원격이 바뀌었거나, 로컬 파일의 해시가 기록과 다른 것만 임시 폴더에 받는다. 모두 받은 뒤 3에서 이름만 바꿔 설치하므로, 받다가 끊겨도 기존 사본은 온전하다. 두 번 재시도해도 실패하면, 기존 파일이 있으면 그대로 쓰고 없으면 md에서 Apple URL로 연결한다. 실패 목록을 출력하고 종료 코드 1로 끝내며, 다음 실행이 다시 시도한다.
3. **쓰기:** md와 manifest를 쓰고, 이전 manifest에 있었지만 이번에 없는 파일만 지운다. manifest에 없는 파일은 건드리지 않는다.
4. **보고:** 새로 생김·바뀜·사라짐 페이지와 경고를 출력한다.

**누락 검사**는 변환 코드를 거치지 않고 원본 JSON을 따로 훑는다.

- 모든 `text`·`code`·`title`·`name`·`overridingTitle`·그림 설명이 해당 md에 있다.
- 판정은 개수뿐 아니라 **짝**이 맞다. 원본의 (그림 파일, 판정) 짝과 md의 (판정, 바로 다음 그림) 짝을 비교하고, 표 안의 판정은 행·열 위치로 비교한다. 개수만 보면 ✅와 ❌가 뒤바뀌어도 통과한다.
- 상대 링크의 파일과 앵커가 실제로 있다.

## 단계와 완료 판정

파일을 바꾸는 단계가 3개 이상이므로 `TaskCreate`로 트래커를 연다. 코드를 쓰기 전에 `coding` 스킬을 연다. 테스트 지점은 CLI다.

1. **레포 연결** — `git init -b main`, 원격 연결, `.gitignore`와 그 시점의 `README.md`·`.claude/skills/frontend/SKILL.md`(현재 둘 다 빈 파일)를 첫 커밋으로 main에 올린다. 빈 레포에는 PR의 기준 브랜치가 없어 첫 커밋만 직접 올린다. 완료: `git ls-files`에 `.tmp`와 `.claude/histories`가 없고 원격 main이 로컬과 같다.
2. **스크립트와 테스트** — `feat/hig-sync` 브랜치에서 만든다. 완료: 테스트가 통과하고, 저장해 둔 원본으로 누락 0건, ✅ 84개·❌ 89개가 나온다.
3. **실제 폴더에 저장** — 완료: 종료 코드 0, md 173개, 그림 1,292개. Apple이 그사이 고쳤다면 목차 JSON의 경로 수와 비교한다.
4. **독립 검토와 머지** — `delegate`로 다른 모델 계열의 검토를 받고, 스크립트·테스트·이 계획 파일을 PR로 올려 `gh pr merge --squash`로 머지한다. 완료: main에 머지되고 지적별 처리 결과를 보고한다.

## 검증

테스트(`tests/test_hig_sync.py`)는 임시 폴더와 `file://`로 다음을 확인한다.

1. 판정, 탭 경계, 여러 열, 병합 표, 링크 변환이 손으로 적은 기대값과 같다.
2. 같은 원본으로 다시 실행하면 바뀐 페이지가 0개이고 그림을 다시 받지 않는다.
3. 페이지를 추가·수정·삭제하면 각각 보고되고, 직접 넣어 둔 파일은 남는다.
4. 목차의 `children` 제거, 깨진 JSON, 처음 보는 노드 종류, 이름이 겹치는 사용자 파일은 모두 실패로 끝나고 기존 파일이 그대로다.
5. 그림 받기가 실패하면 종료 코드 1이고, 원격이 회복된 뒤 다시 실행하면 받아진다.
6. 변환 결과에서 캡션을 지우거나 ✅와 ❌를 맞바꾸면 누락 검사가 실패한다.

실제 결과에서는 다음을 눈으로 본다: `foundations/typography.md`의 Dynamic Type 표, `foundations/color.md`의 `R-255,G-56,B-60`, `foundations/accessibility.md`의 판정 순서, `getting-started/design-principles.md`의 그림 위치, `technologies/apple-pay.md`의 병합 표. 그림 몇 개는 `Read`로 연다. 끝으로 실제 폴더에 한 번 더 실행해 바뀐 페이지가 0개인지 본다.

## 검토와 구현 결과

- **계획 검토(GPT `gpt-6.2-sol`, medium):** 8건을 모두 이 계획에 반영했다.
- **코드 검토(GPT, 같은 설정):** 8건을 재현해 모두 고쳤다. 그림을 제자리에 받던 구조를 임시 폴더에 모두 받은 뒤 설치하는 구조로 바꿨고, 누락 검사는 문장 부호·등장 횟수·링크 대상까지 비교하게 했다. 경로 없는 `#앵커` 23개가 Apple 첫 화면으로 가던 것도 고쳤다.
- **수정분 재검토(Gemini `gemini-4-neon`, medium):** 앞의 8건이 해결됐음을 확인했고 새로 5건을 지적했다. 정상 원본인데 누락 검사가 갱신을 막는 4건은 고쳤다. 배포한 적 없는 옛 manifest 형식을 읽지 못하는 1건은 고치지 않았다. 유일한 사본을 이미 새 형식으로 옮겼기 때문이다. 이 마지막 수정은 테스트와 실제 173쪽으로만 확인했고 따로 검토받지 않았다.
- **결과:** md 173개, 그림 1,292개, 누락 0건, 바로 다시 실행하면 바뀜 0개.

## 끝나고 성진에게 알릴 것

- md는 갱신 때 덮어쓰므로 메모는 다른 파일에 적는다.
- HIG 사본은 이 컴퓨터에만 있다. 다른 컴퓨터에서는 `python3 scripts/hig_sync.py`로 다시 받는다.
- 어두운 화면용 그림과 영상 파일은 받지 않았다.
