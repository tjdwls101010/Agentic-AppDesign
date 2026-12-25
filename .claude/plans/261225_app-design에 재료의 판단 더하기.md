# app-design에 재료의 판단 더하기

## Context

`app-design`은 여덟 디자인 원칙(`.tmp/Apple Design Guide/getting-started/design-principles.md`)을 클로드에게 체화시키는 스킬이다. 성진은 그 과정에서 `foundations/`가 쓰였는지, 거기서 더 담을 것이 있는지 물었다.

지난 세션은 foundations 19편 중 layout, materials, color, branding, dark-mode, accessibility, writing, motion, typography와 icons 앞부분을 읽었다. app-icons, sf-symbols, privacy, inclusion, right-to-left, images는 읽지 않았다. immersive-experiences와 spatial-layout은 visionOS 전용이라 무관하다.

이번에 맥에 해당하는 글 전부를 본문과 맞대어 보니 원칙은 있는데 판단이 빈 자리가 있었다. 가장 큰 것은 Responsibility다. 원칙은 이유를 밝히고 신뢰를 얻으라고 하는데 본문은 "되돌릴 수 있는가"만 다뤘다. 색, 글자, 기호, 앱 아이콘도 비어 있었다. 목표는 foundations의 요약이 아니라, 원칙이 이 재료들에서 어떤 판단이 되는지를 이유와 함께 본문에 녹이는 것이다.

## 성진이 정한 것 (2026-12-25)

| 결정 | 이유와 버린 대안 |
|---|---|
| 대조 실험을 하지 않는다 | 디자인에는 정답이 없어 효용이 낮고, 있는 자료를 skill-maker의 틀로 잘 증류하는 것이 중요하다. 내가 시작했던 실행은 중단했고 결과를 근거로 쓰지 않았다 |
| 신뢰(권한), 색, 맥의 글자, 사라지는 말을 넣는다 | 네 후보를 모두 골랐다 |
| 앱 아이콘과 SF Symbols까지 스킬이 맡는다 | "창 안의 기호만", "둘 다 넣지 않음"은 고르지 않았다 |

## 바꾸는 것

파일은 `.claude/skills/app-design/SKILL.md` 하나다(기준 커밋 `29f497b`). 아래 부록의 줄을 정해진 자리에 넣는다. 기존 줄은 `description`과 「The person's settings」 항목에 몇 단어를 덧붙이는 것 말고는 그대로 둔다. 섹션 구조도 그대로다.

| 자리 | 더하는 판단 | 원칙 | skill-maker 속성 | 근거 |
|---|---|---|---|---|
| When principles pull apart | 권한은 이유가 눈앞에 있을 때 묻는다. 거절된 상태도 디자인이다 | Responsibility, Purpose | Principle over rail | HIG privacy. 한 번 거절하면 다시 묻지 않는 것은 macOS의 동작 |
| How it looks | 글자의 위계는 크기보다 굵기와 색. 시스템 설정으로 커지지 않는다 | Simplicity, Flexibility | Principle over rail | HIG typography(body와 headline이 같은 크기). macOS 26.5에서 `dynamicTypeSize(.accessibility5)`를 줘도 줄 높이가 16pt 그대로임을 실측 |
| How it looks | 한 색은 한 뜻. 색만으로 전하지 않는다. 조작부의 색은 내용이 정한다 | Familiarity, Flexibility | Principle over rail | HIG color, branding, accessibility |
| How it looks | 기호는 아는 단어다. 없는 이름은 조용히 빈자리가 된다 | Familiarity, Craft | Principle over rail, 모델이 못 보는 사실 | HIG icons, sf-symbols. 없는 이름이 오류 없이 크기 0이 됨을 macOS 26.5에서 실측 |
| How it looks | 앱 아이콘은 그 앱의 결정을 담은 그림 하나 | Purpose, Craft | Principle over rail, 깰 수 없는 제약(약관) | HIG app-icons, sf-symbols의 약관 문장 |
| What it says | 저절로 사라지는 것은 놓친다 | Agency, Flexibility | Principle over rail | HIG accessibility(시간제 요소), writing(빈 화면은 잠깐이다) |

**넣지 않은 것과 이유**

