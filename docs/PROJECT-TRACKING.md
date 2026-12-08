# GitHub Project tracking

Project 3 is the shared execution view across the program's repositories. **This planning repository owns its planning manifest and monitor.** The repository is private, with a screened public copy at `cjosewski/ai-accelerator-plan` (D-PLAN.68); the project has been private since November 14, 2026. Linking them does not authorize publishing private planning documents or changing visibility.

## Ownership and source precedence

1. Chad's accepted scope/calendar decisions govern changes to the plan. Technical requirements, estimates and gate evidence remain owned by the SDDs and approved addenda.
2. Repository issues are authoritative for execution: acceptance work, checklists, discussion, blockers, assignees and actual completion. A project status is a live view of that work; the monitor reports inconsistencies for human review.
3. [project.json](../project.json) is the canonical reference schedule registry and reviewed automation manifest for managed project membership and Start/End dates. It maps each deliverable/gate ID explicitly to its repository issue number. Issue-number order and title matching are not schedule mappings.
4. Since November 14, `project.json` holds the adopted execution schedule from the [implementation plan](plan/IMPLEMENTATION-PLAN.md): 40 h/week on this plan, Gate 3 March 15, capstone demo April 20 and product release May 27, 2027. The November 7 reference (March 4 demo, March 21 target) is recorded in [DECISIONS.md](plan/DECISIONS.md) and [SCHEDULE.md](plan/SCHEDULE.md); earlier revisions are kept in the owner's private history. Its reference is now 37 deliverables / 672 h: D-PLAN.55 removed the six Herd rows (142 h) and D-PLAN.56 added four blog rows (32 h). The Gantt and [schedule table](generated/schedule.md) are generated views; the scoping workbook is a local, untracked export. Its dates are not a feasible forecast for the larger SDD scope. Both the prior 652 h workbook and pre-consolidation 782 h exports are not kept in this repository. An Excel experiment or manual board edit does not silently amend the approved registry.
5. The monitor compares the live project with that manifest. A drift report does not overwrite anything. Deliberate date changes must first be reconciled into the manifest, reviewed and committed before an authorized local apply.

The adopted baseline has **43 managed entries** (37 deliverables plus six gates). The strict allowlist is issues #1–44 excluding #2, #7, #14, #15, #19, #32 and #33, plus #46–48 and #280–282. #37 is the P2-07 blog (D-PLAN.56). The Herd issues belong to the independent Herd project (D-PLAN.55); #2 stays here, closed, as the historical P1-02 acceptance record, outside the baseline. Mini Project 3 is #10/P2-02, not #3 (General prerequisite, P3-08) or P1-03 (#4, Mini Project 1). New #46/#47/#48 track MP5/benchmarks/portfolio gates. The monitor is not a scheduling or capacity solver.

At initial setup the board had 43 baseline entries and retired #32. November 7 readback found #32 closed and removed from the project; preserve its history rather than re-adding it automatically. Legacy fourth-blog #37 was booked as P2-07 on November 28 (D-PLAN.56). PR #45 and other unowned items remain untouched. The allowlist excludes them from date synchronization and reports their presence without changing status, membership or state.

Four additional scope records cover reality capture/vision, AI-assisted design, the reusable AI implementation program, and visualization/digital twins/XR. Their combined **676 h** inventory is separate from the 672 h reference and the baseline SDD estimate. The owner approved their milestone-level issue population with the component backlog on November 7; creation and verified identities are handled by the separate [backlog workflow](BACKLOG.md). Their dates stay blank. `project_tracker.py`, including its `--apply`, still does not create issues or invent delivery dates.

Tracker identity is configured privately; the tracking tools require it. The manifest records date-field names, completion statuses and managed issue mappings. Validate identity and field types before any update. The maintainer owns manifest changes and action-pin maintenance; Chad owns scope/date approvals and completion decisions.

## What the monitor does

[tools/project_tracker.py](../tools/project_tracker.py) defaults to read-only operation. It checks managed issue membership and dates, and reports informational concerns such as overdue work, status/issue-state differences, unrelated items and unbooked scope. Completion interpretation comes from the manifest's configured done statuses. It never guesses a new completion state from a date.

| Exit | Meaning | Response |
| --- | --- | --- |
| `0` | No managed membership/date drift | Read any warnings; this does not certify schedule feasibility or issue acceptance |
| `1` | Managed membership/date drift | Review `summary.md` and `report.json`; decide whether to update the manifest or apply its existing approved values |
| `2` | Configuration, authentication, API or validation error | Treat the project as unchecked; resolve the error and rerun |

