# Implementation plan

Owner: Chad Josewski. Drafted November 9, 2026, after the project was approved as proposed. This plan turns the approved scope into one ordered build sequence with dates. Chad adopted the then-current calendar on **November 14, 2026**. [project.json](../../project.json) retains those adopted dates and generates the Gantt and schedule tables; the workbook is an opt-in local export since D-PLAN.58 ([adoption record](#12-adoption-steps)). The generated blocks below are the **November 15 reconciled forecast**, including the separately recorded D-PLAN.7 clarification that course time sits outside the 40 project hours. This forecast has not replaced the registry or Project 3 dates.

The plan commits to every Core milestone in the design set, plus need-to-know access control, cloud model routing, Werd and the native AEC design path, at the capacity Chad actually has. The adopted release remains **May 27, 2027**; the reconciled forecast finishes **May 12, 2027**. Herd development moved to the Herd plan on November 14 (D-PLAN.43); on November 28 Herd became an independent project (D-PLAN.55). **November 28 note:** the forecast blocks were not re-run for D-PLAN.55 or D-PLAN.56. They still book three blogs, not seven; the four added blogs (32 h) appear only in the registry dates. The learning items are AI Accelerator bootcamp mini-courses with no hard individual deadline. Their registry windows extend through the February 14, 2027 bootcamp end (D-PLAN.51). The work blocks below are sequencing forecasts; they do not impose earlier mini-course cutoffs or reschedule separate mini-project and delivery commitments.

Technical scope, estimates and acceptance stay with the [owning SDDs](../sdd/README.md). Generated tables below are written by `tools/implementation_plan.py` from the [milestone backlog](../generated/backlog.md); edit the sequence in that script, never the tables.

## Introduction

### What the project is

The project is **governed agentic tooling for engineering codebases, run as a hybrid of cloud and local models under one control point**. It gives an engineering firm AI coding agents that can read, review and test its scripts, models and data pipelines, while every agent action is logged, every write waits for a named person's approval, and policy decides which work may use a cloud model and which stays on the firm's own hardware.

Most firms already use frontier models and cloud services. The product does not replace them. It puts the same approval, audit and routing rules over the cloud models a firm already pays for and over local models added for work that must stay in-house (positioning set by Chad, November 9).

It is built as one product with four layers:

| Layer | What it does | Component |
| --- | --- | --- |
| Clients | Where an engineer asks, watches a run and approves a write | Command line first; Werd, the browser client, in stage 7 |
| Governance gateway | Runs the agents, enforces approval on writes, keeps a verifiable audit trail and routes each model call to a local or cloud model by policy | `aia-gateway` |
| Shared engineering core | An engineering-aware chunker, repository-scale retrieval, a standards checker and an evaluation harness in which numerical drift counts as failure | Packages in the private platform repository |
| Models | Three places a model can run: frontier cloud models the firm already uses; open models on an engineer's own workstation; and open models on a shared local node. All are reached only through the gateway, and local models are downloaded, run and supervised behind an OpenAI-compatible API | Cloud providers; Herd for workstation and node serving |

Thin adapters connect the core to three domains. Each domain is proven by one Track 5 project:

| Domain | Proof project | What it shows |
| --- | --- | --- |
| GIS | Repo Q&A Assistant | Cited answers over repositories and spatial workflows, with formats such as GeoPackage understood rather than treated as opaque files |
| AEC | PR Review Bot | Code review with a standards-compliance lane for units and design-code values, and an approval before anything is posted |
| Modeling and simulation | Test Generator | Generated tests that are executed in a sandbox and judged on numerical behavior |

The capstone integrates all of it on local serving nodes and records the result end to end.

### The problem it solves

Generic coding agents are weakest on exactly what engineering codebases have in common. The work is heavy with domain file formats, grounded in coordinates, units and numbers, and governed by published standards. There is a deterministic right answer, and a wrong number is a liability rather than a bug. A firm cannot adopt an agent that silently rounds a constant, changes a coordinate system or sends a proprietary archive to a hosted model, and it cannot show a regulator or client what an agent did unless every action is recorded. Today that choice is left to each employee and whichever cloud tool they have open.

### Who the clients are

The client is a **mid-to-large civil, structural, environmental, GIS or simulation firm**. These firms have decades of scripts, CAD and GIS standards, proprietary project archives and regulatory obligations, and most have no AI strategy. Most already pay for cloud AI in some form. A firm can start with the gateway over those cloud models and no new hardware. Firms with work that must stay in-house add local serving in two steps. The first is the engineer's own workstation: firms already budget about $20,000 for an analysis workstation when the work warrants it, and that class of machine runs local models through Herd beside CAD, GIS and analysis software. The second, for many users at once, is a shared multi-GPU node. November 2026 price research puts a four-card professional node near $90k and an eight-GPU datacenter node at $320k or more; these firms buy capital equipment readily, and the posture is the one financial firms take with their data.

Inside the firm, three groups are served:

- **Firm leadership and practice leads** decide to buy. They need to know sensitive work stays in-house, that the rest uses cloud models under a rule, and that the firm can account for what an agent did.
- **Engineers, analysts and developers** use it daily through the command line, Werd and their existing tools.
- **IT and the people accountable for standards** operate it. They set routing policy, manage named users and keys, approve writes and review the audit trail.

### What a client gets

The product is the platform of an AI-implementation services business. The offer has three parts, and the shared core is what makes it repeatable from one firm to the next.

| Part | What the firm receives |
| --- | --- |
| The models | The cloud and on-site split for the firm's work, connection of its existing cloud models, and where local serving is needed, sizing and setup of the hardware with Herd operating it |
| The platform | The governance gateway, shared core and domain adapters, installed as a suite rather than assembled per engagement |
| The people | Training for the firm's engineers and IT to use and operate it, and fine-tuning on the firm's archive where an engagement calls for it |

### What this plan delivers, and what it does not

By the capstone demo the plan delivers the gateway with policy routing to a cloud model and to local models, the shared core, the three domain projects with evaluation evidence, and Herd serving models on local nodes. By the release it adds Werd, the FIM result and the native AEC design path. Herd's own releases and features are the separate Herd project's work; the capstone needs only Herd serving through its OpenAI-compatible endpoint, which Chad will have repaired by then.

It is also the course work for the AI Accelerator program, Track 5, and its portfolio.

It is a demonstrated product, not a commissioned deployment. Nothing here is engineering sign-off, and no client engagement is in scope. All corpora are open-source or Chad's own standalone work; no third-party proprietary or confidential material is used.

## 1. Decisions this plan rests on

| Decision | Source | Effect on the plan |
| --- | --- | --- |
| Track 5, the three-domain specialization (GIS, AEC, M&S), the domain-project mapping and the Herd-based capstone are approved as proposed | Approved by the program, November 9 (D-PLAN.12) | All three domains stay Must. The capstone is the integrated product and replaces Mini Project 9 |
| The engineering re-themes of the mini projects are approved as proposed | Approved by the program, November 9 (D-PLAN.14) | Each mini project is built once, on engineering material, and feeds the core ([section 6](#6-mini-projects)) |
| The General prerequisite does not apply | Owner correction, November 20 (D-PLAN.15) | P3-08's 30 h allowance is released. Issue #3 was closed November 20 |
| Build the full Core, plus vLLM and Werd, and let the finish run past March 21 | Chad, November 9 | No Core milestone is cut. Gates 3 and 4, the demo and the release take new dates |

## 2. Committed scope

<!-- generated:totals -->
| Bucket | Hours | What it contains |
| --- | ---: | --- |
| Core | 443.75 | Every Core milestone in SDD-05–16, plus need-to-know access control (CR-01, 18 h). Herd (formerly SDD-01–04) is an independent project (D-PLAN.55). |
| Selected Full | 78.5 | Cloud model routing (SDD-10 MS-10), Werd (SDD-11 MS-1–7) and the FIM result (SDD-12 MS-5–7). |
| Design addendum | 106 | Addendum 02 DES-00 to DES-05: the native AEC design path, booked before the release by D-PLAN.40. Mechanical, analysis and integration (DES-06 to DES-10) stay unbooked. |
| Course and outputs | 288 | Mini-courses, Mini Projects 1–4 and 6–8, portfolio, open-source contribution, three blogs, portfolio outputs and milestones. Reference allowances; Mini Project 5 is counted under Core. |
| Environment | 11.5 | ENV:GAP-00.5 and GAP-00.6. |
| Retained overlap | 34 | Code-task datasets, dependency-graph retrieval and standard benchmarks, kept at full hours until an overlap with an SDD milestone is mapped. |
| Reserve | 56 | Four named reserves placed before Gate 3, Gate 4, the demo and the release. |
| **Planned from November 10** | **1017.75** | |
<!-- /generated:totals -->

Cloud model routing (SDD-10 MS-10, 12 h) was added on November 9 when Chad set the hybrid position; without it the gateway cannot register a cloud model at all. It lands before the Gate 3 freeze because it changes a core package. As designed it permits only public-class data to reach a cloud model; which other data classes may go to which cloud services is an open design decision ([section 11](#11-open-items)).

Three choices in this table are mine and are easy to reverse:

- **Herd is an independent project (D-PLAN.55).** Its milestones (formerly SDD-01 to SDD-04) are planned there, not here; see [section 9](#9-scheduled-on-the-herd-plan).
- **The FIM fine-tune is in at its minimum (11 h).** The approved proposal names it; it is not a course deliverable. Dataset, trained adapter and a served-file evaluation give a real result; evaluation depth, the second run and the buyer kit (14.25 h) are deferred.
- **The 34 h of overlap is kept whole.** [SCHEDULE.md](SCHEDULE.md) forbids absorbing it silently. Each of the three rows is released only when its work is mapped to an SDD milestone and evidence.

Not in this plan: the remaining Full milestones, every Extended milestone, and the rest of the four addenda (570 h of their 676 h; Addendum 02 DES-00 to DES-05 are booked). They stay unbooked.

## 3. Capacity assumptions

| Period | Project hours per week | Basis |
| --- | ---: | --- |
| November 10 – February 14 (live window) | 40 | 40 h adopted. Course time sits outside the 40 h (D-PLAN.7, November 14); it follows the program schedule and no deliverable row contains it |
| Week of November 9 | 36 | Planning starts Tuesday November 10 |
| Thanksgiving, Christmas and New Year weeks | 32, 24, 32 | One day, two days and one day off at 8 h a day |
| February 15 onward | 40 | No course time |

<!-- generated:facts -->
- Live-window work (stages 1–3): 404.25 h against 524 h of capacity through the week of the last lecture.
- Mini Project 8 is forecast to finish Jan 25, 2027; the separately recorded last lecture is Feb 11, 2027. These are planning dates, not mini-course deadlines.
- AI Accelerator mini-courses have flexible learning windows through the bootcamp end, Feb 14, 2027; the earlier forecast blocks do not impose individual deadlines.
- Final planned work ends May 12, 2027.
<!-- /generated:facts -->

Chad settled D-PLAN.7 on November 14: course time sits outside the 40 h, so a live-window week carries the full 40 project hours. Earlier calendars deducted course time from the 40 h in those weeks; the adopted November 14 registry retained that capacity calculation. Regenerating the combined scope at 40 h produces the forecast above without changing the adopted registry. If Chad works through the holidays, the plan gains another 32 h.

Hours for units, mini projects, blogs and portfolio work are the reference allowances from the registry. Hours for everything else are SDD milestone estimates. Neither is actual effort; P1-02 took far less than its estimate, so real progress should be re-forecast at every gate.

## 4. Milestones

<!-- generated:milestones -->
| Milestone | Planned date | Previous reference | Issue |
| --- | --- | --- | --- |
| Gate 1: corpora chosen and licensed | Nov 20, 2026 | Nov 23, 2026 | #40 |
| Gate 2: chunker parses all three domains | Dec 11, 2026 | Dec 15, 2026 | #41 |
| Mini-course and Mini Projects 1–8 forecast completion (not a deadline) | Jan 25, 2027 | Feb 11, 2027 | — |
| Gate 3: real checker, gateway, harness and retrieval pass together; freeze/core tagged | Feb 28, 2027 | Jan 12, 2027 | #42 |
| Gate 4: three domain projects pass on one frozen core | Mar 26, 2027 | Feb 5, 2027 | #43 |
| Capstone demo recorded | Apr 6, 2027 | Mar 4, 2027 | #44 |
| Product release: gateway, three adapters, Werd, native AEC design path | May 12, 2027 | Mar 21, 2027 | — |
<!-- /generated:milestones -->

This forecast has 524 project hours through the week of the last lecture, with course time additional. It retains all Core scope, the 18 h need-to-know control (CR-01), and the booked 106 h native AEC design path; Herd development stays on its separate plan. The generated dates show the capacity correction, not actual completed work or new calendar commitments.

Two dates matter for the portfolio milestones. The capstone demo is adopted for **April 20** and forecasts **April 6**; it becomes a complete recorded proof only when its acceptance evidence exists. The **three blogs, portfolio site and portfolio gates finish by mid-February**, on the adopted dates.

## 5. Calendar

One row per week. Hours in parentheses are the hours of that work package placed in that week.

<!-- generated:calendar -->
| Week | Dates | Capacity h | Work (hours) | Milestone |
| ---: | --- | ---: | --- | --- |
| 2 | Nov 9 – Nov 15 | 36 (Starts Tuesday Nov 10) | A1 Mini-courses, block 1 remainder (8); A2 Gateway and engine plumbing and serving/fine-tune qualification (11.5); A3 Mini Project 1 (16.5) |  |
| 3 | Nov 16 – Nov 22 | 40 | A3 Mini Project 1 (9.5); A4 Platform scaffold and three corpora verified (16); A5 Mini Project 2 (14.5) | Gate 1 |
| 4 | Nov 23 – Nov 29 | 32 (Thanksgiving) | A5 Mini Project 2 (7.5); A6 Portfolio site (8); A7 Fine-tune pool and consumer entries (4.25); A8 Code-task datasets (10); B1 Mini-courses, block 2 (2.25) |  |
| 5 | Nov 30 – Dec 6 | 40 | B1 Mini-courses, block 2 (9.75); B2 Mini Project 3 (20); B3 Engineering-aware chunker (10.25) |  |
| 6 | Dec 7 – Dec 13 | 40 | B3 Engineering-aware chunker (27.5); B4 Open-source contribution (8); B5 Mini Project 4 (4.5) | Gate 2 |
| 7 | Dec 14 – Dec 20 | 40 | B5 Mini Project 4 (19.5); B6 Repository-scale retrieval (20.5) |  |
| 8 | Dec 21 – Dec 27 | 24 (Christmas) | B6 Repository-scale retrieval (11.5); B7 Dependency-graph retrieval (6); C1 Mini-courses, block 3 (6.5) |  |
| 9 | Dec 28 – Jan 3 | 32 (New Year) | C1 Mini-courses, block 3 (5.5); C2 Fine-tune harness, numeric functions, export path (10.75); C3 Mini Project 5 (12); C4 Mini-courses, block 4 (3.75) |  |
| 10 | Jan 4 – Jan 10 | 40 | C4 Mini-courses, block 4 (4.25); C5 Mini Project 6 (30); C6 Mini Project 7 (5.75) |  |
| 11 | Jan 11 – Jan 17 | 40 | C6 Mini Project 7 (18.25); C7 Standards checker (16); C8 Open-source contribution (5.75) |  |
| 12 | Jan 18 – Jan 24 | 40 | C8 Open-source contribution (2.25); C9 Mini-courses, block 5 (12); C10 Mini Project 8 (25.75) |  |
| 13 | Jan 25 – Jan 31 | 40 | C10 Mini Project 8 (0.25); D1 Research-paper blog (8); D2 Persona-specific blog for engineering-firm decision-makers (8); D3 Engineering blog for a general audience (8); D4 Portfolio outputs (6); D5 Portfolio milestones (9.75) | Mini-courses and Mini Projects 1–8 forecast complete |
| 14 | Feb 1 – Feb 7 | 40 | D5 Portfolio milestones (0.25); D6 Eval harness (39.75) |  |
| 15 | Feb 8 – Feb 14 | 40 | D6 Eval harness (6.75); D7 Governance gateway (33.25) |  |
| 16 | Feb 15 – Feb 21 | 40 | D7 Governance gateway (35.25); D10 Need-to-know access control (4.75) |  |
| 17 | Feb 22 – Feb 28 | 40 | D10 Need-to-know access control (13.25); D8 Cloud model routing (12); D9 Gate 3 reserve (12); E1 Domain project (2.75) | Gate 3 and freeze/core |
| 18 | Mar 1 – Mar 7 | 40 | E1 Domain project (40) |  |
| 19 | Mar 8 – Mar 14 | 40 | E1 Domain project (4.5); E2 Domain project (35.5) |  |
| 20 | Mar 15 – Mar 21 | 40 | E2 Domain project (10); E3 Domain project (30) |  |
| 21 | Mar 22 – Mar 28 | 40 | E3 Domain project (9.75); E4 Cross-project Gate 4 review (1.5); E5 Gate 4 reserve (12); F1 Capstone integration and demo (16.75) | Gate 4 |
| 22 | Mar 29 – Apr 4 | 40 | F1 Capstone integration and demo (31.25); F2 Demo reserve (8.75) |  |
| 23 | Apr 5 – Apr 11 | 40 | F2 Demo reserve (7.25); H1 Standard code benchmarks and loop efficiency (18); H2 FIM fine-tune (11); H6 Werd thin client and approval page (3.75) | Capstone demo |
| 24 | Apr 12 – Apr 18 | 40 | H6 Werd thin client and approval page (40) |  |
| 25 | Apr 19 – Apr 25 | 40 | H6 Werd thin client and approval page (11.75); H8 Native AEC design path (28.25) |  |
| 26 | Apr 26 – May 2 | 40 | H8 Native AEC design path (40) |  |
| 27 | May 3 – May 9 | 40 | H8 Native AEC design path (37.75); H7 Release reserve (2.25) |  |
| 28 | May 10 – May 16 | 40; 13.75 used | H7 Release reserve (13.75) | Product release |
<!-- /generated:calendar -->

Mini-course work blocks are forecasts placed where their lessons are expected to have been released; they are not fixed completion deadlines. The five registry learning windows extend through February 14, 2027. If a unit is not yet released when its block comes up, pull the next Core block forward and swap back; the standards checker (C7) and the eval harness (D6) are the blocks to move.

## 6. Mini projects

Every mini project is built once, in its own repository, with the approved engineering variant. Each needs the course's required evidence and program approval (program requirement, course material, not reproduced here).

| MP | Mini project | What must not change | Feeds |
| --- | --- | --- | --- |
| 1 | Mini Project 1 | Course specification (program requirement, course material, not reproduced here) | Eval harness datasets (SDD-09) |
| 2 | Mini Project 2 | Course specification (program requirement, course material, not reproduced here) | PR Review Bot data and endpoint (SDD-14) |
| 3 | Mini Project 3 | Course specification (program requirement, course material, not reproduced here) | Chunker and retrieval settings (SDD-06, SDD-07) |
| 4 | Mini Project 4 | Course specification (program requirement, course material, not reproduced here) | Repo Q&A documents module (SDD-13) |
| 5 | Mini Project 5 | Course specification (program requirement, course material, not reproduced here) | Shared-core retriever (SDD-07, SDD-12) |
| 6 | Mini Project 6 | Course specification (program requirement, course material, not reproduced here) | Escalation patterns for the gateway (SDD-10) |
| 7 | Mini Project 7 | Course specification (program requirement, course material, not reproduced here) | Adapter priorities; persona blog evidence |
| 8 | Mini Project 8 | Course specification (program requirement, course material, not reproduced here) | Gateway dry-run-then-approve flow (SDD-10) |

Replaced datasets may need their own labels before a mini project can be scored. Build them inside each project's allowance and record the scoring approach before starting, not at review (adaptations are Chad's decision, D-PLAN.54).

Any hosted calls in a mini project use only data cleared for that destination under the corpus manifest.

## 7. Work packages by stage

Each stage lists its packages in build order. A package with milestone rows is complete only when every row's acceptance in the owning SDD §8 is met and its evidence is saved. Before each build session read the SDD's §3.3 constraints, §4 interfaces, §5 milestone row and §8 acceptance, and start from its §10 first-session notes.

### Stage 1 · Foundations (to Gate 1)

Finish the course units already under way, make the development environment and serving path reproducible, and verify licensed corpora for all three domains. Mini Projects 1 and 2 run alongside.

<!-- generated:stage-1 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| A1 | **Mini-courses, block 1 remainder (P1-01)** | Course and outputs | **8** | Nov 9 – Nov 10 | #1 |
| A2 | **Gateway and engine plumbing and serving/fine-tune qualification** | Environment | **11.5** | Nov 10 – Nov 12 | — |
| | ENV:GAP-00.5 — Gateway and engine plumbing and mode preflight | Core | 3.5 | | — |
| | ENV:GAP-00.6 — Serving and fine-tune environment qualification | Core | 8 | | — |
| A3 | **Mini Project 1 (P1-03)** | Course and outputs | **26** | Nov 12 – Nov 17 | #4 |
| A4 | **Platform scaffold and three corpora verified (SDD-05)** | Core | **16** | Nov 17 – Nov 20 | — |
| | SDD-05:MS-1 — Platform scaffold, contracts and corpus tooling | Core | 7.5 | | — |
| | SDD-05:MS-2 — GIS set verified | Core | 1.75 | | — |
| | SDD-05:MS-3 — AEC set verified | Core | 2.5 | | — |
| | SDD-05:MS-4 — M&S set verified, headless run | Core | 3 | | — |
| | SDD-05:MS-5 — Gate 1 run | Core | 1.25 | | — |
| G1 | **Gate 1: corpora chosen and licensed** | Milestone | | Nov 20 | #40 |
| A5 | **Mini Project 2 (P1-04)** | Course and outputs | **22** | Nov 20 – Nov 24 | #5 |
| A6 | **Portfolio site: scaffold and deploy (P1-06)** | Course and outputs | **8** | Nov 24 – Nov 26 | #8 |
| A7 | **Fine-tune pool and consumer entries (SDD-05)** | Core | **4.25** | Nov 26 – Nov 27 | — |
| | SDD-05:MS-6 — Fine-tune pool and consumer entries | Core | 4.25 | | — |
| A8 | **Code-task datasets (P1-05 added scope)** | Retained overlap | **10** | Nov 27 – Nov 29 | #6 |
<!-- /generated:stage-1 -->

- **Before starting A4:** decide the platform repository name, license and visibility (SDD-00 D-00.1, D-00.17–.19) and the corpus sources and permitted uses (SDD-05 D-05.1, D-05.5). The first shared-core commit cannot happen without them.
- **Gate 1 passes** when every SDD-05 §8 item passes or carries a written waiver, with a manifest entry, license record and exclusion result for each GIS, AEC and M&S source.
- A1 carries 8 h for Units 5–8. Units 1–4 are checked off in issue #1; the figure is prorated, not reported effort.

### Stage 2 · Core skills (to Gate 2 and the retrieval baseline)

Build the chunker and the retrieval core. Mini Projects 3 and 4 supply measured chunking and retrieval settings on the same document set. The open-source PR is opened here so that review time runs in the background.

<!-- generated:stage-2 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| B1 | **Mini-courses, block 2 (P2-01)** | Course and outputs | **12** | Nov 29 – Dec 1 | #9 |
| B2 | **Mini Project 3 (P2-02)** | Course and outputs | **20** | Dec 1 – Dec 5 | #10 |
| B3 | **Engineering-aware chunker (SDD-06)** | Core | **37.75** | Dec 5 – Dec 11 | — |
| | SDD-06:MS-0 — Probe, scaffolding and contract models | Core | 2.25 | | — |
| | SDD-06:MS-1 — Core pipeline | Core | 7 | | — |
| | SDD-06:MS-2 — Tree-sitter path | Core | 5.75 | | — |
| | SDD-06:MS-3 — GeoPackage and IFC | Core | 7.25 | | — |
| | SDD-06:MS-4 — Unity YAML and ShaderLab | Core | 9.25 | | — |
| | SDD-06:MS-5 — Gate 2 evidence | Core | 6.25 | | — |
| G2 | **Gate 2: chunker parses all three domains** | Milestone | | Dec 11 | #41 |
| B4 | **Open-source contribution: choose the issue and open the PR (P2-06, first half)** | Course and outputs | **8** | Dec 11 – Dec 13 | #35 |
| B5 | **Mini Project 4 (P2-03)** | Course and outputs | **24** | Dec 13 – Dec 17 | #11 |
| B6 | **Repository-scale retrieval (SDD-07)** | Core | **32** | Dec 17 – Dec 24 | — |
| | SDD-07:MS-1 — Contracts for the audit trail and for retrieval | Core | 4.5 | | — |
| | SDD-07:MS-2 — Immutable builds with a valid manifest | Core | 7.25 | | — |
| | SDD-07:MS-3 — Hybrid search, both rerankers, import expansion and code.search | Core | 10 | | — |
| | SDD-07:MS-4 — Dev suite gis.repo_qa.dev | Core | 4.5 | | — |
| | SDD-07:MS-5 — Measured defaults and handover | Core | 5.75 | | — |
| B7 | **Dependency-graph retrieval (P2-05 added scope; lands before the freeze)** | Retained overlap | **6** | Dec 24 – Dec 26 | #13 |
<!-- /generated:stage-2 -->

- **Gate 2 passes** when the chunker's Gate 2 command exits 0 and writes both reports, and a planted crashing handler makes it exit 1 (SDD-06 §8).
- Dependency-graph retrieval (B7) changes a core package, so it lands here, before the freeze. If it slips past Gate 3 it waits until after the last Gate 4 confirmation run.
- Pick the open-source target among repositories that are merging PRs today. The research found aider, continue and SWE-agent inactive; goose is the working choice.

### Stage 3 · Specialization and the remaining mini projects

The forecast sequences learning and mini-project work during the bootcamp. The bootcamp ends February 14, 2027; individual mini-courses have no hard deadline. Core work in this stage is the fine-tune harness, Mini Project 5 as specified, and the standards checker.

<!-- generated:stage-3 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| C1 | **Mini-courses, block 3 (P3-01)** | Course and outputs | **12** | Dec 26 – Dec 29 | #16 |
| C2 | **Fine-tune harness, numeric functions, export path (SDD-12)** | Core | **10.75** | Dec 29 – Dec 31 | — |
| | SDD-12:MS-1 — Harness and probe | Core | 5.25 | | — |
| | SDD-12:MS-2 — Numeric functions in aia-evals, before the freeze | Core | 2.75 | | — |
| | SDD-12:MS-3 — Export path and the served base | Core | 2.75 | | — |
| C3 | **Mini Project 5 (SDD-12, P3-03)** | Core | **12** | Dec 31 – Jan 3 | — |
| | SDD-12:MS-4 — Mini Project 5 as specified | Core | 12 | | — |
| C4 | **Mini-courses, block 4 (P4-01)** | Course and outputs | **8** | Jan 3 – Jan 4 | #23 |
| C5 | **Mini Project 6 (P4-02)** | Course and outputs | **30** | Jan 4 – Jan 9 | #24 |
| C6 | **Mini Project 7 (P4-03)** | Course and outputs | **24** | Jan 9 – Jan 14 | #25 |
| C7 | **Standards checker: engine, literal drift, design-code coefficients, noise (SDD-08)** | Core | **16** | Jan 14 – Jan 16 | — |
| | SDD-08:MS-1 — A working, rule-free checker | Core | 7.25 | | — |
| | SDD-08:MS-2 — Literal drift | Core | 5.5 | | — |
| | SDD-08:MS-3 — Design-code coefficients | Core | 1.5 | | — |
| | SDD-08:MS-5 — Measured noise, honest docs | Core | 1.75 | | — |
| C8 | **Open-source contribution: review follow-up through merge (P2-06, second half)** | Course and outputs | **8** | Jan 16 – Jan 18 | #35 |
| C9 | **Mini-courses, block 5 (P4-07)** | Course and outputs | **12** | Jan 18 – Jan 20 | #30 |
| C10 | **Mini Project 8 (P4-08)** | Course and outputs | **26** | Jan 20 – Jan 25 | #31 |
| L | **Mini-course and Mini Projects 1–8 forecast completion (not a deadline)** | Milestone | | Jan 25 | — |
<!-- /generated:stage-3 -->

- SDD-12 MS-2 puts the numeric functions into `aia-evals` before the eval harness builds on them (SDD-09 MS-1 depends on it).
- The standards checker's gateway call sites (SDD-08 MS-4) wait for the gateway in stage 4.
- If the Mini Project 8 forecast slips, consider moving C7 later. This sequencing option does not establish a hard mini-course deadline.

### Stage 4 · Outputs, governance and Gate 3

Publish the three blogs and complete the portfolio gates, then build the eval harness and the governance gateway and pass the real Gate 3.

<!-- generated:stage-4 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| D1 | **Research-paper blog (P3-07)** | Course and outputs | **8** | Jan 25 – Jan 26 | #22 |
| D2 | **Persona-specific blog for engineering-firm decision-makers (P4-09)** | Course and outputs | **8** | Jan 26 – Jan 27 | #29 |
| D3 | **Engineering blog for a general audience (P4-10)** | Course and outputs | **8** | Jan 27 – Jan 29 | #36 |
| D4 | **Portfolio outputs (P4-11)** | Course and outputs | **6** | Jan 29 – Jan 30 | #38 |
| D5 | **Portfolio milestones (P4-12)** | Course and outputs | **10** | Jan 30 – Feb 1 | #48 |
| D6 | **Eval harness (SDD-09)** | Core | **46.5** | Feb 1 – Feb 9 | — |
| | SDD-09:MS-1 — Formats and the numeric core | Core | 8 | | — |
| | SDD-09:MS-2 — Scorers and statistics | Core | 5.5 | | — |
| | SDD-09:MS-3 — The sandbox | Core | 6 | | — |
| | SDD-09:MS-4 — The eval profile and the runner | Core | 13.5 | | — |
| | SDD-09:MS-5 — Evidence and the gate | Core | 9 | | — |
| | SDD-09:MS-6 — Stage-2 rehearsal and the freeze check | Core | 4.5 | | — |
| D7 | **Governance gateway (SDD-10) with the checker call sites (SDD-08 MS-4)** | Core | **68.5** | Feb 9 – Feb 21 | — |
| | SDD-10:MS-1 — Governed write and durable pause | Core | 15 | | — |
| | SDD-10:MS-2 — Verifiable, anchored audit | Core | 8.5 | | — |
| | SDD-10:MS-3 — Named API and CLI approvals | Core | 11 | | — |
| | SDD-10:MS-4 — Measured local model route | Core | 10 | | — |
| | SDD-08:MS-4 — Gateway and PR-bot call sites | Core | 4.5 | | — |
| | SDD-10:MS-5 — Gate 3 proof and bypass controls | Core | 7.5 | | — |
| | SDD-10:MS-6 — Domain integration before final core freeze | Core | 12 | | — |
| D10 | **Need-to-know access control: compartments, one decision point, audited decisions (CR-01, D-PLAN.41)** | Core | **18** | Feb 21 – Feb 24 | — |
| D8 | **Cloud model routing: controlled egress and evidence lifecycle (SDD-10)** | Selected Full | **12** | Feb 24 – Feb 26 | — |
| | SDD-10:MS-10 — Controlled egress and evidence lifecycle | Full | 12 | | — |
| D9 | **Gate 3 reserve: integration defects and the real rehearsal** | Reserve | **12** | Feb 26 – Feb 28 | — |
| G3 | **Gate 3: real checker, gateway, harness and retrieval pass together; freeze/core tagged** | Milestone | | Feb 28 | #42 |
<!-- /generated:stage-4 -->

- **Gate 3 passes** when all SDD-10 §6 Gate 3 tests and §8 evidence pass with the real standards checker, including Tier B, and every assumption needed for the live run is resolved. A stub checker can rehearse the schemas; it cannot pass the gate.
- At the Gate 3 review, tag all seven core packages together as `freeze/core`. No domain project starts before the tag.
- Cloud routing (D8) is accepted when planted secrets and a scanner outage both block egress, a clean off-box call succeeds, and the audit trail records the route decision. Use a cloud service whose terms Chad has cleared for the test data.

### Stage 5 · Domain projects and Gate 4

Run the three Track 5 domain projects against the frozen core. Freeze each evaluation suite before tuning, and keep baseline, system and confirmation runs comparable.

<!-- generated:stage-5 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| E1 | **Domain project: Repo Q&A Assistant, GIS (SDD-13)** | Core | **47.25** | Feb 28 – Mar 8 | — |
| | SDD-13:MS-1 — Both gate suites authored and frozen on a reproducible corpus, before any graph exists | Core | 16.75 | | — |
| | SDD-13:MS-2 — Thin governed slice and both baselines: a cited answer through the gateway, measured against windows | Core | 12.75 | | — |
| | SDD-13:MS-3 — The one write is governed, and injected text cannot redirect it | Core | 6 | | — |
| | SDD-13:MS-4 — Gate 4 evidence for Repo Q&A | Core | 6.25 | | — |
| | SDD-13:MS-5 — Evidence Pack | Core | 5.5 | | — |
| E2 | **Domain project: PR Review Bot, AEC (SDD-14)** | Core | **45.5** | Mar 8 – Mar 16 | — |
| | SDD-14:MS-1 — Frozen eval set with floor validation before tagging | Core | 13.25 | | — |
| | SDD-14:MS-2 — Thin vertical slice: one fixture PR reviewed, approved and posted | Core | 8 | | — |
| | SDD-14:MS-3 — Four lanes, the standards merge, verify, budget and the baseline | Core | 12 | | — |
| | SDD-14:MS-4 — Governed post on GitHub and the Gate 4 evidence | Core | 7.25 | | — |
| | SDD-14:MS-5 — Evidence Pack (GAP-00.21's P4-05 share, re-estimated) | Core | 5 | | — |
| E3 | **Domain project: Test Generator, M&S (SDD-15)** | Core | **39.75** | Mar 16 – Mar 23 | — |
| | SDD-15:MS-1 — Corpus scaffolding and a frozen gate set, before any graph exists | Core | 10 | | — |
| | SDD-15:MS-2 — A thin governed slice and the baseline | Core | 6.25 | | — |
| | SDD-15:MS-3 — The full loop with F1 to F3 | Core | 6.25 | | — |
| | SDD-15:MS-4 — The governed write and Gate 4 evidence | Core | 6 | | — |
| | SDD-15:MS-5 — Evidence Pack | Core | 5 | | — |
| | SDD-15:MS-6 — SFT on mined test pairs and the reported fine-tune comparison | Core | 6.25 | | — |
| E4 | **Cross-project Gate 4 review (SDD-09)** | Core | **1.5** | Mar 23 | — |
| | SDD-09:MS-13 — Final cross-project Gate 4 review | Core | 1.5 | | — |
| E5 | **Gate 4 reserve: re-runs against the frozen core** | Reserve | **12** | Mar 23 – Mar 26 | — |
| G4 | **Gate 4: three domain projects pass on one frozen core** | Milestone | | Mar 26 | #43 |
<!-- /generated:stage-5 -->

- Each project lives in its own repository (`aia-repo-qa`, `aia-pr-review-bot`, `aia-test-generator`), pins the platform by commit for gate runs, and is submitted for program review with its Evidence Pack.
- **Gate 4 passes** when all three projects meet the gate rule on the same `core_tree_sha256`, evidence verification succeeds and the decision is recorded.
- A core change after the freeze requires replacement baseline, system and confirmation runs for all three projects. The reserve (E5) pays for one such round of machine time, not for redesign.

### Stage 6 · Capstone

Integrate the gateway, the three adapters and Herd on local serving nodes and record the demo. The demo shows the hybrid route: one job sent to a cloud model and one kept local, each by policy. Local models run on Herd as it stands if possible; if Herd breaks, local serving falls back to Ollama or LM Studio behind the same gateway endpoints (D-PLAN.44). This is the Core capstone of D-PLAN.6: it needs no vLLM, no rented node and no browser client.

<!-- generated:stage-6 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| F1 | **Capstone integration and demo (SDD-16)** | Core | **48** | Mar 26 – Apr 3 | — |
| | SDD-16:MS-1 — The integrated instance on the local nodes | Core | 12 | | — |
| | SDD-16:MS-2 — The integration test matrix | Core | 7.5 | | — |
| | SDD-16:MS-3 — Demo runner, script, reset and drills | Core | 9 | | — |
| | SDD-16:MS-4 — Local-node scale evidence | Core | 5 | | — |
| | SDD-16:MS-5 — Rehearse, record, Evidence Pack, readiness checklist | Core | 14.5 | | — |
| F2 | **Demo reserve: rehearsal failures and re-recording** | Reserve | **16** | Apr 3 – Apr 6 | — |
| G5 | **Capstone demo recorded** | Milestone | | Apr 6 | #44 |
<!-- /generated:stage-6 -->

- **The demo is accepted** when two step-run logs meet SDD-16 NFR-3: the online recording passes every Core assertion, the offline rehearsal records only the explicit hosted skip, and the walkthrough and video are saved with checksums.
- The video records the CLI approver. Werd does not exist yet at this point.
- Submit the capstone for program review here.

### Stage 7 · Product

Turn the demonstrated system into the product: benchmarks, the FIM result, the Werd client and the native AEC design path. Herd's own releases and features belong to the separate Herd project.

<!-- generated:stage-7 -->
| Order | Work package | Tier / bucket | Hours | Planned | Issue |
| --- | --- | --- | ---: | --- | --- |
| H1 | **Standard code benchmarks and loop efficiency (P3-06)** | Retained overlap | **18** | Apr 6 – Apr 9 | #47 |
| H2 | **FIM fine-tune: dataset, trained adapter, served-file evaluation (SDD-12)** | Selected Full | **11** | Apr 9 – Apr 11 | — |
| | SDD-12:MS-5 — FIM dataset | Full | 5.25 | | — |
| | SDD-12:MS-6 — Trained adapter and tuned file | Full | 2.25 | | — |
| | SDD-12:MS-7 — Served-file evaluation and record | Full | 3.5 | | — |
| H6 | **Werd thin client and approval page (SDD-11)** | Selected Full | **55.5** | Apr 11 – Apr 21 | — |
| | SDD-11:MS-1 — Gateway ready for a browser | Full | 8 | | — |
| | SDD-11:MS-2 — The approval page | Full | 8.5 | | — |
| | SDD-11:MS-3 — Werd shell and approvals inbox | Full | 14 | | — |
| | SDD-11:MS-4 — Ask, watch and verify a run | Full | 11.5 | | — |
| | SDD-11:MS-5 — Views of the three domain projects | Full | 6.5 | | — |
| | SDD-11:MS-6 — Audit viewer | Full | 4 | | — |
| | SDD-11:MS-7 — Evidence and release | Full | 3 | | — |
| H8 | **Native AEC design path: common controls, Blender concept, Revit building, Civil 3D site and road (Addendum 02, D-PLAN.40)** | Design addendum | **106** | Apr 21 – May 9 | — |
| | ADDENDUM-02:DES-00 — Qualify exact hosts/bridge/runtime/tool schemas, rights and execution profiles; small native edit/rebuild/rollback and solver smoke tests; draft acceptance profile | Addendum | 12 | | — |
| | ADDENDUM-02:DES-01 — Design-intent, recipe, revision/delta/analysis records; synthetic fixtures, dimensions/frames and frozen acceptance profiles | Addendum | 10 | | — |
| | ADDENDUM-02:DES-02 — First-party outbound bridge integration: scoped typed calls, proposal binding, document serialization, attempts and basic recovery | Addendum | 20 | | — |
| | ADDENDUM-02:DES-03 — Blender complete small-building/site concept, parameter revision, candidate comparison and retained native scene | Addendum | 12 | | — |
| | ADDENDUM-02:DES-04 — Small native Revit building recipe/adapter, semantic parameters, selected schedule/views, revision and recovery checks | Addendum | 24 | | — |
| | ADDENDUM-02:DES-05 — Controlled civil site/short-road recipe, native alignment/profile/corridor/surface, tie-ins and checked outputs | Addendum | 28 | | — |
| H7 | **Release reserve: three-domain re-runs on the changed gateway hash, product walkthrough** | Reserve | **16** | May 9 – May 12 | — |
| G7 | **Product release: gateway, three adapters, Werd, native AEC design path** | Milestone | | May 12 | — |
<!-- /generated:stage-7 -->

- No stage 7 block depends on the Herd plan's milestones; the generator checks this.
- Werd's first two milestones change `aia-gateway`, a frozen core package. The release reserve (H7) covers re-running all three domain suites on the new hash before any release claim.
- **The release is complete** when Werd shows a governed run and its approval end to end, the design path passes its acceptance profile, the three domain suites pass on the released core hash, and a product walkthrough is recorded.

## 8. Working method

- **Repositories.** A private platform repository holds the shared components: contracts, chunker, sandbox, corpora, retrieval, standards check, evals, gateway, the three adapters, fine-tuning, configuration and the capstone integration. Each domain project and each mini project has its own `aia-` repository. `aia-werd` is created when H6 starts. The separate Herd project owns Herd.
- **Environments.** Python and agent work need a Linux or WSL2 environment; native CAD/GIS tools need Windows. An optional second inference node can join for stage 6.
- **Tracking.** Milestone issues own checklists and evidence links. Record attended hours per milestone and machine time separately (D-PLAN.11). Run the schedule, backlog and view audits at the start and end of each tracking session.
- **Gate reviews.** At each gate: save the evidence, record the verdict in `docs/acceptance/`, compare actual hours with this plan, and re-run `tools/implementation_plan.py` with updated remaining hours if the forecast has moved by more than a week.
- **Program reviews.** Submit each mini project and domain project when it is ready rather than batching. Program approval is part of each project's definition of done.

## 9. Scheduled on the Herd plan

<!-- generated:stretch -->
Herd is an independent project (D-PLAN.55). Its milestones, formerly SDD-01 to SDD-04 here, are specified, planned and tracked in that project, not in this plan, its backlog or the reference. This plan books no Herd work. The capstone (P5-03) depends only on Herd serving, recorded as an external dependency in `project.json`; it is not a reference row or a backlog item. SDD-10 MS-4's keyed local serving prerequisite, provided by Herd, was accepted on November 7, 2026 and is recorded as a satisfied external prerequisite, not a dependency link.
<!-- /generated:stretch -->

Historical (D-PLAN.43, November 14): these Herd milestones were specified and tracked here, with dates owned by the Herd plan at 20 h a week. Since D-PLAN.55 the Herd project owns their specification, dates and issues; its program records and open issues moved out of this repository on November 28. Chad will report when Herd is robust enough for development use.

If time runs short in this plan, the order of deferral is the reverse of stage 7: the design path, then Werd, then the FIM result. Core through the capstone demo is never deferred.

## 10. Risks

| Risk | Consequence | Response |
| --- | --- | --- |
| Live-window capacity remains a forecast | A slow mini project changes the work sequence | Reforecast dependencies and consider moving C7 (16 h). The February 14 bootcamp end is context for flexible mini-course windows, not a hard individual deadline |
| Estimates are untested; Gate 3 depends on four packages passing together | Gate 3 slips, and every later date with it | 12 h reserve; re-forecast at Gate 2; rehearse schemas with stubs early in D7 |
| A core defect is found during the domain projects | All three suites must be re-run on a new hash | One re-run round is reserved (E5). A second round moves Gate 4 by about a week |
| Open-source contribution is not merged in time | The deliverable slips | Open the PR in December; choose a small, maintainer-requested change; keep a second candidate issue |
| Available weekly hours fall before June | Progress slows | The capstone demo (April 20 adopted; April 6 forecast) is the natural stopping point; stage 7 can run at a lower rate without affecting course completion |
| The hybrid claim outruns the design | Marketing promises routing of client work to cloud models; the design permits only public-class data | Decide the data-class rules before Gate 3 (open item 5); until then describe cloud routing as policy-controlled, not unrestricted |
| Rental cost or availability | Rented-node results are delayed | Owned by the separate Herd project; the locally served capstone does not depend on them |
| Replaced datasets lack the labels needed for scoring | A mini project fails review on its own criteria | Build labels inside the allowance and record the scoring approach first ([section 6](#6-mini-projects)) |

## 11. Open items

For Chad:

1. Done November 20: the General prerequisite does not apply (D-PLAN.15), and issue #3 is closed.
2. Confirm or change the three scope choices in [section 2](#2-committed-scope) and the capacity assumptions in [section 3](#3-capacity-assumptions).
3. Decide the platform repository name, license and visibility, and the corpus sources, before A4 (planned November 19).
4. The rental provider and cost cap for Herd's rented-node results are now a Herd plan decision.
5. Decide which data classes may be routed to which cloud services, and under what agreement terms (for example no retention, no training). This revises SDD-00 D-00.9 and SDD-10 and is not estimated here. Needed before D7 starts (planned late February). Terms differ per platform and per model and can change; the [cloud platforms and containers brief](../research/cloud-platforms-containers.md) proposes a starting rule (D-PLAN.38).
6. Reconcile [CR-01](CR-01-need-to-know-access.md) need-to-know access (block D10, 18 h) with the SDD-00, SDD-07 and SDD-10 ledgers and record its contract changes in each SDD before D7 starts. Contract terms (D-PLAN.42) are the expected source of each source's compartments.
7. Decide how the gateway reaches a model on an engineer's workstation: registered as a fleet endpoint like a node, or used only by its own user. A workstation-class machine can serve in the capstone, so the demo can show this tier; per-desktop routing at firm scale is not designed or estimated.

## 12. Adoption steps

Adopted November 14, 2026 (D-PLAN.45):

1. Done on November 14: `project.json` took each deliverable's span from the then-current generated blocks (its own issues and its milestones' parent issues), the gate dates, P3-08 dated November 9 as met, the booked part of Addendum 02, and five phases bounded by Gate 1, Gate 2, the last lecture, Gate 4 and the release. The five Herd-plan rows (P5-01, P5-04 to P5-07) keep their reference dates, marked `schedule_owner: herd-plan`.
2. Done: the schedule generator now checks start order for reference dependencies and allows a deliverable to end after its phase; exact prerequisites stay enforced here. Seven reference dependencies that the plan already orders differently were dropped, each with a note.
3. Done: SCHEDULE.md and the handoff carry the adopted dates.
4. Not done: applying the dates to Project 3. Run the tracker read-only, review its drift report, and apply only with Chad's explicit go-ahead ([PROJECT-TRACKING.md](../PROJECT-TRACKING.md)).

The November 15 reconciliation regenerates the forecast at the settled 40 project hours/week while preserving the adopted registry byte-for-byte. A later owner calendar decision is required before copying this forecast into `project.json`; Project 3 writes remain owner-started under D-PLAN.47.
