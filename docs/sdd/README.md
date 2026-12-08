# Software design documents

Completed design revision: 2026-11-05. All 17 SDDs have a proposed design, tiered requirements and estimates, acceptance criteria, failure handling, decision ownership and implementation handoff. Shared contracts are consolidated in SDD-00 v0.4; its Appendix E records the completion-round reconciliation. The documents are ready for design review. They do not claim implementation, passing product tests or Chad's approval.

Start with SDD-00, then read the component you will build and its named dependencies. For a build session, use §3.3 constraints, §4 interfaces, §5 milestones and §8 acceptance evidence; §10 describes the first session. Use [DECISIONS.md](../plan/DECISIONS.md) for remaining owner choices, [CALENDAR-REVIEW.md](CALENDAR-REVIEW.md) for current checks and [REVIEW.md](REVIEW.md) for the earlier design-completion review.

Track execution in AI Accelerator — GitHub Project 3, coordinated and monitored by the project tracker. Its repository-owned manifest and monitor manage explicit baseline issue/date mappings; the SDDs retain technical scope and acceptance authority. A board Status is not a passing test or gate. The four addenda remain unbooked, and private design/source files are not automatically published anywhere.

## Ownership

This index is the entry point for the full design set. SDD-00 owns cross-project architecture here. SDD-01–04 belong to the separate Herd project (D-PLAN.55); their program companions and technical specifications are maintained outside this repository. SDD-05–16 remain authoritative here until their implementation repositories exist and a reviewed transfer is recorded. A transfer leaves a pointer, never two editable technical contracts. Repository visibility and product licensing remain explicit decisions.

## Document inventory and estimates

Hours below are incremental tiers: Full is additional to Core, and Extended is additional to both. The workbook comparison column preserves the November 5 reference for the completed technical estimates; current allowances and IDs are in each SDD header and [SCHEDULE.md](../plan/SCHEDULE.md). Reference hours are not caps. Each component estimate remains in its owning §5 ledger; the Herd program companions, maintained by the separate Herd project, retain the program estimate ledgers after technical transfer. SDD-00's architecture ledger overlaps these milestones and must not be added again.

| SDD | Revision | Delivery role | Nov 5 reference h | Core h | Full h | Extended h |
| --- | --- | --- | --- | --- | --- | --- |
| [SDD-00 — System architecture and shared contracts](SDD-00-system-architecture.md) | v0.4 | Shared architecture and contracts | Inventory only | — | — | — |
| SDD-01 — Herd: serving component (separate Herd project) | v0.3 | Serving / Gate 1 readiness | 24 | 31.75 | 23.75 | 4.25 |
| SDD-02 — Herd: release component (separate Herd project) | v0.3 | Release and support | 30 | 43.25 | 47.75 | 122 |
| SDD-03 — Herd: administration component (separate Herd project) | v0.5 | Herd administration | 40 | 58.5 | 45 | 28.5 |
| SDD-04 — Herd: serving-expansion component (separate Herd project) | v0.4 | Serving expansion | 48 | 0 | 99.5 | 54.5 |
| [SDD-05 — Corpora selection, licensing and provenance](SDD-05-corpora-licensing.md) | v0.4 | Gate 1 | 12 | 20.25 | 20.5 | 11.5 |
| [SDD-06 — Engineering-aware chunker](SDD-06-engineering-chunker.md) | v0.6 | Gate 2 | 30 | 37.75 | 55.5 | 56 |
| [SDD-07 — Repository-scale retrieval (RAG core)](SDD-07-retrieval-core.md) | v0.4 | Shared retrieval / Gate 4 | 16 | 32 | 33.75 | 20 |
| [SDD-08 — Standards-check hook](SDD-08-standards-check.md) | v0.5 | Gate 3 / standards | 0 | 20.5 | 31.75 | 22.75 |
| [SDD-09 — Eval harness (numerical drift = fail)](SDD-09-eval-harness.md) | v0.4 | Gate 3 and Gate 4 | 16 | 48 | 56.75 | 44.5 |
| [SDD-10 — Governance gateway](SDD-10-governance-gateway.md) | v0.3 | Gate 3 | 30 | 64 | 49 | 44 |
| [SDD-11 — Werd thin client and the approval page](SDD-11-werd-client.md) | v0.3 | Product browser surface | 20 | 0 | 55.5 | 41 |
| [SDD-12 — Fine-tuning: Mini Project 5 as specified, and the FIM fine-tune](SDD-12-finetuning.md) | v0.4 | Training / track requirement | 24 | 22.75 | 25.25 | 27.5 |
| [SDD-13 — Domain project: Repo Q&A Assistant (GIS)](SDD-13-repo-qa-gis.md) | v0.4 | Gate 4 GIS | 30 | 47.25 | 25 | 24.75 |
| [SDD-14 — Domain project: PR Review Bot (AEC)](SDD-14-pr-review-bot-aec.md) | v0.3 | Gate 4 AEC | 30 | 45.5 | 34.25 | 32.5 |
| [SDD-15 — Domain project: Test Generator (M&S)](SDD-15-test-generator-ms.md) | v0.5 | Gate 4 M&S | 30 | 39.75 | 30.5 | 34.75 |
| [SDD-16 — Capstone integration and demo](SDD-16-capstone.md) | v0.3 | Capstone | 40 | 48 | 34 | 15 |
| **Component totals, all SDDs** | | | **420** | **559.25** | **667.75** | **583.5** |
| **In this plan (SDD-05 to SDD-16)** — SDD-01 to SDD-04 are the separate Herd project (D-PLAN.55); their program companions are maintained outside this repository | | | **278** | **425.75** | **451.75** | **374.25** |