Mini-course entries marked `date_semantics: learning_window` have no hard individual deadline. Their End is the February 14, 2027 bootcamp-window marker (D-PLAN.51); the monitor compares that date for synchronization but does not flag the learning item overdue. Other baseline reporting is unchanged.

The monitor does not edit status, issue state/body/comments, assignees, labels, milestones or project visibility. It does not delete or archive unrelated items, rewrite retired issue #32, generate issues for addenda, or publish workspace documents. A status warning requires a person to reconcile the issue and board.

These boundaries describe **`project_tracker.py`**. The approved [backlog tracker](BACKLOG.md) separately audits source-derived issue blocks, additive `aia:*` labels, native parent/blocking links, membership and leaf engineering estimates; only its explicit local apply writes those fields. The view tool owns six named `AIA ·` views. Neither grants the schedule tracker broader write authority, and neither continuously manages human Status. All three tools default to read-only operation.

## Scheduled and manual workflow

The GitHub Actions workflows described below are not included in this repository. The **Monitor planning project** workflow runs daily at **12:17 UTC** and through **Actions → Monitor planning project → Run workflow**, selecting `main`. Local clock time varies with daylight saving time. Scheduled runs use the default branch and require the workflow to exist there; they may be delayed by GitHub, so this is a daily check rather than a real-time alert service. [GitHub schedule behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

The workflow permits only `contents: read` for its built-in token, checks out without persisting credentials, uses Python 3.12 and the standard library, and serializes runs through one concurrency group. It has no pull-request trigger or apply input. A manual run from another branch fails before the project token is used. `AIA_PROJECT_TOKEN` is exposed as `GH_TOKEN` only to the three read-only audit steps (baseline, backlog and views), not checkout, setup or summary steps.

The workflow is configured to include baseline, backlog and owned-view audits. The workflows publish **pass/fail only** (adopted under D-PLAN.58 and kept): each audit writes its full output to files on the runner, which are not uploaded, and the step logs and job summary carry only each check's result and exit code. No artifact is retained. Full reports are run locally (see [Local review and explicit apply](#local-review-and-explicit-apply)). Missing credentials or an earlier setup failure produces an explicit error and a nonzero exit code, not a successful empty result. The summary step uses `always()`; runner loss or service outages can still prevent it. Original audit failures remain workflow failures. Verify a successful run of the published revision before claiming the expanded hosted coverage.

Read failed-run notifications or inspect the Actions run list as part of the planning review; when a check fails, run the same tool locally to read its report. The workflow sends no issue comments, emails or external messages of its own. Keep full reports local; do not repost private board details to a public surface.

## Repository secret setup

An owner must add an Actions repository secret named **`AIA_PROJECT_TOKEN`** under **Settings → Secrets and variables → Actions**. Do not paste the token into an issue, chat, command argument, tracked file or this document. Use the GitHub secret entry UI or an approved secret-management process. Set an expiration and an owner/reminder for rotation.

For this user-owned project, the documented classic-token path is `read:project` for project queries plus `repo` for repository issue access. The monitor does not need the project-write `project` scope. GitHub currently lists user-owned Projects as a fine-grained-token limitation; recheck that support before replacing this authentication path. The classic `repo` scope itself is broad, even though this workflow performs reads only; protect the token and restrict who can edit/run repository workflows. [Project API authentication](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects#authentication), [token types and limitations](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#fine-grained-personal-access-tokens-limitations).

The repository's built-in `GITHUB_TOKEN` does not supply the required user-project access. `permissions: contents: read` limits that built-in token, not the separate secret's scopes. The private board needs the same authenticated access to its items and issue content. After adding or rotating the secret, run the workflow manually and check its result; the presence of a secret alone does not establish a successful connection. [GitHub authentication in workflows](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token#granting-additional-permissions).

## Local review and explicit apply

From the repository root, use an authenticated local environment with project-read and issue access. The tool accepts `GH_TOKEN`; obtain credentials through an approved credential store/session, without echoing or committing them. No dependency installation is required.

```text
python tools/project_tracker.py --output-dir reports/project-monitor
```

Read both output files and check the target project, issue mappings and proposed differences. `--config PATH` selects an explicitly reviewed manifest; `--as-of YYYY-MM-DD` changes the date used for reporting, not the managed schedule. Keep generated reports out of source commits unless intentionally reviewed for publication.

If a Windows Python installation lacks the `America/New_York` timezone database, supply `--as-of YYYY-MM-DD` using the current New York calendar date. The monitor fails clearly instead of substituting the machine's timezone. The Linux Actions runner supplies the timezone database.

Only after the manifest and proposed changes are accepted, a local operator with a separately authorized project-write credential may run:

```text
python tools/project_tracker.py --apply --output-dir reports/project-apply
python tools/project_tracker.py --output-dir reports/project-after-apply
```

`--apply` is limited to adding missing managed issue memberships and setting their manifest-managed date fields. It does not overwrite status or perform the other excluded actions above. A credential with query-only project access cannot apply changes. Configure the workflow secret without project-write scope; do not reuse a local apply credential as `AIA_PROJECT_TOKEN`. Inspect the apply result and rerun read-only verification; remote failures can leave a partial update, so do not infer all-or-nothing success from an attempted apply.

Before applying after a manual board edit, establish whether the edit was intentional. If it was approved, update the manifest first; otherwise applying the existing manifest will restore its recorded dates. Resolve invalid fields, duplicates or ambiguous mappings rather than guessing. Preserve #32 as retired Done and leave additional unbooked scope unscheduled.

Apply rechecks identity and relevant state before each mutation and stops on detected concurrent changes. GitHub's date-field mutation has no compare-and-swap precondition, so a read/write race cannot be eliminated. Coordinate a short maintenance window for deliberate synchronization; the final read verifies the result, not the absence of every intervening edit.

## Owner-started apply from Actions (D-PLAN.47)

The **Apply planning schedule to Project 3** workflow is the standing way to write the board. Chad starts each run himself: **Actions → Apply planning schedule to Project 3 → Run workflow**, branch `main`, `confirm` set to `apply`. Starting it is the approval. Claude and Codex sessions do not dispatch it; before a run, a session can produce the read-only drift report so the owner sees what will change.

The run refuses anything but `main`, an exact `apply` confirmation and a well-formed `as_of`. It checks that the generated schedule and implementation plan are current, writes a read-only drift report, applies managed memberships and Start/End dates, optionally applies source-derived backlog blocks (`backlog_blocks: true`), and reads back. The job summary and logs carry only each step's result and exit code; reports stay on the runner and are not uploaded. When the backlog apply changes the `backlog-state.json` checkpoint, the log says so without printing it: run `python tools/backlog_tracker.py --apply` locally afterwards to refresh the checkpoint, review it and commit it, or the next source change fails the checksum guard. Run the read-only tools locally for the full reports. It shares the monitor's concurrency group, so an audit and an apply never overlap. The boundaries in the section above still hold: an apply changes only what the managed manifests own.

One-time setup: add the repository secret **`AIA_PROJECT_APPLY_TOKEN`** under **Settings → Secrets and variables → Actions**, a classic token with the `project` and `repo` scopes, with an expiration and a rotation reminder. Enter it only in the GitHub secret UI. It is separate from `AIA_PROJECT_TOKEN`, which stays read-only (`read:project` and `repo`).

No environment gate is used; the typed confirmation on a manually started run is the approval. D-PLAN.47 chose this because environment required reviewers were not available for the private repository. D-PLAN.58 briefly treated the repository as public; D-PLAN.68 corrected that, so the reason stands. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments). Any repository workflow could read the repository secret, so only the owner edits workflows here.

Backup, if the workflow is unavailable: connect the local workspace folder to the Claude session through the desktop app. A session then runs the local apply above in Chad's own terminal through the device shell, using his `gh` sign-in after `gh auth refresh -s project`. Chad approves the command in the session before it runs. The credential never leaves his workstation.

Cloud sessions cannot use the GitHub GraphQL API or user-level project endpoints directly (the session proxy refuses them), which is why the write goes through Actions or the workstation.

## Maintainer checks and boundaries

- Review the report during the regular planning session and after an intentional manifest change. Use issues for actual work/evidence; use the project for visibility.
- Run the backlog and view audits alongside this baseline report. Review managed-source drift, missing issue/relationship identities and view changes without resetting human task state; follow [BACKLOG.md](BACKLOG.md) for population and interrupted-write recovery.
- Verify proposed date or membership changes against `project.json`, not legacy scratch tables. Use `tools/generate_schedule.py` and its check mode for current views. Historical generators are not kept in this repository and cannot authorize a registry change.
- The owner approved program-document consolidation into this repository on November 7; it is private, with a screened public copy since December 3 (D-PLAN.68). Follow [documentation ownership](DOCUMENTATION.md): reviewed program SDDs and companions are allowed here; private source templates, raw workstation evidence and third-party proprietary or confidential material remain outside repositories, and the [public-content rule](DOCUMENTATION.md#public-content-rule) applies to every change. Nothing is automatically copied into any public surface.
- Keep action dependencies pinned to full commits. The initial pins were checked against official release pages: [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) and [setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0). Review both the release and commit before updating.
- Adding a workflow locally does not activate monitoring. The approved files must reach `main`, Actions must be enabled, the secret must be configured, and a real run must succeed. Until then, report setup as pending rather than claiming the board is monitored.

## Board history

