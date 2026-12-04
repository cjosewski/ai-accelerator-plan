# Governance gateway: LangGraph HITL, audit trail, routing policy, agent security — research brief
_Feeds: SDD-10, SDD-00 and the separate Herd project. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions: every recommendation is `PROPOSED` (Chad decides). `[unverified]` marks a claim not confirmed against a primary source. "Secondary" marks a claim taken from a non-primary page. Version numbers are from PyPI or GitHub on 2026-11-05.

## Bottom line

1. **LangGraph is `langgraph` 1.2.20 (released 2026-11-05), MIT, Python >= 3.10.** `langchain` 1.4.9 pins `langgraph>=1.2.12,<1.3.0`, so the two upgrade together. 1.x is the LTS line and stays ACTIVE until 2.0; no 2.0 date is published. Pin exact versions in a hash-locked lockfile when P3-03 starts (2027-01-10) and take only security patches until M5.
2. **The HITL primitive is `interrupt()` plus `Command(resume=...)`, which requires a checkpointer and a `thread_id`.** The docs say static interrupts (`interrupt_before` / `interrupt_after`) "are not recommended for human-in-the-loop workflows". On resume the interrupted node re-runs from its first line, so the write must live in a separate node after the approval node. For `create_agent` agents the packaged form is `HumanInTheLoopMiddleware` (`approve` / `edit` / `reject` / `respond`).
3. **The gateway has to be its own FastAPI service on the MIT library.** LangChain's server product (Agent Server, `langgraph-api`, Elastic-2.0) needs a license key, PostgreSQL, Redis, and egress to `beacon.langchain.com` for license verification unless run air-gapped. That conflicts with the on-prem-first rule.
4. **Exposure: build (A) a run/thread API with SSE and an approvals API as the Gate 3 surface, plus (B) a thin OpenAI-compatible pass-through for audit and routing.** (B) cannot hold an external coding agent's writes, because those tools run on the agent's side. Only (C), an MCP facade offering governed tools, can gate writes made by OpenHands, goose or Continue; it does not fit in 30 h and belongs on the roadmap. (D) LiteLLM is not needed to route across a few local engine endpoints.
5. **Audit trail: one append-only event table with a SHA-256 hash chain, the gateway's own schema, SQLite in WAL mode for v1 and Postgres as the enterprise path.** Store payload hashes in the chain and payload bodies in a separate, retention-controlled table. Ship a signed chain checkpoint, a JSONL export and a verify command.
6. **An audit log is not a trace.** The OpenTelemetry GenAI semantic conventions are still at status "Development" and moved to a new repository that has no tagged release. Emit OTel spans as an optional extra; never derive the audit record from them. Self-hosted Langfuse (MIT core; its Audit Logs, Data Retention Policies and Server-Side Data Masking need an enterprise key) or Arize Phoenix (Elastic-2.0) are the optional trace viewers.
7. **HITL gate: classify every tool call (read / write / execute / network / spend), default-deny everything that is not a read, and bind each approval to a hash of the exact arguments.** Decisions are single-use, expire, and are recorded with the approver identity. Precedents: Claude Code permission rules (deny, then ask, then allow), OpenHands `ConfirmRisky`, AG-UI interrupts, MCP elicitation.
8. **Routing policy: YAML rules evaluated in Python inside the gateway, fail closed.** A restricted request with no healthy local node is refused and audited; it never falls back to cloud. OPA (v1.22.1, Apache-2.0, CNCF graduated) and Cedar (`cedarpy` 4.12.2) are the enterprise path behind the same decision interface. The gateway authenticates clients and treats the engine as an internal endpoint, so "clients never reach the model directly" also depends on network controls around that endpoint.
9. **Security baseline: OWASP Top 10 for LLM Applications 2025 and OWASP Top 10 for Agentic Applications 2026.** LangGraph itself published 13 security advisories between 2025-10-29 and 2026-10-21, several in checkpoint deserialization and the SQLite checkpointer; minimum safe versions today are `langgraph` 1.2.14, `langgraph-checkpoint` 4.1.1, `langgraph-checkpoint-sqlite` 3.1.2, `langgraph-checkpoint-postgres` 3.1.3. LiteLLM 1.82.7 and 1.82.8 on PyPI were malicious (March 2026).
10. **For a US civil, structural or GIS firm the two frameworks that matter most are (a) state licensing-board "responsible charge" rules, with NCEES Position Statement 6.10 (adopted 2025) and the North Carolina board's AI guidelines (2025-07-16) as the clearest texts, and (b) NIST AI RMF 1.0 with the Generative AI Profile (NIST AI 600-1).** Firms with federal or defense work add NIST SP 800-171 / CMMC (CMMC Phase 2 is reported suspended since 2026-07-13; see question 7). ISO/IEC 42001, the EU AI Act and SOC 2 are reference mappings.

## Findings

### 1. LangGraph in November 2026

**Versions and licenses** (PyPI JSON API, 2026-11-05):

