# Lessons ledger

Started 2026-11-18. Each entry records something that went wrong once, the rule that now prevents it, and where that rule is enforced. [DECISIONS.md](DECISIONS.md) records choices; this file records failures. Entries are append-only: never renumber or delete one. When an entry's enforcement changes, update its "Enforced by" line and date the change.

Cite an entry by its ID (`L-03`) in commit messages, test names, hook messages and reviews that touch it. An entry whose "Enforced by" says "none yet" is an open item, not a fixed one.

## L-01: Repository visibility drifted from the documented policy

- **What happened:** repository visibility did not always match the documented policy. Since D-PLAN.58 the public repository starts from one reviewed baseline.
- **Symptom to search for:** a planning document, handoff or cohort-only material in a public repository or its history.
- **Rule:** nothing in the six categories of the [public-content rule](../DOCUMENTATION.md#public-content-rule) enters any repository, commit message, document or artifact. Review changes before publishing.
- **Enforced by:** owner review before publication.

## L-02: An acceptance criterion was weakened

- **What happened:** an MP1 acceptance criterion was weakened by amendment. On November 17, 2026, Chad restored the original criterion (course material, not reproduced here). The restoration is recorded in the MP1 implementation repository, which is private.
- **Symptom to search for:** a criterion that differs from the course brief without a recorded owner amendment.
- **Rule:** keep original criteria; record any explicit owner amendment beside them, and never weaken one silently.
- **Enforced by:** partly. The MP1 implementation repository's acceptance tests check the original criterion alongside the amended policy. No test yet asserts that readiness itself requires it.

## L-03: A copied workbook was used in place of the governing source

- **What happened:** on November 5, 2026, a dated copy of the scoping workbook was edited and used as if it governed. The original was restored.
- **Symptom to search for:** two planning workbooks or schedules with different numbers, or dates edited in a generated view.
- **Rule:** `project.json` is the reference schedule. XLSX, Gantt and tables are generated views; regenerate them, never edit them by hand ([DOCUMENTATION.md](../DOCUMENTATION.md)).
- **Enforced by:** `python tools/generate_schedule.py` and its check mode, and `tests/test_schedule_generation.py` in the documentation CI.

## L-04: Decision identifiers were reused

- **What happened:** a local branch reused D-PLAN.34–36 for new decisions. On November 15, 2026, they were renumbered to D-PLAN.48–50 (see the reconciliation note in [DECISIONS.md](DECISIONS.md)).
- **Symptom to search for:** one decision ID with two meanings across branches or documents.
- **Rule:** decision IDs are never reused. Take the next free number on `main` after pulling.
- **Enforced by:** none yet. Proposed: a uniqueness check for `D-PLAN.n` definitions in the documentation tests.

## L-05: Agent-tool state landed inside a repository

- **What happened:** a `cd` in an agent shell left agent-tool state folders as untracked files in a repository.
- **Symptom to search for:** untracked `.omc/`, `.omx/`, `.agents/` or `.codex/` folders in `git status`.
- **Rule:** use absolute paths instead of `cd` in agent shells. Every repository ignores agent-tool state.
- **Enforced by:** `.gitignore` in this repository (2026-11-18); other repositories keep their own ignore rules.

## L-06: A tool kit reinstalled generic skills, agents and per-prompt hooks

- **What happened:** an installed kit added generic skills, agents and a per-prompt hook; after an approved cleanup, a mirror of the old kit was staged again in a repository.
- **Symptom to search for:** new folders under `.claude/skills/`, `.claude/agents/`, `.agents/` or `.codex/`, or a `UserPromptSubmit` hook.
- **Rule:** add skills, agents and hooks only through a change Chad approves; run no kit installer or generator in these repositories.
- **Enforced by:** each repository's own ignore rules and agent instructions.

## L-07: Windows batch labels silently did nothing

- **What happened:** labels called in legacy Windows batch scripts silently did nothing.
- **Symptom to search for:** a batch label call that returns without running its body.
- **Rule:** the legacy shell TUIs get no new work; carry nothing over from them.
- **Enforced by:** no hook, since the scripts receive no new work.

## L-08: Windows text-mode temp files put CRLF into GitHub issue bodies

- **What happened:** on November 28, 2026, issue bodies for #4, #5, #11, #24, #25, #31 and #46 were edited through `gh issue edit --body-file` with a temporary file that Windows Python wrote in text mode. Every line ending became CRLF, the managed-block checksum header no longer matched, and `backlog_tracker.py` reported "Managed block has no checksum". The bodies were rewritten with LF the same day.
- **Symptom to search for:** `Managed block has no checksum` or `
` in an issue body fetched with `gh issue view --json body`.
- **Rule:** write any file passed to `gh issue edit/create --body-file` in binary or with `newline=''` (LF only), or use a bash heredoc. Run `python tools/backlog_tracker.py --output-dir reports/...` after any manual body edit.
- **Enforced by:** none yet beyond the read-only tracker check.

## L-09: Transferred issues came back to Project 3 and their references changed

- **What happened:** on November 28, 2026, the open Herd issues were transferred to the separate Herd project and removed from Project 3. Project 3's "Auto-add sub-issues to project" workflow re-added 44 children within seconds, while their parents were still on the board, and 2 parents had duplicate items that were never removed. The script recorded every removal as done. The transfers also rewrote short references in other issues: the managed blocks of #34 and #37 changed from `#26` to a fully qualified `owner/repo#26` reference, which broke their checksums. In the transferred bodies, bare `#N` now pointed at unrelated issues in the target repository. All three were found by an independent verification pass and fixed the same day.
- **Symptom to search for:** items from another repository on Project 3; `Managed block was edited outside its source` after a transfer; bare `#N` in a transferred body.
- **Rule:** when moving issues off a board, remove parents before children, delete every item including duplicates, and re-query after a wait until none remain; never trust the removal call alone. After any issue transfer, run the read-only `backlog_tracker.py` and restore changed managed blocks from the generated text. Rewrite bare references in transferred bodies to their new numbers or to `owner/repo#N`.
- **Enforced by:** none yet beyond the read-only tracker and an explicit re-query.

## L-10: A test fixture wrote to a real private file outside the repository

- **What happened:** on November 28, 2026, during SDD-05 MS-1 verification, an agent ran test fixtures by hand with `from conftest import *` instead of through the test runner. That form skips names that start with an underscore, so the autouse isolation fixture never ran, and a fixture overwrote a real private file outside the repository. The file had no backup, so Chad recreated it.
- **Symptom to search for:** a private input file outside the repository with a recent modification time after a test or probe run; a test or probe run from a shell that exports real input paths.
- **Rule:** no tool or test writes a real private input file; agents never import test fixtures outside the test runner, and every manual probe points its inputs at a fresh temporary directory first. Private input files are kept read-only and backed up by their owner.
- **Enforced by:** fixture isolation tests and the probe rule in the implementation repository.
