# Current schedule and SDD capacity

**November 14, 2026:** Chad adopted the [implementation plan](IMPLEMENTATION-PLAN.md) as the execution schedule: 40 h/week on this program (the 20 h/week Herd plan in parallel became an independent project on November 28, D-PLAN.55), capstone demo **April 20, 2027** and product release **May 27, 2027**; `project.json` and its generated views carry those dates. The rest of this page records the November 7 reference and its capacity reasoning, which the plan supersedes for dates but not for scope accounting.

Updated November 7, 2026 after Chad explicitly chose **“Adopt the new 40-hour weekly targets.”** Normal planning capacity is now **40 h/week**, the capstone demo target is **March 4, 2027**, and productization targets **March 21**. The last live lecture remains **February 11**; capstone work continues past the target if needed. March 21 is not a support cutoff.

The canonical [project.json](../../project.json) records **37 deliverables / 672 reference hours**: on November 28 D-PLAN.55 removed the six Herd rows (142 h) and D-PLAN.56 added four 8 h blogs. The scoping workbook (a local, untracked export of `tools/generate_schedule.py --workbook`), [Gantt](../generated/schedule-gantt.html) and [schedule facts](../generated/schedule.md) are generated views of that registry. These are reference targets, not a claim that the full SDD inventory fits. The current component ledger for SDD-05 to SDD-16 totals **425.75 h Core, 451.75 h additional Full and 374.25 h additional Extended**. The Herd ledgers now belong to the independent Herd project. Four requested addenda remain **676 h separate and unbooked**.

## Authority and source boundaries

1. The November 7 owner decision superseded the November 5 normal/surge capacity and March 3/March 31 targets. Its February 11 units/MPs cutoff and February–March allocations are historical. D-PLAN.45 owns the adopted delivery calendar; D-PLAN.51 corrects the mini-course assumption to flexible learning windows through the February 14, 2027 bootcamp end, with no hard individual deadline.
2. [project.json](../../project.json) is the single editable reference schedule: titles, phases, reference hours, dependencies, issue mappings and dates. [Generated facts](../generated/schedule.md) display it; a separate adoption crosswalk (not in this repository) preserves prior display-ID history. Display IDs and issue numbers are different identifiers.
3. The original proposal explained the scope; it is not an independent schedule input. Adopting dates does not approve dataset substitutions (Chad decides those, D-PLAN.54), paid services, publication or architecture options. All three domains remain Must; no M&S cut is adopted.
4. [SDD-00 and the component designs](../sdd/README.md) own technical contracts, tiered estimates, prerequisites and acceptance evidence. No worksheet allowance, reuse claim or board state waives a gate or reduces Core requirements.

The November 5 scoping sources are historical and are not in this repository. Their facts and capacity reconciliation preserve the 652 h reference and 802.75 h Core-based comparison; those figures do not describe the newly expanded reference.

## Reference calendar

See the [generated phase calendar and milestones](../generated/schedule.md) for current rows. The capacity comparisons below are the reviewed November 7 diagnostic, using the registry and unchanged Core estimates. The component table reflects subsequent approved estimate changes. Neither creates another editable schedule.

The 140 inclusive calendar days provide **800 gross hours** at 40 h/week. The 672 h reference leaves **128 h, or 16%** (18 h before November 28), before holidays, illness, rework or external waiting. This is not a reserve sufficient to absorb the SDD scope difference below. Under D-PLAN.7 (settled November 14) course time sits outside the 40 h: it is on top of the gross hours and is not deducted from them.

The November 7 diagnostic placed 572 reference hours in the live window, with 32 h of blogs/portfolio after February 11 and 178 h in Phase 5. Those are historical capacity allocations. Under D-PLAN.51 (November 17), the five AI Accelerator mini-course blocks use flexible learning windows through the **February 14, 2027 bootcamp end**, with no hard individual deadline. February 11 remains the separately recorded last-live-lecture marker, not a mandatory mini-course cutoff. Mini-project, capstone and product dates and acceptance remain separately owned; this correction does not reschedule them.

## SDD assignments and accounting

Full and Extended are incremental. Replace a worksheet allowance with its SDD estimate; never add both. SDD-00's architecture ledger overlaps component work and is not an additional charge. SDD-08 has no workbook row but its real checker remains a Gate 3 prerequisite. The new benchmark row is tentatively compared with SDD-09; exact overlap remains unresolved.

The Herd SDDs (SDD-01 to SDD-04, formerly P1-02, P5-01 and P5-04 to P5-07) are scope of the separate Herd project since D-PLAN.55; they are maintained outside this repository and are not counted below.

