# Contributing to Agentic AppDesign

This repository holds one skill, `app-design`, written as a single file of judgment for Mac apps. The most useful contribution is a case: what you asked for, what Claude made with the skill, and why the result was wrong.

## Layout

```
.claude/skills/app-design/SKILL.md   the skill, all of it
.claude/plans/                       decisions, evidence and rejected alternatives (Korean)
scripts/hig_sync.py                  downloads Apple's guidelines for maintainers; the skill never uses it
tests/                               tests for hig_sync.py
```

## What earns a line in SKILL.md

Judge a line by whether Claude acts differently because of it.

- **A reason or a fact, not a rule for one situation.** "Always confirm before deleting" fails the first time Undo exists. "A dialog charges every correct action for one rare mistake" decides that case and others.
- **Not something Claude already knows.** Metrics, menu order and component rules belong to Apple's guidelines, which the skill points to instead of copying. Copies go stale.
- **Not a matter of taste.** Palettes, fonts and favorite styles belong to the person making the app.
- **True on a current Mac.** Check a claim about the system by running it, and say on which macOS version.
- **Written for the model.** Sources, experiments and history go in the commit and the pull request, not in the skill.

Removing a line that changes nothing is as welcome as adding one. If a line corrects a habit of the model, name the model you saw it in, because a newer one may not need it.

## Checking a change

```sh
claude plugin validate --strict .claude/skills
python3 -m pytest tests
```

If you changed the `description`, also check in a new session, in an empty folder, that the skill opens for a request about a Mac app and stays closed for one about a web page.

In the pull request, say why the change is needed, what you ran and what you did not check.

## Apple's material

Do not commit Apple's text, images or design files. `scripts/hig_sync.py` writes its copy to `.tmp/`, which git ignores. Link to Apple's page, and quote only as much as an explanation needs.