The component design inventory is **1251.75 h** across all tiers for SDD-05 to SDD-16 in this plan; Herd's ledgers belong to the independent Herd project. These are estimates, not hours worked or a complete course budget. Add the 11.5 h environment workstream once; course units, mini-projects not covered by these SDDs, blogs, portfolio, contribution work and any activated contingencies require their own schedule entries. Conditional scope remains in the owning §9.5, including the vendor exporters, commercial counsel packet and fallback engine qualification. The separate tooling cleanup and icon artwork are outside these component milestones. External counsel, licenses, rental costs and artist effort are not implied by the hour totals.

## Read and build order

### Mini-project designs

| Project | Technical design owner | Status |
| --- | --- | --- |
| P1-03 / MP1 | The MP1 design, in the MP1 implementation repository | Full-project design with implemented generation/gating and approved labeling/judge/calibration slice; [dated checkpoint](../progress/P1-03.md) owns acceptance attribution and evidence limits |

This mini-project SDD is separate from the 17 baseline component SDDs above. It
does not add a component estimate or change the 672-hour reference or addenda totals.

### Component sequence

1. **Serving and corpus foundations:** the separate Herd project's OpenAI-compatible endpoint and SDD-05; contracts in SDD-00. Herd's later serving work follows its own dependencies and tiers.
2. **Shared core:** SDD-06/07/08/09, with SDD-12's shared training/evaluation helpers. The 60-line retrieval baseline is Core and precedes the final freeze.
3. **Governance:** SDD-10 with the real standards checker and eval harness. Rehearse shared schemas first, then pass Gate 3 and tag all seven core packages together as freeze/core. A fake checker can test the rehearsal but cannot certify the production gate.
4. **Domain evidence:** SDD-13/14/15 after Gate 3. Freeze each suite before tuning. Keep baseline, system and confirmation runs comparable; a core change requires replacement evidence for all three projects.
5. **Integration and product:** SDD-16's local-endpoint Core; add SDD-11 and other Full/Extended milestones only when their prerequisites and capacity exist. The capstone must distinguish demonstrated features from later product scope.

## AEC reality capture and vision addendum

[Addendum 01](../plan/ADDENDUM-01-aec-reality-capture-vision.md) adds photogrammetry, Gaussian splatting and computer vision to the project at Chad's request. It covers AEC capture/inspection/progress workflows, spatial artifacts and coordinate frames, geometry versus visual evidence, affected SDD owners, evaluation and implementation milestones. The supporting investigations are [reality capture](../research/aec-reality-capture.md) and [vision/BIM](../research/aec-computer-vision.md).

This is additional scope alongside the 17 baseline SDDs: **88 h pilot + 68 h governed-job integration + 64 h selected extensions**, all unbooked estimates. The pilot uses operator-run processing and a governed local report write; it does not imply an existing GPU-job service. Baseline tier totals above exclude these hours. Shared contract changes still go through SDD-00 and the existing freeze/rerun rules. See the addendum for the scope and [current schedule](../plan/SCHEDULE.md) for combined arithmetic subtotals and capacity limits.

## Calendar and decision status

