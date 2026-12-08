# Documentation consolidation — November 7, 2026

Chad approved this consolidation. This planning repository is the program documentation home; it is private, with a screened public copy at `cjosewski/ai-accelerator-plan` since December 3, 2026 (D-PLAN.68). The local workspace root remains a container. Start at the [documentation index](README.md) and use the [ownership rules](DOCUMENTATION.md) for future changes.

## Source and destination

| Former source | Maintained owner or retained location |
| --- | --- |
| Workspace `HANDOFF.md`, planning overview | [Program handoff](../HANDOFF.md) and [charter](plan/PROGRAM.md); short workspace entry points remain |
| Workspace `docs/plan/` and `docs/research/` | [Program planning](plan/PROGRAM.md) and [research](research/README.md) in this repository |
| Workbook-driven dates and duplicated schedule facts | [project.json](../project.json), with [generated schedule](generated/schedule.md), workbook and Gantt views |
| Workspace `docs/sdd/SDD-00` and `SDD-05–16` | [Central SDD index](sdd/README.md); component transfer waits for an owning repository and review |
| Workspace `docs/sdd/SDD-01–04` | Herd technical contracts, maintained by the separate Herd project |
| Workspace `docs/gates/P1-02` reports | Curated P1-02 acceptance records, maintained by the separate Herd project since November 28 |
| Raw P1-02 evidence, packages and retained local state | Outside Git |
| Superseded scenarios and original proposal exports | Kept outside this repository, explicitly historical |
| Presentation source previously under ignored reports | The original proposal deck source, not in this repository |

Old workspace document paths contain pointers rather than another maintained copy. Historical generators are kept outside this repository; former entry points stop instead of overwriting current outputs. The course-mapping workbook and the dated proposal exports are kept outside this repository as frozen snapshots.

## Preserved scope and identities

The registry retains all 39 deliverables, all 45 managed issue/date mappings and the 782 h reference. The 40 h/week calendar, February 11 last lecture, March 4 demo and March 21 target are unchanged. Manual Project Status, issue completion and acceptance are not changed by this migration.

SDD estimates remain 559.25 h Core, 669.75 h additional Full and 478 h additional Extended. The four addenda retain their separate 676 h unbooked inventory. Their estimate manifests are byte-identical. No scope or acceptance criterion was reduced to fit the reference calendar.

The central program migration preserves 76 inventoried original files: 53 maintained documents and 23 historical files. Historical files retain their original bytes; active files receive reviewed ownership, link and current-source corrections. A source map, kept with the historical files, records their original and destination identities.

For Herd, the original SDDs are frozen privately and now belong to the separate Herd project. The product documents own technical requirements; the companions and frozen originals do not establish a second editable technical authority.

## Evidence retention and compatibility

Raw evidence was moved with every file size and SHA-256 compared before and after. The complete raw inventory, restricted records, caches and migration backups stay local, outside Git.

The P1-02 Herd interface remains accepted for its recorded product revision. Prior test counts and the owner's evidence-format amendment are retained as historical acceptance evidence, not rerun results from this documentation change. Full/Extended and broader native-platform qualification remain separate.

## Verification and publication boundaries

The schedule generator reproduces its outputs from committed registry, templates and code. Comparison against the frozen input preserves all 39 deliverable rows and 45 issue/date mappings. Native Excel independently recalculated all 99 workbook formulas and matched the generated caches. Workbook and Gantt rendering checks passed.

The documentation workflow runs the unit suite, schedule drift check and active Markdown file-link check. The link checker excludes remote URLs and heading fragments; it does not claim to validate those targets.

The migration verification suite passed 37 tests. Clean-source schedule regeneration was byte-identical. Rebuilding the proposal deck produced the same 15 slides and notes pages as the delivered deck; only creation/modification timestamps differed. The Herd split received a separate privacy and contract-preservation review.

The consolidation did not change product code or rerun product tests. Unrelated working-copy changes were excluded from migration commits. Detailed local receipts stay outside Git.

## Publication receipt

The consolidation was published to this repository's `main`; its hosted documentation checks and read-only Project monitor both passed. The local start/end comparison retained identical baseline state for all 45 managed entries, with zero planned or performed changes. Legacy workbook and Gantt copies outside the current paths are historical and must not drive current planning.

## Later move — November 28, 2026

Under D-PLAN.55 the Herd program companions, the curated P1-02 acceptance package and the P1-02 and P5-04 progress records moved to the separate Herd project; they are maintained outside this repository. Raw evidence did not move. The figures above describe the November 7 migration and are not updated.
