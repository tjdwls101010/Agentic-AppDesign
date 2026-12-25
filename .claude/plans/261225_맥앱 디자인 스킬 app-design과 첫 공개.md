# 맥앱 디자인 스킬 app-design과 첫 공개

## Context

성진은 클로드가 맥앱을 새로 만들거나 고칠 때 애플 디자이너처럼 판단하게 하고 싶다. 지금 클로드가 만든 화면은 무난하고 개성이 없고, 무엇을 뺄지 모르고, 맥앱 같지 않고, 마감이 거칠며, "뭐라고 말하기 어렵지만 확실히 애플 디자이너보다 별로"다. 상황별 규칙을 외우게 하는 대신 밀도 높은 원칙으로 역량을 주는 스킬을 `skill-maker`의 틀로 만들고, 그 저장소를 공개용으로 갖춘다.

이 계획만 보고 구현할 수 있도록 SKILL.md 전문을 맨 아래 「부록: SKILL.md 전문」에 담았다. 구현 세션은 그 글을 그대로 옮긴다. 이 계획 파일은 승인되면 훅이 `.claude/plans/261225_맥앱 디자인 스킬 app-design과 첫 공개.md`로 이름을 바꾼다. 경로는 모두 `/Users/seongjin/Coding/Agentic Frontend/` 기준이다.

## 성진이 정한 것 (2026-12-25)

| 결정 | 이유와 버린 대안 |
|---|---|
| 본문의 뼈대는 「하나의 결정을 끝까지 관철한다」 | "말하기 어려운 차이"를 나, Gemini, Claude 작업자가 따로 분석해 같은 답에 닿았고 성진이 맞다고 확인했다. 여덟 원칙은 표어로 싣지 않고, 서로 부딪힐 때 무엇이 가르는지로 풀어 쓴다. 주요 세부 지침을 본문에 요약하는 안은 고르지 않았다. |
| 이름은 `app-design` | 성진의 제안. 처음 이름 `frontend`는 웹으로 읽힌다. `apple`은 공식 스킬로 보일 수 있어 접었다. 아이폰 앱까지로 읽히는 것은 description이 막는다. |
| 저장소는 `Agentic-AppDesign`, 로컬 폴더는 `Coding/Agentic AppDesign` | 스킬 이름과 맞춘다. 폴더는 실행 중인 세션이 끊기지 않게 맨 마지막에 성진이 바꾼다. |
| 범위는 모든 맥앱, 웹페이지 제외 | 판단은 만드는 기술과 무관하고 이루는 수단만 다르다. 웹페이지는 메뉴 막대·여러 창·키보드 중심 사용이 없어 판단 자체가 다르다. |
| 쓰는 사람은 성진과 공개 사용자 | 그래서 성진의 취향과 작업 방식은 본문에 적지 않는다. |
| UI Kit(Sketch)은 넣지 않음 | 내가 제안했고 성진이 리퀴드 글래스를 확인한 뒤 정했다. 값만 표로 넣는 안은 고르지 않았다. 아래 「UI Kit을 뺀 근거」. |
| 대조 실행을 하지 않음 | 정답이 없는 일이라 대조가 어렵다는 성진의 판단이다. 두컴오피스 맥앱도 근거로 쓰지 않는다. 결과로 생긴 한계는 「불확실한 것」에 적었다. |
| `.tmp/`는 만드는 동안의 참고 자료 | 실행 중인 스킬은 읽지 않는다. 그래서 스킬 폴더만으로 완결돼야 한다. |
| README 등 공개 문서는 영어만, 라이선스는 MIT | 한국어판은 두지 않는다. 커밋과 PR은 전역 CLAUDE.md대로 한국어. |

## 스킬의 구조

```
.claude/skills/app-design/
└── SKILL.md        # 영어, 약 2,700단어. 이것이 전부다
```

**섹션과 담는 판단**

| 섹션 | 담는 판단 |
|---|---|
| One decision, carried through | 결정 사이의 일치가 디자인이다. 요소마다 어느 결정에서 나왔는지 물을 수 있다. 명사·기능 목록은 그 결정이 아니다. 첫 배치가 나머지를 묶는다. 무엇이 사람의 몫인가 |
| When principles pull apart | 여덟 원칙이 부딪히는 일곱 경우와 각각을 가르는 사실. 기존 앱을 고칠 때의 판단 포함 |
| What makes it a Mac app | 창은 사람의 것, 넓이는 관계를 한눈에 보는 데 쓴다, 고르고 나서 행한다, 손은 키보드에 있다 |
| How it looks | 강조는 예산, 거의 같음은 실수로 읽힘, 개성은 내용에, 감정은 무언가를 정해야 함, 유리는 떠 있는 층, 값은 시스템에서 |
| What it says | 이름, 오류와 빈 화면, 영어가 아닌 언어의 시스템 용어 |
| Seeing it | 실제 창을 찍어야 보인다, 무엇을 잣대로 볼 것인가 |
| What a finished-looking app hides | 한 장의 그림이 보여 주지 않는 상태들 |
| Apple's current text | HIG 원문을 읽는 주소와 아이폰 예시의 함정 |

