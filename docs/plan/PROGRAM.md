# Program charter

Owner: Chad Josewski. Documentation ownership consolidated November 7, 2026 with owner approval. This file owns enduring program context; the [handoff](../../HANDOFF.md) owns current next steps, [DECISIONS.md](DECISIONS.md) records decisions, and [project.json](../../project.json) owns reference scheduling.

## Business vision

Owner direction November 10, 2026 ([D-PLAN.49](DECISIONS.md)): the end goal is a top-to-bottom, end-to-end AI transformation platform and consulting service provider for engineering firms, spanning business, marketing, design, engineering and infrastructure. The work is organized at three levels.

| Level | What it is |
| --- | --- |
| Business | The transformation platform and consulting service across a firm's functions |
| Platform | Governed agents, retrieval, standards checking and evaluation, with digital twins as the integrating frame |
| Components | Herd for model serving, Werd as a client and the three domain tools |

Herd is a core component and a product in its own right. It is one piece of the business, not the business.

This accelerator program is the engineering and infrastructure proof point for that business. Design, visualization and the firm-wide implementation method are covered by the addenda; D-PLAN.40/.45 later booked the 106 h native AEC path. Business operations and marketing have no scoped workstream yet; naming them in the vision does not book work, hours or dates. The entry offer that leads the first client engagements is an open owner choice (D-PLAN.50).

## Purpose and scope

Within that vision, complete AI Accelerator Track 5 through governed agentic tooling for engineering codebases. The shared problem is file-format-heavy engineering work where spatial, numerical and standards correctness need explicit evidence. GIS, AEC and modeling/simulation are three required proof points.

The system combines an engineering-aware chunker, retrieval, standards checking and numerical evaluation behind a governance gateway with local/cloud routing policy, audit trails and approval for writes. Herd supplies local model serving. Werd and other clients use the qualified interfaces selected for their tiers. Detailed contracts belong in the [SDD index](../sdd/README.md), not in this overview.

| Domain proof point | Role |
| --- | --- |
| GIS Repo Q&A | Supported answers over engineering repositories and spatial workflows |
| AEC PR Review Bot | Review agents, standards checks and auditable approval |
| M&S Test Generator | Code generation validated through execution and numerical behavior |
| Capstone | Integrate the qualified shared core, domain adapters and serving stack |

The intended outcome of the program is a portfolio and the first reusable part of that consulting offering, for engineering firms operating AI on infrastructure they control. Commercial positioning was set out in the original proposal; it does not certify production readiness.

### Digital twins as the integrating frame

Owner direction November 10, 2026 ([D-PLAN.48](DECISIONS.md)): digital twins are part of the program scope as the glue for how AI is applied in AEC and GIS. An identified asset model connected to versioned state and relationships joins design and analysis models, spatial layers, reality capture and operational records into one governed context. The chunker, retrieval, standards checks and gateway are designed and described as able to serve agents working over that context, and the positioning, blogs and client material say so.

A reference twin is something the platform can deliver and speak to. It is not a program deliverable: no twin data service, live connector or twin infrastructure enters the 17 baseline SDDs, the 672 h reference or any acceptance gate. The eventual worked example belongs to the addenda, as the synthetic state-replay demonstrator in [Addendum 04](ADDENDUM-04-visualization-digital-twins-xr.md), and stays unbooked.

## Requested additional workstreams

The four [scope addenda](SCHEDULE.md) cover reality capture/photogrammetry/Gaussian splatting/computer vision, AI-assisted native design and analysis, a reusable firm-wide AI implementation kit, and visualization/digital twins/XR. Their 676 h inventory is separate from the baseline SDDs; D-PLAN.40/.45 books 106 h of Addendum 02 and leaves 570 h unbooked. Visualization is a specialist workstream spanning the project lifecycle, with ownership scaled to firm size; it is not limited to the design phase. Under D-PLAN.48 digital twins also frame the baseline program's positioning; Addendum 04 keeps the worked example and its estimate.

## Operating constraints

- Chad owns delivery. Accountability partners provide mutual support, not shared project ownership.
- Preserve all three Must domains. Reduce Cut-first scope, then Should, before proposing changes to required work.
- Track AI Accelerator bootcamp mini-courses 1–8 and exercises in P1-01, with the other learning blocks kept in their own rows. Their flexible learning windows run through the February 14, 2027 bootcamp end, without hard individual deadlines (D-PLAN.51). MP1/MP2 implementation and submission remain separate; preserve the owner-approved early MP1 start and current learning requirements.
- Select the capstone after MP8; MP9 remains retired. The General prerequisite does not apply (D-PLAN.15). Assessment adaptations are Chad's decision and need no program approval (D-PLAN.54).
- Use open-source or standalone personal corpora with verified permissions. Use no third-party proprietary or confidential material.
- Addendum 03 uses only sanitized planning methods from an authorized template; source files and business details stay outside repositories.
- Keep geometry/measurement evidence distinct from visual rendering. A demonstration is not a commissioned operational twin or engineering sign-off.
- Gate 3 and the shared-core freeze precede domain execution; Gate 4 requires all three domain confirmations. Calendar changes do not weaken technical acceptance.

## Environment and repository roles

Python/agent work requires a Linux or WSL2 environment with a CUDA GPU. Native CAD/GIS tools require Windows. An optional second inference node and additional qualification targets may be used; hardware capability claims require measured evidence. Herd's serving endpoint was accepted for this plan; broader serving qualifications belong to the separate Herd project.

Repositories use `aia-` names. This planning repository is private, with a screened public copy (D-PLAN.68), and owns program coordination. Herd owns product implementation and its reviewed technical documentation. New components receive their SDD ownership when their repository is ready, recorded in the central index.