| SDD | Current reference IDs | Reference h | Core h | Additional Full h | Additional Extended h |
| --- | --- | ---: | ---: | ---: | ---: |
| [SDD-05](../sdd/SDD-05-corpora-licensing.md) | P1-05 | 22 | 20.25 | 20.5 | 11.5 |
| [SDD-06](../sdd/SDD-06-engineering-chunker.md) | P2-04 | 30 | 37.75 | 55.5 | 56 |
| [SDD-07](../sdd/SDD-07-retrieval-core.md) | P2-05 | 22 | 32 | 33.75 | 20 |
| [SDD-08](../sdd/SDD-08-standards-check.md) | No row; Gate 3 prerequisite | 0 | 20.5 | 31.75 | 22.75 |
| [SDD-09](../sdd/SDD-09-eval-harness.md) | P3-05, P3-06 | 34 | 48 | 56.75 | 44.5 |
| [SDD-10](../sdd/SDD-10-governance-gateway.md) | P3-04 | 30 | 64 | 49 | 44 |
| [SDD-11](../sdd/SDD-11-werd-client.md) | P5-02 | 20 | 0 | 55.5 | 41 |
| [SDD-12](../sdd/SDD-12-finetuning.md) | P3-02, P3-03 | 42 | 22.75 | 25.25 | 27.5 |
| [SDD-13](../sdd/SDD-13-repo-qa-gis.md) | P4-04 | 20 | 47.25 | 25 | 24.75 |
| [SDD-14](../sdd/SDD-14-pr-review-bot-aec.md) | P4-05 | 20 | 45.5 | 34.25 | 32.5 |
| [SDD-15](../sdd/SDD-15-test-generator-ms.md) | P4-06 | 30 | 39.75 | 30.5 | 34.75 |
| [SDD-16](../sdd/SDD-16-capstone.md) | P5-03 | 40 | 48 | 34 | 15 |

| Gross comparison | Hours | Interpretation |
| --- | ---: | --- |
| Adopted reference | 672 | 310 component-row allowances + 362 other course/output allowances (including the seven blogs) |
| Unchanged component Core | 425.75 | The 12 component owners SDD-05 to SDD-16; SDD-00 overlaps this inventory |
| Core-only lower-bound diagnostic | **799.25** | 425.75 + 362 + 11.5 environment; exclusions below (was 900.75 h with Herd) |
| Core with 34 h new scope provisionally uncredited | **833.25** | Still not a fully deduplicated or complete named-scope estimate (was 934.75 h) |

These are **gross inventory comparisons, not hours remaining or an executable forecast**. Actual progress has not been supplied or deducted. The lower-bound comparison leaves under 1 h of the horizon's 800 gross hours, before course time or named Full-only features, and the 34 h provisional overlap would exceed it by 33.25 h.

The 34 h unresolved overlap comprises 10 h of added BYO datasets, 6 h of graph retrieval and 18 h of standard benchmarks. Do not silently absorb or double-charge these rows: map identical work packages and their evidence to existing owners first. The worksheet's 20 h reduction for Repo Q&A and PR Review Bot is similarly provisional; unchanged SDD-13/14 Core estimates remain 47.25/45.5 h until a concrete transfer is accepted.

**Scope exclusions matter:** both the 24 h FIM row and new 18 h MP5 row are replaced by SDD-12 Core in the lower-bound arithmetic. Core covers MP5 and the harness/functions, **not the additional FIM result**, which remains Full. Werd (SDD-11) has zero Core implementation and is also excluded from the lower bound; multi-model and multi-GPU serving are now scope of the separate Herd project. Selected admin, MCP facade and off-box features may require Full milestones. Their prerequisites, integration and revalidation must be included before promising the named reference scope. Adding every Full tier wholesale is not a selected execution plan.

## Dependency sequence and evidence

