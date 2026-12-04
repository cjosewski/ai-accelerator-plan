# Werd thin client, Herd's admin interface, auth and identity — research brief
_Feeds: SDD-11; the Herd-side items feed the separate Herd project. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Scope and method: repository facts come from Herd's documented behavior as of 2026-11-05 (nothing was built or run); external facts were opened on 2026-11-05 and are linked inline. Hour figures are the researcher's estimates, not measurements. Two companion briefs cover adjacent ground and are not repeated here: the separate Herd project's own interface review and `gateway-governance.md` (§2 gateway exposure, §3 audit schema, §4 HITL gate). Where this brief refines one of their recommendations it says so. Tags: `[unverified]` = not confirmed from a primary source; `[analysis]` = the researcher's reasoning, not a sourced fact; `PROPOSED` = a recommendation for Chad to accept or reject.

## Bottom line

1. **Build Werd as a web SPA served by the gateway (Vite, React 19, Tailwind v4, Zustand), not as a Tauri app and not by adopting a chat product.** Of the candidates checked, three are archived (`langchain-ai/agent-chat-ui` on 2026-11-03, `langchain-ai/agent-inbox`, `Chainlit/chainlit` on 2026-10-15); the LangGraph-native options assume LangChain's Agent Server API or an extra Node runtime (assistant-ui's LangGraph runtime, `useStream`'s default transport, CopilotKit); Open WebUI's license forbids removing its branding above 50 users; LibreChat is a full product with its own backend and user store.
2. **assistant-ui is the one library worth using inside Werd**, as chat primitives over a custom backend (`ExternalStoreRuntime`), not through its LangGraph runtime. It is MIT, `@assistant-ui/react` 0.15.32 (2026-10-28), still pre-1.0. Hand-rolled components are the fallback and fit the same 20 h.
3. **Wire protocol: Server-Sent Events for run events, plain `POST` for messages and approval decisions.** FastAPI has built-in SSE since 0.135.0 (keep-alive comment every 15 s, `Last-Event-ID` resume). Browser `EventSource` cannot set an `Authorization` header and HTTP/1.1 allows 6 SSE connections per browser and domain, so Werd uses a same-origin session cookie and one stream per tab. Borrow the interrupt and resume shapes from AG-UI (`ag-ui-protocol` 1.0.0, MIT); do not depend on `ag-ui-langgraph` (0.0.47; its structured interrupt outcome is off by default).
4. **Herd headless is taken at the interface level.** Herd's headless mode and web admin UI belong to the separate Herd project. This plan relies on three things: Herd runs as a service without a desktop session, exposes an authenticated admin API with an event stream, and (`PROPOSED` requirement) keeps that API on loopback unless remote access is configured.
5. **Service model: a systemd system unit on a GPU node (or a user unit plus `loginctl enable-linger` where no root install is wanted), Task Scheduler on Windows, a LaunchAgent on macOS.** A true Windows service runs in session 0, where CUDA availability is `[unverified]`; a LaunchDaemon running MLX with no GUI session is `[unverified]`. No TLS code in v1: bind loopback by default and document Caddy 2.11.9 (Apache-2.0, built-in internal CA) in front.
6. **None of the three engines protects its own endpoint adequately; an allowlisting reverse proxy with the engine on loopback is the only uniform answer.** `llama-server` accepts several keys (`--api-key` comma-separated, `--api-key-file`) but attaches no identity to them; vLLM's `--api-key` covers only the `/v1`, `/v2`, `/inference` and `/cohere` prefixes and leaves `/pause`, `/load`, `/metrics`, `/tokenize` and others open, and vLLM's security page says to deploy behind a reverse proxy that allowlists endpoints; `mlx_lm.server` documents no authentication and "is not recommended for production". The cheapest sound form is a Caddy recipe (path allowlist plus one service token held by the gateway); a built-in Herd proxy with per-key identity is about 6–8 h and has no workbook line (`GAP`).
7. **Gateway credential (`PROPOSED`): named principals with hashed, scoped API keys; a key-for-session-cookie exchange for the browser; roles checked at one authorization point; a hash-chained audit log.** Passwords (OWASP minimum Argon2id m=19456 KiB, t=2, p=1) and OIDC are roadmap. Herd's own admin authentication belongs to the separate Herd project. Per-user keys for the OpenAI-compatible endpoint belong to the gateway's facade, not to Herd, because clients never reach the model directly.
8. **OIDC facts for the buyer conversation:** Microsoft Entra ID delivers app roles in a `roles` claim and caps the `groups` claim at 200 entries for JWTs; AD FS on Windows Server 2019 or later is OIDC-compliant with PKCE, and Microsoft "highly recommends migrating to Microsoft Entra ID instead of upgrading to a newer AD FS version"; Keycloak is 26.8.2 (Apache-2.0); authentik is 2026.8.5 (MIT outside `authentik/enterprise/`).
9. **Identity and audit across layers (`PROPOSED`): one event envelope, two logs, joined by a request id.** Client to gateway carries the user. Gateway to Herd's authenticated admin API carries a service key allowed to act for users plus an on-behalf-of field naming the user. Gateway to engine: the gateway authenticates clients and treats the engine as an internal endpoint, reached only on loopback or through an allowlisting proxy that holds the node's service token. The gateway mints `X-Request-Id` and a W3C `traceparent` on every hop.
10. **Budgets: Werd's 20 h fits chat, streaming, an approvals inbox and a run timeline, nothing more.** Werd is Cut-first but is the only approval surface in the plan; if it is cut, a 3–4 h approval page inside the gateway is needed for the P5-05 capstone demo (`GAP`).

## Findings

### 1. Building Werd in 20 hours

**Constraints that decide the comparison.**

- The gateway is planned as its own FastAPI service on the MIT `langgraph` library with a run/thread API, SSE and an approvals API, because LangChain's Agent Server (`langgraph-api`) is Elastic-2.0 and needs a license key, PostgreSQL and Redis (`docs/research/gateway-governance.md`, Bottom line item 3 and Recommended defaults, "Exposure"). A UI whose LangGraph support means "speaks the Agent Server API" therefore needs an adapter or a second backend.
- Approvals are owned by the gateway: bound to an argument hash, single-use, expiring, approver identity recorded (`docs/research/gateway-governance.md`, Recommended defaults, "HITL"). A client that resumes the graph through a framework call would bypass that store, so Werd must call the approvals API `[analysis]`.
- Werd's stack is chosen on its own merits; Herd's admin UI belongs to the separate Herd project and is not reused here.

**Candidates.**

