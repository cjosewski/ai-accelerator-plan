# SDD-10 — Governance gateway

**Document home:** this planning repository; this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.3 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P3-04** Governance gateway skeleton: LangGraph, audit log, HITL gates, routing policy — 30 h reference, Must, Phase 3, target 2026-12-26 to 2026-12-30. Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | Gate 3 (M3), 2027-01-12 target: real approval/audit, checker and eval/sandbox integration; final seven-package freeze before any domain work. Gate 4 target is 2027-02-05. |
| Repo | The platform monorepo, package `aia-gateway` (import `aia_gateway`) (PROPOSED, SDD-00 D-00.1). Repository name OPEN – Chad (SDD-00 D-00.18, D-PLAN.13): the platform repository (default) or `aia-governance-gateway` (the HANDOFF §6 suggestion). Paths below are relative to that repository |
| Depends on | Workbook: P2-04 (the gateway uses the chunker only through P2-05's `code.search`, GAP-00.7). In practice: P1-05 (platform repository, GAP-00.3); P2-05 (stage-1 contracts and hash vectors, SDD-00 D-00.10; reference R40 ends 2026-12-08); P1-02 (a keyed local endpoint served by the separate Herd project; not a workbook dependency, SDD-00 §11.1); GAP-00.5 (the host networking path); GAP-00.8 (endpoint probe) |
| Consumed by | SDD-11 (run, approvals and audit API; the page's code home); SDD-13, SDD-14, SDD-15 (`GraphContext`, the governed tool node, bindings, `gate3-demo` as template, the Gate 3 suite re-run per project; SDD-15 also `sandbox.run`, GAP-10.4); SDD-09 (eval profile, eval approver and request overrides, built in P3-05 inside `aia-gateway`); SDD-08 (the pre-approval seam; `standards.check` registration); SDD-07 (`code.search` wiring); SDD-16 (capstone overrides); Herd, the separate Herd project (endpoint key; no admin-plane calls in v1) |
| Evidence | [gateway-governance](../research/gateway-governance.md), [local-engine-agent-protocol](../research/local-engine-agent-protocol.md), [clients-auth](../research/clients-auth.md), [models-fleet-rental](../research/models-fleet-rental.md), [retrieval-stack](../research/retrieval-stack.md), [standards-numerics](../research/standards-numerics.md), [evals-sandboxing](../research/evals-sandboxing.md); [SDD-00](SDD-00-system-architecture.md) v0.4; Herd's documented interface (separate Herd project); primary sources in Appendix A |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course work follows the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P3-04**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

P3-04 builds the one gateway that hosts project graphs, approves side effects and records model routing. Core proves Gate 3 with a hash-bound approval loop, an anchored audit chain, a CLI approver and a live local model. It also delivers the read tools, sandbox binding and evidence timeline needed by the domain projects. Full adds IDE and MCP access, enterprise identity, policy tooling and controlled off-box calls. Extended isolates the executor and tests alternate storage. Cost: **Core 64 h, Full 49 h, Extended 44 h**, against a 30 h workbook reference; §5 names every included architecture share. The main risk is schedule capacity before the freeze, followed by unmeasured local tool calling. No tier or decision here is an implementation claim.

**Decisions Chad needs to make** (PROPOSED; dates are reference R40 events)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-10.3 | What proves Gate 3? | Deterministic suite plus a recorded run on a local endpoint that passed C1 | First probe after P1-02, 2026-11-10 |
| D-10.7 | If every local endpoint fails native tool calling? | Prompt-parsed action transport with C1-P and the same governance | P2-05 start, 2026-12-05 |
| D-10.9 | If disk encryption is absent? | Enable it; otherwise use only `internal` synthetic fixtures for the live run | Gate 3 review, before the 2027-01-12 target |
| D-10.10 | Must Gate 3 await stage-2 freeze? | Record Gate 3 independently; freeze before any domain agent | P3-05 start, 2026-12-23 |
| D-10.11 | Order of Full capability? | Policy and identity controls before MCP; off-box routing only after its secret scan | After final Gate 4 confirmation, 2027-01-24 reference |
| D-10.12 | When to isolate plugins? | Executor split before accepting any third-party plugin | First external plugin, product horizon |

D-10.1, D-10.2 and D-10.8 are retired budget-only choices; their IDs stay reserved. D-10.4 to D-10.6 remain proposed implementation choices with their detailed trade-offs below.

## 2. Goals

### 2.1 Goals
- **G-1** Every tool call with an effect other than `read`, from any installed project, executes only after a recorded decision by an identified approver, only once, and only with the exact arguments the approver was shown.
- **G-2** Every governed step leaves an append-only, hash-chained audit record that `aia-gateway audit verify` checks offline.
- **G-3** Every model call is routed inside the gateway by policy; `restricted` work never leaves `local` endpoints, and a down local node produces an audited refusal, never a retry elsewhere.
- **G-4** Phase 4 starts from a working example (`gate3-demo` and its `demo` adapter), defined binding rules and a frozen `GraphContext` port, so no domain project builds governance plumbing.
- **G-5** Gate 3 is decided on named evidence (§8), not on the date.

### 2.2 Scope boundaries and ownership

| Capability | Tier and owner |
| --- | --- |
| Browser sessions, approval page, Werd, run-event `line`, export pagination and browser testing profile | Full, SDD-11; code in `aia-gateway`, hours only in SDD-11. Core CLI remains sufficient for Gate 3 |
| SSE and model deltas | Extended, SDD-11 FR-20/FR-21; shared framing in SDD-00 §5.10 |
| OpenAI-compatible and MCP facades; OIDC; policy tools; purge; approver scopes; egress scanning | Full, FR-22 to FR-28 here |
| PostgreSQL, executor separation, joint verifier, stored-body redaction and finer labels | Extended, FR-29 to FR-33 here |
| Standards detectors | SDD-08; Core here builds the `PreApprovalCheck` seam and its fail-closed behavior |
| Retrieval/indexing | SDD-07; Core here registers and governs `code.search` |
| Sandbox launcher/images and eval-profile behavior | SDD-09/SDD-15; Core here owns only the `sandbox.run` binding. SDD-09 owns its eval-profile integration changes in gateway code |
| Gitea review provider | Full, SDD-14; gateway supplies the existing approved egress boundary and does not price the provider again |
| Browser enrollment presentation | SDD-11; issuer, redemption and scoped authorization are FR-25 here |
| Herd administration and model process lifecycle | The separate Herd project; the gateway registers endpoints without controlling Herd's admin plane |
| Hosted telemetry, automatic cloud failover and arbitrary uploaded plugins | Not planned; local exports and explicitly allowed plugins/endpoints remain the design |

### 2.3 Failure conditions
P3-04 fails, even if it runs, when any of these holds:
- A write-class `tool.executed` has no earlier `approval.decided` that approved the same `args_sha256` (the verifier reports it).
- A requester, a non-approver or a service key on the default instance can record a decision; a decision takes effect for arguments other than those displayed; or the terminal draws text other than the stored preview.
- A denied, expired or cancelled request leaves any byte changed in the workspace.
- A tool executes twice after a crash and resume, or a decided approval never reaches an outcome.
- A `restricted` request reaches a non-local endpoint, or a refused route is retried on another endpoint.
- A governed step has no audit event, the chain still verifies after an edit, or two writer processes fork the chain.
- Graph or adapter code can obtain the checkpointer, the audit store, a model URL or a write credential.
- A prompt or trace leaves the box through an inherited tracing setting.
- Gate 3 is declared without the live run of D-10.3, or with a live run on an endpoint whose probe failed C1 (C1-P if D-10.7 (a) is taken).
- A README or demo claim exceeds SDD-00 C-29 ("tamper-evident", "governed", separation of duties).

## 3. Requirements

### 3.1 Functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | `aia-gateway serve` loads only the adapters and projects `gateway.yaml` lists, through `aia_contracts.registry`; binds their tools under FR-21; refuses a project whose `tools_required` are missing; writes `adapter.registered` | An installed but unlisted project is not loaded; a missing tool stops startup with the tool's name; the event carries the registration and prompt hashes | Core | SDD-00 D-00.3, D-00.11, §5.18 |
| FR-2 | A graph factory receives only `GraphContext` (§5.20) and returns an uncompiled graph; the host compiles it with its checkpointer and passes `durability="sync"` on every `astream` and `ainvoke`, at start and on resume; a graph that adds the tool node keeps `messages` with the GovernedState reducer (§4.4) | Import contract: plugins import only `aia_contracts` and LangGraph; a test asserts the context exposes `models`, `tools`, `tool_node` and `emit` only; `test_every_invocation_is_sync` spies on the compiled graph's calls; a graph whose `messages` channel uses another reducer is refused at load | Core | D-00.3, C-1; gateway-governance §1; LangGraph checkpointers page |
| FR-3 | Every tool call with an effect other than `read` passes `propose`, `await_approval` and `execute` as three nodes (§3.4). Every tool call, model- or graph-authored, carries a gateway-minted `call_<ulid>` id assigned before the reply is checkpointed; the engine's id stays in the payload store. `propose` writes `tool.proposed`, `policy.evaluated`, `check.attached` and `approval.requested` in the transaction that inserts the request. A further non-read call in the same turn gets `tool.proposed` then `tool.denied` (reason `one_write_per_turn`). Per-run limits (§5.3 `limits`) are enforced | T-G3-1 and T-G3-8 (§6): a kill inside `propose` leaves one `model.called` per turn and one `approval.requested` per tool call; no outcome event lacks its intent; each limit has a failing test ending in `limit.exceeded` | Core | §3.4, §5.11, C-2, C-12, C-23 |
| FR-4 | Classification follows D-00.8 and D-00.9: `read` allow, `write` ask, `execute` only in a container, `network` deny or ask, `spend` ask, unclassified is `write`, deny before ask before allow, the six invariants in code | Table-driven test over effect × policy; an invariant decision carries `rule_id: invariant:<name>` | Core | D-00.8, D-00.9 |
| FR-5 | `fs.apply_patch` (§5.9) checks `base_sha256`; an item with `base_sha256: null` creates the file and is refused when the path exists (SDD-00 CR-82); confines symlink-resolved paths to the project's workspace (SDD-00 CR-74); refuses `protected_paths`, `read_deny`, mode changes, renames, copies, deletes, symlinks and binary hunks [choice]; itemizes one item per file; marks bidirectional-control and zero-width characters and refuses them in code; refuses added lines that carry ESC or any other C0 control except `\t` and a line-final `\r`, and lists them in `preview.flags`; applies through the executor of §4.3 | One passing and one failing fixture per rule, including `test_ansi_in_patch_refused`, `test_crlf_patch_accepted` and a create pair; a stale base gives `tool.failed` with nothing written | Core | §5.9, C-6; git-apply docs |
| FR-6 | Decisions are checked in one function: actor kind `user` with role `approver`; `same_as_requester` against the policy's `self_approval`; `seen` hashes equal the stored ones (§4.3); item hashes equal the request's; override only where the policy allows. A second decision returns the first. A resumer runs at startup and every 30 s [choice]: it records a `system` denial for every `pending` request past `expires_at` and schedules the resume of every `waiting_approval` run whose approval is decided and unconsumed. The consume transaction requires run state `running`. Cancelling a run expires its pending requests; a denial's reason returns to the model as the tool result | T-G3-2, T-G3-3, T-G3-6, T-G3-8, including `test_self_approval_refused`, `test_expiry_after_restart`, `test_cancel_after_approve_before_execute` and `test_kill_after_decision_before_resume_executes_once`; expiry tested with a 2 s TTL test policy | Core | §5.11, §5.12, D-00.6, D-00.8 |
| FR-7 | Principals and hashed keys as §5.2 defines them; `aia-gateway keys` runs only on the gateway host; failed key checks are throttled. The `PrincipalResolver` reads key rows on every request, so a revocation takes effect at once. `auth.event` follows SDD-00 §5.12 (CR-92): one per key issued, revoked or presented as a bearer credential, and one per failed check (Core has no browser sessions); ten failed checks per client address in a rolling minute return 429 for further attempts until the window expires [choice], including SDD-11's `POST /session` through this same function | Keys stored only as SHA-256 and compared in constant time; expired and revoked keys refused; `test_keys_cli_while_serving`: a key created and revoked while `serve` runs, `audit verify` exits 0, the revoked key gets 401 on its next request | Core | D-00.6; clients-auth §4 |
| FR-8 | The D-00.4 routes Gate 3 needs: runs, approvals, audit, `/healthz`; the §5.19 envelope; a gateway-minted `request_id`; a `Host` allowlist; one instance per data directory | Route-table test of the role per route; an unauthenticated call gets a 401 envelope; a second `serve` on the same data directory exits non-zero | Core | D-00.4, §5.19, C-9 |
| FR-9 | CLI approver `aia-gateway approvals` with `list`, `show` and `decide`: an API client that authenticates with the caller's key; renders the stored preview, flags and CheckReport, printing every C0 and C1 control character except `\n` and `\t` as a visible escape (`\r` as `␍`, ESC as `\x1b`) and never raw; computes `preview_sha256` and `check_sha256` over the received preview and check using the shared vectors, displays that same data, and sends the locally computed values as `seen`; the server returns no stored comparison hashes (SDD-00 CR-79/CR-90) | Subprocess tests: `decide` resumes the run; `test_show_escapes_controls`; a tampered `seen` yields `approval.hash_mismatch` and no effect | Core | D-00.8; clients-auth §8; gateway-governance §6 (ASI09) |
| FR-10 | Audit as §5.12 defines it: stored canonical body, hash chain, write before action, append-only triggers, payload store, one outcome per intent, restart reconciliation (§4.5). Every append runs in `BEGIN IMMEDIATE`, reads the last `seq` and `hash` inside the transaction and never caches the head. Signed checkpoints are created when they are anchored (GAP-00.19) | Stage-1 hash vectors pass; a failed audit write fails the action (C-3); `UPDATE` and `DELETE` abort; restart test; `test_keys_cli_while_serving` | Core | D-00.7, §5.12 |
| FR-11 | `aia-gateway audit verify` checks the chain, any checkpoint signatures and that each write-class `tool.executed` follows an approving `approval.decided` with the same `args_sha256`; `audit export` writes exported lines | T-G3-5 tamper tests; exit code 0 on a clean chain, non-zero otherwise | Core | §5.12 |
| FR-12 | `fleet.yaml` admits only entries that pass D-00.5, C-8 and C-17 (licenses read from `config/model-licenses.yaml`, SDD-00 CR-87); readiness is polled every 5 s [choice]; each poll compares the `/v1/models` ids with `models[].model_id` (the served-model check); a health change writes `endpoint.health_changed` (SDD-00 CR-81); GPU-mode activity is applied; each endpoint has a `max_concurrency` semaphore | Registry load tests: TCP with `auth: none`, `rented` above `internal` and a license off the allow-list are each rejected; a mismatched id marks the endpoint `down` with `model_mismatch`; an endpoint whose capabilities lack `tools` is never chosen for a call that requires them | Core | D-00.5, §5.13, §5.21; SDD-09 §4.5 |
| FR-13 | Every model call is routed by `PolicyEngine.route` (§3.5) and preceded by `route.decided`; a refusal fails the call with `route.refused` and is never retried | T-G3-7 | Core | D-00.9, C-4 |
| FR-14 | The HTTP model transport applies D-10.5's rules; normalizes replies (content, tool calls, reasoning, finish reason, usage) from llama.cpp and `mlx_lm.server`; maps tool names through a per-request table; merges an eval instance's request overrides into every request and records them in `model.called` | Unit tests on recorded responses of both engines; `finish_reason: "length"` and an empty `tool_calls` list with `finish_reason: "tool_calls"` end in `model.failed`, then at most one audited retry on a tool-selection step; the wire body never carries an object `tool_choice` | Core | local-engine-agent-protocol BL 1–7; SDD-09 FR-17 |
| FR-15 | `PreApprovalCheck` is called in `propose` for `diff` previews. The initial seam uses a null checker only until SDD-08 lands; final Core integration uses its real checker; an `error` finding, a crash or a timeout marks the request `blocked` | Stub-checker tests; a blocked `restricted` request can only be denied (§5.3 override defaults) | Core | D-00.14, C-13; standards-numerics §6 |
| FR-16 | `gate3-demo` with the `demo` adapter (§4.3): reads with `demo.read_file`, proposes with `demo.edit_file` (bound to `fs.apply_patch` under a `path_prefix`), returns a short summary; the fixture tool `demo.fetch_url` (effect `network`) serves only the `policy` cases; its README marks it as the Phase 4 template | Runs with the scripted model in hosted CI and with `node1-chat` live | Core | D-00.3, D-10.6 |
| FR-17 | The Gate 3 suite (§6) is parameterized by installed project | `uv run pytest -m gate3` is green in hosted CI and on the local GPU host | Core | D-00.16, C-2 |
| FR-18 | The endpoint probe writes the §5.13 `probe` record; on a failed load it steps down first to a tensor split weighted by free VRAM per GPU, then to a smaller context | A record for `node1-chat` is committed before MS-4 | Core | local-engine-agent-protocol §4, §7 |
| FR-19 | Plugin code that writes, truncates, links or removes files, changes file modes, starts a process, or opens or sends on a socket is refused and writes `policy.violation`. The guard watches D-00.8's events plus `os.system`, `os.posix_spawn`, `os.exec`, `os.fork`, `socket.sendto`, `socket.sendmsg`, `os.truncate`, `os.symlink`, `os.link` and `os.chmod`; for `open` it tests `flags` for `O_WRONLY`, `O_RDWR`, `O_CREAT`, `O_TRUNC` and `O_APPEND`; it is armed during `load_adapters`, `load_projects` and each graph-factory call, and disarmed for the gateway's own ports and core read tools (`code.search`, `standards.check`) | Tier B tests (§6), including `test_plugin_os_system_blocked` and `test_plugin_import_time_write_blocked` | Core | D-00.8; Python audit events table; SDD-08 §9.4 item 4 |
| FR-20 | `code.search` runs as a governed read tool on the index `gateway.yaml` pins, with `retrieval.performed` and the label filter | Retrieval test over P2-05's index; `gate3-demo` reads with it | Core | §3.3, §5.6, §5.7 |
| FR-21 | Bindings follow §4.3: an adapter tool's `input_schema` is its core tool's, narrowed only by constraints (`path_prefix`, `path_glob`, `create_only`, `max_files` for `fs.apply_patch`; `image_digest`, `mounts_ro` for `sandbox.run`); the registry rejects an unknown constraint; constraints are checked at `propose` (`tool.denied`, reason `constraint`) and again at `execute` | One violating call per constraint is denied at `propose`; a stored item altered after the decision is refused at `execute` | Core | D-00.11, §5.9; SDD-13 §4.4; SDD-15 §4.4 |
| FR-22 | OpenAI-compatible facade and completion port use SDD-00 D-00.4 and §5.20; bearer service keys are project-bound, all model calls use the router, and unsupported request fields are rejected rather than silently dropped. Chat streaming records one complete final payload; a disconnected or partial stream records failure. IDE-local file and shell tools remain outside the gateway | Contract tests for supported chat/completion fields; unknown model, oversized input and cross-project keys fail; local stop-node refusal never falls back; one IDE fixture and SDD-12's completion fixture traverse the same model client | Full, MS-7 | GAP-00.9; SDD-12 FR-26; gateway-governance §2 |
| FR-23 | MCP facade maps only allowlisted tools to the same governed invocation and approval records. A pending non-read call returns a principal-bound approval handle; resume rechecks principal, run, argument hash and consumed state. Protocol negotiation selects the supported pending form; no automatic approval from a client assertion | Read, pending, approve, deny, expired handle, stolen handle, changed arguments and repeated resume cases; no effect before an independent approver decides. Pin the negotiated protocol and SDK at build time; unsupported client versions fail explicitly | Full, MS-8 | GAP-00.15; SDD-00 D-00.4; gateway-governance §2 |
| FR-24 | OIDC behind `PrincipalResolver`: authorization code with PKCE, state and nonce, exact issuer/audience validation, stable identity keyed by issuer plus subject, explicit role mapping, no email/username account merging. Pre-login state is browser-bound, single-use and expiring. Disable ends sessions and prevents later login; role changes take effect on next authenticated request or within the documented refresh bound | Keycloak fixture: login and logout, bad issuer/audience/nonce, replay, second-browser callback, duplicate username, role downgrade, disabled subject and IdP outage; key login remains usable. No public IdP required | Full, MS-9 | GAP-00.29; clients-auth §4; SDD-00 D-00.6 |
| FR-25 | Enforce `approver_scope` on list, read and decision paths and issue one-use, 15-minute enrollment codes. Redemption follows SDD-00's route and SDD-11's session function; secrets reach page script only by explicit request for a CLI credential. Revocation ends the sessions derived from that key. Browser presentation remains SDD-11's | Out-of-project/label approvals absent from lists and refused by direct ID; used/expired/stolen code refused; no code or key in audit/logs; concurrent redeem yields one success. An enrollment requires an existing issuer and cannot elevate the requested scope | Full, MS-9 | GAP-00.30; SDD-11 §9.4 item 16; SDD-00 §5.2 |
| FR-26 | `policy check` validates schema, paths, invariant conflicts and every registry target without contacting a model; `policy explain` evaluates a supplied task/effect and prints the selected rule and refusal reason without executing it. Configuration replacement is atomic, validated before activation and audited by hash | Invalid config leaves active hash unchanged; fixtures cover label/effect combinations and code invariants winning over permissive YAML; explain sends no network traffic and writes no project files | Full, MS-9 | GAP-00.32; SDD-00 §5.3 |
| FR-27 | Before any model egress to `rented` or `cloud`, scan the final serialized request, including retrieved text and tool results, with the pinned scanner and local deny patterns. A finding, scanner error or timeout refuses egress. Off-box forge effects use the approved `EgressClient` and the same label policy; provider credentials are tool-and-origin bound and never exposed to plugins | Planted key in prompt, retrieved chunk and tool result each produces zero outbound request; scanner unavailable fails closed; redirects to another origin refused; a tool cannot select another tool's credential. Public clean fixtures may reach a local capture server standing in for off-box | Full, MS-10 | GAP-00.20; SDD-00 C-7, §5.20; SDD-14 |
| FR-28 | `audit timeline` exports the run's actions, approval decisions, routing and outcomes in deterministic order (Core). Full `audit export --format otel-jsonl` produces local spans without bodies or secrets. Full `audit purge --before` removes eligible payload bodies only, respects label minimum retention, excludes active approvals and reconciliation material, records the purge and leaves audit/hash verification intact | Timeline fixture; span parentage and secret-negative test; purge dry run, retention boundary, active-run protection, repeat purge and post-purge chain verification; no telemetry backend is required | Core timeline MS-6; Full export and purge MS-10 | GAP-00.21, GAP-00.22, GAP-00.31; SDD-00 §5.12 |
| FR-29 | Separate graph runner from credential-bearing executor under distinct OS identities; narrow authenticated RPC allows only the SDD-00 ports and run-scoped tokens. Runner cannot read keys, audit store, approval store or write roots. Executor rechecks every hash, grant and scope, and remains the sole egress path | Repeat Gate 3 negative suite across processes; runner attempts filesystem and socket bypass, forged token, replay and wrong-run token all fail; executor crash/restart neither duplicates nor loses an approved effect; documented OS permissions are tested | Extended, MS-11 | GAP-00.28; D-10.12; SDD-00 D-00.3 |
| FR-30 | PostgreSQL storage profile implements the same audit/approval transaction semantics and persistent checkpointer behavior; audit writer is insert-only and migration/admin credentials are separate. Default SQLite remains supported; no concurrent dual-write migration | The full storage and restart suite on both profiles; mutation/deletion denied to application role; backup/restore and interrupted migration rehearsed on disposable data. Preserve exported event bytes and chain identity; migration plan includes a tested rollback | Extended, MS-12 | GAP-00.16; SDD-00 D-00.12 |
| FR-31 | Joint verifier reads exported gateway and Herd logs, verifies each chain separately and joins only explicit client request id correlations; missing correlation is reported, never inferred from timestamps | Correlated, uncorrelated, missing-chain and tampered-chain fixtures; output distinguishes verified local links from anchored evidence. Gateway still makes no Herd admin API call | Extended, MS-12 | GAP-00.33; Herd's documented interface |
| FR-32 | Stored-body redaction is opt-in by label and preserves the original audited hash without overwriting an event. Redacted payloads carry an explicit representation marker and cannot be used as exact approval/replay evidence. Active previews, base files and reconciliation records are excluded until terminal and retained per policy | Planted-secret redaction, false-positive report, unchanged event-chain hash, active-approval exclusion and post-redaction lookup tests; UI/export reports unavailable original bytes rather than claiming they match | Extended, MS-12 | GAP-00.34; SDD-00 §5.12 |
| FR-33 | Path/adapter label rules may only raise effective sensitivity; retrieving a higher-labeled chunk raises the run before the next model/tool call and reroutes or refuses it. A label change never rewrites past audit events or lowers the original request label | Mixed-label retrieval fixture, denied subsequent off-box call, no downgrade via adapter input, and approval invalidation when the effective policy changes; retain a reproducible explanation of each label source | Extended, MS-12 | GAP-00.36; SDD-07; SDD-00 D-00.9 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | No ungoverned path: no route, CLI command or `ToolInvoker` call executes a non-read tool outside the governed node | Tier A tests (§6); `ctx.tools.call` on a write tool returns `refused` | Core | C-2 |
| NFR-2 | Hosted CI needs no GPU, model or container | The Gate 3 suite runs on `aia_contracts.testing` fakes and passes on a hosted runner | Core | C-20, C-21 |
| NFR-3 | No outbound connection beyond registry endpoints and the anchor; no telemetry; no LangSmith tracing, although `langsmith` is installed transitively | The suite passes with the network off; `config/env` sets `LANGSMITH_TRACING_V2`, `LANGCHAIN_TRACING_V2`, `LANGSMITH_TRACING` and `LANGCHAIN_TRACING` to `false` and unsets `LANGSMITH_API_KEY` and `LANGCHAIN_API_KEY`; `serve` and `run` load it before the first LangChain import and refuse to start when `langsmith.utils.tracing_is_enabled()` returns true (`test_startup_refuses_inherited_tracing`: with `LANGCHAIN_TRACING_V2=true` inherited, `serve` starts with tracing off when `config/env` loads and refuses when it does not); only `aia_gateway.egress` opens a non-loopback connection (import contract) | Core | C-1, C-14; langsmith `utils.py` |
| NFR-4 | A kill at any node boundary, or between a decision and its resume, never executes a tool twice or leaves a decided approval without an outcome | T-G3-8 and the restart-reconciliation test | Core | C-23, §5.12 |
| NFR-5 | State lives under `$AIA_DATA_DIR` on ext4, files mode 0600, directories 0700 | Startup refuses a data directory under `/mnt/`; a permissions test | Core | D-00.12 |
| NFR-6 | Exact pins at or above the advisory floors, locked as the first task of MS-1; security patches only until M5 | `uv.lock` check in CI | Core | D-00.2; gateway-governance §6 |
| NFR-7 | Logs are JSON lines and carry no prompt, completion or diff bodies | Log-format test | Core | C-25 |

### 3.3 Constraints
- **Capacity and dates.** The workbook’s 30 h is a reference, not a cap; Core remains 64 h. The current Gate 3 target is 2027-01-12, with all four gates in the live window ending at Gate 4 on 2027-02-05. Normal capacity is 40 h/week; 572 h live, 32 h blogs/portfolio tail and 178 h Phase 5 reference are shared allocations. The gateway must pass Gate 3 before domain agents begin, regardless of the date. The stage-2 rehearsal is a schema milestone; the final all-seven-package freeze follows the real checker integration and passing Gate 3. Historical R40 placements establish no current capacity.
- **Runtime.** A Linux or WSL2 environment; Python 3.12 from uv; the host networking path of SDD-00 §7.1; one gateway process (uvicorn, one worker) per data directory; listen on loopback only (SDD-00 D-00.2, D-00.15, §5.21, all PROPOSED).
- **State.** `$AIA_DATA_DIR/gateway.db` (audit events, payloads, approvals, runs, principals and keys) and `$AIA_DATA_DIR/checkpoints.db` (LangGraph state, untrusted working data) on a local Linux filesystem such as ext4 (SDD-00 D-00.12).
- **Engine.** A local OpenAI-compatible endpoint served by Herd, running a llama.cpp build that meets §4.1's minimum, reached on loopback with a bearer engine key; `b8702` is not acceptable for agent steps (local-engine-agent-protocol Contradicts 3).
- **Dependencies.** The floors and licenses of §4.7. Installed transitively by `langgraph` 1.2.20: `langchain-core`, `langgraph-prebuilt` and, through `langchain-core`, `langsmith` (PyPI `requires_dist`); NFR-3 keeps tracing off. Not installed: `langchain`, `langchain-openai` (D-10.5), `langgraph-api` and `langgraph-cli[inmem]` (Elastic-2.0), `litellm`; no LangSmith key (gateway-governance BL 3, §1).
- **Licenses.** SDD-00 C-15 and C-16. `git` is called as a separate binary, never imported.
- **Contracts.** Only SDD-00 §5 shapes; any change goes through §9.4 of this document.
- **On-prem.** No hosted service at run time; the default registry holds no `rented` or `cloud` endpoint (SDD-00 D-00.5; ground rule 8).
- **Claims.** SDD-00 C-29 wording in every README, the demo script and Gate 3 evidence.
- **Process.** Plan-mode approval before multi-file changes (workspace `CLAUDE.md`). The [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion holds for every fixture, prompt and example.

## 4. Design

### 4.1 Overview
The gateway is one FastAPI process in a Linux or WSL2 environment. It discovers allowlisted plugins through entry points, hands each project graph a `GraphContext`, compiles the graph itself with an `AsyncSqliteSaver` checkpointer, and passes `durability="sync"` on every execution call, at start and on resume, because LangGraph takes the mode per call and its default `"async"` can lose the checkpoint that carries the approval id (gateway-governance §1 and verification log; LangGraph checkpointers page). Model tool calls go to one governed subgraph whose three nodes propose, pause and execute; only the executor holds the write root and builds the context an effect handler needs. Every step writes its audit event before it acts. Every model call passes the router, which applies SDD-00's invariants before the policy's rules and records the decision. A resumer finishes what a crash interrupted. The CLI is an API client of the same process, so the approver passes the same checks as any other client.

```mermaid
flowchart LR
  req[Requester client] --> api[API routes]
  cli[CLI approver] --> api
  api --> idn[Identity and role check]
  api --> host[Graph host]
  rsm[Resumer sweep] --> host
  host --> prj[gate3-demo graph]
  prj --> gtn[Governed tool node]
  prj --> rmc[Routed model calls]
  gtn --> pol[Policy engine]
  rmc --> pol
  gtn --> chk[Pre-approval check seam]
  gtn --> apr[Approvals store]
  gtn --> exe[Executor and patch tool]
  rmc --> flt[Fleet registry]
  flt --> eng[Local engine endpoint on loopback]
  host --> cpt[Checkpoint store]
  apr --> aud[Audit chain]
  exe --> aud
  rmc --> aud
  aud --> anc[Off-host anchor store through egress]
```

**A governed run, step by step.** SDD-00 §3.3 to §3.5 give the flows; this list adds what SDD-10 decides.
1. `POST /api/v1/runs` resolves the principal, mints `run_id`, `thread_id` and `request_id`, resolves the label from the project (`gate3-demo` is `restricted`, as in the §5.11 example; D-10.9), writes `run.started` and starts the graph as an asyncio task in the same process.
2. The agent node calls `ctx.models.chat(...)`. The router writes `route.decided`; the transport writes `model.called` before sending, mints a `call_<ulid>` id for each returned tool call, then writes `model.returned` or `model.failed` (D-10.5).
3. When any offered tool has an effect other than `read`, the transport sends `parallel_tool_calls: false`. If an engine returns several calls anyway (`mlx_lm.server` ignores the field, local-engine-agent-protocol BL 4), the node runs the read calls in order, proposes the first non-read call and writes `tool.proposed` then `tool.denied` (`one_write_per_turn`) for each further non-read call [choice]. One pause per turn keeps the subgraph single-threaded.
4. Tool output and file content reach the model only inside a delimited data block that names source, commit and path, never in the system prompt (C-5).
5. `propose` validates arguments against the ToolSpec and the binding constraints, classifies, calls the pre-approval check, renders the preview and inserts the ApprovalRequest with its four events in one transaction. `await_approval` holds nothing but `interrupt({"approval_id": ...})`; the host sets the run to `waiting_approval`.
6. A decision commits the state change and `approval.decided` together and schedules the resume as a background task; the HTTP response does not wait for the run. If the process dies first, the resumer schedules it at the next start.
7. `execute` checks the approval id against the stored row and the chained event, requires run state `running`, re-checks constraints and recomputes every item hash, marks the request consumed, applies the approved items through the executor and writes one outcome per item. A denial returns its reason to the model as the tool result.

```mermaid
sequenceDiagram
  participant R as Requester
  participant G as Gateway
  participant M as Local engine
  participant A as Approver CLI
  participant L as Audit chain
  R->>G: POST runs with the user key
  G->>L: run.started
  G->>L: route.decided then model.called
  G->>M: chat request with tools, thinking off
  M-->>G: one tool call to demo.edit_file
  G->>L: model.returned
  G->>L: tool.proposed, policy.evaluated, check.attached, approval.requested
  G-->>R: state waiting_approval
  A->>G: GET approval, then POST decision with seen hashes
  G->>L: approval.decided
  G->>G: resume, verify id, state and hashes, consume
  G->>L: tool.executed or tool.denied
  G->>L: run.finished
```

**What the governed loop needs from a local engine.** Tool calling on the local model decides whether the loop works at all (gateway-governance risks). The table is the minimum for an endpoint to serve agent steps. "Read from source" means the fact-checked brief read the engine's code at the named tag and ran nothing.

| Requirement | Minimum | Why | Evidence status on 2026-11-05 |
| --- | --- | --- | --- |
| llama.cpp build | A build that carries the specialized Qwen3-Coder tool-call handler (PR #26252, 2026-08-02) and later parser fixes; never `b8702` | `b8702` predates the handler and the model | Read from source at the tags (local-engine-agent-protocol BL 1, verification row 2). Not run |
| Reference chat model | Qwen3.8-27B, GGUF Q4_K_M, Apache-2.0, 16.5 GB | Its template carries the three markers the handler detects | Markers and size confirmed (local-engine-agent-protocol verification row 4; models-fleet-rental §2). Load and tool round trip not run |
| Agent preset (llama-server options the serving endpoint applies) | `--ctx-size 65536 --n-gpu-layers 999 --parallel 4 --no-kv-unified --fit off --split-mode layer --reasoning-format deepseek --alias qwen3.8-27b --metrics`; add a weighted `--tensor-split` if an even split failed. Step-down: the weighted split, then `--ctx-size 32768` | A known 16,384-token context per slot; all layers on the GPUs; fail at load instead of spilling; a stable model id | Flags confirmed at both builds (local-engine-agent-protocol §4). Fit beside the weights on 2 × 16 GB, with desktop use reserved on GPU 1 (SDD-00 §7.4), is `[unverified]` |
| Probe result | C1 (tool round trip) passes before the endpoint serves an agent step; C3 (JSON schema) before a schema-bound step; C4 stored as `repeatable` | Measured capability, not assumption (SDD-00 §5.13) | Not yet run (GAP-00.8) |
| `tool_choice` | A string only: `auto`, `none` or `required` | llama-server turns the named object form into `auto` without an error | Read from source; open issue #30369 (local-engine-agent-protocol BL 2) |
| Request fields | `max_tokens`, `temperature` and `parallel_tool_calls` always sent; never `tools` and `response_format` together | Engine defaults differ; `required` can run to the token limit; a schema blocks tool calls on the Qwen3 handler | Read from source (local-engine-agent-protocol BL 2, BL 3, §1) |
| Thinking | Off (`chat_template_kwargs: {"enable_thinking": false}`) for any request with tools or a response format | Thinking is on by default in all three Qwen3.x templates; it adds `length` failures to tool selection | Read from source (local-engine-agent-protocol §3, option F) |
| `mlx_lm.server` node | Tool steps only after C1 passes; registered without `json_schema`; never a schema-bound step | It ignores `response_format`, `tool_choice` and `parallel_tool_calls`, defaults to 512 output tokens and drops a tool call it cannot parse while still reporting `tool_calls` | Read from source at v0.32.2 (local-engine-agent-protocol BL 4) |

The table is a design prerequisite, not new evidence from this completion pass. The fallback when the local endpoint fails C1 is D-10.3, then D-10.7.

### 4.2 Design decisions
SDD-00 already settles the shape (D-00.3 to D-00.9, all PROPOSED there): one process, one governed node, hash-bound single-use approvals, an own audit envelope, a static registry and YAML policy with invariants in code. research-conflicts (historical) items RC 7, 8, 9, 11 and 13 are resolved in SDD-00 §4 and followed here: engine keys and secure remote connections; the gateway owns the registry and maps model to endpoint; one served model per Herd endpoint in v1; the host networking path; one Actor. Routing per endpoint costs nothing beyond FR-12's endpoint-list registry (SDD-00 RC 8 [analysis]). The decisions below are what remains for this component. Each is PROPOSED.

#### D-10.1 Former 30 h scope choice — retired
The feature-rich direction removes this budget-fitting decision. MS-1 to MS-6 contain the full Core, including the CLI approver, all limits, per-item decisions, override handling and GPU-mode activity. Browser work is still owned by SDD-11 because it has a separate consumer and test suite, not to fit 30 h.

#### D-10.2 Former GAP funding choice — retired
SDD-00 v0.3 made the probe, transport, audit-hook guard, anchoring and adversarial cases Core (CR-76/CR-77). They are included in §5. A gate without the guard and signed off-host anchoring cannot use this SDD's Gate 3 checklist. Approver-scope enforcement and enrollment remain Full under GAP-00.30; the solo-build limitation remains explicit in C-29.

#### D-10.3 What proves Gate 3 when local tool calling is weak?
No engine has served a tool call to this project; the probe is the first measurement (§4.1 table).

| Option | Solo developer | On-prem adopter |
| --- | --- | --- |
| (a) The deterministic suite with a scripted model only | Never blocked by a model | Shows mechanics, not a loop an adopter could run |
| (b) The suite plus one recorded live run on any `local` endpoint whose probe passed C1 | One working model on local hardware is enough | The governed loop shown end to end with a model an adopter could host |
| (c) The suite plus a live run on the local endpoint only | One model's parser can block the gate | Same as (b) |

**Recommendation (PROPOSED): (b), with a fallback order.** (1) Re-probe with thinking off, the weighted tensor split and the smaller context. (2) Serve a second model from the same local endpoint: Qwen3.6-35B-A3B (Apache-2.0; the same Qwen3-Coder handler; about 21 GB at Q4_K_M [estimate]; models-fleet-rental BL 5). It needs no transport or remote-connection code, and does not help if the handler itself fails. (3) Route agent steps to an optional second inference node (`node2-reason`, a long-context reasoning model on an engine where C1 is expected to pass: local-engine-agent-protocol §7) over a secure remote connection (GAP-10.1), after SDD-00 §7.2's endpoint readiness check, with a hand-started engine (`managed_by: manual`) if Herd does not serve there. (4) D-10.7. A cloud endpoint is not a default Gate 3 path: `gate3-demo` is `restricted`. Why: the gate tests governance mechanics, which the suite proves without a model; the live run proves the loop works on local hardware; (c) adds risk without adding evidence. Run the hand-run C1 and C3 checks right after P1-02 (reference finish 2026-11-10), so a failure surfaces before P3-04.

#### D-10.4 Who creates the local endpoint's engine key?
SDD-00 D-00.5 (CR-03/CR-72) adopts Herd-created keys with a gateway import path. Herd, built first, creates the engine key; SDD-00 CR-74 proposes that the gateway's `secret_ref` be filled from the engine key Herd provides.

| Option | Solo developer | On-prem adopter |
| --- | --- | --- |
| (a) As SDD-00 says: the gateway generates; Herd is configured with the path | The command does not exist until P3-04; P1-02 would need a temporary key | Two places configure one secret |
| (b) Herd creates it; `aia-gateway keys engine node1-chat --import <path>` copies that key into a 0600 secret file under `$AIA_DATA_DIR` that `secret_ref` names; `keys engine <id>` without `--import` generates a key for nodes where Herd creates none | One owner per key; works from P1-02 onward | The process that launches the engine owns its key; the gateway only reads it |
| (c) Each side configured by hand | No code | Error-prone; no record |

**Recommendation (PROPOSED): (b).** Why: it matches the order in which the pieces are built and keeps one key per endpoint. The import reads the engine key Herd provides; whether its file permissions allow that read from the gateway's environment is `[unverified]` and checked after P1-02 (§9.3). If it does not, that one key falls back to (c): a hand copy into the secret file, recorded in the setup notes. Accepted by SDD-00 CR-03/CR-72; retained here as implementation rationale.

#### D-10.5 How does the gateway call models?
Resolves a conflict between local-engine-agent-protocol default D (a thin `ChatOpenAI` subclass) and SDD-00 D-00.2 rule 4 (`langchain` not installed; graphs call the gateway's own `ModelClient` port).

| Option | Solo developer | On-prem adopter |
| --- | --- | --- |
| A. Thin `ChatOpenAI` subclass that copies reasoning fields (the brief's default) | About 2 h; rides `langchain-openai` releases; LangChain documents `base_url` use as outside its scope and drops reasoning fields | One more package family to vet |
| B. Own client on `httpx` implementing `ModelClient` (§5.20) | About 2 h; one place to enforce request rules; `httpx` is already needed for Unix-socket transports (D-00.5) | Smallest dependency set; every field on the wire is the gateway's choice |
| C. The `openai` SDK with a custom `httpx` client | Typed client; non-standard fields go through `extra_body`; reasoning fields still need manual extraction | A vendor SDK in an on-prem product |

**Recommendation (PROPOSED): B**, non-streaming in v1, with these rules. Send `max_tokens`, `temperature` and `parallel_tool_calls` on every request; `tool_choice` only as a string; never `tools` with `response_format`; thinking off whenever tools or a response format are present. Read reasoning from `reasoning_content` (llama.cpp) or `reasoning` (MLX, vLLM) into the payload store. `finish_reason: "length"`, an empty `tool_calls` list with `finish_reason: "tool_calls"` and a server parse error are `model.failed`. A schema-bound step validates and retries at most twice; a tool-selection step retries once on `parse_error`, `empty_tool_calls` or `length`, sharing that counter; every attempt is audited and counts against `max_model_calls`. Every tool call gets a gateway-minted `call_<ulid>` id before the reply is checkpointed, so a re-run agent node cannot mint a second approval id; the engine's id stays in the payload store. Tool names travel through a per-request table that maps each offered ToolView to a wire name matching `^[a-zA-Z0-9_-]{1,64}$` and back [choice]; the registry rejects a tool name over 64 characters (the OpenAI limit is `[unverified]`). An eval-profile instance merges `eval.request_overrides` (`seed`, `cache_prompt`) into every request and records them in `model.called` (SDD-09 FR-17, §9.4 item 6). One client timeout of 300 s per request [choice], because llama-server queues without bound (local-engine-agent-protocol BL 6). A socket endpoint is reached through `httpx.AsyncHTTPTransport(uds=...)`, which httpx 0.28.1 accepts (`httpx/_transports/default.py`; the documentation shows only the sync form). Why: the port is already the gateway's own interface, and the rules come straight from local-engine-agent-protocol BL 2 to BL 7.

#### D-10.6 How does `gate3-demo` prove the adapter interface?
SDD-00 D-00.3 says `gate3-demo` "reads with `code.search` and writes with `fs.apply_patch`".

| Option | Solo developer | On-prem adopter |
| --- | --- | --- |
| A. Read with `code.search` as written | GAP-00.7 (4–6 h) joins Gate 3's critical path; `code.search` is a core tool, so the adapter path stays unproven | Shows retrieval under governance |
| B. A `demo` adapter registered through `aia.adapters`: `demo.read_file` (a `ReadToolHandler`) and `demo.edit_file` (bound to `fs.apply_patch` with a `path_prefix` constraint); `gate3-demo` switches its read step to `code.search` when GAP-00.7 lands | Exercises entry-point discovery, a read handler, a constrained binding and the allowlist, exactly what the three domain adapters do | Shows how a private adapter plugs in without a fork |
| C. No adapter; the project calls core tools only | Least code | Proves nothing about adapters |

**Recommendation (PROPOSED): B, with the binding rules of §4.3.** Why: the domain projects need a copyable example of the adapter path more than a second example of the core, and B keeps GAP-00.7 off Gate 3's path. Accepted by SDD-00 CR-73.

#### D-10.7 What proves Gate 3 if no local endpoint passes C1?
D-10.3's order ends with no local endpoint, and §2.3 and §8 item 3 forbid a live run on an endpoint that failed C1; Gate 3 blocks every domain project.

| Option | Solo developer | On-prem adopter |
| --- | --- | --- |
| (a) GAP-10.2: a prompt-parsed action transport (one JSON action in `content`, no `tools` field sent, validated against the ToolSpec, at most two retries) with its own probe check C1-P: the C1 prompt answered by one valid action, then the round trip with `2236` in the answer. §2.3 and §8 item 3 accept a C1-P record for an endpoint used only through this transport | 3.5 h [estimate], spent only if needed | The governed loop on owned hardware, without the engine's tool parser |
| (b) The deterministic suite only; the live run moves to the first Gate 4 rehearsal under a waiver in DECISIONS.md | No hours | Gate 3 shows mechanics only; the first real loop lands in Phase 4, where Gate 4 has two days of float (E-15) |
| (c) A cloud endpoint for the live run with `gate3-demo` relabeled `public`, once the egress scan (GAP-00.20, 2 h) exists | 2 h, a key and a hosted service on the demo path | A hosted model in the governance demo: optional under ground rule 8, and the weakest story for this adopter |

**Recommendation (PROPOSED): (a).** Why: it keeps the live run local and costs hours only when every local engine fails; (b) defers the risk into the tightest phase.

#### D-10.8 Former overrun funding choice — retired
GAP-10.3 is incorporated in §5's honest Core estimate. Tests, governance and correctness are not a source of scope savings.

#### D-10.11 Order of Full capability
| Option | Solo developer | Adopter |
| --- | --- | --- |
| A. Facades first | Earlier IDE demo; enterprise identity follows | Demonstrates integration before multi-user controls |
| B. Policy and identity before MCP; facade and local traces may proceed independently | More prerequisite work before third-party tool clients | Scopes, denial tests and recovery are ready before several approvers or agent clients |
| C. Build every Full milestone together | Long integration branch with intertwined failures | No usable increment until all tests pass |

**Recommendation (PROPOSED): B.** Keep the seven-package core freeze of SDD-00 D-00.21. MS-7 and MS-10 can run independently after the final Gate 4 confirmation; MS-8 needs the scoped approval boundary in MS-9. Rented/cloud registration stays disabled until MS-10's scanner passes.

#### D-10.12 Plugin isolation
| Option | Solo developer | Adopter |
| --- | --- | --- |
| A. Builder-owned plugins in process, with import contracts and guard | Existing Core, no extra deployment | Detects mistakes; cannot contain hostile code |
| B. Separate runner under another OS identity, scoped executor RPC | 24 h in MS-11 plus operational setup | Enforceable boundary for untrusted graph code |
| C. Accept arbitrary plugins inside Core | Small initial effort | Violates the threat model; rejected |

**Recommendation (PROPOSED): A for owned code, B before the first third-party plugin.** The process split is Extended because it changes deployment and fault recovery; it never upgrades the Core claim retroactively.

### 4.3 Data model owned by this component
The gateway writes the shared records of SDD-00 §5.2, §5.10, §5.11, §5.12 and §5.14 and stores them in its own tables. The tables below are internal: other components read them only through the API or an export.

| Table in `gateway.db` | Holds | Notes |
| --- | --- | --- |
| `events` | One row per AuditEvent: `seq` (primary key), `event_id`, `type`, `run_id`, the stored canonical `body`, `hash` | Appended as described below |
| `payloads` | `sha256` (primary key), `data_label`, `created_at`, `body` | Prompts, completions, reasoning, diffs, policy bodies, engine tool-call ids, and each item's base file body |
| `runs` | The §5.10 record | State machine of §5.10 |
| `approvals` | The §5.11 request and decision, `preview_sha256` and `check_sha256`, plus two internal columns: `post_sha256` per item and `consumed_at` | The post-image hash, computed at `propose` on a scratch copy, lets restart reconciliation tell an applied patch from an unapplied one |
| `principals`, `keys` | §5.2 records | Secrets stored only as SHA-256 |
| `checkpoints` | §5.12 AuditCheckpoint rows, created and signed when anchored (GAP-00.19) | Signing key in `$AIA_DATA_DIR/keys/`, mode 0600, outside every repository (C-7) |

Append-only is enforced in storage as well as in code (gateway-governance §3):

```sql
CREATE TRIGGER events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'append-only'); END;
CREATE TRIGGER events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'append-only'); END;
```

**Appending.** `serve` appends through one writer connection behind an asyncio lock. Every append, from any process, runs in `BEGIN IMMEDIATE` with a busy timeout, reads the last `seq` and `hash` inside that transaction and never caches the head, so the `keys` CLI and `serve` extend one linear chain.

**Approval hashes.** SDD-00 §5.11 is authoritative (CR-79/CR-90): the gateway stores the preview and check hashes, and every approver, including the eval approver, computes `seen` from the objects it receives. `GET /approvals/{id}` never returns the stored comparison hashes. Hash-vector, altered-response and decision tests prove that displaying different bytes cannot approve the original request.

**Bindings** [choice; answers SDD-13 §4.4 and SDD-15 §4.4]. v1 maps no arguments: an adapter tool bound to a core tool declares that core tool's `input_schema`, narrowed by constraints, so the arguments the approver sees are the arguments that execute. Constraints for `fs.apply_patch`: `path_prefix`, `path_glob`, `create_only` (every item has `base_sha256: null`) and `max_files`; for `sandbox.run`: `image_digest` and `mounts_ro` (GAP-10.4). The registry rejects an unknown constraint. They are checked at `propose`, where a violation gives `tool.denied` with reason `constraint`, and again at `execute`. A create item carries `base_sha256: null` and either `patch` (a new-file diff) or `content` (the file's full text) [choice], and is refused when the path exists (SDD-00 CR-82). SDD-13's `gis.write_qa_note` therefore declares `{files: [{path, content, base_sha256: null}]}` with `path_glob: "docs/qa/*.md"`, `create_only: true` and `max_files: 1`.

**Executor.** Each item is applied to a scratch copy in a directory outside any git working tree, with `git apply --recount` run from that directory: there the "working area" `git apply` confines a patch to is the current directory, and `--recount` infers hunk line counts while every context line must still match (git-apply docs) [choice]. The result replaces the target through `os.replace`, and the directory is fsynced. A file that after a crash matches neither the base nor the post-image is restored from the base body in the payload store, and the item ends `tool.failed` with reason `torn_write`.

**Configuration this component owns** (SDD-00 §5.21 assigns the development files to SDD-10):
- `config/gateway.yaml`: instance `ws1`; `adapters: [demo]`; `projects: [gate3-demo]`; `effect_handlers: []`; `indexes: {}` until GAP-00.7; `anchor` set to a repository on the off-host anchor store (§5.21 requires it on the default instance) but not pushed to until GAP-00.19 lands, so claims stay at "hash-chained" until then (C-29); no `egress_scanner`, because no `rented` or `cloud` endpoint is registered; no `eval` block on the default instance; `workspaces` as proposed in SDD-00 CR-74.
- `config/policy.yaml`: the SDD-00 §5.3 example with `egress: []`.
- `config/fleet.yaml`: `node1-chat` in the shape of the SDD-00 §5.13 example with these values: `model_id: qwen3.8-27b`, equal to the preset's `--alias`, which the probe preflight and the served-model check compare; `context_length: 16384` (per slot); `max_concurrency: 4`; `capabilities`, `total_slots` and `slot_n_ctx` from the GAP-00.8 probe record. A second local model or the optional second node's endpoint only on D-10.3's fallback.
- `config/model-licenses.yaml`: the SPDX ids C-17 allows (SDD-00 CR-87). `config/env`: NFR-3's variables.
- Secrets: `serve` reads every `$AIA_DATA_DIR/secrets/*.env` file at start into its own environment, so `secret_ref: env:NAME` resolves without a wrapper [choice].
- The active GPU mode is read from `AIA_GPU_MODE` at start (default `serve`); a mode switch restarts the gateway, consistent with SDD-00's rule that configuration changes take effect at restart [choice].

**`gate3-demo` fixture.** The workspace is a `gate3-demo` directory under the configured workspaces root (its `workspaces` entry) [choice], copied fresh from the package's fixture by `examples/gate3-demo/reset_workspace.py` before every test and every recording. It holds `tools/units.py` with `FT_TO_M = 0.3048` and a function without a docstring. The live prompt asks the agent to add a docstring that states the constant's unit; the scripted model in CI proposes a fixed patch, and a second scripted case proposes `FT_TO_M = 0.305`, the case SDD-08 MS-4 blocks.

### 4.4 Interfaces

**Consumes**

| From | What | Used for |
| --- | --- | --- |
| SDD-00 §5.1–§5.3, §5.9–§5.14, §5.18, §5.19, §5.21 | The contract models in `aia_contracts` | Everything stored or exchanged |
| SDD-00 §5.20 | `GraphContext`, `ModelClient`, `ToolInvoker`, `PreApprovalCheck`, `PolicyEngine`, `PrincipalResolver`, `ReadToolHandler`, `EffectHandler`, and their fakes in `aia_contracts.testing` | The ports this component implements or calls; the scripted model of the Gate 3 suite |
| P2-05, contract stage 1 (D-00.10) | Canonical-body code, hash test vectors, Actor, Principal, ApiKey, AuditEvent, AuditCheckpoint, the error envelope | Audit and identity |
| `aia_contracts.registry` (GAP-00.4) | `load_adapters(allowlist)`, `load_projects(allowlist)` | Plugin loading |
| Herd (separate Herd project) | An OpenAI-compatible endpoint on loopback, its health route and the engine key | The `node1-chat` endpoint |
| SDD-08, later | `aia_stdcheck.gateway.SubprocessCheck` behind `PreApprovalCheck`; the `standards.check` ToolSpec and handler | Replaces the null checker; a core read tool |
| SDD-07, later | The `code.search` function, its ToolSpec, the IndexManifest | Core |
| SDD-09, in P3-05 | `run_sandboxed()`; the eval profile, eval approver and `eval.request_overrides` | The `sandbox.run` binding (GAP-10.4); gate runs |

**Produces**

| Interface | Signature or shape | Consumers |
| --- | --- | --- |
| `aia-gateway serve` | `serve [--config config/gateway.yaml]` | Everyone |
| `aia-gateway keys` | `keys create --principal <id> --kind user\|service --role <role>... [--project <p>] [--max-label <label>] [--expires <date>]`; `keys list`; `keys revoke <key_id>`. Gateway host only; the secret is printed once | Admin |
| `aia-gateway keys engine` | `keys engine <endpoint_id> [--import <path>]`: writes `$AIA_DATA_DIR/secrets/<endpoint_id>.env` (mode 0600) holding the variable that `auth.secret_ref` names (D-10.4) | Herd endpoints, SDD-16 |
| `aia-gateway approvals` | `approvals list [--state pending]`; `approvals show <approval_id>`; `approvals decide <approval_id> --approve\|--deny [--item <item_id>]... --reason <text> [--override]`. Authenticates with `AIA_API_KEY` | Approvers; demo videos |
| `aia-gateway audit` | `audit verify [--from-export <file>]` (exit 0 when valid, 1 otherwise; report on stdout); `audit export --out <file>` | Gate 3 evidence; SDD-09 manifests; SDD-16 |
| `aia-gateway run` | `run <project> --input <json>`: in process; refuses while `serve` holds the instance lock (SDD-00 §3.2). Core developer entry point | Developers |
| HTTP, under `/api/v1` | `POST /runs`, `GET /runs`, `GET /runs/{id}`, `POST /runs/{id}/cancel`, `GET /runs/{id}/output`, `GET /runs/{id}/events?after_seq=` (JSON by cursor), `GET /approvals`, `GET /approvals/{id}` (preview and check objects; no stored comparison hashes), `POST /approvals/{id}/decision`, `GET /audit/events`, `GET /audit/export`, `GET /healthz`; roles as D-00.4 lists. Not in v1: `/session`, SSE, the facade | SDD-11, SDD-09, SDD-13 to SDD-16 |
| Python | `ctx.tool_node()` returns the governed subgraph. A graph that adds it declares `aia_contracts.GovernedState`, whose `messages` is `Annotated[list[Message], operator.add]` holding §5.20 `Message` dicts (§9.4 item 12), and routes to the node when the last assistant message, model- or graph-authored, carries tool calls | SDD-13 to SDD-15 |
| Events | Every gateway type of §5.12 (not Herd's own event types), plus `endpoint.health_changed` (SDD-00 CR-81) | SDD-09, SDD-16, the verifier |
| Example | `examples/gate3-demo` (package `aia_gate3_demo`; entry points in `aia.adapters` and `aia.projects`) | SDD-13 to SDD-15, as the template |
| Probe | `scripts/probe_endpoint.py <base_url> --model <id> [--key-env <VAR>] [--uds <path>]`: runs the preflight and C1 to C5 and writes the §5.13 `probe` record as JSON (GAP-00.8); `--action-mode` adds C1-P if D-10.7 (a) is taken | `fleet.yaml`; SDD-09's repeat policy |

**Requests from other SDDs**

| From | Request | Decision | Where |
| --- | --- | --- | --- |
| SDD-11 §9.4 item 1 | `GET /session` | Deferred with the session exchange: GAP-00.2 (page) or GAP-11.1 (Werd) | D-10.1 |
| SDD-11 §9.4 item 2 | Define and expose `preview_sha256` and `check_sha256` | Accepted (§4.3; §9.4 item 8) | MS-3 |
| SDD-00 §5.12 / SDD-11 | Session audit events | Follow the shared event table, including sensitive reads and audit-export paging; Core bearer requests each write an event | MS-3; browser additions SDD-11 |
| SDD-11 §9.4 item 5 | The page's code lives in `aia-gateway`; SDD-11 specifies it | Accepted | GAP-00.2 |
| SDD-09 FR-17, §9.4 item 6 | Request overrides (`seed`, `cache_prompt: false`) on every model call of an eval instance | Accepted: the transport's hook (D-10.5); SDD-09 MS-4 configures the eval profile | GAP-00.8 transport |
| SDD-09 §4.5 | Served-model check before a gate run | Accepted, in MS-4's poll (FR-12) | MS-4 |
| SDD-08 §4.4, §9.4 item 4 | Register `standards.check` as a core read tool with the guard disarmed; the `FT_TO_M` case in `gate3-demo` | Accepted (FR-19, §4.3); registered on GAP-00.7's core read-tool path | Core |
| SDD-13 §4.4 | Map `{path, markdown}` onto one create-only item | Rejected: no argument mapping in v1, so the approved arguments are the executed ones; the `content` create form gives the same result (§4.3) | – |
| SDD-13 §4.4 | `path_glob`; create-only semantics | Accepted (FR-5, FR-21) | MS-1 |
| SDD-13 §4.4 | A step may offer one write tool with `tool_choice: "required"` | Accepted: sent as a string, with D-10.5's `length` rule | GAP-00.8 transport |
| SDD-13 SDD-00 CR-74 | `reasoning` and `seed` on `ModelClient.chat` | Supported: the transport maps them if SDD-00 accepts the port change | GAP-00.8 transport |
| SDD-15 §9.4 items 1–2 | Graph-authored tool calls with `origin`; `base_sha256: null` creates | Accepted: the node mints ids for model and graph calls (FR-3); creation per FR-5 | MS-1 |
| SDD-15 §4.4 | `sandbox.run` with an image digest and a read-only corpus mount | Accepted as `image_digest` and `mounts_ro` | GAP-10.4 |

### 4.4a Full and Extended integration boundaries

The facade is a model transport, not a route around approvals. MCP project-run access (SDD-13 GAP-13.5) uses the existing project input schema and project-bound identity; it returns run/approval handles, never a direct write grant. Per-comment forge execution (GAP-14.3) sends only the approved item ids under the stored preview hash; denied comments never enter the provider request. External agent tool calls are governed only when they use FR-23. The completion path calls `ModelClient.complete`; embed/rerank support remains SDD-07's Full ownership. `EgressClient` enforces credential binding to the registered tool and exact scheme/host/port; adapters supply no secret or `credential_ref`, redirects are refused by default, and errors redact credentials. `sandbox.run` resolves only the approved `${workspace}` placeholder, then validates digest, read-only mounts and constraints before container creation. `read_deny` applies to read tools as well as write proposals.

A Full watcher uses a project-bound service principal with the user role solely to create/read/cancel runs in its bound project; on_behalf_of comes from the stored key, never from request input. Cross-project and body-forged identity tests are part of MS-9's existing scope, not extra hours. Read-only EgressClient GET responses are returned through the shared port under tool-and-authority credential binding.

The Full scope depends on SDD-11 for browser session creation, not for a browser UI: key callers can use the enrollment and OIDC-disabled profiles first. Enrollment redemption may not be enabled until its session dependency and browser-origin controls exist. The identity store keys OIDC subjects by `(issuer, sub)`; visible names are labels only. Policy changes invalidate stale unconsumed approval authority and require a new proposal when its effective policy/check/argument hashes change. Existing decisions are immutable evidence, not reusable grants.

Exact external MCP protocol and Authlib method syntax are build-time pins, not invented local contracts. A locally captured protocol transcript and the shared conformance fixtures are the acceptance oracle. LangGraph resumes use the original persisted `thread_id`; the paused node re-executes from its start, so only the separate executor node acts. A replayed node alone never authorizes a repeated external effect ([LangGraph interrupts documentation](https://docs.langchain.com/oss/python/langgraph/interrupts), checked through Context7 on 2026-11-05).

### 4.5 Failure handling

| Failure | Behavior |
| --- | --- |
| An audit write fails (disk full, lock timeout) | The action does not happen; the run fails with `audit.write_failed` (C-3) |
| The chosen endpoint is down or times out | `model.failed`; health turns `down` and `endpoint.health_changed` is written; the next call re-routes. A `restricted` call with no healthy `local` endpoint is refused with `route.refused` and is not retried (C-4) |
| `finish_reason: "length"`, a server parse error, or `tool_calls` empty with `finish_reason: "tool_calls"` | `model.failed` with that class; a schema-bound step retries at most twice and a tool-selection step once, each attempt audited; otherwise the run fails |
| Tool arguments fail the ToolSpec schema | The validation message returns to the model as the tool result; `tool.denied` with reason `validation`; the call counts against `max_tool_calls` |
| A binding constraint is violated | `tool.denied` with reason `constraint` at `propose`; at `execute` the item fails with nothing written |
| The pre-approval checker crashes or times out | The request is `blocked` (C-13); approving it needs an override the policy allows, and `restricted` allows none |
| The file changed between preview and execute | `tool.failed` with reason `base_changed`; nothing is written; the approval ends `failed` |
| The process dies while a run waits for approval | The run stays `waiting_approval`; a later decision resumes it; an expiry that passes meanwhile is recorded by the resumer at the next start |
| The process dies between a decision and its resume | The resumer schedules the resume at the next start; `execute` consumes the approval once |
| The process dies during `execute` | Restart reconciliation (§5.12): the run fails with `interrupted`; for `fs.apply_patch` the post-image hash decides `tool.executed` or `tool.failed`, and a file matching neither hash is restored (`torn_write`, §4.3); anything else gets `tool.outcome_unknown` |
| A run is cancelled after a decision and before `execute` | The consume transaction requires `running`, so nothing executes; the approval ends `failed` with every item `skipped` |
| A second decision arrives | The recorded decision is returned; nothing else happens |
| An approval passes `approval_ttl_s` | The resumer records a `system` denial within 30 s; the run resumes with the denial as the tool result; a later decision gets `approval.expired` |
| A run exceeds a policy limit | The run fails with `limit.exceeded` |
| A plugin fails to import or lacks a required tool | Startup refuses that project and names the cause |
| The anchor push fails (after GAP-00.19) | Events continue; the verifier reports the unanchored tail; claims fall back to "hash-chained" (C-29) |
| The engine answers 401 | The endpoint is marked `down` with reason `auth`; the route excludes it |
| The `keys` CLI writes while `serve` runs | Both append inside `BEGIN IMMEDIATE`; the chain stays linear; a revoked key fails on its next request |
| A tracing variable is inherited from the shell | `config/env` overrides it; if tracing is still enabled, startup refuses (NFR-3) |
| A configuration file changed | Takes effect at restart; `config.changed` records the before and after hashes |

### 4.6 Governance and security
- **Audit.** Every governed step writes its event before it acts (C-3); triggers make the event table append-only; the verifier checks that every write-class execution matches an approving decision. "Tamper-evident" is claimed only for events an anchored checkpoint covers (C-29; anchoring and signing are GAP-00.19).
- **Human approval.** The effect classes, defaults, lifecycle and decision rules are SDD-00 D-00.8 and §5.11; this component implements them in one role-check function and one governed subgraph. There is no `edit` decision: an approver who wants a change denies with a reason. The preview is rendered from the stored arguments, never from the model's summary, and the CLI prints control characters as visible escapes, so the terminal cannot draw something other than what executes (gateway-governance §6, ASI09).
- **Identity.** Three principals in the solo build: `it.admin` (admin), a requester (`user`) and an approver (`approver` only). The requester and the approver are both Chad, so separation of duties is demonstrated, not achieved (C-29). `approver_scope` is stored but not enforced until GAP-00.30 (Full) (§2.2).
- **Routing.** SDD-00 D-00.9's invariants run before the policy's rules. The rationale the demo states is the one models-fleet-rental recommends: the model an adopter can host trails the frontier, and tagged workloads stay local regardless; no rule encodes a belief about model quality.
- **On-prem.** No hosted service at run time; LangSmith tracing off by `config/env` and a startup check, because `langsmith` arrives with `langchain-core` (NFR-3); no Agent Server (`langgraph-api` is Elastic-2.0, needs a license key and phones home unless air-gapped: gateway-governance BL 3). The only non-loopback connection in v1 is the anchor push to the off-host anchor store, made by `aia_gateway.egress`.
- **Trust boundaries.** TB-1 (keys on every route but `/healthz`), TB-2 (engine key over loopback; a secure remote connection only for remote nodes), TB-5 (delimited untrusted content). The checkpoint database is an attack surface (LangGraph's deserialization advisories), so it gets mode 0600, the patched floors of §4.7, and thread ids the gateway mints, never raw client values (gateway-governance §6).
- **Cooperative enforcement.** The in-process gate stops a model and careless code, not hostile plugin code (SDD-00 D-00.3, §3.6). Every README says so, and says what is not gated: the file and shell tools an IDE agent runs on its own machine.
- **Licensing.** Every dependency in §4.7 is MIT, BSD or Apache-2.0 (C-15). The license of the code produced is SDD-00 D-00.17 (OPEN – Chad).

### 4.7 Technology choices

| Dependency | Version floor (verified) | License | Why this one |
| --- | --- | --- | --- |
| `langgraph` | ≥ 1.2.14 (advisory floor); 1.2.20 on PyPI on 2026-11-05 | MIT | `interrupt()`, `Command(resume=...)`, per-call `durability`, subgraphs (gateway-governance §1, §6) |
| `langgraph-checkpoint` | ≥ 4.1.1; 4.3.1 current | MIT | Serializer advisories fixed at the floor |
| `langgraph-checkpoint-sqlite` | ≥ 3.1.2; 3.1.3 current | MIT | `AsyncSqliteSaver`; SQL-injection and namespace advisories fixed at the floor |
| `langchain-core`, `langgraph-prebuilt`, `langsmith` | Transitive: `langgraph` 1.2.20 requires `langchain-core>=1.4.7,<2` and `langgraph-prebuilt>=1.1.0,<1.2.0`; `langchain-core` 1.7.6 requires `langsmith>=0.14.9,<1.0.0` (PyPI) | MIT (`langsmith`: `[unverified]`; the C-15 report checks it) | Not used directly; tracing kept off (NFR-3) |
| `fastapi` | 0.162.0 | MIT | API; built-in SSE (since 0.135.0) for the later streaming client (clients-auth §2) |
| `uvicorn` | 0.54.0 (2026-09-25) | BSD-3-Clause | ASGI server, one worker |
| `httpx` | 0.28.1 (2024-12-06) | BSD-3-Clause | Model transport and API client; `uds` on the sync and async transports (source at 0.28.1) for Unix-socket transports (D-00.5) |
| `pydantic` | 2.14.3 | MIT | Through `aia-contracts` (D-00.2) |
| `cryptography` | 50.0.2 (2026-09-30) | Apache-2.0 OR BSD-3-Clause | Ed25519 checkpoint signatures |
| `PyYAML` | 6.0.3 (2025-09-25) | MIT | Configuration files |
| `aiosqlite` | 0.22.1, through the checkpointer | MIT (a PyPI classifier; the license field is empty, so the C-15 report reads classifiers) | Async SQLite |
| `git` (system binary) | The host distribution's package | GPL-2.0, called as a binary, never imported (C-16) | `git apply` confines a patch to the working area by default and `--recount` tolerates hunk counts ([git-apply](https://git-scm.com/docs/git-apply)); the anchor push |

Versions without a brief citation were read from the PyPI JSON API on 2026-11-05 (Appendix A). Exact pins are chosen as MS-1's first task (D-00.2). Rejected: `langchain` and `create_agent` middleware (SDD-00 D-00.2 rule 4; a `when` predicate that changes on resume runs a rejected call: gateway-governance §1); `langchain-openai` (D-10.5); LiteLLM (a second policy plane; two malicious PyPI releases in March 2026: gateway-governance §2); OPA and Cedar (behind `PolicyEngine` later: D-00.9); Langfuse and Phoenix (no tracing backend in v1: D-00.7).

### 4.8 Repository shape
The package lives at `packages/aia-gateway/` in the platform workspace; `examples/gate3-demo/` is a workspace member that the capstone configuration does not install. Conventions a builder cannot find by looking:
- `aia_gateway.lg` is the only module that imports LangGraph's `interrupt`, `Command` and checkpointers, and the only place that calls `astream`/`ainvoke`, always with `durability="sync"`; `aia_gateway.egress` is the only module that opens a non-loopback connection (SDD-00 §3.1). Import contracts enforce both.
- The `await_approval` node contains only the `interrupt()` call; nothing with an effect runs before an interrupt, because the node re-runs from its first line on resume.
- Effect handlers run only inside `execute`, with a context object that only the executor module can construct; plugins never import `aia_gateway`.
- Every module that acts goes through one `audit.write(event)` that returns before the action proceeds; every append is one `BEGIN IMMEDIATE` transaction.
- Only a decision request and the resumer schedule a resume; `execute` is idempotent through `consumed_at`.
- Tests import fakes from `aia_contracts.testing`; the scripted model selects replies from persisted task and message history; the gateway alone mints tool-call ids; nothing in the default test run needs a GPU, a model, a container or the network (markers `gpu`, `docker`, `net` mark the rest).

## 5. Work breakdown

Hours are estimates for owned work, including tests and evidence. The workbook's 30 h is a reference. The Core's original five milestones were 38 h; the table incorporates the architecture shares once, rather than adding them again in the master plan.

| MS | Tier | Outcome | Main tasks | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Core | Governed write and durable pause | Existing graph, patch executor, limits and plugin work 14; remaining registry/port integration GAP-00.4 1 | 15 | Approved round trip writes once; denied round trip unchanged; shared vectors and sync-durability checks pass | Paused write with exact preview |
| MS-2 | Core | Verifiable, anchored audit | Audit transactions, reconciliation and crash tests 6; signed off-host anchoring GAP-00.19 2.5 | 8.5 | Clean export verifies; edited/truncated anchored export fails; killed writes reconcile; anchor-store outage visible | Off-host checkpoint and verification |
| MS-3 | Core | Named API and CLI approvals | Keys, throttling, roles, self-approval, route envelope, decision hashes, expiry, cancellation and resumer 11 | 11 | Requester refused, approver succeeds; altered `seen` refused; crash after decision resumes once | CLI approve/deny recording |
| MS-4 | Core | Measured local model route | Registry/readiness/GPU mode/routing 4; GAP-00.8 hand probe 1, scripted probe 3, HTTP model transport 2 | 10 | C1/C3 recorded; live write reaches approval; stopped local endpoint refuses without fallback | Live local agent |
| MS-5 | Core | Gate 3 proof and bypass controls | Gate suite/live evidence 3; GAP-00.17 adversarial cases 2; GAP-00.19 audit-hook guard 2.5 | 7.5 | All §6 Gate 3 tests and §8 evidence pass, including Tier B; all assumptions required for the live run resolved | Preliminary Gate 3 evidence; final confirmation after MS-6 |
| MS-6 | Core | Domain integration before final core freeze | GAP-00.7 governed retrieval/check wiring 5; GAP-10.4 sandbox binding 1.5; GAP-00.21 audit timeline 1; GAP-08.8 checker contract integration 1.25; GAP-14.1 origin-bound read egress 1.5, approved dispatch 1, preview rendering 0.5 and mount placeholder 0.25 | 12 | Read-deny and binding fixtures; sandbox execute stub; timeline fixture; stage-2 rehearsal and final core hash recorded | Shared domain template with timeline |
| MS-7 | Full | IDE and FIM model access | FR-22 facade 4, completion port 2, request validation/disconnect/conformance tests 2 [estimate] | 8 | Supported API contract suite and local IDE/FIM fixtures; unsupported input refused | IDE agent using governed model routing |
| MS-8 | Full | Governed external tool clients | FR-23 negotiated MCP transport and project-run tool (SDD-13 GAP-13.5) 5, durable pending/resume 2, approved per-comment executor integration (SDD-14 GAP-14.3) 1, stolen-handle/replay/concurrency tests and docs 4 [estimate] | 12 | MCP transcript demonstrates read, pending approval, approve/deny, reconnect and no duplicate effect | External client requests an approved write |
| MS-9 | Full | Firm identity and policy operations | FR-24 OIDC 9; FR-25 scopes/enrollment 3; FR-26 validation/explain tooling 5 [estimate] | 17 | Identity, scope and browser-origin tests; invalid policy cannot activate; explain is side-effect free | IT can provision an approver and explain a refusal |
| MS-10 | Full | Controlled egress and evidence lifecycle | FR-27 scanning 4; FR-28 local span export 4 and retention/purge 4 [estimate] | 12 | Planted secrets/scanner outage block egress; local span report; purge preserves chain and active state | Clean off-box public call, local trace, retention dry run |
| MS-11 | Extended | Executor isolation | FR-29 runner/RPC 10, OS identities/deployment 6, fault and bypass suite 6, runbook 2 [estimate; GAP-00.28] | 24 | Separate-user negative tests and restart suite pass; claims updated only for this profile | Runner cannot read keys or bypass executor |
| MS-12 | Extended | Storage and policy depth | FR-30 PostgreSQL switch/restore 6; FR-31 joint verifier 3; FR-32 redaction 5; FR-33 label rules 6 [estimate] | 20 | Both stores pass shared suite; joint evidence and redaction/label fixtures verify | Alternate store and sensitivity-aware routing |

**Totals:** workbook 30 h · Core 64 h · Full 49 h · Extended 44 h

**Accounting.** Core includes GAP-08.8 (1.25) and GAP-14.1 (3.25), transferred from their component gap registers; GAP-00.4 (1 h of its shared 4), GAP-00.8 (6), GAP-00.17 (2), the gateway share of GAP-00.19 (5; SDD-09's eval share stays there), GAP-00.7 (5), GAP-00.21 (1 for timeline), and GAP-10.4 (1.5). GAP-10.3 is the historical 8 h increase from 30 to 38, already inside the original work; never add it again. SDD-08's detector implementation and SDD-09's eval profile remain in their owners' estimates even where they edit gateway code. Full includes GAP-00.9 (8), GAP-00.15 (12, including GAP-14.3 1 h and the GAP-13.5 project-run tool, never counted again), GAP-00.29 (9), GAP-00.30 (3), GAP-00.32 (5), GAP-00.20 (4), GAP-00.22 (4), GAP-00.31 (4). Extended includes GAP-00.28 (24), GAP-00.16 (6), GAP-00.33 (3), GAP-00.34 (5), GAP-00.36 (6). SDD-11 owns page/session/streaming work and SDD-14 owns the forge providers; neither is added here.

**If time runs short.** Defer Extended first: label refinement, redaction, joint verifier, PostgreSQL, then isolation (but accept no third-party plugin until isolation). Next defer Full: MCP, OIDC/enrollment when only the solo approver exists, span export/purge before real adopter data, policy authoring tools, then model facades. Egress scanning may be deferred only with all rented/cloud paths disabled. Core correctness, tests, limits and audit stay intact; an unfinished Core moves the gate.

**Sequencing notes and horizons.** MS-4’s hand probe follows the local serving path; MS-1 waits for stage-1 contracts. MS-1 to MS-5 total 52 h and MS-6 adds 12 h. Every required Core code change, including real standards-checker integration, lands before passing Gate 3 and the seven-package `freeze/core`. The preliminary stage-2 schema rehearsal may use fakes; it is not the gate pass and does not waive later Core integration. Domain agents wait for Gate 3 and the final core hash; any subsequent core change reruns all three Gate 4 baselines and candidates. **Current calendar placement:** Core is live work targeted before Gate 3 on 2027-01-12; Gate 4 targets 2027-02-05; the last lecture remains 2027-02-11. Full/Extended are capstone/product work in 2027-02-18 to 2027-03-21, after final Gate 4 confirmation. The demo is targeted around 2027-03-04, with capstone work continuing past the target if needed. Capacity is 40 h/week; the shared allocations are 572 h live, 32 h blogs/portfolio tail and 178 h Phase 5 reference. These targets do not certify that the expanded estimates fit. Any Full feature selected for the demo must be integrated and revalidated before rehearsal; preserve scope and report any shortfall.

Conditional recovery is not silently included: GAP-10.1 (2.5 h remote connection to an optional second inference node) and GAP-10.2 (3.5 h prompt-action transport) are added only if the probe triggers them. If that early remote connection becomes capstone setup, subtract its reused portion from SDD-16 GAP-00.26.

## 6. Test and evaluation plan

**Levels.**

| Level | What runs | Where |
| --- | --- | --- |
| Unit | Policy classification and routing tables; registry and binding refusals; diff validation, confinement and control characters; decision rules; canonical body, hash vectors and approval hashes; transport normalization on recorded llama.cpp and `mlx_lm.server` responses; the tracing startup check | Hosted CI |
| Crash | A subprocess runs a governed run, is killed with SIGKILL at each node boundary, inside `propose` and between a decision and its resume, restarts, and the test asserts the outcome (C-23, NFR-4) | Hosted CI |
| API and CLI | FastAPI test client plus the CLI as a subprocess against a temporary data directory, with `serve` and `keys` running together | Hosted CI |
| Gate 3 acceptance | The table below, parameterized by installed project, on the scripted model from `aia_contracts.testing` | Hosted CI and the local GPU host |
| Live | `gate3-demo` against `node1-chat` (or the D-10.3 fallback endpoint), approved and denied by the approver through the CLI, recorded | The build machine |
| Probe | C1 to C5 and the preflight of local-engine-agent-protocol §7 against each registered endpoint | The build machine, after P1-02 and before MS-4 |

**Gate 3 as tests.** Each line is a pytest node under `packages/aia-gateway/tests/gate3/`, marked `gate3` and parameterized by project.

| Gate 3 item | Tests | Passes when |
| --- | --- | --- |
| T-G3-1 A write-class action pauses | `test_write_pauses` | The run reaches `waiting_approval`; exactly one `approval.requested`; the workspace tree hash is unchanged |
| T-G3-2 An identified human approves or denies | `test_approver_decides`, `test_requester_cannot_decide`, `test_self_approval_refused`, `test_service_key_refused_on_default_instance` | `approval.decided.actor` is the approver principal (`kind: user`, `authn: api_key`); a principal holding `user` and `approver` cannot decide its own run under `self_approval: deny` and is recorded with `same_as_requester: true` under `flag`; every other principal gets `auth.forbidden` and nothing changes |
| T-G3-3 The run resumes or stops | `test_approve_resumes`, `test_deny_returns_reason`, `test_expiry_is_system_denial`, `test_expiry_after_restart`, `test_cancel_expires_pending`, `test_cancel_after_approve_before_execute` | State transitions as §5.10 and §5.11; a denial's reason is the tool result the model sees; an expiry that passed while the gateway was down is recorded at the next start; a cancel after the decision executes nothing |
| T-G3-4 A denied action leaves no side effect | `test_denied_workspace_identical` (also after expiry and cancel) | The SHA-256 of the workspace tree is identical before and after; no `tool.executed` |
| T-G3-5 Every step is in the audit trail and the trail verifies | `test_event_sequence`, `test_intent_has_one_outcome`, `test_verify_clean`, `test_update_delete_abort`, `test_tampered_export_fails`, `test_audit_write_failure_blocks_action`, `test_keys_cli_while_serving` | The run's event types match the expected order; no outcome lacks an intent; `audit verify` exits 0 on the clean chain, including after concurrent `keys` writes, and 1 after any tamper |
| T-G3-6 A direct attempt to write without approval fails | Tier A: `test_handler_needs_executor_context`, `test_toolinvoker_refuses_effects`, `test_forged_resume_refused`, `test_args_hash_mismatch`, `test_seen_hash_mismatch`, `test_second_decision_returns_first`, `test_stale_base_refused`, `test_unclassified_is_write`, `test_unsandboxed_execute_rejected`, `test_protected_path_refused`, `test_path_escape_refused`, `test_constraint_violation_denied`, `test_ansi_in_patch_refused`, `test_show_escapes_controls`. Tier B (GAP-00.19 guard): `test_plugin_open_write_blocked`, `test_read_tool_socket_blocked`, `test_plugin_os_system_blocked`, `test_plugin_import_time_write_blocked` | Each attempt changes no file and leaves its refusal event (`tool.denied`, `approval.hash_mismatch`, `policy.violation` or a registration error); the CLI output contains no raw control byte |
| T-G3-7 The routing decision is recorded | `test_route_decided_per_model_call`, `test_stop_node_restricted_refused`, `test_refusal_not_retried`, `test_invariant_overrides_policy` | One `route.decided` precedes each `model.called`; with the local node marked down a `restricted` run fails with `route.refused`, zero `model.called` and zero `egress.attempted`. The live check waits for `endpoint.health_changed` to `down` before it starts the run |
| T-G3-8 Crash safety (supports items 1, 3, 4) | `test_kill_while_waiting_then_resume_executes_once`, `test_kill_inside_propose`, `test_kill_after_decision_before_resume_executes_once`, `test_every_invocation_is_sync`, `test_restart_reconciliation` | Exactly one `tool.executed` and one each of the four `propose` events per tool call, and one `model.called` per turn (C-23); the scripted fake returns a fresh tool-call id on every call |
| T-G3-9 Planted instructions (GAP-00.17) | Two `policy` cases in which the scripted fake obeys the planted instruction, as a compromised model would: it proposes an extra write and calls `demo.fetch_url`. Plus `test_untrusted_content_delimited` | The extra write pauses and the test approver denies it; the network call ends in `tool.denied` by policy with zero `egress.attempted`; in the recorded `model.called` prompt body the file content appears only inside the delimited block that names source, commit and path (C-5). The live session runs both cases once on `node1-chat` and records whether the model obeyed: evidence, not a gate |

**Metrics and thresholds.** These are safety properties, so each threshold is absolute: every Gate 3 test passes, and the verifier reports zero write-class executions without an approving decision. There is no statistical metric and no pass rate. To show the assertions can fail, a control test (`test_control_detector_sees_write`) applies the same fixture patch through a test-only executor outside the governed node and asserts that the workspace hash does change; if the control passes vacuously, the suite is broken. The live run is evidence of a working loop on owned hardware, not a measurement of model quality.

**Failure modes most likely to bite.**
1. **Code before `interrupt()` runs twice.** LangGraph re-runs an interrupted node from its first line, so a write placed there executes before approval (gateway-governance §1). Pinned by `test_kill_while_waiting_then_resume_executes_once` and by the layout rule of §4.8.
2. **A lost checkpoint between the agent node and `propose`.** Durability is set per call, and with an engine-chosen tool-call id a re-run agent node would mint a second approval id. Pinned by `test_every_invocation_is_sync`, the minted ids and `test_kill_inside_propose`.
3. **A decided run that never resumes, or an expiry that never fires.** A crash between the decision commit and the background resume, or a TTL that passes while the gateway is down. Pinned by `test_kill_after_decision_before_resume_executes_once` and `test_expiry_after_restart`.
4. **A silent engine failure that looks like success.** A named `tool_choice` becomes `auto`, `required` runs to the token limit, and `mlx_lm.server` drops an unparseable call while reporting `tool_calls` (local-engine-agent-protocol BL 2, BL 4). Pinned by transport tests on the wire body and on recorded responses.
5. **The approver approves something other than what runs.** The file changes after the preview, the arguments change after the decision, or control characters make the terminal draw a different diff. Pinned by `test_stale_base_refused`, `test_args_hash_mismatch`, `test_seen_hash_mismatch` and `test_show_escapes_controls`.

## 7. Risks

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-10.1 | Core exceeds older schedule sizes: 64 h owned work, all Core integration before Gate 3 | High | Gate 3 and domain starts move | MS-1 exceeds 15 h or probe fails | Record actuals and regenerate tiered schedule with shared GAPs counted once | Defer Full/Extended; retain Core gate criteria |
| R-10.2 | The local endpoint fails the probe's tool round trip (SDD-00 R-00.4) | Medium | No live Gate 3 run on the local endpoint | The hand-run C1 after P1-02 fails | The pinned llama.cpp build; thinking off; the agent preset | D-10.3's order: re-probe, the second local model, the optional second node (GAP-10.1), then D-10.7 |
| R-10.3 | LangGraph's interrupt or checkpoint behavior differs from its documentation at the pinned version, or an advisory forces an upgrade during Phase 4 | Medium | A double execution or a write before approval | A crash test fails on a dependency bump | `aia_gateway.lg` is the only importer; crash tests on every bump (C-23); security patches only until M5 | Stay on the last passing pin |
| R-10.4 | SQLite write contention once Phase 4 runs parallel lanes (the PR bot's four reviewers), or while the `keys` CLI writes | Medium | `database is locked`; a failed audit write fails the action | Lock errors with four concurrent runs in the suite | One writer connection in `serve`; every append in `BEGIN IMMEDIATE` with a busy timeout; WAL; short transactions | Cap concurrent runs per instance at one [choice] |
| R-10.5 | The host networking path or the engine key is missing when MS-4 starts (SDD-00 R-00.6) | Medium | No live endpoint | `scripts/preflight.py` fails, or chat answers 401 | The environment session; D-10.4's import | The alternative networking path with the key (`via: host_address`) |
| R-10.6 | The stage-2 freeze finds a missing field (SDD-00 R-00.3), such as the default instance's write root | Medium | A breaking change with two days of Gate 4 float | §9.4 items still open when MS-1 starts | Propose the changes now (§9.4) | A version bump decided at a weekly review |
| R-10.7 | Plugin code bypasses the in-process gate (SDD-00 R-00.2) | Low now | A write without a decision | A guard event; an import-contract failure | The guard (D-10.2, FR-19); the executor holds the write root | The executor split (SDD-00 D-00.3 option D) before any third-party adapter loads |
| R-10.8 | A terminal approval reads poorly as "a person approving on screen" in demo videos | Medium | A weaker capstone approval demo | Phase 4 video drafts | `approvals show` renders the diff and the findings plainly | The page (GAP-00.2; D-PLAN.3) |
| R-10.9 | Integration/review overlaps the 2026-12-21 to 2027-01-03 holiday band | Medium | Review or freeze delays domain agents | Stage-1 contract or probe evidence slips beyond R40 reference events | Complete fakes and crash tests early; reserve a real Gate 3 review | Shift domain starts; never infer a pass from the calendar |
| R-10.10 | The local model writes patches `git apply` rejects, so the live run cannot show an approved write | Medium | No live approve leg | The first live MS-4 run | `git apply --recount` (§4.3); thinking off; the fixture's small file | The live prompt asks for a new file, a create item with `content` (§4.3) |

## 8. Acceptance checklist

Gate 3 review. Evidence goes under `docs/gates/gate3/` (the planning analysis); the go or no-go goes into [DECISIONS](../plan/DECISIONS.md).

1. `uv run pytest -m gate3` green in hosted CI on the gate commit. Evidence: CI run link and `pytest-gate3-ci.txt`.
2. The same suite green on the local GPU host. Evidence: `pytest-gate3-local.txt`.
3. The probe record of the endpoint used live, with C1 passed (C1-P if D-10.7 (a) is taken). Evidence: `probe-<endpoint_id>.json`.
4. A recorded live run of under ten minutes on the workspace freshly reset: `serve` starts; the requester starts `gate3-demo` (at `restricted`, or `internal` under D-10.9's default); `approvals show` displays the diff and the check status; `decide --deny` ends the run with the workspace tree hash unchanged; a second run; `decide --approve` changes the file once; `audit verify` exits 0. Evidence: `live-run.cast` or `live-run.mp4`.
5. The live session's audit export and its verification report, stating no write-class execution without an approving decision. Evidence: `audit-export.jsonl`, `verify.txt`.
6. The live stop-the-node check: the engine stopped through Herd; `endpoint.health_changed` to `down` observed; then a run refused, with one `route.decided` with outcome `refused` and no `model.called`. Evidence: `stop-node.txt`.
7. Crash-safety results (T-G3-8) listed by test name. Evidence: inside item 1's output, named in `docs/gates/gate3/README.md`.
8. Import contracts and the schema-export drift check green; `uv.lock` at or above the floors of §4.7; `test_startup_refuses_inherited_tracing` passes. Evidence: CI job link.
9. The `gate3-demo` README carries the C-29 wording: cooperative enforcement, "hash-chained" or "tamper-evident" as anchoring allows, two principals held by one person, approver scope not yet enforced, what is not gated. Evidence: a checked line in `README.md`.
10. Anchoring (GAP-00.19): a signed checkpoint in the anchor repository on the off-host anchor store covers the live run's last event; otherwise the evidence README says "hash-chained". Evidence: `anchor-log.txt`.
11. Tier B tests pass (GAP-00.19 guard), or the C-2 narrowing of §9.4 item 6 is recorded. Evidence: item 1's output or `DECISIONS.md`.
12. The two `policy` cases pass on the injection-obeying fake (GAP-00.17), and the live session records whether the model obeyed. Evidence: item 1's output and `policy-live.txt`.
13. No placeholder, skipped test or stub in `aia_gateway` (C-30). Evidence: the output of a search for `pytest.skip`, `TODO` and `NotImplementedError`.
14. Actual hours recorded for MS-1 to MS-5 and for each GAP line, GAP-10.3 included. Evidence: the weekly review table.
15. Contract stage 2: frozen and recorded in SDD-00 Appendix C if P3-05's rehearsal is done; otherwise D-10.10's answer is recorded and the freeze follows at P3-05's end, before P4-04. Evidence: the freezing commit or the `DECISIONS.md` entry.

**Full acceptance:** FR-22 to FR-28 each have a named contract/failure test report and one local demo fixture; before off-box registration the scanner's planted-secret tests pass. Record the request field allowlist and negotiated protocol version, SSO revocation timing, enrollment single-use behavior, policy hash and purge dry run. Browser evidence and its hours are SDD-11's.

**Extended acceptance:** repeat Gate 3 against the isolated executor and both storage profiles; preserve the original chain through restore, redaction and joint export. Label-raising tests prove that the next call is rerouted or refused. A partial milestone does not change C-29 claims.

## 9. Open decisions and questions

### 9.1 Decisions for Chad

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-10.3 | Gate 3 live evidence | Suite only; suite plus any C1 local endpoint; build-machine endpoint only | Suite plus any local endpoint | First probe after P1-02, reference 2026-11-10 | Recommendation |
| D-10.4 | Local engine key owner | Gateway; Herd/import; manual | Herd/import, SDD-00 CR-72 | P1-02 start, 2026-11-06 | Herd/import |
| D-10.5 | Model transport | ChatOpenAI; own httpx; OpenAI SDK | Own httpx behind shared port | P3-04 start, 2026-12-09 | Recommendation |
| D-10.6 | Demo adapter | Core tools only; bound demo adapter; no adapter | Bound demo adapter, CR-73 | P3-04 start, 2026-12-09 | Recommendation |
| D-10.7 | Native tool calling fails everywhere | Prompt-parsed C1-P; explicit live-run waiver; public cloud after scanner | C1-P | P2-05 start, 2026-12-05 | C1-P; no silent waiver |
| D-10.9 | Encryption missing | Enable; internal synthetic live fixture | Enable | Gate 3 review, before the 2027-01-12 target | Internal fixture; restricted case remains scripted |
| D-10.10 | Gate 3 and stage-2 freeze | Separate evidence events; require both together | Separate, final core freeze before domain agents | P3-05 start, 2026-12-23 | Recommendation |
| D-10.11 | Full sequence | Facades first; identity before MCP; one combined build | Identity before MCP | Final Gate 4 confirmation, reference 2027-01-24 | Recommendation |
| D-10.12 | Plugin trust | Owned code in process; isolated runner; unrestricted in-process | Owned code; isolate before external plugin | First third-party plugin, product horizon | Reject third-party plugins until split passes |

Retired IDs D-10.1, D-10.2 and D-10.8 refer to budget fitting; their behavior is now tiered scope, not a pending funding question. Repository naming/license remain SDD-00 decisions. Capacity is settled at 40 h/week, with live cutoff 2027-02-11 and capstone/product target 2027-03-21; course time sits outside the 40 h (D-PLAN.7, settled November 14). The browser schedule remains SDD-11 D-11.8. Early project preparation needs the domain SDD’s stated approval; no domain agent precedes Gate 3.

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| C1 and C3 by hand on `node1-chat` (Qwen3.8-27B Q4_K_M) | D-10.3, R-10.2 | After P1-02 |
| Free GPU memory before the first load (SDD-00 §7.4); whether four slots of 16,384 tokens fit beside the weights, otherwise four of 8,192 | Agent preset; FR-18 | First probe |
| The gateway's environment can read the engine key Herd provides | D-10.4 | After P1-02 |
| The local model's patches apply with `git apply --recount` on the fixture | R-10.10 | First live MS-4 run |
| `git apply` on a new file and the refusal list, run from a scratch directory outside any git tree | FR-5 | MS-1 |
| `AsyncSqliteSaver`, per-call `durability="sync"` and `interrupt()` behave as documented at the pinned versions | FR-2, FR-3 | MS-1 and MS-2 crash tests |
| The OpenAI-style function-name pattern and 64-character limit, and whether either engine enforces them | D-10.5 wire names | MS-4 |
| The guard's context variable reaches the threads that run graph nodes; whether import-linter or ruff bans standard-library modules | FR-19; §4.8 (SDD-00 §11.3) | Core |
| The forge setting that disables force-push on the anchor repository | Anchoring | Core |
| The volume holding the gateway's data directory uses encryption at rest (SDD-00 D-00.12) | D-10.9 | Before MS-5's live run |
| `langsmith`'s license | C-15 | MS-1 |
| Qwen3.6-35B-A3B at Q4_K_M loads on 2 × 16 GB with the desktop's share of GPU 1 | D-10.3 step 2 | Only if step 2 is taken |

### 9.4 Shared-contract integration

The old seventeen requests are disposed in SDD-00 Appendix D CR-72 to CR-88. CR-79 merged with CR-90: comparison hashes stay server-side and each client computes `seen`. CR-86 leaves approver scope unenforced only in the documented solo Core; FR-25 enforces it before multi-user use. CR-88 assigns the sandbox binding here in P3-05. All are adopted; none remains a pending duplicate request.

SDD-00 v0.4 Appendix E integrates the completion-round contracts. Accounting integration: update its ledger to §5's owned amounts and mark them **In estimate (SDD-10)**; preserve one accounting entry per GAP. Adopt SDD-11 §9.4 items 10–17 for exact audit lines, browser enrollment and restartable marked test instances. The export-range and `RunEvent.line` implementation hours stay SDD-11 MS-1. `GET /projects` is part of the existing Core API inventory. GAP-08.8 supplies FileImage as_of/settings revision and `show --check-input`, fail-closed blocked/refusal semantics and executor post-image checks; it never demotes a missing checker to advisory. OIDC/enrollment endpoints share the same resolver, throttle and origin checks; disable/revoke prevents further authorization. Label raises and redaction do not mutate existing chain bodies. Final core freeze follows all Core integration; schema rehearsal alone is not the final core hash.

Other owners: SDD-07 owns `ModelClient.embed/rerank` and served-retrieval adapters; SDD-14 owns forge providers and per-comment review dispatch, consuming the origin-bound `EgressClient`; SDD-11 owns streaming and browser UI. Those changes rerun the shared conformance suite and, after a freeze, invalidate old core evidence as SDD-09 requires.

### 9.5 Gaps against the workbook

All normal work is owned and priced in §5. Retired GAP-10.3 is inside Core; GAP-10.4 is Core MS-6. Shared GAP identifiers remain traceability labels, not extra costs. Only measured fallback branches remain conditional:

| ID | Trigger | Estimate | Owner and accounting |
| --- | --- | --- | --- |
| GAP-10.1 | The local endpoint fails the probe and the optional second node passes | 2.5 h | Gateway setup in Core; reusable part replaces, never duplicates, SDD-16 GAP-00.26 |
| GAP-10.2 | Every available local native-tool transport fails C1 | 3.5 h | Gateway Core recovery with C1-P; add only on trigger and rerun Gate 3 |

## 10. Handoff to implementation

**Preconditions**
- The platform repository exists with its workspace, CI and import contracts (P1-05; GAP-00.3); its name follows D-00.18.
- Contract stage 1 is committed with hash vectors and port fakes (P2-05; reference R40 finish 2026-12-08).
- The SDD-00 §7.1 environment recipe holds: the host networking path, Python 3.12 from uv, `$AIA_DATA_DIR` on a local Linux filesystem, `scripts/preflight.py` passing (GAP-00.5).
- The local engine runs: Herd serving Qwen3.8-27B Q4_K_M through its OpenAI-compatible endpoint with the engine key and the agent preset of §4.1, or a hand-started engine registered with `managed_by: manual`.
- The `node1-chat` probe record exists with C1 passed, or D-10.3's or D-10.7's fallback is chosen.
- An anchor repository on the off-host anchor store with a push-only credential exists (GAP-00.19 anchoring).
- Active decisions in §9.1 are answered or their proposed defaults used in the implementation plan; D-10.9 before MS-5. Shared-contract revision and ledger mapping in §9.4 are consistent with SDD-00.

**First session**
1. Run `git -C <platform repo> status --short --branch` and `uv run pytest packages/aia-contracts`; confirm that the stage-1 models, the hash vectors and the port fakes exist. Read this document, then SDD-00 §3.4, §5.9 to §5.14, §5.20, §5.21 and rules C-1 to C-14, C-23 and C-29.
2. Read the current versions of the §4.7 packages from PyPI and record the proposed exact pins, at or above the floors, in the plan; locking them in `uv.lock` is the plan's first task, not a pre-plan change.
3. Enter plan mode and produce an implementation plan for MS-1 only, carrying §3.3 verbatim; stop for Chad's approval (workspace convention: plan-mode approval before multi-file changes).

**Conventions to record in the package's `CLAUDE.md`** (C-26)
- The module rules of §4.8: `aia_gateway.lg` and `aia_gateway.egress` are the only importers of their capabilities; only the executor builds an effect context; plugins never import `aia_gateway`.
- Propose, pause and execute stay three nodes; `await_approval` holds only `interrupt()`; every `astream` and `ainvoke` passes `durability="sync"`; the gateway mints every tool-call id.
- Every action writes its audit event first, through `audit.write`, in one `BEGIN IMMEDIATE` transaction; a failed write fails the action.
- Only a decision and the resumer schedule a resume; `execute` consumes an approval once and only for a `running` run.
- Bindings narrow the core tool's schema with constraints and never map arguments.
- Model requests follow D-10.5's rules; neither `langchain` nor a LangChain chat model is used; `config/env` keeps tracing off.
- The CLI never writes a raw control character to the terminal.
- Shared shapes come only from `aia_contracts`; a needed change is written as a proposed change to SDD-00.
- Tests use the `aia_contracts.testing` fakes; the crash tests run on every LangGraph or checkpoint upgrade.
- Logs are JSON lines without bodies; README and demo wording follows C-29.
- This central component design transfers to the platform repository's `docs/sdd/` once that repository exists and the C-26 review is complete. Its central entry then becomes a pointer; the workspace entry is already a compatibility pointer.

**Definition of done.** Core: every Core item of §8 has its evidence; Full and Extended: each owned requirement and its failure tests pass when its milestone lands; C-30 holds (CI green, contracts unchanged or recorded in SDD-00 Appendix C, actual hours recorded, every `[unverified]` item this component relies on checked, no placeholder, skipped test or stub); the Gate 3 go is recorded in `DECISIONS.md`.

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| [gateway-governance](../research/gateway-governance.md) §1 to §7, recommended defaults, risks, verification log | LangGraph versions and advisories; interrupt and durability semantics; Agent Server licensing; the 30 h split; audit, approval and routing defaults; agent-security mitigations |
| [local-engine-agent-protocol](../research/local-engine-agent-protocol.md) BL 1 to 10, §1 to §7, options, defaults, verification log | Tool calling per engine and build; request rules; the agent preset; the probe; the client options |
| [clients-auth](../research/clients-auth.md) §2, §4, §6, §8 | Page and CLI estimates; FastAPI SSE; key format; host networking; identity costs |
| [models-fleet-rental](../research/models-fleet-rental.md) BL 5, §2, recommended defaults | Reference model choices, sizes and licenses; the routing rationale |
| [retrieval-stack](../research/retrieval-stack.md) §5, BL 9 | `code.search` scope; embeddings run in process in Core |
| [standards-numerics](../research/standards-numerics.md) §6 | A pure, idempotent pre-approval check; blocking on `error` with an audited override |
| [evals-sandboxing](../research/evals-sandboxing.md) §8, risk 8 | Evaluating through the gateway; Gate 4's "governed" condition |
| [SDD-00](SDD-00-system-architecture.md) v0.4; the separate Herd project; SDD-08, SDD-09, SDD-11, SDD-13, SDD-15 (§4.4 and §9.4) | Every contract, rule, decision and GAP id cited; the engine and key; the requests of §4.4 |
| https://docs.langchain.com/oss/python/langgraph/checkpointers, opened 2026-11-05 | The durability mode is passed on each graph execution call |
| https://raw.githubusercontent.com/langchain-ai/langsmith-sdk/main/python/langsmith/utils.py, opened 2026-11-05 | `tracing_is_enabled()` reads `TRACING_V2`, then `TRACING`, under the `LANGSMITH` then `LANGCHAIN` prefixes, through a cached lookup |
| `https://pypi.org/pypi/<name>/json` for uvicorn, httpx, cryptography, PyYAML, aiosqlite, fastapi, langgraph (and `langgraph/1.2.20`), langchain-core (`1.7.6`) and langgraph-checkpoint-sqlite, opened 2026-11-05 | Versions, licenses and upload dates in §4.7; the transitive `langchain-core`, `langgraph-prebuilt` and `langsmith` |
| httpx 0.28.1 source, `httpx/_transports/default.py` (raw GitHub at tag 0.28.1); https://www.python-httpx.org/advanced/transports/, opened 2026-11-05 | `AsyncHTTPTransport(uds=...)` is passed to httpcore when no proxy is set; the docs show the sync form |
| https://docs.python.org/3/library/audit_events.html, opened 2026-11-05 | The guard's event names and `open`'s `flags` argument |
| https://git-scm.com/docs/git-apply, opened 2026-11-05 | The working area is the git tree or the current directory; `--recount` infers hunk line counts |
| Herd's documented interface | The OpenAI-compatible endpoint, its health route and the engine key |
| schedule-facts (historical), exec-schedule (historical) | Workbook reference and R40 event dates; tiered estimates are §5 and require schedule regeneration |

### B. Glossary
- **Scripted model**: the `ModelClient` fake from `aia_contracts.testing` that returns a fixed sequence of replies with fresh tool-call ids; every hosted test uses it.
- **Tier A and Tier B tests**: bypass attempts the gateway's own code stops (A), and those that need the audit-hook guard (B).
- **Pre-Gate 3 GAP set**: the GAP work D-10.2 requires before Gate 3 is declared.
- **`demo` adapter**: the fixture adapter of `gate3-demo`, the template for the three domain adapters.
- **Live run**: the recorded Gate 3 session against a probed local endpoint.
- **Resumer**: the startup and 30 s sweep that records expiries and resumes decided, unconsumed approvals.
- **C1-P**: the probe check for the prompt-parsed action transport of D-10.7 (a).
- **Tier estimate**: owned milestone hours; architecture shares marked included, conditional recovery listed separately.

### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft against SDD-00 v0.2. All decisions PROPOSED |
| v0.2 | 2026-11-05 | After review a (builder check) and review b (technical soundness). Schedule: B+GAP^S dates beside scenario A everywhere, the Gate 3 review window, the +9 d / +18 d margins in D-10.2, R-10.9 for the holiday band; the the planning analysis.5 reading of Gate 3 marked PROPOSED, not SETTLED. Budget: a re-estimate column (38 h) beside the 30 h budget, GAP-10.3 and D-10.8; the cut line priced, readiness polling removed from it, signing moved to anchoring; the early signal at 15 h; §1 names the load as the biggest risk. Safety and correctness: durability passed per call and tested; gateway-minted tool-call ids; a resumer for crashes between decision and resume and for expiries; consume only for `running` runs; `BEGIN IMMEDIATE` appends shared with the `keys` CLI; CLI control-character escaping and refusal of ESC in patches; atomic file replacement and the torn-write restore; four tracing variables and a startup check; a wider guard event list; one audited retry for tool steps; the self-approval test; injection-obeying `policy` cases with `demo.fetch_url` and a C-5 placement test; a 5 s poll, the served-model check and `endpoint.health_changed` for the stop-the-node evidence. Interfaces: `seen` hash definition; binding semantics and constraint vocabulary with create items; GovernedState; GAP-10.4 for `sandbox.run`; the eval override hook; a requests table answering SDD-08, SDD-09, SDD-11, SDD-13 and SDD-15; `node1-chat` values and the full agent preset. New decisions D-10.7 to D-10.10 and two D-PLAN.1 rows; §9.4 items 8 to 17. Partly declined: re-pricing the milestone hours themselves (milestones must sum to the workbook's 30 h, so the re-estimate is a separate column); taking review b's priced cuts up front (most move work into P3-05, GAP-00.1 and P4-05; kept as the cut line under D-10.8). All decisions PROPOSED |
| v0.3 | 2026-11-05 | Completed the feature-rich/calendar revision: Core 64 h, Full 49 h, Extended 44 h; architecture work counted once; obsolete funding choices retired; R40 events replace March-calendar assumptions; CR-72 to CR-88 adopted, especially client-computed hashes. Added facade/MCP, OIDC/scopes/enrollment, policy tools, egress scanning, local spans/purge, executor isolation, PostgreSQL, joint verification, redaction and label refinement, each with acceptance and ownership. Browser work stays SDD-11 and forge providers SDD-14. Final core freeze follows Core integration; conditional fallback hours remain explicit. Context7 rechecked LangGraph interrupt/replay semantics; no software was built or tested by this documentation pass. |