**기본값으로 정한 것:** 모델이 스스로 열 수 있게 둔다(`disable-model-invocation`을 쓰지 않는다). 사람과 대화하며 쓰는 스킬로 본다.

**references를 두지 않는 이유:** 새로 만들 때와 고칠 때가 같은 판단을 쓰므로 한 갈래에서만 필요한 내용이 없다. HIG 원문은 저작권이 Apple에 있고 저장소가 공개라 묶을 수 없으며, 묶어도 낡는다. 같은 글을 담은 공개 JSON 주소를 본문에 적었고 2026-12-25에 `sidebars.json`이 200으로 응답하는 것을 확인했다.

**코드를 두지 않는 이유(Model over machinery):** 창을 찍는 일은 시스템 명령 `screencapture` 한 줄이고, 찍은 그림을 보고 판단하는 것은 모델의 일이다. 모델이 모르는 것은 "창 없이 그리면 디자인이 안 보인다"는 사실뿐이라 한 줄로 충분하다. 따라서 CLI 명령 표면, `scripts/`, `data/`, 구조 시험은 없다.

**UI Kit을 뺀 근거:** 이 맥(macOS 26.5)에서 재 보니 버튼 높이 16/20/24/28/36, 글자 크기 26/22/17/15/13, 시스템 파랑 #0088FF·빨강 #FF383C, 보조 글자색 50%/55%가 모두 시스템 API가 돌려주는 값과 같았다. 구분선 색처럼 다른 것도 있었다. 값 표를 주면 클로드가 그것을 베껴 컨트롤을 직접 그리기 쉽고, 그러면 다크 모드·대비 증가·강조색·다음 macOS를 따라가지 못한다. 본문에는 "값은 시스템에서 온다"는 원칙만 남겼다.

리퀴드 글래스도 같다. UI Kit의 유리는 그림자 9개와 반투명 색, 흐림을 겹친 그림이라 코드가 될 수 없다. 반면 `NavigationSplitView`, 툴바, `GlassEffectContainer`, `.buttonStyle(.glass)`만 쓴 작은 앱을 이 맥에서 띄워 찍자 사이드바·툴바·떠 있는 버튼에 진짜 유리가 나왔다. 저절로 오지 않는 것은 어디에 쓸지의 판단이라 본문의 유리 항목을 둘로 늘렸다. 웹 기술로 만든 앱에는 유리가 저절로 오지 않는다.

## skill-maker의 틀을 어떻게 지켰나

구현 세션은 PR 1을 올리기 전에 `skill-maker`를 `Skill`로 열어 「When the skill is done」과 이 표를 대조한다.

| 틀의 요구 | 이 스킬에서 |
|---|---|
| Principle over rail | 줄마다 이유나 사실을 적고 "언제 이렇게 하라"는 절차를 두지 않았다. 예외가 있는 원칙에는 예외를 가르는 사실을 붙였다(보내기, 메뉴 막대 전용 앱, 행 안의 체크 상자) |
| Interface over document | HIG의 수치·메뉴 순서·부품 규칙을 옮기지 않고 원문 주소를 적었다. 색과 크기는 시스템에 묻게 했다 |
| Model over machinery | 번들 코드가 없다. 모델이 모르는 사실 한 줄로 충분하다 |
| For the model, not the maintainer | 출처·실험·모델 이름은 이 계획과 커밋에만 있다 |
| Dense | 모델이 이미 아는 조언과 옹호 문장을 뺐다 |
| Colleague over autopilot | 사람의 몫(목적, 대상, 담을 것, 감정, 기능을 뺄지), 되돌리기 비싼 것(구조), 결과가 보여 주지 않는 것, 손으로만 아는 것(움직임의 느낌)을 사실로 적었다. "먼저 물어라" 같은 일반 지시는 두지 않았다 |
| 완료 기준 | 변경이 닿는 상태마다 실제 창을 보았고, 닿는 조작 경로를 써 보았고, 결과가 앱의 결정에서 여전히 따라 나온다 |
| 다른 모델 계열의 검토 | Gemini가 초안, 완성본, 마지막에 새로 쓴 문장(유리 두 항목과 완료 기준 등)을 각각 검토했다. 마지막 검토의 지적 다섯 건은 모두 반영했다 |
| 본문 전체의 승인 | 부록의 전문을 이 계획의 승인으로 받는다 |

