# Agentic AppDesign

**A Claude Code skill that gives Claude an Apple-style designer's judgment for Mac apps.** It covers what an app is for, what to leave out of its window, what makes it feel native, and how to see whether it is finished.

> [!NOTE]
> This is an unofficial project. It is not affiliated with or endorsed by Apple, and it does not contain the text of Apple's Human Interface Guidelines.

Ask a capable model for a Mac app and each part tends to be reasonable, while the whole is bland: every feature on screen, everything equally loud, a web page in a window. `app-design` does not answer that with a list of rules. It gives Claude the reasons a designer decides by, so it can reach a decision in cases nobody wrote down.

## What it brings

- **One decision, carried through.** Settle what the app is for, then let that decide the layout, the window, the wording and what is absent.
- **What decides when principles conflict.** Hide it or show it, ask or act, familiar or new, a setting or a default, motion or stillness.
- **What makes it a Mac app.** Windows that belong to the person, a menu bar that carries every command, selecting before acting, hands on the keyboard.
- **Looking at the real window.** Offscreen rendering can return a blank picture and leaves out Liquid Glass, so Claude is told how to capture the running window, and what one picture still hides.

The whole skill is one file: [`SKILL.md`](.claude/skills/app-design/SKILL.md).

## Install

```sh
npx skills add tjdwls101010/Agentic-AppDesign
```

Or clone it and link the skill, so that `git pull` updates it:

```sh
git clone https://github.com/tjdwls101010/Agentic-AppDesign.git
mkdir -p ~/.claude/skills
ln -s "$PWD/Agentic-AppDesign/.claude/skills/app-design" ~/.claude/skills/app-design
```

You need [Claude Code](https://claude.com/claude-code). To let Claude look at your app's window, give your terminal Screen Recording permission in System Settings.

## Use

Claude opens the skill by itself when the work touches what people see or operate in a Mac app. You can also call it with `/app-design`.

- "Build a Mac app that keeps track of my film negatives."
- "Add a settings window to this app."
- "Something about this window feels off. What is it?"

It applies to any Mac app, whether built with SwiftUI, AppKit, Catalyst, Tauri or Electron. An app built on web technology does not get system behavior such as Liquid Glass or the inactive-window look for free; the skill says so but does not teach how to rebuild it.

It is not for web pages or for apps that run only on iPhone or iPad. It has no house style: what your app is for, who it serves and how it should feel stay yours to decide.

## Limits

- **Its effect has not been measured.** Nobody has compared apps made with the skill to apps made without it. What it says about a model's habits is inference from Apple's design sessions and from the kinds of results that prompted it.
- In single trials with Claude Opus 5.6, it opened for two requests about a Mac app and stayed closed for a landing page. Other models were not tried.
- The window-capture facts were checked on macOS 26.5, not on macOS 27.

If it led Claude to a bad decision, an [issue](https://github.com/tjdwls101010/Agentic-AppDesign/issues) with the request and a picture of the result is the most useful thing you can send.

## Also in this repository

`scripts/hig_sync.py` downloads the Human Interface Guidelines to your own computer as Markdown, for people working on the skill. The skill does not use it, and the copy is ignored by git.

See [CONTRIBUTING.md](CONTRIBUTING.md) to change the skill.

## License

[MIT](LICENSE). Apple, macOS, SwiftUI and AppKit are trademarks of Apple Inc.
