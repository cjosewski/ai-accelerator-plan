# Execution schedule — generated view

Execution schedule adopted 2026-11-14 from the implementation plan: 37 deliverables (672 reference hours). AI Accelerator mini-courses have flexible learning windows through the bootcamp end, 2027-02-14, not hard individual deadlines. The separately recorded last live lecture is 2027-02-11; mini-projects retain their own planning rows. capstone demo 2027-04-20; product release 2027-05-27. Dates do not replace SDD estimates or acceptance gates.

**Edit [project.json](../../project.json), then run `python tools/generate_schedule.py`.** This view is not an independent source.

Semantic source SHA-256: `6c63af051a9d8830832664a366abc70aa6b847cb8e50a89be3a09c754bdc92ff`.

## Phase capacity

| Phase | Start | End | Reference h | Gross capacity | Margin |
| --- | --- | --- | ---: | ---: | ---: |
| 1 · Foundations | 2026-11-02 | 2026-11-22 | 98 | 120.00 | 22.00 |
| 2 · Core Skills | 2026-11-23 | 2026-12-17 | 116 | 142.86 | 26.86 |
| 3 · Specialization | 2026-12-18 | 2027-02-11 | 278 | 320.00 | 42.00 |
| 4 · Governance & Domain | 2027-02-12 | 2027-04-09 | 142 | 325.71 | 183.71 |
| 5 · Capstone & Product | 2027-04-10 | 2027-05-27 | 38 | 274.29 | 236.29 |

## Deliverables