틀에서 벗어난 것은 하나다. 틀은 기본 모델과의 대조 실행으로 모델에게 부족한 것을 찾으라고 하지만, 성진의 결정으로 하지 않았다. 대신한 근거와 그 한계는 「불확실한 것」에 있다.

## 각 판단이 자리를 얻은 근거

기록용이다. 스킬 본문이 아니라 이 파일과 커밋에 남긴다. 원자료는 HIG와 WWDC 디자인 세션 대본 20여 편이며, HIG가 결론만 적은 판단의 이유가 대본에 있었다.

| 판단 | 속성 | 근거 |
|---|---|---|
| 하나의 결정, 요소마다 묻기 | Principle over rail | 성진의 "무난하다", "말하기 어렵다". WWDC26 250(의도), WWDC18 801("nothing random about it"), 작업자 둘의 독립 결론 |
| 명사·기능 목록은 결정이 아님, 첫 배치가 묶음 | Principle over rail(모델 기본값 교정) | "무엇을 뺄지 모른다". WWDC26 227(에이전트가 기능을 짐작하고 첫 안에 묶임), WWDC18 802(익숙한 패턴이 새 문제를 가림) |
| 창 안과 밖, 메뉴 막대가 창을 비워 줌 | Principle over rail | HIG the-menu-bar, WWDC19 809, WWDC17 802(단순함과 가시성의 맞바꿈), WWDC26 250("Simple is not minimal") |
| 되돌리기와 확인 | Principle over rail | HIG alerts(드물고 되돌릴 수 없는 일에만 경고)·undo-and-redo·feedback |
| 평범함과 새로움, 이미 쓰는 앱 고치기 | Principle over rail | WWDC17 802(겉은 같고 다르게 움직이는 수도꼭지, 기존 앱 변경), WWDC26 251 |
| 설정, 효과, 기능 대 완성 | Principle over rail | HIG settings·motion·dark-mode, WWDC18 801 |
| 맥의 네 가지 | Principle over rail(모델 기본값 교정) | "맥앱 같지 않다". HIG designing-for-macos·windows·focus-and-selection·launching, WWDC19 809 |
| 강조 예산, 거의 같음, 개성은 내용에, 감정 | Principle over rail | "무난하다", "마감이 거칠다". WWDC25 356·359, WWDC26 250·251, WWDC18 801(벽 패널의 고르지 않은 틈), HIG branding·layout |
| 유리 두 항목 | Principle over rail | HIG materials, WWDC25 219(유리는 떠 있는 층에만, 유리 위에 유리 금지, 두 변형의 조건)·310(사이드바 안의 재질 뷰가 유리를 막음, 유리는 유리를 비추지 못함), 위의 실측 |
| 값은 시스템에서 | Interface over document | HIG color, UI Kit과 시스템 값을 비교한 실측 |
| 말 | Principle over rail | HIG writing, WWDC26 290. `.loctable`은 이 맥에서 확인 |
| 창을 직접 찍기 | Model over machinery | 같은 창을 세 방법으로 그린 실측: `cacheDisplay`는 흰 화면, `ImageRenderer`는 금지 표시, `screencapture -l`만 유리와 비활성 모습이 나옴. 다른 창에 완전히 가려도 찍힘 |
| 그림이 숨기는 것, 사람의 몫 | Colleague over autopilot | HIG windows·accessibility·dark-mode, WWDC26 227, 작업자 둘의 목록 |

## 단계와 완료 판정

파일을 바꾸는 단계가 3개 이상이므로 `TaskCreate`로 트래커를 열고 아래 판정을 그대로 적는다.