Scope additions dated 2026-11-06 are specified in [Addendum 02 — AI-assisted design](../plan/ADDENDUM-02-ai-assisted-design.md) and [Addendum 03 — firm-wide AI implementation](../plan/ADDENDUM-03-ai-implementation-program.md). Addendum 02 proposes **192 h** for bounded native building/site/road and mechanical assembly/analysis workflows, with typed MCP/API integration, recovery and measurable design evidence. Addendum 03 proposes **96 h** for a reusable implementation kit adapted from the authorized template (Template-T1, kept outside this repository), covering discovery through operations and handover; live client engagement hours are separate. Supporting investigations cover [AEC authoring](../research/ai-assisted-aec-design.md) and [mechanical design](../research/ai-assisted-mechanical-design.md).

[Addendum 04 — visualization, digital twins and XR](../plan/ADDENDUM-04-visualization-digital-twins-xr.md) adds a dedicated workstream spanning design, specialist production, immersive review/training and asset operations. Its **168 h** proposal uses one shared synthetic asset for AI visualization, desktop/PCVR and read-only state replay, with distinct design, visualization/XR and asset/data/service ownership. [Supporting research](../research/visualization-digital-twins-xr.md) records current precedents and tool boundaries; a replay demonstration is not a commissioned live twin.

All four addenda total **676 h** of additional unbooked inventory. The 17 baseline SDDs and their estimates remain intact. The [current schedule](../plan/SCHEDULE.md) shows combined arithmetic, conditional upstream dependencies and capacity limits; no additional course-date commitment follows from inclusion. Core-touching feature work belongs before final Gate 3 freeze or after the last Gate 4 confirmation, with the existing evidence requirements.

The owner adopted **40 h/week** on November 7. The last live lecture remains **2027-02-11**; course deliverables are due per the program schedule. A 32 h blog/portfolio tail runs February 12–17; Phase 5 is **February 18–March 21**, with demo target **March 4**. Capstone work continues past the target if needed. All four gates remain in the live window: **November 23, December 15, January 12 and February 5**.

[The current schedule](../plan/SCHEDULE.md) adopts the **37-deliverable, 672 h reference** against 800 gross hours (D-PLAN.55 and D-PLAN.56, November 28). Its **799.25 h Core-only substitution** replaces 310 h of component-linked allowances with 425.75 h Core for SDD-05 to SDD-16, retains 362 h of other rows and adds 11.5 h environment setup. **833.25 h** provisionally retains another 34 h of new scope whose overlap is unproven. Both are incomplete gross lower bounds, not remaining work: the Herd SDDs (SDD-01 to SDD-04, now the independent Herd project), zero-Core Werd, the Full FIM result, selected MCP/admin/egress features and all four addenda remain outside them. No acceptance requirements have been cut to fit the dates, and no change to program requirements follows from adopting the calendar.

Active SDD bodies use the adopted IDs. The historical adoption crosswalk records 13 renames and three new rows, while Appendix history and explicitly historical scenarios retain their original IDs. MP3 is P2-02 / issue #10; the undefined General prerequisite is P3-08 / issue #3; MP5 is a separate P3-03 / issue #46. Current P5-03 remains the capstone. Retained R40/R45/R50 dates and margins are historical, not delivery forecasts. Current assignments appear at the top of each SDD. The actual dependency graph still requires the real Gate 3 review before domain work and comparable three-domain evidence before Gate 4.

PROPOSED means a reviewable design choice; OPEN – Chad means the owner must answer. Build-time verification remains in §9.3 and unchecked acceptance evidence remains in §8. Historical withdrawn decisions and retired GAP IDs stay traceable but are never charged as new work. DECISIONS.md records the explicit calendar/capacity choices separately; no technical architecture approval is inferred.

The current editable schedule is [project.json](../../project.json); the [generated schedule](../generated/schedule.md) is its reference view (the workbook is a local, untracked export). The November 5 source's extracted facts and capacity comparison are not reproduced here. This repository is private, with a screened public copy (D-PLAN.68): these central files carry no cohort-only material, and course requirements appear only as neutral pointers under the SDD-00 C-26 review and the [public-content rule](../DOCUMENTATION.md#public-content-rule). "HANDOFF §N" citations refer to the November 2026 workspace handoff, which is not reproduced here. P1-02 Core remains accepted as of November 7, with approximately one owner-attended hour; since D-PLAN.55 it and all later Herd work belong to the independent Herd project.
