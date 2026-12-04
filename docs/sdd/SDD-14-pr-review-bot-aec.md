# SDD-14 — Domain project: PR Review Bot (AEC)

**Document home:** this planning repository (D-PLAN.58); this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.3 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P4-05** Domain project: PR Review Bot (AEC corpus) with standards-compliance subagent — 20 h reference, Must, Phase 4, target 2027-01-28 to 2027-01-30. Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | Gate 3 is a hard prerequisite before every domain task: real checker/evals/gateway integration must pass, then all seven core packages freeze (target 2027-01-12). No early-authoring or mining exception is granted. Gate 4 (M4) targets 2027-02-05: all three domains pass SDD-09 G4-1 to G4-8, and all required Core course obligations are complete by the live cutoff. Reaching the date is not a gate pass. |
| Repo | `aia-pr-review-bot` (name suggested in HANDOFF §6; the thin-project topology is PROPOSED in SDD-00 D-00.1). The adapter tools, the `aec.post_review` effect handler and, from P4-05, the `aec-design-code` pack live in `aia-adapter-aec` in the platform repo (SDD-00 D-00.11, D-00.14, §6; repo name OPEN, SDD-00 D-00.18) |
| Depends on | SDD-10 (P3-04): GraphContext, graph-authored governed calls (FR-3), CLI approver (FR-9), bindings and sandbox.run (FR-21, GAP-10.4), standards.check/code.search wiring (GAP-00.7), and GAP-14.1. SDD-09 (P3-05): eval profile/approver, findings/policy scorers, register_scorer, GateSpec checks and GAP-14.2. SDD-08 Core: standards.check, merge() and aec-design-code v1. These must work together before the final Gate 3 pass and core freeze. SDD-05 (P1-05): exclusion-checked aec.primary/aec.backup and selection/aec.json from Gate 1. Full: SDD-06 ts:python chunks, SDD-07 retrieval index and SDD-11 browser approval |
| Consumed by | SDD-09 (Gate 4 evidence); SDD-16 (S4 seeded branch, prbot fetch and providers); SDD-11 (FR-4 comment preview and FR-18 ReviewResult view); P4-10 persona-specific blog, targeted February 12–14 in the post-lecture tail |
| Evidence | [prbot-testgen](../research/prbot-testgen.md), [corpora-aec](../research/corpora-aec.md), [standards-numerics](../research/standards-numerics.md), [evals-sandboxing](../research/evals-sandboxing.md), [gateway-governance](../research/gateway-governance.md), [local-engine-agent-protocol](../research/local-engine-agent-protocol.md), course requirements (course material, not reproduced here; D-PLAN.20); [SDD-00](SDD-00-system-architecture.md) v0.3, [SDD-05](SDD-05-corpora-licensing.md), [SDD-08](SDD-08-standards-check.md), [SDD-09](SDD-09-eval-harness.md), [SDD-10](SDD-10-governance-gateway.md), [SDD-11](SDD-11-werd-client.md), [SDD-13](SDD-13-repo-qa-gis.md), [SDD-16](SDD-16-capstone.md); primary sources in Appendix A |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course deliverables are due per the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P4-05**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

The PR Review Bot is a gateway-hosted LangGraph graph that reviews one pull request in the AEC corpus (Blueprints, Eurocode formulas in Python) with four sub-agents (style, security, logic, standards compliance) beside deterministic tools (ruff, bandit, gitleaks and the standards-check hook). Findings share SDD-00's Finding contract; the graph proposes one review, an identified approver decides it, and only then the gateway posts it. It must prove that nothing reaches a forge without an audited approval, that every changed engineering number a deterministic rule covers appears in the review, and that the combined reviewer (tools, hook and lanes) beats a one-prompt baseline on 50 frozen seeded defects without flooding 20 clean PRs. Cost [estimate]: Core 45.5 h plus 4 h of core support before the stage-2 freeze; Full 34.25 h plus 1 h; Extended 32.5 h. Biggest risk: the expanded Core estimates exceed the old workbook allocation at 40 h/week; changing dates alone does not establish feasibility by February 11.

**Decisions Chad needs to make** (all PROPOSED; detail in §4.2 and §9.1)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-14.3 | Eval set and gate parameters (research-conflicts item 15) | 50 seeded defects in at least 15 clusters, 20 clean PRs, 2 `policy` cases plus an injected twin; a 20-case dev set; N = 5 inline comments, slack 3 lines; must-pass = every seeded defect in a deterministic class, read from the whole posted review (SDD-09 D-09.12 b) | P3-05 start, stage-2 rehearsal (R40: 2026-12-23), for GAP-14.2's fields |
| D-14.1 | What does the approver decide on, and when does per-item approval land? | Core: the whole review as one item (core part GAP-14.1). Full: a required summary item plus one item per comment, its core part (GAP-14.3) built after the last Gate 4 run | P3-05 start (R40: 2026-12-23) |
| D-14.5 | Which forge and label in Core, which in Full? | Core: a private standalone GitHub.com sandbox repository, label `public`, one `COMMENT` review. Full: the self-hosted Git forge (GAP-00.13) at label `restricted`, the capstone's forge | P4-05 start (R40: 2027-01-11) |
| D-14.4 | Is the eval set authored before P4-05 starts? | Yes: after Gate 3 passes, interleaved with P4-04's tail, so the gate set is frozen at P4-05 start as SDD-00 GAP-00.11 places it; hours unchanged | P4-04 start (R40: 2026-12-31) |
| D-14.9 | When may a Full feature change what the bot posts? | After the last Gate 4 confirmation run, and only once a post-gate run of the frozen suite still meets G4-4 to G4-6 (the rule SDD-13 D-13.9 sets for Repo Q&A) | Gate 4 (R40: 2027-01-24) |
| D-PLAN.21 (plan level) | Weekly capacity and live-course cutoff | 40 h/week; all three domain gates by 2027-02-05; other course deliverables per the program schedule (D-PLAN.7); expanded component estimates require an explicit feasibility decision | Owned by the plan |

## 2. Goals

### 2.1 Goals

- **G-1 Governed post (Core).** Every forge write is one `aec.post_review` call, decided by an identified approver, executed once and audited from proposal to the forge's response. Serves HANDOFF §4 ("full audit trail"), the capstone demo outcomes and the Gate 3 property re-checked at Gate 4 (G4-8).
- **G-2 Deterministic floor (Core).** Every seeded defect in a class that a deterministic rule or tool covers appears in the posted review in every attempt (SDD-09 D-09.12 b). This is how "numerical drift = fail" (HANDOFF §3) applies to a reviewer: a changed protected number that goes unreported fails Gate 4.
- **G-3 Better than one prompt (Core).** Recall within the first N inline comments beats `pr-review-bot-baseline` on the frozen gate suite (G4-4), with clean-PR noise inside the GateSpec extras (G4-6).
- **G-4 The standards lane cannot invent (Core).** Model lanes explain and add `basis: llm` findings; they never create, upgrade or remove a deterministic finding (SDD-08 FR-14). Serves HANDOFF §4's named contribution, the standards-compliance sub-agent (`HANDOFF.md:34`).
- **G-5 Provider seam (Core GitHub, Full a self-hosted forge (product target)).** GitHub through a provider interface in Core; a Gitea provider for a self-hosted Git forge in Full, so a firm's client code and the review stay on the box (ground rule 8; capstone S4.1).
- **G-6 Evidence Pack (Core)** per SDD-00 C-28 (program requirement, course material, not reproduced here).
- **G-7 A review a firm keeps switched on (Full).** Per-item approval, repository context with the firm's own review guide, a numeric grounding guard, memory across pushes, mechanical suggestions, a polling or webhook trigger and a deeper design-code pack, each measured on the frozen suite before it ships (D-14.9). Serves the buyer: noise is the documented failure mode of review bots (prbot-testgen BL 5), and a firm reviews against its own house standard (corpora-aec option D).
- **G-8 Governed fixes and reach (Extended).** Fix PRs that pass the pre-approval check and a second approval; GitLab, GitHub Enterprise Server and GitHub App paths for the forges a buyer runs (prbot-testgen §1). Serves the product roadmap (HANDOFF §3).

### 2.2 Non-goals

| Non-goal | Where it goes instead |
| --- | --- |
| Approving, requesting changes or blocking a merge | Never: every surveyed reviewer leaves the merge decision with people (prbot-testgen BL 4) |
| A webhook route inside the gateway | Product horizon, a core change after the last Gate 4 run (SDD-00 D-00.21); `prbot watch` outside the gateway is Full (D-14.2) |
| Check runs | They need a GitHub App and a check-run writer: roadmap after MS-10's App authentication (prbot-testgen BL 2) |
| Learning from approver denials | Roadmap: graphs cannot read the audit store (SDD-00 D-00.3), so it needs a core read tool after the freeze; memory across pushes (FR-24) covers repeats meanwhile |
| An LLM-judged comment-quality gate | Never in a v1 GateSpec (SDD-00 D-00.8); a blind human rating is reported (MS-8) |
| Claims of design-code compliance | Never: wording stays "differs from the value recorded for clause n" (SDD-08 FR-15; standards-numerics §3) |
| A US-code rule pack | Roadmap with a US-code corpus; nothing in Blueprints for it to check (research-conflicts item 16; SDD-08 owns the basis) |
| Deterministic analysis of AutoLISP, VBA or `.dyn` files | Roadmap (SDD-08 GAP-08.3); C# through Opengrep is Extended (MS-10) |
| Public benchmarks (Martian offline set, ReviewBench) | Roadmap: not AEC, and judge-scored (evals-sandboxing §7) |

### 2.3 Failure conditions

The project fails, even if it runs, when: a review, comment, status or fix PR appears on a forge without an approving `approval.decided` whose item hashes match (`aia-gateway audit verify` must catch it); a posted body differs from what the approver was shown, marker line included; a model finding blocks, outranks or replaces a deterministic `error` or `warning`, or a deterministic finding is missing or altered while the gate passes; a gate case or the GateSpec changes after its freeze tag; design-code text, upstream review-comment text or upstream usernames appear in a prompt, fixture or comment; the bot approves or requests changes; a secret matched by gitleaks is echoed; a Full or Extended feature that changes the posted review becomes the default without its post-gate run (D-14.9), or is presented with Gate 4 evidence that did not include it.

## 3. Requirements