- 수치(대비 4.5:1, 컨트롤 28pt, 글자 크기표, 자간표): 원문이 가진 값이고 낡는다. 본문의 "값은 시스템에서 온다"가 맡는다.
- images의 해상도와 형식, right-to-left의 뒤집기 규칙: 시스템 부품이 하거나 모델이 이미 아는 것으로 판단했다.
- inclusion: 대부분 일반 조언이라 이 스킬만의 판단이 없다.
- dark-mode의 데스크톱 틴팅: 드문 설정의 세부라 뺐다.
- `references/`: 여섯 판단이 모두 한두 문단이고 새 앱과 기존 앱에 두루 쓰여 갈라 둘 까닭이 없다.
- 스크립트: 필요한 사실은 한 줄로 충분하다(Model over machinery).

## 단계와 완료 판정

1. `feat/app-design-materials` 브랜치에서 부록대로 SKILL.md를 고치고 이 계획 파일(승인되면 훅이 `.claude/plans/YYMMDD_app-design에 재료의 판단 더하기.md`로 이름을 바꾼다)을 함께 커밋한다. 완료: `git diff main -- .claude/skills/app-design/SKILL.md`에 부록의 변경만 있다.
2. 아래 검증을 돌린다. 완료: 모두 통과.
3. PR `feat: app-design에 색·글자·아이콘·권한의 판단 추가`를 한국어로 올리고 `gh pr merge --squash`로 머지한다. 본문은 템플릿이 없으므로 `무엇을 바꿨나 / 왜 / 영향 / 검증` 순서다. 완료: main에 스쿼시 커밋이 있다.

README, CONTRIBUTING, 릴리스는 건드리지 않는다. README의 설명과 한계("효과를 재지 않았다")는 그대로 참이다.

## 검증

- `claude plugin validate --strict .claude/skills`가 종료 코드 0이다.
- 본문에 `.tmp`, 성진의 이름, 출처와 실험 기록이 없다(`grep -nE '\.tmp|성진|HIG' .claude/skills/app-design/SKILL.md`가 0줄이어야 한다).
- `python3 -m pytest tests`가 통과한다.
- description이 바뀌므로 발동을 본다. `mktemp -d`로 만든 폴더에 스킬을 `.claude/skills/app-design`으로 복사하고, **그 폴더로 들어가** 세 요청을 동시에 `claude -p "<요청>" --model claude-opus-5-6 --permission-mode dontAsk --output-format stream-json --verbose`를 돌린다. "이 맥앱의 앱 아이콘을 만들어줘"와 "SwiftUI 맥앱에 설정 창을 추가해줘"에서는 `Skill`이 `app-design`으로 불리고, "회사 랜딩 페이지 만들어줘"에서는 불리지 않아야 한다. 열리는지만 보는 확인이며 품질 비교가 아니다.
- 본문 전체의 승인은 이 계획의 승인으로 받는다.

## 검토

Gemini(`gemini-4-neon`, medium)가 초안과 이 계획을 검토했다. GPT는 주간 한도를 99% 써서 쓰지 않았다. 고친 뒤의 문장은 다시 검토받지 않았다.

- **고친 것:** headline과 body가 같은 크기인 것은 맥만의 특징이 아니라는 점(맥의 차이는 전체 척도가 작은 것), 모든 권한 창에 앱의 문장이 실리지는 않는다는 점, 없는 기호를 그리는 쪽이 `Image(systemName:)`이라는 점, "결과는 그 자리에 남는다"가 '복사됨' 같은 가벼운 확인까지 남기게 하던 점, 표어 두 개. 계획의 모호한 명령과 경로도 고쳤다.
- **반영하지 않은 것:** 색만으로 전하지 말라는 문장과 내용이 무채색일 때의 강조색은 성진이 고른 판단이라 줄이기만 했다. 오류 문구와 아이콘의 VoiceOver 이름을 더하자는 제안은, 앞의 것은 지난 계획에서 모델이 이미 아는 조언으로 보고 뺀 것이고 뒤의 것은 본문의 Reach 항목이 VoiceOver를 이미 다루어서 넣지 않았다. 권한 설명 창에 빠져나갈 길을 두자는 의견은 HIG privacy가 분명히 반대하므로 따르지 않고, 왜 그런지가 드러나게 문장을 고쳤다.

## 불확실한 것