0. **출발점 맞추기.** 로컬은 이미 `main`이고 PR #1까지 들어 있다. `git pull --ff-only`로 확인하고 `gh repo rename Agentic-AppDesign --yes`로 저장소 이름을 바꾼 다음 `feat/app-design` 브랜치를 판다. README의 설치 명령이 새 이름을 쓰므로 이름을 먼저 바꾼다. 이전 계획 파일 `261225_Apple 디자인 가이드 md 저장과 레포 연결.md`는 이미 커밋돼 있으니 건드리지 않는다. 완료: `git remote get-url origin`이 새 이름이고, `git status`에 이 계획 파일만 새 파일로 보인다.
1. **스킬(PR 1, `feat: 맥앱 디자인 스킬 app-design 추가`).** `git rm -r .claude/skills/frontend`로 빈 스킬을 폴더째 지우고(남은 빈 폴더도 지운다), 부록의 전문으로 `.claude/skills/app-design/SKILL.md`를 만든다. 이 계획 파일을 함께 커밋한다. 근거와 버린 대안은 커밋 본문에 요약한다. 머지하기 전에 다른 폴더에서도 쓰이도록 형제 스킬들처럼 `ln -s "/Users/seongjin/Coding/Agentic Frontend/.claude/skills/app-design" ~/.claude/skills/app-design`로 연결하고 발동까지 확인한다. 전역 CLAUDE.md는 고치지 않는다. 완료: 아래 「검증」 1~6, 8을 통과하고 squash 머지됐다.
2. **공개 문서(PR 2, `docs: 공개용 README와 기여 안내, 라이선스 추가`).** `README.md`, `CONTRIBUTING.md`, `LICENSE`. 내용은 아래. 완료: 「검증」 7, 8을 통과하고 squash 머지됐다. 설치 명령은 PR 1이 머지된 뒤라야 새 스킬을 찾는다.
3. **GitHub 공개 정보와 릴리스.** `gh repo edit`로 디스크립션과 토픽을 넣고, PR 2가 머지된 뒤 `gh release create v0.1.0 --target main`으로 릴리스한다. 완료: `gh repo view --json visibility,description,repositoryTopics`가 `PUBLIC`과 아래 내용을, `gh release view v0.1.0`이 노트를 보이고, 태그가 PR 2의 커밋을 가리킨다.
4. **로컬 폴더 이름(성진이 직접).** 구현 세션은 폴더를 옮기지 않는다. 지금 세션의 작업 폴더와 기록이 끊기기 때문이다. 모든 일이 끝난 뒤 최종 보고에 아래 명령을 그대로 싣고, 이 폴더에서 연 Claude Code 세션을 모두 닫고 터미널에 붙여 넣어 달라고 한다. 세션 기록·메모리 폴더와 두 심볼릭 링크를 함께 옮긴다. 옮길 자리에 이미 같은 이름이 있으면 멈춘다.

   ```bash
   cd ~/Coding && O=~/.claude/projects/-Users-seongjin-Coding-Agentic-Frontend N=~/.claude/projects/-Users-seongjin-Coding-Agentic-AppDesign && [ ! -e "Agentic AppDesign" ] && [ ! -e "$N" ] && mv "Agentic Frontend" "Agentic AppDesign" && mv "$O" "$N" && ln -sfn "$N" "Agentic AppDesign/.claude/histories" && ln -sfn "$HOME/Coding/Agentic AppDesign/.claude/skills/app-design" ~/.claude/skills/app-design && ls ~/.claude/skills/app-design/SKILL.md "Agentic AppDesign/.claude/histories/memory" >/dev/null && echo 완료
   ```

   옮긴 뒤 옛 세션을 `--resume`으로 이어 여는 것까지 되는지는 확인하지 않았다. 이 사실도 함께 알린다.

## 공개 문서의 내용

문체와 구성은 `~/Coding/Agentic Hancom/README.md`, `~/Coding/Agentic SNS/README.md`, `~/Coding/subagent in claude/CONTRIBUTING.md`를 참고한다. 모두 영어다.

