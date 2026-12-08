# Documentation ownership and maintenance

Approved by Chad November 7, 2026. This planning repository is the program documentation home; it is public (D-PLAN.58, December 3, 2026), so every change follows the [public-content rule](#public-content-rule). The local workspace root is a container with short entry points. Each maintained fact has an owner; links connect the owners instead of maintaining competing copies.

| Subject | Authority | Other representations |
| --- | --- | --- |
| Owner decisions and scope | `plan/DECISIONS.md`, `plan/PROGRAM.md`, approved addenda | Handoff/proposal summaries link here |
| Reference dates, titles, phases, allowances, dependencies and issue identities | `../project.json` | Generated schedule and Gantt (the XLSX is a local, untracked export); board dates are synchronized views |
| Engineering scope, tiered estimates and acceptance | Owning SDD and explicitly retained program companion, indexed in `sdd/README.md` | Capacity reports join these with reference allowances; they never replace estimates |
| Current execution checklist, blockers, completion discussion | Repository issue | Manual Project Status is a coordination view; progress documents are dated scope/acceptance records |
| Issue source context and hierarchy | Owning SDD/addendum plus `../backlog-source.json` mappings | Generated backlog and parent-context payloads; managed GitHub source blocks preserve human checklists outside them |
| GitHub object identities and owned views | `../backlog-state.json`, `../project-views.json`, `../project-view-state.json` | Identity/checksum records and view definitions, never a second task-status store |
| Official course requirements | Course material (cohort-only) | Not reproduced here; plans cite them only as neutral pointers. Adaptations are Chad's recorded decisions (D-PLAN.54) |
| Accepted evidence | `acceptance/` verdicts and manifests | Raw files remain outside Git, located by stable paths/identities and checksums |
| Herd program records and technical contracts | The separate Herd project (D-PLAN.55, November 28, 2026) | Maintained outside this repository |
| Product implementation and operation | Owning code repository | Central SDD index links to its contract/runbooks |
| Historical plans and submitted versions | Outside this repository | Not part of this repository and never an input to current automation |

## Source and generated output

Edit reference scheduling in `project.json`, then run `python tools/generate_schedule.py` and its check mode before committing. `docs/generated/schedule.*` and the Gantt are views of that registry; `--workbook` also writes the populated XLSX as a local, untracked export. Do not repair a generated table by hand. An Excel planning experiment is a proposed change until its reviewed values enter the registry.

SDD §5 engineering estimates and the four addenda's milestone manifests retain their separate ownership. The 672 h reference is not the SDD forecast; 676 h of addenda remains unbooked. No migration changes acceptance, actual effort or manual board Status.

The original proposal and its presentation source are not in this repository; the Gantt is a generated view under `docs/generated/`. The reviewed course mapping and the historical 652-to-782 bridge are kept outside this repository; they are not another live schedule.

Generated files carry or accompany provenance identifying their source revision/hash. Generators, templates and dependency declarations are committed; ignored reports cannot be required to reproduce current planning outputs. Historical generators are kept outside this repository and cannot overwrite active outputs.

The approved implementation backlog follows the same rule. `tools/generate_backlog.py` reads the owning milestone ledgers and reviewed mappings in `backlog-source.json`; `tools/generate_parent_issues.py` supplies current context to the 43 existing delivery/gate issues. GitHub source blocks carry stable keys and checksums. Edit their source and regenerate; maintain checkboxes, actual effort, decisions and acceptance evidence outside those blocks. The population tool refuses direct source-block edits instead of erasing them. See [BACKLOG.md](BACKLOG.md) for scope, recovery and the explicit field-ownership boundaries.

Only leaf milestones receive the Project's `Engineering hours` value. Parent reference allowances and child estimates must not be summed together. Four addendum parent rollups carry no extra numeric effort, and the two environment packages retain 11.5 h separately from component totals and P1-01's course allowance. Stable GitHub identity files are reviewed and versioned after population; task status remains live in GitHub.

## SDD ownership transfer

Cross-project architecture/integration contracts remain central. A component without an implementation repository remains central. When its repository is ready, review the specification for that repository's visibility, move technical authority there, and retain a central link plus any program companion. The companion owns course/calendar/estimate/history context only; it must not become a second editable technical specification. Preserve requirement IDs and an explicit old-to-new section map.

Herd is the separate Herd project (D-PLAN.55); its contracts and program records are maintained outside this repository. Private program documents and raw host evidence are not copied into this repository or any public project description.

## Public-content rule

This repository is private; its screened public copy is `cjosewski/ai-accelerator-plan` (D-PLAN.58, corrected by D-PLAN.68). Files committed here can be published there, so they follow this rule. The public plan keeps `project.json`, the schedules, the technical content of the SDDs, decisions, tools, tests, generated views and progress at summary level. Six categories stay out:

1. **Course material.** Requirement documents, run sheets, tracker answers, portal links and paraphrases of the paid curriculum's specifications. Cite them as "program requirement (course material, not reproduced here)".
2. **Personal details.** Employment status, finances and course staff names; use roles instead. Course-required portfolio deliverables are described generically.
3. **Host and network details.** Addresses, shares, user names, local paths, device identifiers, ports, tunnels and raw host evidence. Keep the technical conclusion, not the readout.
4. **Private repositories.** No names, links or code maps of private repositories. Refer to "the separate Herd project" or "a private repository".
5. **Historical archives.** Superseded plans and snapshots are kept outside this repository.
6. **The private exclusion list.** Nothing beyond the phrase "a private exclusion list kept outside the repository".

Binary exports (workbooks, decks, PDFs) are generated locally and not committed. The only committed binary is the formatting-only workbook template under `tools/templates`, with blank inputs; review its contents whenever it changes. Review every change for private material before pushing; fix a problem before the push, never after.

## History and evidence retention

Superseded scenarios are kept, with their source identities, outside this repository. Current documents must identify and link to current owners.

Raw evidence, package receipts, settings backups, models, engine archives and build caches live outside Git. Classify retained evidence separately from reproducible caches. Keep accepted evidence unchanged. A compatibility path may remain while historical scripts/receipts depend on it; list it in the migration record instead of leaving an unlabelled second source.

## Change procedure

1. Identify the owning source and the decision authorizing the change.
2. Change that source; regenerate dependent views and update the document index when ownership changes.
3. Check relative links, source hashes, schedule totals/identities and any affected acceptance references.
4. Run the schedule, backlog and view audits before/after tracking work. Apply only approved changes within each tool's named ownership; preserve human content, Status and other unowned fields. Keep successful-write checkpoints and reconcile interruptions read-only before resuming.
5. Apply the [public-content rule](#public-content-rule), then commit reviewed files explicitly. Keep local artifacts, credentials and unrelated work out of the commit.

See [migration record](MIGRATION-2026-11-07.md) for the completed inventory and verification.