| Package | Latest | Released | License | Notes |
| --- | --- | --- | --- | --- |
| [`langgraph`](https://pypi.org/project/langgraph/) | 1.2.20 | 2026-11-05 | MIT | Python >= 3.10. 1.0.0 on 2025-10-17, 1.1.0 on 2026-03-10, 1.2.0 on 2026-05-12. Six patch releases between 2026-10-12 and 2026-11-05 |
| [`langchain`](https://pypi.org/project/langchain/) | 1.4.9 | 2026-11-04 | MIT | Requires `langgraph>=1.2.12,<1.3.0`. Home of `create_agent` and agent middleware |
| [`langgraph-checkpoint`](https://pypi.org/project/langgraph-checkpoint/) | 4.3.1 | 2026-10-26 | MIT | Base interface, `InMemorySaver`, serializer. 4.0.0 on 2026-01-12 |
| [`langgraph-checkpoint-sqlite`](https://pypi.org/project/langgraph-checkpoint-sqlite/) | 3.1.3 | 2026-10-30 | MIT | `SqliteSaver`, `AsyncSqliteSaver` |
| [`langgraph-checkpoint-postgres`](https://pypi.org/project/langgraph-checkpoint-postgres/) | 3.2.0 | 2026-10-14 | MIT | `PostgresSaver`, `AsyncPostgresSaver` |
| [`langgraph-prebuilt`](https://pypi.org/project/langgraph-prebuilt/) | 1.1.1 | 2026-10-15 | MIT | Tool node and legacy prebuilts |
| [`langgraph-api`](https://pypi.org/project/langgraph-api/) | 0.17.1 | 2026-11-03 | Elastic-2.0 | The Agent Server runtime. Not open source |
| [`langgraph-supervisor`](https://pypi.org/project/langgraph-supervisor/) | 0.0.31 | 2025-11-19 | MIT | No release in almost 12 months |
| [`langgraph-swarm`](https://pypi.org/project/langgraph-swarm/) | 0.1.0 | 2025-12-04 | MIT | No release in 11 months |

The repository license is MIT ([LICENSE](https://github.com/langchain-ai/langgraph/blob/main/LICENSE)). The monorepo's `libs/` holds `checkpoint`, `checkpoint-postgres`, `checkpoint-sqlite`, `checkpoint-conformance`, `cli`, `langgraph`, `prebuilt`, `sdk-js`, `sdk-py` (GitHub contents API).

**Human-in-the-loop** ([Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)):

- `interrupt(value)` pauses inside a node; `value` must be JSON-serializable and is surfaced to the caller. The graph resumes when invoked with `Command(resume=...)` on the same `thread_id`; the resume value becomes the return value of `interrupt()`. Both are imported from `langgraph.types` (`from langgraph.types import Command, interrupt`).
- Requirements, quoted: "A **checkpointer** to persist the graph state (use a durable checkpointer in production)" and "A **thread ID** in your config".
- With `invoke()` the payloads appear under `__interrupt__`; with event streaming they appear on `stream.interrupts` and `stream.interrupted` is `True`.
- `interrupt()` accepts an optional `response_schema` (Pydantic, `TypedDict`, dataclass are validated; a raw JSON Schema dict is exposed but not validated).
- Rules that shape the design: on resume the node restarts from its beginning ("any code before the interrupt runs again"); interrupt matching inside a node is index-based, so the order of `interrupt()` calls must be deterministic; do not wrap `interrupt()` in a bare `try/except`; side effects before an interrupt "should (ideally) be idempotent"; avoid `while True` + `interrupt()` loops inside one node.
- Parallel branches that interrupt together are resumed with `Command(resume={interrupt_id: value, ...})`.
- Static interrupts (`interrupt_before`, `interrupt_after`, at compile time or run time) are resumed by passing `None` as input. The page states: "Static interrupts are not recommended for human-in-the-loop workflows."

**Tool-call interception** ([Human-in-the-loop middleware](https://docs.langchain.com/oss/python/langchain/human-in-the-loop), [Custom middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom), [LangGraph v1 notes](https://docs.langchain.com/oss/python/releases/langgraph-v1)):

- `langgraph.prebuilt.create_react_agent` is deprecated in favor of `langchain.agents.create_agent`, which takes a `middleware` list.
- `HumanInTheLoopMiddleware` (from `langchain.agents.middleware`): `interrupt_on` maps tool names to `True`, `False` or an `InterruptOnConfig` with `allowed_decisions` (any of `approve`, `edit`, `reject`, `respond`), `description` (string or callable) and `when` (a predicate over `ToolCallRequest`; needs `langchain>=1.3.3`). The `when` predicate runs again when the agent resumes and must return the same result for the same call: if it returns `False` on resume "the tool runs and the reviewer's answer is ignored, even a `reject`", so a predicate may depend only on the call's arguments and on policy that cannot change while an approval is pending. `interrupt_mode` is `"batched"` (default: one interrupt per model turn listing every gated call) or `"per_call"` (needs `langchain>=1.4.6`). `description_prefix` defaults to "Tool execution requires approval".
- Batched interrupt payload: `action_requests` (each `name`, `args`, `description`) and `review_configs` (each `action_name`, `allowed_decisions`). Resume with `Command(resume={"decisions": [{"type": "approve"}]})`; "The order of decisions must match the order of actions in the interrupt request."
- Per-call payload: `type: "tool_approval"`, `tool_call_id`, `name`, `args`, `description`, `response_schema`; resume with a dict keyed by interrupt id.
- `edit` runs the call with `edited_action` (`name`, `args`). `reject` skips the call and hands the model a synthesized error tool result. `respond` returns a message as the tool result without running the tool; the docs warn "Do not use `respond` to deny side-effecting tools."
- Custom middleware hooks: node-style `before_agent`, `before_model`, `after_model`, `after_agent`; wrap-style `wrap_model_call(request: ModelRequest, handler)` and `wrap_tool_call(request: ToolCallRequest, handler)`, where the handler may be called zero times (short-circuit), once, or several times (retry). `ToolCallRequest` is imported from `langchain.tools.tool_node` (the HITL page imports the same name from `langchain.agents.middleware`). `before_*` run first to last, `wrap_*` nest (first middleware outermost), `after_*` run last to first. This is where audit emission, policy evaluation and standards-check attachment plug in for `create_agent` agents.
- Guardrail middleware ([Guardrails](https://docs.langchain.com/oss/python/langchain/guardrails)): `PIIMiddleware(pii_type, strategy="redact"|"mask"|"hash"|"block", detector=..., apply_to_input, apply_to_output, apply_to_tool_results)`; built-in types `email`, `credit_card`, `ip`, `mac_address`, `url`.

**Persistence** ([Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers), [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)):

- A checkpoint is the state of a thread at a point in time, written at super-step boundaries. A thread is addressed by `{"configurable": {"thread_id": ...}}`.
- Documented suitability: `langgraph-checkpoint-sqlite` is "Ideal for experimentation and local workflows"; `langgraph-checkpoint-postgres` is "Ideal for using in production"; `InMemorySaver` loses state on restart. Postgres `thread_id` values must stay under 255 characters.
- `checkpointer.setup()` creates the tables. `get_state`, `get_state_history`, `update_state` (creates a new checkpoint, never edits one), replay and fork are available on any checkpointed graph.
- `delete_thread` / `adelete_thread` are base-contract methods; `aprune` (thread history pruning) is an optional extended capability. The docs advise pruning because checkpoints accumulate.
- Encryption at rest: pass an `EncryptedSerializer` as `serde` (`from_pycryptodome_aes()` reads the key from the environment); custom schemes implement `CipherProtocol`.
- The default `JsonPlusSerializer` uses ormsgpack; `pickle_fallback=True` exists and should stay off (see the deserialization advisories under question 6).
- A conformance suite, `langgraph-checkpoint-conformance` 0.0.2, validates custom checkpointers.

**Durable execution and recovery** ([Checkpointers, durability modes](https://docs.langchain.com/oss/python/langgraph/checkpointers), [Fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)):

- `durability=` on `invoke`/`stream`: `"exit"` (persist only when the run exits), `"async"` (persist while the next step runs; small loss window), `"sync"` (persist before the next step starts). The page does not state the default; the source does: `durability` "defaults to `"async"`" ([`pregel/main.py`](https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/pregel/main.py), `main` branch, docstrings of `stream` and `astream`). The fault-tolerance page says an idempotency key persisted in its own node before a side effect survives a crash only "if the intervening checkpoint is durable. Use sync durability for that pattern", which is the pattern proposed under question 4.
- After a crash, resume with `invoke(None, config)` on the same thread; nodes that completed in the failed super-step are not re-run (their pending writes are stored).
- Node execution is at-least-once. The docs' guidance: derive a stable idempotency key from durable state, persist it before the side effect, and move non-idempotent side effects out of retryable nodes.
- `RetryPolicy` (`max_attempts` 3, `initial_interval` 0.5 s, `backoff_factor` 2.0, `max_interval` 128 s, `jitter` True). Per-node `timeout=` (async nodes only), `error_handler=` and graceful drain (`RunControl.request_drain()`) all require `langgraph>=1.2`. "`interrupt()` raised inside a node is **not** routed to the error handler."

**Streaming** ([Streaming](https://docs.langchain.com/oss/python/langgraph/streaming)): modes `values`, `updates`, `messages`, `custom`, `checkpoints`, `tasks`, `debug`. `version="v1"` is still the default output shape; `version="v2"` (needs LangGraph 1.1) returns uniform `StreamPart` dicts (`type`, `ns`, `data`); `stream_events(..., version="v3")` (introduced in 1.2) is the recommended typed API with `stream.messages`, `stream.values`, `stream.subgraphs`, `stream.interrupts`. `invoke(..., version="v2")` returns a `GraphOutput`; dict-style access on that object (including `result["__interrupt__"]`) is deprecated in favor of `.value` and `.interrupts`. With the default v1 `invoke()` the result is a plain dict and `result["__interrupt__"]` remains the documented form. `get_stream_writer()` (from `langgraph.config`) emits custom events.

**Subgraphs and multi-agent** ([Subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs), [Multi-agent](https://docs.langchain.com/oss/python/langchain/multi-agent/index)): a subgraph compiled with `checkpointer=None` (default) inherits the parent's checkpointer per invocation; `True` keeps per-thread state (no parallel tool calls); `False` disables pause and resume. "Interrupts still propagate to the top-level graph regardless of nesting." The current docs describe five patterns (subagents, handoffs, skills, router, custom workflow) and do not mention `langgraph-supervisor` or `langgraph-swarm`. For the PR Review Bot (SDD-14) that means: build the sub-agents as subgraphs or as subagent tools, not on the supervisor package.

**Open versus commercial** ([LangSmith deployments](https://docs.langchain.com/langsmith/deployments), [Standalone server](https://docs.langchain.com/langsmith/deploy-standalone-server)):

| Piece | License / plan | Self-hostable offline? |
| --- | --- | --- |
| `langgraph`, checkpointers, `langchain` middleware | MIT | Yes |
| Agent Server standalone (`langgraph-api`) | Elastic-2.0; needs `LANGGRAPH_CLOUD_LICENSE_KEY` ("LangSmith license key"), `LANGSMITH_API_KEY`, PostgreSQL, Redis | Only in air-gapped mode; otherwise "Egress to `https://beacon.langchain.com` ... is required for license verification and usage reporting" |
| Self-hosted with control plane | "Requires the Enterprise plan with LangSmith Deployment enabled" | Kubernetes |
| Cloud | "Requires a Plus plan or above" | No |
| LangSmith tracing | Hosted by default; self-hosted is an enterprise product | Keep tracing to LangSmith disabled in the gateway. The docs enable it with `LANGSMITH_TRACING=true` plus `LANGSMITH_API_KEY` ([Trace with LangGraph](https://docs.langchain.com/langsmith/trace-with-langgraph)); set `LANGSMITH_TRACING=false` and provide no key. That tracing is off when the variable is unset is `[unverified]` |
| `langgraph dev` local server (`pip install "langgraph-cli[inmem]"`, [Local server](https://docs.langchain.com/langsmith/local-server)) | `langgraph-cli` is MIT; its `inmem` extra installs `langgraph-api` and `langgraph-runtime-inmem`, both Elastic-2.0 (PyPI metadata) | Runs locally. A development aid at most, not a component to ship; whether it needs a key or egress is `[unverified]` |

Agent Server's features (assistants, threads, runs, an MCP endpoint, "Human-in-the-loop over MCP") are useful as design precedents only.

**Stability and breaking-change risk** ([Versioning](https://docs.langchain.com/oss/python/versioning), [Releases](https://github.com/langchain-ai/langgraph/releases)):

- Policy: semantic versioning; "We maintain backward compatibility for stable features and only introduce breaking changes in major releases"; LangChain 1.0 and LangGraph 1.0 are LTS; 1.x "will remain in ACTIVE status until version 2.0 is released", then at least one year of maintenance. LangGraph 0.4 is in maintenance "until December 2026". No 2.0 date is given.
- Observed: two minors in seven months added APIs (stream `v2`, event streaming `v3`, timeouts, error handlers) without removals. Patch releases do change behavior: 1.2.18 changed `DeltaChannel` to snapshot every 100 updates instead of 1000.
- APIs the gateway should avoid from day one: `create_react_agent` (deprecated), dict access on `GraphOutput` (deprecated), static interrupts for HITL ("not recommended" in the docs; not deprecated).
- `langchain` caps `langgraph` below the next minor, so a LangGraph 1.3 release between now and March 2027 forces a paired upgrade.
- Pinning strategy (`PROPOSED`): `uv` lockfile with hashes; exact pins chosen on the first day of P3-03; one adapter module that is the only importer of `interrupt`, `Command`, the checkpointer and middleware classes; a contract test suite (interrupt, restart process, resume, verify single execution of the write) that runs on every dependency bump; security patches only until M5; subscribe to the repository's security advisories.

### 2. How the gateway is exposed

Facts that constrain the choice:

- Werd (P3-06) is specified as a "thin client over the gateway API (chat + approval surface)" (the workbook), so a run API with streaming and an approvals API must exist regardless.
- Coding agents and IDE plugins speak the OpenAI chat-completions protocol to a configurable base URL: Continue uses `provider: openai` with `apiBase` and calls `/chat/completions` (and `/responses` for some model families unless `useResponsesApi: false`) ([Continue docs](https://docs.continue.dev/customize/model-providers/top-level/openai)); goose uses `OPENAI_HOST` and `OPENAI_BASE_PATH` or a declarative custom provider and "relies heavily on tool calling" ([goose docs](https://goose-docs.ai/docs/getting-started/providers)); aider uses `OPENAI_API_BASE` with `--model openai/<name>` ([aider docs](https://aider.chat/docs/llms/openai-compat.html)); OpenHands sets `Base URL` and `openai/<model-name>` and "uses LiteLLM to make calls" ([OpenHands docs](https://docs.openhands.dev/openhands/usage/llms/openai-llms)).
- The chat-completions protocol has no pause-and-resume primitive `[analysis, not a sourced claim]`. The closest precedent is OpenAI's Responses API, where a gated MCP tool call returns an `mcp_approval_request` output item and the client continues with an `mcp_approval_response` item (`approval_request_id`, `approve`) and `previous_response_id` ([OpenAI docs](https://developers.openai.com/api/docs/guides/tools-connectors-mcp)). Only clients that implement those items can use it.
- When an external agent uses the gateway as its model, the agent's file-edit and shell tools execute inside the agent process. The gateway sees prompts, completions and proposed tool calls, but it does not execute them and cannot stop them. A facade of type (B) therefore delivers audit and routing, not HITL on writes.
- MCP revision `2026-07-28` (latest; [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog)) made the protocol stateless (no `initialize` handshake, no `Mcp-Session-Id`) and replaced server-initiated requests with Multi Round-Trip Requests: a tool returns `resultType: "input_required"` with `inputRequests` (for example `elicitation/create` in form or URL mode) and the client retries the same call with `inputResponses` and an opaque `requestState`. This is a protocol-level approval pause. Python SDKs: [`mcp`](https://pypi.org/project/mcp/) 2.3.0 (MIT), [`fastmcp`](https://pypi.org/project/fastmcp/) 4.1.6 (Apache-2.0).
- LangChain's Agent Server already maps `interrupt()` to MCP elicitation this way ([Human-in-the-loop over MCP](https://docs.langchain.com/langsmith/server-mcp-elicitation)): a paused call expires 24 hours after its latest round, repeated answers resume once, the `requestState` is bound to agent, tool name and arguments, and clients on `2025-11-25` or earlier receive an error result saying the client cannot answer. Which coding agents already implement `2026-07-28` elicitation is `[unverified]`.
- LiteLLM proxy ([`litellm`](https://pypi.org/project/litellm/) 1.108.0, MIT except the `enterprise/` directory per its [LICENSE](https://github.com/BerriAI/litellm/blob/main/LICENSE)): `async_pre_call_hook` can rewrite a request, reject it by returning a string, or raise ([call hooks](https://docs.litellm.ai/docs/proxy/call_hooks)); guardrails run in `pre_call`, `during_call`, `post_call`, `logging_only` modes, and per-key, tag-based and model-level guardrail control are marked Enterprise ([guardrails](https://docs.litellm.ai/docs/proxy/guardrails/quick_start)). PyPI shows several releases per day across parallel release lines. Versions 1.82.7 and 1.82.8 on PyPI carried a credential-stealing payload on 2026-03-24; the maintainers' update in [BerriAI/litellm#24518](https://github.com/BerriAI/litellm/issues/24518) states "Compromised packages have been deleted (v1.82.7, v1.82.8)" and neither version is listed on PyPI today (secondary detail: [ITPro](https://www.itpro.com/security/litellm-pypi-compromise-everything-we-know-so-far), [Netenrich](https://netenrich.com/blog/litellm-pypi-supply-chain-attack)).

| Option | What it gives | HITL on writes | Audit | Works with | Cost for the skeleton |
| --- | --- | --- | --- | --- | --- |
| A. FastAPI run/thread API + SSE + approvals API | Gateway-owned LangGraph runs; pause, list pending, decide, resume | Yes, for tools the gateway executes | Full | Werd, the three domain projects, scripts | The core of the 30 h |
| B. OpenAI-compatible facade (`/v1/chat/completions`, `/v1/models`) | Any IDE plugin or coding agent can point at the gateway | No for the agent's own tools; possible only for gateway-side tools | Model calls and routing decisions | Continue, goose, aider, OpenHands, the `openai` SDK | Small as a pass-through (estimate 3–4 h); large if it tries to wrap graphs |
| C. MCP server facade with governed tools | External agents call `propose_write`, `search_archive` and similar through the gateway | Yes, via `input_required` / elicitation, or a pending-approval result for older clients | Full for those tools | goose, Continue, OpenHands, Claude Code (as MCP clients) | Estimate 8–10 h; client support for `2026-07-28` uncertain |
| D. LiteLLM proxy with a policy hook | Provider adapters, key management, spend tracking | No | Its own logs; enterprise tier for audit logs | Everything OpenAI-compatible | A second service with its own database and a fast-moving dependency |

Which combination passes Gate 3 and still serves three projects and a thin client: **A + a pass-through B in v1; C on the roadmap; D not adopted.** A alone demonstrates HITL and audit end to end. B makes "every request passes the gateway" true for model traffic from IDE tools at low cost, and is the natural place to attach the data label (one API key per project, each key bound to a label). C is the only honest way to claim governed writes for third-party agents and is the best candidate for the capstone if hours remain.

### 3. Audit trail

**Event taxonomy** (`PROPOSED`; names are a recommendation):

| Event type | Emitted when | Key payload fields |
| --- | --- | --- |
| `run.started` / `run.finished` / `run.failed` | A run begins or ends | client id, user, project, data label, graph name and version, outcome |
| `policy.evaluated` | Any policy decision (routing or action class) | policy bundle hash, rule id, input digest, decision, reason |
| `route.decided` | Before each model call | label, task, candidate nodes with health, chosen node, local or cloud, fallback taken or refused |
| `model.called` / `model.returned` | Around each inference call | node, model id, parameters, prompt hash, completion hash, token counts, latency |
| `retrieval.performed` | Archive RAG or repository search | index id, query hash, returned chunk ids and content hashes |
| `tool.proposed` | The model emits a tool call | tool, action class, argument hash, risk tags |
| `check.attached` | Standards-check or other findings attached to a proposal | checker id and version, findings, pass or fail |
| `approval.requested` | The run pauses | approval id, interrupt id, preview hash, expiry |
| `approval.decided` | A human approves, edits, denies; or the request expires | approver identity, decision, edited-argument hash, comment |
| `tool.executed` / `tool.failed` | After execution | argument hash actually executed, result hash, sandbox id, duration |
| `egress.attempted` | Any call that leaves the box | destination, label, allowed or blocked |
| `auth.event` / `config.changed` | Login, key use, policy or registry change | actor, before and after hashes |

**Minimal event schema** (`PROPOSED`): `seq` (gapless integer), `event_id` (UUIDv7 or ULID), `ts` (UTC, RFC 3339), `type`, `run_id`, `thread_id`, `parent_event_id`, `actor` (`{kind: user|agent|system, id}`), `subject` (tool, model or node), `data_label`, `payload` (small JSON), `payload_ref` plus `payload_sha256` (for large bodies), `policy_version`, `trace_id` / `span_id` (optional join key to traces), `prev_hash`, `hash` where `hash = SHA-256(prev_hash || canonical_json(all other fields))`.

**Tamper evidence:**

- A hash chain makes any edit, deletion or reordering detectable by recomputation. It does not stop an attacker who can rewrite the whole table, so the chain head must leave the database: sign `(seq, hash, ts)` periodically with an Ed25519 key held outside the gateway's data directory and write the signed checkpoint to a second location (a file share, a Git repository, or the firm's SIEM). `PROPOSED` for v1: a signed checkpoint on demand and at shutdown; scheduled anchoring is roadmap.
- Export: JSONL in chain order plus a manifest carrying the first and last hash; a `verify` command recomputes the chain over the database or over an export.
- Enforce append-only at the storage layer as well: SQLite triggers that raise on `UPDATE` and `DELETE`; in Postgres a role with `INSERT` and `SELECT` only.

**Storage:**

| Store | Fit | Limits |
| --- | --- | --- |
| SQLite in WAL mode | Single-process gateway, zero operations, one file to back up | "there can only be one writer at a time"; "All processes using a database must be on the same host computer; WAL does not work over a network filesystem" ([sqlite.org](https://sqlite.org/wal.html)) |
| PostgreSQL | Multi-worker gateway, role-based append-only, the same server as `PostgresSaver` | A service to run; more setup inside the 30 h |
| Append-only JSONL | Trivial, greppable, easy to ship to a SIEM | No queries; concurrent writers need a lock; rotation breaks naive chains |

Keep audit storage separate from the LangGraph checkpoint store. Checkpoints are mutable working state that the docs tell you to prune; audit events are the record.

**Payloads versus hashes, and redaction:** always chain the hash; keep bodies (prompts, completions, diffs) in a separate table or directory with a retention class per data label, so a body can be purged on schedule without breaking the chain. Redact secrets and personal data before the body is stored (`PIIMiddleware` strategies; [`presidio-analyzer`](https://pypi.org/project/presidio-analyzer/) 2.2.366, MIT, as a heavier option). The North Carolina board asks licensees to "Keep comprehensive records of all data inputs, processing methods, AI tool assessments, and validation procedures", which argues for retaining bodies for restricted engineering work, not only hashes.

**Relation to tracing:**

- OpenTelemetry GenAI semantic conventions: "**Status**: Development" on the top-level page and on the agent spans (`create_agent`, `invoke_agent`) ([repository docs](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/README.md)). The conventions moved out of the main semconv repository ("GenAI semantic conventions have moved", [opentelemetry.io](https://opentelemetry.io/docs/specs/semconv/gen-ai/)); the new repository has no tagged release and its README lists the schema URL as "TODO". Coverage now includes inference, embeddings, retrieval, agent spans, MCP and A2A.
- Self-hosted viewers: Langfuse server v4.75.0 (MIT outside its `ee/` directories; needs web and worker containers, PostgreSQL, ClickHouse, Redis or Valkey, and S3-compatible storage; "Audit Logs", "Data Retention Policies", "Server-Side Data Masking" and "Project-level RBAC Roles" require `LANGFUSE_EE_LICENSE_KEY`) ([self-hosting](https://langfuse.com/self-hosting), [license key](https://langfuse.com/self-hosting/license-key)). Arize Phoenix 21.0.0 is Elastic License 2.0 ("You may not provide the software to third parties as a hosted or managed service"), which matters if the platform is ever hosted for clients. OpenLLMetry (`traceloop-sdk` 0.63.0) and `openinference-instrumentation-langchain` 0.1.82 are Apache-2.0 instrumentation libraries.

| | Audit log | Trace |
| --- | --- | --- |
| Question it answers | Who did or approved what, under which policy, on which data | Why was this run slow or wrong |
| Completeness | Every governed event, written synchronously before the action proceeds; if the write fails, the action fails | Best effort; sampled; dropped under load |
| Mutability | Append-only, tamper-evident, exported | Mutable store, short retention |
| Schema | Owned by the product and versioned | Follows conventions that are still changing |
| Actor identity | Mandatory | Optional attribute |
| Reader | Principal engineer, IT security, an auditor | Developer |

### 4. HITL gate

**Action classes** (`PROPOSED` defaults):

| Class | Examples | Default |
| --- | --- | --- |
| `read` | Read files in the workspace, search the index, query a GeoPackage | Allow, audit |
| `write` | Edit or create files, post a PR comment, open a PR, change a model file | Ask |
| `execute` | Run tests, a script, a solver | Ask; allow inside a no-network sandbox for allowlisted commands |
| `network` | Any egress, including a cloud model call | Deny unless the routing policy allows it for the label |
| `spend` | Cloud tokens, rented GPU time | Ask above a per-run budget |

Unclassified tools are treated as `write`. Policy precedence follows the Claude Code model: "Rules are evaluated in order: deny, then ask, then allow", and a narrower allow cannot carve an exception out of a deny ([Claude Code permissions](https://code.claude.com/docs/en/permissions)).

**What an approval request carries:** approval id; run, thread and interrupt ids; tool name and action class; the exact arguments and their SHA-256; a human-readable preview (unified diff for file writes, command line and working directory for execute, destination for network); risk tags; attached findings from the standards-check hook; the data label; requester identity; created and expiry timestamps; allowed decisions.

**Decisions:** approve, deny (with a reason that is returned to the model), edit (replacement arguments; the new hash is recorded and the edited call is what runs). Batch approval is acceptable only as "approve these N listed calls", each still bound to its own hash; no "approve everything from now on" in v1.

**Approver identity:** v1 can use a static API key per named approver; the interface should take a principal object so that OIDC single sign-on (see the `clients-auth` brief) replaces it without touching the gate. Record whether approver and requester are the same person; a two-person rule is roadmap.

**Idempotent resume and replay protection:**

- One row per approval with a unique constraint on the approval id and a state machine `pending -> approved | denied | expired`; the transition and the `approval.decided` audit event are written in one transaction, then the graph is resumed.
- A second decision for the same id returns the recorded outcome and does nothing else. The MCP precedent states the same rule: "Repeated answers resume the agent only once."
- The execute node recomputes the argument hash and refuses to run if it differs from the approved hash.
- Because LangGraph re-runs the interrupted node from the top and node execution is at-least-once, the write goes in its own node after the approval node, keyed by the approval id as the idempotency key, and the graph runs with `durability="sync"` so that the key is committed before the write starts.
- Expiry is a decision made by the system actor and is audited like any other.

**Precedents:**

| System | Mechanism | What to borrow |
| --- | --- | --- |
| Claude Code ([permissions](https://code.claude.com/docs/en/permissions)) | Read-only tools need no approval; Bash and file modification do; modes `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`; allow / ask / deny rules; managed settings that users cannot override; `PreToolUse` hooks | The class table, deny-first precedence, an administrator-owned policy layer. "Permission rules are enforced by Claude Code, not by the model" |
| OpenHands SDK ([security guide](https://docs.openhands.dev/sdk/guides/security)) | `AlwaysConfirm`, `NeverConfirm`, `ConfirmRisky(threshold=...)`; `SecurityRisk` LOW / MEDIUM / HIGH / UNKNOWN; analyzers `LLMSecurityAnalyzer`, `PatternSecurityAnalyzer`, `PolicyRailSecurityAnalyzer`, `EnsembleSecurityAnalyzer`; status `WAITING_FOR_CONFIRMATION`; `reject_pending_actions(reason)` | Risk tags from a pattern analyzer; UNKNOWN is confirmed by default |
| LangChain HITL middleware | `action_requests` / `review_configs`; `approve`, `edit`, `reject`, `respond` | The request and decision shapes, so Werd and any LangChain UI can share them |
| Agent Inbox ([repository](https://github.com/langchain-ai/agent-inbox)) | A web inbox over LangGraph interrupts | The inbox idea only: the repository is archived (last push 2026-09-18) |
| AG-UI ([interrupts](https://docs.ag-ui.com/concepts/interrupts); [`ag-ui-protocol`](https://pypi.org/project/ag-ui-protocol/) 1.0.0, MIT, 2026-09-17) | `RUN_FINISHED` with `outcome: {type: "interrupt", interrupts: [...]}`; each interrupt has `id`, `reason`, `toolCallId`, `responseSchema`, `expiresAt`; the client resumes with a `resume` array (`interruptId`, `status`, `payload`); "servers must still validate decisions" | A ready event vocabulary for Werd; `ag-ui-langgraph` 0.0.47 exists but is pre-1.0 |
| MCP `2026-07-28` | `input_required` with `elicitation/create` (form or URL mode) | The pause for option C |
| OpenAI Responses API | `mcp_approval_request` / `mcp_approval_response` | The pause for an OpenAI-style facade, if ever needed |

### 5. Local-versus-cloud routing policy

**Labels** (`PROPOSED`): `public` (open-source corpora, documentation), `internal` (firm know-how), `restricted` (client project data, anything under NDA), `controlled` (CUI, export-controlled). The label is resolved in the gateway from, in order: the project or workspace registration (API key to project to label), path rules inside a project, and content detectors. A client-supplied label may raise the level and never lower it. An unlabeled request is `restricted`.

**Where it is evaluated:** inside the gateway, before every model call and before any tool with class `network`; never in the client (the plan moved routing from the client into the gateway). The decision is an audit event.

**How rules are expressed:**

| Option | Facts | Solo developer | Enterprise buyer |
| --- | --- | --- | --- |
| YAML rules evaluated in Python | No dependency; rules load into Pydantic models; first-match with a default-deny tail | Hours, testable with pytest, easy to explain in a demo | Readable by IT; no standard tooling, no formal analysis |
| OPA with Rego | [OPA](https://github.com/open-policy-agent/opa) v1.22.1, Apache-2.0, a graduated CNCF project; `opa run --server` on `localhost:8181`, queried by `POST /v1/data/...`; decision logs carry `decision_id`, `path`, `input`, `result`, `bundles[_].revision`, with a mask policy for sensitive fields ([decision logs](https://www.openpolicyagent.org/docs/management-decision-logs)). In-process alternative: [`regopy`](https://pypi.org/project/regopy/) 1.5.2 (MIT) | A second process and a new language | A name security teams know; decision logs and signed bundles map to audit requirements |
| Cedar | [Cedar](https://github.com/cedar-policy/cedar) (Apache-2.0; CLI v4.14.1; language reference version 4.6); principal / action / resource / context with `permit` and `forbid`; schema validation; a symbolic compiler crate for verifying policy properties; Python via [`cedarpy`](https://pypi.org/project/cedarpy/) 4.12.2 with Windows, Linux and macOS wheels | In-process, small; the entity model is more ceremony than three rules need | Analyzable policies; used by Amazon Verified Permissions |

**Node registry:** Herd exposes an OpenAI-compatible endpoint, and `GET /v1/models` on it is enough for a health check. A registry entry (`PROPOSED`): `id`, `base_url`, `engine`, `location` (`local` or `cloud`), `max_label`, `models[]` with `capabilities` (chat, tools, embeddings, vision, context length), `health` (`up`, `degraded`, `down`, last checked) and a readiness path. Health is polled and also updated passively on call failure.

**Routing by task:** the request carries a task (`completion`, `chat`, `long_context`, `embedding`, `vision`); the policy filters nodes by label ceiling and capability, then picks by health and a static preference order. The plan maps roles to nodes: completion, long-context reasoning and embeddings.

**When a local node is down:** fail closed. For `restricted` and `controlled` the only candidates are `location: local`; if none is healthy the gateway returns an error naming the unavailable node and writes `route.decided` with `outcome: refused`. Fallback to cloud exists only for labels whose rule lists a cloud node explicitly. Test this as a Gate 3 acceptance case: stop the local node, send a restricted request, assert zero egress and one refusal event.

**Enforcement boundary to state in the SDD:** the gateway authenticates clients and treats each engine as an internal endpoint. Fleet nodes must bind beyond loopback to be reachable, so network controls must keep clients from reaching an engine directly.

### 6. Agent security for code agents that read untrusted repositories

**Current OWASP lists:**

- OWASP Top 10 for LLM Applications 2025 ([genai.owasp.org](https://genai.owasp.org/llm-top-10/)): LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption. No newer edition is announced on the page.
- OWASP Top 10 for Agentic Applications for 2026, published 2025-12-09 ([OWASP page](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)). Entry names from secondary summaries ([Giskard](https://www.giskard.ai/knowledge/owasp-top-10-for-agentic-application-2026), [Cycode](https://cycode.com/blog/owasp-top-10-agentic-applications/)): ASI01 Agent Goal Hijack, ASI02 Tool Misuse and Exploitation, ASI03 Identity and Privilege Abuse, ASI04 Agentic Supply Chain Vulnerabilities, ASI05 Unexpected Code Execution (RCE), ASI06 Memory & Context Poisoning, ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human-Agent Trust Exploitation, ASI10 Rogue Agents. The exact wording should be checked against the PDF `[unverified against the primary document]`.

**Mitigations that are practical in this build:**

| Risk | Control in the gateway | Cost |
| --- | --- | --- |
| Injection from repository content (LLM01, ASI01) | Treat every file, README, issue and retrieved chunk as data: wrap in delimiters with a provenance tag; never place it in the system prompt; the tool set is fixed per graph and cannot be extended by content | Low |
| Injection steering a write (LLM06, ASI02) | Default-deny writes with human approval on the exact arguments; a run that has read untrusted content cannot take `network` actions without approval (blocks the read-then-exfiltrate chain) | Built into Gate 3 |
| Planning contaminated by untrusted text | Plan from the user's request and trusted metadata; pass untrusted content only to a worker step whose output is schema-validated before it reaches the planner. A full dual-model split is roadmap | Medium |
| Unsafe output handling (LLM05) | Validate tool arguments against JSON Schema; confine paths to the workspace root after resolving symlinks; no shell string interpolation; never render model output as HTML in Werd without escaping | Low |
| Secrets (LLM02) | Cloud keys live only in the gateway process; a deny list for reads (`.env`, key files, credential stores); secret scanning before a prompt leaves for a cloud node and before a body is stored; checkpoints encrypted with `EncryptedSerializer` when state can hold client data | Low to medium |
| Code execution (ASI05) | Tests and generated code run in a sandbox with no network and a read-only source mount; see the `evals-sandboxing` brief | Owned by SDD-09 |
| Supply chain (LLM03, ASI04) | Hash-locked dependencies; minimum versions from the advisories below; pinned model files with checksums; pinned MCP servers | Low |
| Unbounded consumption (LLM10) | Per-run limits on model calls, tool calls, tokens and wall time (`RetryPolicy`, node timeouts, call-limit middleware) | Low |
| Human-agent trust exploitation (ASI09) | The approval preview shows the real diff and the standards-check findings, not the model's own summary | Low |

**The framework's own advisories** ([security advisories](https://github.com/langchain-ai/langgraph/security/advisories), via the GitHub API): 13 published between 2025-10-29 and 2026-10-21. Those that touch this design:

| Advisory | Severity | Affected | Fixed in |
| --- | --- | --- | --- |
| GHSA-wwqv-p2pp-99h5 (CVE-2025-64439), RCE in "json" mode of `JsonPlusSerializer` | High | `langgraph-checkpoint` < 3.0 | 3.0 |
| GHSA-9rwj-6rc7-p77c (CVE-2025-67644), SQL injection via metadata filter key in the SQLite checkpointer | High | `langgraph-checkpoint-sqlite` < 3.0.1 | 3.0.1 |
| GHSA-g48c-2wqr-h844 (CVE-2026-28277), unsafe msgpack deserialization in checkpoint loading | Medium | `langgraph` <= 1.0.9 | 1.0.10 |
| GHSA-fjqc-hq36-qh5p (CVE-2026-48775), unsafe JSON deserialization in checkpoint loading | Medium | `langgraph-checkpoint` <= 4.1.0 | 4.1.1 |
| GHSA-47pj-3jcm-6whg (CVE-2026-71433), namespace prefix matching crosses segment boundaries in the Postgres and SQLite stores | Medium | `checkpoint-postgres` < 3.1.1, `checkpoint-sqlite` < 3.1.1 | 3.1.1 / 3.1.1 |
| GHSA-6hmw-9432-67qq (CVE-2026-115883), namespace labels containing `.` reach other namespaces in the Postgres and SQLite stores | Medium | `checkpoint-postgres` < 3.1.3, `checkpoint-sqlite` < 3.1.2 | 3.1.3 / 3.1.2 |
| GHSA-3fx2-cqw9-xr3c (CVE-2026-118667), unencoded identifiers in SDK v3 streaming | Medium | `langgraph` >= 1.2.3, < 1.2.14; `langgraph-sdk` >= 0.4.0, < 0.4.6 | 1.2.14 / 0.4.6 |

Consequence: the checkpoint database is an attack surface. Anyone who can write to it can attempt code execution in the gateway on the next load, so it gets the same file permissions and backup discipline as the audit database, and thread ids and metadata filter keys are never taken raw from clients.

**MCP-specific risks** ([MCP security best practices, 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices)): Confused Deputy Problem, Token Passthrough ("MCP servers **MUST NOT** accept any tokens that were not explicitly issued for the MCP server"), Server-Side Request Forgery, State Handle Hijacking ("MCP servers **MUST NOT** treat possession of a state handle as authentication"), Local MCP Server Compromise, OAuth Authorization URL Validation, stdio transport in proxy scenarios, Mix-Up Attacks, Localhost Redirect URI Impersonation, Scope Minimization. Tool-description poisoning and changed tool definitions after approval are widely discussed but are not headings on that page `[unverified as a primary-source claim]`. For this project: as an MCP client, allowlist servers and pin their versions, and treat tool descriptions and results as untrusted content; as an MCP server (option C), bind every approval handle to the authenticated principal and to the argument hash.

### 7. Governance frameworks for the buyer conversation (reference only, not legal advice)

| Framework | Status on 2026-11-05 | What it asks that the gateway answers |
| --- | --- | --- |
| NCEES Position Statement 6.10, "Responsible Use of Artificial Intelligence in Engineering and Surveying" (adopted 2025; text as circulated by the Idaho board on 2026-01-23, which notes it "has not been adopted into Idaho law or rule") ([PDF](https://dopl.idaho.gov/wp-content/uploads/2026/01/IPELS-AI-Statement.pdf)) | A position statement to member boards | "Licensed professionals retain ultimate responsibility for decisions"; "AI is a tool to assist, not replace, professional judgment, with licensed professionals overseeing and validating all critical processes"; "AI-generated results should be verifiable, with clear documentation of methodologies, data sources, and assumptions"; "safeguarding data privacy and security is critical" |
| North Carolina Board of Examiners for Engineers and Surveyors, "Guidelines on the Use of Artificial Intelligence in Engineering and Surveying Services" (approved 2025-07-16) ([PDF](https://www.ncbels.org/wp-content/uploads/2025/07/Guidelines-on-the-Use-of-Artificial-Intelligence-in-Engineering-and-Surveying-Services-FINAL.pdf)) | Board guidelines under 21 N.C. Admin. Code 56.0701 | The licensee must have authority to "review and to change, reject or approve both the work in progress and the final work product"; "Document and maintain detailed records--including calculations, drawings, and data inputs and outputs--to demonstrate responsible charge"; "Keep comprehensive records of all data inputs, processing methods, AI tool assessments, and validation procedures" |
| NIST AI RMF 1.0 (2023-01-26) and NIST AI 600-1 Generative AI Profile (2024-07-26) ([NIST](https://www.nist.gov/itl/ai-risk-management-framework)) | Voluntary. "The AI RMF 1.0 is being revised"; a concept note for a critical-infrastructure profile was released 2026-04-07 | Govern / Map / Measure / Manage vocabulary; the audit trail, HITL gate, routing policy and eval harness are the evidence for the Manage and Measure functions |
| NIST SP 800-171 and CMMC (firms handling CUI on federal or defense work) | Phase 2 of CMMC was scheduled for 2026-11-10. The department announced its immediate suspension on 2026-07-13; Phase 1 self-assessments are still required (secondary: [Davis Wright Tremaine](https://www.dwt.com/blogs/privacy--security-law-blog/2026/07/department-of-defense-suspends-cmmc-phase-ii), which cites the department's press release). No new Phase 2 date was found. `[unverified against the primary source; the DoD CIO CMMC page returned HTTP 403]` | Audit and accountability controls and keeping CUI inside the assessed boundary: the `controlled` label that can never route to cloud |
| ISO/IEC 42001:2023 (iso.org returned HTTP 403; secondary: [isms.online](https://www.isms.online/iso-42001/annex-a-controls/a-6-ai-system-life-cycle/a-6-2-8-ai-system-recording-of-event-logs/)) | Certifiable AI management system standard. Annex A includes control A.6.2.8, "AI-System Recording of Event Logs" (secondary). The December 2023 publication date and the count of 38 Annex A controls are not on the cited page `[unverified]` | A management system the buyer would certify, not a product feature; the gateway supplies the event-log and oversight evidence |
| EU AI Act, Article 12 (record-keeping) and Article 14 (human oversight) ([Art. 12](https://artificialintelligenceact.eu/article/12/), [Art. 14](https://artificialintelligenceact.eu/article/14/)) | Apply to high-risk systems from 2027-12-02 (Annex III) and 2028-08-02 (Annex I) after the Digital Omnibus amendment, published in the Official Journal on 2026-07-24 and in force on 2026-07-27 (secondary: [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement), [Garrigues](https://www.garrigues.com/en_GB/garrigues-digital/ai-digital-omnibus-regulation-has-been-published-redefining-deadlines-and); EUR-Lex not opened) | "High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system"; overseers must be able to "decide, in any particular situation, not to use the high-risk AI system", override its output, and "interrupt the system through a 'stop' button or a similar procedure" |
| SOC 2 (AICPA Trust Services Criteria; secondary sources only) | Applies to service organizations; CC7.2 covers monitoring system components for anomalies `[unverified; no AICPA text opened]` | Relevant if the practice ever hosts the platform for a client; otherwise the buyer's IT uses it as a checklist for logging and access control |

**Which matter most to a US civil, structural or GIS firm:** (1) the state licensing boards' responsible-charge rules, read through NCEES PS 6.10 and the North Carolina guidelines. They are written for exactly this buyer, they name the three things the gateway provides (a human who can change, reject or approve; records of inputs and outputs; protection of client data), and the person they bind is the principal engineer who signs the purchase. (2) NIST AI RMF with AI 600-1, because it is the vocabulary US clients, insurers and public owners use, and it is voluntary. For firms with federal or defense work, NIST SP 800-171 / CMMC is the one that turns "restricted data never leaves the box" from a preference into a contract condition. The EU AI Act matters only to firms with EU projects; ISO/IEC 42001 and SOC 2 are answers to a procurement questionnaire.

## Options and trade-offs

**Agent construction inside the gateway**

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| Hand-built `StateGraph` with explicit `propose -> policy -> approve -> execute` nodes | Most code, most control; the interrupt and idempotency rules are visible in the graph; easiest to test | The control flow is auditable by reading one file |
| `create_agent` + `HumanInTheLoopMiddleware` + custom `wrap_tool_call` / `wrap_model_call` middleware | Least code; request and decision shapes come for free; tied to `langchain` minor releases | Standard shapes that other LangChain UIs understand |
| Both: a governed tool node as a reusable subgraph, used directly by custom graphs and wrapped as middleware for `create_agent` agents | Slightly more design; lets the PR Review Bot use sub-agents without re-implementing the gate | One enforcement point whatever the agent style |

**Checkpointer**

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| `AsyncSqliteSaver` | Zero operations; documented as "Ideal for experimentation and local workflows" | Not what the docs recommend for production |
| `AsyncPostgresSaver` | One container; `setup()` creates tables | "Ideal for using in production"; backups and roles the IT team already knows |
| SQLite in v1 behind a factory, Postgres switch tested once | Costs one extra test | Credible migration story |

**Gateway exposure**: see the table under question 2.

**Audit storage and tamper evidence**

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| SQLite WAL, hash chain, signed checkpoint, JSONL export | Fits the budget; one file | Verifiable offline; single-writer limit |
| PostgreSQL, hash chain, insert-only role | More setup | Fits existing database operations; allows several gateway workers |
| JSONL only | Trivial | Hard to query; weak story |
| A trace backend (Langfuse or Phoenix) as the audit store | Saves writing a schema | Not append-only, not complete under load; Langfuse's own audit logs are an enterprise feature; ELv2 limits for Phoenix |

**HITL policy shape**

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Action classes with default-deny and per-tool overrides | Small, explainable | Matches how reviewers already think about risk |
| Per-tool allowlist only | Smallest | Every new tool needs a policy edit; no risk language |
| Risk scoring by an analyzer (OpenHands `ConfirmRisky` style) | More work; an LLM analyzer is non-deterministic | Fewer prompts for users; harder to audit |

**Routing policy language**: see the table under question 5.

**Tracing**

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| None in v1; `trace_id` reserved in the audit schema | Zero hours | Nothing to deploy |
| OTel spans to a local collector, viewer optional | A few hours; conventions may shift | Vendor-neutral; plugs into existing APM |
| Self-hosted Langfuse | Five services to run | Good UI; enterprise key for some governance features |

## Recommended defaults

All `PROPOSED`.

- **Framework pins:** `langgraph` 1.2.x and `langchain` 1.4.x at their latest patch on 2027-01-10, hash-locked, with floors `langgraph>=1.2.14`, `langgraph-checkpoint>=4.1.1`, `langgraph-checkpoint-sqlite>=3.1.2`, `langgraph-checkpoint-postgres>=3.1.3`. Reason: every published advisory against a package the gateway installs is fixed at those floors, and the LTS policy covers the build window. `langgraph>=1.2.14` itself requires `langgraph-sdk>=0.4.6`, which covers the three `langgraph-sdk` advisories; the `langgraph-api` and `langgraph-cli` advisories do not apply because neither is installed. The resolver will land above the floors in practice: `langgraph` 1.2.20 requires `langgraph-checkpoint>=4.3.0`.
- **Agent construction:** a governed tool subgraph (`propose -> policy -> approve -> execute`) with dynamic `interrupt()`; a thin middleware wrapper for `create_agent` agents (any `when` predicate must be deterministic across resume, or a rejected call can run). Reason: one enforcement point, and the execute step is isolated from the re-run-on-resume rule.
- **No static interrupts, no `respond` decision for side-effecting tools, no `pickle_fallback`.** Reason: each is explicitly discouraged in the docs or tied to an advisory class.
- **Checkpointer:** `AsyncSqliteSaver` in v1 behind a factory; Postgres documented as the production setting and exercised by one test. Reason: fits 30 h without painting the buyer story into a corner. Run governed graphs with `durability="sync"` set explicitly. Reason: the default is `"async"`, which can lose a checkpoint if the process crashes, and the approval-id idempotency key must be committed before the execute node runs.
- **Exposure:** A (FastAPI run/thread API, SSE, approvals API) plus B as a pass-through; C on the roadmap for Phase 5; D not adopted. Reason: A is what Gate 3 and Werd need; B is cheap and makes model traffic governable; C is the only real answer for third-party agents and is too large for the skeleton.
- **Do not use LangSmith Agent Server or LangSmith tracing.** Reason: license key, phone-home and hosted defaults conflict with on-prem first.
- **Audit:** own schema, SQLite WAL, SHA-256 chain, append-only triggers, bodies in a separate table with retention classes, signed checkpoint and JSONL export with a verify command. The audit write happens before the action proceeds. Reason: this is the product's core claim and must not depend on a moving convention.
- **Tracing:** none in v1; reserve `trace_id`. Reason: OTel GenAI conventions are still "Development".
- **HITL:** five action classes; default-deny for everything except `read`; approvals bound to an argument hash, single-use, expiring (suggest 24 h, matching the MCP precedent), approver identity recorded. Reason: closest to the Claude Code and OpenHands models buyers will already have seen.
- **Routing:** four labels; unlabeled means `restricted`; YAML rules in Python; fail closed; every decision audited; a `PolicyEngine` interface so OPA or Cedar can replace the evaluator later. Reason: a few endpoints and a handful of rules do not justify a second runtime.
- **Shared contracts for SDD-00 and the Herd project:** one request id propagated from client to gateway to Herd (HTTP header, and W3C `traceparent` where available); the same event envelope (`event_id`, `ts`, `actor`, `type`, `prev_hash`, `hash`) for the gateway's audit and the audit events Herd records, so the two logs can be joined and verified with one tool.
- **Suggested split of the 30 h** (researcher's estimate, for the SDD author to revise): graph, governed tool subgraph and checkpointing 9 h; approvals store and API 5 h; audit store, chain and verify 6 h; routing policy and node registry 4 h; pass-through facade 3 h; acceptance tests for Gate 3 3 h. Cut first: the pass-through facade, then the signed checkpoint.

## Risks, gotchas and unknowns

- **Re-execution on resume.** Anything placed before `interrupt()` in the same node runs twice. A write placed there executes before approval on the first pass. Keep proposal, approval and execution in separate nodes and test it.
- **At-least-once execution.** A crash between the tool call and the checkpoint re-runs the write on recovery unless the write is keyed by the approval id and the checkpoint holding that key was committed first (`durability="sync"`; the default `"async"` leaves a loss window).
- **`langchain` caps `langgraph` below the next minor.** If the PR Review Bot or a mini project wants a newer LangGraph in February, both packages move together.
- **Checkpoint growth and content.** Checkpoints hold full message history, including restricted content. Retention, encryption and backups need a decision; the docs recommend pruning.
- **SQLite single writer.** One gateway process only. Running several workers needs Postgres for both the checkpointer and the audit store.
- **Hash chain without an external anchor proves little.** Without a signed head stored elsewhere, a database administrator can rebuild the chain.
- **Audit write failures.** If the audit insert is synchronous, a full disk stops the gateway. That is the correct behavior for the claim being made and should be stated.
- **OpenAI-compatible facade expectations.** Buyers may assume "governed" covers what Continue or goose does on a developer's machine. It does not, unless those tools are routed through MCP tools the gateway offers or their own confirmation modes are configured.
- **MCP client support.** Whether goose, Continue, OpenHands and Claude Code have implemented revision `2026-07-28` (stateless transport, `input_required`) is unknown; a fallback tool result ("pending approval, retry with this id") is needed for older clients.
- **Engine endpoint exposure.** The gateway treats the engine as an internal endpoint; a node bound beyond loopback still needs network controls.
- **Model capability.** Tool calling quality on the local models decides whether the governed tool loop works at all; covered by the `models-fleet-rental` brief.
- **Approver identity in v1** is only as strong as a static key. Acceptable for Gate 3; not for a buyer.
- **OTel GenAI conventions** may stabilize or change shape before March 2027; nothing in v1 should depend on attribute names.
- **Unknowns:** whether LangSmith tracing is off when `LANGSMITH_TRACING` is unset; whether `langgraph dev` needs a license key or egress; the outcome of the CMMC Phase 2 review and any new date; the normative text of ISO/IEC 42001 A.6.2.8 and of the AICPA criteria; the full official wording of the OWASP agentic entries. Resolved by the fact-check: `durability` defaults to `"async"`; `interrupt` is imported from `langgraph.types`; the tracing switch is `LANGSMITH_TRACING`; `langgraph dev` installs Elastic-2.0 packages.

## Things that contradict the plan's assumptions

1. **"Holds writes behind human approval" and "plug into open coding agents rather than replace them" do not both hold through a model-style facade.** The plan says every request passes the gateway, which holds writes behind approval, and that adapters plug into OpenHands, aider, goose and Continue. Those agents execute their own file and shell tools locally; a gateway that looks like a model can audit and route but cannot gate their writes. Gating needs an MCP tool facade (not in the 30 h) or reliance on each agent's own confirmation mode.
2. **LangGraph's server layer is not open.** HANDOFF.md §3 lists "LangGraph orchestration" for the gateway. The library is MIT, but the Agent Server (`langgraph-api`) is Elastic-2.0, needs a license key, PostgreSQL and Redis, and verifies its license over the internet unless air-gapped. The gateway must supply its own server, queue and approvals API; that work is inside the 30 h.
3. **The 30 h for P3-03 does not include everything the architecture assigns to the gateway layer.** The plan places archive RAG in the gateway; P3-03's description is "LangGraph, audit log, HITL gates, routing policy" (the workbook). `GAP`: wiring the P2-05 retrieval core into the gateway as a governed, audited tool (estimate 4–6 h) and an MCP facade (estimate 8–10 h) have no hours.
4. **The Test Generator is not declared as depending on the gateway.** The workbook lists P3-03 as a dependency of P3-06, P4-04 and P4-05 only (the workbook); P4-06 depends on P3-02 and P3-05. Gate 3 and the capstone goal of three domain projects on the shared core imply all three run behind the gateway. Record as a workbook discrepancy.
5. **"Clients never reach the model directly" needs more than the gateway.** The gateway authenticates clients and treats the engine as an internal endpoint, but a fleet node bound to the LAN is reachable on the network. Enforcement also depends on network controls around each engine endpoint.
6. **aider looks stalled.** `aider-chat` 0.86.2 (2026-02-12) is the latest on PyPI, it requires Python < 3.13, the last GitHub release is v0.86.0 (2025-08-09) and the last push was 2026-05-22. It is named as an integration target and as a possible open-source contribution target (planning notes).
7. **goose has moved.** `block/goose` now redirects to `aaif-goose/goose` (Agentic AI Foundation), v1.57.0 on 2026-10-28. Any link or contribution plan should use the new home.
8. **Agent Inbox is archived** (`langchain-ai/agent-inbox`), so it is a pattern to copy, not a component to adopt for the approval surface.
9. **The SQLite checkpointer is documented for "experimentation and local workflows".** A skeleton on SQLite passes Gate 3, but an SDD that presents it as the enterprise configuration would contradict the vendor's own guidance.
10. **OpenTelemetry GenAI conventions are not stable** ("Development", no tagged release in the new repository). A plan to base the audit schema or the observability deliverable on "the OTel standard" would be building on a moving target.

## Sources

All accessed 2026-11-05.

- workspace HANDOFF.md — architecture, gates, settled decisions.
- Planning notes (private) — gateway scope statements, P3-03 hours and dates, dependencies.
- Herd's interface documentation (separate Herd project) — an OpenAI-compatible endpoint.
- https://pypi.org/pypi/langgraph/json (and the same endpoint for langchain, langgraph-checkpoint, langgraph-checkpoint-sqlite, langgraph-checkpoint-postgres, langgraph-prebuilt, langgraph-api, langgraph-cli, langgraph-supervisor, langgraph-swarm, langgraph-checkpoint-conformance, litellm, langfuse, arize-phoenix, traceloop-sdk, openinference-instrumentation-langchain, opentelemetry-semantic-conventions, mcp, fastmcp, ag-ui-protocol, ag-ui-langgraph, cedarpy, regopy, opa-python-client, aider-chat, openhands-ai, openhands-sdk, fastapi, sse-starlette, presidio-analyzer) — versions, release dates, licenses, Python requirements, dependency pins.
- https://api.github.com/repos/langchain-ai/langgraph (and /contents/libs, /security-advisories, LICENSE) — license, monorepo layout, 13 advisories with affected and fixed versions.
- https://github.com/langchain-ai/langgraph/releases — recent releases, `DeltaChannel` behavior change in 1.2.18.
- https://docs.langchain.com/oss/python/langgraph/interrupts — `interrupt()`, `Command(resume=...)`, rules, static interrupts not recommended.
- https://docs.langchain.com/oss/python/langchain/human-in-the-loop — `HumanInTheLoopMiddleware` API, payloads, decisions, version requirements.
- https://docs.langchain.com/oss/python/langchain/middleware/custom — hook names, signatures, ordering.
- https://docs.langchain.com/oss/python/langchain/guardrails — `PIIMiddleware`, custom guardrails.
- https://docs.langchain.com/oss/python/langgraph/persistence and /checkpointers — threads, checkpoints, saver suitability, durability modes, encryption, pruning, conformance suite.
- https://docs.langchain.com/oss/python/langgraph/fault-tolerance — retries, timeouts, error handlers, idempotency guidance, drain.
- https://docs.langchain.com/oss/python/langgraph/streaming — stream modes and versions, deprecations.
- https://docs.langchain.com/oss/python/langgraph/use-subgraphs — subgraph checkpointer modes, interrupt propagation.
- https://docs.langchain.com/oss/python/langchain/multi-agent/index — current multi-agent patterns.
- https://docs.langchain.com/oss/python/versioning — semantic versioning, LTS, support windows.
- https://docs.langchain.com/oss/python/releases/langgraph-v1 — `create_react_agent` deprecation.
- https://docs.langchain.com/langsmith/deployments and /deploy-standalone-server — plans, license key, Postgres, Redis, `beacon.langchain.com` egress.
- https://docs.langchain.com/langsmith/server-mcp-elicitation — interrupt-to-elicitation mapping, expiry, replay behavior.
- https://modelcontextprotocol.io/specification/2026-07-28/changelog — stateless protocol, MRTR, deprecations.
- https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices — MCP attack classes and mitigations.
- https://docs.litellm.ai/docs/proxy/call_hooks and /proxy/guardrails/quick_start; https://github.com/BerriAI/litellm/blob/main/LICENSE — hooks, guardrail modes, enterprise markers, license split.
- https://www.itpro.com/security/litellm-pypi-compromise-everything-we-know-so-far; https://netenrich.com/blog/litellm-pypi-supply-chain-attack — LiteLLM 1.82.7 / 1.82.8 compromise (secondary).
- https://docs.continue.dev/customize/model-providers/top-level/openai; https://goose-docs.ai/docs/getting-started/providers; https://aider.chat/docs/llms/openai-compat.html; https://docs.openhands.dev/openhands/usage/llms/openai-llms — pointing each coding agent at an OpenAI-compatible endpoint.
- https://api.github.com/repos/Aider-AI/aider, /repos/block/goose (redirects to aaif-goose/goose), /repos/continuedev/continue, /repos/All-Hands-AI/OpenHands, /repos/langchain-ai/agent-inbox — activity, latest releases, archive status.
- https://developers.openai.com/api/docs/guides/tools-connectors-mcp — `mcp_approval_request` / `mcp_approval_response`.
- https://code.claude.com/docs/en/permissions — tool classes, modes, rule precedence, managed settings, hooks.
- https://docs.openhands.dev/sdk/guides/security — confirmation policies, risk levels, analyzers.
- https://docs.ag-ui.com/concepts/interrupts; https://github.com/ag-ui-protocol/ag-ui — interrupt and resume model, integrations.
- https://sqlite.org/wal.html — WAL concurrency and limits.
- https://opentelemetry.io/docs/specs/semconv/gen-ai/; https://github.com/open-telemetry/semantic-conventions-genai (README, docs/gen-ai/README.md, gen-ai-agent-spans.md) — status "Development", repository move, no release.
- https://langfuse.com/self-hosting; https://langfuse.com/self-hosting/license-key; https://github.com/langfuse/langfuse/blob/main/LICENSE — components, enterprise-key features, license split.
- https://github.com/Arize-ai/phoenix/blob/main/LICENSE — Elastic License 2.0.
- https://www.openpolicyagent.org/docs/latest/; https://www.openpolicyagent.org/docs/management-decision-logs; https://api.github.com/repos/open-policy-agent/opa — deployment, decision logs, CNCF status, version.
- https://docs.cedarpolicy.com/; https://github.com/cedar-policy/cedar; https://github.com/k9securityio/cedar-py — language version, crates, Python binding and platforms.
- https://genai.owasp.org/llm-top-10/ — OWASP Top 10 for LLM Applications 2025.
- https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ — publication date; https://www.giskard.ai/knowledge/owasp-top-10-for-agentic-application-2026 and https://cycode.com/blog/owasp-top-10-agentic-applications/ — entry names (secondary).
- https://dopl.idaho.gov/wp-content/uploads/2026/01/IPELS-AI-Statement.pdf — NCEES Position Statement 6.10 text and the Idaho board's cover letter.
- https://www.ncbels.org/wp-content/uploads/2025/07/Guidelines-on-the-Use-of-Artificial-Intelligence-in-Engineering-and-Surveying-Services-FINAL.pdf — North Carolina board guidelines.
- https://www.nist.gov/itl/ai-risk-management-framework — AI RMF 1.0, AI 600-1, revision notice, critical-infrastructure concept note.
- https://artificialintelligenceact.eu/article/12/ and /article/14/ — article text and application dates; https://www.gibsondunn.com/eu-ai-act-omnibus-agreement — Digital Omnibus delay (secondary).
- https://www.isms.online/iso-42001/annex-a-controls/a-6-ai-system-life-cycle/a-6-2-8-ai-system-recording-of-event-logs/ — ISO/IEC 42001 Annex A event-log control (secondary).
- https://secureframe.com/blog/cmmc-phase-2-preparation — CMMC Phase 2 schedule and reported pause (secondary, unverified).
- https://www.dwt.com/blogs/privacy--security-law-blog/2026/07/department-of-defense-suspends-cmmc-phase-ii — CMMC Phase 2 suspension announced 2026-07-13 (secondary; added by the fact-check).
- https://www.garrigues.com/en_GB/garrigues-digital/ai-digital-omnibus-regulation-has-been-published-redefining-deadlines-and — Digital Omnibus publication and entry-into-force dates (secondary; added by the fact-check).
- https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/pregel/main.py — `durability` default (added by the fact-check).
- https://docs.langchain.com/langsmith/local-server; https://docs.langchain.com/langsmith/trace-with-langgraph; https://pypi.org/pypi/langgraph-runtime-inmem/json — `langgraph dev` packages and licenses, `LANGSMITH_TRACING` (added by the fact-check).
- https://github.com/BerriAI/litellm/issues/24518 — maintainers' statement on the deleted 1.82.7 / 1.82.8 packages (added by the fact-check).

## Verification log (2026-11-05)

Fact-check pass on 2026-11-05. Every source below was opened on that date. "None" means the brief was left as written.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| `langgraph` 1.2.20 released 2026-11-05, MIT, Python >= 3.10; 1.0.0 / 1.1.0 / 1.2.0 release dates; six patch releases from 2026-10-12 | CONFIRMED | https://pypi.org/pypi/langgraph/json (uploads: 1.2.15 on 2026-10-12 through 1.2.20 on 2026-11-05) | None |
| `langchain` 1.4.9 requires `langgraph>=1.2.12,<1.3.0` | CONFIRMED | https://pypi.org/pypi/langchain/json (`requires_dist`: `langgraph<1.3.0,>=1.2.12`) | None |
| Versions, dates and licenses of `langgraph-checkpoint` 4.3.1, `-sqlite` 3.1.3, `-postgres` 3.2.0, `langgraph-prebuilt` 1.1.1, `langgraph-api` 0.17.1 (Elastic-2.0), `langgraph-supervisor` 0.0.31, `langgraph-swarm` 0.1.0, `langgraph-checkpoint-conformance` 0.0.2, `mcp` 2.3.0, `fastmcp` 4.1.6, `ag-ui-protocol` 1.0.0, `ag-ui-langgraph` 0.0.47, `presidio-analyzer` 2.2.366, `arize-phoenix` 21.0.0, `traceloop-sdk` 0.63.0, `openinference-instrumentation-langchain` 0.1.82 | CONFIRMED | https://pypi.org/pypi/<package>/json for each | None |
| Repository license MIT; `libs/` layout | CONFIRMED | https://api.github.com/repos/langchain-ai/langgraph and /contents/libs | None |
| `interrupt()` plus `Command(resume=...)` need a checkpointer and a thread id; the node restarts from its beginning on resume; index-based matching; "Static interrupts are not recommended for human-in-the-loop workflows" | CONFIRMED | https://docs.langchain.com/oss/python/langgraph/interrupts | None |
| Import path of `interrupt` (was `[unverified]`) | CORRECTED | https://docs.langchain.com/oss/python/langgraph/interrupts (`from langgraph.types import Command, interrupt`) | Tag removed; import stated; removed from Unknowns |
| `HumanInTheLoopMiddleware`: four decisions, `interrupt_mode`, `when` needs `langchain>=1.3.3`, `per_call` needs `langchain>=1.4.6`, payload shapes, the `respond` warning | CONFIRMED | https://docs.langchain.com/oss/python/langchain/human-in-the-loop | None |
| A `when` predicate can gate approvals with no further condition (caveat omitted) | CORRECTED | https://docs.langchain.com/oss/python/langchain/human-in-the-loop ("If it returns `False` on resume, the tool runs and the reviewer's answer is ignored, even a `reject`") | Caveat added to the findings and to the Agent construction default |
| Default value of `durability` (was `[unverified]`) | CORRECTED | https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/pregel/main.py ("defaults to `"async"`"); https://docs.langchain.com/oss/python/langgraph/fault-tolerance ("Use sync durability for that pattern") | Default stated; `durability="sync"` added to the Checkpointer default, the idempotent-resume rule and the at-least-once risk; removed from Unknowns |
| Checkpointer suitability quotes; `thread_id` under 255 characters; `EncryptedSerializer`; `pickle_fallback`; `aprune`; conformance suite | CONFIRMED | https://docs.langchain.com/oss/python/langgraph/checkpointers and /persistence | None |
| `RetryPolicy` defaults; timeouts, error handlers and drain need `langgraph>=1.2`; timeouts async-only; `interrupt()` not routed to the error handler; at-least-once execution | CONFIRMED | https://docs.langchain.com/oss/python/langgraph/fault-tolerance | None |
| Dict access including `result["__interrupt__"]` is deprecated | CORRECTED | https://docs.langchain.com/oss/python/langgraph/streaming (deprecation applies to `GraphOutput` from `version="v2"`); /interrupts ("The default `graph.invoke(...)` API still works") | Scope clarified in the Streaming paragraph and in the avoid-from-day-one list (static interrupts are discouraged, not deprecated) |
| Custom middleware hooks and ordering; `PIIMiddleware` parameters; subgraph checkpointer modes; five multi-agent patterns; `create_react_agent` deprecated | CONFIRMED | https://docs.langchain.com/oss/python/langchain/middleware/custom, /guardrails, /multi-agent/index; /oss/python/langgraph/use-subgraphs; /oss/python/releases/langgraph-v1 | Note added that `ToolCallRequest` is also importable from `langchain.agents.middleware` |
| Agent Server standalone needs `LANGGRAPH_CLOUD_LICENSE_KEY`, `LANGSMITH_API_KEY`, PostgreSQL, Redis, and egress to `beacon.langchain.com` unless air-gapped; plan requirements | CONFIRMED | https://docs.langchain.com/langsmith/deploy-standalone-server and /langsmith/deployments | None |
| Environment variable that controls LangSmith tracing (was `[unverified]`) | CORRECTED | https://docs.langchain.com/langsmith/trace-with-langgraph (`export LANGSMITH_TRACING=true`) | Variable named in the open-versus-commercial table; default-off behavior stays `[unverified]` |
| Licensing of the `langgraph dev` local server (was an unknown) | CORRECTED | https://docs.langchain.com/langsmith/local-server (`pip install langgraph-cli[inmem]`); https://pypi.org/pypi/langgraph-cli/json; https://pypi.org/pypi/langgraph-runtime-inmem/json (Elastic-2.0) | Row added to the open-versus-commercial table; Unknowns updated |
| Versioning and LTS policy quotes; LangGraph 0.4 maintenance until December 2026; no 2.0 date | CONFIRMED | https://docs.langchain.com/oss/python/versioning | None |
| 1.2.18 changed `DeltaChannel` snapshots from every 1000 to every 100 updates | CONFIRMED | https://github.com/langchain-ai/langgraph/releases (1.2.18 notes, #9420) | None |
| 13 LangGraph advisories published 2025-10-29 to 2026-10-21; floors `langgraph` 1.2.14, `langgraph-checkpoint` 4.1.1, `-sqlite` 3.1.2, `-postgres` 3.1.3 | CONFIRMED | https://api.github.com/repos/langchain-ai/langgraph/security-advisories | None |
| Advisory table details and "every known advisory is fixed at those floors" | CORRECTED | Same API: GHSA-47pj-3jcm-6whg is fixed at 3.1.1 / 3.1.1, GHSA-6hmw-9432-67qq at 3.1.3 / 3.1.2; GHSA-3fx2-cqw9-xr3c also affects `langgraph-sdk` < 0.4.6; https://pypi.org/pypi/langgraph/1.2.14/json (`langgraph-sdk<0.5.0,>=0.4.6`) | Namespace row split in two; SDK range added; Framework pins reason reworded (SDK covered transitively; `langgraph-api` and `langgraph-cli` advisories out of scope) |
| MCP revision `2026-07-28` is current; stateless; Multi Round-Trip Requests with `input_required` | CONFIRMED | https://modelcontextprotocol.io/specification/2026-07-28/changelog; https://modelcontextprotocol.io/specification/versioning | None |
| MCP security best practices: attack headings and the two MUST NOT quotes | CONFIRMED | https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices | None |
| Agent Server maps `interrupt()` to MCP elicitation: 24-hour expiry, resume once, error for `2025-11-25` clients | CONFIRMED | https://docs.langchain.com/langsmith/server-mcp-elicitation | None |
| LiteLLM 1.108.0; MIT except `enterprise/`; `async_pre_call_hook`; guardrail modes; Enterprise markers; several releases per day | CONFIRMED | https://pypi.org/pypi/litellm/json; https://github.com/BerriAI/litellm/blob/main/LICENSE; https://docs.litellm.ai/docs/proxy/call_hooks; https://docs.litellm.ai/docs/proxy/guardrails/quick_start | None |
| LiteLLM 1.82.7 and 1.82.8 were malicious (cited to secondary sources only) | CORRECTED | https://github.com/BerriAI/litellm/issues/24518 ("Compromised packages have been deleted (v1.82.7, v1.82.8)"); both versions absent from https://pypi.org/pypi/litellm/json | Primary source added; fact unchanged |
| Continue, goose, aider and OpenHands point at an OpenAI-compatible base URL; OpenAI `mcp_approval_request` / `mcp_approval_response` | CONFIRMED | https://docs.continue.dev/customize/model-providers/top-level/openai; https://goose-docs.ai/docs/getting-started/providers; https://aider.chat/docs/llms/openai-compat.html; https://docs.openhands.dev/openhands/usage/llms/openai-llms; https://developers.openai.com/api/docs/guides/tools-connectors-mcp | None |
| OpenTelemetry GenAI conventions: status Development, moved to a new repository, no tagged release, schema URL "TODO" | CONFIRMED | https://github.com/open-telemetry/semantic-conventions-genai (README, docs/gen-ai/README.md, gen-ai-agent-spans.md; releases and tags APIs return none); https://opentelemetry.io/docs/specs/semconv/gen-ai/ | None |
| Langfuse v4.75.0, MIT outside `ee/`, components, enterprise-key features; Phoenix Elastic License 2.0 quote | CONFIRMED | https://langfuse.com/self-hosting; https://langfuse.com/self-hosting/license-key; https://github.com/langfuse/langfuse/blob/main/LICENSE; https://github.com/Arize-ai/phoenix/blob/main/LICENSE | None |
| OPA v1.22.1, Apache-2.0, CNCF graduated, `localhost:8181`, decision-log fields; Cedar CLI v4.14.1, language 4.6, symbolic compiler crate; `cedarpy` 4.12.2 wheels for Windows, Linux, macOS; `regopy` 1.5.2 MIT | CONFIRMED | https://api.github.com/repos/open-policy-agent/opa/releases/latest; https://www.openpolicyagent.org/docs/latest/; https://www.openpolicyagent.org/docs/management-decision-logs; https://api.github.com/repos/cedar-policy/cedar (releases, contents); https://docs.cedarpolicy.com/; https://pypi.org/pypi/cedarpy/json; https://pypi.org/pypi/regopy/json | None |
| Claude Code: "Rules are evaluated in order: deny, then ask, then allow"; an allow cannot carve an exception out of a deny; modes; "enforced by Claude Code, not by the model" | CONFIRMED | https://code.claude.com/docs/en/permissions | None |
| OpenHands SDK confirmation policies, risk levels, analyzers; UNKNOWN confirmed by default | CONFIRMED | https://docs.openhands.dev/sdk/guides/security | None |
| AG-UI quote "The server must still validate decisions" | CORRECTED | https://docs.ag-ui.com/concepts/interrupts ("servers must still validate decisions and reject") | Quote fixed; field names confirmed |
| Agent Inbox archived (last push 2026-09-18); `block/goose` redirects to `aaif-goose/goose`, v1.57.0; aider: last release v0.86.0 (2025-08-09), last push 2026-05-22, `aider-chat` 0.86.2 needs Python < 3.13 | CONFIRMED | https://api.github.com/repos/langchain-ai/agent-inbox, /repos/block/goose, /repos/aaif-goose/goose/releases/latest, /repos/Aider-AI/aider; https://pypi.org/pypi/aider-chat/json | None |
| aider is named as an integration target in HANDOFF.md §4 | CORRECTED | Planning notes | Attribution corrected |
| Herd interface statements | CONFIRMED | Herd's interface documentation (separate Herd project) | None |
| Workbook citations and the HANDOFF.md gateway row | CONFIRMED | Planning notes; workspace HANDOFF.md | None |
| SQLite WAL: one writer at a time; no network filesystem | CONFIRMED | https://sqlite.org/wal.html | None |
| OWASP Top 10 for LLM Applications 2025 entry names, no newer edition; agentic list published 2025-12-09 | CONFIRMED | https://genai.owasp.org/llm-top-10/; https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ | None |
| ASI01 to ASI10 entry names | UNVERIFIABLE | The OWASP page does not list them and the PDF was not opened; https://www.giskard.ai/knowledge/owasp-top-10-for-agentic-application-2026 (secondary) | ASI05 and ASI06 wording aligned to the cited secondary source; `[unverified]` tag kept |
| NCEES Position Statement 6.10 (adopted 2025; Idaho letter of 2026-01-23) and North Carolina guidelines (approved 2025-07-16): quotes | CONFIRMED | https://dopl.idaho.gov/wp-content/uploads/2026/01/IPELS-AI-Statement.pdf; https://www.ncbels.org/wp-content/uploads/2025/07/Guidelines-on-the-Use-of-Artificial-Intelligence-in-Engineering-and-Surveying-Services-FINAL.pdf (text extracted with `pdftotext`) | None |
| NIST AI RMF 1.0 (2023-01-26), AI 600-1 (2024-07-26), "is being revised", concept note 2026-04-07 | CONFIRMED | https://www.nist.gov/itl/ai-risk-management-framework | None |
| CMMC Phase 2 status ("reported paused in July 2026") | CORRECTED | https://www.dwt.com/blogs/privacy--security-law-blog/2026/07/department-of-defense-suspends-cmmc-phase-ii (secondary); https://dodcio.defense.gov/CMMC/ returned HTTP 403 | Suspension date 2026-07-13 and Phase 1 status stated in the table and bottom line 10; still `[unverified against the primary source]` |
| EU AI Act: Article 12 and 14 quotes; high-risk dates 2027-12-02 and 2028-08-02 | UNVERIFIABLE | Quotes and dates match https://artificialintelligenceact.eu/article/12/ and /article/14/ and https://www.garrigues.com/en_GB/garrigues-digital/ai-digital-omnibus-regulation-has-been-published-redefining-deadlines-and (secondary); EUR-Lex returned no content | Official Journal publication (2026-07-24) and entry into force (2026-07-27) added, marked secondary |
| ISO/IEC 42001: published December 2023, 38 Annex A controls, A.6.2.8; SOC 2 CC7.2 | UNVERIFIABLE | https://www.isms.online/iso-42001/annex-a-controls/a-6-ai-system-life-cycle/a-6-2-8-ai-system-recording-of-event-logs/ confirms only the A.6.2.8 title; no AICPA text opened | Control count, publication date and CC7.2 tagged `[unverified]` |

Not checked in this pass and still resting on the brief's own citation or tag: which coding agents implement MCP `2026-07-28`; Cedar's use in Amazon Verified Permissions; the hour estimates (the researcher's own).