- **README.md**: 한 문장 소개, 무엇이 달라지는지(하나의 결정, 원칙이 부딪힐 때, 맥다움, 실제 창 보기), 설치(`npx skills add tjdwls101010/Agentic-AppDesign`와 복사·심볼릭 링크), 쓰는 예(새 앱, 기존 앱 고치기, "왜 어색한지" 묻기), 다루지 않는 것(웹페이지, 아이폰 전용 앱), 저장소의 다른 것(`scripts/hig_sync.py`는 관리자가 HIG를 로컬로 받는 도구이고 스킬은 쓰지 않는다), 한계, 라이선스. **Apple과 무관한 비공식 프로젝트**이며 HIG 원문을 담지 않는다고 밝힌다. 한계에는 스킬을 쓴 결과와 쓰지 않은 결과를 비교하지 않았다고 그대로 적는다. 효과를 수치나 단정으로 주장하지 않는다.
- **CONTRIBUTING.md**: 저장소 구조, 본문의 줄이 자리를 얻는 기준(모델이 그 줄 때문에 다르게 행동하는가, 상황별 규칙이 아니라 이유와 사실, HIG를 옮기지 않기, 취향을 정하지 않기), 근거는 본문이 아니라 커밋과 PR에 적기, 확인 방법(`claude plugin validate --strict .claude/skills`, `python3 -m pytest tests`), Apple 저작물을 커밋하지 않기.
- **LICENSE**: MIT, `Copyright (c) 2026 tjdwls101010`(Agentic-Hancom과 같은 표기).
- **디스크립션**: `Claude Code skill that gives Claude an Apple-style designer's judgment for Mac apps: what to leave out, what makes it feel native, and how to see whether it is finished. Unofficial.`
- **토픽**: `agent-skills` `ai-agent` `claude-code` `claude-code-skills` `claude-skills` `macos` `mac-app` `app-design` `ui-design` `human-interface-guidelines` `swiftui` `appkit`
- **릴리스 v0.1.0**: 무엇이 담겼는지, 확인한 것과 확인하지 않은 것, 설치 링크. 태그는 PR 2가 머지된 main에 단다.

## 검증

`skill-maker` 「When the skill is done」을 옮긴 것이다.

1. `claude plugin validate --strict "/Users/seongjin/Coding/Agentic Frontend/.claude/skills"`가 종료 코드 0이다(초안은 스크래치패드에서 통과했다).
2. SKILL.md가 부록과 글자 그대로 같다(`diff`). 성진이 이 계획을 승인한 것이 본문 전체의 승인이므로 구현 중에 본문을 바꾸지 않는다. 틀린 사실을 발견하면 고치지 말고 보고에 적는다. 예외는 5에서 발동이 어긋났을 때의 `description`뿐이며, 부록에도 똑같이 반영하고 바꾼 글과 시험 결과를 PR과 보고에 적는다.
3. 본문의 사실을 다시 확인한다. HIG JSON 주소가 `sidebars`, `the-menu-bar`, `materials`에서 200과 본문을 준다. `plutil -convert json -o - /System/Applications/Preview.app/Contents/Resources/Localizable.loctable`의 `ko`에서 "Hide Sidebar"가 "사이드바 가리기"다. 둘 다 계획 중에 확인했다.
4. 스킬 폴더에 SKILL.md 외의 파일이 없고, 본문에 `.tmp`, 성진의 이름, 출처·실험 기록이 없다.
5. 새 세션에서 발동을 본다. `mktemp -d`로 만든 빈 폴더에서 `claude -p "<요청>" --model claude-opus-5-6 --permission-mode dontAsk --output-format stream-json --verbose`를 돌린다. `init` 이벤트의 `skills`에 `app-design`이 있고, "SwiftUI 맥앱에 설정 창을 추가해줘"와 "이 맥앱 화면이 왜 어색한지 봐줘"에서는 `Skill` 도구가 `app-design`으로 불리며, "회사 랜딩 페이지 만들어줘"에서는 불리지 않는다. 이것은 결과물의 품질 비교가 아니라 열리는지만 보는 확인이다.
6. `python3 -m pytest tests`가 통과한다(기존 HIG 스크립트가 그대로인지 확인).
7. 임시 폴더에서 `npx -y skills add tjdwls101010/Agentic-AppDesign --skill app-design --agent claude-code --copy -y`를 실행해 SKILL.md가 그 폴더에 설치되는지 본다(전역 `-g`는 쓰지 않는다). 비대화형으로도 실패할 때만 README에서 그 방법을 뺀다.
8. `git ls-files`에 `.tmp/`와 Apple 원문이 없다.

## 검토에서 반영한 것과 반영하지 않은 것

Gemini(`gemini-4-neon`, medium)와 Claude(`claude-opus-5-6`, medium)가 본문과 계획을 따로 검토했다.

- **고친 것:** Return 키(파인더에서는 이름 바꾸기라 다른 앱에서 틀림), 되돌릴 수 없는 일마다 묻게 만들던 문장(채팅의 보내기까지 막음), 앱 강조색을 금지로 읽히던 문장, 창 복원이 시스템 설정을 따라야 함, 메뉴 막대 전용 앱의 예외, 유리 뒤로 내용이 지나가야 함, 창 모서리 반경은 고정값이 아님, 앱 밖에서 창 번호를 얻는 법, 지연과 끊김은 잴 수 있음, 행 안에 있어도 되는 컨트롤, 모델이 이미 아는 오류 문구 조언 삭제. 고친 뒤 앞의 검토를 모르는 새 Gemini 작업자가 다시 보고 찾은 세 건(AppKit 모서리 API의 역할, Undo의 범위, 연결과 발동 확인을 머지 앞으로)도 반영했다.
- **반영하지 않은 것:** 두 검토 모두 여덟 원칙의 이름과 괄호 표시를 빼자고 했다. 이 스킬의 목적이 그 원칙을 판단으로 바꾸는 것이고 비용이 몇 단어라 남겼다. Gemini는 설정 메뉴의 위치와 마지막 창을 닫을 때의 종료 규칙을 넣자고 했으나, 모델이 이미 아는 HIG 지침이라 넣지 않았다.