| ID | Issue | Deliverable | Phase | Reference h | Priority | Start | End | Dependencies |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| P1-01 | #1 | Bootcamp mini-courses, block 1 | 1 | 20 | Must | 2026-11-02 | 2027-02-14 | — |
| P1-03 | #4 | Mini Project 1 | 1 | 26 | Must | 2026-11-13 | 2026-11-29 | P1-01 |
| P1-04 | #5 | Mini Project 2 | 2 | 22 | Must | 2026-11-30 | 2026-12-06 | P1-01 |
| P1-05 | #6 | Open corpora plus code-task datasets | 1 | 22 | Must | 2026-11-19 | 2026-12-03 | — |
| P1-06 | #8 | Portfolio site: scaffold and deploy | 2 | 8 | Should | 2026-11-28 | 2026-11-30 | — |
| P2-01 | #9 | Bootcamp mini-courses, block 2 | 2 | 12 | Must | 2026-12-03 | 2027-02-14 | P1-01 |
| P2-02 | #10 | Mini Project 3 | 2 | 20 | Must | 2026-12-05 | 2026-12-09 | P2-01 |
| P2-03 | #11 | Mini Project 4 | 3 | 24 | Must | 2026-12-19 | 2026-12-27 | P2-01 |
| P2-04 | #12 | Engineering-aware chunker v1: Tree-sitter + GeoPackage, IFC, Unity YAML, ShaderLab | 2 | 30 | Must | 2026-12-09 | 2026-12-17 | P1-05 |
| P2-05 | #13 | Repository-scale RAG on the GIS corpus, with dependency-graph embeddings | 3 | 22 | Must | 2026-12-27 | 2027-01-05 | P2-04 |
| P2-06 | #35 | Open-source contribution accepted upstream | 2 | 16 | Must | 2026-12-17 | 2027-01-30 | — |
| P2-07 | #37 | Engineering blog: synthetic data and LLM-judge evaluation (MP1–MP2 write-up) | 2 | 8 | Must | 2026-12-07 | 2026-12-08 | P1-04 |
| P3-01 | #16 | Bootcamp mini-courses, block 3 | 3 | 12 | Must | 2027-01-05 | 2027-02-14 | P2-01 |
| P3-02 | #17 | FIM fine-tune of a code LLM on engineering code (LoRA) | 3 | 24 | Must | 2027-01-08 | 2027-04-26 | P3-01 |
| P3-03 | #46 | Mini Project 5 | 3 | 18 | Must | 2027-01-10 | 2027-01-13 | P3-01 |
| P3-04 | #18 | Governance gateway skeleton: LangGraph, audit log, HITL gates, routing policy | 3 | 30 | Must | 2027-01-25 | 2027-03-13 | P2-04 |
| P3-05 | #20 | Eval harness: numerical drift counts as failure | 4 | 16 | Must | 2027-02-15 | 2027-04-07 | P2-04 |
| P3-06 | #47 | Standard code benchmarks and loop efficiency | 5 | 18 | Must | 2027-04-20 | 2027-04-24 | P3-05 |
| P3-07 | #22 | Research-paper blog: a coding-agent paper simplified | 3 | 8 | Must | 2027-02-07 | 2027-02-09 | — |
| P3-08 | #3 | General prerequisite (not applicable) | 1 | 30 | Must | 2026-11-09 | 2026-11-09 | — |
| P3-09 | #280 | Research-paper blog: a retrieval/RAG paper simplified (after MP3–MP4) | 3 | 8 | Must | 2026-12-28 | 2026-12-30 | P2-02 |
| P3-10 | #281 | Research-paper blog: a fine-tuning paper simplified (after MP5) | 3 | 8 | Must | 2027-01-14 | 2027-01-15 | P3-03 |
| P3-11 | #282 | Engineering blog: multi-agent engineering review in practice (MP6–MP7 write-up) | 3 | 8 | Must | 2027-01-26 | 2027-01-27 | P4-03 |
| P4-01 | #23 | Bootcamp mini-courses, block 4 | 3 | 8 | Must | 2027-01-13 | 2027-02-14 | P3-01 |
| P4-02 | #24 | Mini Project 6 | 3 | 30 | Must | 2027-01-14 | 2027-01-20 | P4-01 |
| P4-03 | #25 | Mini Project 7 | 3 | 24 | Must | 2027-01-20 | 2027-01-25 | P4-01 |
| P4-04 | #26 | Domain project (GIS corpus) | 4 | 20 | Must | 2027-03-15 | 2027-03-23 | P2-05, P3-04, P3-08 |
| P4-05 | #27 | Domain project (AEC corpus) with standards-compliance subagent | 4 | 20 | Must | 2027-03-23 | 2027-03-31 | P3-04, P3-08 |
| P4-06 | #28 | Domain project (M&S corpus) | 4 | 30 | Must | 2027-03-31 | 2027-04-07 | P3-02, P3-05, P3-08 |
| P4-07 | #30 | Bootcamp mini-courses, block 5 | 3 | 12 | Must | 2027-01-30 | 2027-02-14 | P4-01 |
| P4-08 | #31 | Mini Project 8 | 3 | 26 | Must | 2027-02-02 | 2027-02-07 | P4-07 |
| P4-09 | #29 | Engineering blog for engineering-firm decision-makers (persona-specific) | 3 | 8 | Must | 2027-02-09 | 2027-02-10 | — |
| P4-10 | #36 | Engineering blog for a general audience | 3 | 8 | Must | 2027-02-10 | 2027-02-12 | — |
| P4-11 | #38 | Portfolio outputs | 4 | 6 | Must | 2027-02-12 | 2027-02-13 | P4-07 |
| P4-12 | #48 | Portfolio milestones | 4 | 10 | Must | 2027-02-13 | 2027-02-15 | P4-11 |
| P5-02 | #21 | Werd: thin client over the gateway API (chat + approval surface) | 5 | 20 | Cut-first | 2027-04-26 | 2027-05-05 | P3-04 |
| P5-03 | #34 | Capstone integration, evals, docs and demo video on a rented 4-8 GPU node | 4 | 40 | Must | 2027-04-09 | 2027-04-18 | P4-04, P4-05, P4-06; external: Herd serving (independent Herd project, D-PLAN.55) |

## Gates and program marker

| ID | Milestone | Date | Issue |
| --- | --- | --- | --- |
| M0 | Track and specialization approved | 2026-11-11 | #39 |
| M1 | Gate 1: corpora chosen and licensed | 2026-11-22 | #40 |
| M2 | Gate 2: chunker parses all three domains | 2026-12-17 | #41 |
| L | AI Accelerator bootcamp end | 2027-02-14 | — |
| M3 | Gate 3: HITL and audit working before domain projects | 2027-03-15 | #42 |
| M4 | Gate 4: three domain projects pass evals | 2027-04-09 | #43 |
| M5 | Capstone demo | 2027-04-20 | #44 |

## Additional scope

| Workstream | Hours | Schedule |
| --- | ---: | --- |
| Reality capture and computer vision | 220 | Unbooked |
| AI-assisted design | 192 | 106 h booked 2027-05-05 to 2027-05-24 |
| Firm-wide AI implementation kit | 96 | Unbooked |
| Visualization, digital twins and XR | 168 | Unbooked |

Reference allowances are not engineering estimates or actual effort. See [capacity and gate policy](../plan/SCHEDULE.md) and [SDD ownership](../sdd/README.md).

The adopted November 7 workbook and historical scenarios are not reproduced here. The current registry and generated views preserve full issue identity; display IDs alone do not identify work.