| Candidate | Version, license, status on 2026-11-05 | Interrupts and approvals out of the box | Streaming with LangGraph | On-prem fit | Effort for one developer |
| --- | --- | --- | --- | --- | --- |
| (a) Tauri 2 + React desktop app | `tauri` 2.12.5, `@tauri-apps/api` 2.12.4, Apache-2.0 OR MIT ([crates.io](https://crates.io/crates/tauri), [npm](https://registry.npmjs.org/@tauri-apps%2Fapi)) | None; everything is built | None; an SSE reader is written by hand | Installs per workstation; needs WebView2 on Windows and WebKitGTK on Linux ([Tauri prerequisites](https://v2.tauri.app/start/prerequisites/)) | The SPA work plus installers, signing and cross-origin calls to the gateway |
| (b) Web SPA served by the gateway | Vite 8.3.6, React 19.3.1, MIT ([npm](https://registry.npmjs.org/vite), [npm](https://registry.npmjs.org/react)) | None; an inbox is built on the gateway's approvals API | The gateway's own SSE stream | One URL, same origin as the API, nothing to install; can be wrapped in Tauri later | The baseline; hour split in §8 |
| assistant-ui | `@assistant-ui/react` 0.15.32, `@assistant-ui/react-langgraph` 0.14.38, `@assistant-ui/react-ag-ui` 0.1.1, MIT; repository pushed 2026-11-05 ([npm](https://registry.npmjs.org/@assistant-ui%2Freact), [repo](https://github.com/assistant-ui/assistant-ui)) | Its LangGraph runtime lists interrupts as a feature; hooks `useLangGraphInterruptState` and `useLangGraphSendCommand` (names from a docs search summary; signatures `[unverified]`) | The LangGraph runtime lists "A LangGraph Cloud API server" as a requirement ([docs](https://www.assistant-ui.com/docs/runtimes/langgraph/overview)); for custom backends the docs offer `LocalRuntime`, `ExternalStoreRuntime`, `DataStream`, `AssistantTransport` ([Picking a runtime](https://www.assistant-ui.com/docs/runtimes/pick-a-runtime)) | A component library with no server | Low as primitives over `ExternalStoreRuntime`; pre-1.0 API churn is the risk |
| LangGraph Agent Chat UI | MIT; "This repository was archived by the owner on Nov 3, 2026" ([repo](https://github.com/langchain-ai/agent-chat-ui)) | "will automatically fetch and display any interrupted threads" ([LangChain UI docs](https://docs.langchain.com/oss/python/langgraph/ui)) | Connects to an Agent Server deployment URL and graph id (same page) | Next.js app; README: "The API passthrough does not authenticate your callers" | Not adoptable: archived and bound to the Agent Server API. Reading material only |
| LangChain `useStream` hook | `@langchain/react` 1.2.11, `@langchain/langgraph-sdk` 1.13.0, MIT ([npm](https://registry.npmjs.org/@langchain%2Freact)) | `interrupt` / `interrupts`, resumed with `respond(response, options?)` and `respondAll(...)` ([reference](https://reference.langchain.com/javascript/langchain-react/use-stream)) | Default transports `"sse"` and `"websocket"` need `assistantId` plus `apiUrl`; a custom `AgentServerAdapter` "Replaces the built-in transport stack entirely" (same page) | A hook with no server | Implementing `AgentServerAdapter` against a wire contract the reference does not document costs more than a plain SSE reader `[analysis]` |
| CopilotKit with AG-UI | CopilotKit v1.84.1 (2026-11-03), MIT ([repo](https://github.com/CopilotKit/CopilotKit)); `@ag-ui/core` 1.0.4, `ag-ui-protocol` 1.0.0 (2026-09-17), `ag-ui-langgraph` 0.0.47, MIT ([PyPI](https://pypi.org/project/ag-ui-protocol/), [PyPI](https://pypi.org/project/ag-ui-langgraph/)) | `useInterrupt` from `@copilotkit/react-core/v2` renders a LangGraph `interrupt()` ([docs](https://docs.copilotkit.ai/langgraph/human-in-the-loop/interrupt-flow)) | Through AG-UI; LangGraph is a supported "Partnership" integration ([AG-UI introduction](https://docs.ag-ui.com/introduction)) | With a Python agent the CopilotKit runtime is a separate Node process between React and the AG-UI bridge ("On Python, the CopilotKit runtime is a separate Node process"; [LangChain docs](https://docs.langchain.com/oss/langchain/frontend/integrations/copilotkit)); the quickstart mentions `COPILOTKIT_LICENSE_TOKEN`, whose need when self-hosted is `[unverified]` | A third service to run and secure; its interrupt flow resumes the graph itself, bypassing the gateway's approval store `[analysis]` |
| Vercel AI SDK UI | `ai` 7.0.163, `@ai-sdk/react` 4.0.167, `@ai-sdk/langchain` 3.0.163, Apache-2.0, published 2026-11-05 ([npm](https://registry.npmjs.org/ai)) | `toolApproval` on the server, `addToolApprovalResponse` on the client, part states `approval-requested`, `approval-responded`, `output-denied` ([docs](https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-tool-usage)) | The UI message stream is SSE; a non-JS backend can produce it by setting `x-vercel-ai-ui-message-stream: v1` ([stream protocol](https://ai-sdk.dev/docs/ai-sdk-ui/stream-protocol)) | A library; no hosted dependency | Approval is "answer inside the chat turn"; an inbox across threads, hash binding and expiry stay custom. Several releases a day on a major-7 line means strict pinning |
| LibreChat | MIT; repository moved to `LibreChat-AI/LibreChat`, pushed 2026-11-05 ([repo](https://github.com/LibreChat-AI/LibreChat)) | No LangGraph interrupt integration found `[unverified]` | No LangGraph run-API client found `[unverified]` | Self-hosted, but a full multi-user product with its own backend and user database `[unverified]` | Two auth systems to integrate and a large app to fork; out of scale for 20 h `[analysis]` |
| Open WebUI | v0.13.0 (2026-11-03); "Open WebUI License" ([LICENSE](https://github.com/open-webui/open-webui/blob/main/LICENSE)) | No approval inbox `[unverified]` | Speaks OpenAI-compatible endpoints; a LangGraph run API needs custom code `[unverified]` | Self-hosted. Licensees are "strictly prohibited from altering, removing, obscuring, or replacing any 'Open WebUI' branding" unless end users do "not exceed fifty (50) within any rolling thirty (30) day period", or with written permission or an enterprise license | Cannot ship as "Werd" to a mid-to-large firm without an enterprise license |
| Chainlit | 2.12.0 (2026-08-25), Apache-2.0; "archived by the owner on Oct 15, 2026"; README: "As of May 1st 2025, the original Chainlit team has stepped back from active development" ([repo](https://github.com/Chainlit/chainlit), [PyPI](https://pypi.org/project/chainlit/)) | Not evaluated further | Not evaluated further | Python server, self-hosted | Not adoptable: archived |

**Reading of the table.**

- No candidate delivers "streaming with LangGraph plus an approvals inbox" against a self-built FastAPI gateway without adapter work. The closest ones (Agent Chat UI, `useStream`, assistant-ui's LangGraph runtime) are bound to the Agent Server API that the gateway brief rules out.
- (a) and (b) share all UI code. (a) adds a Rust shell, an installer per OS and cross-origin calls from the webview; it adds nothing the demo needs. (b) can be wrapped later because a Tauri frontend is a static web bundle `[analysis]`.
- The inbox is small once the gateway exposes approvals: a list of pending items, a detail view (unified diff or command preview, argument hash, attached findings, expiry) and a decision call. The archived Agent Inbox is a pattern to copy, not a dependency (`docs/research/gateway-governance.md` §4, precedents table).

### 2. Protocols between Werd and the gateway

**SSE versus WebSocket for run events.**

| Property | Server-Sent Events | WebSocket |
| --- | --- | --- |
| Direction | Server to client; commands go by ordinary `POST` | Bidirectional |
| Server support | Built into FastAPI since 0.135.0: `from fastapi.sse import EventSourceResponse, ServerSentEvent`; `id`, `event`, `retry` fields; "a 'keep alive' `ping` comment every 15 seconds"; sets `Cache-Control: no-cache` and `X-Accel-Buffering: no`; works with any HTTP method ([FastAPI docs](https://fastapi.tiangolo.com/tutorial/server-sent-events/)). FastAPI is 0.162.0 ([PyPI](https://pypi.org/project/fastapi/)) | Starlette WebSocket routes; reconnect and resume are hand-written `[analysis]` |
| Reconnect and resume | The browser reconnects by itself and sends the last `id` as `Last-Event-ID`; `retry` sets the delay (`id` and `retry`: [MDN](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events); `Last-Event-ID`: [HTML Standard §9.2.4](https://html.spec.whatwg.org/multipage/server-sent-events.html#the-last-event-id-header) and the FastAPI page above) | None in the protocol |
| Auth | `EventSource` takes only a URL and `withCredentials`, so no `Authorization` header (`dictionary EventSourceInit { boolean withCredentials = false; }`, [HTML Standard §9.2.2](https://html.spec.whatwg.org/multipage/server-sent-events.html#the-eventsource-interface); MDN shows the same single option): use a same-origin cookie, or read the stream with `fetch()` `[analysis]` | Cookie on the handshake; the server must check `Origin` `[analysis]` |
| Limits | "When not used over HTTP/2, SSE suffers from a limitation to the maximum number of open connections ... (6)", per browser and domain; HTTP/2 negotiates about 100 streams (MDN) | No such limit |
| Proxies | An ordinary HTTP response; proxy buffering must be off | Each proxy must allow the upgrade |

Nothing in a chat-plus-approvals client needs client-to-server streaming, so SSE is sufficient `[analysis]`. While the gateway is served over HTTP/1.1, use one multiplexed stream per tab (run events and approval notifications together).

**AG-UI.** "An open, lightweight, event-based protocol" that "was born from CopilotKit's initial partnership with LangChain and CrewAI" and builds on HTTP and WebSockets ([introduction](https://docs.ag-ui.com/introduction)). Packages: `ag-ui-protocol` 1.0.0 (PyPI, 2026-09-17), `@ag-ui/core` and `@ag-ui/client` 1.0.4 (npm, 2026-11-05), MIT; the repository's latest release tag is `release/2026-11-05` ([repo](https://github.com/ag-ui-protocol/ag-ui)). Interrupts ([concepts](https://docs.ag-ui.com/concepts/interrupts)):

- `RUN_FINISHED` carries an optional `outcome`; the interrupt variant is `{type: "interrupt", interrupts: [...]}`.
- Each interrupt has `id`, `reason` (`tool_call`, `input_required`, `confirmation`, or a namespaced string), `message`, `toolCallId`, `responseSchema`, `expiresAt`, `metadata`, `subagentRunId`.
- The client resumes by sending the next `RunAgentInput` on the same `threadId` with a `resume` array of `{interruptId, status: "resolved" | "cancelled", payload?, metadata?}` (`payload` is omitted when cancelled). A denial goes inside `payload` with status `resolved`. A resume past `expiresAt` produces `RunError`.
- LangGraph mapping: `ag-ui-langgraph` (PyPI 0.0.47) and `@ag-ui/langgraph` (npm 0.0.45) accept `resume[]`, but emitting the structured interrupt outcome is opt-in (`emit_interrupt_outcome`, off by default); the default is a legacy `CustomEvent` named `on_interrupt`.

The core protocol is 1.0; the LangGraph adapter is not.

**LangGraph's React hook.** `useStream` from `@langchain/react` v1 replaces the hook that shipped in `@langchain/langgraph-sdk/react`. In v1, `FetchStreamTransport` is no longer exported (use `HttpAgentServerAdapter`), `reconnectOnMount` and `joinStream` are removed ("Re-attach is automatic"; "Remounting the hook with the right `threadId` rejoins automatically"), and the `command: {resume}` submit option is replaced by `stream.respond()` ([migration guide](https://reference.langchain.com/javascript/langchain-react/migration)). The reference does not list the endpoint paths a custom backend must offer ([use-stream](https://reference.langchain.com/javascript/langchain-react/use-stream)). For Werd it is a design reference, not a dependency.

**Resumable streams without the Agent Server** `[analysis]`. The gateway's audit table assigns every event a gapless `seq` (`docs/research/gateway-governance.md` §3, minimal event schema). If the run stream uses that sequence as the SSE `id`, a reconnect with `Last-Event-ID` replays from the store and no separate buffer is needed. On mount Werd loads thread state and pending approvals by `GET`, then opens the stream. Token deltas are not audit events; replaying them is optional because the final message is in the thread state.

**Agent-inbox pattern.** The shapes to share are LangChain's HITL middleware shapes (`action_requests` / `review_configs`; `approve`, `edit`, `reject`, `respond`) and the gateway's approval record (`docs/research/gateway-governance.md` §4, "What an approval request carries", "Decisions" and the precedents table). Werd needs three calls: list pending approvals for the signed-in user, fetch one (preview, argument hash, findings, expiry), post a decision. A new approval is announced on the SSE stream so the inbox badge updates without polling.

### 3. Herd headless

**Interface this plan relies on.** Herd's headless mode and web admin UI are designed and built in the separate Herd project, which owns their internal structure. What this plan's components rely on:

- Herd runs as a service with no desktop session.
- Herd exposes an authenticated admin API and an event stream; the gateway is one of its clients.
- `PROPOSED` requirement: the admin API listens on loopback unless an operator configures remote access through a secure remote connection or one of the TLS options below.

**Running as a service.** Generic operating-system facts for any service of this kind:

| OS | Option | Facts | Fit |
| --- | --- | --- | --- |
| Linux | systemd system unit, dedicated service account | Starts at boot with no login; the service manager delivers `SIGTERM` on stop. Readiness notification is available through the `sd_notify` protocol | A Linux serving node and any buyer deployment |
| Linux | systemd user unit plus lingering | `loginctl enable-linger`: "a user manager is spawned for the user at boot and kept around after logouts" ([loginctl(1)](https://www.freedesktop.org/software/systemd/man/latest/loginctl.html)) | A development node without root-owned files |
| Windows | Windows service | A service must report its status to the service control manager. "All services run in Terminal Services session 0" ([Interactive Services](https://learn.microsoft.com/windows/win32/services/interactive-services)). Direct3D works in session 0 since Windows 8 ([Direct3D 11.1 features](https://learn.microsoft.com/windows/win32/direct3d11/direct3d-11-1-features#use-direct3d-in-session-0-processes)); for CUDA the evidence conflicts: NVIDIA forum threads report no device visible from a service ([thread](https://forums.developer.nvidia.com/t/cuda-code-does-not-run-in-the-windows-service/29374), [thread](https://forums.developer.nvidia.com/t/cudagetdevicecount-fails-to-detect-device-in-windows-service/273671); dates and driver versions not confirmed), while Ollama ships a standalone zip "containing only the Ollama CLI and GPU library dependencies for Nvidia" for "running it as a system service via `ollama serve` with tools such as" NSSM ([Ollama docs](https://docs.ollama.com/windows)), which implies but does not state that the GPU is usable from a service | Roadmap; CUDA from session 0 is `[unverified]` and needs a test on a Windows host first |
| Windows | Task Scheduler | Logon type `TASK_LOGON_INTERACTIVE_TOKEN`: "User must already be logged on. The task will be run only in an existing interactive session"; `TASK_LOGON_S4U`: "the task will run in a non-interactive desktop" ([TASK_LOGON_TYPE](https://learn.microsoft.com/windows/win32/api/taskschd/ne-taskschd-task_logon_type)). That the UI options "Run only when user is logged on" and "Run whether user is logged on or not" map to these two behaviors is `[unverified]`: the troubleshooting guide cited in the draft does not say it | v1: an at-logon task that starts the service |
| macOS | LaunchDaemon in `/Library/LaunchDaemons` | "a daemon should not care whether a user is logged in"; globally installed jobs "must be owned by the root user" (Apple, Creating Launch Daemons and Agents, documentation archive). MLX on Metal from a daemon with no GUI session is `[unverified]` | Roadmap |
| macOS | LaunchAgent in `~/Library/LaunchAgents` | "specific to a given logged-in user and executes only while that user is logged in" (same page) | v1 |

**Graceful shutdown.** A graceful shutdown waits for open connections, and an SSE stream never ends by itself, so a service that streams events must close its streams on shutdown or give the wait a deadline `[analysis]`.

**TLS.**

| Option | Facts | Fit |
| --- | --- | --- |
| In process | The service terminates TLS itself with a certificate from the operator, or a self-signed one | 2–3 h plus certificate handling in the UI; roadmap |
| Behind Caddy | Caddy v2.11.9 (2026-11-05), Apache-2.0 ([repo](https://github.com/caddyserver/caddy)). For IP addresses and names ending in `.localhost`, `.local`, `.internal` or `.home.arpa` it "generates its own certificate authority (CA) and uses it to sign certificates"; "It is the system administrator's responsibility to ensure Caddy's root CA is properly added to the necessary trust stores" ([Automatic HTTPS](https://caddyserver.com/docs/automatic-https)) | Zero Herd code; one Caddyfile in the docs; the firm's IT distributes one root certificate |
| None, loopback only | The service listens on loopback only | v1 default; remote admin through a secure remote connection |

### 4. Auth for a small on-prem deployment

**Local users with passwords and server-side sessions.**

- Hashing: OWASP's first choice is "Use Argon2id with a minimum configuration of 19 MiB of memory, an iteration count of 2, and 1 degree of parallelism" (m=19456, t=2, p=1) ([Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)). The library choice for Herd belongs to the separate Herd project.
- Sessions: a server-side session store whose cookie holds only the session id, set `SameSite=Strict`, `Secure` and `HttpOnly`.
- Identity middleware that resolves a principal from a cookie or a bearer key is small `[analysis]`; key-only sign-in needs no login framework.
- Passwords bring a login form, a first-run bootstrap, a change-password flow and lockout handling: about 4 h on top of sessions `[analysis]`, for a store that OIDC replaces at a real buyer.

**Hashed, scoped, per-user API keys.** `PROPOSED` format: `<prefix>_<key id>_<secret>`, the secret being at least 32 random bytes; store the key id, SHA-256 of the secret, owner, scopes, created, expires and last-used; compare in constant time. A fast hash is appropriate because the secret is high-entropy and verification runs on every request `[analysis]`. The key is shown once. Scopes separate reading, changing, and acting on behalf of another user.

Where "per-user keys for the OpenAI-compatible endpoint" belong: the plan's architecture rule is that clients never reach the model directly, and the gateway brief places an OpenAI-compatible facade with one key per project in the gateway (`docs/research/gateway-governance.md` §2, closing paragraph). End-user inference keys are therefore a gateway feature; Herd's keys guard its admin API and identify the gateway `[analysis]`.

**OIDC single sign-on.**

| Identity provider | Facts | Note |
| --- | --- | --- |
| Microsoft Entra ID | App roles arrive in a `roles` claim; the app must handle a missing claim and several values ([Configure group claims and app roles](https://learn.microsoft.com/security/zero-trust/develop/configure-tokens-group-claims-app-roles)). The `groups` claim holds at most 200 groups in a JWT; above that it is replaced by an overage indicator and the app must call Microsoft Graph; "Groups assigned to the application" needs a P1 license and ignores nested groups (same page). Microsoft recommends app roles over groups for new applications ([group claims](https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-fed-group-claims)) | Map app roles to the service's roles. It is a cloud service: sign-in needs egress to Microsoft, so under the on-prem rule it is an optional path the buyer chooses |
| AD FS | Authorization code flow at `/adfs/oauth2/authorize` and `/adfs/oauth2/token`; PKCE "applies to AD FS 2019 and later"; on-behalf-of is listed among supported flows; "Microsoft highly recommends migrating to Microsoft Entra ID instead of upgrading to a newer AD FS version" ([AD FS OpenID Connect/OAuth flows](https://learn.microsoft.com/windows-server/identity/ad-fs/overview/ad-fs-openid-connect-oauth-flows-scenarios)). AD FS on Windows Server 2016 "doesn't support PKCE and still uses resources (not scopes)" ([MSAL.NET AD FS support](https://learn.microsoft.com/entra/msal/dotnet/acquiring-tokens/desktop-mobile/adfs-support)) | The Microsoft option that keeps sign-in on-prem; treat 2019 as the floor |
| Keycloak | 26.8.2 (2026-11-05), Apache-2.0 ([repo](https://github.com/keycloak/keycloak)) | Self-hosted; the natural demo IdP. Federation to Active Directory over LDAP `[unverified]` |
| authentik | 2026.8.5 (2026-10-21); MIT except "All content that resides under the 'authentik/enterprise/' directory" ([LICENSE](https://github.com/goauthentik/authentik/blob/main/LICENSE)) | Self-hosted alternative |

The OIDC library choice for Herd belongs to the separate Herd project. On the gateway side, an authorization-code-with-PKCE login (discovery, state, nonce, ID-token validation, role-claim mapping, tested against Keycloak) can use Authlib 1.9.5 (BSD-3-Clause; [PyPI](https://pypi.org/project/authlib/)).

**Roles.** Herd's admin API roles belong to the separate Herd project.

**How the engine endpoint is protected.**

| Engine | What it offers | Source |
| --- | --- | --- |
| llama.cpp `llama-server` | `--api-key KEY`: "multiple keys can be provided as a comma-separated list"; `--api-key-file FNAME`: "one per line"; `/health` "is public (no API key check)"; TLS only when built with OpenSSL (`--ssl-key-file`, `--ssl-cert-file`). Its own deployment table says, for public exposure, "set an API key, put the server behind a reverse proxy" | [server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) |
| vLLM | `--api-key` / `VLLM_API_KEY` authenticates "only for endpoints under the `/v1`, `/v2`, `/inference`, and `/cohere` path prefixes". Unauthenticated even with a key: `/invocations`, `/pooling`, `/classify`, `/score`, `/rerank`, `/pause`, `/resume`, `/abort_requests`, `/update_weights`, `/metrics`, `/tokenize`, `/detokenize`, `/health`, `/version`, `/load` and others. "Do not rely exclusively on `--api-key`"; "Deploy vLLM behind a reverse proxy ... that explicitly allowlists only the endpoints you want to expose" | [vLLM security guide](https://docs.vllm.ai/en/latest/usage/security/) |
| `mlx_lm.server` | No authentication option documented; "The MLX LM server is not recommended for production as it only implements basic security checks" | [SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md) |

So the premise that the engines offer "at most one shared API key" is wrong in both directions: llama.cpp takes several keys, and for vLLM and MLX a key is either partial or absent. In every case the keys carry no identity, scope or usage record. A reverse proxy in front of an engine bound to loopback is the uniform control. Two forms:

- **External proxy (Caddy or nginx):** a path allowlist (`/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/models`, `/health`), one bearer token per node held by the gateway, TLS. No Herd code; a recipe in the docs. Identity at the node is "the gateway" `[analysis]`.
- **Built into the serving layer:** an authenticating proxy in front of the engine is a choice for the separate Herd project, outside this plan.

**Per-user usage accounting.** `llama-server` chat completions include "a standard `usage` object" and a `timings` object (server README); `mlx_lm.server` responses include `usage` (SERVER.md). For streamed responses llama.cpp's placement of the usage chunk has differed from OpenAI's `stream_options: {"include_usage": true}` behavior ([issue 16048](https://github.com/ggml-org/llama.cpp/issues/16048), "server is always sending usage statistic"; [issue 15443](https://github.com/ggml-org/llama.cpp/issues/15443), "Usage statistics in chat streams added to slightly different chunk from OpenAI Streaming API"; both closed, current behavior not tested); vLLM's streaming usage behavior is `[unverified]`. The gateway already plans `model.called` / `model.returned` events with token counts and the actor (`docs/research/gateway-governance.md` §3, event taxonomy), so per-user accounting belongs there in v1; a Herd proxy would have to parse the tail of each stream to match it `[analysis]`.

### 5. Herd's audit log and the gateway's audit trail

- The gateway brief proposes one envelope for both: `event_id`, `ts`, `actor`, `type`, `prev_hash`, `hash`, with a request id propagated from client to gateway to Herd (`docs/research/gateway-governance.md`, Recommended defaults, "Shared contracts"); its full schema adds `seq`, `run_id`, `thread_id`, `subject`, `payload`, `trace_id` (same brief, §3). Option K1 gives Herd its own append-only log, shaped like the gateway's record.
- One schema or two: **one envelope, two stores, two type namespaces** `[analysis]`. Each service writes its own log, because each must record its own actions when the other is not running. Herd's event types live in their own namespace and do not overlap the gateway's. A shared envelope lets one verify command and one viewer read both.
- Herd records audit events for its admin actions and serving lifecycle; their content is defined by the separate Herd project.
- Correlation: the gateway generates a request id per outbound call and sends `X-Request-Id` plus `traceparent`. W3C Trace Context is a Recommendation (23 November 2021); `traceparent` is `version-trace-id-parent-id-trace-flags` with a 32-hex trace id and a 16-hex parent id ([W3C](https://www.w3.org/TR/trace-context/)). `PROPOSED`: Herd records both in its event and echoes `X-Request-Id` in the response. Do not rely on the engines to log or return the id: vLLM has `--enable-request-id-headers` ("If specified, API server will add X-Request-Id header to responses"; [vLLM serve CLI](https://docs.vllm.ai/en/latest/cli/serve/)), but whether it echoes an inbound id is `[unverified]`, and no equivalent was checked for `llama-server` or `mlx_lm.server`.
- Actor shape for both logs: `{kind: user | service | system, id, on_behalf_of}`; `on_behalf_of` is filled only when the calling key is allowed to act for users.

### 6. Identity across layers

| Hop | Options | Notes |
| --- | --- | --- |
| Client to gateway (the user) | (1) A static API key per named user, exchanged for a session cookie by Werd; (2) OIDC sign-in at the gateway | The gateway brief already proposes (1) for v1 behind a principal interface (`docs/research/gateway-governance.md` §4, "Approver identity") |
| Gateway to Herd admin API | (1) Service key only; (2) service key allowed to act for users, plus an on-behalf-of field naming the user; (3) forward the user's OIDC token and validate it at Herd; (4) OAuth 2.0 Token Exchange, [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693), or the IdP's on-behalf-of flow | (2) is the trusted-subsystem pattern: Herd trusts the on-behalf-of field only from a key allowed to act for users, and logs both identities. (3) and (4) need OIDC at both services |
| Gateway to engine | (1) Loopback only; (2) the node's service token at an allowlisting proxy, or the engine's own key; (3) Herd API key at a built-in proxy | The gateway authenticates clients and treats the engine as an internal endpoint; the user's identity stays in the gateway's audit; the request id links the records |

The simplest sound design for the capstone `[analysis]`: user key or session at the gateway; one service key per Herd node, allowed to act for users; one service token per engine endpoint; `X-Request-Id` on every hop. The user is authenticated once, at the gateway; downstream services authenticate the gateway and record whom it says it acts for. When OIDC arrives, only the first hop changes.

One environment detail matters for "loopback only" when the gateway runs in WSL2 and an inference service runs natively on the Windows host. WSL2's default networking mode is NAT, and in that mode a Linux process reaches a Windows-host server only through the host's IP address ("you need to use the IP address of your host machine"), so a Windows service bound to `127.0.0.1` is not reachable from WSL2. Only mirrored mode (`networkingMode=mirrored` in `.wslconfig`, Windows 11 22H2 or later) lets Linux "Connect to Windows servers from within Linux using the localhost address `127.0.0.1`" ([Microsoft, Accessing network applications with WSL](https://learn.microsoft.com/windows/wsl/networking)). A machine with no `.wslconfig` setting is on the NAT default. The single-machine case therefore needs either mirrored mode or a non-loopback bind on the Windows side, and a non-loopback bind needs a token. Whether a Windows firewall rule is also needed for the WSL2-to-host call is `[unverified]`.

### 7. Security baseline for an internal web admin UI

| Control | Baseline | Source |
| --- | --- | --- |
| CSRF | Cookie-authenticated, state-changing requests are checked with Fetch Metadata plus an origin fallback. OWASP: `Sec-Fetch-Site` is "the primary signal for CSRF protection" and an origin-check fallback "is a mandatory requirement"; "SameSite is useful as a defense-in-depth control but it does not replace a proper CSRF defense". No mutation behind `GET`. Requests authenticated by a bearer key carry no ambient credential `[analysis]` | [OWASP CSRF Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) |
| CORS | None. The UI and API are same-origin, so no `CorsLayer` is added and cross-origin reads fail by default. If the desktop shell later connects to a remote daemon, allowlist that one origin and use bearer keys, never a wildcard with credentials `[analysis]` | – |
| Host header | Reject requests whose `Host` is not an allowlisted name, to stop DNS rebinding against a loopback daemon `[analysis]`. A proxy must forward `Origin` and `Host` unchanged so origin checks still work `[analysis]` | – |
| CSP | Start from `default-src 'self'; script-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'`, with `style-src 'self'` relaxed only as far as React inline style attributes require `[unverified by build]`. Add `X-Content-Type-Options: nosniff` and `Referrer-Policy: no-referrer` | – |
| Cookie flags | `__Host-` prefix (OWASP: such a cookie "Cannot be (over)written from another subdomain"), `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/`, idle expiry, a new session id at sign-in. Rotate the session id at sign-in. Whether a `__Host-` name is accepted over `http://localhost` (the loopback default) is `[unverified]`; test before fixing the name | OWASP page above |
| Rate limiting | Throttle sign-in and failed key verification per client address, with a counter in the store or a rate-limiting middleware. Behind a proxy the client address comes from a forwarded header that must be trusted explicitly `[analysis]` | – |
| Secrets at rest | API keys are stored only as hashes. Remaining secrets: a Hugging Face token, later an OIDC client secret, a TLS key and an audit signing key. A headless Linux service has no unlocked Secret Service session `[unverified]`, so a service uses a file readable only by its service account plus environment overrides; an OS keychain suits a desktop app | – |
| Dangerous inputs | Any admin setting that names a program, passes engine arguments or makes the server contact a given host and port amounts to program execution or a server-side request. Admin-only, validated, and never reachable without authentication | `[analysis]` |
| Bind policy | Loopback by default; refuse a non-loopback bind until at least one admin key exists; warn when serving plain HTTP on a non-loopback address | `PROPOSED` |
| Logs | Mark `Authorization` and `Cookie` as sensitive so they never reach request logs | – |

### 8. What must be cut, and what a minimal version demonstrates

**P2-06, 24 h.** Herd's headless service and admin interface are built in the separate Herd project; its work breakdown is not reproduced here. What this plan needs from it is the interface in §3: Herd runs without a desktop session, exposes an authenticated admin API with an event stream, and stays on loopback unless remote access is configured. Cut from v1 at the interface level: boot-time start without a signed-in user on Windows and macOS, and in-process TLS. Demonstrates: a browser managing a Linux node's Herd over a secure remote connection.

**Herd's admin authentication** is designed and estimated in the separate Herd project; this plan relies only on the interface in §3.

**Werd, 20 h (`PROPOSED` v1 scope).**

| Work | Hours |
| --- | --- |
| Scaffold (Vite, React, Tailwind, Zustand), sign-in by key, served by the gateway | 3 |
| Chat thread with streaming over SSE, tool-call cards, route badge (local or cloud) | 6 |
| Approvals inbox: list, detail with diff or command preview and findings, approve or deny with a reason | 5 |
| Run timeline: the audit events of the current run, read-only | 2 |
| Reconnect and reload behavior; error states | 2 |
| Smoke tests and demo polish | 2 |

Cut from v1: the `edit` decision (changing arguments before approval), thread history and search, file upload, a Tauri wrapper, notifications, theming, token-level replay after reconnect. Demonstrates: a question answered with citations from the GIS corpus, a proposed write paused, the diff and the standards-check findings shown to a named approver, the decision recorded, and the same events visible in the audit timeline: the Gate 3 story on one screen.

If Werd is cut under the priority rule, the approval surface the capstone demo needs still has to exist. The smallest substitute is one static page (pending list, preview, approve or deny) served by the gateway, about 3–4 h, or a command-line approver, about 2 h `[analysis]`.

## Options and trade-offs

**A. How Werd is built (SDD-11)**

| Option | Solo developer, 20 h | On-prem buyer |
| --- | --- | --- |
| A1. Web SPA served by the gateway | One codebase, same origin, no installer; all 20 h go to features | A URL behind the firm's network; nothing on workstations |
| A2. Tauri 2 desktop app | Adds packaging, signing and cross-origin work | A desktop install per user; update management |
| A3. Adopt a chat product (LibreChat, Open WebUI) | Integration and fork maintenance instead of building; approvals still custom | A second user store; Open WebUI branding terms |
| A4. CopilotKit with AG-UI | Fast chat UI and interrupt rendering; a Node runtime to operate; approvals bypass the gateway store unless reworked | Three services where two would do |

**B. Chat components inside Werd (SDD-11)**

| Option | Solo | Buyer |
| --- | --- | --- |
| B1. assistant-ui primitives over `ExternalStoreRuntime` | Saves thread, composer, markdown and auto-scroll work; pre-1.0, pin exactly | MIT, no runtime service |
| B2. Hand-rolled React components | No dependency risk; 2–3 h more UI work | Nothing to review |
| B3. Vercel AI SDK `useChat` with a custom stream | Mature hook; the gateway must emit the UI message stream format | Apache-2.0; fast-moving dependency |

**C. Run-event transport (SDD-11 with SDD-10)**

| Option | Solo | Buyer |
| --- | --- | --- |
| C1. SSE plus `POST` | Built into FastAPI; resume through `Last-Event-ID` | Plain HTTP through proxies; cookie auth |
| C2. WebSocket | More code for reconnect, resume and origin checks | Some proxies need configuration |
| C3. Polling | Trivial; poor for token streaming | Works everywhere |

**D. Event vocabulary on the stream (SDD-10 decides; SDD-11 consumes)**

| Option | Solo | Buyer |
| --- | --- | --- |
| D1. Gateway-native events: the audit event types plus message deltas, with AG-UI's interrupt and resume field names | One vocabulary for the audit log and the UI; no adapter | The stream is the audit trail, live |
| D2. AG-UI 1.0 events, emitted from the gateway with `ag-ui-protocol` types | Typed events on both sides; any AG-UI client could attach; a mapping layer to maintain | A named open protocol |
| D3. The Agent Server streaming protocol through a custom `AgentServerAdapter` | Unlocks `useStream`; the contract is not documented for third-party backends | Ties the client to LangChain's SDK cadence |

**E–F. Herd's internal structure and admin API style** belong to the separate Herd project and are not compared here; this plan relies only on the interface in §3.

**G–H. Service model and TLS** for Herd belong to the separate Herd project and are not compared here.

**I. Credential for Herd's admin API and UI (the separate Herd project's design)**

| Option | Solo, 16 h | Buyer |
| --- | --- | --- |
| I1. Static tokens with roles in a config file | Smallest; no rotation, no hashing, no UI | Pilot only |
| I2. Named principals with hashed, scoped API keys; key-for-cookie exchange for the browser | Fits 16 h with audit; no password flows | Per-person accountability; keys are revocable; no SSO |
| I3. Local users with Argon2id passwords and sessions, plus API keys | About 4 h over budget | Familiar sign-in; another password store to govern |
| I4. OIDC against the firm's IdP | 6–8 h over budget | What a production deployment will ask for |

**J. Engine endpoint protection (SDD-00, with the separate Herd project)**

| Option | Solo | Buyer |
| --- | --- | --- |
| J1. Engine on loopback; gateway on the same host | 0 h; does not work from WSL2 to the Windows host under default NAT networking (§6) | True only where gateway and engine share a host and a loopback |
| J2. Engine's own key (`--api-key-file` for llama.cpp) | 1–3 h; nothing equivalent for MLX; partial for vLLM | A shared secret per node |
| J3. External allowlisting proxy (Caddy) with one service token | A documented recipe, no Herd code | Matches vLLM's own guidance; identity at the node is "the gateway" |
| J4. Serving-layer authenticating proxy | A separate Herd project choice, outside this plan | Per-key identity and a request log at the node |

**K. Audit schema (SDD-00, SDD-10, with the separate Herd project)**

| Option | Solo | Buyer |
| --- | --- | --- |
| K1. One envelope, two stores, joined by request id | One verify tool; Herd works without the gateway | Two logs that an auditor can join |
| K2. Two unrelated schemas | No coordination now; two tools later | Harder to reconcile |
| K3. Herd sends its events to the gateway only | Couples Herd to the gateway | One log; Herd unaudited when the gateway is down |

**L. Identity from gateway to Herd (SDD-00)**

| Option | Solo | Buyer |
| --- | --- | --- |
| L1. Service key only | Nothing to build | Herd's log cannot name the person |
| L2. Service key allowed to act for users, plus an on-behalf-of field | About 1 h inside the key work | Both identities recorded; trust rests on the gateway |
| L3. Forwarded user token or RFC 8693 token exchange | Needs OIDC on both services | End-to-end verifiable identity |

## Recommended defaults

All `PROPOSED`, for Chad to accept or reject.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| A. Werd build | **A1**, web SPA served by the gateway, on Vite, React, Tailwind and Zustand | Every hour goes to the demo surface; same-origin removes CORS and token storage problems |
| B. Chat components | **B1**, assistant-ui over `ExternalStoreRuntime`, with a 2 h timebox; fall back to **B2** if the timebox is exceeded | Saves commodity UI work without binding Werd to a backend protocol |
| C. Transport | **C1**, SSE plus `POST`, one stream per tab | Built into FastAPI; resume is free with event ids |
| D. Event vocabulary | **D1**, gateway-native events with AG-UI's interrupt and resume field names | One vocabulary for audit and UI; an AG-UI facade can be added later without changing Werd's store |
| E–F. Herd internals | Left to the separate Herd project | Outside this plan; only the §3 interface is relied on |
| G–H. Services and TLS | Left to the separate Herd project | Outside this plan; the Caddy proxy (J3) covers remote access |
| I. Credential | **I2** for Werd's sign-in at the gateway | OIDC later replaces only the sign-in step |
| J. Engine endpoint | **J1** only where the gateway and engine share a loopback (same OS; on a WSL2-plus-Windows host only with mirrored networking, §6), **J3** elsewhere, **J2** as an extra layer for llama.cpp and as the minimum on a WSL2-plus-Windows host that stays on NAT; record **J4** as a `GAP` of 6–8 h | Makes "clients never reach the model directly" true across inference nodes without unbudgeted Herd code |
| Usage accounting | In the gateway, from its `model.returned` events | The gateway knows the user; the node does not |
| K. Audit | **K1**; SDD-00 owns the envelope as a JSON Schema | Each service's log must stand alone |
| L. Identity | **L2** | Records the person at both layers for about an hour of work |
| If Werd is cut | Keep 3–4 h for a single approval page in the gateway | The capstone approval goal needs an approval surface |

## Risks, gotchas and unknowns

- **Session cookie over plain HTTP.** With a `Secure` session cookie, a browser reaching the daemon over plain HTTP on a LAN address will not return the cookie, and sign-in appears to fail silently. MDN documents a localhost exception (`Secure`: "sent to the server only when a request is made with the `https:` scheme (except on localhost)"; [Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)), so the loopback default works when the browser is pointed at the name `localhost`. Still `[unverified]`: whether `http://127.0.0.1` gets the same exception, whether a `__Host-` cookie is accepted on `http://localhost` (MDN: such cookies "must be set with the `Secure` attribute by a secure page (HTTPS)"), and Safari's behavior; test early.
- **SSE and shutdown.** An open event stream blocks graceful shutdown unless it is closed explicitly; a systemd stop would then wait for its timeout and kill the engine uncleanly.
- **Six-connection limit.** A second SSE stream per tab (for example a separate approvals stream) exhausts HTTP/1.1 connections after three tabs.
- **Pre-1.0 and fast-moving UI dependencies.** assistant-ui (0.15.x), `ag-ui-langgraph` (0.0.x), the AI SDK (several releases a day). Pin exact versions; do not upgrade during Phase 4.
- **WSL2 to Windows-host loopback.** Under WSL2's default NAT mode the gateway in WSL2 cannot reach a Windows-host service bound to `127.0.0.1` (§6, Microsoft WSL networking page). Such a host needs mirrored networking or a non-loopback bind plus a token; mirrored mode is untested.
- **Trusted on-behalf-of header.** L2 is only as strong as the gateway's key; a leaked gateway key can impersonate any user in Herd's log. Scope the key, restrict it by source address at the proxy, rotate it.
- **Key-only sign-in.** A key pasted into a browser is a long-lived bearer secret; set expiry dates and record last use. It is a pilot posture, not the buyer's end state.
- **Hash chain without an anchor** proves little (see `gateway-governance.md`); Herd's log has the same limitation.
- **Concurrent admins.** Once more than one person is signed in, concurrent configuration writes need serializing `[analysis]`.
- **CSP and inline styles.** A strict `style-src` may break components that set inline styles; verify against the built bundle.
- **Unknowns:** exact signatures of assistant-ui's interrupt hooks; whether CopilotKit needs a license token when self-hosted; LibreChat's and Open WebUI's ability to drive a LangGraph run API; whether `ag-ui-protocol` ships an SSE encoder for Python; whether vLLM echoes an inbound request id, and its streaming usage behavior; `__Host-` cookies on `http://localhost`; Keycloak-to-Active-Directory federation details; whether mirrored WSL networking works on a WSL2-plus-Windows host and whether a Windows firewall rule is needed for WSL2-to-host calls.

## Things that contradict the plan's assumptions

1. **Three of the named "existing open chat UI" candidates are no longer maintained.** `langchain-ai/agent-chat-ui` was archived on 2026-11-03, `langchain-ai/agent-inbox` was archived on 2026-09-20, and `Chainlit/chainlit` was archived on 2026-10-15. Adopting a LangGraph chat UI and adding an inbox is not a shortcut that exists today.
2. **"Streaming with LangGraph out of the box" assumes LangChain's Agent Server.** `useStream`, assistant-ui's LangGraph runtime and Agent Chat UI all speak that server's API; the gateway brief rules the server out (Elastic-2.0, license key). With a self-built FastAPI gateway, Werd's streaming and interrupt handling are custom work inside the 20 h.
3. **The premise that the engines offer "at most one shared API key" is inaccurate, and the real situation is worse.** (The quoted wording comes from the research task.) llama.cpp accepts several keys; vLLM's key leaves operational endpoints such as `/pause` and `/load` unauthenticated and its documentation requires an allowlisting reverse proxy; `mlx_lm.server` has no documented authentication. A proxy in front of each engine is needed when engines run on several nodes, and no workbook line pays for one inside Herd (`GAP`, 6–8 h) — the documented Caddy recipe is the zero-code substitute.
4. **Herd's admin authentication scope belongs to the separate Herd project.** This plan relies only on the interface in §3.
5. **"The desktop app becomes one client" (the roadmap) is a Herd design question.** How the desktop app relates to the headless service is decided in the separate Herd project; this plan needs only the §3 interface.
6. **Per-user API keys for the OpenAI-compatible endpoint do not belong in Herd under the stated architecture.** If clients never reach the model directly, the only caller of an engine is the gateway; end-user keys, labels and usage live in the gateway's facade. SDD-00 should state this boundary so P2-07 is not scoped to build it twice.
7. **Werd is Cut-first, yet it is the only approval surface in the workbook.** The capstone demo's approval goals need a human approving a write on screen. If Werd is cut there is no budgeted substitute (`GAP`, 3–4 h for a page in the gateway).
8. **Open WebUI cannot be rebranded as Werd for the target buyer.** Its license prohibits altering the branding above 50 end users in a rolling 30 days without an enterprise license; the buyer is a mid-to-large firm.
9. **Loopback-only protection fails with more than one inference node.** With one gateway and several inference nodes, engines on the other nodes are reached over the LAN; and where the gateway runs in WSL2 and the engine on the Windows host, they do not share a loopback under WSL2's default NAT networking (§6; mirrored mode is the exception). This corroborates item 5 of `gateway-governance.md`: P2-07 is not upstream of the capstone in the workbook, but a multi-node demo depends on it or on network controls.

## Sources

Repository and workspace files (read 2026-11-05):

- workspace `HANDOFF.md` — architecture and schedule.
- Herd's documented behavior.
- `docs/research/gateway-governance.md` — companion analysis, cited by section because it is being fact-checked in place and its line numbers move.
- Planning notes: hours, dates, architecture statements, binding rules.

External (all accessed 2026-11-05):

- https://github.com/langchain-ai/agent-chat-ui — archived 2026-11-03; README passthrough warning.
- https://github.com/langchain-ai/agent-inbox — archived (GitHub API).
- https://github.com/Chainlit/chainlit and https://pypi.org/project/chainlit/ — archived 2026-10-15; community-maintained notice; 2.12.0, Apache-2.0.
- https://github.com/assistant-ui/assistant-ui, https://registry.npmjs.org/@assistant-ui%2Freact, https://www.assistant-ui.com/docs/runtimes/langgraph/overview, https://www.assistant-ui.com/docs/runtimes/pick-a-runtime — license, versions, LangGraph runtime requirement, runtimes for custom backends.
- https://docs.langchain.com/oss/python/langgraph/ui — Agent Chat UI behavior.
- https://reference.langchain.com/javascript/langchain-react/use-stream, https://reference.langchain.com/javascript/langchain-react/migration, https://registry.npmjs.org/@langchain%2Freact — `useStream` v1 transports, `respond`, removed options, versions.
- https://github.com/CopilotKit/CopilotKit, https://docs.copilotkit.ai/langgraph/human-in-the-loop/interrupt-flow, https://docs.copilotkit.ai/langgraph/quickstart, https://docs.langchain.com/oss/langchain/frontend/integrations/copilotkit — version, `useInterrupt`, runtime arrangement.
- https://docs.ag-ui.com/introduction, https://docs.ag-ui.com/concepts/interrupts, https://github.com/ag-ui-protocol/ag-ui, https://pypi.org/project/ag-ui-protocol/, https://pypi.org/project/ag-ui-langgraph/, https://registry.npmjs.org/@ag-ui%2Fcore — protocol, interrupt and resume shapes, versions.
- https://registry.npmjs.org/ai, https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-tool-usage, https://ai-sdk.dev/docs/ai-sdk-ui/stream-protocol — AI SDK versions, tool approval, stream protocol.
- https://github.com/LibreChat-AI/LibreChat — license, repository move.
- https://github.com/open-webui/open-webui/blob/main/LICENSE — branding clause and 50-user threshold; release v0.13.0 from the GitHub API.
- https://fastapi.tiangolo.com/tutorial/server-sent-events/, https://pypi.org/project/fastapi/ — built-in SSE, version.
- https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events — connection limit, `retry`, `id`, `withCredentials`.
- https://v2.tauri.app/start/prerequisites/ — WebKitGTK and WebView2 requirements.
- Herd interface notes: package-registry and library documentation for the libraries considered for Herd's side; the selection belongs to the separate Herd project.
- https://pypi.org/project/authlib/ — the gateway's OIDC library.
- https://learn.microsoft.com/windows/win32/services/interactive-services, https://learn.microsoft.com/windows/win32/direct3d11/direct3d-11-1-features, https://learn.microsoft.com/windows/win32/api/taskschd/ne-taskschd-task_logon_type — session 0 and scheduled-task sessions.
- https://forums.developer.nvidia.com/t/cuda-code-does-not-run-in-the-windows-service/29374, https://forums.developer.nvidia.com/t/cudagetdevicecount-fails-to-detect-device-in-windows-service/273671, https://docs.ollama.com/windows — conflicting evidence on CUDA from services (forum threads through search summaries; the Ollama page read directly).
- https://www.freedesktop.org/software/systemd/man/latest/loginctl.html — lingering.
- https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html — daemons and agents.
- https://github.com/caddyserver/caddy, https://caddyserver.com/docs/automatic-https — version, license, internal CA.
- https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html — Argon2id parameters.
- https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html — CSRF guidance, `__Host-` prefix.
- https://learn.microsoft.com/security/zero-trust/develop/configure-tokens-group-claims-app-roles, https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-fed-group-claims — Entra roles and group-claim limits.
- https://learn.microsoft.com/windows-server/identity/ad-fs/overview/ad-fs-openid-connect-oauth-flows-scenarios, https://learn.microsoft.com/entra/msal/dotnet/acquiring-tokens/desktop-mobile/adfs-support — AD FS OIDC support and migration advice.
- https://github.com/keycloak/keycloak, https://github.com/goauthentik/authentik/blob/main/LICENSE — versions and licenses.
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — API key flags, public `/health`, `usage` and `timings`.
- https://docs.vllm.ai/en/latest/usage/security/ — API key scope, unauthenticated endpoints, reverse-proxy advice.
- https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md — no authentication documented; production warning; `usage`.
- https://github.com/ggml-org/llama.cpp/issues/16048, https://github.com/ggml-org/llama.cpp/issues/15443 — streaming usage chunk behavior (issue titles and state from the GitHub API).
- https://www.w3.org/TR/trace-context/ — `traceparent`.
- https://www.rfc-editor.org/rfc/rfc8693 — OAuth 2.0 Token Exchange.
- Added by the fact-check (2026-11-05): https://html.spec.whatwg.org/multipage/server-sent-events.html (`EventSourceInit`, `Last-Event-ID`); https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie (`Secure` on localhost, `__Host-`); https://learn.microsoft.com/windows/wsl/networking (NAT and mirrored modes); https://docs.vllm.ai/en/latest/cli/serve/ (`--enable-request-id-headers`); library documentation for Herd's side (Herd interface notes); https://raw.githubusercontent.com/ml-explore/mlx-lm/main/mlx_lm/server.py (argument list); the crates.io, npm, PyPI and GitHub REST APIs for versions, licenses, dates, dependency pins and archive status.

## Verification log (2026-11-05)

Method: each row was checked against a source opened on 2026-11-05 (registry and GitHub REST APIs, raw files, vendor documentation, or the repository as of 2026-11-05). 41 claims: 27 CONFIRMED, 9 CORRECTED, 5 UNVERIFIABLE. Only the J recommendation changed (row 24).

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| 1. `agent-chat-ui` archived 2026-11-03 (README: "The API passthrough does not authenticate your callers"); `agent-inbox` archived; `Chainlit/chainlit` archived 2026-10-15 with the "stepped back" notice; Chainlit 2.12.0, Apache-2.0 | CONFIRMED | `api.github.com/repos/<repo>` returns `archived: true` for all three; repository pages read "archived by the owner on Nov 3, 2026", "Sep 20, 2026", "Oct 15, 2026"; raw READMEs; https://pypi.org/pypi/chainlit/json | Added the `agent-inbox` archive date (2026-09-20) |
| 2. assistant-ui: `@assistant-ui/react` 0.15.32 (2026-10-28), `react-langgraph` 0.14.38, `react-ag-ui` 0.1.1, MIT; the LangGraph runtime requires "A LangGraph Cloud API server"; `ExternalStoreRuntime` is offered for custom backends | CONFIRMED | https://registry.npmjs.org/@assistant-ui%2Freact ; https://www.assistant-ui.com/docs/runtimes/langgraph/overview ; https://www.assistant-ui.com/docs/runtimes/pick-a-runtime | None. The overview page names no interrupt hooks, so the hook names stay `[unverified]` |
| 3. FastAPI has built-in SSE since 0.135.0 (`fastapi.sse`, 15 s keep-alive ping, `Cache-Control` and `X-Accel-Buffering` headers, `Last-Event-ID` resume, any HTTP method); FastAPI is 0.162.0 | CONFIRMED | https://fastapi.tiangolo.com/tutorial/server-sent-events/ ; https://pypi.org/pypi/fastapi/json | None |
| 4. SSE is limited to 6 connections per browser and domain without HTTP/2; `EventSource` accepts only `withCredentials` | CONFIRMED | MDN "Using server-sent events"; https://html.spec.whatwg.org/multipage/server-sent-events.html (`dictionary EventSourceInit { boolean withCredentials = false; }`, §9.2.4) | Citation fixed: the MDN page does not mention `Last-Event-ID` or headers, so the HTML Standard is now cited for both |
| 5. AG-UI: `ag-ui-protocol` 1.0.0 (2026-09-17), `@ag-ui/core` 1.0.4, `ag-ui-langgraph` 0.0.47, `@ag-ui/langgraph` 0.0.45, MIT; interrupt and resume shapes; `emit_interrupt_outcome` is off by default and the legacy `on_interrupt` event is the default | CONFIRMED | PyPI and npm JSON; https://docs.ag-ui.com/concepts/interrupts | Added the `subagentRunId` field and the optional `payload` and `metadata` on resume entries |
| 6. `@langchain/react` 1.2.11 `useStream`: `"sse"` / `"websocket"` need `assistantId` plus `apiUrl`; a custom `AgentServerAdapter` "Replaces the built-in transport stack entirely"; `respond`, `respondAll`; no endpoint paths documented | CONFIRMED | https://registry.npmjs.org/@langchain%2Freact ; https://reference.langchain.com/javascript/langchain-react/use-stream | None |
| 7. CopilotKit v1.84.1 (2026-11-03), MIT; `useInterrupt` from `@copilotkit/react-core/v2`; with a Python agent the runtime is a separate Node process | CONFIRMED | GitHub releases API; https://docs.copilotkit.ai/langgraph/human-in-the-loop/interrupt-flow ; https://docs.langchain.com/oss/langchain/frontend/integrations/copilotkit.md line 64 | Replaced "read through a search summary" with the quoted sentence |
| 8. AI SDK: `ai` 7.0.163, `@ai-sdk/react` 4.0.167, Apache-2.0; `toolApproval`, `addToolApprovalResponse`, part states `approval-requested`, `approval-responded`, `output-denied` | CONFIRMED | https://registry.npmjs.org/ai ; https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-tool-usage | None |
| 9. Open WebUI v0.13.0 (2026-11-03); the license forbids altering the branding above 50 end users in a rolling 30 days without written permission or an enterprise license | CONFIRMED | GitHub releases API; https://github.com/open-webui/open-webui/blob/main/LICENSE clause 4 | None |
| 10. Herd interface notes: library versions, licenses and dates considered for Herd's side; tauri 2.12.5 | CONFIRMED | Package-registry APIs for each | None |
| 11. Herd interface notes: session-library cookie defaults and dependency pins | CONFIRMED | Library documentation and registry dependency listings | None |
| 12. Herd interface notes: license of an OIDC integration library | CORRECTED | Registry API | License corrected; "do not adopt" stands |
| 13. CSRF: OWASP calls `Sec-Fetch-Site` "the primary signal", the origin fallback "a mandatory requirement", SameSite "defense-in-depth", and says a `__Host-` cookie "Cannot be (over)written from another subdomain" | CONFIRMED | OWASP CSRF Prevention Cheat Sheet | None |
| 14. OWASP Argon2id minimum m=19456, t=2, p=1; whether a candidate password-hashing library's defaults (Herd interface notes) equal it | CORRECTED | OWASP Password Storage Cheat Sheet; the candidate library's published parameters | Tag removed; removed from Unknowns |
| 15. `llama-server`: `--api-key` comma-separated list, `--api-key-file` one per line, `/health` public, TLS needs an OpenSSL build, "Public" row advises a reverse proxy, "standard `usage` object" | CONFIRMED | raw `tools/server/README.md` lines 215, 216, 405, 430-435, 482, 1550 | None |
| 16. vLLM `--api-key` covers only `/v1`, `/v2`, `/inference`, `/cohere`; `/pause`, `/load`, `/metrics`, `/tokenize` and others are unauthenticated; "Do not rely exclusively on `--api-key`"; reverse proxy that allowlists endpoints | CONFIRMED | https://docs.vllm.ai/en/latest/usage/security/ | None |
| 17. `mlx_lm.server` documents no authentication and "is not recommended for production as it only implements basic security checks" | CONFIRMED | SERVER.md; raw `mlx_lm/server.py` argument list (`--allowed-origins` is the only access-related flag; no key option) | None |
| 18. Caddy v2.11.9 (2026-11-05), Apache-2.0; internal CA for non-public names; the administrator must distribute the root CA | CONFIRMED | GitHub releases API; https://caddyserver.com/docs/automatic-https | None |
| 19. Entra ID: `roles` claim for app roles; 200 groups per JWT, then an overage indicator and Microsoft Graph; "Groups assigned to the application" needs P1 and ignores nested groups; app roles recommended for new applications | CONFIRMED | Both Microsoft Learn pages cited in §4 | None |
| 20. AD FS: PKCE from Windows Server 2019; `/adfs/oauth2/authorize` and `/adfs/oauth2/token`; on-behalf-of listed; "Microsoft highly recommends migrating to Microsoft Entra ID instead of upgrading to a newer AD FS version"; 2016 "doesn't support PKCE and still uses resources (not scopes)" | CONFIRMED | Both Microsoft Learn pages cited in §4 | None |
| 21. Keycloak 26.8.2 (2026-11-05), Apache-2.0; authentik 2026.8.5 (2026-10-21), MIT outside `authentik/enterprise/` | CONFIRMED | GitHub releases API; raw authentik `LICENSE` | None |
| 22. Herd interface facts in §3 | CONFIRMED | Herd's documented behavior, reviewed 2026-11-05 | None |
| 23. (Merged into 22) | — | — | None |
| 24. Whether WSL2 reaches a Windows-host service bound to `127.0.0.1` "depends on the WSL networking mode `[unverified]`" | CORRECTED | https://learn.microsoft.com/windows/wsl/networking (NAT is the default and needs the host IP; mirrored mode allows `127.0.0.1`, Windows 11 22H2+); a machine without a `.wslconfig` setting uses NAT | §6, the risk list, contradiction 9, option J1 and the J recommendation now state that J1 fails on a WSL2-plus-Windows host under default NAT. **Recommendation changed** |
| 25. Whether browsers accept `Secure` cookies on `http://localhost` is `[unverified]` | CORRECTED | MDN Set-Cookie: "(except on localhost)"; `__Host-` "must be set with the `Secure` attribute by a secure page (HTTPS)" | Risk bullet and cookie-flags row rewritten; `__Host-` on `http://localhost`, `127.0.0.1` and Safari remain `[unverified]` |
| 26. Tauri's `isTauri()` helper: "exact API `[unverified]`" | CORRECTED | https://unpkg.com/@tauri-apps/api@2.12.4/core.d.ts (`declare function isTauri(): boolean`, `@since 2.0.0`) | Tag removed |
| 27. "vLLM's request-id header flag is `[unverified]`" | CORRECTED | https://docs.vllm.ai/en/latest/cli/serve/ (`--enable-request-id-headers`) | Flag named in §5; whether an inbound id is echoed stays `[unverified]` |
| 28. Herd interface notes: the session library's method for rotating a session id | CORRECTED | The session library's documentation | Removed from Unknowns; the cookie-flags row says to rotate the id at sign-in |
| 29. Task Scheduler: "Run only when user is logged on" is interactive and "Run whether user is logged on or not" is non-interactive, cited to the troubleshooting guide | CORRECTED | The cited guide does not say this. https://learn.microsoft.com/windows/win32/api/taskschd/ne-taskschd-task_logon_type defines the interactive-token and S4U behaviors | Citation replaced; the mapping from the two UI labels to those logon types is tagged `[unverified]`. The v1 at-logon task is unaffected |
| 30. "All services run in Terminal Services session 0"; Direct3D usable in session 0 since Windows 8; Ollama ships a zip for running as a service with NVIDIA libraries | CONFIRMED | Microsoft Learn "Interactive Services" and "Direct3D 11.1 features"; https://docs.ollama.com/windows.md lines 91-101 | Ollama quote corrected to the page's wording; "search summary" caveat removed |
| 31. Herd service-host behavior | Moved | The separate Herd project | Removed from this brief |
| 32. Herd interface notes: the candidate HTTP framework's graceful shutdown waits for open connections; its serve page does not mention TLS | CONFIRMED | The framework's documentation | None |
| 33. Werd is P3-06, 20 h, Cut-first | CONFIRMED | Planning notes | None |
| 34. `langgraph-api` is Elastic-2.0 | CONFIRMED | https://pypi.org/pypi/langgraph-api/json (0.17.1) | None |
| 35. llama.cpp issues 16048 and 15443 concern the streamed usage chunk | CONFIRMED | GitHub issues API: both closed; titles quoted in §4 | Titles added; "search summary" caveat removed |
| 36. Tauri needs WebKitGTK on Linux and WebView2 on Windows; `@tauri-apps/api` 2.12.4, Vite 8.3.6, React 19.3.1 | CONFIRMED | https://v2.tauri.app/start/prerequisites/ ; npm registry | None |
| 37. Quoted passages from `loginctl(1)`, Apple's launchd guide and W3C Trace Context (Recommendation, 23 November 2021) | CONFIRMED | The four cited pages, searched for the quoted strings | None |
| 38. A `__Host-` cookie is accepted on `http://localhost`; Safari honors the localhost exception | UNVERIFIABLE | MDN states the HTTPS requirement for the prefix and the localhost exception for `Secure`, but not how they combine | Tagged `[unverified]` in §7 and the risk list |
| 39. assistant-ui interrupt hook names and signatures; whether CopilotKit needs `COPILOTKIT_LICENSE_TOKEN` when self-hosted | UNVERIFIABLE | Neither appears on the pages opened | None; already tagged `[unverified]` |
| 40. LibreChat and Open WebUI have no LangGraph run-API or interrupt integration; vLLM streaming usage behavior; Keycloak LDAP federation; no unlocked Secret Service on a headless Linux service | UNVERIFIABLE | Not checked against a primary source | None; already tagged `[unverified]` |
| 41. Hour estimates (the §8 splits) | UNVERIFIABLE | Researcher's `[analysis]`; no measurement exists | None |

Not re-opened in this pass (cited in the brief, no reason found to doubt them, but not confirmed here): the `@langchain/react` migration guide, the LangChain UI docs quote on Agent Chat UI, the AG-UI introduction quotes, the AI SDK stream-protocol header, RFC 8693, and the two NVIDIA forum threads.