## 불확실한 것

- 대조 실행이 없으므로 "모델의 기본값"이라고 쓴 부분은 실측이 아니다. 성진이 고른 아쉬움 네 가지와, 자료를 따로 읽은 세 분석이 일치한 데 근거한 추론이다. 대상 모델은 `claude-opus-5-6`이다.
- 본문 승인은 여러 실제 세션에서 잘 작동한다는 증거가 아니다. 성진이 맥앱을 만들며 "이건 아니다" 싶은 결과가 나오면 그 사례가 다음 개정의 가장 좋은 근거다.
- 창 그리기 실측은 macOS 26.5, SwiftUI `NavigationSplitView` 창 하나에서 했다. macOS 27에서는 확인하지 않았다.

## 부록: SKILL.md 전문

아래 코드 블록 안쪽이 파일 내용 전부다.

````markdown
---
name: app-design
description: "Design judgment for Mac apps: what an app is for, what its window leaves out, how it looks, behaves and reads, and when it is finished. Use before designing, building or changing anything a person sees or operates in a macOS app — a window, toolbar, sidebar, menu, settings, dialog, empty or error state, wording, motion — in SwiftUI, AppKit, Catalyst, Tauri, Electron or anything else, even when the request names only a feature, and when a Mac app looks bland, cluttered, unfinished or not Mac-like. Triggers include: 맥앱, macOS 앱, 앱 디자인, 앱 화면, 창, 툴바, 사이드바, 메뉴 막대, 설정 화면, UI 다듬기, 애플답게, Mac app design. Not for web pages, apps only for iPhone or iPad, or app code that changes nothing a person sees or operates."
---

# Designing Mac apps

## One decision, carried through

- What separates a designed app from an assembled one is agreement between its decisions. Taking the most defensible option at each step gives an app whose every part passes review and which has no point of view, because nothing in it was given up for anything else. When someone calls an app bland, or finds nothing wrong with it and still does not like it, this is often the cause.
- A designer settles first what the app is for: whose moment, and the one thing it has to do better there than whatever they use now. That one decision then settles things that look unrelated: which view gets the space, how large the window opens, what the empty state says, which control is prominent, what is absent.
- So every element can be asked which decision it follows from. "Apps usually have this" is not an answer, and the elements that have no other are where the blandness is.
- The nouns of a request, a feature list and a data model are not that decision. Laid out evenly they give each entity a sidebar item, each field a row and each function a button, which shows people the schema instead of their task.
- The first layout to come to mind anchors all the later ones. Sidebar, list and detail answers one situation, many collections to browse; a timer, a canvas, a player, a converter or a menu bar utility has a different shape. Structure is also what costs most to change once screens stand on it, so an alternative with a different structure is worth most before the first one is built.
- What the app is for, who it serves, what it contains and the feeling it should leave belong to the person. The code and the request often show them; where they do not, a wrong guess here is wrong everywhere.

## When principles pull apart

Purpose, agency, responsibility, familiarity, flexibility, simplicity, craft and delight can each justify opposite choices; a fact about the case decides between them.