- 대조를 하지 않았으므로 "모델이 이 판단을 놓친다"는 것은 자료와 본문을 맞대어 본 추론이다. 대상 모델은 `claude-opus-5-6`이다.
- 실측은 macOS 26.5에서만 했다. 권한을 거절하면 다시 묻지 않는다는 것과 앱 아이콘에 시스템이 입히는 효과는 재지 않았고, 앞은 알려진 동작, 뒤는 HIG의 설명에 따른 것이다.
- `~/.claude/skills/app-design` 링크가 지금 없다. 그래서 다른 폴더의 작업에서는 이 스킬이 열리지 않는다. 이 계획은 손대지 않고 보고만 한다.

## 부록: 본문 변경

줄을 더하는 곳은 앞줄의 첫머리로 찾는다. 따옴표와 백틱까지 글자 그대로 옮긴다.

### 「When principles pull apart」에서 `- **Ask or act**`로 시작하는 줄 바로 다음

````markdown
- **At launch or at the moment of use** (responsibility, purpose): whether the reason for access is already in front of the person. A request for the microphone or the calendar explains itself when they have just started what needs it; at launch it asks for trust nothing has earned yet, unless the app is nothing without it. Where the system's prompt carries a sentence of the app's own, that sentence is worth what it says is done with the access: "detects snoring in the night's recording", not "needed for a better experience". Once refused, the prompt does not come back and only System Settings changes the answer, so the refused state is a design of its own: what still works, and a way to that setting. An explanation shown before the prompt leads on to it; a Not Now there keeps from the person the answer the prompt would have let them give, and a button named Allow borrows the system's word.
````

### 「How it looks」에서 `- Nothing is almost the same.`로 시작하는 줄 바로 다음

````markdown
- Text on the Mac sits on a smaller and tighter scale than on a phone or the web and is ranked mostly by weight and color, headline and body being the same size, so sizes remembered from elsewhere make a window look zoomed in. The text styles do not grow with a system setting as they do on a phone: an app people read or write in for long offers its own text size, which enlarges the content and leaves the controls alone.
- A color means one thing throughout an app: where the accent marks what can be clicked, the same color on text that cannot be is a false promise. Meaning in color alone is lost on some eyes and reverses between places, a rising stock being red in Korea and green in the United States, so a shape, a sign or a word carries it too. Over photos or a map the controls stay monochrome; where the content is plain, the declared accent is enough to give the app its identity.
- The system's symbol for share, delete or filter is a word people already know; another picture for it, or that picture for something else, takes that away. Beside text a symbol takes the text's weight. `Image(systemName:)` draws nothing, without an error, for a name that does not exist, while `NSImage(systemSymbolName:accessibilityDescription:)` returns nil for it.
````

### 「How it looks」에서 `- Character lives in how`로 시작하는 줄 바로 다음

````markdown
- The app icon is one idea in a few filled shapes that still reads at the smallest size, and the idea is what the app is for, not its name or a picture of its window. The system cuts the corners, adds highlight, shadow and translucency, and shows the icon dark, clear or tinted as the person chooses, so corners, gloss and shadows painted in fight the system's own, and an idea that depends on its colors is lost once tinted. Layers in Icon Composer's format decide what gets that treatment; a flat image is split by the system's guess. Apple's terms bar SF Symbols, and images confusingly like them, from app icons and logos.
````

### 「What it says」에서 `- A name says what people get`로 시작하는 줄 바로 다음

````markdown
- A message on a timer is gone for whoever was in another window, reads slowly or is moving through the window with VoiceOver, so what people need to read or act on shows where the thing changed and stays until it is dealt with. An empty state goes when the first item arrives, so what they will need later also lives somewhere else.
````

### 문장 안에서 바꾸는 세 곳

각각 본문에 한 번만 나온다. 앞의 하나는 「What a finished-looking app hides」, 뒤의 둘은 frontmatter의 `description`이다.

````text
이전: another accent color, scroll bars always shown.
이후: another accent color, scroll bars always shown; access refused, or withdrawn later.
````

````text
이전: empty or error state, wording, motion —
이후: empty or error state, permission request, app icon, wording, motion —
````

````text
이전: 설정 화면, UI 다듬기
이후: 설정 화면, 앱 아이콘, UI 다듬기
````
