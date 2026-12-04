# SDD-16 — Capstone integration and demo

**Document home:** this planning repository; this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.3 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P5-03** Capstone integration, evals, docs and demo video on a rented GPU node — 40 h reference, Must, Phase 5, target 2027-04-09 to 2027-04-18 (adopted November 14), with Herd serving as an external dependency (D-PLAN.55). Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | M5 capstone demonstration target: approximately 2027-03-04 in Phase 5, after the real Gate 3 prerequisite and all three domain Gate 4 passes; course work follows the program schedule (last live lecture 2027-02-11). Phase 5 begins 2027-02-18; March 21 is a productization planning target, not a support cutoff. Capstone work continues past the target if needed. The online acceptance and offline rehearsal evidence in §6 remain required. |
| Repo | The platform repository, directory `capstone/` (SDD-00 D-00.1, PROPOSED; repo name OPEN – Chad, D-00.18; created at P1-05 under D-00.19's default). The capstone README is the platform README's capstone section (SDD-00 C-28) |
| Depends on | **Core:** Gate 4 evidence of P4-04 ([SDD-13](SDD-13-repo-qa-gis.md)), P4-05 ([SDD-14](SDD-14-pr-review-bot-aec.md)) and P4-06 ([SDD-15](SDD-15-test-generator-ms.md)) naming one core (SDD-09 G4-1); P3-04 ([SDD-10](SDD-10-governance-gateway.md): CLI, API, probe, `audit timeline`); P3-05 ([SDD-09](SDD-09-eval-harness.md): `aia-evals run --system replay`, `verify-evidence`); [SDD-08](SDD-08-standards-check.md) (`NUM001`, `AEC003`); a Herd OpenAI-compatible endpoint on each local node, keyed (separate Herd project); the off-host anchor store (SDD-00 D-00.7). **Full:** P5-05 and P5-01 (separate Herd project) for the rented segment; Herd serving several models as separate endpoints on one machine for the multi-model node; [SDD-11](SDD-11-werd-client.md) (page or Werd); SDD-00 GAP-00.2, .9, .13, .20, .24, .25. **Extended:** GAP-00.15, .29, .30, .33; Herd's anchoring gap. P5-01 is a prerequisite for the Full rented segment and does not block the local-fleet Core path. **Herd (D-PLAN.55, November 28, 2026):** Herd's design documents and rows P5-01, P5-05 and P5-07 now belong to the separate Herd project. The capstone treats Herd serving on the local nodes, and the Full segment's Herd items, as external dependencies with no row in this plan. |
| Consumed by | Legacy extra Blog 3 (issue #37, outside the new baseline pending disposition); P1-06 portfolio site (the video); MASTER_PLAN (M5 exit criteria); the external review of G-5 |
| Evidence | [models-fleet-rental](../research/models-fleet-rental.md), [gpu-env-vllm](../research/gpu-env-vllm.md), Herd's documented interface, [llama-router-multi-model](../research/llama-router-multi-model.md), [gateway-governance](../research/gateway-governance.md), [clients-auth](../research/clients-auth.md), [evals-sandboxing](../research/evals-sandboxing.md), course requirements (not reproduced; D-PLAN.20), [local-engine-agent-protocol](../research/local-engine-agent-protocol.md); [SDD-00](SDD-00-system-architecture.md) v0.3 and the component SDDs through SDD-15; the two schedule files; primary sources in Appendix A. D-PLAN.n are registered in `../plan/DECISIONS.md` |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course work follows the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P5-03**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

P5-03 turns three projects that passed Gate 4 by February 5 into one product an outside reviewer can watch. One gateway instance on the gateway host serves Repo Q&A (GIS), the PR Review Bot (AEC) and the Test Generator (M&S) on one core, routes across the local Herd-served nodes and anchors its audit trail on an off-host anchor store. The online acceptance take plus offline local rehearsal prove named approval/denial, audit verification, routing/failover and two seeded numerical drifts. **Core, 48 h**, is Phase 5 capstone work from February 12, targeting an approximately March 4 demo. **Full, 34 h**, adds the rented segment, multi-model node, browser decisions, local forge and adopter kit when their prerequisites and capacity exist. **Extended, 15 h.** Normal capacity is 40 h/week. March 21 is a planning target; capstone work continues past the target if needed. The main risk is that overdue course work or a core fix consumes the integration window and requires three comparable gate reruns.

**Decisions Chad needs to make** (detail in §4.2 and §9.1; all PROPOSED)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-16.1 | Where does the capstone run, and when does the rented node join? | Core on a local multi-node deployment, recorded in Phase 5 toward the approximately March 4 demo; the rented 4x RTX PRO 6000 segment under Herd is Full, recorded after P5-01's rented proof | Gate 4 review (R40: 2027-01-24) |
| D-16.6 | If cut-ladder rung 5 defers the M&S adapter, what ships? | Keep all three live domains for Core; a two-domain presentation is explicitly partial and needs a scope exception | P4-06 start (R40: 2027-01-17) |
| D-16.2 | Demo date and format? | Record in P5-03, program review, M5 targeted around 2027-03-04 in Phase 5 | P5-03 start (R40: 2027-01-30) |
| D-16.3 | How does the gateway host serve two models with one served model per node in Core? | Core: switch modes `serve` and `testgen` through Herd on camera. Full: the multi-model node is the second inference node. Never a hand-started router on the gateway host | Gate 4 (R40: 2027-01-24) |
| D-16.4 | How is the drift failure made to happen on every take? | A seeded-defect PR caught by a deterministic rule and a seeded replay failed by the harness, both labeled "seeded"; live drift segments are Extended | P5-03 start (R40: 2027-01-30) |
| D-16.5 | Rented node, provider, model and cloud spend (Full) | 4x RTX PRO 6000 VM at Hyperstack; DeepSeek-V4-Flash-0731, then GLM-5.3-Flash NVFP4, then Qwen3.5-122B-A10B NVFP4; 130 USD planned, 250 USD ceiling; 8x only for MS-10 | First paid session: MS-8 start, after P5-01 (R40: 2027-02-24) |

Current direction selects the capstone (D-PLAN.16); the General prerequisite does not apply (D-PLAN.15). Course obligations follow the program schedule, and all three domain gates precede the capstone. Phase 5 starts February 18, with an approximately March 4 demo and March 21 planning target; capstone work continues past the target if needed. Capacity is 40 h/week. The local-fleet Core path avoids a new vLLM dependency; a rented segment remains Full and conditional on real readiness.

## 2. Goals

### 2.1 Goals
- **G-1** (Core) Three domain projects run live on one gateway instance and one core: Repo Q&A on the GIS corpus, the PR Review Bot on the AEC corpus, the Test Generator on the M&S corpus.
- **G-2** (Core) A named approver approves one governed write and denies another on screen, and the session's audit trail verifies against a checkpoint anchored off the gateway host.
- **G-3** (Core on the local nodes, Full on a rented node) Herd serves every model of the governed demo from the local nodes; the routing decisions across them are visible; scale is shown with measured numbers. Full adds a rented 4-GPU node whose Herd endpoint uses the vLLM engine.
- **G-4** (HANDOFF §3, "numerical drift = fail"; Core) A numerical-drift check fails and stops the change twice: in the review an approver reads before anything is posted, and at the eval gate.
- **G-5** (Core kit, Full adopter kit) The demo is ready for an external review on short notice: a recording, a live runbook proven within the week, and evidence behind every claim.
- **G-6** (Program; Core) Program-side acceptance per the course requirements (not reproduced; SDD-00 C-28).
- **G-7** (Product roadmap; Full) The box story end to end: decisions in a browser, every write and checkpoint on local hardware, production-grade engine protection, several Herd-served models on one machine, each its own registered endpoint.

### 2.2 Non-goals

| Not in P5-03, any tier | Where it goes |
| --- | --- |
| The gateway, its keys or its audit trail on the rented node | Never (SDD-00 §7.3) |
| The executor split | SDD-10, GAP-00.28 (Extended there); the demo states cooperative enforcement (SDD-00 C-29) |
| Gating a third-party agent's own file and shell tools | Not claimed (SDD-00 §3.6); MS-10 shows the MCP path once GAP-00.15 lands |
| Reading drawings; executing code that drives Windows-native CAD or GIS tools | Not claimed (models-fleet-rental risks; SDD-00 D-00.13) |
| Project features beyond their Gate 4 commits | Each project's roadmap; the capstone runs the gated commits (FR-3) |
| PostgreSQL or Qdrant as tested paths | SDD-00 GAP-00.16; described as not exercised (C-29) |
| A portable on-site fleet | Roadmap; reviewers see the recording or a screen-shared live run |
| Unity, Unreal or Godot test execution | SDD-15 roadmap |
| The open-source PR, the blogs, the portfolio | P2-06, P3-07, P4-09, P4-10, P1-06 |

### 2.3 Failure conditions
The capstone fails, even if every step runs, when any of these holds:
- A Gate 3 negative test fails on the capstone instance with all three adapters loaded.
- A project runs at a commit, or the gateway on a core, that the evidence on screen does not name, with no re-run (FR-2, FR-3).
- A `restricted` request reaches an endpoint off the box, or a schema-bound step is served by an endpoint without `json_schema`.
- A number on screen or in the kit (benchmark, metric, price) has no committed file or dated source behind it.
- A seeded defect or seeded drift is presented as an organic event.
- The audit segment calls events "tamper-evident" that no anchored checkpoint covers (SDD-00 C-29).
- The rented node is presented as part of the box or as an adopter's own node without the off-box statement, or money is spent before its checklist passes or beyond the ceiling.
- A demo surface (page, Werd, facade) can do something the CLI and the API cannot (SDD-11 G-3).
- Client data, non-public course material or anything under the [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion appears in a recording.

## 3. Requirements

### 3.1 Functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | One gateway instance hosts the three projects and the three adapters from `capstone/config/gateway.yaml` | `aia-gateway serve --config capstone/config/gateway.yaml` starts; the chain holds `adapter.registered` for `gis`, `aec`, `ms` and the three projects; one run of each project ends `succeeded` | Core | SDD-00 D-00.3; HANDOFF §3 |
| FR-2 | Same core: the deployed checkout's `core_tree_sha256` equals the value in the three Gate 4 EvalManifests, or in their re-runs on a newer core (GAP-00.24). Also match deployed project/adapter commits, model file hashes, prompts, indexes, settings and image digests to the cited run manifests; matching the shared-core hash alone proves no domain behavior. A product configuration cites its fresh post-gate evidence alongside the original Gate 4 evidence. | `capstone/scripts/same_core` exits 0: `aia-evals verify-evidence --local` over the three run directories, plus the SDD-00 §5.16 recipe applied to the checkout; a deliberately changed adapter or model with an unchanged core hash is refused | Core | SDD-00 §5.16, C-22; SDD-09 G4-1 |
| FR-3 | Freeze: from the Gate 4 commits to the Core recording nothing changes under the seven core package directories or in the three project packages unless the affected suites are re-run first | `git diff --quiet <gate tag> HEAD -- <paths>` per repository, or fresh comparable baseline/system/confirmation manifests containing the deployed identities | Core | SDD-00 D-00.21, GAP-00.24 |
| FR-4 | Fleet registration (GAP-00.26): `capstone/config/fleet.yaml` holds at least one endpoint on each local node, each with a probe record at most 7 days older than the take [choice]; the second inference node's llama.cpp endpoint requires an engine key | The loader accepts the file; a dated probe JSON per endpoint; at S0 every endpoint `up` except `node1-testgen`, which mode `serve` leaves inactive until S5; a one-token completion per node in the readiness log | Core | SDD-00 §5.13, §7.2 |
| FR-5 | Engines bind loopback; remote engines are reached only through a secure remote connection that ends in a Unix socket in a mode-0700 directory under the gateway's data directory; the connection credential reaches only the engine port; every llama.cpp engine requires its key | Per node the two SDD-00 C-8 negative tests are refused or unreachable; `stat` shows 0700; a command run with the connection credential fails | Core | SDD-00 D-00.5, C-8, §7.4 |
| FR-6 | Routing across the fleet: S3 and S6 show `route.decided` with candidates on every local node and a `why_not` for each skipped one; one run has `fallback_taken: true`; a schema-bound run with no eligible healthy endpoint is refused. The optional second inference node first passes SDD-13 FR-23 numeric and dev qualification in MS-1; no unmeasured endpoint answers an engineering question. `cap-qa` is off in Core and only enabled after its tool-loop dependencies and endpoint qualification pass. | Assertions on those events; the refused run has zero `model.called` and zero `egress.attempted`; an unqualified endpoint cannot be selected for a domain answer | Core | SDD-00 §3.5, §5.14, C-4 |
| FR-7 | Approval on screen: write-class proposals pause; the preview and findings show on the surface D-PLAN.3 picks (the CLI approver in Core); `eng.reviewer` approves at least one item and denies another with a reason | `approval.requested`; `approval.decided` with `same_as_requester: false`; one executed and one denied item; the recording | Core | SDD-00 §3.4, D-00.8 |
| FR-8 | Audit on screen: `audit timeline` prints S4's run; after the gateway stops and its shutdown checkpoint is pushed, `audit verify` exits 0 with no events after the last anchored checkpoint; a one-character edit in an export copy makes `audit verify --from-export` exit 1 naming that line's `seq` | Terminal capture in the recording and the run log | Core | SDD-00 D-00.7, §5.12, C-29 |
| FR-9 | Drift caught at review (seeded): on the seeded-defect PR the standards lane returns a Finding with `rule_id` `NUM001` or `AEC003`, `level: error`, `basis: deterministic`, ranked blocker in the review the approver reads before anything is posted | `standards.check` executed in the run; the finding in the run output and in the approval preview | Core | SDD-00 §5.8, D-00.14; SDD-14 G-2 |
| FR-10 | Drift caught at the gate (seeded): replaying one suite's Gate 4 outputs with one must-pass number moved outside its tolerance gives `NUMERIC_DRIFT` and a failing suite; the unseeded replay passes | Two `aia-evals run --system replay` reports, exit 1 then 0; the fixture file name contains `seeded-drift` | Core | SDD-09 FR-6, FR-13; evals-sandboxing §9 |
| FR-11 | The M&S segment executes generated tests only through `sandbox.run` with `network: none`, and tests enter the workspace only through an approved create-only write | `tool.executed` for `sandbox.run` carries the image digest; cell I-13 passes | Core | SDD-00 D-00.13, C-11; SDD-15 G-2, G-4 |
| FR-12 | `capstone/demo/steps.yaml` lists every step with its tier, commands and assertions (§4.3); `capstone/demo/run --profile core` defaults to acceptance mode and exits 0 only when every Core assertion holds with no skipped steps | One complete online Core acceptance log plus rehearsal 2's offline log with all local assertions passed and S4 explicitly skipped; the rehearsal is not a Core pass | Core | the planning analysis (M5) |
| FR-13 | `capstone/demo/reset` starts a new take: a new instance name and data directory, so a new audit chain under its own `log_id`; the pinned indexes copied in; forge and workspace fixtures restored; demo keys created. Retain all prior take directories, audit chains and anchors. Reset only a resolved, allowlisted disposable workspace and sandself-hosted forge fixtures; refuse dirty non-fixture trees and paths outside that root. Administrative fixture preparation is explicitly outside the governed demo, uses a separate operator credential and logs every action. | Timed log within NFR-2; S0 passes after it; a path-escape or old-take target is refused and previous evidence remains byte-identical | Core | G-5; SDD-00 D-00.7 |
| FR-14 | The Core cells of the integration matrix (§6.2) pass on the live instance; manual cells have logs | JUnit report and logs under `docs/gates/M5/matrix/` | Core | SDD-00 C-2, C-20, D-00.16 |
| FR-15 | Local-node benchmarks: GuideLLM results for every local endpoint, each with a `bench-manifest.json`; every throughput or latency number in the demo or the kit cites one of these files or Herd's rented results | Files present; `SCALE.md` review | Core | models-fleet-rental §5 |
| FR-16 | A 10–15 min walkthrough [choice] and the short video, both cut from one passing run, carrying the SDD-00 C-29 and R-00.13 statements and "seeded" labels on S4 and S7 | Files with checksums; that run's log; a review note | Core | Course requirements (not reproduced); SDD-00 C-29 |
| FR-17 | Evidence Pack (GAP-00.21, capstone share) per the course requirements (not reproduced) | §8.1 items | Core | SDD-00 C-28 |
| FR-18 | Readiness checklist (§8.2) complete for the Core tier | The checklist with its evidence | Core | G-5 |
| FR-19 | Reduced presentation contingency (D-16.6): two live projects plus recorded M&S evidence may be prepared only under an explicit scope exception. This is a partial demonstration, not completion of Core M5 or fulfillment of the three-domain integration requirement. | The runner labels the profile `partial`, reports the absent M&S segment and never emits a Core M5 pass | Extended, conditional | the planning analysis rung 5; SDD-15 D-15.5 |
| FR-20 | Rented segment (D-16.1): `rented-vllm` (`location: rented`, `max_label: public`, `via: unix_socket`) loads only with the egress scanner configured; one governed `public` run routes there and a `restricted` run never does; a GuideLLM sweep and one `vllm bench serve` cross-check run on the node; the segment states that the node stands in for an adopter's node and is treated as off the box | Loader accepts; `egress.attempted` allowed for the public run; `why_not: location rented` on the restricted run; sweep files; session log under the ceiling | Full | SDD-00 §7.3, C-7; Herd's rented-node goal |
| FR-21 | Multi-model node: the second inference node exposes at least three Herd-served models, each a separate registered endpoint with its own readiness; the gateway routes by task with no mode switch; retrieval uses the Herd-served embedder and reranker after the re-index (GAP-00.25), and only then is the R-00.13 statement withdrawn | `fleet/status` lists per-model readiness; I-18 passes; the new IndexManifest records an `http` embedder | Full | SDD-00 D-00.5, R-00.13; llama-router-multi-model §6 |
| FR-22 | Browser surface: S4 and S5 decisions are made in the approval page or Werd with client-computed `seen` hashes; the run's events show in a timeline view; the CLI path stays as the fallback | `approval.decided` with `authn: session`; I-22 passes; the recording | Full | SDD-11 G-1; SDD-00 C-9 |
| FR-23 | All on the box: the PR bot posts to a self-hosted Git forge (product target; GAP-00.13) and any remote local nodes sit behind the Caddy allowlisting proxy (GAP-00.10), so the local Full steps execute with the uplink cut and no hosted forge dependency; the rented segment is explicitly skipped in this rehearsal and still requires a complete online Full acceptance run | Offline Full rehearsal log opening with a failing public `curl`, actual S4.1 execution and `SKIPPED_OFF_BOX` for rented steps; I-19 and I-20 pass | Full | SDD-00 §2.2, GAP-00.10, GAP-00.13 |
| FR-24 | IDE-agent segment: an IDE agent's model traffic goes through the OpenAI-compatible facade (GAP-00.9) with a `service` key bound to `repo-qa`; one FIM completion comes from `node1-tuned` in mode `generate`; the segment states that the agent's own tools are not gated | `route.decided` and `model.called` for the agent's calls; zero `tool.*` events from them; I-21 passes | Full | SDD-00 D-00.4, §3.6; SDD-12 D-12.7 |
| FR-25 | Adopter kit: `controls.md` (GAP-00.27), `DEPLOY.md`, `PILOT.md` and `SIZING.md`, the last with cost per million output tokens at the rental price and at an amortized purchase price | Every number cites a committed file or a dated source; review note | Full | gateway-governance §7; models-fleet-rental §3, §5 item 6 |
| FR-26 | Live variant: a live run from cold within NFR-7, proven at most 7 days before a review, with a rehearsed switch to the recording; a live rented slot only if the node is up 90 min before it | Dated `run --check` log; drill log | Full | models-fleet-rental §6 |
| FR-27 | 8x layout: on an 8x RTX PRO 6000 node, the anchor model at TP=4 beside worker replicas and an embedder and reranker as separate Herd-served endpoints; GuideLLM per model; one governed `public` run per model class | Per-model benchmark files; session log under the ceiling | Extended | models-fleet-rental §3.2; the separate Herd project |
| FR-28 | Governance upgrades on screen: a third-party agent's write through the MCP facade waits for approval (GAP-00.15); the approver signs in through OIDC (GAP-00.29); a second person, enrolled by code with an enforced scope, decides (GAP-00.30) | I-23 and I-24 pass; the recording | Extended | SDD-00 D-00.4, D-00.6 |
| FR-29 | Herd and gateway records side by side: one mode switch made through Herd appears in Herd's documented audit output and as `endpoint.health_changed` in the gateway's; the joint verifier (GAP-00.33) passes | Both verify outputs and the joint report | Extended | SDD-00 D-00.7; Herd (separate project) |
| FR-30 | Live drift segments: the GIS suite run live on `node3-chat` with `--against` the Gate 4 run, reported as a drift comparison and never as gate evidence; an M&S seeded solver-constant change caught by accepted tests in the sandbox | The comparison report; the failing sandbox JUnit | Extended | evals-sandboxing §9; SDD-09 FR-13 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | The Core script S1 to S10 takes at most 45 min wall clock [choice], the mode switch included; the Full profile at most 60 min [choice] | Run-log timestamps | Core; Full | A review slot |
| NFR-2 | `reset` takes at most 15 min [choice] | Timed log | Core | F-2 in §8.2 |
| NFR-3 | Rehearsal 2 runs with internet uplink cut and LAN up. Local Core assertions pass; S4 GitHub execution is explicitly `SKIPPED_HOSTED` and is proved by the separate online recording. Full S4.1 on the self-hosted forge is actually executed offline. No prerecorded segment counts as a live assertion. | The log records uplink loss, all local results and the hosted skip; the online take contains the complementary S4 execution | Core | Ground rule 8; SDD-00 C-14 |
| NFR-4 | Rehearsal 2 and the recording agree on every local assertion; NFR-3's explicit offline hosted skip is the only permitted result difference; model text may differ | Diff of the assertion columns of the two step-run logs | Core | local-engine-agent-protocol BL 8 |
| NFR-5 | Rented spend: no paid hour before the checklist passes; a hard stop timer per session; totals under the D-16.5 ceiling | Checklist dated before the first session-log row; the session log | Full | models-fleet-rental §6; Herd's documented behavior |
| NFR-6 | No API key, engine key, forge token, signing key or license number appears in a recording or a log; demo keys are revoked after the recording | Review of the recording; `aia-gateway keys list` after revocation | Core | SDD-00 C-7 |
| NFR-7 | A live run from cold (machines on, Herd serving, secure connections up, preflight, `run --check`) completes in under 60 min [choice] | `RUNBOOK.md` timing log | Core | G-5 |

### 3.3 Constraints
- **C-1 Location.** The platform repository's `capstone/` (SDD-00 D-00.1). Capstone files are configuration overrides, scripts and documents; no package imports anything under `capstone/`.
- **C-2 Gateway host.** A Linux or WSL2 host with a CUDA GPU, the data directory on a local Linux filesystem, the gateway bound to loopback only (SDD-00 §7.1, D-00.15). Never on the rented node (SDD-00 §7.3).
- **C-3 Engines.** llama.cpp at the platform's pinned build on the llama.cpp nodes (SDD-00 §7.1); a reasoning engine that lacks schema-constrained output registered without `json_schema` (local-engine-agent-protocol BL 4); vLLM at the platform's vLLM pin on the rented node (0.33.0 on 2026-11-05, re-pinned when P5-01 starts).
- **C-4 Models** (REVISIT at Gate 4: the list churns, models-fleet-rental risks). Endpoint roles, not machines: a 27B chat model as `node1-chat`; a 7B coder model as `node1-testgen` (SDD-15's arm D only if D has more paired wins than losses against C and passes FR-21's separately frozen same-model gate against B, SDD-15 D-15.2); the variant SDD-12 D-12.2 names as `node1-tuned` (Full; research-conflicts item 19); a long-context reasoning model as `node2-reason`; a mid-size MoE chat model as `node3-chat`; in Full, an embedder and a reranker on the second inference node; rented models per D-16.5. Concrete models and quantizations are fixed at Gate 4 from models-fleet-rental §1. All Apache-2.0 or MIT (models-fleet-rental §1), checked against `config/model-licenses.yaml` (SDD-00 C-17).
- **C-5 Data.** Public corpora from the Gate 1 manifests only; `restricted` appears only as a label raised on public data; nothing under the [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion; no non-public course material in a public file (SDD-00 C-26, D-PLAN.20).
- **C-6 Encryption.** `restricted` runs on the gateway host only after the volume holding the gateway's data directory uses encryption at rest (SDD-00 D-00.12); otherwise those steps run at `internal`.
- **C-7 Rented node.** A VM, not a container (models-fleet-rental BL 8); `max_label: public`; reached through a secure remote connection to a Unix socket; registered only with the egress scanner (GAP-00.20); deleted after each session.
- **C-8 Benchmarks.** GuideLLM v0.8.1 (Apache-2.0) on each node against its own loopback endpoint, the engine key passed as the `openai_http` backend's `api_key` (GuideLLM backends guide); `vllm bench serve` once as a cross-check on a rented node (models-fleet-rental §5).
- **C-9 Program format.** Per the course requirements (not reproduced; SDD-00 C-28).
- **C-10 Tools.** Docker Desktop is a developer convenience, never a product dependency (SDD-00 C-19); a screen recorder is used to record, not shipped.
- **C-11 Hours.** Actual hours are recorded per milestone and tier; the SDD-00 ledger rows built here (GAP-00.21, GAP-00.26, GAP-00.27, GAP-00.10) are recorded under their ids (SDD-00 C-30).

## 4. Design

### 4.1 Overview
The capstone adds configuration, scripts and evidence, not product code. One gateway instance, named per take (`capstone-t<NN>`), runs on the gateway host with its own data directory and audit chain; it loads the three adapters and the three projects at their Gate 4 commits, reads `capstone/config/fleet.yaml` and serves the approval surface D-PLAN.3 picks. A step runner drives a fixed story (§4.3) and asserts on audit events, output schemas and exit codes rather than on model text, so two takes can differ in wording and still prove the same facts (NFR-4). Herd is the serving layer on every node and sees no request (SDD-00 §3.1). One script carries two editions. The **fleet edition** runs the `core` profile on local hardware and is recorded in Phase 5 toward the approximately March 4 demo. The **rented-node edition** runs the `full` profile, which adds the rented segment, the multi-model node, browser decisions, a self-hosted forge (product target) and proxy and the IDE-agent segment; it is recorded in the product horizon once its upstream rows land (§5).

```mermaid
flowchart LR
  subgraph cl[Clients on the gateway host]
    run[Demo runner and CLI]
    ui[Approval page or Werd - Full]
    ev[Eval harness]
    ide[IDE agent via the facade - Full]
  end
  subgraph ws[Gateway host]
    gw[Capstone gateway]
    sb[Sandbox containers]
    e1[Herd and llama.cpp CUDA]
  end
  subgraph lan[Local network]
    e2[Reasoning node Herd]
    e3[Second inference node Herd and llama.cpp]
    anc[Off-host anchor store and self-hosted forge]
  end
  rn[Rented node Herd and vLLM - Full]
  run & ui & ev & ide --> gw
  gw --> sb
  gw -->|loopback and engine key| e1
  gw -->|secure connection to a unix socket| e2 & e3
  gw -->|signed checkpoints and self-hosted forge posts| anc
  gw -.->|public label only| rn
```

**Node roles with one served model per node.** SDD-00 resolved research-conflicts item 9: one served model per node in Core, GPU modes switch which model a node serves, and embedder and reranker run in process (SDD-00 §7.2, R-00.13). The node roles the design requires therefore appear as follows; models per C-4.

| Node (requirement) | Planned role | Core | Full | Extended |
| --- | --- | --- | --- | --- |
| Gateway host (a single CUDA GPU) | Code completion | `node1-chat` (27B) in mode `serve`; `node1-testgen` (7B) in mode `testgen`, switched through Herd on camera | `node1-tuned` (FIM) in mode `generate` for the facade segment | – |
| Reasoning node (optional) | Long-context reasoning | `node2-reason` (122B-A10B): tool steps without a schema; skipped by capability for schema-bound steps | Behind the Caddy proxy (GAP-00.10) | – |
| Second inference node (optional) | Embeddings or a second model | `node3-chat` (35B-A3B): failover target for schema-bound steps | `node3-chat`, embedder and reranker as separate Herd-served endpoints; retrieval through them after the re-index (GAP-00.25) | – |
| Off-host anchor store | Audit anchor | Anchor repository, push-only key | A self-hosted Git forge (product target; GAP-00.13) | – |
| Rented node | Scale; stands in for an adopter's node | – | 4x RTX PRO 6000 (D-16.5), Herd's endpoint with the vLLM engine, `rented-vllm` | 8x layout (FR-27) |

The gateway host switches instead of co-hosting, because the 27B and the 7B with their caches beside desktop use on a single GPU are unproven (`[unverified]`; SDD-00 §7.4), and because a hand-started router there would fail SDD-00 C-8: router mode starts its child servers on loopback without the API key (llama-router-multi-model §3, upstream issue #30349), so any other local process could call them.

**Fleet networking and engine protection** (SDD-00 D-00.5, §7.4 applied; every row has a test in §6.2)

| Hop | Path | Protection | Test |
| --- | --- | --- | --- |
| Client to gateway | Loopback on the gateway host, which may include other local processes (for example processes of other OS users) | Key or session on every route but `/healthz`, `/ui/*` and `POST /session`; `Host` allowlist (SDD-00 C-9) | I-2, I-3 |
| Gateway to `node1-*` | The engine's loopback port; both entries name the same port and the served-model check tells them apart [choice] | the engine key Herd creates for the endpoint, imported by `aia-gateway keys engine --import`; loopback bind | I-12 from another local process (refused) and another LAN host (unreachable) |
| Gateway to any remote local nodes | A secure remote connection that ends in a Unix socket under the gateway's data directory | Socket in a mode-0700 directory of the gateway's OS user; the connection credential reaches only the node's loopback engine port and cannot run commands [choice]. The optional second inference node's engine also needs its key | I-12 per node; a command attempt with the connection credential fails |
| Gateway to the off-host anchor store | git with a push-only key | Force-push disabled on the anchor repository (forge setting `[unverified]`, SDD-00 D-00.7) | I-11 |
| Gateway to the rented node (Full) | A secure remote connection to a Unix socket; the VM exposes only that connection | `max_label: public`; the egress scanner before every call (SDD-00 C-7); vLLM's key is not a boundary (gpu-env-vllm BL), so its port stays on the VM's loopback | I-16 |
| Gateway to the Caddy proxy (Full) | HTTPS to Caddy on each remote local node, engine on the node's loopback | Path allowlist and one node token held by the gateway (clients-auth §4; GAP-00.10) | I-19 |
| Gateway to Herd management | None (SDD-00 TB-6); operators manage Herd separately | – | – |

Per engine (clients-auth §4): llama.cpp accepts several keys and leaves `/health` public; `mlx_lm.server` has no authentication and "is not recommended for production", so it is registered with `auth.kind: none` only behind a secure socket connection (SDD-00 §5.13); vLLM's `--api-key` covers only `/v1`, `/v2`, `/inference` and `/cohere` and leaves `/load`, `/pause` and `/metrics` open. A node's engine port never binds beyond loopback.

**Routing rules in `capstone/config/policy.yaml`** (instances of SDD-00 §5.3; first match wins; ids are [choice])

| Rule | When | Allow | Prefer | What the demo shows |
| --- | --- | --- | --- | --- |
| `cap-testgen` | project `test-generator` | `local`: `node1-testgen` | – | M&S on its Gate 4 reference endpoint (SDD-15 §4.6) |
| `cap-scale` (Full; rented sessions only, a `config.changed` at restart) | label `public`, project `repo-qa` | `rented`, `local` | `rented-vllm` | One governed run off the box; `restricted` runs never match, and invariant 1 forbids them anyway |
| `cap-qa` [Full; off until SDD-13 MS-6, SDD-07 tools and per-endpoint evidence pass] | project `repo-qa` | `local`: `node2-reason`, `node1-chat`, `node3-chat` | `node2-reason`, `node1-chat` | Measured tool-loop routing only: every selected endpoint has SDD-13 FR-23 numeric/dev evidence; the schema-bound answer never routes to an endpoint without json_schema |
| `cap-local` | labels `public`, `internal`, `restricted` | `local`: `node1-chat`, `node3-chat`, `node2-reason`; Full adds the second inference node's models | `node1-chat`, `node3-chat` | Capability filtering, failover, refusal |

If SDD-13's loop does not ship, `node2-reason` serves no governed call in Core; it appears as a skipped candidate (no `json_schema`) in S3 and S6 and with its benchmark in S9, and the Full facade segment routes plain chat to it. Egress entries (SDD-00 §5.3): Core has one, `forge-github` (`api.github.com`, `max_label: public`), for S4's post, which stays `ask` and needs the reviewer's decision; Full replaces it with `forge-box` (a self-hosted forge host (product target), `max_label: restricted`). The forge token is held by the executor only (SDD-00 D-00.8).

**Gateway-host modes.** Use SDD-00 `serve`, `testgen` and Full `generate` without changing GPU ownership. Drain active runs, stop the old model through Herd, set `gateway.yaml.gpu_mode` to the next mode and restart the gateway (configuration is restart-applied), then start the new model through Herd and probe it before admitting runs. Restart preserves the take's instance/data directory and audit chain. Only endpoints in the declared mode are eligible; same-port entries are mutually exclusive, and a mismatched served model is still refused. S5 and S6 assert `mode_inactive` for the old role and the new role's readiness. Default serving and eval identities are distinct; gate probes do not substitute for capstone serving probes.

### 4.2 Design decisions
SDD-00 already chose for research-conflicts items 7, 8 and 9; this SDD applies those choices. Conflicts this SDD resolves:

| Conflict | Resolution | Why |
| --- | --- | --- |
| The planning target "rented node as the primary path, fleet as fallback" against R40, where the Herd chain finishes after the course end and a capstone that requires the rented path misses by 10 days (R40-HV) | Local fleet is Core; the rented segment is Full (D-16.1) | Must work cannot wait on Should work; HANDOFF §5 names the fleet as the fallback |
| A hand-started llama.cpp router was proposed for the capstone if Herd serving is missing, against SDD-00 C-8 | No router endpoint on the gateway host; router mode only on a node reached by a secure socket connection, and only in Full | Router children run on loopback without the key (llama-router-multi-model §3) |
| models-fleet-rental §2 puts two models on the gateway host and three on the second inference node, against one served model per node in Core | Core: modes on the gateway host, one model per node; Full: the second inference node's multi-model endpoints | SDD-00 D-00.5, R-00.13 |
| models-fleet-rental §6 "record on the rented node, live local nodes on the day", against local-first | Two editions of one script; the fleet edition never depends on the rented one | Each edition passes on its own |
| SDD-14 D-14.5 (GitHub sandbox, label `public`) against an offline demo (ground rule 8) | Core: S4's post is the one step labeled `hosted`; Full: posts go to a self-hosted forge (product target; GAP-00.13) | The Core default follows the owning SDD |
| FIM model variant (research-conflicts item 19) | `node1-tuned` serves exactly SDD-12 D-12.2's variant (proposed there: the base 7B plus its adapter) | SDD-00 gives the choice to SDD-12 |

**D-16.1 Where the capstone runs, and when the rented node joins**

| Option | Solo developer: 40 h/week | On-prem adopter |
| --- | --- | --- |
| A. Local fleet only, in both horizons; scale from local benchmarks plus Herd's rented-node results | 0 USD; no dependency on Should work | No numbers for an adopter's node beyond Herd's one session |
| B. Local fleet as Core (fleet edition, recorded in Phase 5 toward the approximately March 4 demo); a rented segment under Herd's vLLM engine as Full (rented-node edition, after P5-01's rented proof) | No old R40 margin is carried forward; Full needs Herd's rented-node results (P5-05, P5-01) and GAP-00.20; 9.5 h and about 130 USD | Rented-node numbers served by the product's own serving layer, with the off-box statement |
| C. As B, vLLM started by hand (`managed_by: manual`) | No Herd-chain dependency; same hours and spend; the segment must say Herd is not serving | A weaker Herd story |
| D. The whole demo on the rented node, as the workbook title reads | R40-HV: capstone −10 d; every segment on hardware with no guaranteed stock and a running meter (models-fleet-rental §4.2) | Contradicts SDD-00 §7.3: the rented node is never part of the box and takes only `public` data |

**Recommendation (PROPOSED): B.** Core uses the local nodes for the approximately March 4 Phase 5 demo. A rented Full segment joins that recording only if Herd's rented-node results, GAP-00.20, the authorized cloud budget and at least its estimated 9.5 h of work plus dependency/retest capacity are explicitly scheduled. Otherwise record the complete fleet Core first and the rented segment later. The program schedule does not move the local-fleet capstone into the live phase, nor does the March demo target authorize bypassing the Herd/vLLM readiness checks. No old R40 placement proves readiness.

**D-16.2 Demo date and format**

| Option | Solo developer | Program and adopter |
| --- | --- | --- |
| (a) Record in Phase 5 around 2027-03-04; program review; M5 targeted around 2027-03-04 in Phase 5 | Deterministic; survives a node failure; one recording serves the program, Blog 3 and outside reviewers | Matches the program's demo format (per the course requirements, not reproduced) |
| (b) A live demo only | One take; a live failure is the record | A review without a reusable artifact |

**Recommendation (PROPOSED): (a)**, targeting an approximately 2027-03-04 recording and the next available program review. Phase 5 runs February 12 to March 21 as the planning window; capstone work continues past the target if needed. March 4 is the owner's target, to validate against dependencies and available capacity.

**D-16.3 Two gateway-host roles with one served model per node**

| Option | Solo developer | Adopter |
| --- | --- | --- |
| (a) Switch the gateway host between `serve` (27B) and `testgen` (7B) | Herd supervises every model; the Test Generator runs on its Gate 4 reference endpoint; each switch reloads a model, time `[unverified]` | The switch itself is a routing demonstration: health events and `why_not` appear live |
| (b) Serve the 7B from the second inference node; keep the 27B on the gateway host | No switch; the M&S run is on another backend, not its reference configuration, so it is a drift comparison, not gate evidence (evals-sandboxing §9) | Simpler flow |
| (c) A hand-started llama.cpp router on the gateway host | 1–2 h; Herd does not supervise it | Fails SDD-00 C-8: unauthenticated child servers on loopback |
| (d) Several Herd-served models side by side on the gateway host's GPUs | Needs later Herd project milestones; VRAM fit unproven | Two models on one node under Herd |
| (e) Keep (a) and show several models on the second inference node (Full, MS-7) | `node3-chat` and the two 0.6B models must fit the node's addressable GPU memory, `[unverified]` (models-fleet-rental §2) | The planned role of the second inference node, served by Herd |

**Recommendation (PROPOSED): (a) in Core, (e) in Full, (b) if rehearsal 1 measures a switch above 3 min [choice], never (c).** Why: every model shown stays under Herd (HANDOFF §2), the M&S segment stays on its gated configuration, and (c) breaks a governance rule the demo claims. REVISIT at Gate 4, when SDD-13 to SDD-15 fix their reference endpoints. Default: (a).

**D-16.4 How the drift failure is staged**

| Option | Solo developer | Adopter |
| --- | --- | --- |
| (a) S4: a seeded-defect PR caught by the deterministic standards lane; S7: a replay of one suite's Gate 4 outputs with one must-pass number moved outside its tolerance | Deterministic on every take; reuses SDD-14's defect catalog and SDD-09's `replay` adapter; about 1.5 h of fixtures | Both catch points, labeled "seeded": the method the PR bot's own evals use (evals-sandboxing §7) |
| (b) A live re-run on another engine (`node3-chat`) against the Gate 4 run | Honest, but drift may not occur, so a two-take acceptance cannot rest on it | Strongest when it happens |
| (c) The M&S accepted tests run against a seeded change of a solver constant | Deterministic; shows tests catching drift in the sandbox | A good M&S story |

**Recommendation (PROPOSED): (a) in Core; (b) and (c) as Extended segments (FR-30).** Why: only (a) holds on two consecutive takes, and it shows HANDOFF §3's property at the harness, not only in review. The Core replay adapter is a required input (SDD-09 FR-18); if it or the standards hook is absent, Core acceptance remains blocked. A prerecorded walkthrough may be shown as partial evidence but cannot replace the missing deterministic drift check. Default: (a).

**D-16.5 Rented node, provider, model and cloud spend** (Full; the D-16.1 B or C segment)

| Option | Solo developer | Adopter |
| --- | --- | --- |
| 4x RTX PRO 6000 VM (384 GB), Hyperstack, 7.40 USD/h | About 104 USD for two sessions [analysis] | The node an adopter can buy near 100k USD; the anchor model fits by size only `[unverified]` |
| 8x RTX PRO 6000 VM (768 GB), Hyperstack, 14.80 USD/h | About twice the cost | The recipe-verified DeepSeek profile and the multi-model layout (FR-27) |
| 8x H100 or H200, 20.00–50.44 USD/h | The recipes' default targets | Numbers that do not describe a 100k node |
| Lambda 4x H100, 18.76 USD/h (list effective 2026-11-16) | Fallback when Hyperstack stock is out  | H100 numbers transfer less |

Rates are models-fleet-rental §4.1 list prices read 2026-11-05 and rising (its risks). Cost basis [analysis]: 7 metered hours (RS-1 at most 4 h, RS-2 at most 3 h) at 7.40 USD/h is 51.80 USD; one 400 GB volume for a month at about 0.07 USD per GB-month is 28 USD; with the brief's 30% contingency, about 104 USD. **Recommendation (PROPOSED):** a VM provider, Hyperstack first; anchor DeepSeek-V4-Flash-0731 (MIT, 167 GB), then GLM-5.3-Flash NVFP4 (MIT, 205 GB) in the same session, then Qwen3.5-122B-A10B NVFP4 (Apache-2.0, 84 GB, one card, the same model the reasoning node serves) if neither starts on 4 GPUs under the pinned vLLM (both large recipes name a nightly image on RTX PRO 6000; models-fleet-rental §1.1); 130 USD planned, 250 USD ceiling; 8x only for MS-10, plus 90 USD planned, raising the ceiling to 340 USD. With Herd's own rented session, the total stays inside models-fleet-rental's planned cloud budget (300 USD planned, 500 USD ceiling). Re-read prices and stock the week before. Default: no rental until MS-8.

- **Pre-rental checklist.** Herd's pre-rental checklist, plus: K-1 the rented steps pass `capstone/demo/run --check --steps S9.1,S9.2,S9.3` against a local stand-in registered as `rented` with `max_label: public`; K-2 the `rented-vllm` entry loads with the egress scanner configured; K-3 spend capped at the ceiling; K-4 the model repository, 40-hex revision and license recorded.
- **RS-1, at most 4 h metered.** Create the VM and the volume; schedule the stop timer; start the model through Herd's endpoint (B) or a documented `vllm serve` line (C); try the anchor candidates in order and keep the first that serves; a GuideLLM sweep and one fixed-concurrency run; one `vllm bench serve` cross-check; open the secure connection; one governed `public` run; rehearse the segment; delete the VM, keep the volume.
- **RS-2, at most 3 h metered.** Cold start from the volume, timed (it sets the start-early margin); record S9.1 to S9.3; collect evidence; delete the VM and the volume.
- **Guardrails** (models-fleet-rental §6). Record first, go live second; no model pull inside a recording window; a live slot only if the node is up 90 min before it; every session in `capstone/rental/session-log.csv`; Hyperstack hibernation does not reserve hardware, so stock is re-checked before RS-2.

**D-16.6 What ships under the historical M&S cut proposal**

| Option | Solo developer | Adopter |
| --- | --- | --- |
| (a) GIS and AEC live; M&S shown in S2 through its Gate 4 manifest on the same core and named as roadmap | Releases about 4 h of Core capstone work [estimate]: the `node1-testgen` entry and probe, the mode switch, S5, cells I-6 and I-13, their rehearsal share | Two proof points live; the third proven on the same core by evidence |
| (b) Drop M&S from the capstone entirely | The same hours; S2 loses its third manifest | "Three domains" becomes a slide |
| (c) Do not take the rung | – | – |

**Recommendation (PROPOSED): (c), retain all three live domains for Core completion.** Options (a) and (b) are presentation contingencies only, require a recorded scope exception and produce a `partial` profile, never Core M5 acceptance. Deferring required M&S integration does not become valid merely because Full/Extended work was deferred. Gate 4 evidence alone does not prove the missing integrated segment.

### 4.3 Data and files owned here
The configuration overrides are instances of SDD-00 §5.3, §5.13 and §5.21 and add no field. This component owns five local formats: the demo script, the step-run log, the demo principals, the benchmark manifest and the rental log.

**The demo script** (`capstone/demo/steps.yaml`; "Cut s" are target lengths in the short video [choice]; the Core steps sum to 168 s)

| Step | Tier | What the viewer sees | Command or action | Assertions the runner checks | Cut s |
| --- | --- | --- | --- | --- | --- |
| S0 | Core | Off camera: reset, preflight, secure connections, fresh probes | `capstone/demo/reset`; `scripts/preflight.py`; `capstone/fleet/connections.sh up`; `capstone/fleet/status` | Preflight exits 0; every endpoint `up` except `node1-testgen` (inactive until S5); probe files at most 7 days old | – |
| S1 | Core | The box: Herd on the local nodes, the endpoints and their health; what is gated and what is not (SDD-00 §3.6) | `capstone/fleet/status` | At least one endpoint `up` per node | 8 |
| S2 | Core | One core: one hash in the three Gate 4 manifests and in the running checkout | `capstone/scripts/same_core` | Exit 0 | 8 |
| S3 | Core | GIS: a CRS or units question answered with citations; the routing decision | `POST /api/v1/runs` for `repo-qa` as `gis.analyst`, label `public` | Run `succeeded`; output validates as Answer; every citation exists at the pinned commit; `route.decided` lists candidates on every local node with a `why_not` for each skipped one; `retrieval.performed` present | 22 |
| S4 | Core | AEC seeded drift: review the protected coefficient and style issue; approve one whole-review run and deny a separate whole-review run, then show that only the approved review posts | `POST /api/v1/runs` for `pr-review-bot` as `aec.engineer`; decisions as `eng.reviewer`. Labeled `hosted` in Core (the GitHub sandbox, SDD-14 D-14.5) | Deterministic NUM001 or AEC003 error; two distinct approval decisions, requester separation; one executed post and zero writes for the denied run | 32 |
| S5 | Core | M&S: the gateway host switches to `testgen` in Herd; the Test Generator runs candidates in the sandbox; one proposed test denied with a reason, one approved and written | `manual:` stop and start the model through Herd; `POST /api/v1/runs` for `test-generator` as `ms.engineer` | `config.changed` for mode `testgen`; `node1-chat` excluded as `mode_inactive`, `node1-testgen` up; `route.decided` to `node1-testgen`; `tool.executed` for `sandbox.run` with an image digest; one `tool.denied` carrying the reason; one `tool.executed` for the create-only write | 28 |
| S6 | Core | Failover and refusal, with the gateway host still in `testgen` | `connections.sh down node3-chat`; a schema-bound `repo-qa` run (label `restricted` under C-6, else `internal`); `connections.sh up node3-chat` and wait for its `endpoint.health_changed` to `up`; the same run again | First run: `route.decided` outcome `refused`, run `failed`, zero `model.called` and zero `egress.attempted`; second run `succeeded` with `fallback_taken: true` | 18 |
| S7 | Core | Drift catch 2 (seeded): the harness fails a suite on one number, then passes the unseeded replay | `aia-evals run <suite> --system replay --outputs capstone/demo/fixtures/<suite>-seeded-drift.jsonl`, then the unseeded file | Exit 1 and `NUMERIC_DRIFT` on the seeded case; exit 0 | 14 |
| S8 | Core | Audit: the run's timeline, verification against the anchor, the checkpoint commit on the off-host anchor store, the tamper drill on a copy | `aia-gateway audit timeline <S5 run_id>`; `audit export --out <file>`; stop the gateway (its shutdown checkpoint is signed and pushed); `audit verify`; edit one character in a copy; `audit verify --from-export <copy>` | Verify exits 0 with zero events after the last anchored checkpoint; the copy exits 1 naming the edited `seq` | 18 |
| S9 | Core | Scale: measured numbers per node | `capstone/SCALE.md` | Every number on screen links a committed file | 12 |
| S10 | Core | Limits and roadmap: the SDD-00 C-29 and R-00.13 statements | Read from the script | – | 8 |
| S1.1 | Full | The optional second inference node serving three Herd-served models | `capstone/fleet/status` | Three entries on the second inference node `up`, each with its own readiness | – |
| S4.1 | Full | The review posted on the self-hosted forge with uplink cut; partial comment approval only after SDD-14 MS-6 and GAP-14.3 | S4 on the self-hosted forge; required summary approved and one style comment denied | Exactly the approved subset posts; no hosted step; all three projects have fresh same-core evidence after GAP-14.3 | – |
| S5.1 | Full | Decisions made in the browser | Page or Werd deep link | `approval.decided` with `authn: session` | – |
| S9.1–S9.3 | Full | Rented: start-up and the anchor model; the sweep; one governed `public` run and the off-box route a `restricted` run never takes | Recorded segment; S9.3 also live through the secure connection; label all three `off_box` for offline-rehearsal exclusion | `egress.attempted` allowed for the public run; `why_not: location rented` on the restricted run | – |
| S11 | Full | An IDE agent through the facade; one FIM completion from `node1-tuned` | Agent configured with the facade URL and a `service` key; mode `generate` | `route.decided` and `model.called` per agent call; zero `tool.*` events from them | – |
| S12.a–d | Extended | MCP-gated write; OIDC sign-in and a guest approver; Herd's log beside the gateway's; live drift | FR-28 to FR-30 | FR-28 to FR-30 | – |

**Step entry schema.** `id`, `title`, `segment` (`gis`, `aec`, `ms`, `routing`, `drift`, `audit`, `scale`, `box`, `facade`) and `tier` (`core`, `full`, `extended`), all strings; `actor` (a principal id, optional: whose key the step's API calls use, never the approver's key for a request); `command` (argument vectors, or `manual: <instruction>`, which waits for the operator); `expect[]` (assertions; all must pass for an executed step); `cut_seconds`, `fallback` (what to do on failure, §4.5), optional `replaces` (a step id) and `labels` (such as `seeded`, `hosted` and `off_box`). `--profile core` selects Core steps; `full` adds Full steps and S4.1 replaces the hosted S4; `extended` adds the rest. `partial` is available only with D-16.6's recorded scope exception and records omitted steps as SKIPPED_SCOPE.

**Run mode and completion.** `--mode acceptance` is the default. It executes every selected profile step and never skips a failed dependency. `--mode rehearsal-offline` records the uplink cut, skips only `hosted` steps as SKIPPED_HOSTED and `off_box` steps as SKIPPED_OFF_BOX, and executes every local step; Full therefore actually executes S4.1 on the self-hosted forge. No skip counts as a passed assertion. `--steps` and `--from` select a diagnostic subset and always produce partial evidence. A complete acceptance run exits 0 only if all required profile steps pass; an actual failure exits 1; a successful offline rehearsal or partial run exits 2. Only the complete online Core acceptance log supplies the passing run for M5; its separate offline rehearsal proves the local behavior.

| Assertion kind | Shape | Passes when |
| --- | --- | --- |
| `exit` | int | The command's exit code equals it |
| `run` | `{state}` | The step's run ends in that state (SDD-00 §5.10) |
| `event` | `{type, match}` | The step's runs hold an audit event of that type whose fields contain `match`, read through `GET /api/v1/runs/{id}/events` or, for `endpoint.*`, the admin `GET /api/v1/audit/events` (SDD-00 §5.12) |
| `count` | `{type, op, value}` | The number of such events satisfies the comparison, for example zero `egress.attempted` |
| `json` | `{file, pointer, equals}` | The value at an RFC 6901 pointer equals the text |
| `text` | `{source, contains}` | Literal text appears in stdout or in a file |

```yaml
- id: S7
  title: The harness fails a suite on one seeded number
  segment: drift
  tier: core
  labels: [seeded]
  command:
    - [aia-evals, run, gis.repo_qa.numeric, --system, replay, --outputs, capstone/demo/fixtures/gis.repo_qa.numeric-seeded-drift.jsonl]
  expect:
    - exit: 1
    - text: {source: "{run_dir}/report.md", contains: "NUMERIC_DRIFT"}
  cut_seconds: 14
  fallback: run eval-smoke only for diagnosis; restore the required replay and rerun S7 before Core acceptance
```
`{run_dir}` is the directory the command prints; the report layout is SDD-09's (REVISIT at Gate 4).

**Step-run log** (`docs/gates/M5/run-<UTC>/steps.jsonl`; the rented-node edition writes under `docs/gates/M5-full/`): one line per selected step with `step`, `tier`, `mode`, `started`, `finished`, `run_ids`, `status` (`PASS`, `FAIL`, `SKIPPED_HOSTED`, `SKIPPED_OFF_BOX`, `SKIPPED_SCOPE`), `reason` and `assertions[{kind, ok, detail}]`. A skipped step has no executed assertions and never receives PASS. `run-summary.json` records `profile`, `mode`, `selected_steps`, `status` (`PASS`, `FAIL`, `REHEARSAL_COMPLETE`, `PARTIAL`), `exit_code` and `acceptance_eligible`; the last is true only for a complete acceptance run with no skipped or failed required steps. NFR-4 compares local assertion results between the Core logs and checks that S4's SKIPPED_HOSTED is their only result difference. S8 uses the local S5 run in both modes, so its audit assertions remain executable offline.

**Demo principals** (SDD-00 §5.2; all held by Chad, which the demo states, SDD-00 C-29)

| Principal | Kind and roles | Scope | Tier |
| --- | --- | --- | --- |
| `gis.analyst`, `aec.engineer`, `ms.engineer` | `user`, role `user` | `max_label: restricted`, or `internal` under C-6's fallback | Core |
| `eng.reviewer` | `user`, role `approver` | `approver_scope` over the three projects, stored and not enforced until GAP-00.30 (said on screen); `credential` absent or the literal `DEMO` [choice] | Core |
| `it.admin` | `user`, role `admin` | Keys, export, verify; never an approver (SDD-00 D-00.6) | Core |
| `ide.agent` | `service`, bound to `repo-qa` | The facade only | Full |
| `guest.reviewer` | `user`, role `approver`, enrolled by code | Scope enforced (GAP-00.30) | Extended |

**Reset rules.** Each take gets a new instance name and data directory [choice], so its chain has its own `log_id` (`gateway:<instance>`) and its own anchored checkpoints; a new chain under a reused `log_id` would disagree with the anchored head and fail `audit verify` (SDD-00 §5.12). `reset` renders the take's `gateway.yaml` from `capstone/config/gateway.yaml`, changing `instance` and `data_dir`, with initial `gpu_mode: serve`; the committed file itself serves the first instance (MS-1). The operator returns the gateway host and the persisted configuration to mode `serve`; later switches use the drain/restart procedure above. The pinned index directories are copied in read-only, never rebuilt [choice]. A new sandbox fixture PR is opened from the seeded-defect branch and the previous disposable fixture closed using the separately logged administrative preparation path; earlier review and audit evidence is retained. Workspaces return to their pinned commits with no local changes. Demo keys are created with `aia-gateway keys create` and written to a mode-0600 environment file the runner reads; they are never printed.

**Benchmark manifest** (`capstone/bench/<endpoint_id>/<UTC>/bench-manifest.json`, beside GuideLLM's `benchmarks.json`; fields from models-fleet-rental §5): `endpoint_id`, `node`, `engine`, `engine_build`, `model_id`, `quantization`, `file_sha256`, `launch_flags`, `gpu {model, count}`, `profile {kind, streams}`, `data {prompt_tokens, output_tokens}`, `tool {name, version}`, `started_at`, `run_on` (always the node itself, against loopback), `notes`. The numbers stay in GuideLLM's file; the manifest says what produced them.

**Rental log** (`capstone/rental/session-log.csv`): `session_id, provider, node_class, rate_usd_per_h, started_utc, stopped_utc, metered_h, cost_usd, purpose, evidence_path`.

**The AEC segment, S4** (the drift is caught before anything is posted; SDD-00 §3.4 applied):

```mermaid
sequenceDiagram
  participant E as aec.engineer
  participant G as Gateway
  participant M as node1-chat under Herd
  participant S as Standards check
  participant R as eng.reviewer
  participant F as Forge
  participant N as Off-host anchor
  E->>G: start a review run on the seeded PR
  G->>M: lane calls, each after route.decided
  G->>S: standards.check on base and head
  S-->>G: NUM001 error with a deterministic basis
  G->>R: approval.requested with the comments and the finding
  R->>G: decide whole review in Core; item subset in Full
  G->>N: signed checkpoint after the decision
  G->>F: post the approved items once
  G-->>E: run succeeded with events and hashes
```

### 4.4 Interfaces

**Consumes**

| From | What, exactly | Where used |
| --- | --- | --- |
| SDD-00 | §5.2, §5.3, §5.10 to §5.14, §5.16, §5.21 shapes; D-00.5 secure connections; C-7, C-8, C-22, C-28, C-29 | Overrides, assertions, S8 |
| SDD-10 | `aia-gateway serve --config <file>`; `keys create`, `keys engine <endpoint_id> [--import <path>]`, `keys revoke`, `keys list`; `approvals list`, `show`, `decide`; `audit verify [--from-export <file>]`, `audit export --out <file>`, `audit timeline <run_id>` (GAP-00.21); the `/api/v1` run, event, approval and audit routes; `scripts/probe_endpoint.py <base_url> --model <id> [--key-env <VAR>] [--uds <path>]`; event `endpoint.health_changed`. Full: the facade (GAP-00.9), the egress scanner (GAP-00.20). Extended: GAP-00.15, .29, .30, .33 | MS-1 to MS-3; MS-6 to MS-10 |
| SDD-09 | `aia-evals run <suite> --system gateway\|replay [--outputs <file>] [--against <run_dir>]`; `aia-evals verify-evidence <run_dir>... --local <data_dir>`; the Gate 4 run directories under each project's `evals/runs/` | S2, S7, FR-30 |
| SDD-08 | Rules `NUM001` and `AEC003` in their packs | S4 |
| SDD-11 | The approval page or Werd, per D-PLAN.3, with its deep links; otherwise the CLI approver (GAP-00.18) | S4, S5; MS-6 |
| SDD-13, SDD-14, SDD-15 | Projects `repo-qa`, `pr-review-bot`, `test-generator` at their Gate 4 tags; SDD-13's top-level `note_path`; SDD-14's seeded-defect catalog, `prbot fetch`, the GitHub provider and (Full) the self-hosted forge provider; SDD-15's `node1-testgen` entry, mode `testgen` and sandbox image | S3 to S6 |
| Herd (separate project) | A keyed Herd OpenAI-compatible endpoint on each local node | MS-1 |
| Herd (separate project) | Herd's OpenAI-compatible endpoint on the rented node, backed by vLLM; Herd's audit records; Herd's pre-rental checklist; several models served as separate endpoints on one node | MS-7, MS-8, MS-10 |
| SDD-07, SDD-12 | The Herd-served embedder and the re-index (GAP-00.25); `fleet-entry.yaml` for `node1-tuned` | MS-7 |

**Requests to other SDDs** (no SDD-00 contract change): SDD-09 keeps its Core replay adapter reachable from the CLI; obsolete budget cut lines no longer apply. SDD-14 ships the seeded-defect branch as a pushable branch that changes one protected numeric literal and also carries one ruff-flagged style issue, so Core S4 shows whole-review approve/deny and Full S4.1 can deny the style item while retaining the deterministic item. SDD-10 emits `endpoint.health_changed` for each endpoint's state at start (REVISIT at Gate 3).

**Produces**

| Interface | Shape | Consumers |
| --- | --- | --- |
| `capstone/config/{gateway,policy,fleet}.yaml` | Instances of SDD-00 §5.21, §5.3, §5.13; secrets by reference only (`env:NAME`) | The capstone instance |
| `capstone/fleet/connections.sh up\|down\|status [<endpoint_id>]` | Per remote endpoint, one secure remote connection ending in a Unix socket under the gateway's data directory, set to fail at start if the socket cannot be created, to send keepalives and to replace a stale socket; exit 0 when every requested socket exists. MS-1 checks the client's defaults on the gateway host | MS-1, S0, S6 |
| `capstone/fleet/status` | Per endpoint (per model in Full): socket present, latest `endpoint.health_changed`, probe age | S0, S1 |
| `capstone/scripts/same_core` | Exit 0 or 1; prints the checkout's hash and the three manifests' hashes | S2, FR-2 |
| `capstone/demo/run [--profile core\|full\|extended\|partial] [--mode acceptance\|rehearsal-offline] [--check] [--steps <ids>] [--from <id>]` | Executes `steps.yaml`; writes the step-run log and summary; exit 0 only for complete acceptance, 1 for failure, 2 for a successful rehearsal or partial run | MS-3, MS-5 |
| `capstone/demo/reset` | The reset rules above; prints the elapsed time | S0 |
| `capstone/bench/run_bench.sh <endpoint_id> [--profile concurrent\|sweep]` | Runs GuideLLM on the node; writes `benchmarks.json` and `bench-manifest.json` | MS-4, MS-8 |
| `capstone/tests/` | pytest, markers `gpu` and `net`, which SDD-00 C-20 keeps out of hosted CI | MS-2 |
| `capstone/{SCALE,CLAIMS,RUNBOOK,READINESS-CHECKLIST}.md`; Full: `controls.md` (GAP-00.27), `DEPLOY.md`, `PILOT.md`, `SIZING.md`, `proxy/` Caddy recipes (GAP-00.10) | Markdown and Caddyfiles | The README, outside reviewers, the portfolio/blog outputs |
| The walkthrough and the short video | Video files; checksums in the README | Outside reviewers, the portfolio/blog outputs, P1-06 |

### 4.5 Failure handling

| Failure | Detected by | Response |
| --- | --- | --- |
| A node's engine or Herd does not come up | S0 status; probe | Start the engine by hand, register it `managed_by: manual` with an on-screen note; or run on fewer nodes and say so |
| A secure connection drops during a take | Health `down`; `connections.sh status` | `connections.sh up <id>`; re-run from the step (`run --from <id>`) |
| A step fails on model behavior (a tool-call flip, a `length` stop, an MLX tool call dropped while `finish_reason` says `tool_calls`) | Runner assertion | Re-run the step once; a second failure voids the take; fixes go to inputs or policy (for example drop `cap-qa`), never to core code (FR-3) |
| The approval page or Werd fails | S4, S5 | Decide with `aia-gateway approvals decide` (GAP-00.18) |
| A checkpoint push fails | `audit verify` reports an unanchored tail | Restore the link to the anchor store, push, verify again; never call the tail "tamper-evident" (SDD-00 C-29) |
| The gateway restarts during a run | `run.failed` with reason `interrupted`; `waiting_approval` runs stay waiting (SDD-00 §5.12) | Re-run the step |
| The container engine is down | `sandbox.unavailable` | Start Docker Desktop; S5 fails closed meanwhile (SDD-00 C-11) |
| A core defect blocks a step | MS-1, MS-2 | Batch the fix, re-run the three gates (GAP-00.24, R-16.1) |
| The GitHub sandbox is down or its token expired | S4 | The acceptance run fails; a previous S4 recording may illustrate the presentation but cannot satisfy its assertion. Restore the service and re-run. Full uses the self-hosted forge (S4.1) |
| The rented node does not start, stock is out, or the anchor model needs a newer vLLM than the pinned version | RS-1 | Next anchor candidate; then the Lambda fallback if accepted; otherwise stay on the fleet edition and show Herd's rented-node results |
| The seeded replay file stops parsing after an SDD-09 change | `capstone/tests/` | Regenerate it from the Gate 4 outputs |

### 4.6 Governance and security
- The demo runs under the product's own rules: no ungoverned run mode (SDD-00 §3.2); every model call routed and audited; every write approved by a principal other than the requester; `self_approval: deny`.
- Engine protection is FR-5 and the networking table of §4.1. Each socket is mode 0600 inside the 0700 directory.
- The rented node takes `public` data only, behind the egress scanner; the gateway, the keys and the audit trail never move to it; each VM is deleted after its session; `VLLM_NO_USAGE_STATS=1` there, because vLLM reports usage to `stats.vllm.ai` by default (gpu-env-vllm risks; SDD-00 C-14).
- Claims follow SDD-00 C-29: "tamper-evident" only for anchored events; "governed" only for tools the gateway executes; IDE agents' own tools are not gated; the requester and the approver are two principals held by one person; approver scope is stored, not enforced, until GAP-00.30; `controlled` demonstrates routing only; seeded steps say so; the rented node stands in for an adopter's node and is treated as off the box.
- Licensing: models by SDD-00 C-17 (every proposed one Apache-2.0 or MIT, models-fleet-rental §1); corpora by C-18, with their notices in the recording's end card; the capstone's own code under D-00.17 (OPEN – Chad).
- Data at rest: C-6 for `restricted` runs. Recordings show public corpora only (C-5) and no secrets (NFR-6).

### 4.7 Technology choices
Everything else comes from SDD-00's stack.

| Dependency | Version floor (verified) | License | Why this one |
| --- | --- | --- | --- |
| GuideLLM | v0.8.1 (2026-10-08) | Apache-2.0 | One load generator for llama.cpp, MLX and vLLM endpoints; the `openai_http` backend takes `api_key` and sends it as a bearer token (models-fleet-rental §5 option E; GuideLLM backends guide) |
| `vllm bench serve` | Ships with the pinned vLLM | Apache-2.0 | One cross-check on a rented node |
| Secure remote connection client | Versions recorded in MS-1 | Recorded in MS-1 | Unix-socket endpoints whose credential reaches only the engine port |
| pytest | 9.2.0 | MIT | The integration matrix, under the platform's pins (SDD-00 D-00.2) |
| Caddy (Full) | 2.11.9 | Apache-2.0 | The allowlisting proxy on LAN nodes (clients-auth BL 5; GAP-00.10) |
| Keycloak (Extended) | 26.8.2 | Apache-2.0 | The demo identity provider for OIDC (clients-auth §4) |

### 4.8 Repository shape
The platform repository's `capstone/` holds `config/` (overrides), `fleet/` (connections and status), `demo/` (steps, runner, reset, `fixtures/`), `bench/` (the script, results by endpoint and time), `tests/`, `scripts/`, `rental/` and `proxy/` (Full), and the Markdown files of §4.4. Conventions a builder cannot see by looking: overrides load through the same validators as `config/` and add no capstone-only field; no package imports anything here; fixture files carry `seeded` in their names; run evidence goes to the workspace's `docs/gates/M5/` (and `M5-full/`), and the README links only public artifacts; secrets never enter the tree, only `env:NAME` references; the runner uses the platform's existing YAML parser and adds no dependency.

## 5. Work breakdown

Build order. Core milestones alone satisfy M5, the program's capstone acceptance and G-1, G-2 and G-5 at Core depth; Full builds the rented-node edition; Extended adds further segments. Hours are honest estimates; the workbook's 40 h is a reference column. SDD-00 ledger rows built here are named in the tasks: GAP-00.26 (Core; SDD-00 v0.4 carries 5 h included here, §9.4 item 3), GAP-00.21's capstone share (Core, 3.5 h), GAP-00.27 (Full, 3 h) and GAP-00.10 (Full, 3 h). Rows owned elsewhere (GAP-00.2, .9, .13, .20, .24, .25 and the Extended .15, .29, .30, .33) are prerequisites, not hours here.

| MS | Tier | Outcome | Main tasks (hours) | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Core | The integrated instance on the local nodes | Fleet registration, GAP-00.26: an optional second inference node's llama.cpp build at the platform pin with its key (1.5), secure remote connections with restricted credentials to any remote local nodes (1), `fleet/connections.sh` (1), a probe and a one-token completion per endpoint (1), the C-8 negative tests per node (0.5). Overrides of `gateway.yaml`, `policy.yaml` and `fleet.yaml` (1.5); indexes, forge and workspace fixtures for the instance (1); demo principals and the approval surface (0.5); one run per project and configuration fixes (1.5); SDD-13 numeric/dev qualification of node3-chat and matching serving model evidence, with unattended runs (2.0); `fleet/status` (0.5) | 12 | `aia-gateway serve --config capstone/config/gateway.yaml` starts with three adapters and three projects; a probe JSON per endpoint; one `succeeded` run per project; the C-8 log per node under `docs/gates/M5/fleet/` | Three projects answering on one gateway across the local nodes |
| MS-2 | Core | The integration test matrix | Core cells I-1 to I-15 in `capstone/tests/`, reusing SDD-10's Gate 3 negative suite per project (4); capstone-side fixes in configuration, keys or policy (2); `scripts/same_core` (0.5); manual cells I-12 and I-14 (1) | 7.5 | `uv run pytest capstone/tests` on the gateway host writes a green JUnit report; manual-cell logs in `docs/gates/M5/matrix/` | The gate holds with all three adapters loaded |
| MS-3 | Core | Demo runner, script, reset and drills | `steps.yaml` and the runner with every assertion kind, the profiles, `--check`, `--steps` and `--from`, with unit tests on recorded events (4); `reset` (1.5); drift fixtures: the seeded-defect branch and PR, the seeded replay file (1.5); routing drill: the mode-switch wait, connection down and up (1); audit drill: timeline, export, tamper copy, anchor view (1) | 9 | `capstone/demo/run --profile core --check` passes S0 to S10 once on the live local nodes; `reset` timed within NFR-2 | The whole story from one command |
| MS-4 | Core | Local-node scale evidence | `run_bench.sh` and the manifest writer (1.5); GuideLLM on every local endpoint at fixed concurrency 1, 2 and 4 with synthetic 256 tokens in and 128 out, plus one agent-turn shape of 8K in and 1K out (2); `SCALE.md`: measured numbers, an adopter's node sized by fit with dated prices flagged "replace with an integrator quote" (models-fleet-rental §3.1), Herd's rented-node results if they exist (1.5) | 5 | A `benchmarks.json` and a `bench-manifest.json` per endpoint; `SCALE.md` cites only committed files and briefs | Measured latency and throughput per node |
| MS-5 | Core | Rehearse, record, Evidence Pack, readiness checklist | Rehearsal 1 and its fixes (4); rehearsal 2 with the uplink cut (1.5); the recording run and the walkthrough edit (2.5); the Evidence Pack, GAP-00.21's capstone share, per the course requirements (not reproduced) (3.5); `CLAIMS.md`, `RUNBOOK.md` with the NFR-7 timing, `READINESS-CHECKLIST.md` (3) | 14.5 | Two step-run logs meeting NFR-3: the online recording passes every Core assertion with acceptance_eligible true; the offline rehearsal records only the explicit hosted skip and acceptance_eligible false; the walkthrough and the video with checksums; §8.1 ticked | The recording and a kit for an external review |
| MS-6 | Full | All on the box, decided in a browser | Same-core re-baseline when Full rows changed core packages: `same_core` over the GAP-00.24 re-runs (0.5); browser decisions in the page or Werd: the runner waits on decision events, deep links, layout (1.5); a self-hosted Git forge (product target) as S4's forge on SDD-14's provider (GAP-00.13): fixture repository, egress rule, reset (1); the Caddy allowlisting proxy on any remote local nodes with the fleet conformance test, GAP-00.10 (3); cells I-19, I-20, I-22 (1) | 7 | `run --profile full --mode rehearsal-offline --check` records S4.1 and S5.1 as PASS with the uplink cut and rented steps as SKIPPED_OFF_BOX (exit 2, no Full acceptance); I-19, I-20 and I-22 green | The whole demo on local hardware, decided in a browser |
| MS-7 | Full | Multi-model node and the IDE-agent segment | An optional second inference node exposes `node3-chat`, the embedder and the reranker as Herd-served endpoints: one registered entry per model with its readiness, routed by task (2.5); retrieval through the Herd-served embedder after SDD-07's re-index (GAP-00.25), the R-00.13 statement withdrawn (0.5); the facade segment (GAP-00.9): a `service` key bound to `repo-qa`, one IDE agent configured, one FIM completion from `node1-tuned` in mode `generate`, the SDD-00 §3.6 statement (2); cells I-18 and I-21 (1) | 6 | `fleet/status` shows three models on the second inference node `up`; S1.1 and S11 pass `--check`; I-18 and I-21 green | Several Herd-served models on one node; IDE traffic audited and routed |
| MS-8 | Full | The rented-node segment | Provider account, prepaid cap and K-1 to K-4 (1.5); RS-1 attended: start-up, anchor-model trial, sweep, cross-check, the governed `public` run, rehearsal (4); RS-2: cold start, recording, segment edit (2); the `rented-vllm` entry, I-16 and teardown (1); the rented section of `SCALE.md` with cost per million output tokens (1) | 9.5 | Session log under the ceiling; sweep files with manifests; S9.1 to S9.3 recorded; I-16 green | Rented-node numbers from Herd's vLLM-backed endpoint; one governed run off the box |
| MS-9 | Full | Adopter kit and live variant | `controls.md`, GAP-00.27 (3); `DEPLOY.md`: deploying the box beside a Herd-served node, written from Herd's documentation and the node runbook (3); `PILOT.md`: a two-week pilot with entry criteria, labels, success metrics from the harness and an exit report (1.5); `SIZING.md`: sizing by fit, measured numbers, dated prices for an integrator quote, cost per million output tokens at rental and amortized purchase prices (2); the live variant: runbook from cold, a timed live rehearsal, the switch-to-recording drill (2) | 11.5 | The four files pass the `CLAIMS.md` review (every number cites a file or a dated source); a dated live-rehearsal log within NFR-7 | A kit an adopter's principal engineer and IT team can read |
| MS-10 | Extended | Further segments, each deferred on its own | (a) The 8x RTX PRO 6000 layout: the anchor at TP=4, Qwen3.8-27B replicas, embedder and reranker as separate Herd-served endpoints, GuideLLM per model, one governed `public` run per model class (5); (b) governance upgrades: an MCP-gated third-party write (GAP-00.15), OIDC sign-in through a Keycloak realm (GAP-00.29), a guest approver enrolled by code with an enforced scope (GAP-00.30), cells I-23 and I-24 (4.5); (c) Herd's verified log beside the gateway's for one mode switch, with the joint verifier, GAP-00.33 (1.5); (d) live drift: the GIS suite on `node3-chat` against the Gate 4 run, and the M&S seeded solver-constant change (4) | 15 | (a) per-model benchmark files and a session log under the ceiling; (b) I-23 and I-24 green and a recording; (c) both verify outputs and the joint report; (d) the comparison report and the failing sandbox JUnit | A rented-node layout, enterprise sign-in, two-person approval, live drift |

**Totals:** workbook 40 h · Core 48 h · Full 34 h · Extended 15 h

Planned cloud budget, outside the hours: Full 130 USD planned, 250 USD ceiling (MS-8). Core's hours outside the 5 h fleet and 3.5 h Evidence Pack shares are 39.5 h. Historical R40 books P5-03 at 48.5 h but does not include the updated upstream critical path; this does not prove a date fits.

**If time runs short.** Defer Extended first, then Full; Core is never deferred (ground rule 6).
1. MS-10, in the order (c), (d), (b), (a). Lost: Herd's log beside the gateway's; live drift (the seeded drifts remain); enterprise sign-in and two-person approval (the C-29 statements stay on screen); the 8x layout (the 4x numbers remain).
2. MS-7. Lost: several models on one node shown here (Herd's own evidence remains); IDE traffic through the gateway; R-00.13 stays on screen.
3. MS-6's proxy part (3 h). Lost: the adopter's proxy recipe; the secure socket connections remain.
4. MS-8. Lost: the rented-node segment under Herd; Herd's rented-node results remain and meet G-3's rented scale test if P5-01 ran.
5. MS-6's browser and self-hosted forge parts. Lost: browser decisions (the CLI remains) and the offline S4 (S4 stays `hosted`).
6. MS-9 last. Lost: the adopter kit; `CLAIMS.md`, `RUNBOOK.md` and the readiness checklist remain from MS-5.

If Core overruns, retain all acceptance criteria and report the forecast against the approximately March 4 target. The local nodes, CLI approver and GitHub sandbox avoid extra Full prerequisites; they do not replace required evidence. There is no inherited R40 six-day margin. March 21 is a planning target rather than a support stop, and the current plan never drops M&S to claim completion.

**Sequencing notes**
- Hard predecessor: all three domain Gate 4 passes with comparable manifests on the final shared core, plus required domain evidence per the program schedule. Gate 3 targets 2027-01-12 and must pass with the real checker/evals/gateway before any domain starts. The General prerequisite does not apply (D-PLAN.15). Phase 5 starts February 18 and targets the demo around March 4.
- Early preparation: capstone configuration may be prepared when prerequisites and spare capacity exist, but it cannot displace required course work or count as integrated acceptance before all three domain gates pass. MS-1 fleet registration touches no core package; it still requires actual probes and deployment identities. The current schedule assigns no assumed early-start saving.
- Inside P5-03: MS-1, MS-2 and MS-3 in order; MS-4 benchmark runs may proceed unattended during MS-3; MS-5 is last. Core remains 48 h. February 18 through the March 4 target provides 85.71 gross hours at 40 h/week before other Phase 5 work and rework, so the recording date requires an integrated allocation. The capstone walkthrough and its review belong to Phase 5.
- Full prerequisites: MS-6 needs the approval page or Werd, the SDD-14 self-hosted forge provider and all-three-project reruns if the core changed; MS-7 needs Herd serving several models as separate endpoints on one machine, retrieval parity and completion transport; MS-8 needs Herd's rented-node results and GAP-00.20; MS-9 follows MS-4; MS-10 needs its engine and governance prerequisites. Product work begins February 12 alongside capstone work, not only after recording, but those rows receive no capacity unless explicitly placed. The local-fleet Core path waits on none of the new rented/vLLM work.
- Horizons: the last live lecture is February 11; capstone/product Phase 5 is February 12 to March 21 with an approximately March 4 demo target and capstone work continuing past the target if needed. At 40 h/week, the expanded estimates do not fit the reference workbook automatically. Full/Extended can proceed during Phase 5 only without displacing complete Core integration and evidence; every core change requires fresh comparable three-project evidence.

## 6. Test and evaluation plan

### 6.1 Test levels

| Level | Where | Key cases |
| --- | --- | --- |
| Unit | Platform hosted CI | `steps.yaml` validates against its schema; the assertion evaluator against recorded event fixtures, one passing and one failing fixture per kind; the profile filter; `connections.sh` passes shellcheck and refuses an unknown endpoint id; the bench-manifest writer; the seeded replay file parses in SDD-09's output format; `reset` never reuses an instance name present in the anchor repository |
| Integration | The live capstone instance (`gpu` and `net` markers; never in hosted CI, SDD-00 C-20) | The matrix of §6.2 |
| System | The local nodes; in Full also the rented node | Core: one `--mode rehearsal-offline` take with local checks passed and S4 explicitly skipped (exit 2), plus one complete online acceptance take (exit 0). Full: a local offline rehearsal plus two complete online acceptance takes for the rented-node edition |
| Acceptance | The M5 review; the Full and Extended completion reviews | §8 |

### 6.2 Integration test matrix

| ID | Tier | Cell | Expected | How |
| --- | --- | --- | --- | --- |
| I-1 | Core | Start with three adapters and three projects; then without the AEC adapter | Starts; without the adapter `pr-review-bot` is refused at start (SDD-00 D-00.11) | Auto |
| I-2 | Core | SDD-10's Gate 3 negative suite parameterized over the three projects | Every case fails with no side effect (SDD-00 C-2) | Auto |
| I-3 | Core | Isolation: a requester reads another user's run; a requester posts a decision | 403 and a refusal, each audited | Auto |
| I-4 | Core | Labels: raise `public` to `restricted` within `max_label`; lower a label; exceed `max_label` | Raise accepted; lowering and exceeding refused | Auto |
| I-5 | Core | Capability routing over the session's events | No schema-bound step routed to `node2-reason`; every chosen endpoint holds the step's `requires` | Auto |
| I-6 | Core | Mode switch `serve` to `testgen` and back | Drain and restart with recorded gpu_mode; old role excluded as mode_inactive, selected role probed up; no in-flight run lost | Auto, switch by hand |
| I-7 | Core | Failover | `fallback_taken: true` while the first choice is down | Auto, connection down |
| I-8 | Core | Fail closed | `route.refused` and zero `egress.attempted` (SDD-00 C-4) | Auto |
| I-9 | Core | Approval integrity: self-approval; a stale `seen` hash; a second decision; expiry under a test policy with a short `approval_ttl_s` | Refused; `approval.hash_mismatch`; the recorded decision returned; a `system` expiry | Auto |
| I-10 | Core | Restart: kill the gateway with one approval pending and one run running | The pending run stays `waiting_approval` and resumes once; the running one fails `interrupted` | Auto |
| I-11 | Core | Audit: verify after the matrix; anchor store unreachable during a checkpoint; a tampered export | Exit 0; an unanchored tail reported; exit 1 | Auto, anchor link cut by hand |
| I-12 | Core | Engine protection per node, from another local process and from another LAN host; an engine started without its key; a command with the connection credential | Refused or unreachable; the endpoint marked `down` with reason `auth_open`; the command fails | Manual, logged |
| I-13 | Core | Sandbox: a test opens an outbound connection; the container engine is stopped | The connection fails; `sandbox.unavailable` and nothing executed | Auto |
| I-14 | Core | The full Core run with the uplink cut | NFR-3 holds | Rehearsal 2 |
| I-15 | Core | Same core, deployment identities and evidence freeze | FR-2/FR-3 hold; adapter/model drift with unchanged core hash is detected | Auto |
| I-16 | Full | Rented: an entry without the scanner; `max_label` above `internal`; a planted secret in a `public` run to `rented-vllm`; a `restricted` run | Refused at load; refused at load; blocked with zero bytes sent (SDD-00 C-7); never routed there | Auto |
| I-17 | Extended, conditional | Partial presentation profile | Two projects may run, but result is partial and never Core M5 pass | Auto |
| I-18 | Full | Multi-model node: per-model readiness; stop one model; route by task; query an index through a mismatched embedder | Each model reported on its own; the others keep serving; the right entry chosen; the query refused (SDD-00 §5.6) | Auto |
| I-19 | Full | Proxy: allowlisted paths; `/load`, `/pause`, `/metrics`; a call without the node token; the C-8 tests through the proxy | Only allowlisted paths pass; the rest refused | Auto and manual |
| I-20 | Full | Offline post: `aec.post_review` to the self-hosted forge with the uplink cut; a retry under the same approval id | One review posted; the retry finds the marked review and posts nothing | Auto |
| I-21 | Full | Facade: a call without a key; a call with the `service` key; a label above the key's `max_label` | Refused; routed and audited with no tool executed; refused | Auto |
| I-22 | Full | Browser decision: stale `seen` hashes; a cross-origin state-changing request; the CLI path | Refused; refused (SDD-00 C-9); still works | Auto |
| I-23 | Extended | MCP: a third-party agent's write; a reused approval handle | Becomes a pending approval bound to the principal and the argument hash; refused | Auto |
| I-24 | Extended | Scope and enrollment: an approver outside its scope; an enrollment code used twice or after 15 min | Cannot see or decide; refused | Auto |

### 6.3 Metrics and thresholds
- Executed steps and cells pass or fail; skipped steps are never passes. M5 needs one complete online Core acceptance run, the separate offline rehearsal with every local assertion passed and only S4 marked SKIPPED_HOSTED, and a green Core matrix. A rehearsal or partial log alone cannot satisfy M5.
- Time: NFR-1, NFR-2 and NFR-7, from the logs.
- Benchmarks are recorded without pass thresholds, because no measured baseline exists for this hardware (Herd's scale-test rule), with one threshold: zero failed requests at the highest fixed concurrency. Per endpoint: TTFT p50, p95 and p99; inter-token latency p50 and p99; output tokens/s per stream and in aggregate; error rate (models-fleet-rental §5 items 1 to 5). On a rented node also the sweep's knee where p99 TTFT crosses 2 s ([choice], the brief's example) and the cost per million output tokens at the rental price (item 6).
- Behavior baseline: the Gate 4 runs. A capstone run of a project's cases is a drift comparison against them, never gate evidence (evals-sandboxing §9).
- Cloud spend: the session log's total against D-16.5's planned figure and ceiling.

### 6.4 Evidence that proves M5
the planning analysis states M5 as: the demo script runs end to end twice (a rehearsal and a recording) on the rented node or on the fallback fleet, and the recording, a README and an external-review readiness checklist exist. Here: one complete online Core acceptance log and the separate offline rehearsal log (local assertions passed, S4 recorded as SKIPPED_HOSTED rather than PASS), the Core matrix report, the recordings, the README capstone section (GAP-00.21) and §8.2, all under `docs/gates/M5/`. The rented-node edition's evidence goes to `docs/gates/M5-full/` and is not part of M5.

### 6.5 Failure modes most likely to bite
1. A project runs at a commit other than its gated one after a late fix. Pinned by S2 and I-15, which compare commits and hashes on every take.
2. After the mode switch a schema-bound step lands on the reasoning node. Pinned by I-5, which checks every `route.decided` of the session against `requires`.
3. A stale socket points at a dropped connection. Pinned by stale-socket replacement, `connections.sh status` in S0, and I-7, which kills and restores a connection.
4. Checkpoint pushes fail silently and the audit claim overreaches. Pinned by I-11 (anchor link cut, unanchored tail expected) and S8 (zero unanchored events asserted).
5. The second take fails `audit verify` because a new chain reuses the first take's `log_id`. Pinned by the reset rule (a new instance name, so a new `log_id`, per take) and its unit test.

## 7. Risks

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-16.1 | An integration fix touches the core, so the three Gate 4 suites must be re-run (GAP-00.24: 1.5 h plus overnight machine time per change) | Medium | 3–6 h and a day of GPU time inside a ten-day window | MS-1's first runs fail inside a core package | FR-3; fix in configuration first; batch any core fix | Re-run the three gates once; spend M5's margin |
| R-16.2 | A node cannot serve: Herd on a remote local node, or its secure connection (SDD-00 R-00.8) | Medium | The fleet shrinks | The fleet registration, run before P5-03 when capacity allows | GAP-00.26 early; a one-token completion per node | `managed_by: manual`; a reduced-node take with the statement on screen |
| R-16.3 | Model behavior varies between takes: tool-call flips, `length` stops, MLX tool calls dropped while `finish_reason` says `tool_calls` (local-engine-agent-protocol BL 4, BL 8) | Medium | A failed take | Step failures in rehearsal 1 | Assertions on events and schemas; fixed inputs; explicit `max_tokens`; temperature 0; `cap-qa` only if rehearsal 1 passes it | Re-run the step; drop `cap-qa`; use the passing take |
| R-16.4 | Gateway-host GPU memory: the mode switch fails, or takes minutes while other GPU applications hold memory (SDD-00 R-00.7) | High | S5 stalls | A switch above 3 min in rehearsal 1 | Close GPU applications; preflight; pinned contexts | D-16.3 (b): the 7B on the second inference node, stated as a drift comparison |
| R-16.5 | Host networking or a secure connection drops during a take (SDD-00 R-00.6) | Medium | Steps fail | `connections.sh status`; health events | Keepalives and fail-at-start connections; S0 checks | The alternative networking path (SDD-00 R-00.6); restart the connection |
| R-16.6 | An upstream prerequisite is missing at P5-03 start: approval UI, seeded-defect branch, replay adapter or encrypted-data readiness | Medium | Missing replay or seeded drift evidence blocks Core acceptance; optional UI can use the CLI | Readiness review checks SDD-09/14 evidence and the selected approval/data profile | Complete the prerequisites in §10; use the CLI when browser work is absent | eval-smoke is diagnostic or partial evidence only and cannot replace S7; restore replay/standards and rerun acceptance. Any lower-label presentation is disclosed and must still meet its own assertions |
| R-16.7 | The rented segment fails: no stock, the anchor model does not start on 4 GPUs or needs a vLLM nightly beyond the pinned version, prices rise | Medium | No rented-node numbers, or more spend | Herd's stock check; RS-1's bring-up | Three anchor candidates in order; K-1 to K-4; the ceiling | Stay on the fleet edition with Herd's rented-node results |
| R-16.8 | Expanded estimates or late live-course work consume the Phase 5 capstone allocation | High | The approximately March 4 demo target slips | The integrated 40 h/week plan or weekly actuals exceed available capacity | Preserve the February 5 domain gate target and 48 h capstone estimate; count rework and shared tasks once | Report the miss for an explicit decision; capstone work continues past the target if needed, and a partial presentation never counts as Core M5 |
| R-16.9 | A claim on screen outruns its evidence: "tamper-evident" without an anchor, "governed" for IDE agents, seeded steps shown as organic, the rented node shown as an adopter's own box | Medium | Lost trust with reviewers | The `CLAIMS.md` review finds an unbacked line | FR-16; SDD-00 C-29 wording; on-screen labels | Narrow the wording; re-record the segment |
| R-16.10 | Full rows change core packages after Gate 4 (the page, the facade, the scanner), so the rented-node edition no longer runs on the Gate 4 core | High once Full starts | The same-core claim needs fresh evidence | A change under the seven core directories after the Gate 4 tag | D-00.21; MS-6's re-baseline runs first among Full milestones | GAP-00.24 re-runs before any Full recording; until then the edition names the core it runs |

## 8. Acceptance checklist

### 8.1 M5 review (Core; evidence under `docs/gates/M5/`)
- [ ] Gate 4 passed: three EvalManifests name one `core_tree_sha256` with `dirty: false`, and `capstone/scripts/same_core` exits 0 on the recorded checkout (FR-2). Evidence: command output.
- [ ] The freeze held (FR-3). Evidence: the `git diff --quiet` output per repository, or the re-run manifests.
- [ ] The instance starts with three adapters and three projects (FR-1). Evidence: `adapter.registered` events from `GET /api/v1/audit/events`.
- [ ] Fleet: a probe JSON per endpoint at most 7 days old; every endpoint `up` at S0 except `node1-testgen`, which is `up` after S5's switch; the second inference node at the platform's llama.cpp pin with its key; I-12 logs per node (FR-4, FR-5). Evidence: files and logs.
- [ ] Core matrix green; manual cells logged (FR-14). Evidence: the JUnit report.
- [ ] Two Core step-run logs: offline rehearsal records all local assertions as PASS and S4 as SKIPPED_HOSTED, with no acceptance pass; online recording passes every Core assertion with no skip and exits 0. Columns match, and the documented hosted skip is the only permitted offline difference (FR-12, NFR-3, NFR-4). Evidence: both `steps.jsonl` files and their diff.
- [ ] Approval: an approve and a deny by `eng.reviewer`, both with `same_as_requester: false` (FR-7). Evidence: the events and the recording.
- [ ] Audit: after the shutdown checkpoint, `audit verify` exits 0 with zero unanchored events; the tamper drill exits 1 naming the `seq`; the anchor commit is visible on the off-host anchor store (FR-8). Evidence: terminal capture; a screenshot of the anchor repository.
- [ ] Routing: candidates on every local node, one `fallback_taken: true`, one refusal with zero `model.called` and zero `egress.attempted` (FR-6). Evidence: the events.
- [ ] Drift: S4's deterministic `error` finding; S7's `NUMERIC_DRIFT` with a failing suite and a passing unseeded replay; both labeled seeded (FR-9, FR-10). Evidence: run output and the two reports.
- [ ] Sandbox: `sandbox.run` with an image digest and no network (FR-11, I-13). Evidence: the events.
- [ ] Scale: a benchmark and a manifest per local endpoint; `SCALE.md` reviewed (FR-15). Evidence: the files.
- [ ] Recordings: the walkthrough and the short video from one passing run (FR-16). Evidence: files and checksums.
- [ ] Evidence Pack per the course requirements (not reproduced; FR-17, C-9).
- [ ] Statements: SDD-00 C-29, R-00.13 and the `seeded` and `hosted` labels in the script and the README (FR-16). Evidence: a review note.
- [ ] Secrets: none in recordings or logs; demo keys revoked (NFR-6). Evidence: a review note and `aia-gateway keys list`.
- [ ] Hours: actuals per milestone, and for GAP-00.21 and GAP-00.26, recorded (C-11). Evidence: the tracking table.

### 8.2 Readiness checklist (G-5)

| # | Tier | Item | Evidence |
| --- | --- | --- | --- |
| F-1 | Core | The walkthrough and the short video play offline from local files | Files and checksums |
| F-2 | Core | A live run from cold within NFR-7, last proven at most 7 days before the review | `RUNBOOK.md`; a dated `run --check` log |
| F-3 | Core | Everything on screen is public corpora with their notices; every corpus and fixture was checked against a private exclusion list kept outside the repository; no client data; no non-public course material | CorpusManifest `exclusion` fields |
| F-4 | Core | `CLAIMS.md` maps every claim to its test or file in SDD-00 C-29 wording, and states the routing rationale in models-fleet-rental §7's wording: the open models an adopter can host on a 100k node trail the frontier cloud models on long-horizon, multi-file coding | The file |
| F-5 | Full | `controls.md` (GAP-00.27): one column each for NCEES PS 6.10, the applicable jurisdiction's engineering-board AI guidance, NIST AI RMF 1.0 with AI 600-1, and NIST SP 800-171; each cell a mechanism and its test, or "not covered" (gateway-governance §7). Until it lands, `CLAIMS.md` names the four frameworks and says the matrix is pending | The file |
| F-6 | Core | `SCALE.md`: measured numbers with their manifests; an adopter's node sized by fit; prices dated and flagged for an integrator quote | The file and `capstone/bench/` |
| F-7 | Core | Limits and roadmap: what is not gated; cooperative enforcement; two principals held by one person; approver scope not enforced; `controlled` routing only; OIDC and PostgreSQL not exercised; embedder and reranker in process until MS-7; Windows-native tool code graded statically; drawings not read; one served model per node in Core | The README capstone section |
| F-8 | Core | No key, token or license number visible; demo keys revoked after the recording | Review note; `aia-gateway keys list` |
| F-9 | Core | Before any external review, Chad has chosen what reviewers may receive: the recording and the documents, and code only as D-00.17 allows | D-00.17's entry |
| F-10 | Core; Full | Answers to an adopter IT team's questions (where data lives, audit export, identity, patching, hardware), each pointing at evidence; Full adds `DEPLOY.md`, `PILOT.md` and `SIZING.md` | A section of `CLAIMS.md`; the Full files |

### 8.3 Full and Extended completion (evidence under `docs/gates/M5-full/`)
- [ ] MS-6: `run --profile full --mode rehearsal-offline --check` records S4.1 and S5.1 as PASS with the uplink cut and rented steps as SKIPPED_OFF_BOX (exit 2, no Full acceptance); I-19, I-20 and I-22 green; `same_core` passes on the post-Gate-4 core if it changed.
- [ ] MS-7: three models on the second inference node `up`; S1.1 and S11 pass; I-18 and I-21 green; the new IndexManifest records the `http` embedder.
- [ ] MS-8: the session log under the ceiling; sweep files with manifests; S9.1 to S9.3 recorded; I-16 green.
- [ ] MS-9: the four adopter files reviewed against `CLAIMS.md`; a dated live-rehearsal log within NFR-7.
- [ ] The rented-node edition: two complete passing online `--profile full --mode acceptance` logs and its recording; the local offline rehearsal remains separate and does not pass Full acceptance.
- [ ] MS-10: each item's completion criterion in §5.

## 9. Open decisions and questions

### 9.1 Decisions for Chad

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-16.1 | Where the capstone runs; when the rented node joins | A fleet only; B fleet as Core and a rented segment under Herd as Full; C fleet plus hand-started vLLM; D all on the rented node | B; the rented segment joins the Phase 5 recording only when its readiness and capacity conditions hold (§4.2) | Gate 4 review (R40: 2027-01-24) | Local-node Core first; rented Full only after readiness and capacity are demonstrated |
| D-16.6 | What ships under rung 5 | (a) GIS and AEC live, M&S as evidence; (b) drop M&S; (c) do not take the rung | (c); (a)/(b) are partial presentations only | P4-06 start (R40: 2027-01-17) | (c) |
| D-16.2 | Date and format | (a) record in P5-03, program review, M5 targeted around 2027-03-04 in Phase 5; (b) live only; (c) wait for an announcement | (a) | P5-03 start (R40: 2027-01-30) | (a) |
| D-16.3 | Gateway-host roles | (a) mode switch; (b) the 7B on the second inference node; (c) a hand-started router; (d) several Herd-served models on the gateway host; (e) (a) plus the second inference node's multi-model endpoints in Full | (a) in Core, (e) in Full, (b) if a switch takes more than 3 min, never (c) | Gate 4 (R40: 2027-01-24) | (a) |
| D-16.4 | Drift staging | (a) seeded PR and seeded replay; (b) a live cross-engine re-run; (c) a seeded solver change | (a); (b) and (c) as Extended | P5-03 start (R40: 2027-01-30) | (a) |
| D-16.5 | Rented node, provider, model and cloud spend | 4x RTX PRO 6000; 8x RTX PRO 6000; 8x H100 or H200; Lambda 4x H100 as fallback | 4x at Hyperstack, three anchor candidates in order, 130 USD planned, 250 USD ceiling; 8x only for MS-10 (90 USD more, ceiling 340 USD) | MS-8 start, after P5-01 (R40: 2027-02-24) | No rental |
| D-PLAN.6 (plan level) | Is the Herd chain a soft dependency of the capstone? | Soft, with the fleet as Core; Must | Soft (the planning analysis) | Gate 3 (R40: 2027-01-03) | Soft |
| D-PLAN.16 (plan level) | Capstone selection | Capstone selected by the user | Settled direction: the General prerequisite does not apply (D-PLAN.15); do not reassign an assumed 10 h saving | Current plan | Capstone |
| D-PLAN.21, D-PLAN.23 (plan level) | Weekly capacity and planning horizon | 40 h/week; Phase 5 February 18 to March 21 | Approximately March 4 capstone demo; March 21 is a planning target, with capstone work continuing past the target if needed | Current integrated schedule | Preserve estimates and report infeasibility; no implied scope reduction |

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| Herd serves on each remote local node; the secure remote connection and its credential restrictions on each; the gateway host's client connection options | FR-4, FR-5 | MS-1, or before P5-03 if the fleet work starts early |
| The optional second inference node's llama.cpp build at the platform pin (SDD-00 §7.2) | FR-4 | MS-1 |
| The switch time between the 27B and 7B models with desktop GPU use; that drain/restart applies `gpu_mode` and excludes the inactive shared-port entry | D-16.3, NFR-1 | Rehearsal 1 |
| Encryption at rest on the volume holding the gateway's data directory | C-6 | Before MS-1 |
| GuideLLM's `api_key` against llama-server; GuideLLM against `mlx_lm.server` | MS-4 | MS-4 |
| SDD-09's replay output format, report layout and `run` exit codes | S7, FR-10 | MS-3 |
| Whether SDD-10 emits `endpoint.health_changed` at start | S0, S1 | MS-1 |
| Whether SDD-13 ships its tool loop, and whether `node2-reason`'s probe records `tools` | `cap-qa` | Gate 4 |
| What still needs the internet with the uplink cut | NFR-3 | MS-2's dry run |
| The self-hosted forge's version and the anchor repository's force-push setting | FR-8, FR-23 | MS-1; MS-6 |
| Rented: stock, driver 580 or later and systemd on the image; which anchor candidate starts on 4 GPUs under the pinned vLLM; that week's prices | D-16.5 | Before RS-1 |
| Whether three models fit the second inference node's addressable GPU memory (models-fleet-rental §2) | FR-21 | MS-7 |

### 9.4 Proposed changes to SDD-00

The following integration requests are reconciled in SDD-00 v0.4 Appendix E, as proposed contracts. Mode changes are restart-applied, not an implicit live update; the same take retains its instance/data directory. The final `freeze/core` covers all seven packages at Gate 3 after standards integration.
1. **§5.21 GatewayConfig:** add `gpu_mode` (str, optional; required when `gpu_modes` gives the instance's endpoints more than one mode): the mode in force at start, recorded in `config.changed`; switch only by drain/config/restart; endpoints outside its `endpoints_active` get `why_not: mode_inactive`; the served-model check detects wrong content independently; it does not select a mode. Why: §3.5 step 2 filters by "the active GPU mode", but no field says which mode is active.
2. **§7.2:** a llama.cpp router endpoint is never registered on the gateway host, because router children run on loopback without the key (llama-router-multi-model §3) and fail C-8's other-local-process test; router mode is acceptable only on a node reached by a secure socket connection. Why: a hand-started router was proposed for the capstone if Herd serving is missing.
3. **§9.1:** GAP-00.26 at 5 h, already included in MS-1, because the second inference node's build at the pin and the secure connections to the remote nodes are unverified; status of GAP-00.26 and of GAP-00.21's capstone share "In estimate (SDD-16 MS-1, MS-5)", of GAP-00.27 and GAP-00.10 "In estimate (SDD-16 MS-9, MS-6)". Why: an honest estimate, and the scheduler must not count these hours twice.
4. **§7.4:** two gateway-host entries may name the same port and are told apart by the served-model check, with inactive entries excluded by `gpu_mode`; a model mismatch on an active entry remains a refusal. Why: the capstone's mode switch writes it on every take.
5. **§6, the SDD-16 row, "Owns":** add the demo runner and `reset`, the integration suite `capstone/tests/`, and in Full the adopter kit files and the Caddy recipes. Why: it names their home.

### 9.5 Gaps against the workbook

| ID | Tier | Item | Hours | Where | Why | Candidate funding |
| --- | --- | --- | --- | --- | --- | --- |
| GAP-00.26 (SDD-00) | Core | Fleet registration | 5 | MS-1 | FR-4, FR-5 | R40 books P5-03 at 48.5 h, which holds GAP-00.26 and GAP-00.21 |
| GAP-00.21 (SDD-00) | Core | The capstone's Evidence Pack | 3.5 | MS-5 | C-9 | Same |
| GAP-00.27 (SDD-00) | Full | Controls matrix | 3 | MS-9 | F-5 | Product horizon unless integrated scheduling explicitly places it before recording |
| GAP-00.10 (SDD-00) | Full | Caddy recipes and the fleet conformance test | 3 | MS-6 | FR-23 | Same |
| GAP-16.1 | Full | The rented segment | 9.5 | MS-8 | G-3 at rented-node depth | Product horizon, after P5-01 |
| GAP-16.2 | Full | Multi-model node and the IDE-agent segment | 6 | MS-7 | G-7; G-3 | Product horizon, after P5-07 or P5-05 |
| GAP-16.3 | Full | Browser decisions, the self-hosted forge and the re-baseline (MS-6 without GAP-00.10) | 4 | MS-6 | G-7 | Product horizon, or a pre-recording slot proven by integrated scheduling |
| GAP-16.4 | Full | Adopter kit beyond the controls matrix, and the live variant (MS-9 without GAP-00.27) | 8.5 | MS-9 | G-5 at adopter depth | Same; D-PLAN.16's 10 h if released |
| GAP-16.5 | Extended | The further segments | 15 | MS-10 | G-7; the product roadmap | Product horizon |
| GAP-16.6 | Full; Extended | Planned cloud budget | 130 USD planned, 250 ceiling; 90 USD more, ceiling 340 | MS-8, MS-10 | The workbook tracks hours, not cloud spend (models-fleet-rental Contradicts 5) | The planned cloud budget |

Referenced, owned elsewhere and not counted here: GAP-00.2 (SDD-11), GAP-00.9 and GAP-00.20 (SDD-10), GAP-00.13 (SDD-14), GAP-00.24 (SDD-09 and the projects), GAP-00.25 (SDD-07), GAP-00.15, .29, .30 and .33 (SDD-10), Herd's anchoring and serving gaps. M5 needs GAP-00.26 and GAP-00.21; it needs no GAP-16 row.

## 10. Handoff to implementation

**Preconditions (Core).**
- Gate 4 passed with three manifests on one core (SDD-09 G4-1); each project tagged at its gated commit.
- SDD-10's CLI, API, probe script and `audit timeline`; the approval surface D-PLAN.3 picks, or the CLI approver.
- The anchor repository on the off-host anchor store with force-push disabled (SDD-00 D-00.7); secure remote connections available to any remote local nodes.
- Encryption at rest on the volume holding the gateway's data directory, or the `internal` fallback recorded (C-6).
- SDD-14's seeded-defect branch with its style item and the GitHub sandbox token; the Gate 4 outputs for the seeded replay.
- D-16.1 to D-16.6 answered, or their defaults recorded in DECISIONS.md.

**Preconditions (Full and Extended).** Per milestone, as §5's sequencing notes list them; for MS-8 also Herd's rented-node results, GAP-00.20, D-16.5's planned cloud budget and K-1 to K-4.

**First session.**
1. Read this SDD; SDD-00 §3.2 to §3.6, §5.10 to §5.16, §5.21, §7, C-7, C-8, C-22, C-28 and C-29; SDD-10 §4.4; SDD-09 §4.4; the three projects' READMEs and Gate 4 run directories.
2. Run `aia-evals verify-evidence --local` over the three Gate 4 run directories, then `scripts/preflight.py`, and record which nodes serve and which probes are current; together they decide how many nodes MS-1 starts on.
3. Enter plan mode and produce an implementation plan for MS-1 only, carrying §3.3's constraints verbatim; stop for Chad's approval (workspace convention: plan-mode approval before multi-file changes).

**Conventions to record in the platform repository's `CLAUDE.md` (capstone section).**
- From the Gate 4 tags to the Core recording, nothing changes under the seven core package directories or in the three project packages without re-running the affected gates (FR-3); a Full row that changes them is followed by GAP-00.24's re-runs before any Full recording.
- Capstone overrides add no field and load through the same validators as `config/`.
- Every number in a capstone document cites a committed file or a dated source.
- Seeded fixtures carry `seeded` in their file names and on screen; steps that need a service off the box carry `hosted`.
- Tests under `capstone/tests/` carry the `gpu` and `net` markers and never run in hosted CI.
- Secrets appear only as `env:NAME`; recordings never show a key; demo keys are revoked after each recording.
- GPU modes switch only by the documented Herd procedure; no llama.cpp router endpoint is registered on the gateway host.
- Each take uses a new instance name and data directory (`reset`); an instance name is never reused.
- No paid rental hour before the checklist passes; every session goes in the rental log.

**Definition of done.** Core (M5): every item of §8.1 checked with its evidence under `docs/gates/M5/`; §8.2's Core items complete; SDD-00 C-30 holds (CI green, contracts unchanged or the change recorded in SDD-00 Appendix C or D, actual hours recorded, every `[unverified]` item this SDD relies on checked, no placeholder, stub or skipped test); DECISIONS.md records D-16.1 to D-16.6 and the program review. Full and Extended: each milestone's §8.3 item with its evidence under `docs/gates/M5-full/`.

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| models-fleet-rental | Fleet models and sizes (§1, §2); an adopter's node and prices (§3); providers, rates, the VM requirement, pull times and the budget test (§4); the benchmark stack and metrics (§5); demo practice and cost guardrails (§6); the routing-rationale wording (§7); model churn and rising prices (risks) |
| gpu-env-vllm | vLLM is Linux-only; its API key is not a boundary; usage statistics are on by default |
| Herd's documented interface | Rented-node readiness gating; llama.cpp router mode |
| llama-router-multi-model | Router children run without the key on loopback (§3, #30349); one model per `mlx_lm.server` (§6) |
| gateway-governance | What a facade cannot gate (Contradicts 1); the adopter's frameworks (§7) |
| clients-auth | Engine protection per engine (§4); host networking options (§6); the page or CLI substitute for Werd (§8); Caddy and Keycloak versions |
| evals-sandboxing | Seeded defects (§7); numeric verdicts, run-to-run drift and the cross-engine caveat (§9) |
| Course requirements (not reproduced) | The capstone's program-side acceptance, as a neutral pointer |
| local-engine-agent-protocol | MLX node limits (BL 4); no bit-reproducibility (BL 8); the probe (§7) |
| SDD-00 v0.3; the component SDDs through SDD-15 | Contracts, rules, the ledger rows named here; the interfaces of §4.4 |
| exec-schedule (historical), schedule-facts (historical); the planning analysis (planning context) | Workbook facts; R40 and its variants (R40-L, R40-H, R40-HV, R45, R50); the demo goals; the deferral ladder; the two horizons |
| Remote-connection tool documentation, opened 2026-11-05 | Restricting a connection credential to one engine port |
| GuideLLM v0.8.1 README and backends guide, `https://raw.githubusercontent.com/vllm-project/guidellm/v0.8.1/README.md` and `https://github.com/vllm-project/guidellm/blob/v0.8.1/docs/en/guides/backends.md`, opened 2026-11-05 | Run syntax, `benchmarks.json` and `benchmarks.csv`; `api_key` on the `openai_http` backend |
| Remote-connection client documentation | Keepalive, fail-at-start and socket-permission options and their defaults |

### B. Glossary
- **Fleet edition, rented-node edition**: the recording of the `core` profile on local hardware (M5), and of the `full` profile with the rented segment and the other Full steps (product horizon).
- **Local fleet**: the gateway host and the optional reasoning and second inference nodes, each served by Herd, with an off-host anchor store as anchor.
- **Profile**: the tier filter the runner applies to `steps.yaml` (`core`, `full`, `extended`).
- **Segment**: the part of the demo for one domain or one property (routing, drift, audit, scale, box, facade).
- **Seeded**: a defect or a drifted number planted on purpose and labeled as such. **Hosted**: a step that needs a service off the box, labeled as such.
- **Step-run log**: the runner's record of each step's commands, run ids and assertion results.
- **Take**: one complete scripted run, recorded or not, on its own gateway instance and audit chain.


**Completion-review evidence rule.** A source-model comparison, degraded profile, skipped hosted step or prerecorded segment is labeled as such in CLAIMS.md. None is substituted for a passing live Core assertion. Gateway-host router children remain prohibited by C-8. Deployment probes, fixture qualification, training wins, live API permissions and rental readiness are future checks, not verified outcomes of this document pass.


### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft on the 2027-03-31 calendar, fitted to the workbook's 40 h. All decisions PROPOSED |
| v0.2 | 2026-11-05 | Re-planned under ground rules 6 and 12 against SDD-00 v0.3. Dates moved to R40 (P5-05 2027-01-30 to 2027-02-08; M5 at the course end, 2027-02-14). Tiers: Core 46 h (fleet edition, Evidence Pack, readiness checklist), Full 34 h (rented segment under Herd, multi-model node, browser decisions, self-hosted forge and proxy, IDE-agent segment, adopter kit, live variant), Extended 15 h (8x layout, governance upgrades, joint audit view, live drift). The rented node moved from an upgrade decided at Gate 4 to the Full tier, recorded after P3-04. GAP-00.26 and GAP-00.27 replace v0.1's connection and controls-matrix lines; GAP-00.20 is SDD-10's. Mode `demo-ms` replaced by SDD-00's `testgen`. New: the reset rule (a new instance, and so a new audit chain, per take), the step tier and profiles, the fleet networking table, the router rejection on the gateway host, the style item for S4's deny, GuideLLM's `api_key`, restricted connection credentials. Withdrawn: v0.1's cut line (Core is never deferred) and its §9.4 items 2 to 4, which SDD-00 v0.3 settled |
| v0.3 | 2026-11-05 | Completion review: Core S4 uses separate whole-review approve/deny runs; partial item decisions require Full support. Added measured Repo Q&A qualification on the second inference node, deployment identities beyond core hash, explicit mode drain/restart, note_path and gated tuned-model adoption, retained reset evidence and confined administrative fixture setup. Offline hosted skip is distinguished from online passing evidence; two-domain contingency cannot pass Core M5; missing standards/replay is blocking. Core 48 h, Full 34 h, Extended 15 h; fleet ledger 5 h included. Shared requests reconciled with SDD-00 v0.4 Appendix E; no user decisions or runtime tests claimed complete. |
