---
slug: bit-personal-writing-style-builder-en
version: 1.0.0
displayName: BIT · Personal Writing Style
summary: "Extract a personal writing style from sample texts and generate a reusable style skill package."
license: MIT
description: "Extract a personal writing style from sample texts and generate a reusable style skill package."
name: bit-personal-writing-style-builder-en
author: BIT Skills
---
# Personal Writing Style Builder

Turn "my style" into a skill an AI can execute. Give it samples of your writing; it distils style dimensions and produces a standalone, shareable writing-style package.

## Quick start

**Prerequisite**: Python 3, no third-party dependencies.

```bash
# 1) put 3-5 samples in one directory (txt or md)
mkdir samples && cp my_*.md samples/

# 2) run the extraction script for style statistics
python scripts/extract_style.py samples/ --out style_profile.json

# 3) follow the framework in this file: turn the stats in style_profile.json
#    plus your own judgment into a new skill
#    output directory: my-name-writing-style/SKILL.md
```

**Fastest path**: the purer the samples (one author, one genre), the better the result. Mixing in other people's writing pollutes the statistics.

## When to use

- The user keeps writing in one personal style and has to re-explain it every time
- The user has pastel corpus and wants the AI to pick up the voice
- The user wants to imitate a genre (consulting report, newsletter, script) and has exemplars
- The output will be handed to others — the generated style package is self-contained and distributable

## Input requirements (confirm first; ask if missing)

| Item | Requirement | Why |
|---|---|---|
| Samples | 3-5 texts, one author, one genre, ≥300 characters each | fewer than 3 gives unstable statistics; mixed genres conflict on dimensions |
| Genre note | script / formal report / email / newsletter — pick one | decides which dimensions matter (spoken style values sentence rhythm; formal writing values logical connectives) |
| Style directives | optional spoken preferences (e.g. "no quotable one-liners", "use 'we' as subject") | explicit directives outrank everything; they become hard rules in the generated skill |

If samples are short or genres are mixed, ask for more material first. Never force a style package out of a bad corpus.

## Boundaries

- This skill handles style only, not fact-checking. The generated skill must say the same.
- If samples contain private material, keep only sentence patterns and word choice in the output; strip business data from quoted examples (names → A, amounts → X).
- A user's style may shift over time (early vs recent drafts). Use whichever sample the user nominates as authoritative; if none is nominated, ask — never default to the newest.

> **Free edition**: includes the core capability. The PRO edition adds 2 exclusive chapters. Free edition: `bit-personal-writing-style-builder`.
