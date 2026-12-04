# Implementation backlog operations

Chad approved full milestone-level population of Project 3 on November 7, 2026. The existing project remains the master coordination view. This runbook defines the approved population and maintenance behavior; a generated catalog or attempted apply is not evidence that a live operation succeeded. Read the apply/audit receipts and verify the live result.

The initial population is complete; see the [November 7 closeout](BACKLOG-CLOSEOUT-2026-11-07.md) for verified counts, view links and hosted audit evidence.

## Coverage and accounting

| Inventory | Milestones | Engineering estimate |
| --- | ---: | ---: |
| Component SDD-05–16 ledgers | 134 | 1251.75 h: 425.75 Core, 451.75 additional Full, 374.25 additional Extended |
| Four addenda | 43 | 676 h, additional and unbooked |
| Environment GAP-00.5 / GAP-00.6 | 2 | 11.5 h, outside component totals |
| **Milestone inventory** | **179** | Separate ledgers; not remaining effort |

**2026-11-28 change (D-PLAN.55).** Herd is an independent project: the SDD-01 to SDD-04 components (47 milestones, including the five accepted Herd interface references to #2) left this catalog, and their open issues moved to the separate Herd project on November 28; its records are maintained outside this repository. SDD-10 MS-4's former prerequisite on Herd's keyed serving path is recorded as an external, already satisfied prerequisite. The Herd additions below are historical.

**Historical Herd additions** (November 11 and 14) are now maintained by the separate Herd project.

The [generated catalog](generated/backlog.md) now contains 179 milestone records plus four addendum parent records: **183 records**, all with created issues (the November 7 run created 215 leaf issues plus four addendum parents; the Herd ones leave with D-PLAN.55). The [parent-context catalog](generated/parent-issues.json) separately enriches the existing 37 deliverables and six gates; it does not replace their identities or human checklists.

`Engineering hours` is populated only for new milestone leaves. Parent reference allowances remain in the canonical schedule and parent context, and addendum parents describe their child rollups without receiving another numeric estimate. Do not add parent allowances, parent rollups and child estimates together. The accepted Herd interface estimate (31.75 h) is historical Herd inventory, now outside this catalog.

All new milestone and addendum dates remain blank until a separate capacity/prerequisite planning decision. The environment packages are coordinated under P1-01/#1 but are outside its 20 h course allowance. SDD-00's other architecture-ledger rows already owned by component milestones are not counted again. Creating issues does not resolve open scope questions, approve proposed technical decisions or establish that the full scope fits the reference calendar.

## Sources, identities and execution state

| Artifact | Maintained purpose |
| --- | --- |
| [Owning SDDs](sdd/README.md) and addendum estimate manifests | Technical scope, milestone estimates, acceptance and qualification requirements |
| [backlog-source.json](../backlog-source.json) | Reviewed source-to-parent mapping, explicit dependency edges and preserved acceptance notes. The backlog tracker checks the repository's expected visibility (`public` or `private`) and refuses to read or write when GitHub reports a different one |
| [project.json](../project.json) | The 43 baseline identities, reference dates/allowances, and addendum issue cross-references |
| [Generated backlog](generated/backlog.json) | Source-derived issue payloads; regenerated rather than edited directly |
| [Generated parent context](generated/parent-issues.json) | Current context for the 43 existing delivery/gate issues |
| `backlog-state.json` | Stable GitHub issue identities and last managed-block checksums, checkpointed during population; not task status |
| [project-views.json](../project-views.json) and `project-view-state.json` | Six owned view definitions and their GitHub identities (the retired Herd view was deleted on November 28 and removed from the state file) |
| `backlog-initialization.json` | One-time new-item Status initialization receipt; not an ongoing status source |
| GitHub issues and Project Status | Live human execution checklists, decisions, evidence, actual effort and completion |

Identity files are versioned after review so subsequent sessions can reconcile the same objects. Reports stay under ignored `reports/`. Never copy private source templates, credentials, raw workstation evidence or model files into issue bodies, identity files or Project descriptions. This repository and its issues are public (D-PLAN.58), so issue text follows the [public-content rule](DOCUMENTATION.md#public-content-rule); Project configuration uses generic names and labels.

## Owned fields and relationships

[backlog_tracker.py](../tools/backlog_tracker.py) defaults to a read-only audit. Its explicit `--apply` can create approved keyed issues, manage their generated source blocks, maintain titles for generated issues, add owned `aia:*` labels, add Project membership, set leaf `Engineering hours`, and add the reviewed native parent/blocking relationships. Existing baseline titles and human content remain unowned.

Each managed source block is enclosed by a stable `aia-backlog:key=...` marker and closing marker and carries a checksum. The tool refuses direct edits or conflicting identities instead of overwriting them. Keep mutable checkboxes, implementation notes, evidence, decisions and actual effort in the human execution record **outside** that block. When scope changes, edit the owning source, regenerate the payload and review the resulting update.

The initial catalog has 74 explicit prerequisite edges. These are curated source relationships and addendum-manifest dependencies, not an inferred chain through every numbered milestone. A missing graph edge does not waive the prerequisite text or source acceptance. In particular, final Gate 4 review follows all three domain results; milestone-number order is not execution order. Parent/child relationships organize work and do not independently establish blocking dependencies.

The backlog tool does not write Status, Start/End dates, issue open/closed state, assignees, milestones, human checklists or unrelated labels. It does not delete unrelated items. The existing [schedule tracker](PROJECT-TRACKING.md) retains its separately bounded baseline membership/date ownership. Neither tool interprets a board state as acceptance.

## Views and initial Status

[project_views.py](../tools/project_views.py) owns only these six `AIA ·` view names from `project-views.json`: Delivery plan, Current work, Shared platform, Domain projects, Addenda and All milestones. The Herd view was retired from the definitions on November 28 (D-PLAN.55); its live view was deleted on Project 3 the same day, after the Herd issues transferred. Their configuration exposes labels, parent relationships, engineering estimates and relevant schedule fields. Existing views remain outside that ownership; the initial three views are preserved.

Status initialization is a separate, explicit option on the view tool: `--apply --initialize-new-status`. It considers only newly created issue identities from `backlog-state.json`, re-reads each Project item, and sets **Backlog only when its current Status is blank**. An existing Status is preserved. `backlog-initialization.json` records each outcome so later runs do not reset the owner's progress or reinitialize a deliberately cleared status. The daily audit does not treat those initialized statuses as managed values.

## Review and apply

Run from the repository root, using WSL2 for Python work and an authenticated GitHub session. The daily workflow uses its read-only credential. Authorized local writes use the separately authorized local credential; no secret values belong in commands or tracked files.

First refresh and verify the source-derived payloads:

```text
python tools/generate_schedule.py --check
python tools/generate_backlog.py
python tools/generate_parent_issues.py
python tools/generate_backlog.py --check
python tools/generate_parent_issues.py --check
python -m unittest discover -s tests
python tools/check_docs.py --workspace
```

Then run the read-only audits and inspect their reports:

```text
python tools/project_tracker.py --output-dir reports/project-monitor
python tools/backlog_tracker.py --output-dir reports/backlog-monitor
python tools/project_views.py --output-dir reports/project-views
```

Native Windows may require `--as-of YYYY-MM-DD` on the schedule tracker when timezone data is unavailable; use the current New York date. A standalone repository checkout uses `check_docs.py` without `--workspace`. Full product builds are not required for planning-tool changes; the relevant generator, tracker and documentation tests are required.

The November 7 population plan is approved. After reviewing the concrete payload and drift report, apply the reviewed work in this order:

```text
python tools/backlog_tracker.py --apply --output-dir reports/backlog-apply
python tools/backlog_tracker.py --output-dir reports/backlog-after-apply
python tools/project_views.py --apply --output-dir reports/project-views-apply
python tools/project_views.py --apply --initialize-new-status --output-dir reports/project-views-initialization
python tools/project_views.py --output-dir reports/project-views-after-apply
python tools/project_tracker.py --output-dir reports/project-after-apply
```

The backlog audit checks current source identities before remote changes. Applies checkpoint successful operations and hold a local exclusive lock; do not run another apply concurrently, including from another machine. Inspect actual readback rather than inferring success from the planned action count. Review and commit the resulting identity/checksum files with the source change. An apply does not push this repository or publish Herd.

## Interrupted writes and reconciliation

API writes are not a transaction. A rate limit, network failure or conflict can leave some issues or relationships already created. The tool stops on an ambiguous write instead of blindly retrying it. Preserve its reports and checkpoint, wait for any reported service restriction to clear, and run the read-only backlog audit again. Stable issue markers and remote identities allow that audit to find work completed before an interrupted response.

Resolve duplicate keys, unexpected parents, changed managed blocks or identity mismatches before another apply. Preserve intentional human edits and reconcile approved source changes; do not remove checksums or discard identity records to force the operation through. If a local lock remains after a terminated process, verify that the recorded process and any other-machine apply have ended before explicitly removing a stale lock. Resume only the reviewed remaining actions, then repeat all three read-only audits.

The daily monitor is configured to audit baseline dates/membership, backlog metadata/relationships and owned views without writes. Hosted operation is established by a successful run of the published revision, not by the presence of local files. Failed runs and retained reports identify drift for review; they do not automatically repair or close work.