- **In the window or out of it** (simplicity, agency): how often it is needed, and whether not seeing it leads to a wrong decision. Everything visible charges attention to the people who do not need it now. On the Mac, out of the window is not out of the app: the menu bar carries every command, the rare ones too, dimmed when they do not apply, and that is where people look to learn what an app can do. This is what frees the window to hold the work. An app that lives only as a menu bar extra has no such menus on screen, so its own menu or panel has to reach everything, Settings and Quit included. Simple is not minimal, though: status that a decision depends on, once hidden, makes a window that looks cleaner and works worse, and sometimes the simpler design is the one with more in it.
- **Ask or act** (responsibility, agency): whether the app can put everything back. If it can, it acts, and Undo covers the change and names it, because a dialog charges every correct action for one rare mistake, and people who see dialogs often dismiss unread the one that mattered. An effect the app cannot take back is worth the interruption when it is uncommon or larger than the person may realize: erasing a library, paying, writing to a whole list of people. Where the irreversible act is the routine one, as Send is in a chat, the click was the decision, and a moment to take it back serves better than a question.
- **Ordinary or new** (familiarity, purpose): whether this element is what the app exists to do better. There a new form is worth learning, and it has to look as new as it behaves, since a control that looks standard and acts otherwise is worse than either. Everywhere else a difference costs relearning and buys nothing: a restyled sidebar or settings window reads as broken, not as branded. A custom control also owes everything the standard one gave: keyboard, focus, VoiceOver, disabled and pressed states, the inactive window.
- **Setting or default** (flexibility, simplicity): whether people's needs differ, or the design is undecided. Indecision gets a default. What System Settings already governs, such as appearance, accent color, motion and contrast, the app follows; its own switch for one of them tells people the system's does not apply here, which only the content can justify, as a dark surround does for judging photos.
- **Effect or stillness** (delight, purpose): how often it is met. What people do a hundred times a day is immediate and nearly motionless; a rare moment that matters to them can carry character. Motion earns its place by showing where something came from or went, and if turning on Reduce Motion loses meaning, the effect was carrying what something else should.
- **One more feature or a finished one** (purpose, craft): whether it can be finished in all its states. A feature that cannot costs more than it gives, because one rough corner lowers trust in the results of the rest; the person can only choose to cut it if they hear that.
- **Better or known**, in an app people already use: they hold a model of how it works, and names and places they have learned are part of the product. A change to those owes them a clear gain, not a design that is only better in the abstract. A local change also joins decisions the app has already made; one that is right by itself and disagrees with them takes away what made the app feel whole. When what the person noticed comes from the structure, a patch where they noticed it leaves the cause.

## What makes it a Mac app

- A window is one of many, open for hours beside other apps, and it belongs to the person. Its size, position, selection, scroll and open items are their arrangement: they survive a relaunch through the system's own restoration, which obeys the person's setting for closing windows on quit, as anything written by hand has to; what would show something private stays closed. Several windows share the screen, so the frame stays neutral and color belongs to the content. An app may declare an accent color, which the system uses for selection and controls until the person chooses one of their own; a selection painted by hand ignores that choice and the inactive window.
- Space is for seeing relations at once. A phone shows one step at a time because it must; carried over, that habit gives pushes, sheets over the thing being discussed, a centered column of large cards and full-width buttons. With a pointer and a wide window, a list beside its detail, or an object beside its inspector, asks for fewer decisions than two sparse screens.
- Select, then act. The selected object is the subject of the sentence, and the menus, shortcuts, toolbar, context menu, drag and inspector are verbs that all reach the same object, or all of them when several are selected. An app feels native when they agree. Row buttons or hover as the only way to an action, single selection in a list of things people handle in bulk and shortcuts that ignore the selection are the web's habits; a control that shows its row's own state, such as a checkbox or a stop button, belongs in the row. A surface with no lasting objects, such as a timer, has no subject to select.
- Hands stay on the keyboard: focus lands somewhere useful when a window opens, when a sheet closes and when the selected item is deleted, the arrows and typing a name move the selection, and Escape leaves what is temporary. Return does what it does in the Mac app nearest in kind: it renames in the Finder, opens in Mail and presses the default button in a dialog.

## How it looks