1. Establish the environment and serving path; license and exclusion-check the corpora for Gate 1 (Nov 23). Herd serving comes from the independent Herd project (D-PLAN.55); its interface was accepted November 7. General prerequisite P3-08 does not apply (D-PLAN.15, issue #3 closed November 20).
2. Pass Gate 2 (Dec 15), then integrate the retrieval baseline, standards checker, eval/sandbox and gateway. A schema rehearsal may use stubs; it cannot certify final Gate 3 acceptance.
3. Pass real Gate 3 (Jan 12 target) and tag all seven packages `freeze/core` before any domain project. The workbook's gateway-only gate dependency is not the complete technical prerequisite graph.
4. In the historical November 7 reference, Gate 4 targeted February 5 and remaining learning/project work targeted February 11. Current dates come from the registry; D-PLAN.51 removes the hard mini-course cutoff. The reference's MP6/MP8 gateway-reuse story could not retrospectively supply its January 12 gate: those MPs occurred later in that sequence. Any later core change still requires replacement baseline, system and confirmation evidence for all three domains.
5. Complete the 32 h blogs/portfolio tail Feb 12–17. Phase 5 begins Feb 18; the locally served Core remains the capstone fallback, with a Mar 4 demo target. Select and complete any Full-feature prerequisites before rehearsal; a rental or vLLM delay cannot justify an untested capability claim.
6. Remaining Herd product work belongs to the independent Herd project (D-PLAN.55); the capstone consumes Herd serving as an external dependency. Capstone work continues past a missed target.

General prerequisite, MP3 and MP5 are distinct: **P3-08 / issue #3**, **P2-02 / issue #10**, and **P3-03 / issue #46** respectively. New **P1-03 / issue #4 is MP1**. Preserve immutable issue numbers when updating display IDs.

## Additional requested scope

| Workstream | Incremental h | Placement |
| --- | ---: | --- |
| [Reality capture and vision](ADDENDUM-01-aec-reality-capture-vision.md): photogrammetry, Gaussian splatting, computer vision | 220 | Unbooked: 88 h pilot, 68 h governed processing, 64 h selected extensions |
| [AI-assisted design](ADDENDUM-02-ai-assisted-design.md): architecture/civil/mechanical native design and analysis | 192 | Unbooked; qualified tools, bridges, fixtures and reviewer evidence required |
| [AI implementation program](ADDENDUM-03-ai-implementation-program.md): reusable discovery-through-operations kit | 96 | Unbooked; live client engagement effort excluded |
| [Visualization, twins and XR](ADDENDUM-04-visualization-digital-twins-xr.md): dedicated specialist workstream | 168 | Unbooked; synthetic replay is not a commissioned live twin |
| **Separate additional inventory** | **676** | **Outside the 672 h reference and baseline SDD estimates** |

No sum of these inventory lines is a delivery promise. Shared inputs keep their existing owners; identical deliverables must be transferred explicitly before reducing estimates. Core-touching feature work belongs before final freeze or after the last Gate 4 confirmation, with the required three-domain reruns. Addendum 03's illustrative client engagement estimate of 264–440 person-hours remains a separate example, not product-build effort.

## Progress, tracking and regeneration

**Historical — P1-02 Core completed November 7, 2026 (Herd, an independent project since D-PLAN.55; #2 stays here, closed):** its Core milestones have accepted evidence. Owner-reported effort remains approximately **one attended hour**, excluding unattended runtime. The reference 24 h allowance and separate Full/Extended estimates are unchanged. Its acceptance records are maintained by the separate Herd project. No push or merge is inferred by this calendar update.

**P1-06 portfolio site deployed and verified; issue #8 closed December 3, 2026.** The site is live at <https://aia-portfolio.cjosewski.workers.dev/>, built from a private repository. Cloudflare Pages was selected November 29; the site was deployed instead as a static-assets Cloudflare Worker through Workers Builds. The issue's "GitHub Pages or Vercel" note predates that choice. Live verification on December 3: all four pages return 200 and are byte-identical to the repository, nested missing URLs return 404 with the custom page, the security and `noindex` headers are on every response, and no repository file is served. A dark theme was added after close. It was checked in headless Chrome on all four pages at 1440 px, the home page at 390 px, and the live home and missing pages; the November 29 sweep at 1440, 390 and 320 px was not rerun. Links to private repositories work only for authorized GitHub users. Still open: the address is public, protected only by `noindex` (no Cloudflare Access), and the project summaries are draft copy awaiting Chad's review. The reference window (November 28–30) and 8 h allowance are unchanged, no actual effort is recorded, and board Done status is not acceptance evidence. See the verification comment (#8).

Project 3 remains the live coordination view, driven by this planning repository. The revised baseline contains 37 deliverables plus six gate/decision issues; the explicit last-lecture marker is a program date. Preserve manual statuses and unrelated items. The old fourth-blog issue #37 is now the P2-07 engineering blog (D-PLAN.56); retired MP9 remains historical. Board alignment is not acceptance evidence.

[DECISIONS.md](DECISIONS.md) records the owner adoption separately from course and technical choices. Generate current reference exports with `python3 tools/generate_schedule.py` from the repository root in a Linux or WSL2 environment. Former workspace generators and their inputs/outputs are kept together outside this repository; their old entry points stop rather than overwrite current data. Historical reports retain their original IDs and calculations. Reassess this authored capacity diagnostic when the reference scope or an owning SDD estimate changes.
