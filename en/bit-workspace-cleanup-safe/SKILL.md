---
slug: bit-workspace-cleanup-safe-en
version: 1.0.0
displayName: BIT · Workspace Cleanup (Safe)
summary: "Safe workspace cleanup: when it applies and how it runs — inventory first, act second."
license: MIT
description: "Safe workspace cleanup: when it applies and how it runs — inventory first, act second."
name: bit-workspace-cleanup-safe-en
author: BIT Skills
---
# Workspace Cleanup (Safe)

## Quick start

**Prerequisite**: Python 3, no third-party dependencies.

```bash
python scripts/cleanup_workspace.py --workspace "/path/to/your/project"          # report only
python scripts/cleanup_workspace.py --workspace "/path/to/your/project" --force  # execute after review
```

**Typical case**: a project has piled up hundreds of MB of browser profile leftovers, render scratch images and debug logs → run the dry-run first, review the list, then `--force`; only clear artifacts older than 7 days → add `--days 7`. Ground rules: only profile leftovers and expired render output are ever deleted; debug scripts and debug logs are archived, never deleted; user deliverables are always kept; dry-run mode never deletes anything.

**Fastest path**: run the dry-run first — the script lists what would be deleted and how much space it frees. Add `--force` only after the list checks out.

## When it applies

Project workspaces for slides / reports / diligence decks accumulate:

- **Exploding root directories** (hundreds of flat files). Every directory listing and file search drags through the junk and slows responses down.
- **Browser profile leftovers**. Rendering slides with Playwright / headless Edge **creates an ~11 MB profile directory per render** (with `Default`, `Local State`, `Crashpad` inside). Names look like `_sp1_0`, `_sp2_0`, `_ep`, `_prof_<timestamp>`, `_epfix_p13`. A two-month deck project easily accumulates 2 GB+.
- **Mixed intermediates**: debug scripts (`_fix_p6v3.py`), snapshots (`_S_before_*.json`), logs (`_gaps_log2.txt`), render checks (`_p13_check_*.png`).
- **History backups eating disk**. Eighteen versions of a 125 MB deck is 2.2 GB.

## As a recurring task

Cleanup works well as a scheduled job (e.g. Monday mornings). **The task prompt must include**:

- Full script path and the absolute path of the Python interpreter
- The two-step instruction: **dry-run first, `--force` second**
- The script's built-in safety boundaries
- Reporting requirements (≤5 lines, including any skipped-with-warning items)
- On errors: report only, do not improvise fixes

Example schedule: `FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=30` (Mon 09:30).

> **Free edition**: includes the core capability. The PRO edition adds 5 exclusive chapters. Free edition: `bit-workspace-cleanup-safe`.