- Emphasis is a budget. Position, space and grouping come first; where they already say it, a box, a tint, an icon or a caption says it twice. A card around every section, an icon on every label and a subtitle under every heading spend on everything, so nothing leads. One thing leads mostly because the rest is quieter.
- Nothing is almost the same. Two gaps, sizes, radii or weights that differ slightly read as a mistake: they are equal, or clearly different for a reason. A shape inside another follows its curve, inner radius being the outer less the padding between them, and a symbol is centered by eye when the geometric center looks off. A window's own radius varies with its toolbar, so near its corners a shape takes its curve from the system (`ConcentricRectangle` in SwiftUI) or stays clear of the corner through a corner-adapted layout region (`NSView.LayoutRegion` in AppKit), rather than following a number.
- Character lives in how the app shows its own subject: the form its content takes, its words, its icon. Rows of title and date are generic where the subject has a form of its own, as the moon has a month of phases and a recording has a waveform, and that view is where custom drawing repays the effort. A gradient, a glow, a tinted card or a hero header could move to any other app unchanged, which is how to tell decoration from character.
- A feeling counts once it decides something. "Calm" changes density, wording, pace and what is left out; if the interface would be the same without the word, it decided nothing. It steps back where it would blur a fact: an error, money, a loss.
- Glass marks the layer of controls that floats above the content, and it has little look of its own: it bends and takes color from what passes beneath. So an app gets the Liquid Glass look mostly from its content, running edge to edge under the toolbar, the sidebar and a few floating controls. Over a plain ground there is nothing to bend, and rows, cards or whole panels turned to glass blur what is control and what is content. System toolbars and sidebars bring it; a background painted on the bar or sidebar itself, or an older material view inside it, blocks it.
- A custom control earns glass by floating over content and mattering most there. What sits on glass is a translucent or vibrant fill, not more glass and not an opaque patch. Neighboring pieces go in one container (`GlassEffectContainer`, `NSGlassEffectContainerView`), because glass cannot sample glass and separate pieces come out inconsistent. Tint carries meaning — the primary action, an active state, a destructive act — and once everything has it, it marks nothing. The clear variant does not adapt to what is behind it, so it needs rich media beneath, content that can bear a dimming layer, and bold, bright labels on top; the regular one fits everywhere else.
- Values come from the running system, not from memory or a UI kit: semantic colors, text styles, control sizes, standard spacing. A copied number is right for one appearance of one release and misses dark, increased contrast, the person's accent color and the inactive window. In an app built on web technology none of this arrives by itself; each is work to do or a gap to name.

## What it says

- A name says what people get, not how the system works, and one thing keeps one name through its button, menu item, window title, undo and error. A control that needs a sentence of explanation usually points to a fault in the control or in the structure.
- In a language other than English, the words people know are the system's own. Apple's apps carry theirs in `/System/Applications/*.app/Contents/Resources/*.loctable`, binary property lists keyed by language that `plutil -convert json -o -` prints, so "Hide Sidebar" in Korean is 사이드바 가리기. Title-style capitalization is a rule of English.

## Seeing it

- A passing build and the source show nothing of the design. Drawing the view offscreen (`cacheDisplay`, `ImageRenderer`) leaves out glass and can return a whole window blank or as a placeholder. The window itself is what `screencapture -x -o -l<window number>` captures, even behind other windows, once the terminal running it has Screen Recording permission; the number is `kCGWindowNumber` in `CGWindowListCopyWindowInfo`, matched on the app's process ID, or `NSWindow.windowNumber` inside the app. A window that is not key is captured in its inactive look. The rest of the screen, and the windows of other apps, hold the person's own data.
- At the size people see it, what the eye meets first is either what the app is for or a fault in the structure, and polish below a fault in the structure is spent on something that will change. A defect that survives changes of color, size and spacing is usually there too.
- Nearly every revision beats the one before, so the last version is a poor bar. The bar is the decision the app rests on, and the best app people have for the same job.
- A designer finds most faults by doing the app's main task from launch, with content as uneven as real content is; tidy samples fit whatever layout they were written for.

## What a finished-looking app hides

A picture shows one size, one appearance, one moment and friendly data. Which of these matter depends on what changed:

- Data: none, one, thousands; long names and other languages; a missing image; the selected item deleted.
- Time: first launch and relaunch; slow, failed and cancelled work; the same key pressed fast; an animation interrupted.
- Window: inactive, smallest, very wide, full screen; a second window on the same data.
- The person's settings: dark, Increase Contrast, Reduce Motion, Reduce Transparency, another accent color, scroll bars always shown.
- Reach: keyboard alone, VoiceOver, right-click, multiple selection, drag out; menu items enabled only when they apply; Undo covering every edit that can be reversed.
- Absence: a command that exists nowhere leaves no trace.
- Feel: slow launches, late responses and dropped frames show in no picture but can be measured, with as much data as people will really have. Whether motion and response feel right only a hand on the app can tell, and that is the person's.

A change is ready to hand over when the running window has been seen in the states the change touches, the keyboard, Undo, VoiceOver and timing paths it touches have been exercised, and what it shows and does still follows from the decision the app rests on. What has not been seen or tried is not known to work, whatever the build says.

## Apple's current text

The Human Interface Guidelines change with each release and may be newer than what you remember. Their pages render by script, so a plain request returns no text, but `https://developer.apple.com/tutorials/data/design/human-interface-guidelines/<page>.json` (`sidebars`, `the-menu-bar`, `materials`) holds the same content. Many of their examples are of iPhone: tab bars, actions along the bottom edge and thumb reach do not carry over, and a Mac window's bottom edge is often off the screen.
````