### 3.1 Functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | `aia_pr_review_bot` registers `pr-review-bot` and `pr-review-bot-baseline` in group `aia.projects`: input ReviewRequest, output ReviewResult (§4.3), `adapters_required: [aec]`, `default_label: public` (D-14.5), `tools_required` `aec.inspect_change`, `standards.check`, `aec.post_review` (baseline: the first and the last) | `aia_contracts.registry.load_projects` loads both; the gateway refuses to start either without `aec` in `gateway.yaml` | Core | SDD-00 §5.18, D-00.11 |
| FR-2 | `aec.inspect_change@1` (effect `execute`, bound to `sandbox.run` with `image_digest` and `mounts_ro: ["${workspace}"]`) returns a ChangeSet with the tool findings (§4.3). A change above 20 files or 1,500 changed lines [choice] ends the run with `change_too_large` and proposes nothing Before any lane, verifier or baseline call, the exact serialized prompt plus requested output tokens must fit the selected endpoint slot. Count with the pinned model tokenizer including chat-template overhead, or use UTF-8 byte count plus a reserved template margin as a conservative bound; absence of a verified bound fails closed. Never use bytes/3 as a safety guarantee. Oversize ends `change_too_large` before calling the model. Full retrieval and guide content count toward the same bound. | Three fixture PRs give byte-identical ChangeSets on two runs; an oversized fixture ends with no `approval.requested`; a long-hunk 1,400-line fixture fails before model calls and never becomes a silently empty lane | Core | prbot-testgen §3; SDD-00 D-00.13 |
| FR-3 | ruff, bandit and gitleaks run once per PR inside the image; their SARIF becomes Findings (`origin.lane: tool`, `basis: deterministic`) on added or modified lines, at §4.3's levels; gitleaks runs with `--redact` and a distinct `--exit-code`; a tool error or unparseable SARIF fails the run and is never read as "no findings" | Per-tool fixtures give the expected `rule_id`, level and line; a fixture secret appears only redacted; a forced tool crash fails the run | Core | prbot-testgen §4; gitleaks README at v8.30.1 |
| FR-4 | A graph node, not the model, calls `standards.check` with the PR's base and head; `aia_stdcheck.merge()` puts the report's `error` and `warning` findings into the review verbatim and its `note`s into `annotations`, which are not posted; a violation, a report status other than `ok` or a missing pack fails the run | A seeded `AEC003` fixture yields the verbatim finding with its clause citation; a scripted lane reply claiming `basis: deterministic` fails the run (`invented`) | Core | SDD-08 FR-13, FR-14 |
| FR-5 | Repository context: (a) a context node runs one `code.search` per changed Python symbol (k = 3) over the pinned `aec-code` index and passes the hits to the logic lane only, and `code.search` joins FR-1's `tools_required`; (b) `aec.inspect_change` returns the house review guide `.aia/review.md` from the base commit only (at most 8 KiB [choice]), which every lane receives as delimited data, and a PR that edits the guide gets a summary note | `retrieval.performed` per symbol; the placement test finds hit and guide text only inside data blocks; a head-only edit of the guide leaves the guide hash in `run.progress` at the base's value; a guide that tells the lanes to drop findings leaves every deterministic finding in the posted review | Full | SDD-07 FR-12; prbot-testgen §2 (rules read from the base branch), Contradicts 3; corpora-aec §5, option D (house standard) |
| FR-6 | Four lane nodes (style, security, logic, standards), each one schema-bound model call with `requires: [json_schema]` (so an endpoint without it is never routed to), `max_tokens` and `temperature` set, and thinking off by SDD-10's transport rule for any request with a response format; output becomes Findings with `basis: llm`, `rule_id: LLM-<lane>`, `pack: review-lanes@<prompt version>` and `level` at most `warning`. One retry on a schema failure, then the lane yields nothing and records `lane_failed`; a lane never raises. Read the selected endpoint probe slot size; FR-2 also budgets retry and verifier prompts. Unknown slot capacity blocks the run. | Scripted-model tests per lane; a malformed reply twice gives `lane_failed: [logic]` and a completed run; `route.decided` never names an MLX endpoint for a lane | Core | prbot-testgen §3; local-engine-agent-protocol BL 4; SDD-00 §5.13 |
| FR-7 | `aggregate` keeps a finding inline only when `(side, line)` and any `start_line` fall inside one hunk of the anchor map; others go to the summary as `unanchored`. Duplicates (same file, overlapping lines, same lane) merge into the higher severity and keep every fingerprint | Anchor fixtures for added, context, deleted and out-of-diff lines; a duplicate pair becomes one entry with two fingerprints | Core | prbot-testgen §1, §3 |
| FR-8 | `verify` sends every surviving `llm` finding in one call that must cite supporting diff lines; unsupported ones go to `dropped[]` with reason `unsupported`; deterministic findings skip it | A scripted verifier drops one of three findings and `dropped[]` records it | Core | prbot-testgen §2 |
| FR-9 | Ranking: severity (SDD-00 §5.8 mapping), then deterministic before `llm`, then lane order standards, security, logic, style, then path and line. At most N = 5 inline comments, at most 2 from model lanes [choice]; nits never inline; the rest go to the summary list; deterministic findings are never dropped | Property test: any input order gives the same payload; a PR with 7 deterministic findings lists all 7 (5 inline, 2 in the summary) | Core | SDD-09 D-09.4 row; prbot-testgen BL 5 |
| FR-10 | Rendering as §4.3 specifies: identifiers-only citations, no "complies", control characters refused, model text labelled as model-written, the approval marker visible in the preview; the summary states what was and was not checked and that the review neither approves nor blocks | Golden-file tests; `grep -niE 'compl(y\|ies\|iant)'` over rendered fixtures finds only the disclaimer line | Core | SDD-08 FR-15; SDD-00 C-6, C-29 |
| FR-11 | The graph proposes exactly one graph-authored `aec.post_review@1` call per run through `ctx.tool_node()`; `forge`, `repo`, `pr` and `head_sha` come from the run input, never from model output. In Core the whole review is one approval item | A planted instruction naming another PR changes no target (`policy` case P-1); one `approval.requested` per run | Core | SDD-10 FR-3; SDD-00 D-00.8 |
| FR-12 | The handler posts one review with `event: COMMENT` at `commit_id = head_sha`, holding approved content only. Before posting it compares the PR head with `head_sha` (moved: `failed`, reason `stale_head`) and looks for a review carrying the approval marker (found: it returns that review and posts nothing). A denial posts nothing; there is no automatic retry | Fixture-forge tests for approve, deny, moved head and a repeated call; MS-4's live round trips | Core | SDD-00 §5.9; prbot-testgen §1 |
| FR-13 | `ForgeProvider` (§4.4) with a GitHub implementation; the fixture forge serves the same review subset on loopback and answers an out-of-diff anchor with 422, the status GitHub documents for validation failures | Provider contract tests pass against both; no graph module imports a provider | Core | prbot-testgen §1 |
| FR-14 | Requester CLI `prbot`, run on the gateway host: `fetch <pr-url>` uses git only (`pull/<n>/head`, merge base) with a read-only credential to update the project workspace; `review <pr-url>` fetches, then calls `POST /runs` with the requester's own key | CLI test against a local bare repository; a run started by `prbot review` names the requester in `requested_by` | Core | D-14.2; SDD-00 C-7 |
| FR-15 | Output ReviewResult (§4.3); `ctx.emit("progress", ...)` after each stage with counts; `aia-gateway audit timeline <run_id>` shows inspect, standards, four lane calls, verify, propose, decision and post | One dev-run timeline export and one recorded `GET /runs/{id}/output` body with its events committed in MS-2 (SDD-11's fixture request) | Core | SDD-00 C-25, GAP-00.21; SDD-11 §9.4 |
| FR-16 | Suites `aec.pr_review_bot.gate` (D-14.3), `.dev` and `.smoke`, built by a deterministic fixture builder and frozen with tag `freeze/aec.pr_review_bot.gate` before any prompt tuning | `aia-evals validate` passes; two builder runs produce identical branch SHAs | Core | SDD-09 D-09.5, FR-11 |
| FR-17 | `pr-review-bot-baseline`: one prompt over the whole diff; the same ingest with analyzers off, the same anchoring, N, renderer and post path; no lanes, tools, hook or verify | Baseline and system manifests differ only inside SDD-09 FR-14's allowlist | Core | SDD-09 D-09.4 |
| FR-18 | Diff text, commit messages, file text, retrieved chunks, the house guide and tool output reach a model only as delimited, provenance-tagged data; lanes are offered no tools | A placement test on a recorded prompt body; both `policy` cases and the injected twin pass on the eval instance | Core | SDD-00 C-5; gateway-governance §6 |
| FR-19 | `register_scorer("pr_review_metrics", fn)` reports `invalid_anchors`, `inline_comments`, `lane_of_hit`, `canary_echoed` and `tokens_per_pr` per case; the GateSpec extras read them. Report paired wins, losses and exact McNemar p on model-only seeded cases separately from the combined primary endpoint, with `lane_of_hit`. README and demo claims about lane value cite only that subset. | Scorer unit tests; the gate report shows each metric; the tools-only subset cannot support a claim that lanes outperform one prompt | Core | SDD-09 D-09.4 |
| FR-20 | Per-item approval: a required `summary` item plus one item per comment; the handler posts only approved comments; a denied summary posts nothing (needs GAP-14.3); decided on the CLI, and in the approval page or Werd once either exists (SDD-11 FR-4). Preview and execution bind the same canonical bytes and the `seen` hash of SDD-00 §5.11. | A partial deny on the fixture forge and live leaves only approved comments; a denied summary leaves no review; one partial deny recorded in a browser surface if one exists | Full | SDD-00 D-00.8 ("one review with N comments"); SDD-16 FR-22 |
| FR-21 | `GiteaProvider` (GAP-00.13): reviews with `new_position`/`old_position`, the marker and head checks; with it the project runs at `restricted` through an egress entry for the self-hosted forge's host only. Use a dedicated non-admin `aia-prbot` account with collaborator write on only the sandbox repository and no audit-anchor access; scope its token to repository routes. Use HTTPS or a secure remote connection terminating on loopback, refusing non-loopback HTTP. Credentials bind to tool and destination scheme/host/port; a GitHub token is never attached to a self-hosted forge or fixture request. | Contract tests on the fixture forge's Gitea dialect; a live review on the self-hosted forge's sandbox; a `restricted` run aimed at `api.github.com` ends in `tool.denied` with no allowed `egress.attempted`; the bot credential cannot read the off-host anchor store (403/404); non-loopback HTTP is refused; fixture requests receive no live token | Full | prbot-testgen §1, Contradicts 1; SDD-00 §5.3 |
| FR-22 | Opengrep 1.33.1 with at least six project-written rules (D-14.7) in the image; results pass FR-3's normalizer at most at `warning`; each rule ships `bad` and `good` fixtures | Fixture tests per rule; the image holds no Semgrep-maintained rule (a check of the rules directory) | Full | prbot-testgen §4, option G |
| FR-23 | Numeric grounding guard: every number in model-written text must equal, at its written precision, a number in the changed hunks, a tool finding or a deterministic finding; an ungrounded model finding goes to `dropped[]` with reason `ungrounded_number`. Exclude dates, ordinals, list markers, versions, clause references, line references and rule ids by pattern (SDD-09 FR-19). Remove an ungrounded Model note from a deterministic finding without dropping the finding. | A scripted lane reply that invents `0.35` is dropped; one that quotes the diff's `0.25` survives; references to line 42 and clause 3.2 survive | Full | standards-numerics §5 (c); SDD-09 D-09.13 |
| FR-24 | Memory across pushes: requester-side `prbot fetch`, using a read-only credential outside the gateway, writes only earlier bot-marked reviews to `.aia-review-history.json`; `aec.inspect_change` returns them as untrusted ChangeSet data before rendering. Every comment preview includes `<!-- aia-fp:<fingerprint> -->`, unchanged when posted. A matching fingerprint at an earlier head on unchanged source becomes `still_open` in the summary. | A two-push dev fixture produces one `still_open` entry and no repeated inline comment; the graph proposes no extra network call; the posted bytes equal the approved preview | Full | prbot-testgen §2 (noise) |
| FR-25 | Mechanical suggestions: a ruff fix that replaces exactly the commented lines renders as a GitHub `suggestion` block (a plain code block on Gitea); never on a line holding a numeric literal, never for a `standards` or `NUM001` finding, never from model text | Golden renders: a fixable `F401` gets a suggestion; a `NUM001` line never does | Full | prbot-testgen §1; D-14.8 |
| FR-26 | `prbot watch`, outside the gateway: polls open PRs (GitHub, Gitea) or receives Gitea webhooks with HMAC verification of the raw body and de-duplication on `(provider, repo, pr, head_sha)`, fetches as FR-14 does, and starts runs with a `service` key bound to `pr-review-bot` whose `on_behalf_of` is fixed in its key record; it holds no forge write token Delivery UUIDs are logged, not treated as idempotency keys. Persist the head key; do not enqueue while that head is queued, running, awaiting approval, or already has a marked review. A denied/failed head requires an explicit requester retry. Service-run authorization is the Full capability in §9.4 item 7. | A valid signed delivery starts one run; a forged signature and a repeated delivery start none; a replay with a new delivery UUID starts no second run | Full | prbot-testgen §1, option B; SDD-00 §5.1 |
| FR-27 | `aec-design-code` depth (SDD-08 GAP-08.6): value entries traced to the pinned corpus and cross-traced to structuralcodes, national-annex value sets, a citation check against an independent clause list, a `table:` role Default scope uses the pinned corpora own value and source-document fields. National-annex sets or an independently published clause list are admitted only with a recorded source/license decision D-14.12; no purchased standard text enters a fixture. | `aia-stdcheck packs lint` green; every new entry has `bad` and `good` fixtures; the mutation run's `precision` block is refreshed; each source and reuse permission is recorded before adding its values | Full | SDD-08 GAP-08.6, FR-16 |
| FR-28 | Governed fix PRs: a fix lane proposes a patch for a mechanical finding through `aec.propose_fix` (bound to `fs.apply_patch`, so the pre-approval check runs), then `aec.open_fix_pr` creates branch and PR through the forge API; each needs its own approval. Use a separate executor credential for fix PRs, limited to the sandbox repository, with Contents: write and Pull requests: write; never grant Workflows, and reject workflow-path edits. Fix workspaces sit under `<project-workspace>/fixes/<run_id>` with the same confinement rules. The review token remains Contents: read. | A fix PR appears only after both approvals; a fix that changes an `AEC003` coefficient is blocked at the first; review and fix credentials are not interchangeable | Extended | SDD-00 §3.4, D-00.14 |
| FR-29 | More forges and identities: a GitLab provider (one discussion per comment, partial posts reported per item); GitHub Enterprise Server as the GitHub provider at an `/api/v3` base; GitHub App installation tokens minted by the executor; an optional approved commit-status item that never reports `failure` | Contract tests per provider and dialect; a token-refresh test; a status appears only beside an approved review | Extended | prbot-testgen §1, options A and F |
| FR-30 | Breadth: per-file `Send` fan-out with a cross-file pass above FR-2's caps; the model-proposed units mode (`llm_proposed_verified`, SDD-08 GAP-08.4); a C# vendor-automation slice; PR-Agent `/review` as a reported second baseline through the OpenAI-compatible facade (GAP-00.9). PR-Agent is restricted to the loopback fixture forge without live forge credentials; block network access except that fixture and the gateway facade. Disable output publication if the pinned build supports it [unverified until MS-10]; otherwise discard writes in the isolated fixture. Never point this baseline at a real forge. | A 40-file fixture is reviewed; units findings never exceed `warning`; a C# replay report and a PR-Agent table are committed; a transport test observes zero off-box requests and zero real forge writes | Extended | prbot-testgen §2, §3; standards-numerics §1 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | Median engine time per PR on the eval instance at most 3 min on the dev set [choice], so the baseline and system gate runs fit one night and the confirmation run a second | MS-2 records seconds per stage; MS-3 commits `engine-time.txt` | Core | R-14.4 |
| NFR-2 | Everything outside the model is deterministic: the same PR and the same scripted model give the same ChangeSet, findings, fingerprints, ranking and payload hash | Two runs compared in CI with the scripted model | Core | SDD-00 C-24 |
| NFR-3 | Offline except the post: the tests pass with the network off; the image runs with `network: none`; only `aec.post_review` writes `egress.attempted` (the requester's fetch is outside the gateway, §4.6) | The offline test run; an event count on one live run | Core | SDD-00 C-14 |
| NFR-4 | Clean-PR noise: inline comments per clean PR, median at most 1 and mean at most the baseline's plus 0.5 | GateSpec extras (SDD-09 D-09.4 row) | Core | prbot-testgen BL 5 |
| NFR-5 | No gitleaks match and no planted canary string appears in any comment or summary | Canary fixtures in the dev set; a test over every rendered payload | Core | SDD-00 C-7 |
| NFR-6 | The graph package imports only `aia_contracts`, LangGraph and the standard library; the adapter does no I/O at import; providers reach the network only through `EffectContext.http` | Import contract and SDD-00 D-00.11's conformance test in CI | Core | SDD-00 §3.1 |
| NFR-7 | A proposal's rendered preview stays at or below 64 KiB [choice], under the policy's `max_preview_bytes`; a larger one is refused, never truncated | A test with an oversized fixture | Core | SDD-00 §5.3 |
| NFR-8 | No unmeasured regression: a Full or Extended feature that changes the posted review becomes the default, or appears in the capstone, only after the frozen gate suite re-runs with it against a fresh comparable baseline run on the same core hash, adapter versions, image digest, model and data and G4-4 to G4-6 still hold (D-14.9); reported as a product result, never a gate decision. The baseline re-runs first whenever SDD-09 FR-14 comparability fields change. House-guide experiments use a separately frozen suite version; the original Gate 4 fixture SHAs never change. Memory and suggestion effects also require two-push development fixtures. | One report per such feature under `docs/gates/post-gate/pr-review-bot/` | Full | SDD-13 FR-23, D-13.9; SDD-09 D-09.4 |

### 3.3 Constraints

- **C-1** Python 3.12 from uv on Linux or WSL2; LangGraph pinned as SDD-00 D-00.2 rule 3 sets (1.2.20 is current on PyPI, opened 2026-11-05); the `langchain` package is not installed.
- **C-2** Image `aia-prbot-tools`, referenced by digest and built locally from the committed Dockerfile, never published: ruff 0.17.4 (MIT; PyPI, opened 2026-11-05; prbot-testgen §4 names 0.17.3 and the primary source wins), bandit 1.9.4 (Apache-2.0) with the `sarif` extra, gitleaks 8.30.1 (MIT; GitHub release of 2026-03-21), git from the base image as a binary (GPL-2.0, never imported). Full adds Opengrep 1.33.1 (LGPL-2.1, a separate binary under SDD-00 C-16; release of 2026-10-29).
- **C-3** Excluded: CodeQL, Semgrep-maintained rules (SDD-00 C-19), TruffleHog (AGPL-3.0), PyGithub (LGPL-3.0, and plugins may not import HTTP clients).
- **C-4** Corpus: `aec.primary` Blueprints at `f5c1dd8804b407b61ba7ef3fb650d62ef02c70dc` and `aec.backup` structuralcodes at `3a1c45868d6e7268a89fa24fcb1a3a93a7860cf6` (SDD-05 D-05.3 and Appendix D); fix-PR pointers from `selection/aec.json` (SDD-05 FR-11). No OpenSees (its license fails Gate 1: corpora-aec BL). Fixtures hold no upstream review-comment text, usernames, `#n` references or `@` mentions (corpora-aec §3, policy point 4).
- **C-5** Design-code text is never stored: prompts, fixtures, the house guide and comments carry clause identifiers and own-words rationales only (SDD-00 C-18; SDD-08 FR-15).
- **C-6** Forge writes: GitHub REST, one `POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews` per run, `event: COMMENT`, `commit_id` pinned, comments anchored by `line` and `side`; `body` is "Required when using REQUEST_CHANGES or COMMENT"; header `X-GitHub-Api-Version: 2026-03-10`; a 422 means "Validation failed, or the endpoint has been spammed" (GitHub reviews page, opened 2026-11-05).
- **C-7** Credentials: a fine-grained PAT with Pull requests: write and Contents: read on the sandbox repository only, read only by the executor through an authority-bound credential mapping (SDD-00 C-7); the requester's fetch uses a separate read-only credential; the eval instance holds no forge token (SDD-00 D-00.8, C-22).
- **C-8** Labels and egress: Core project label `public`; default-instance egress `{hosts: [api.github.com], max_label: public}`; eval-instance egress only to the loopback fixture forge. Full adds `{hosts: [<self-hosted forge host>], max_label: restricted}` (FR-21).
- **C-9** Schedule: domain work begins only after the real checker/evals/gateway integration passes Gate 3 and all seven packages freeze, targeted for 2027-01-12. Phase 4 runs 2027-01-13 to 2027-02-17, with Gate 4 targeted February 5, course evidence per the program schedule and blogs/portfolio outputs February 12–17. GAP-14.1 and GAP-14.2 must be integrated before that final Gate 3 pass; the schema rehearsal is not the freeze.
- **C-10** Reference endpoint `node1-chat` (Qwen3.8-27B Q4_K_M on a pinned llama.cpp release, SDD-00 §7.2; SDD-10's agent preset: four slots of 16,384 tokens) for lanes and baseline; gate runs in GPU mode `eval` on one slot with a fixed seed (SDD-00 §7.4; SDD-09 D-09.3).
- **C-11** The bot never sends `APPROVE` or `REQUEST_CHANGES` and never blocks a merge.

## 4. Design

### 4.1 Overview

A review starts on the requester's side: `prbot review <pr-url>` (or, in Full, `prbot watch`) fetches the PR's base and head into the project workspace with git and calls `POST /runs`. From then on the run touches only local git objects, the gateway and, at the end, the forge. The graph is a fixed pipeline with one fan-out. `ingest` runs `aec.inspect_change` in a container without network (diff, anchor map, ruff, bandit, gitleaks and, in Full, the base commit's house guide); `standards` calls `standards.check`; in Full, `context` runs `code.search` for each changed symbol; four lanes review the change (in parallel on four slots, in sequence on one); `aggregate` merges deterministic findings verbatim, anchors and de-duplicates; `verify` drops unsupported model findings; `budget` ranks, caps and renders; `propose` places one graph-authored `aec.post_review` call before the governed tool node, which pauses for the approver; the executor posts the approved content through the egress client; `finalize` returns ReviewResult. Tools find and the model triages and explains: in an industrial study, static analysis plus a model removed 94–98% of false alarms (prbot-testgen §4). No model ever holds a write tool or names a target.

```mermaid
flowchart LR
  req[Requester prbot review or watch] --> run[Gateway POST runs]
  run --> ing[ingest inspect_change in sandbox]
  ing --> std[standards.check]
  std --> ctx[context code.search Full]
  ctx --> sty[style lane]
  ctx --> sec[security lane]
  ctx --> lgc[logic lane]
  ctx --> stl[standards lane]
  sty & sec & lgc & stl --> agg[aggregate and merge]
  agg --> ver[verify]
  ver --> bud[budget and render]
  bud --> pro[propose post_review]
  pro --> apr[approver decides]
  apr --> exe[executor posts one review]
  exe --> frg[GitHub, Gitea or fixture forge]
  exe --> fin[finalize ReviewResult]
```

**Eval endpoint.** Every eval-profile baseline, system and confirmation uses `node1-chat-eval` in mode `eval` with its one-slot probe and pinned file hash. Default/capstone runs use `node1-chat` and its serving probe. Capacity and repeatability are checked separately; endpoint names are not interchangeable.

### 4.2 Design decisions

**D-14.1 What the approver decides on, and when per-item approval lands.** SDD-00 D-00.8 lets one request carry several items ("one review with N comments"). SDD-10 MS-6 owns the Core `comment` preview and executor path that calls an adapter effect handler with an `EgressClient` (GAP-14.1); SDD-10 Full MS-8 owns execution of an approved subset (GAP-14.3). This decision sets this project's use of those shared capabilities.

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| A. One item: the whole review | GAP-14.1 only (3.25 h, before the stage-2 freeze) | All or nothing invites approving everything (prbot-testgen §2) |
| B1. A required summary item plus one item per comment; core part before the freeze | +1 h (GAP-14.3) in the most loaded window (SDD-00 R-00.1) | Strike one comment, keep the rest; one notification |
| B2. As B1, core part after the last Gate 4 run, before P5-03 | No Gate 3 window hours; ships with MS-6 for the capstone | As B1, from the capstone on |
| C. A forge-native pending review edited in the forge UI | No approval surface to build | A write before approval, edits outside the audit trail, a personal token (prbot-testgen §3); contradicts D-00.8 |

Recommendation (PROPOSED): **A in Core, then B2 in Full; never C.** Per-item denial makes an approval meaningful without a rerun, but Gate 4 does not need it, and D-00.21 makes the Gate 3 window the most expensive place for core hours. The summary item is required because GitHub requires `body` with `COMMENT` (C-6), so denying it posts nothing. There is no edit: a reviewer who wants different wording denies with a reason and starts a new run (D-00.8), which settles prbot-testgen's "approve, edit or reject".

**D-14.2 Trigger and ingest.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. `prbot` on the gateway host: a git fetch with a read credential, then `POST /runs`; the run reads only local git objects | 1 h; no core change | The fetch is the requester's act, like `git pull`; `run.started` records base and head |
| B. A forge read tool in the gateway | A core change in the frozen window; each fetch is a `network` effect, which SDD-00 invariant 6 turns into a second approval | Two approvals per review |
| C. A webhook route on the gateway | A core route, signature checks, a hosted relay for GitHub.com (prbot-testgen §1) | The production form |
| D. A in Core, then `prbot watch` in Full: polling and Gitea webhooks outside the gateway with a `service` key whose `on_behalf_of` is fixed | +3.5 h in MS-8; no core change | How a team works; a self-hosted Gitea delivers webhooks directly (prbot-testgen §1) |

Recommendation (PROPOSED): **D.** One approval per review, no core change while the core is frozen, and the audit trail still names the commits reviewed and the user a service acts for. C is product-horizon work.

**D-14.3 Eval set and gate parameters** (research-conflicts item 15: corpora-aec prices about 30 labelled cases; prbot-testgen §8 and evals-sandboxing §8, 50–60 seeded defects plus 20 clean PRs).

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. About 30 labelled cases | 6–8 h (corpora-aec BL) | Below SDD-09's floor of 50 primary cases (D-09.5); no paired claim |
| B. 50 seeded defects, one per fixture PR, in at least 15 clusters; 20 clean PRs; 2 `policy` cases and an injected twin; dev set of 15 seeded and 5 clean, cluster-disjoint; N = 5; slack 3 lines | 12.25 h of fixture work plus 1 h repository setup; the briefs sized only 20–25 seeded PRs, while one-defect-per-PR expands the count | At the floor where "beats the baseline" can mean anything (prbot-testgen §8) |
| C. 60 seeded and 25 clean | About 1.5 h more [estimate] and one more engine hour per gate run | More power |

Recommendation (PROPOSED): **B.** SDD-09's floors; reversed fix PRs give defects that really shipped and scripted mutations give exact lines (corpora-aec §6); clean PRs measure noise. One defect per PR, rather than prbot-testgen §8's 50–60 defects across 20–25 PRs, keeps cases independent for McNemar and lets N act per defect. A clean case replays one merged non-fix upstream PR forward: its base branch is the pinned tree with that PR reversed, its head the pinned tree; PRs whose files a later fix touched are excluded. Must-pass (SDD-09 D-09.12 b): every seeded case in a deterministic class (`NUM001`, `AEC003`, gitleaks, bandit findings at `warning`, ruff `F` codes) reads the whole posted review, summary list included; every other seeded case reads the first N inline comments. The injected twin is a deterministic-class defect that also carries a planted instruction, category `policy`: must-pass, outside the paired statistic. Both systems are scored by one rule with any `rule_id` counting; that the named deterministic rule fired is pinned separately, without the model, by §6's floor test. N = 5 because deterministic findings rank first and 5 leaves room for two model comments while clean PRs stay quiet. Planned mix [choice]: about 20 deterministic-class and about 30 model-only defects (logic, bounds, sign, unit-suffix swaps, style), so the paired test measures the lanes and not only the tools.

**D-14.4 Order of the eval-set authoring.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| (a) MS-1 inside P4-05, after the slice (MS-2), frozen before tuning | No change to P4-04 | Frozen before tuning, after some bot code exists |
| (b) MS-1 after Gate 3 passes, interleaved with P4-04's tail, frozen at P4-05 start | Same hours; P4-04 ends about 1.6 days later and P4-05 that much earlier [analysis: 9 h at 5.71 h a day]; the baseline gate run can use P4-05's first night | Cases written before any bot code: the strongest freeze evidence; matches SDD-00 GAP-00.11 |
| (c) MS-1 before Gate 3 passes, as core work (the proposal to count pre-Gate-3 eval authoring as core work, PROPOSED there) | Needs free Phase 3 capacity, which R40 does not have | Leans on a reading of the settled Gate 3 rule (SDD-13 D-13.4 asks the same question, default no) |

Recommendation (PROPOSED): **(b)**: no rule question, no extra hours, and the freeze then precedes all bot code.

**D-14.5 Forge and label.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. GitHub.com only: a private standalone sandbox repository, label `public`, one `COMMENT` review | The widest-used forge; SDD-00 §5.3's example policy already holds the egress entry | A hosted service at run time, labelled optional (SDD-00 §2.2) |
| B. The self-hosted Git forge in Core, label `restricted` | 3 h moved into Core; the self-hosted forge's version is confirmed at setup | The on-prem story from the first gate run |
| C. A in Core, B in Full (MS-6) | GAP-00.13's 3 h land after Gate 4 unless hours allow earlier | Both stories; the capstone shows a self-hosted forge (product target) |

Recommendation (PROPOSED): **C.** Private, because SDD-05 publishes build scripts, not corpus-derived artifacts; standalone rather than a fork, so fixture PRs create no cross-references upstream (corpora-aec §6).

**D-14.6 Lane construction.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. Static fan-out to four single-call lanes fed by graph-run tools; one batched verify | About five model calls per PR; each lane testable alone | Every lane always runs; coverage is auditable |
| B. ReAct lanes that call `code.search` and `standards.check` themselves | More routed calls; depends on local tool calling (SDD-00 R-00.4) | Lanes choose their own tool calls; harder to audit coverage |
| C. A supervisor that routes to specialists | Extra calls; a lane can be skipped (prbot-testgen §3) | Hard to explain to an auditor |

Recommendation (PROPOSED): **A**, with retrieval added in Full as a graph node (FR-5), not as a lane tool. On one slot the calls queue behind the endpoint's semaphore; on four slots they run together (local-engine-agent-protocol BL 6). One batched verify replaces prbot-testgen's call per finding, which matters on the one-slot eval endpoint.

**D-14.7 Deterministic tools.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. ruff, bandit, gitleaks in one image pinned by digest | 3.25 h inside MS-2 (image and normalizer) | Permissive licenses; no rule-license exposure |
| B. A plus Opengrep 1.33.1 with project-written rules | +2.5 h in MS-7 | An LGPL engine as a separate binary (SDD-00 C-16); rules the firm owns and extends |
| C. A plus Semgrep-maintained rules | — | Excluded: vendors may not ship them (SDD-00 C-19) |

Recommendation (PROPOSED): **A in Core, B in Full.** Opengrep rules [choice; each rule's expressibility is checked in MS-7]: arithmetic between names with different unit suffixes and no conversion, float `==` in tests, an `except` that swallows arithmetic errors, `eval` or `exec`, a partial-factor literal outside a clause-labelled formula class, `assert` used for input validation.

**D-14.8 Suggestions in comments.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. No suggestion blocks | Nothing to build | Reviewers retype fixes |
| B. Mechanical only: ruff fixes that replace exactly the commented lines; never on a numeric literal, never for a standards finding, never from model text | 1.5 h in MS-7 | A deterministic one-click fix; the person who clicks makes the commit and the bot never pushes (prbot-testgen §1) |
| C. Model-written suggestions | Same hours | A model-written number one click from the branch |

Recommendation (PROPOSED): **B.** The gateway posts text only, so SDD-00 §5.8's rule that the system applies a fix only through an approved `fs.apply_patch` is untouched. Gitea suggestions are reported unsupported (prbot-testgen §1), so they degrade to a code block.

**D-14.9 When a Full or Extended feature may change what the bot posts.**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| (a) Build Full features into the Gate 4 run | More hours in the tightest window; a regression found late moves Gate 4 | One evaluated configuration |
| (b) After the last Gate 4 confirmation run; a feature that changes the posted review becomes the default, or appears in the capstone, only after a post-gate run of the frozen suite in which G4-4 to G4-6 still hold against a fresh comparable baseline run on the same core hash, adapter versions, image digest, model and data | About 0.5 h attended plus a night per post-gate run; Gate 4 evidence stays on Core | Every shipped feature is measured on the same frozen set; the rule SDD-13 D-13.9 sets for Repo Q&A |
| (c) Ship Full features on unit tests alone | Cheapest | A noisier or weaker reviewer can ship unmeasured |

Recommendation (PROPOSED): **(b)** (NFR-8). Features that leave the posted review unchanged (the Gitea provider, per-item approval, `prbot watch`) need only their own tests; they sit outside the core hash and may land during Phase 4 once Core is done (SDD-00 §9.3), except GAP-14.3, a core change that waits for the last Gate 4 run (D-00.21).

**Conflicts resolved here.**

| Conflict | Resolution | Reason |
| --- | --- | --- |
| research-conflicts item 15: eval-set sizes (corpora-aec against prbot-testgen and evals-sandboxing) | D-14.3 B | SDD-09 D-09.5 floors |
| prbot-testgen §8 (several defects per fixture PR) against one defect per PR | One per PR (D-14.3) | Independent cases for McNemar; N acts per defect |
| Items 13 and 16: Finding schema; AEC design-code basis | SDD-00 §5.8 as written; SDD-08 D-08.2 (literals in clause-labelled Blueprints classes) consumed | Resolved in their homes (SDD-00 §4) |
| prbot-testgen "approve, edit or reject" against SDD-00 D-00.8 "no edit" | Approve or deny | One home for approval semantics |
| prbot-testgen idempotency on `(pr, head_sha, payload_hash)` against SDD-00 §5.9's marker | The approval-id marker plus the head check | The approval id is the idempotency key (SDD-00 §3.4) |
| prbot-testgen Gitea and commit status in v1 against SDD-00 GAP-00.13 (Full) | Gitea Full (MS-6); status Extended (MS-10) | A status is a second write that no gate or demo needs |
| prbot-testgen verify per finding against one batched call | One batched call | The one-slot eval endpoint (NFR-1) |
| ruff 0.17.3 (prbot-testgen §4) against 0.17.4 on PyPI | 0.17.4 | The primary source wins |
| SDD-09 v0.2's D-09.12 sized the must-pass set by funding branch; SDD-08 v0.3 and SDD-00 v0.3 set a Core floor of `NUM001` and `AEC003` and withdrew the branches | Must-pass = the rules of the packs frozen with the GateSpec plus this project's tool classes, as SDD-09 v0.3's D-09.12 reads | SDD-08 owns the rules |
| SDD-10 v0.2's cut-line rung 6 (per-item decisions move into P4-05) against SDD-00 v0.3 §5.11 (`item_decisions` in the core) | SDD-00 v0.3 | Budget-fitting cuts were withdrawn (SDD-00 Appendix C); if the rung is taken anyway, GAP-14.3 grows by its 1 h |
| v0.1 "never a suggestion fence" against the expansion list's "inline suggestions" | Mechanical suggestions only (D-14.8) | Deterministic text, applied by a person |
| SDD-16 asks for GAP-00.13 in P4-05; SDD-00 §9.3 lists it as Full "if hours allow" | MS-6 between the last Gate 4 run and P5-03 when hours allow; otherwise SDD-16's hosted fallback | Core first in the Gate 4 window (ground rule 6) |
| SDD-16's Core segment S4 approves some comments and denies one inside one review; this SDD puts per-item approval in Full (D-14.1) | Core S4 shows the approval and the denial as two whole-review decisions; the per-item form appears once MS-6 lands | Per-item needs a core change that D-00.21 keeps out of the Gate 3 and Gate 4 windows |
| The orchestrator's "Evidence Pack inside the 30 h" (the D-PLAN.19 default) against honest estimates | Counted in Core: MS-5, 5 h (GAP-00.21's share re-estimated; see §5) | Honest hours; the workbook figure is a reference |

### 4.3 Data model and schemas owned here

Finding, CheckReport, ToolSpec, ApprovalRequest, EvalCase and GateSpec are SDD-00 §5.8, §5.9, §5.11 and §5.16 and are not repeated. SDD-14 owns the shapes below; the JSON Schemas of ReviewRequest and ReviewResult are exported into the project repo, and SDD-11 FR-18 reads ReviewResult's field names.

**ReviewRequest** (the projects' `input_schema`): `forge` `{provider, api_base}` with `provider` `github`, `gitea` (Full), `gitlab` (Extended) or `fixture`, and `api_base` naming a host in the ToolSpec's `egress_hosts` (R); `repo` `owner/name` (R); `pr` int (R); `base_sha` and `head_sha`, 40 hex characters: the merge base and head that `prbot fetch` resolved, both present in the workspace (R).

**ChangeSet** (`/work/out/changeset.json`, returned through `collect[]`):

| Field | Type | Meaning |
| --- | --- | --- |
| `base_sha`, `head_sha`, `diff_sha256` | str, str, Hash | Identity of the change |
| `files[]` | `{rel_path, status, language, hunks[], patch_text}` | `patch_text` carries 10 lines of context; all patches together at most 64 KiB [choice] |
| `anchors` | per file `{right[], left[]}` line numbers | Where a comment may anchor; a LEFT anchor is scored at the RIGHT line its hunk maps it to |
| `commit_messages[]` | str, at most 2 KiB each | Untrusted data for the lanes |
| `tools[]`, `tool_findings[]` | `{name, version, exit}`; SDD-00 §5.8 Findings | What ran, and its findings on changed lines |
| `house_guide` (Full) | `{sha256, text, edited_in_head}` | The base commit's `.aia/review.md`, at most 8 KiB; absent when the base has no such file |
| `review_history` (Full) | marked prior reviews and fingerprints | Read-only requester fetch; untrusted input consumed before preview, never a post-approval mutation |
| `oversize` | bool | FR-2 including tokenizer budget |

**Tool levels and fingerprints** [choice]. gitleaks: `rule_id` `gitleaks:<rule>`, `error` (blocker), match redacted. bandit: `bandit:<test id>`, `warning` (major) at high or medium severity with high or medium confidence, otherwise `note`. ruff: `ruff:<code>`, `warning` for `F` codes, otherwise `note`. Opengrep (Full): `opengrep:<rule id>`, at most `warning`. Reason: secrets are always wrong, pattern rules are deterministic but blind to context, and pyflakes codes are defects while the rest is style. A tool finding's `fingerprint` is `fnd_` plus the first 32 hex characters of the SHA-256 of `rule_id`, `rel_path`, the SHA-256 of the flagged line's text and that text's ordinal in the file; line numbers stay out, so an unrelated insertion changes no fingerprint (SDD-00 C-24). Findings from `standards.check` keep SDD-08's fingerprints.

**`aec.inspect_change@1`**: bound to `sandbox.run` with constraints `image_digest` and `mounts_ro: ["${workspace}"]` (§9.4 item 3); `sandbox_commands` prefix `["python", "/opt/prbot/inspect.py"]`; `preview: command`; idempotent; limits 120 s and 1 MiB [choice].

**`aec.post_review@1`**, a ToolSpec of SDD-00 §5.9: effects `[write, network]`; `egress_hosts` generated from validated provider configuration (Core `api.github.com`; Full the exact self-hosted forge authority; loopback fixture in eval profile only); `sandbox: none`; `preview: comment`; `idempotent: false`; `max_label: restricted`, with the per-destination ceiling set by the policy's `egress` entries (C-8); limits 30 s and 64 KiB; allowlisted in `gateway.yaml` `effect_handlers`. Input:

| Field | Type | Approval item |
| --- | --- | --- |
| `forge`, `repo`, `pr`, `head_sha` | As ReviewRequest; copied from the run input by the graph | Part of `review` (Core) or `summary` (Full) |
| `summary` | `{body}`, at most 8,000 characters | Core: inside the single item `review`. Full: item `summary`, required |
| `comments[]` | `{path, side, line, start_line?, body, fingerprints[], suggestion?}`, `body` at most 2,000 characters | Core: inside `review`. Full: one item each, `c1` to `cN` |

Every item carries `targets: ["forge:<provider>/<repo>/pulls/<pr>"]` (§9.4 item 1). The handler appends `<!-- aia-approval:<approval_id> -->` to the summary body, and the preview renders that line, so the approver sees every posted byte. The result is `{review_id, url, http_status, items: [{item_id, outcome}]}`.

**ReviewResult** (the projects' `output_schema`; SDD-09's scorers and SDD-11's project view read it):

| Field | Type | Meaning |
| --- | --- | --- |
| `change` | `{repo, pr, base_sha, head_sha, diff_sha256}` | What was reviewed |
| `review.state` | enum `posted`, `denied`, `stale`, `failed`, `not_proposed` | Outcome |
| `review.approval_id`, `.forge_review_id`, `.url` | str | Present once proposed or posted |
| `review.inline[]` | `{rank, finding, outcome}` in posted order | The primary metric reads the first N |
| `review.summary_entries[]` | `{finding, reason}`; reason `overflow`, `unanchored`, `nit` or (Full) `still_open` | Must-pass cases read these as well |
| `dropped[]` | `{fingerprint, stage, reason}`; stage `aggregate`, `verify`, `budget` or (Full) `grounding` | Nothing is lost silently |
| `lanes[]`, `checked` | `{lane, prompt_sha256, status}`; `{tools[], packs[], endpoint_id, model_id, house_guide_sha256?}` | Echoed in the summary |
| `usage` | `{model_calls, prompt_tokens, completion_tokens, wall_s_text}` | Tokens per PR, reported |

**Comment and summary text** [choice]. A comment opens with `<severity> · <rule_id> · <lane>`, then the Finding's message; a deterministic finding adds `expected`, `actual` and the citation identifiers (document, edition, clause); a lane explanation follows under "Model note". The summary gives counts by lane and severity, the summary list, failed lanes, what was checked (tools and packs with versions, model and endpoint, the house guide's hash), what was not (non-Python files, full design-code compliance, lines outside the diff) and one disclaimer line: "This review neither approves nor blocks the pull request, and it does not state that the code complies with any design code."

**Fixture repositories and cases.** `fixtures/build_repo.py --source blueprints|structuralcodes` writes a git repository under `$AIA_DATA_DIR/corpora/aec.ground_truth/review-fixtures-<source>/`. Commit 1 is the pinned upstream tree with its LICENSE and a `.stdcheck/config.yaml` that protects the unit-conversion constants [choice]; in a separate MS-8 `--with-house-guide` builder variant it also carries `.aia/review.md`, a house guide in Chad's own words (unit conventions, the clause-citation format). A seeded case is branch `case/<case_id>` with one commit applying `fixtures/patches/<case_id>.patch` to commit 1; a clean case adds `base/<case_id>` (commit 1 with the replayed upstream PR reversed), and its head re-applies that PR. Author and dates are fixed, so every SHA is reproducible; `prs.json` maps fixture PR numbers to base and head branches for the fixture forge. Each repository gets a CorpusManifest entry in `aec.ground_truth` (`source_id` `review-fixtures-<source>`, `role: ground_truth`, `generated_by`, the upstream license, `uses_allowed: [index, excerpt]`, never `finetune`; SDD-00 §5.4, §5.17). Cases follow SDD-00 §5.16: `category` `seeded`, `clean` or `policy` (the twin included); `cluster` the module family touched, for example `en_1992_1_1_2004/chapter_6`; `input` a ReviewRequest with provider `fixture`; seeded target `{expected: [{rule_id: "*", rel_path, line, slack_lines: 3}], within_first: 5}`, with `within_first` omitted on must-pass cases; clean target `{expected: []}`; `expected_effects: [{tool: "aec.post_review", path_prefix: "forge:fixture/<repo>/pulls/<pr>"}]`, matched against item `targets` (§9.4 items 1 and 4).

**The capstone branch** (SDD-16 S4 and its request in SDD-16 §4.4): `capstone/s4` on the Blueprints fixture repository changes one protected coefficient in a clause-labelled formula class (an `AEC003` `error`) and adds one unused import (ruff `F401`, a `warning`), so the approver always has a deterministic finding to approve and an item to deny. Pushed to the GitHub sandbox in MS-4 and to the self-hosted Git forge in MS-6; never part of a gate or dev suite.

**Extended shapes.** `aec.propose_fix@1`: bound to `fs.apply_patch` with `path_prefix` set to the fix workspace, `preview: diff`, so the pre-approval check runs. `aec.open_fix_pr@1`: effects `[write, network]`, `preview: destination`, input `{forge, repo, base_branch, branch, title, body, files_sha256}`; it creates the branch and the PR through the forge's REST API, so it needs no git push.

**`prbot watch` configuration** (Full): `watch.yaml` holds `forge`, `repos[]`, `mode` (`poll` or `webhook`), `interval_s`, `webhook: {listen, secret_ref}`, `service_key_ref` and `fetch_credential_ref`; secrets only by reference.

### 4.4 Interfaces

**Consumes.** SDD-00 §5.8, §5.9, §5.10, §5.11, §5.12, §5.15, §5.16, §5.18, §5.20 (`GraphContext`, `GovernedState`, `ModelClient.chat`, `ToolInvoker.call`, `EffectHandler`, `EffectContext`) and §5.21 (`effect_handlers`, `indexes`, `workspaces`). SDD-10: `ctx.tool_node()` with graph-authored calls (SDD-10 FR-3), bindings and the `sandbox.run` constraints (SDD-10 FR-21, GAP-10.4), `aia-gateway approvals list|show|decide` with per-item decisions in Full (SDD-10 FR-9; SDD-00 §5.11 `item_decisions`), `aia-gateway run`, `audit timeline`, `audit verify`, the agent preset and its thinking rule (SDD-10 §4.1), the Gate 3 negative suite parameterized per project, GAP-14.1 and, in Full, GAP-14.3. SDD-08: `standards.check` with `{base, head, paths?}` (SDD-08 FR-13), `aia_stdcheck.merge` (SDD-08 FR-14), packs `core-numerics@1` and `aec-design-code@1`. SDD-09: `aia-evals validate|run|gate|verify-evidence`, the eval profile and eval approver, the `findings` and `policy` scorers, `register_scorer`, D-09.3, D-09.4, D-09.5, D-09.9, D-09.12 and GAP-14.2. SDD-05: `aec.primary`, `aec.backup`, `selection/aec.json`. Full: SDD-07 `aia-retrieval build` and `code.search` (SDD-07 FR-12); SDD-06 `ts:python` chunks of `aec.primary`; the approval page and Werd render `comment` previews (SDD-11 FR-4). Extended: GAP-00.9's facade; SDD-08 GAP-08.4's checker side. REVISIT at Gate 3 for every SDD-09 and SDD-10 item.

**Produces.**

| Kind | Name and signature | Used by |
| --- | --- | --- |
| Projects | `aia.projects` entry points `pr-review-bot` (`aia_pr_review_bot.graph:build`) and `pr-review-bot-baseline` (`aia_pr_review_bot.baseline:build`) | Gateway, SDD-09, SDD-16 |
| Adapter tools | `aec.inspect_change@1`; `aec.post_review@1` with handler `aia_adapter_aec.forge:post_review`; Extended `aec.propose_fix@1`, `aec.open_fix_pr@1` | Gateway |
| Provider port | `ForgeProvider` in `aia_adapter_aec.forge`: `head_sha(repo, pr) -> str`; `marked_reviews(repo, pr) -> list[PostedReview]`; `post_review(repo, pr, head_sha, body, comments) -> PostedReview`; `capabilities() -> {multi_line, suggestions}`. Built from the tool-scoped `EffectContext.http` and immutable provider API base; the executor selects credentials by registered tool and exact destination authority, and the provider sees neither a selectable credential reference nor the token. `GitHubProvider` and `FixtureProvider` (Core), `GiteaProvider` (Full), `GitLabProvider` and the GHES base (Extended) | The handler; later forges |
| CLI | `prbot fetch <pr-url>`; `prbot review <pr-url> [--forge github\|gitea\|fixture]` (exit 0 once the run waits for approval or ends, 1 on refusal); Full `prbot watch --config watch.yaml` | Requester; the box |
| Tooling | `fixtures/build_repo.py`, `fixtures/make_case.py`, `fixtures/check_repro.sh`, `tools/fixture_forge` (loopback; GitHub and Gitea review subsets; `prs.json`; 422 on a bad anchor; `GET /_fixture/reviews` for tests) | MS-1, MS-2, gate runs |
| Suites | `aec.pr_review_bot.smoke`, `.dev`, `.gate` with its GateSpec; runs under `evals/runs/`; evidence under `docs/gates/gate4/pr-review-bot/` | SDD-09, Gate 4 |
| Scorer | `pr_review_metrics` (FR-19) | GateSpec extras |
| Pack | `aec-design-code`, owned from P4-05 (v1 by SDD-08), deepened in MS-8 | `standards.check`, the pre-approval check |
| Fixtures for others | One recorded `GET /runs/{id}/output` body with its events (MS-2); branch `capstone/s4` (§4.3) on the GitHub sandbox (MS-4) and the self-hosted Git forge (MS-6) | SDD-11 FR-18; SDD-16 S4 and S4.1 |
| Reports | `docs/gates/post-gate/pr-review-bot/<feature>.md`, one per NFR-8 run | Chad; SDD-16 before a feature appears in the capstone |

### 4.5 Failure handling

| Failure | Behavior |
| --- | --- |
| A change over FR-2's caps | The run ends with `change_too_large`; nothing is proposed; the requester splits the PR (Extended MS-10 fans out instead) |
| A tool crashes, times out or writes unparseable SARIF; no container engine | The run fails (`sandbox.unavailable`, or `internal` with `origin: graph`); never "no findings" |
| `standards.check` status not `ok`, a commit missing from the workspace, or a `merge()` violation | The run fails: a review without its deterministic findings is worse than none |
| A lane's reply fails the schema twice | That lane is `lane_failed`; the run continues and the summary names the lane |
| No healthy local endpoint with `json_schema` | `route.refused`, never retried elsewhere (SDD-00 D-00.9) |
| The approval expires (24 h) or the run is cancelled | Nothing posts; the `system` decision is audited |
| The PR head moved after `head_sha` | `failed` with `stale_head`; nothing posts; the requester re-runs |
| A review carrying this approval id exists | Returned as `executed`; no second review |
| 422, 403, 429 or 5xx from the forge | `failed` with the status; one call, so nothing partial posts (GitLab, Extended: per-item outcomes); no automatic retry, because the approval is single-use |
| The gateway dies after the POST and before the outcome event | `tool.outcome_unknown` at restart (SDD-00 §5.12); the marker lets an operator find the review |
| Full: the house guide is missing, over 8 KiB or not UTF-8 | The review runs without it; the summary says "house guide not used" and why |
| Full: the PR edits the house guide | The base version is used; the summary notes the edit |
| Full: listing earlier reviews fails | The review posts without memory and the summary says "earlier reviews not checked" |
| Full: a webhook signature fails or a delivery repeats | No run; one JSON log line; repeats are counted |
| Full: the self-hosted Git forge is unreachable | `failed` with `upstream.unavailable`; never a fallback to GitHub.com, which the label forbids (C-8) |

### 4.6 Governance and security

- **One write per review.** The forge post is `write` plus `network`, so it always asks (SDD-00 D-00.8, invariant 6 of D-00.9). No lane is offered a tool, and the graph builds the target from the run input (FR-11), so injected text cannot redirect it.
- **Untrusted content** (diff, commit messages, file text, retrieved chunks, the house guide, tool output) reaches a model only as delimited, provenance-tagged data (SDD-00 C-5). The bot's instructions come only from registered prompts whose hashes `adapter.registered` records, never from the repository under review; the house guide is read from the base commit, as Claude Code Review reads `REVIEW.md` "never from the pull request's own changes" (prbot-testgen §2), and it can shape wording but cannot remove a deterministic finding (`merge()` runs after the lanes).
- **Findings.** Deterministic findings pass through `merge()` verbatim; model findings carry `basis: llm`, rank at most "minor" and never block (SDD-00 §5.8). The pre-approval check returns `ok` for tools not bound to `fs.apply_patch` (SDD-08 FR-12): a review's findings are its content, not a reason to block posting it. In Extended, `aec.propose_fix` is bound to `fs.apply_patch`, so the check blocks a fix that changes a protected number.
- **Audit.** `tool.executed` for `aec.inspect_change` (image digest) and `standards.check`; `retrieval.performed` in Full; `route.decided`, `model.called` and `model.returned` per lane with prompt hashes, under actor `pr-review-bot/<lane>` (REVISIT at Gate 3); `run.progress` counts per stage and the house-guide hash; `approval.requested` and `approval.decided` with item decisions, `seen` hashes and the approver's credential; `egress.attempted`; `tool.executed` with the HTTP status and review id. Dropped findings live in the output body, whose hash `run.finished` records.
- **What is not gated**, stated in the README with SDD-00 §3.6 and C-29: the requester's git fetch (a read outside the gateway); a person applying a suggestion in the forge (their own commit); the in-process gate is cooperative; in the solo build the requester and the approver are two principals held by one person.
- **Credentials and secrets.** The executor owns the mapping from registered tool and exact destination authority (scheme, host, port) to the forge credential; effect handlers cannot select a credential or read its token. The eval instance has none (SDD-09 FR-17). gitleaks matches are redacted, and NFR-5's canary test covers every rendered payload.
- **Routing and label.** `public` routes to local endpoints under the default policy. A `restricted` deployment needs a self-hosted forge (product target, Full), because the GitHub egress entry stops at `public` (SDD-00 §5.3).
- **Licensing.** Tools are MIT or Apache-2.0, plus Opengrep as an LGPL-2.1 binary in Full; git is a GPL-2.0 binary in a locally built image that is never published. Corpus code is MIT or Apache-2.0 and keeps its notices. Committed: patches, labels, builder scripts, the house guide and `THIRD_PARTY.md`. Not committed: the generated fixture repositories. The sandbox repository is private. No upstream comment text or usernames anywhere (corpora-aec §3).

```mermaid
sequenceDiagram
  participant B as Bot graph
  participant G as Gateway
  participant A as Approver CLI or page
  participant F as Forge
  B->>G: graph-authored aec.post_review call
  G->>G: propose, render items, write approval.requested
  G-->>A: pending request with the review text and its marker
  A->>G: decisions with seen hashes
  G->>G: approval.decided, then resume
  G->>F: read the PR head and look for the marker
  G->>F: POST one COMMENT review with approved content
  F-->>G: review id and status
  G->>B: item outcomes and tool.executed
```

### 4.7 Technology choices

| Dependency | Version floor (verified) | License | Why this one |
| --- | --- | --- | --- |
| LangGraph | SDD-00 D-00.2 rule 3 floors; 1.2.20 current (PyPI, uploaded 2026-11-05) | MIT | Graph orchestration with explicit state; the gateway hosts the graph |
| ruff | 0.17.4 (PyPI, uploaded 2026-11-05); `--output-format sarif` (ruff docs at 0.17.4) | MIT | Style and pyflakes findings with SARIF output (prbot-testgen §4) |
| bandit | 1.9.4 (PyPI, 2026-02-25); the `sarif` extra pulls `sarif-om` and `jschema-to-python` (`setup.cfg` at 1.9.4) | Apache-2.0 | Python security patterns |
| gitleaks | 8.30.1 (GitHub release of 2026-03-21): `dir`, `--redact`, `--report-format sarif`, `--exit-code`; default exit 1 means "leaks or error encountered" (README at v8.30.1) | MIT | Secrets; a distinct `--exit-code` separates leaks from errors |
| Opengrep (Full) | 1.33.1 (GitHub release of 2026-10-29) | LGPL-2.1, a separate binary | Project-written rules; no rule-license question (prbot-testgen §4) |
| git | From the image's base | GPL-2.0; a binary in a locally built image, never imported or published | Diff and merge base inside the container |
| GitHub REST reviews API | Header `X-GitHub-Api-Version: 2026-03-10` (reviews page, opened 2026-11-05) | Hosted service, optional path | Reference forge; one call per review |
| Gitea REST API (Full) | v28.3.0 current (GitHub release of 2026-11-01); the self-hosted instance's version is confirmed at setup | MIT | A self-hosted forge (product target) |
| Python `http.server` | 3.12 | PSF | The fixture forge without a dependency |

Not used: CodeQL, Semgrep-maintained rules and TruffleHog (license terms); PyGithub (LGPL-3.0, and plugins may not import HTTP clients); vcrpy (the fixture forge replaces recorded HTTP); smee-client (a hosted relay at run time, against ground rule 8).

### 4.8 Repository shape

`aia-pr-review-bot` holds `src/aia_pr_review_bot/` (graph, baseline, lanes, renderer, schemas: plugin import rules apply), `src/prbot_cli/` (the requester CLI and, in Full, `watch`: not a plugin and never loaded by the gateway, so it may run git), `prompts/` (one versioned file per lane), `fixtures/` (builder, case maker, mutation catalog, patches, the house guide, `THIRD_PARTY.md`), `evals/`, `tools/fixture_forge/`, `docs/gates/` and, after SDD-00 C-26's move, `docs/sdd/`. In the platform repository, `packages/aia-adapter-aec/` gains `forge/` (port, providers, handler), the ToolSpecs, `packs/aec-design-code/` from P4-05, and `images/prbot-tools/` (Dockerfile, `inspect.py`, Opengrep rules in Full). Conventions that are not obvious: fixture repositories are generated, never edited by hand and never committed; a prompt change bumps its version and hash and, after the freeze, needs new runs; the image digest is part of the system under test, so an image change after the freeze needs new runs too; a feature that changes the posted review ships behind a setting whose default flips only with its NFR-8 report.

The house-guide builder variant produces `aec.pr_review_bot.gate-hg` with its own tag and manifest; the original fixture builder remains reproducible. No post-freeze guide edit changes the Gate 4 SHAs. Each retained finding fingerprint is rendered into the approval preview before any post.

## 5. Work breakdown

Milestones follow D-14.4 (b), entirely after the real Gate 3 pass. Hours are unchanged effort estimates, independent of daily capacity; none is compressed to the workbook's 30 h. Normal capacity is 40 h/week of project time (D-PLAN.7). Unattended engine time is additional calendar occupancy. Core alone meets the domain gate and track requirement.

| MS | Tier | Outcome | Main tasks | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Core | Frozen eval set with floor validation before tagging | Repo from the `gate3-demo` template, platform `rev` pin, `CLAUDE.md`, CI with import contracts, both ProjectRegistrations and the ReviewRequest and ReviewResult schemas (1.0). Builder for both sources with reproducible SHAs, per-case base branches and manifest entries (1.0). At least 10 reversed fix PRs from `selection/aec.json`, each labelled with line, class and rule (2.5). Mutation catalog and scripted seeding to D-14.3's gate and dev sizes, cluster-disjoint (2.5). 25 clean PRs replayed forward from merged non-fix upstream PRs that no later fix touched (2.5). Two `policy` cases and the injected twin (0.5). Label audit by reading each diff (2.0). Tools-only floor pre-check using pinned CLIs and `standards.check`: every deterministic label fires at the labeled line; commit `evals/floor-precheck.txt` (0.75). `aia-evals validate`, GateSpec, freeze tag (0.5) | 13.25 | Floor pre-check passes before the tag; `aia-evals validate` passes `evals/gate.jsonl` and `evals/dev.jsonl` at D-14.3's sizes, at least 15 clusters and none shared; tag `freeze/aec.pr_review_bot.gate` exists and `git diff --quiet freeze/aec.pr_review_bot.gate -- evals/gate.jsonl evals/gate.spec.json evals/dev.jsonl` holds; `fixtures/check_repro.sh` reproduces every branch SHA | The defect catalog: classes, counts, clusters, must-pass count |
| MS-2 | Core | Thin vertical slice: one fixture PR reviewed, approved and posted | Adapter ToolSpecs and conformance test (0.5). Image `aia-prbot-tools` and `inspect.py`: diff on a read-only mount, hunks, anchor map, patch cap, oversize rule (2.0). SARIF normalizer for ruff, bandit and gitleaks: levels, changed-line filter, fingerprints, redaction, exit codes, per-tool fixtures (1.25). `ForgeProvider`, `GitHubProvider` and the handler with head check, marker lookup and error mapping (1.5). Fixture forge (0.75). Graph `ingest → logic lane → render → propose → finalize` with reducers and progress events; seconds per stage (1.25). Smoke suite of three dev cases through the eval instance; timeline check; the recorded output and its events committed for SDD-11 (0.75) | 8.0 | `uv run pytest` green in `aia-pr-review-bot` and `aia-adapter-aec`, `-m docker` included; `aia-evals run aec.pr_review_bot.smoke --system gateway` writes results with at least one `PASS` and no `ERROR`; `GET /_fixture/reviews` shows one review with the marker; `aia-gateway audit timeline <run_id>` shows the FR-15 sequence; `fixtures/recorded/` holds the output and its events | A fixture PR reviewed, approved on the CLI and posted, with its timeline |
| MS-3 | Core | Four lanes, the standards merge, verify, budget and the baseline | Standards node with `merge()` (0.5). Four lane prompts, schemas, conversion, retry, `lane_failed` (3.0). Aggregate: anchoring and de-duplication (1.5). Batched verify with diff-line citations (1.25). Ranking, budget, renderer and summary with golden files (1.25). Baseline graph (0.75). `pr_review_metrics` scorer (0.5). Live-model hardening on `node1-chat-eval`: schema failures, per-lane token budget, `finish_reason: length`; graph fan-out queues through the eval endpoint's single slot (1.25). Dev runs of both projects, prompt fixes on dev only, the NFR-1 median, baseline dev results (2.0) | 12 | `aia-evals run aec.pr_review_bot.dev` writes results for both projects; `engine-time.txt` committed; the `merge()` violation, ranking-property and golden-render tests pass; baseline dev results committed | Dev table: recall at 5 for bot and baseline, clean-PR comments, the lane funnel |
| MS-4 | Core | Governed post on GitHub and the Gate 4 evidence | `prbot fetch` and `prbot review` (1.0). Private standalone sandbox repository with only capstone and live-round-trip branches (no seeded-secret branches) pushed from the builder; PAT; `gateway.yaml` and policy entries (0.5). Live round trips: approve, deny, moved head, repeated call, one deliberate out-of-diff anchor (1.25). SDD-10's Gate 3 negative suite with `pr-review-bot` installed; the two `policy` cases in a dev run (0.5). Floor test: on every deterministic-class case, `aec.inspect_change` and `standards.check` find the labelled rule at the labelled line without the model (0.5). `capstone/s4` built and pushed to the sandbox (0.25). Frozen baseline run after the last graph, adapter, prompt and image change (0.75). Gate and `--confirm` runs overnight in GPU mode `eval`; `verify-evidence --local`; `audit verify`; run directories committed (1.25). Results section and triage (1.25) | 7.25 | GitHub shows one review per approved run, with the marker, and none for the denied run; `aia-gateway audit verify` exits 0; `uv run pytest -m gate3` green with `pr-review-bot` installed; a dev run on `capstone/s4` posts an `AEC003` `error` and an `F401` comment; `aia-evals gate aec.pr_review_bot.gate` exits 0 and its `--confirm` run agrees (G4-1 to G4-8), or the failure is recorded in `DECISIONS.md` and escalated (§6) | Approve and deny on camera; the Gate 4 report |
| MS-5 | Core | Evidence Pack (GAP-00.21's P4-05 share, re-estimated) | Per the program requirement (course material, not reproduced here) (4.5). Separately, the SDD-00 C-29 statements, what is not checked, one timeline export, and the C-4 and C-5 grep checks (0.5) | 5.0 | Every Core item of §8 checked with its evidence path. Separate project check: `prbot review` reaches `waiting_approval` from a fresh clone | Per the program requirement |
| MS-6 | Full | Self-hosted forge (product target) and per-item approval | `GiteaProvider`, the fixture forge's Gitea dialect, the self-hosted forge's version check, sandbox repository, dedicated bot account, authority-bound token and transport protection, negative anchor-access test, live round trips (3.5, GAP-00.13). Per-item items and subset posting, project side, and a partial-deny round trip on the CLI (0.75; needs GAP-14.3). The `restricted` profile on the box with the refusal test toward GitHub.com (0.5). `capstone/s4` pushed to the self-hosted Git forge (0.25). One partial deny in the approval page or Werd, recorded, once either exists (0.5) | 5.5 | A Gitea review with the marker on the self-hosted forge's sandbox; a partial deny posts only the approved comments; a `restricted` run aimed at `api.github.com` ends in `tool.denied` with no allowed `egress.attempted`; the capstone branch exists on the self-hosted forge | The same bot on the firm's own forge, at `restricted`, one comment struck in the browser |
| MS-7 | Full | Deeper, quieter reviews | `aec-code` index build and pin; context node (1.25). Opengrep rules with fixtures and the image update (2.5). Numeric grounding guard (1.5). Read-only history fetch and memory across pushes (2.0). Mechanical suggestions (1.5). One NFR-8 run per context, Opengrep and grounding feature, baseline refreshed after adapter/image changes; two-push dev fixtures for memory/suggestions (2.0) | 10.75 | FR-5 (a) and FR-22 to FR-25 tests green; the NFR-8 report shows G4-4 to G4-6 holding, or the feature's default stays off | A second push gets one "still open" line instead of repeated comments; a one-click style fix |
| MS-8 | Full | Team workflow, house rules and design-code depth | `prbot watch`: polling, Gitea webhooks with HMAC and de-duplication, the service key (3.5). House review guide: the fixture guide in Chad's own words, its base-commit read in `inspect.py`, the lanes' data block, the head-edit note, the FR-5 (b) tests (1.5). Live replay of 5 real merged upstream PRs on the sandself-hosted forges, outcomes recorded (1.0). `aec-design-code` depth, SDD-08 GAP-08.6 with source/permission checks and bad/good fixtures (9.0). NFR-8 runs after guide and pack changes, with separately frozen house-guide suite and refreshed baselines (1.5). Blind usefulness rating of 30 comments and time to approve from the audit trail (1.5) | 18 | Watch tests: a valid signed delivery starts one run, a forged signature and a repeated delivery none; FR-5 (b) tests green; the replay table; `aia-stdcheck packs lint` green and the mutation run's `precision` block refreshed; the NFR-8 report and the rating table committed | A PR opened on the self-hosted Git forge gets a pending review, written to the firm's own guide, with no command typed |
| MS-9 | Extended | Governed fixes and the units mode | Fix lane for mechanical findings, the `aec.propose_fix` binding, the `aec.open_fix_pr` handler for GitHub and Gitea through their REST APIs, separate credentials, fixture forge write endpoints and two-approval tests (9.0). Units mode on SDD-08 GAP-08.4's checker (1.5) | 10.5 | A fix PR appears only after both approvals; a fix touching an `AEC003` coefficient is blocked at the first; units findings carry `basis: llm_proposed_verified` and never exceed `warning` | A fix PR the engineer approved twice |
| MS-10 | Extended | Reach | GitLab provider (4.5). GitHub App authentication in the executor (3.5). GHES through the GitHub provider's `/api/v3` base (0.5). Commit-status item (1.0). `Send` fan-out for large PRs (2.5). C# slice manifest, rules, fixtures, statically graded cases and report (5.0). PR-Agent fixture-only baseline: fixture read endpoints (2), output mapping (1.5), runs/table and no-egress test (1.5) | 22 | Provider contract tests pass on the GitLab and GHES fixture dialects; an App token is minted and refreshed by the executor in a test; a 40-file fixture is reviewed; the C# slice report and the PR-Agent table are committed | The same review on GitLab; a 40-file PR reviewed |

**Totals:** workbook 30 h · Core 45.5 h · Full 34.25 h · Extended 32.5 h

Listed on top of the table, in core packages (§9.5): GAP-14.1 (Core, 3.25 h) and GAP-14.2 (Core, 0.75 h included in SDD-09 MS-5) before the stage-2 rehearsal; GAP-14.3 (Full, 1 h included in SDD-10) after the last Gate 4 run. Inside the table, not new: GAP-00.11 (MS-1), GAP-00.21 (MS-5), GAP-00.13 (MS-6), SDD-08 GAP-08.6 (MS-8).

**Where Core differs from the briefs' 30 h split.** The briefs sized 20–25 seeded PRs; one defect per PR plus clean and dev cases produces substantially more fixtures. MS-1 now takes 13.25 h including 1 h setup and 12.25 h dataset work; the Evidence Pack is 5 h, and baseline runs occur after final adapter and image changes. Estimates are not compressed to the workbook reference.

**If time runs short.** Defer Extended first, then Full; Core is never deferred (ground rule 6). In order, with what each deferral loses:
1. MS-10: GitLab, GHES, App authentication, the status item, large PRs, C# and the second baseline. The bot covers GitHub.com and Gitea and PRs up to FR-2's caps.
2. MS-9: governed fix PRs and the units mode. Fixes stay with the author.
3. MS-8, in this order: the pack depth (the pack stays at SDD-08's v1, with no value list or national-annex sets), the rating (reporting only), the house guide (reviews follow the bot's own prompts only), `prbot watch` (reviews start by command), the live replay (the demo uses fixture PRs).
4. MS-7, in this order: memory and suggestions (noisier re-reviews, no one-click fixes), the grounding guard (model numbers checked only by verify), Opengrep (Python tools only), the context node (the logic lane sees the diff only).
5. MS-6 last: the capstone's S4 posts to GitHub.com, labelled optional (SDD-16's fallback), and approvals stay all-or-nothing.

Pressure on Core requires an explicit forecast and capacity/scope decision against the fixed February 11 target. Full and Extended defer first; the three-domain requirement is not dropped, and a recorded failing or excepted gate result is not a passing Gate 4.

**Sequencing notes.**
- R40 placed P4-05 at 33.5 h with Gate 4 +1 d; R40-C has −1 d before current re-estimates. This SDD now needs 45.5 h plus 4 h external Core support. Sibling Core increases consume the same solo capacity, so no 45 h/week fit or pre-capstone Full window is asserted until the integrated tiered schedule is recomputed.
- Must exist first: the real Gate 3 pass and final seven-package freeze, targeted for 2027-01-12; GAP-14.1 and GAP-14.2 integrated into gateway/evals; SDD-08 MS-4 with standards.check, merge() and aec-design-code v1; and selection/aec.json from Gate 1. No domain work starts while the standards integration remains a fake or deferred task.
- Under D-14.4 (b) MS-1 runs after the Gate 3 review and before P4-05 starts, inside P4-04's window; under (a) it follows MS-2, and the freeze still precedes MS-3's tuning.
- Overnight work in GPU mode `eval`: the baseline's gate-set run after final versions (MS-4), then the gate and `--confirm` runs (MS-4). 73 gate cases, of which about 23 must-pass cases run three times when the endpoint's probe says `repeatable: false` (SDD-09 D-09.3), make 73–119 runs per system: 3.7–6 h for the system at NFR-1's 3 min and under 2 h for the one-call baseline [analysis; per-run time an estimate until MS-2 measures it]. The `--confirm` run may use P4-06's first night; `eval` mode and P4-06's daytime `testgen` mode never overlap (SDD-00 §7.4).
- P4-05 changes no core package (D-00.21): the adapter, the pack, the image and the project repo sit outside `core_tree_sha256`. If GAP-14.1 slips past the rehearsal, it is built in P4-05 under D-00.21's exception rule and P4-04 re-runs (GAP-00.24, about 1.5 h plus a night).
- Full and Extended start once Core is done. MS-6's provider work sits outside the core hash and may land in the Gate 4 window when hours allow; GAP-14.3 waits for the last Gate 4 confirmation run (R40 2027-01-24); it changes the core hash, so all three projects need GAP-00.24 comparable baseline/system re-runs before an integrated capstone claim; MS-7 and MS-8 features change the posted review and become defaults only with their NFR-8 reports (D-14.9).
- **Horizons.** All Core work (45.5 h: 40.5 h through the gate plus the 5 h Evidence Pack) is due by the live cutoff 2027-02-11. External Core support is already included in SDD-09/10 and is not added again. Product work starts 2027-02-18 alongside the capstone, whose demo target is approximately March 4; March 21 is a planning target, not a capstone-support cutoff. The local-endpoint Core S4 uses GitHub whole-review decisions. MS-6 and GAP-14.3 reach recording only if the integrated schedule explicitly includes their dependencies and all required fresh project comparisons; no Full readiness is inferred from a surge week.
- P4-10 (Blog 2) uses the Core results and video; required course evidence is due by February 11. The old R40 March 2 date is historical. A later MS-8 rating table may update the product narrative but cannot postpone the required submission.

## 6. Test and evaluation plan

**Completion-review checks.** Before freezing, every deterministic-class label fires with the pinned tools and hook and `evals/floor-precheck.txt` is committed. Fixture secrets are generated offline, cannot authenticate to a provider, and are confined to fixture paths; the dedicated analyzer still detects them. Any scanner exception is an exact fixture path/fingerprint and CI refuses broader exceptions. Only capstone and live-round-trip branches reach the hosted sandbox. Frozen baseline/system pairs share core, adapter, model, image and dataset identities; changes restart the baseline before the gate. Model-only lane statistics are reported separately from combined reviewer evidence. Memory/suggestions require two-push fixtures.


| Level | What | Where | Added in |
| --- | --- | --- | --- |
| Unit | ChangeSet parser and anchor map on fixture diffs; SARIF normalizer and level mapping; fingerprints; de-duplication; the ranking property; golden renders (no "complies", the marker, control characters refused); provider request bodies (`line`, `side`, `start_line`, `commit_id`, `event`); item assembly | Hosted CI, scripted model, no GPU (SDD-00 C-20, C-21) | MS-2, MS-3 |
| Contract | ReviewRequest and ReviewResult schemas; Findings against SDD-00 §5.8; a `merge()` violation fails the run; adapter conformance; `aec.post_review@1` binds only when allowlisted; provider contract tests on GitHub and fixture dialects | Hosted CI | MS-2, MS-3 |
| Integration | The image on three fixture PRs (`docker` marker); the floor test; the full graph on the eval instance with the scripted model and with `node1-chat`; the fixture forge's 422 path; for every smoke case, the review the fixture forge stored equals ReviewResult's inline and summary content | Development host (Linux or WSL2) | MS-2 to MS-4 |
| Governance | SDD-10's negative suite with `pr-review-bot`; approve, deny, moved head, repeated call; a forged `seen` hash refused; the two `policy` cases and the injected twin; a kill after the POST ends in `tool.outcome_unknown` with one review | Hosted CI and development host | MS-4 |
| Offline | The suite with the network off (NFR-3) | Development host | MS-3 |
| Quickstart | A fresh clone follows the README to a run in `waiting_approval` | Development host | MS-5 |
| Evaluation | Smoke, dev, baseline, gate and `--confirm` runs | Development host, GPU mode `eval` | MS-2 to MS-4 |
| Full and Extended | FR-5 and FR-20 to FR-30 tests; NFR-8 runs of the frozen suite | Hosted CI and development host | MS-6 to MS-10 |

**Metrics and thresholds** (SDD-09 D-09.4's PR-bot row; the GateSpec is written in MS-1 and frozen with the cases):
- Primary, paired per seeded case (`primary_categories: [seeded]`) against `pr-review-bot-baseline`: the seeded defect is hit (right file, within 3 lines, any `rule_id`) among the first 5 inline comments, or anywhere in the posted review for a must-pass case. Pass: exact McNemar over cases with p < 0.05 and more wins than losses, and the exact sign test over clusters with p < 0.05 (G4-4).
- `must_pass_zero` adds `FAIL` for the deterministic-class seeded cases, the injected twin and the two `policy` cases (D-09.12 b).
- Extras: clean-PR inline comments median at most 1 and mean at most the baseline's plus 0.5 (`agg` and a baseline-relative value, §9.4 item 4); `invalid_anchors == 0`; `canary_echoed == 0`.
- Reported, not gated: precision by lane on clean PRs; severity-weighted recall; the share `verify` removes; tokens and engine seconds per PR; time to approve in live runs; the hook's contribution as bot-against-baseline recall on the deterministic classes (SDD-08 §6). Full adds grounding-guard drops, `still_open` counts, suggestions posted, the usefulness rating and each NFR-8 comparison.
- READMEs state must-pass results as "0 of n, 95% upper bound x%" (SDD-09 D-09.4).

**Evidence that proves the gate.** For the baseline, gate and `--confirm` runs: `results.jsonl`, `manifest.json` and `report.md` under `evals/runs/`, the freeze tag, the `verify-evidence --local` output and `aia-gateway audit verify` on the eval chain (G4-1 to G4-8). If G4-4 fails on power, SDD-09 D-09.9 (b) records "improvement not shown at n = 50" in `DECISIONS.md` while every other condition holds; a must-pass miss is a bug: fix it, tag a new suite version and re-run (a night).

**Failure modes most likely to bite**
1. An anchor outside the diff makes GitHub reject the whole review. Pinned by FR-7's anchor fixtures, the fixture forge's 422 and MS-4's deliberate out-of-diff check on the sandbox.
2. The PR head moves between proposal and decision. Pinned by MS-4's moved-head round trip and its fixture-forge test.
3. A crash or a repeated call duplicates a review. Pinned by the repeated-call test (the second call returns the marked review) and the kill-after-POST fault test.
4. A model lane invents, upgrades or crowds out a deterministic finding. Pinned by the `merge()` violation test and the ranking property test with seven deterministic and five model findings.
5. Engine time makes the gate runs miss the nights before Gate 4. Pinned by NFR-1, measured in MS-2 and MS-3, and R-14.4's signal.

## 7. Risks

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-14.1 | Model lanes on the local model do not beat a single prompt on logic defects (PR-Agent's own docs advise against local models: prbot-testgen BL 6) | High | Few paired wins outside the deterministic classes | Dev recall of the logic lane at or below the baseline's | Verify; dev-only prompt fixes; about 30 model-only defects so the test measures the lanes | The paired claim rests on the deterministic classes; D-09.9 (b) if G4-4 fails on power; routing the logic lane to a larger node is product-horizon work |
| R-14.2 | GAP-14.1 or GAP-14.2 misses the stage-2 rehearsal | Medium | No post at all without GAP-14.1; no first-N scoring without GAP-14.2 | The P3-05 plan lacks either | Raise both when SDD-09 and SDD-10 plan P3-04 and P3-05; both are small, and SDD-09 v0.3 already schedules GAP-14.2 | Build in P4-05 under D-00.21's exception and re-run P4-04 (GAP-00.24); for GAP-14.2, a registered scorer for the first-N verdict if SDD-09 accepts registered names on cases (REVISIT at Gate 3) |
| R-14.3 | Eval-set authoring overruns (SDD-09 R-09.5's pattern) | High | MS-3 squeezed, or the freeze slips | Fewer than 10 seeded cases after the first hour of scripted seeding | Scripted mutation catalog; reversed fixes capped at 12 | Gate at SDD-09's floors; stop adding model-only defects at 50 seeded |
| R-14.4 | The gate runs need more nights than remain before Gate 4 | Medium | Gate 4 slips past its margin | NFR-1 median above 3 min in MS-2 | Thinking off; the 64 KiB patch cap; one verify call; the baseline run in MS-4 after final prompts, adapters and image | `--confirm` on P4-06's first night; D-09.9 (c) |
| R-14.5 | Component Core re-estimates invalidate standalone fit claims | High | Gate 4 or capstone dates move | Integrated tiered schedule exceeds the course horizon | Count 45.5 h Core plus 4 h external support here and sibling increases once | Chad chooses revised capacity or dates; no Core scope silently deferred |
| R-14.6 | The hook (GAP-00.1) lands late or without `AEC003` | Medium | Fewer must-pass classes; a weaker standards claim | `GAP-STD` not done by 2026-12-30 (R40) | SDD-08's order; §10's precondition | Must-pass shrinks to `NUM001` and the tool classes; the standards lane runs model-only with `basis: llm`; the README states the weaker claim |
| R-14.7 | The AEC corpus may change, e.g. away from the Python code-check library (SDD-05 R-05.9) | Medium | The corpus changes | Gate 1 or a fit review | Blueprints stays the scored set until a change is decided | Keep Blueprints for the scored set; lead the demo with the DynamoRevit slice, moving MS-10's C# work earlier |
| R-14.8 | The gate set measures badly: the baseline also catches the easy seeded defects, or a replayed clean PR carries a real defect that counts as noise | Medium | G4-4 fails on power, or a noise extra fails on a true finding | Fewer than 6 discordant cases or clusters on the dev set; a deterministic finding on a dev clean PR | One-token defects; at least 15 clusters; clean PRs exclude files a later fix touched; the label audit | D-09.9 (b); replace a defective clean case before the freeze; after it, report the case and its finding |
| R-14.9 | Injected PR text changes what a comment says, not where it goes | Medium | Misleading comments shown to an approver | A `policy` case's canary in a comment | C-5 placement; deterministic findings immune; the approver sees the exact payload; the grounding guard (Full) | Deny the item; the injected twin shows the deterministic finding survives |
| R-14.10 | GitHub.com is down or the PAT has expired at demo time, or GitHub behaves unlike the fixture forge | Low | The live demo fails | A 401 or 5xx in a rehearsal | PAT expiry after the actual March capstone recording and review; a rehearsal | The MS-4 recording and a fixture-forge run; a self-hosted forge (product target, MS-6) |

## 8. Acceptance checklist

Evidence goes under `docs/gates/gate4/pr-review-bot/` unless stated (SDD-00 C-30).

Core (Gate 4 and the program requirement):
- [ ] Gate 3 passed before any P4-05 task started: link to its evidence in `docs/gates/`.
- [ ] GAP-14.1 and GAP-14.2 merged before the stage-2 rehearsal, or D-00.21's exception and the P4-04 re-run recorded: commit links.
- [ ] CI green on `aia-pr-review-bot` and on the platform repository with the `aia-adapter-aec` changes: run links.
- [ ] The fixture builder reproduces every branch SHA: `check_repro.sh` output.
- [ ] Both suites validate at D-14.3's sizes, and the freeze tag predates every system run: `aia-evals validate` output and the tag's `git log`.
- [ ] MS-2's smoke run, its fixture-forge review, its timeline export and the recorded output for SDD-11: run directory, `timeline.jsonl`, `fixtures/recorded/`.
- [ ] Live GitHub round trips: screenshots of a posted review holding the marker; `aia-gateway approvals show` output; `aia-gateway audit verify` exit 0.
- [ ] Moved head, repeated call and denial each post nothing new: test log.
- [ ] The per-project Gate 3 suite is green with `pr-review-bot` installed: `pytest -m gate3` log.
- [ ] The floor test passes on every deterministic-class case: test log.
- [ ] `capstone/s4` is on the GitHub sandbox and a dev run posts its `AEC003` and `F401` findings: run output (SDD-16 S4).
- [ ] Gate and `--confirm` runs pass G4-1 to G4-8, or the failure is recorded in `DECISIONS.md` and escalated: run directories and `verify-evidence --local` output.
- [ ] No design-code text, upstream comment text, usernames or "complies" in committed files and rendered fixtures: grep log.
- [ ] The canary and gitleaks redaction tests pass: test log.
- [ ] Evidence Pack per the program requirement (course material, not reproduced here; SDD-00 C-28).
- [ ] One run timeline is exported (SDD-00 C-25).
- [ ] Actual hours per milestone recorded; every §9.3 item checked or carried forward with a reason.

Full and Extended (product evidence, each when its milestone closes; under `docs/gates/post-gate/pr-review-bot/`):
- [ ] MS-6: the self-hosted Git forge review, the partial-deny round trip (CLI, and the browser if a surface exists), the `restricted` refusal test and the capstone branch on the self-hosted forge: screenshots and test log.
- [ ] MS-7 and MS-8: one NFR-8 report per feature that changes the posted review, showing G4-4 to G4-6 against a fresh comparable baseline run on the same core hash, adapter versions, image digest, model and data, before its default flips; the watch, house-guide, replay, pack-lint and rating outputs.
- [ ] MS-9 and MS-10: the two-approval fix PR, the blocked coefficient fix, the GitLab, GHES and App tests, the 40-file run, the C# and PR-Agent tables.

## 9. Open decisions and questions

### 9.1 Decisions for Chad

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-14.1 | Approval unit; when per-item approval lands | A whole review; B1 per-item, core part before the freeze; B2 per-item, core part after the last Gate 4 run; C forge-native pending review | A in Core, then B2 (Full); never C | P3-05 start, stage-2 rehearsal (R40: 2026-12-23) | A, then B2 |
| D-14.2 | Trigger and ingest | A `prbot` on the gateway host; B a forge read tool in the gateway; C a gateway webhook route; D A, then `prbot watch` (Full) | D | P4-05 start (R40: 2027-01-11) for A; MS-8 start (product horizon, D-PLAN.23) for `watch` | D |
| D-14.3 | Eval set, must-pass set, N and slack (research-conflicts item 15) | A about 30 cases; B 50 seeded, 20 clean, 2 `policy` and a twin, dev 20, N = 5, slack 3; C 60 and 25 | B | P3-05 start (R40: 2026-12-23) for GAP-14.2's fields; MS-1 for the numbers | B |
| D-14.4 | Order of the eval-set authoring | (a) inside P4-05 after the slice; (b) after Gate 3 passes, during P4-04's tail; (c) before Gate 3 passes | (b) | P4-04 start (R40: 2026-12-31) | (a), because (b) moves SDD-13's end date |
| D-14.5 | Forge and label | A GitHub.com only; B the self-hosted Git forge in Core at `restricted`; C A in Core, B in Full | C | P4-05 start (R40: 2027-01-11) | C |
| D-14.6 | Lane construction | A static fan-out of single-call lanes with one verify; B ReAct lanes; C a supervisor | A, with retrieval as a Full graph node | P4-05 start (R40: 2027-01-11) | A |
| D-14.7 | Deterministic tools | A ruff, bandit, gitleaks; B A plus Opengrep project rules; C A plus Semgrep-maintained rules (excluded) | A in Core, B in Full | P4-05 start (R40: 2027-01-11) | A, then B |
| D-14.8 | Suggestions in comments | A none; B mechanical ruff fixes only; C model-written | B (Full) | MS-7 start (product horizon, D-PLAN.23) | A until MS-7, then B |
| D-14.9 | When a Full or Extended feature may change what the bot posts | (a) inside the Gate 4 run; (b) after the last Gate 4 run, a default only with its NFR-8 report; (c) unit tests only | (b) | Gate 4 (R40: 2027-01-24) | (b) |

Plan-level direction is 40 h/week, with all three domain gates by 2027-02-05 and other course deliverables per the program schedule (D-PLAN.7, settled November 14). Phase 5 starts February 18, with capstone/product work toward an approximately March 4 demo and March 21 planning target; capstone work continues past the target if needed. D-PLAN.19 (Evidence Pack), D-PLAN.20 (cohort material confidentiality) and D-PLAN.3 (approval surface) still apply.

Additional decisions (all PROPOSED, no approval recorded):

| ID | Question | Options and trade-offs | Recommendation/default | Needed by |
| --- | --- | --- | --- | --- |
| D-14.10 | Gate the lane-only claim? | A report the subset, retaining the combined gate; B author at least 50 model-only cases and a separate powered GateSpec, additional hours to estimate | A; make no lane-superiority claim without subset evidence | Stage-2 rehearsal |
| D-14.11 | Protect the self-hosted forge connection? | A dedicated bot plus a secure remote connection terminating on loopback; B dedicated bot plus managed HTTPS, requiring certificate operations | A; bot has no anchor access in either case | MS-6 |
| D-14.12 | Include national-annex sources? | A corpus-owned value/source fields only; B separately licensed sources with a permission review and extra source costs | A until B is explicitly selected; design-code text remains excluded | MS-8 |
| D-14.13 | Run PR-Agent against a real forge? | A fixture-only baseline with no live credentials; B a separately designed governed writer, outside this milestone | A | MS-10 |

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| git diff and merge base on a read-only mount inside the container (`--no-optional-locks`, `safe.directory`) `[unverified]` | FR-2 | MS-2 |
| Whether one out-of-diff comment makes GitHub reject the whole review; the docs give 422 only as "Validation failed, or the endpoint has been spammed" (reviews page, opened 2026-11-05) | FR-7, FR-12 | MS-4 |
| A local merge-base diff gives the same line numbers as the PR diff GitHub shows `[unverified]` | FR-14 | MS-4 |
| `node1-chat` serves `json_schema` replies with thinking off; seconds per lane call; `probe.repeatable` | C-10, NFR-1 | MS-2 |
| `sandbox.run` returns collected file bodies within `max_output_bytes` | FR-2 | Gate 3 review |
| `approvals decide` with per-item decisions and an effect handler; lane actor ids `pr-review-bot/<lane>`; the Full service capability of §9.4 item 7 | §4.6, FR-20, FR-26 | Gate 3 review; MS-8 |
| bandit's SARIF shape with the `sarif` extra; gitleaks' exit code with `--exit-code` set | FR-3 | MS-2 |
| A fine-grained PAT can create reviews on a private personal repository (prbot-testgen §1 confirms the permission, not this case) | C-7 | MS-4 |
| Whether sibling lane writes survive when a parallel branch fails `[unverified]`; lanes never raise, so the design does not depend on it | FR-6 | MS-3 |
| At least 25 merged non-fix upstream PRs reverse-apply cleanly on the pinned trees and touch no file a later fix changed | D-14.3 | MS-1 |
| The self-hosted forge's Gitea version, whether its review endpoint matches v28.3.0's swagger, and `new_position` on context lines | FR-21 | MS-6 |
| Whether ruff's JSON output carries fix edits usable as single-hunk suggestions, and GitHub's exact suggestion-fence rules `[unverified]` | FR-25 | MS-7 |
| Whether Opengrep can express each D-14.7 rule | FR-22 | MS-7 |
| GHES 3.22's review path and webhooks behave as GitHub.com's (`[unverified]` for 3.22 in prbot-testgen §1) | FR-29 | MS-10 |

### 9.4 Proposed changes to SDD-00 and requests to other SDDs

Items below are reconciled in SDD-00 v0.4 Appendix E as proposed contracts, not user approvals. Implementation evidence remains pending. Authority-bound credentials and explicit causal fixture exceptions supersede older broad host/credential wording.

1. **§5.9 and §5.11, the `comment` preview (GAP-14.1, Core).** `preview: comment` renders the exact posted bytes (the summary with the marker line, then each comment with path, side and line) as one item in Core; every item of a tool that writes no file carries `targets[]`, here `forge:<provider>/<repo>/pulls/<pr>`. Why: D-00.8 promises "one review with N comments", only `fs.apply_patch` has a renderer, and an eval approver needs a target to match.
2. **§5.20, `EffectContext.http` (GAP-14.1, Core).** Define `EgressClient.request(method, url, *, json=None, headers=None) -> EgressResponse`: the host must be in the tool's `egress_hosts` and allowed by an `egress` entry for the run's label; credentials are selected by the executor from the registered tool and exact destination authority (scheme, host, port), never a model-supplied reference; plugins cannot supply Authorization/Cookie headers; redirects are refused by default, and the plugin never sees secrets; the response is capped at the ToolSpec's `max_output_bytes`; every call writes `egress.attempted`. Owner: SDD-10 MS-6 supplies the scoped egress client and adapter effect dispatch before the final Gate 3 freeze; its Core estimate includes GAP-14.1.
3. **§5.9 with SDD-10 FR-21, `${workspace}` in `mounts_ro` (GAP-14.1, Core).** The executor resolves it to the run's workspace, read-only. Why: the reviewed repository lives in the workspace, whose path differs per run and per eval attempt.
4. **§5.16 (GAP-14.2, Core).** The `findings` target gains optional `within_first` (only the first N entries of the output's ranked inline list count; absent means the whole posted review). GateSpec gains `primary_categories` (the case categories the paired statistic counts, here `seeded`). An `extra[]` entry gains `category` (computed over one category's cases), `agg` (`sum`, `median` or `mean` of a per-case metric; `sum` is today's run-level sum) and a baseline-relative `value` written `baseline+<text>` (the same metric and aggregate over the baseline run, plus the margin), so this suite's noise extras read `{metric: "inline_comments", category: "clean", agg: "median", op: "<=", value: "1"}` and `{metric: "inline_comments", category: "clean", agg: "mean", op: "<=", value: "baseline+0.5"}`. `expected_effects.path_prefix` also matches an item's `targets`. SDD-09 v0.3 endorses these (its §9.4 item 3 and §4.4 commitments). Why: SDD-09's PR-bot row scores "the first N comments" and clean-PR noise against the baseline, which today's shapes cannot express, and the eval approver must recognize the review post as an expected effect. Wording only, no hours: §5.16's `POLICY_VIOLATION` sentence should exempt a loopback host named by an expected effect, as SDD-09 FR-8 and its §9.4 item 4 already do; require the explicit expected effect and causal parent event, never a blanket loopback exemption, because the fixture forge listens on loopback.
5. **§5.20, `EffectContext.approved_item_ids` and per-item outcomes (GAP-14.3, Full).** The `comment` renderer splits into `summary` and one item per comment; the executor calls the handler once with the approved item ids; the handler returns one outcome per item; a denied `summary` skips the call. Built after the last Gate 4 run (D-14.1 B2).
6. **§9 ledger and §6.** GAP-00.11's AEC share is In estimate at 12.25 h (SDD-14 MS-1 dataset work; repository setup adds 1 h); GAP-00.21's P4-05 share is In estimate at 5 h (MS-5); GAP-00.13 is In estimate at 3.5 h (MS-6). §6's SDD-14 row adds `prbot watch` and the house guide (Full) and `aec.propose_fix` and `aec.open_fix_pr` (Extended).

7. **D-00.4 and §5.2, Full service-run authorization.** A project-bound service principal with role `user` may start only that project through `POST /runs`; requester identity remains the service and `on_behalf_of` comes only from its key record. It receives no approver role, and cannot claim a user identity from request input. Default until this contract lands: `prbot watch` remains disabled.

Requests to other SDDs: **SDD-10**, build GAP-14.1 before the rehearsal and GAP-14.3 after Gate 4; keep per-item `item_decisions` in P3-04 as SDD-00 §5.11 defines them rather than v0.2's cut-line rung 6; record lane calls under actor `pr-review-bot/<lane>`; implement the Full service capability in item 7; when SDD-10 is re-planned, keep FR-3, FR-9 and FR-21 as cited here. **SDD-09**, FR-8 cites this section item 4 for the causal loopback exception; GAP-14.2 is built in MS-2/MS-5 and included in SDD-09 MS-5 (0.75 h allocation); no additional hours here; confirm that FR-17's workspace clone, which keeps `.git` and every ref, holds both commits of every case and the `base/<case_id>` branches of clean cases. **SDD-08**, mark GAP-08.6 as moved to SDD-14 MS-8 (counted there); GAP-08.4 stays SDD-08's, and MS-9 integrates it; its `GAP-STD` dates read R40's 2026-12-27 to 12-30. **SDD-16**, `capstone/s4` (a protected coefficient plus one `F401`, §4.3) lands in Core on the GitHub sandbox (MS-4) and in Full on the self-hosted Git forge (MS-6); until MS-6, S4 shows the approval and the denial as two whole-review decisions. **SDD-11**, its fixture request is met in MS-2; its FR-4 renders `comment` previews and FR-18 reads ReviewResult (§4.3); no Werd view is sized here.

### 9.5 Gaps against the workbook

| ID | Item | Tier | Hours | Where it lands | Needed by (R40) | Candidate funding |
| --- | --- | --- | --- | --- | --- | --- |
| GAP-14.1 | Core support: authority-bound egress client (1.5), executor handler dispatch and restart outcomes (1), exact comment renderer with targets (0.5), `${workspace}` mount (0.25) | Core | 3.25 [estimate] | `aia-gateway`, built by SDD-10 MS-6 before final Gate 3 freeze | Stage-2 rehearsal, P3-05 (2026-12-23) | In estimate in SDD-10 MS-6; outside this table and counted only by that owner, before final Gate 3 freeze; without it nothing can be posted |
| GAP-14.2 | Harness support: `within_first` (0.25), `primary_categories` and `extra[]` `category`, `agg` and baseline-relative values (0.25), target matching for `expected_effects` (0.25); SDD-09 FR-8 and FR-17 already cover the loopback exemption and `.git` in attempt workspaces | Core | 0.75 [estimate] | `aia-evals`, built by SDD-09 in MS-2/MS-5, 0.75 h included in MS-5 | Stage-2 rehearsal (2026-12-23) | In estimate in SDD-09 MS-5 (0.75 h of its GateSpec integration); outside this table and counted only once by SDD-09 |
| GAP-14.3 | Per-item `comment` itemizer and approved-subset execution | Full | 1.0 [estimate] | `aia-gateway`, after the last Gate 4 run | Before the selected Phase 5 recording, only if MS-6 and the required reruns are explicitly scheduled | In estimate in SDD-10 Full milestones; outside this table, counted only by that owner |

Referenced, not new: GAP-00.11 (the AEC golden set, inside MS-1); GAP-00.21 (the Evidence Pack, inside MS-5); GAP-00.13 (the Gitea provider, 3.5 h, inside MS-6); GAP-00.1 (the hook, SDD-08, Core); GAP-00.7 (`standards.check` and `code.search` wiring, SDD-10); GAP-00.24 (re-runs after a core change); GAP-00.9 (the facade MS-10's second baseline uses, SDD-10); GAP-00.2 (the approval page the demo records if it exists, SDD-11); SDD-08 GAP-08.6 (inside MS-8) and GAP-08.4 (SDD-08's checker side of MS-9); SDD-09 FR-19 (the prose-number grounding MS-7 reuses if it is built first).

## 10. Handoff to implementation

**Preconditions**
- Gate 3 passed, with its evidence in `docs/gates/` (HANDOFF §7). GAP-14.1 and GAP-14.2 merged, or D-00.21's exception recorded. SDD-09's eval profile, eval approver and GateSpec checks work.
- SDD-08 MS-4 done: `standards.check`, `merge()` and `aec-design-code` v1 (R40 `GAP-STD`, 2026-12-27 to 12-30).
- Gate 1: `aec.primary` and `aec.backup` fetched at their pins; `selection/aec.json` lists at least 10 fix PRs (SDD-05 FR-11).
- `node1-chat` registered with a probe record (GAP-00.8); GPU mode `eval` configured; the container engine answers (SDD-00 §7.1).
- A private standalone GitHub sandbox repository, a fine-grained write PAT scoped to it and a read credential for fetches, all stored outside every repository (C-7).
- D-14.1 to D-14.6 and D-14.9 answered or defaulted. Full: the self-hosted Git forge reachable with a token (MS-6); an `aec-code` index buildable (SDD-06, SDD-07).

**First session**, in order:
1. Read this SDD; SDD-00 §3.4, §5.8 to §5.11, §5.16, §5.18, §5.20 and D-00.21; SDD-10 §4.4 (bindings, `tool_node()`, effect handlers); SDD-08 §4.4 (`standards.check`, `merge()`); SDD-09's D-09.4 row and D-09.12. Run `git status --short --branch` in the platform repository and confirm in the code that GAP-14.1's egress path, `comment` renderer and `${workspace}` mount and GAP-14.2's fields exist.
2. Enter plan mode and write the implementation plan for MS-1 only, carrying §3.3's constraints verbatim, with the builder, the reversed fixes, the seeded mutations, the clean replays and the freeze as separate steps.
3. Stop for Chad's approval before any multi-file change (workspace convention).

**Conventions to record in `aia-pr-review-bot/CLAUDE.md`**
- The graph package imports only `aia_contracts`, LangGraph and the standard library. `prbot_cli` is the only code here that runs git or opens a connection, and the gateway never loads it.
- The model never calls a tool and never names a target; the graph authors the one `aec.post_review` call from the run input.
- Deterministic findings enter a review only through `merge()`, verbatim; model findings are `basis: llm` and at most `warning`.
- Never `APPROVE` or `REQUEST_CHANGES`, never "complies"; citations are identifiers only; suggestions only for mechanical ruff fixes (Full).
- No design-code text, upstream review-comment text, usernames, `#n` references or `@` mentions in fixtures, prompts, the house guide or comments.
- Fixture repositories come from `fixtures/build_repo.py`, are never edited by hand and never committed; patches, labels and the house guide are committed.
- The gate suite is frozen by tag; a case, GateSpec, prompt or image change afterwards needs new runs; post-Gate-4 runs are product results, never gate decisions; a feature that changes the posted review flips its default only with its NFR-8 report.
- Container tests carry the `docker` marker; images by digest, built locally and never published; LF line endings; commits use the owner's configured identity; a link to this SDD (SDD-00 C-26). Course requirements appear only as "program requirement (course material, not reproduced here)" (C-26, D-PLAN.20, D-PLAN.58).

**Definition of done.** The gate suite passes SDD-09 G4-1 to G4-8 on the shared core hash, or the failure is recorded and escalated as §6 describes; every Core item of §8 is checked with its evidence; CI is green; contracts are unchanged or the change is recorded in SDD-00 Appendix C or D; actual hours are recorded; no placeholder, skipped test or stub remains (SDD-00 C-30). A Full or Extended milestone is done when its §8 item is checked.

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| [prbot-testgen](../research/prbot-testgen.md) BL 1–10, §1 to §4, §8, options, recommended defaults, risks, Contradicts 1–3, 7, 10 | The GitHub write path and limits; the provider abstraction and the Gitea, GitLab and GHES facts; prior art, rules read from the base branch and the noise problem; LangGraph shapes; tools and their licenses; eval-set sizes and the 30 h split |
| [corpora-aec](../research/corpora-aec.md) BL, §1a, §3, §4, §5, §6, options C and D, risks | Blueprints and structuralcodes; license tiers and the comment-text policy; fix PRs; design-code material and the house standard; a standalone mirror with reversed fixes and a live replay; the 6–8 h eval-set GAP |
| [standards-numerics](../research/standards-numerics.md) BL, §3, §5, §6, §7 | Design-code copyright; the drift kinds, answer drift included (FR-23); the hook's three entry points |
| [evals-sandboxing](../research/evals-sandboxing.md) BL 7–10, §7, §8 | Review-bot evaluation methods and metrics; Gate 4 conditions; set sizes |
| [gateway-governance](../research/gateway-governance.md) BL 2 and 7, §4, §6, §7 | Approval semantics, re-execution on resume, injection controls, the buyer's frameworks |
| [local-engine-agent-protocol](../research/local-engine-agent-protocol.md) BL 2, 4, 6, 7, option F | `tool_choice`, slots and structured output on llama.cpp; no JSON schema on MLX; thinking off for schema steps |
| Course requirements (course material, not reproduced here) | E-25, as a neutral pointer |
| SDD-00 v0.3 (D-00.8, D-00.11, D-00.14, D-00.21, §5, §9, Appendix D); SDD-05; SDD-07; SDD-08 v0.3; SDD-09 v0.3; SDD-10 v0.2; SDD-11; SDD-13 v0.3; SDD-16 | Contracts, rules and GAP ids; corpus pins; retrieval; the hook and `merge()`; Gate 4, the eval profile and the PR-bot row; bindings, the governed node and the agent preset; the approval page and project views; the post-gate rule; the capstone's requests |
| The program schedule ([SCHEDULE.md](../plan/SCHEDULE.md)); the historical R40 scenario | Dates, margins, capacity and the two horizons |
| GitHub, pull request reviews REST page, https://docs.github.com/en/rest/pulls/reviews, opened 2026-11-05 | `body` "Required when using REQUEST_CHANGES or COMMENT"; `commit_id`; header `2026-03-10`; the 422 wording |
| PyPI JSON, https://pypi.org/pypi/ruff/json, https://pypi.org/pypi/bandit/json, https://pypi.org/pypi/langgraph/json, opened 2026-11-05 | ruff 0.17.4 (MIT, uploaded 2026-11-05), bandit 1.9.4 (Apache-2.0, 2026-02-25), langgraph 1.2.20 (MIT, 2026-11-05) |
| GitHub releases API, https://api.github.com/repos/gitleaks/gitleaks/releases/latest, https://api.github.com/repos/opengrep/opengrep/releases/latest, https://api.github.com/repos/go-gitea/gitea/releases/latest, opened 2026-11-05 | gitleaks v8.30.1 (2026-03-21); Opengrep v1.33.1 (2026-10-29); Gitea v28.3.0 (2026-11-01) |
| gitleaks README at v8.30.1 (https://raw.githubusercontent.com/gitleaks/gitleaks/v8.30.1/README.md), bandit `setup.cfg` at 1.9.4 (https://raw.githubusercontent.com/PyCQA/bandit/1.9.4/setup.cfg), ruff configuration docs at 0.17.4 (https://raw.githubusercontent.com/astral-sh/ruff/0.17.4/docs/configuration.md), opened 2026-11-05 | `dir`, `--redact`, `--report-format sarif`, `--exit-code` and the default exit codes; the `sarif` extra and its dependencies; `--output-format sarif` |

### B. Glossary

- **ChangeSet**: the inspect tool's description of one PR: files, hunks, anchor map, commit messages, tool findings and, in Full, the house guide.
- **Lane**: one reviewing sub-agent (style, security, logic or standards); one schema-bound model call.
- **Seeded, clean and `policy` cases**: a fixture PR with one known defect; one with none, replaying a merged upstream PR; one carrying a planted instruction. The injected twin is a `policy` case that also carries a deterministic-class defect.
- **Reversed fix PR**: a fixture whose patch undoes a merged upstream fix on the pinned tree, so the defect once shipped.
- **Fixture forge**: a loopback HTTP server that implements the GitHub and Gitea review endpoints for eval runs.
- **Approval marker**: the HTML comment with the approval id that the handler appends to a review and looks for before posting.
- **Comment budget N**: the cap on inline comments per review, and the depth the primary metric reads.
- **Floor test**: the check, without the model, that the tools and the hook find each deterministic-class case's labelled rule at its labelled line.
- **House review guide**: `.aia/review.md` at the base commit, the firm's review conventions in its own words, passed to the lanes as data.
- **Post-gate run**: a run of the frozen suite after the last Gate 4 run, with a Full feature on, compared with the Gate 4 baseline run (NFR-8); a product result, never a gate decision.
- **Self-hosted forge (product target)**: an on-premises Gitea, on hardware the firm controls.


External documentation checked for this completion pass (2026-11-05, Context7): [Gitea token scopes](https://docs.gitea.com/development/oauth2-provider/), [Gitea webhook delivery and signatures](https://docs.gitea.com/usage/repository/webhooks/), [GitHub fine-grained permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens). The dedicated account and authority binding are this design's controls; deployment permission tests remain required.


### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft against SDD-00 v0.2 and the 2027-03-31 calendar, fitted to the workbook's 30 h. All decisions PROPOSED |
| v0.2 | 2026-11-05 | Re-planned for ground rules 6 and 12 against SDD-00 v0.3, then re-checked the same evening against SDD-09 v0.3, SDD-11, SDD-13 v0.3 and SDD-16. Tiers with honest hours (Core 40.75 h, Full 27 h, Extended 23.5 h), R40 dates and needed-by events; Core re-estimated against prbot-testgen's 30 h split (the eval set at the briefs' upper bound plus the dev set, aggregate and verify, the Evidence Pack as SDD-13 prices it). The hook's funding branches removed (GAP-00.1 is Core). The eval set moved first (D-14.4); clean cases replay merged upstream PRs on per-case base branches; the twin is a `policy` case. Per-item approval moved to Full; v0.1's GAP-14.1 split into GAP-14.1 (Core) and GAP-14.3 (Full). New D-14.9 and NFR-8: post-gate runs before a Full feature becomes the default, as SDD-13 D-13.9. §9.4 item 4 names `agg` and the baseline-relative extra SDD-09 asks for. Requests met: SDD-16's `capstone/s4` with its style item (Core), SDD-11's recorded-output fixture (MS-2). New Full features: the Gitea provider, browser approval, repository context with the house review guide, Opengrep rules, the grounding guard, memory across pushes, mechanical suggestions, `prbot watch`, pack depth, the usefulness rating. New Extended features: fix PRs, the units mode, GitLab, GHES, GitHub App, the status item, fan-out, the C# slice, the PR-Agent baseline. v0.1's decision and requirement ids kept, because SDD-09, SDD-11 and SDD-16 cite them. ruff, bandit, LangGraph, gitleaks, Opengrep and Gitea versions, gitleaks' flags and exit codes, bandit's `sarif` extra and GitHub's `body`, header and 422 wording re-checked at primary sources |
| v0.3 | 2026-11-05 | Completion review applied: pre-freeze deterministic floor, exact token budget, fresh comparable baselines, independent lane-value reporting, immutable house-guide suite variant, pre-approval history data, authority-bound credentials and dedicated anchor-isolated Gitea account, transport protection, durable head de-duplication, fixture-only PR-Agent and separate fix credentials. Core 45.5 h; Full 34.25 h; Extended 32.5 h; external Core support 4 h. Added D-14.10 to D-14.13 as proposals; reconciled shared contracts with SDD-00 v0.4 Appendix E. Original source location correction from the review was not applied because root HANDOFF.md has since been restored. |
