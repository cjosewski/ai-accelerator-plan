# SDD-11 — Werd thin client and the approval page

**Document home:** this planning repository (D-PLAN.58); this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.3 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P5-02** Werd: thin client over the gateway API (chat + approval surface) — 20 h reference, Cut-first, Phase 5, target 2027-02-22 to 2027-02-25. Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | No standalone gate. Phase 5 browser scope; Core approval remains CLI. Demo additions require working prerequisites and capacity. |
| Repo | Werd: `aia-werd` (PROPOSED in SDD-00 D-00.1; created at MS-3; the name is HANDOFF §6's suggestion). The page and every gateway route added here: `aia-gateway` in the platform repo (SDD-00 §6; repo name OPEN, D-00.18), following SDD-10's conventions |
| Depends on | Full: P3-04 / [SDD-10](SDD-10-governance-gateway.md) (the run, approvals, events, output and audit routes of SDD-00 D-00.4, `gate3-demo`, the role-check function, the `Host` allowlist, the CLI approver); P3-05 / [SDD-09](SDD-09-eval-harness.md) (the stage-2 rehearsal, after which the schemas behind Werd's generated types are frozen, SDD-00 D-00.10; a dependency the workbook omits, to record beside E-03 in DECISIONS.md); P4-04 to P4-06 / SDD-13 to SDD-15 (each project's output schema and one recorded output, for MS-5: D-11.9). Extended: SDD-10's GAP-00.29 (OIDC) and GAP-00.30 (enrollment codes and the redemption route of §9.4 item 16), for MS-9 |
| Consumed by | [SDD-16](SDD-16-capstone.md) (a browser surface only when the tiered schedule proves a slot under D-11.8; the CLI approver is the course-plan default); [SDD-13](SDD-13-repo-qa-gis.md) FR-21, SDD-14 and SDD-15 (the approval surface in demo videos recorded after it exists, SDD-00 C-28) |
| Evidence | [clients-auth](../research/clients-auth.md), [gateway-governance](../research/gateway-governance.md); [SDD-00](SDD-00-system-architecture.md) v0.3, SDD-10, [SDD-14](SDD-14-pr-review-bot-aec.md) §4.3 and [SDD-15](SDD-15-test-generator-ms.md) §4.3 (output schemas), the separate Herd project; schedule facts (historical), executable schedule (historical); the npm registry, PyPI, MDN, the HTML Standard and RFC 6265, opened 2026-11-05 (Appendix A) |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course deliverables are due per the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P5-02**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

SDD-11 specifies Werd, the gateway's thin client, and the browser surfaces where a named approver decides a governed write. None is Core: Gate 3 is judged on the approvals API and the CLI approver (SDD-00 D-00.8). **Full, 55.5 h [estimate]** (workbook: 20 h): the gateway's browser plumbing and an approval page with its run timeline (SDD-00 GAP-00.2), then Werd with an approvals inbox, live run steps with routing decisions and in-browser hash checks, run history, views of the three domain projects and an audit viewer. **Extended, 41 h**: streaming, single sign-on, citation snippets, a fleet view, notifications, a tray window and a VS Code panel. Werd and the approval page are phase-5 capstone/product work, 2027-02-18 to 2027-03-21. A browser segment can join the demo target around 2027-03-04 only if its complete dependency chain and evidence fit before rehearsal; otherwise the CLI approver remains the fallback. The gateway half merges after final Gate 4 confirmation under the current placement and preserves C-9’s freeze/evidence rules (§5).

**Decisions Chad needs to make** (PROPOSED; detail in §4.2 and §9.1)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-11.8 | Which browser surfaces are built, and when does the gateway half (MS-1, MS-2: 16.5 h) land? | Both in phase 5: page first, then Werd, after final Gate 4 confirmation. Put the page before the demo only if the current dependency schedule allocates its 16.5 h plus required evidence without displacing capstone readiness; otherwise use the CLI at the demo and complete the browser later in the target window | Before accepting the phase-5 dependency schedule |
| D-11.9 | Who builds Werd's views of the three domain projects? | This SDD, in `aia-werd`; SDD-13 to SDD-15 each supply one recorded output and size no view | P4-04 start (R40: 2026-12-31) |
| D-11.3 | How do the surfaces learn of new approvals and run events? | Poll in Full; SSE arrives with token streaming in Extended, so SDD-00 D-00.4's SSE row moves to Extended (§9.4 item 12) | P3-04 start (R40: 2026-12-09) |
| D-11.1 | How is Werd built, and where does it live? | A single-page app (React) in `aia-werd`, copied and served by the gateway at `/ui/` | Werd's start, MS-3 (R40: P5-02 start, 2027-03-05) |
| D-11.10 | May an `admin` key sign in to Werd, for the audit viewer? | Yes, through the same session controls: the session gives an admin exactly the API powers SDD-00 D-00.4 grants `admin`, and keys, policy, the registry and verification stay on the gateway host's CLI | Werd's start (R40: 2027-03-05) |
| D-11.7 | May `lightningcss` (MPL-2.0, build time only) enter Werd's lockfile? | Yes, under SDD-00 C-15's clause for unmodified transitive MPL-2.0 packages | Werd's start (R40: 2027-03-05) |
| §9.4 | Eight changes to SDD-00. Full: an audit export range that records session reads (item 10), RunEvents that carry their exported line (11), GAP-00.2 re-estimated at 15.5 h with its window aligned to SDD-00 §9.3 (15), a testing instance that can restart (17). Extended: SSE moved to Extended (12), a display-only `delta` event (13), two read routes (14), an enrollment-redemption route (16) | Accept; none adds Core hours | Items 10, 11, 15 and 17: P3-04 start (R40: 2026-12-09); items 12 to 14 and 16: MS-8 start (product horizon) |

Withdrawn in v0.3 because they existed only to fit the old budget (Appendix C): the choice between Werd, the page or the CLI (v0.2 Branches W, P and C, the input to D-PLAN.3), D-11.6 (whether the page's hours are Must or Cut-first) and v0.2's cut lines. D-PLAN.3 needs no answer from this SDD: Chad's direction of 2026-11-05 puts Werd in scope (ground rule 6), and D-11.8 asks what remains.

## 2. Goals

### 2.1 Goals

G-1 and G-3 keep the numbers SDD-16 cites.

- **G-1 A browser approval (Full; P and W).** A named approver sees what a governed write will do (the stored diff, command or comment, its flags, the deterministic findings and what the check did not cover) and approves or denies it in a browser; the gateway records the decision. Serves the capstone demo outcomes and the responsible-charge texts the buyer answers to: the licensee must have authority to "review and to change, reject or approve" the work (gateway-governance §7).
- **G-2 The governed run on one screen (Full; W).** A question asked; each step shown as the audit event it is, with its `seq`, its hash recomputed in the browser and the routing decision with every candidate; a write paused and approved; the cited answer (clients-auth §8). Outcomes 2, 3 and 5.
- **G-3 No authority in the client (all tiers).** Whatever a surface does, any API client can do with the same key, and the gateway decides every request.
- **G-4 On the box, nothing kept (all tiers).** Same-origin requests only (ground rule 8); nothing persists in the browser but the session cookie, except an audit-range download the user starts (FR-19), which the README names; API responses are not cached (SDD-00 C-9).
- **G-5 Each domain in its own terms (Full; W).** The GIS answer with its citations, the AEC review with its ranked findings, the M&S test funnel with its accepted tests. Outcome 1.
- **G-6 The record, readable (Full; W).** An administrator pages, checks and exports the audit trail in a browser, with every claim limited by SDD-00 C-29. The buyer; outcome 2.
- **G-7 Reach (Extended).** The approver is reached where they work and runs feel live: streaming, notifications, single sign-on, a tray window that notifies with no tab open, and an IDE panel. The buyer, and the "IDE/CAD plugins" clients of HANDOFF §3.

### 2.2 Non-goals

| Non-goal | Where it goes |
| --- | --- |
| An `edit` decision | None: deny with a reason and the agent proposes again (SDD-00 D-00.8) |
| Deciding several approval requests at once, or "approve from now on" | Not planned: each decision follows its own rendered detail (gateway-governance §4); the items of one request may be decided together (FR-5) |
| Markdown or HTML rendering of model text | Not planned: the approver reads the bytes that will be written or posted, not a rendering (gateway-governance §6, ASI09) |
| Issuing keys, editing policy or the registry, verifying the audit trail | The gateway CLI on the gateway host (SDD-00 D-00.4, D-00.6); the audit viewer names the verify command (FR-19) |
| Herd administration | The separate Herd project's own administration surface. HANDOFF §1 calls Werd Herd's "new thin client"; the P5-02 title and SDD-00 TB-6 make it a client of the gateway, through which it reaches Herd's models. Werd never calls Herd |
| Approving writes made by IDE agents | The MCP facade, SDD-00 GAP-00.15 (Full, SDD-10); the approvals it raises arrive in the same inbox |
| A CAD-side approval panel (Revit, AutoCAD, ArcGIS Pro, QGIS) | Product roadmap, unsized: one SDK per tool, and pyRevit and PyQGIS are GPL (SDD-00 C-16) |
| A read-only `auditor` role | Roadmap, if a buyer's review asks (D-11.10) |

### 2.3 Failure conditions

A surface has failed, even if it runs, when:

1. An item can be decided before its detail (preview, flags, findings, coverage) has been loaded and rendered.
2. Text from a model, a corpus file, a path, an event payload or a project output is interpreted as HTML or script anywhere.
3. Page scripts can read the API key after sign-in (web storage, a script-set cookie, the URL, the clipboard), apart from the one display a user asks for at enrollment (FR-23).
4. A page on another origin can frame a surface or post a decision with the approver's session.
5. The `seen` hashes a decision records do not come from the objects the client received.
6. A surface can start a run or post a decision that another API client cannot with the same key, calls a route outside §4.4, or requests anything from another origin.
7. A screen calls a record "tamper-evident" beyond the last anchored checkpoint, or presents a hash match in the browser as proof against the gateway (SDD-00 C-29).
8. Extended: streamed text is shown as the run's output, or appears in an approval detail.

## 3. Requirements

### 3.1 Functional

Scope gives the tier and the surface (P, W, G). FR-1 to FR-15 keep their v0.2 numbers, which other SDDs cite (SDD-13 FR-21); FR-28 is new after review.

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | Sign-in exchanges a pasted key for the session cookie (`POST /api/v1/session`); sign-out calls `DELETE /api/v1/session`. The key lives only in the form field until the exchange returns and is never written to web storage, a script-set cookie or the URL | After sign-in the storage panes and `document.cookie` show no key; a reload and a gateway restart both keep the session until idle expiry; the guard (W) or the page test (P) finds no storage or clipboard call | Full · P, W | SDD-00 D-00.4, D-00.6, §5.2 |
| FR-2 | The signed-in principal is shown from `GET /api/v1/session`: id, roles and, when the Principal carries a `credential`, its kind, jurisdiction and discipline, which `approval.decided` copies (SDD-00 §5.11). The inbox and decision controls appear only for a principal with `approver`; that is convenience, the gateway's refusal is the control | With the approver key the header shows principal and credential; with a `user`-only key no inbox appears | Full · P, W | SDD-00 §5.2; gateway-governance §7 |
| FR-3 | The inbox lists `GET /api/v1/approvals?state=pending`, newest first: tool and version, effects, data label, project, proposing agent and the user it acts for, created and expiry times, a blocked marker. It refreshes per D-11.3. Until GAP-00.30 enforces approver scope, every pending item is listed and the role check still governs decisions (SDD-00 D-00.4) | An approval created while the inbox is open appears within 10 s without a reload | Full · P, W | SDD-00 D-00.4, §5.11 |
| FR-4 | The detail (`GET /api/v1/approvals/{id}`) renders each item's preview by kind (SDD-00 §5.9): a unified diff with added and removed lines marked; a create item (`base_sha256: null`) under a "new file" header, where a `content` item's `preview.text` is shown verbatim with every line marked added and the line classifier runs only on `patch` items [choice]; command, comment and destination as monospace text; for `none` or an unknown kind, the stored `args` as formatted JSON text under "no preview for this tool". It shows a banner listing `preview.flags`, the blocked state, and the CheckReport (SDD-00 §5.8): status, checker, packs, `as_of`, each finding's `level`, `kind`, `basis`, rule, message, `location` or `subject`, expected and actual values, `citation` and `suppression` (so the approver sees why an `error` did not block, and which findings a model proposed), and `coverage` (the files and clauses the check skipped, with the reasons §5.8 lists) | W: Vitest renders a fixture with an `error` finding, a suppressed `error` finding, a `subject` finding, an `llm` finding, non-empty `flags`, a `none` preview, a `content` create item whose text has lines starting with `-`, and a coverage block with one skipped file, and finds each. P: a blocked request on the testing instance (FR-15) shows the banner, the finding and the coverage | Full · P, W | SDD-00 §5.8, §5.9, §5.11, C-6 |
| FR-5 | Decision controls exist only in a rendered detail. Each item is approved or denied; a deny needs a reason; approving a blocked request needs `override` and a reason. The body carries `item_decisions` with each item's `args_sha256`, and the `seen` hashes computed by SDD-00 §5.11's recipe (the canonical JSON of §5.12; no floats, §5.1) over the preview and check objects the client received and rendered. After any 2xx the surface compares the returned `decided_by` and `item_decisions` with what it sent; if they differ it shows "already decided by <id>" with the recorded decisions. Werd adds "approve all items" and "deny all items" for one request, enabled once every item is rendered; each item keeps its own hash | The body builder refuses to run without a loaded detail. Twin `gate3-demo` runs, one decided with the CLI approver (SDD-10 FR-9) and one in the browser, yield `approval.decided` events with equal item decisions and override. W: Playwright alters one character of the preview in the detail response before the app reads it, and the decision gets `approval.hash_mismatch` and no `tool.executed`. P and W: an item whose preview holds `m²` and `°` is decided without a mismatch. Two contexts of the approver decide one item differently; the second sees the first decision. W: "approve all" on a three-file patch sends three item decisions with three distinct hashes. P: the page module's hasher passes every `aia_contracts` vector in the `browser` pytest (§6); W: Vitest runs the same vectors | Full · P, W | SDD-00 §3.4 step 6, §5.11, D-00.8; SDD-10 FR-9; gateway-governance §4 |
| FR-6 | Every non-2xx response shows the SDD-00 §5.19 envelope's message, code and `request_id`. `auth.unauthenticated` leads to sign-in and back to the same view; `auth.forbidden` keeps the item visible with the gateway's message; `conflict` re-fetches and shows the recorded state; `approval.hash_mismatch` re-fetches and keeps the controls disabled until the detail is rendered again; `approval.expired` disables the controls | One fixture per code produces the stated behavior | Full · P, W | SDD-00 §5.19 |
| FR-7 | Gateway text (answers, previews, findings, paths, event payloads, outputs, error messages) is inserted only as text nodes. No surface renders markdown or uses an HTML sink (`innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `dangerouslySetInnerHTML`) | On the testing instance, a run whose patch, fake finding and output contain `<img src=x onerror=...>` and `<script>` renders each literally in every view that shows it (inbox, detail, run view, project views, audit viewer) and runs nothing; the guard (W) or the page test (P) finds no sink | Full · P, W | SDD-00 C-9; gateway-governance §6 (LLM05) |
| FR-8 | Deep links. Werd: `#/approvals/<approval_id>`, `#/runs/<run_id>`, `#/projects/<name>`. The page: `#/approvals/<approval_id>` only. A signed-out visitor passes through sign-in to the linked view | On each surface, opening a deep link while signed out ends on the linked item | Full · P, W | §4.4; SDD-16 S5.1 |
| FR-9 | Werd lists the loaded projects (`GET /api/v1/projects`, FR-16) and builds an input form from each `input_schema`: one field per top-level string, integer or boolean property, a select for an `enum`, a JSON text area otherwise. A label selector offers the project's `default_label` and each higher label, in SDD-00 §5.3's order, up to the principal's `max_label`; `POST /api/v1/runs` sends `data_label` only when it is raised | Starting `gate3-demo` (or asking `repo-qa` once P4-04 exists) opens the run's view; a schema violation shows `validation.failed`; the selector offers no label above `max_label`; a raised run's `run.started` records `label_source: client_raised` | Full · W | SDD-00 D-00.4, D-00.9, §5.10, §5.18; SDD-13 FR-21 |
| FR-10 | Werd's run view polls `GET /api/v1/runs/{id}/events?after_seq=<highest applied>` per D-11.3 and applies each event once, ordered by `seq`. A run's `seq` values are sparse (they number the instance's whole chain, SDD-00 §5.12), so completeness comes from the server cursor and the reducer only de-duplicates and orders. One line per event, rendered from the event's `line` (FR-17), shows `seq`, time, type, actor, a hash prefix and a summary; the `route.decided` line expands to its RouteDecision (outcome, endpoint, model, location, rule, reason, each candidate with eligibility, health and `why_not`, `fallback_taken`); `approval.requested` links to its item; any other type is a generic line. Polling stops at a terminal state, which the view takes from `run.finished`, `run.failed` or `run.cancelled` in the event list, because an approver without `user` cannot read `GET /runs/{id}` (SDD-00 D-00.4); Cancel calls `POST /api/v1/runs/{id}/cancel`. An approver without `user` reaches the view from an approval detail and sees events only | On the testing instance: two network toggles while the run is `running` and one restart of the testing instance on its own data directory (§9.4 item 17) while it is `waiting_approval`; after approval the view's `seq` list equals that of `GET /runs/{id}/events?after_seq=0`, with no duplicate; an approver-only principal's view stops at `run.finished`. On the default instance with the local engine stopped, a `restricted` run of `gate3-demo` shows the refusal line with `invariant:restricted_local_only` and every candidate | Full · W | SDD-00 D-00.4, §5.10, §5.12, §5.14, C-4 |
| FR-11 | At `run.finished` Werd fetches `GET /api/v1/runs/{id}/output`: an Answer (SDD-00 §5.7) renders its text, its abstention and reason when `abstained`, and one line per citation (source, path, lines or locator, short commit); a project with a view (FR-18) uses it; any other output renders as formatted JSON text | The Repo Q&A fixture shows its text and every citation; an abstaining fixture shows the reason and no citation | Full · W | SDD-00 §5.7 |
| FR-12 | Werd lists the caller's runs (`GET /api/v1/runs?project=&state=&after=`; every run for `admin`), filtered by project and state and paged by `after`; "Ask a follow-up" starts a run with the earlier run's `thread_id`, whose label the gateway keeps or raises (SDD-00 D-00.9); a run view can show its events as a tree by `parent_event_id` | Playwright: a follow-up run's events carry the first run's `thread_id`; the tree places `approval.requested` under `tool.proposed`; a filter returns only matching runs | Full · W | SDD-00 D-00.4, §5.10, §5.12; promoted in v0.3 (Appendix C) |
| FR-13 | Gateway: the session exchange, `GET /session` and the browser controls of SDD-00 C-9, on the routes D-00.4 lists. A session is a row in `gateway.db` (§4.3) under the opaque cookie `aia_session_<instance>` [choice], set `HttpOnly; SameSite=Strict; Path=/`, with `Secure` and the `__Host-` prefix only if §9.3 confirms that browsers keep them on `http://localhost`. A restart keeps sessions; a revoked or expired key ends its sessions; `auth.event` follows SDD-00 §5.12. The `Origin` allowlist holds `http://localhost:8700`. `POST /session` verifies the key through SDD-10's throttled key check (SDD-10 FR-7). The middleware runs in this order: `Host` allowlist, then `Origin` and `Sec-Fetch-Site`, then authentication, then body validation, so a cross-site form post is refused as `auth.forbidden` before its body is read | pytest: a cookie-borne decision with `Sec-Fetch-Site: same-site` or a foreign `Origin` gets `auth.forbidden` and records no decision; `GET /session` after a restart returns the principal; polling with a session writes no `auth.event`; after ten failed sign-ins from one client within a minute the next gets 429 with `limit.exceeded` and creates no session [choice, unless SDD-10 FR-7 sets other values]; `curl -sI` shows every C-9 header on `/ui/` and `Cache-Control: no-store` on `/api/v1/session`. Browser: a fixture page on `localhost:8701` that frames `/ui/` shows a blocked frame, and a form it posts (`application/x-www-form-urlencoded`) to the decision route gets `auth.forbidden`, not `validation.failed` | Full · G | SDD-00 D-00.4, D-00.6, C-9, §5.12; clients-auth §7, §8; RFC 6265 §8.5 |
| FR-14 | Gateway: the `ui` block of SDD-00 §5.21 mounts the surface at `/ui/`, unauthenticated and behind the headers middleware. There is no route at `/`, because SDD-00 §2.5 lists no such unauthenticated route; the README names `/ui/`. At start the gateway copies the surface into `$AIA_DATA_DIR/ui-served/`, writes a manifest of each file's SHA-256, logs the manifest's hash and serves only the copy. It refuses to start when `surface: werd` names a directory without `index.html`, and an eval-profile instance refuses any `surface` but `none` (C-22) | A missing bundle stops start-up with a message naming the path; the start log carries the manifest hash; a file changed in `ui.dir` after start is not served; the eval-profile refusal test passes | Full · G | SDD-00 §5.21, C-9, C-22, C-25 |
| FR-15 | Gateway: the testing instance `aia-gateway serve --testing` (SDD-00 §3.2, C-22) listens on `127.0.0.1:8710` [choice], loads the scripted `ModelClient` and a `PreApprovalCheck` fake that returns an `error` finding, with markup in its message, for any diff touching a file named `blocked*` [choice], and creates three principals: a requester, an approver, and one holding `user` and `approver` for the self-approval check. At first start it writes a `testing-instance` marker into its data directory and later accepts a non-empty data directory only when that marker is present; the default and eval-profile instances refuse a directory that carries it (§9.4 item 17). The scripted `ModelClient` picks each reply by `task` and the number of assistant messages already in `messages`, never by a counter in process memory, so a run resumed after a restart continues its script [choice] | `test_testing_instance_refuses_unsafe_config` (C-22) passes, extended with an unmarked non-empty directory; a `gate3-demo` run that patches `blocked.txt` yields a blocked request; the testing instance restarts on its own directory and the `waiting_approval` run completes after approval; the default instance refuses a marked directory | Full · G | SDD-00 §3.2, C-21, C-22 |
| FR-16 | Gateway: `GET /projects` as SDD-00 D-00.4 defines it, and a range on `GET /audit/export` (`after_seq`, `limit` up to 1,000 [choice]) that returns exported lines exactly as SDD-00 §5.12 defines them; a session request to it writes one `auth.event` with `after_seq` and `limit`, as a bearer request already does (§9.4 item 10). RunEvents carry `line` (§9.4 item 11). Built here when P3-04 has not built them | pytest: `GET /projects` lists only the projects `gateway.yaml` loads and needs role `user`; each line of a ranged export equals the same line of `aia-gateway audit export`; a session export read writes exactly one `auth.event` naming the range; a non-admin gets `auth.forbidden`; for an event with every optional field absent, the RunEvent's `line` equals the exported line | Full · G | SDD-00 D-00.4, §5.12 |
| FR-17 | Werd checks each run event it receives without re-serializing it: it verifies the event's `line` (§9.4 item 11) with FR-19's line verifier, and renders the step from `JSON.parse(line)`, so what is shown is what was hashed. Where two events have consecutive `seq`, it checks that the later `prev_hash` equals the earlier `hash`. Each step shows "hash matches", "mismatch" or "not linked here". The legend says that this shows only that the displayed event is the one the gateway hashed, and that tamper evidence is the anchored verification of SDD-00 D-00.7 | Vitest: the line verifier passes the `aia_contracts` audit-event vectors, and a gateway-written fixture event with every optional field absent shows "hash matches"; Playwright alters one character of an event's `line` in the response and that step shows "mismatch"; no screen uses "tamper-evident" except FR-19's anchored-checkpoint line | Full · W | SDD-00 §5.10, §5.12, D-00.7, C-29; §9.4 item 11 |
| FR-18 | Project views. `repo-qa`: the Answer with its `ANSWER:` value line set apart, its abstention and its citations. `pr-review-bot`: the ReviewResult (SDD-14 §4.3) with the change, the review state, inline findings in posted order with SDD-00 §5.8's severity mapping, lane and outcome, summary entries, dropped items with stage and reason, lane status, what was checked, and usage; the forge URL as copyable text, never a link [choice]. `test-generator`: the TestGenResult (SDD-15 §4.3) with the target, the funnel counts, one row per candidate with the stage reached and any rejection, the accepted file's path and hash, its collected test ids and the uncovered lines it reaches (`accepted.added_lines`; the file text sits in the payload store, which no route exposes), the proposal state linked to its approval, flags and usage. Unknown fields are ignored; an output that lacks a field the view needs falls back to FR-11's JSON text with a notice. REVISIT at Gate 4 | Vitest renders each project's recorded output (D-11.9) and a copy carrying FR-7's injection strings; a fixture with an extra field renders; a fixture missing a required field shows the fallback | Full · W | SDD-13 FR-21; SDD-14 §4.3; SDD-15 §4.3; the capstone demo outcomes |
| FR-19 | Audit viewer, for a principal with `admin` (D-11.10): pages the chain through FR-16's export range, newest first; filters a page by type, run, actor and label; shows every field of each event (events hold no bodies); verifies each line's hash over its exact bytes by SDD-00 §5.12's rule ("the verifier removes that fixed-length segment and hashes what remains, so it never re-serializes") and the `prev_hash` links across the range; shows the latest `audit.checkpoint` (its `seq` and anchor commit) and how many events follow it, paging backwards from the newest range for at most 10 pages when none is loaded [choice] and otherwise saying that none was found and naming `aia-gateway audit verify`; downloads the displayed range as JSONL (G-4's one exception). On screen: "Checked in this browser against this gateway's export. Events are tamper-evident only up to the last anchored checkpoint, confirmed by `aia-gateway audit verify` on the gateway host" | Vitest: the line verifier passes the `aia_contracts` vectors; Playwright: a range with one altered byte shows that line failed and the range broken; a range without a checkpoint shows the one found on an earlier page; a non-admin sees no audit menu; the download equals the range byte for byte | Full · W | SDD-00 D-00.4, D-00.7, §5.12, C-29; gateway-governance §3, §7 |
| FR-20 | Live events over SSE. Gateway: the SSE form of the events route as SDD-00 §5.10 defines it, authenticated by the session cookie. Werd: one stream per open run view, applied by FR-10's reducer; when a stream closes or answers non-200, which the browser does not retry (HTML Standard), Werd fetches the event list by the JSON cursor (which shows a terminal event to an approver-only principal too, FR-10), goes to sign-in on `auth.unauthenticated`, stops at a terminal state, or reopens the stream | pytest: resume after `Last-Event-ID`, 204 for a finished run with nothing newer, streams closed within 5 s of shutdown; Playwright: FR-10's toggles and restart over SSE give the same `seq` list; with the SSE route disabled the view completes by polling | Extended · G, W | SDD-00 §5.10; clients-auth §2; D-11.3 |
| FR-21 | Token streaming. For a project whose `gateway.yaml` entry sets `stream: true` (§9.4 item 13), the gateway's model client streams every engine completion of its runs, whether or not anyone watches, records `stream` among the `model.called` parameters, sends display-only `delta` events to the run's open SSE streams (none open: none sent) and still hashes the full completion before `model.returned`, as the facade does (SDD-00 D-00.4); graphs receive the complete result as before, so watched and unwatched twins record the same calls. Werd shows deltas in a panel marked "draft, not the record" (for `repo-qa`, the `answer` field read from the partial JSON) and replaces it with the output at `run.finished`. Deltas never enter the chain, are never replayed after a reconnect and never appear in an approval detail | pytest: the `model.returned` completion hash equals the hash of the streamed completion; no `delta` appears in `GET /runs/{id}/events`; a watched and an unwatched run of one streaming project record equal `model.called` parameters; Playwright: after `run.finished` the panel holds the output text, and the approval detail of a streamed run shows no delta | Extended · G, W | SDD-00 §5.10, D-00.4; clients-auth §8 |
| FR-22 | Notifications: the inbox count in the tab title; an opt-in browser notification for a new pending approval and for one within 1 h of `expires_at` [choice]; while notifications are on and the tab is hidden, the inbox polls every 30 s [choice] instead of pausing. A notification names project, tool and expiry, never preview text | Vitest on the poller's hidden-tab schedule; Playwright with permission granted: a new approval produces one notification whose body holds no preview text | Extended · W | NFR-5; clients-auth §8 |
| FR-23 | Buyer sign-in. "Sign in with SSO" starts the gateway's OIDC flow once GAP-00.29 lands and returns to the view the user came from. An enrollment page posts a single-use code to `POST /api/v1/enrollments/redeem` (§9.4 item 16; SDD-10 builds it in GAP-00.30): the gateway creates the key and sets the session cookie itself, and returns the secret only when the user ticks "show my key once, for the CLI or a later sign-in". The key then appears once in a text node with a "store it now" notice, never on the clipboard (the guard lists `navigator.clipboard`), and the view drops it when it closes. The principal line shows the approver scope | Playwright against the Keycloak demo realm (GAP-00.29): sign-in ends on the deep-linked item. Enrollment: a code redeemed twice fails the second time with the gateway's message; without the option the response body, storage and `document.cookie` hold no key; with it the key appears once and not after a reload; the guard finds no clipboard call | Extended · W | SDD-00 D-00.6; clients-auth §4 |
| FR-24 | Citation snippets. Gateway: `GET /api/v1/runs/{id}/chunks/{chunk_id}` (§9.4 item 14) returns a chunk's header only when the run's `retrieval.performed` events list it, the caller may read the run and the chunk's label is at or below the run's, and its text only when the chunk's CorpusManifest entry allows `excerpt` (SDD-00 C-18), otherwise the header and the citation; a read at `restricted` or `controlled` writes `auth.event`. Werd expands each citation that carries a `chunk_id` into its lines, or shows "excerpt not permitted" | pytest: a chunk the run did not retrieve gets `not_found`; a chunk from an `index`-only source returns no `text`; a `restricted` read writes one `auth.event`; Playwright: a citation expands to the cited lines | Extended · G, W | SDD-00 §5.7, §5.12, C-18; gateway-governance §7 |
| FR-25 | Fleet view. Gateway: `GET /api/v1/endpoints` (§9.4 item 14; role `user`) returns each registry entry's id, location, `max_label`, models and health with its last change, and no URL, socket path or secret reference. Werd lists the fleet and links each routing candidate (FR-10) to its endpoint | pytest: the body holds no `base_url`, socket path or `secret_ref`; Playwright on the default instance: stopping a local engine turns its row `down` within one health-poll interval (SDD-00 D-00.5) | Extended · G, W | SDD-00 D-00.5, §5.13; the capstone demo outcomes |
| FR-26 | Tray window (D-11.11): a Tauri 2 shell in the Windows system tray that opens the gateway's `/ui/` from a configured URL and keeps FR-22's inbox poller and notifications running with no browser tab open, so an approver is told of a pending item that expires in 24 h. It adds no code to the page and keeps no credential of its own: the session cookie stays a session cookie (no `Expires` or `Max-Age`), so after a restart of the window the user signs in again | On a Windows client host, with no browser open, a new pending approval produces one OS notification whose text holds no preview; after a restart the window asks for sign-in; the framing and injection fixtures behave as in Edge; an unsigned installer installs and uninstalls | Extended · W | clients-auth §1; HANDOFF §3; FR-22 |
| FR-27 | VS Code approvals panel: an extension whose host process calls the approvals routes with a bearer key held in VS Code's secret storage, and whose webview renders the inbox and detail with FR-4's rendering, FR-7's text-only rule and FR-5's `seen` hashing; decisions post from the extension host | On the testing instance the panel approves one item and denies another; the events route shows both decisions with `authn: api_key`; the injection fixture renders literally; no settings file holds the key | Extended · W | HANDOFF §3 (IDE plugins); SDD-00 D-00.4 |
| FR-28 | Page run timeline: beside an open approval, the page lists that run's events read-only from `GET /api/v1/runs/{id}/events?after_seq=`, which an approver within scope may read (SDD-00 D-00.4): `seq`, time, type, actor and a one-line summary, in `seq` order, as text nodes, polled per D-11.3 until the decision's outcome event (`tool.executed`, `tool.denied`, `tool.failed`) or a terminal run event. It gives the capstone's browser segment its timeline view when the page is the only browser surface (SDD-16 FR-22) | After an approval in the page on the testing instance, the list shows `approval.decided` and then `tool.executed`, with the same `seq` values as the events route; FR-7's injection payload in an event summary renders literally | Full · P | SDD-00 D-00.4, §5.10; SDD-16 FR-22 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | No off-origin traffic: the bundles reference no external URL (fonts, CDNs, analytics), and every request goes to a route of §4.4 | The Playwright network log (W) or a devtools HAR (P) holds only same-origin requests to §4.4's routes | Full · P, W | Ground rule 8; SDD-00 C-14 |
| NFR-2 | In an open run view, `tool.executed` appears within 2 s of the approver's decision response | Median over 10 decisions at most 2 s, both times taken in one browser by the Playwright flow on the testing instance | Full · W | Demo pacing [choice] |
| NFR-3 | A visible tab polls the inbox at most every 5 s and one open run view or page timeline (FR-28) at most every 1 s; nothing else repeats | Playwright network log over 60 s (W); devtools log (P) | Full · P, W | D-11.3 |
| NFR-4 | After a gateway restart an open view resumes within 10 s of the gateway answering again, with no reload and no new sign-in | FR-10's restart case on the testing instance (W; §9.4 item 17); a manual restart of the default instance with the inbox open (P) | Full · P, W | FR-13 |
| NFR-5 | Polling pauses while the tab is hidden, except FR-22's 30 s inbox poll when notifications are on, and backs off to 30 s after a network error | Unit test on the poller (W); page test (P) | Full · P, W | D-11.3; FR-22 |

### 3.3 Constraints

| ID | Constraint |
| --- | --- |
| C-1 | Origin: the gateway listens on `127.0.0.1:8700` (SDD-00 §5.21, a choice there; the testing instance on `127.0.0.1:8710`) and the surfaces are opened as `http://localhost:8700/ui/`. MDN documents the `Secure`-cookie exception for `localhost`; whether it holds for `127.0.0.1`, and whether a `__Host-` cookie is accepted over HTTP, is `[unverified]` (clients-auth risks; SDD-00 §11.3). The `Host` and `Origin` allowlists hold `localhost:8700` (`localhost:8710` on the testing instance) |
| C-2 | Werd's stack: React, Tailwind CSS and Zustand, on its own build tooling: Vite 8.3.6 with `@vitejs/plugin-react` 6.2.1 (it needs Vite 8) and TypeScript 6.0.3. Versions are pinned exactly in `package-lock.json` and installed with `npm ci`. Current Node and npm releases on the build host meet Vite 8.3.6 (Node 20.19+ or 22.12+) and Vitest 5.1.0 (Node 22.12+, 24 or 26+) |
| C-3 | Contract types are generated from the JSON Schema files `aia-contracts export` writes (`schemas/<Name>.schema.json`, SDD-00 D-00.10; normative for every client that is not Python, SDD-00 §5) with `json-schema-to-typescript`; they are committed with the source commit in their header and never edited by hand. Route bodies that are not §5 models (`{events, next_seq}`, list responses, the decision body, the `GET /session` response) are hand-written types in `src/api/`, each naming its SDD-00 route; project output types (ReviewResult, TestGenResult) are hand-written in `src/views/projects/`, each naming its SDD section. They are few and small, and generating them from FastAPI's OpenAPI document would add a dependency and couple Werd to FastAPI's schema names [choice] |
| C-4 | Every npm package in the lockfile, transitive packages and platform binaries included, is under an SDD-00 C-15 family (MIT, BSD, Apache-2.0, ISC, PSF) or listed with a reason in `license-allow.json` (the role of C-15's `license-allow.toml`, in a format Node reads without a dependency [choice]). Known entries: `argparse` 2.0.1 (Python-2.0, a PSF license, through `json-schema-to-typescript` and `js-yaml` 5); `lightningcss` 1.33.0 and its platform packages (MPL-2.0, build time only, through `vite` and `@tailwindcss/node`; D-11.7). Vitest's DOM environment is `happy-dom` (§4.7); `jsdom` is not used, because `jsdom` 31.0.0 depends on `lru-cache` ^11.5.3, which is BlueOak-1.0.0 (npm registry), outside C-15, so no BlueOak exception is requested. The report runs `npm query '*'` over the installed tree and compares each `license` field with the families and the file, in CI. The served bundle holds only Werd's code, `react`, `react-dom`, `scheduler`, `zustand` and the CSS Tailwind generates, all MIT. MS-10's `desktop/` and `vscode/` folders keep their own lockfiles under the same rule |
| C-5 | Requests go only to `/api/v1/*` and `/ui/*` on the serving origin: never to Herd, an engine, the facade, another host, a CDN, a font service or telemetry (SDD-00 §2.3 TB-1 and TB-6; ground rule 8). The tray window loads only its configured gateway origin; the VS Code extension host calls only its configured gateway origin, and its webview loads no remote content |
| C-6 | The page: three static files (HTML, one JS module, one CSS file) in `aia-gateway` package data; no third-party code; no build step. The module exports its canonical-JSON hasher so that the platform's `browser` pytest can run it against the vectors (§6) |
| C-7 | Hours: honest tiered estimates in §5; the workbook's 20 h are a reference column, not a cap (ground rule 6). MS-1 and MS-2 are SDD-00 GAP-00.2, re-estimated at 15.5 h (§9.4 item 15), plus 1 h for FR-16's routes |
| C-8 | Browsers: current Chrome or Edge, and Firefox, on the client host. Safari is not tested; its localhost cookie behavior is `[unverified]` (clients-auth risks) |
| C-9 | Core freeze (SDD-00 D-00.21): a change to `aia-gateway` or `aia-contracts` (MS-1, MS-2 and the gateway parts of MS-8 and MS-9) merges before `freeze/core` at passing Gate 3, after the real checker is integrated, or after the last Gate 4 confirmation run. The stage-2 rehearsal is the schema rehearsal, not the final all-seven-package code freeze. Any core change after `freeze/core` requires all three Gate 4 evidence pairs to be rerun. `aia-werd` is outside `core_tree_sha256` and may change at any time; an eval-profile instance never serves a surface (C-22) |

## 4. Design

### 4.1 Overview

Both browser surfaces are static files the gateway serves at `/ui/` on its own origin, and both are clients of the API the CLI uses; neither adds a decision path. A decision is a `POST /api/v1/approvals/{id}/decision` that the gateway's one role-check function accepts or refuses (SDD-00 D-00.4, D-00.8). MS-1 builds, in one change to `aia-gateway`, what any browser client needs: the session exchange and browser controls (FR-13), the `ui` mount (FR-14), a testing instance that can restart (FR-15) and the two read routes Werd uses (FR-16). MS-2 adds the page's three files to `aia-gateway`, with an approval deep link and the run's timeline (FR-8, FR-28). Werd is a React application in `aia-werd` whose build output the gateway copies and serves, so Werd's own work changes nothing inside the core hash. In Full both surfaces poll JSON routes (D-11.3): an answer arrives whole when its run finishes, and what updates live is the run's audit events (SDD-00 §5.10). Extended adds a stream of the same events, display-only token deltas, two read routes, and two surfaces outside the browser tab that call the same API.

```mermaid
flowchart LR
  subgraph cl[Clients on the user's machine]
    page[Approval page]
    werd[Werd]
    ext[Desktop window and VS Code panel, Extended]
  end
  subgraph gw[Gateway process, Linux or WSL2]
    ui[Copied static files under ui]
    mw[Session and browser controls]
    api[API v1 runs approvals events projects audit]
    rc[One role check function]
    db[gateway db with sessions audit approvals runs]
  end
  ui -.-> page
  ui -.-> werd
  page -->|cookie and polling| mw
  werd -->|cookie and polling| mw
  ext -->|cookie or bearer key| mw
  mw --> api --> rc --> db
```

The decision flow is the same on every surface. With the page the requester starts the run with the CLI or `curl` (§8 gives the command); with Werd, from Werd.

```mermaid
sequenceDiagram
  participant Q as Requester
  participant A as Approver browser
  participant G as Gateway
  Q->>G: POST runs for gate3-demo
  G-->>Q: run id, then events by polling in Werd
  Note over G: propose node stores the request and the run waits
  A->>G: GET pending approvals every 5 s
  A->>G: GET approval detail
  G-->>A: items, previews and check
  Note over A: hash the received previews and check
  A->>G: POST decision with item hashes and seen hashes
  G->>G: role, scope, self-approval and hash checks, then approval.decided
  G-->>A: recorded decision, compared with what was sent
  G-->>Q: tool.executed or tool.denied
```

### 4.2 Design decisions

**Conflicts between sources, resolved here**

| Conflict | Resolution | Reason |
| --- | --- | --- |
| The plan's list of expansion candidates calls the page "the Gate 3 surface"; SDD-00 D-00.8 judges Gate 3 on the API and the CLI | The page is the first browser surface and the fallback, never Gate 3 evidence | Gate 3 must not wait on Full work (SDD-00 R-00.1) |
| The same list puts "chat with streaming" in Full; SDD-00 §5.10 keeps token deltas off the audit stream, and every model step of the three projects is schema-bound | Token streaming is Extended and display-only (FR-21) | JSON deltas show little without a field reader, and streamed text must never pass for the record |
| SDD-00 D-00.4 tiers SSE as Full, "built with the first streaming client" | SSE lands with token streaming in Extended (§9.4 item 12) | Werd's Full tier polls (D-11.3); no Full feature needs push |
| clients-auth recommends assistant-ui (B1) and SSE (C1) | Hand-rolled components (D-11.2) and polling (D-11.3) in Full | The brief assumed token streaming in Werd's first build |
| SDD-10 v0.2 §4.3 returns the stored `preview_sha256` and `check_sha256`; SDD-00 v0.3 §5.11 never returns them (CR-79 merged with CR-90) | Follow SDD-00: the client computes `seen` over what it rendered | An echoed stored hash could never mismatch |
| SDD-13 FR-21 asks for a Werd view of `repo-qa` | Built here (D-11.9); SDD-13 FR-21 is its acceptance test with `repo-qa` | One owner for Werd's code |
| Historical R40 (exec-schedule (historical) §2) holds the page as GAP-APPR: 3.5 h, Must, 2026-12-30 to 2026-12-31, from SDD-00 v0.2’s ledger; SDD-16 v0.2 read that date | Follow SDD-00 v0.4 D-00.21 and D-11.8: MS-1 and MS-2 merge before final `freeze/core` at passing Gate 3 only with proven tiered capacity, or after the last Gate 4 confirmation run. The historical date is not a current slot | exec-schedule §3 marks its GAP placements as first-round estimates that the tiered plan replaces; the freeze protects Gate 4’s same-core evidence |
| Historical SDD-00 v0.3 GAP-00.2 placed the page at “P5-03, 2027-01-30, at the latest” while §9.3 expected “Core only” at 40 h/week | The v0.4 integration and D-11.8 use the product horizon by default; an earlier slot requires a regenerated tiered schedule | The old workbook-sized readings cannot prove spare capacity after the completed Core estimates |

Withdrawn in v0.3 (Appendix C): v0.2's input table to D-PLAN.3 (Branches W, P and C) and D-11.6, which existed only to fit the old budget. D-11.4 (where Werd's code lives) is merged into D-11.1.

**D-11.8 Which browser surfaces are built, and when does the gateway half land?**

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| A. The page and Werd: MS-1 and MS-2 as one change to `aia-gateway`, then Werd outside the core hash | 16.5 h before any Werd hour; a browser approval with its run timeline exists early and stays as the fallback while Werd grows | A surface inside the gateway package that needs no second repository, and Werd for daily use |
| B. Werd only: MS-1 without the page | Saves MS-2's 8.5 h; the first browser approval waits for MS-3's 14 h | Every deployment ships Werd's bundle; the CLI is the only fallback |
| C. Neither before the live cutoff | No browser milestone before 2027-02-11; phase 5 may still provide a browser before the demo target around 2027-03-04 if dependencies and capacity permit | The CLI is the verified fallback until the browser passes |

Under C-9 the technical merge windows remain before `freeze/core` at passing Gate 3 or after the last Gate 4 confirmation. The current calendar places this component in phase 5, so its planned merge is after Gate 4; the earlier window is no longer the scheduling default. The following distinctions prevent “product horizon” from being read as “after the capstone” [analysis].

- **(i) Before `freeze/core` at passing Gate 3.** Technically permitted by C-9 but outside the current phase-5 placement. Moving MS-1/MS-2 here would require an explicit schedule revision that preserves required live work and the 2027-01-12 Gate 3 target. The stage-2 schema rehearsal is not the code freeze; historical R40/R45/R50 margins authorize no earlier slot.
- **(ii) After the last Gate 4 confirmation and before the capstone demo.** This is now inside the 2027-02-18 to 2027-03-21 capstone/product window, with the demo targeted around 2027-03-04. Allocate the complete 16.5 h gateway/page change and its evidence before rehearsal if the current dependency schedule can do so without displacing capstone readiness. C-9’s all-three-pair revalidation still applies to core changes.
- **(iii) The remainder of the capstone/product window.** If no complete pre-demo slot exists, the demo uses the CLI approver and the page/Werd follow. This retains their scope and estimates; it does not promise that every Full/Extended feature fits by 2027-03-21. Capstone work continues past the target if needed.

Recommendation (PROPOSED): A in phase 5, page first then Werd, after final Gate 4 confirmation. Select the pre-demo window only if the current schedule funds its complete dependencies and evidence while protecting capstone readiness; otherwise the CLI is the demo fallback. Capacity is settled at 40 h/week and the product target at 2027-03-21. Exact milestone placement remains to be resolved; no historical 45/50-hour scenario proves fit.

**D-11.9 Who builds Werd's views of the three domain projects?**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. This SDD builds all three in `aia-werd`; SDD-13 to SDD-15 each supply one recorded output | One set of finding, diff and citation components and one test harness; each view waits for its project's output | One client, reviewed once |
| B. Each domain SDD builds its own view in `aia-werd` | Three build sessions in one repository, the hours counted in three SDDs | The same views, less uniform |
| C. Each project serves its own page | A second web surface per project, each needing SDD-00 C-9's controls | Three surfaces to secure |

Recommendation (PROPOSED): A. The views share most of their code with the inbox and the run view, and C-9's controls are built once.

**D-11.1 How is Werd built, and where does it live?**

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| A. A single-page app in `aia-werd` on the C-2 stack; the gateway copies its built `dist/` at start and serves it at `/ui/` | Hours go to features; same origin, so no CORS and no key in browser storage; Node stays out of the platform's CI (SDD-00 C-20) | One internal URL; nothing installed on workstations |
| B. A Tauri 2 desktop app | Installers, signing and cross-origin calls from the webview for nothing the demo needs; Extended FR-26 instead wraps A's served page in a window | A per-workstation install and update process |
| C. Adopt a chat product (Open WebUI, LibreChat) | Fork and integration work, approvals still custom; LibreChat brings its own backend and user store | Open WebUI's license forbids removing its branding above 50 users in a rolling 30 days without an enterprise license (clients-auth §1) |
| D. A LangGraph-native UI (Agent Chat UI, assistant-ui's LangGraph runtime, `useStream`, CopilotKit) | Agent Chat UI, Agent Inbox and Chainlit are archived; the others speak LangChain's Agent Server API (Elastic-2.0, license key) or add a Node runtime | CopilotKit's interrupt flow resumes the graph itself, bypassing the gateway's approval store (clients-auth §1) |
| E. Grow the page with more vanilla modules | No Node toolchain; holds an inbox and one run view, not the project views and the audit viewer of the Full tier [analysis] | One served surface |

Recommendation (PROPOSED): A, the brief's default (clients-auth, Recommended defaults A). A folder in the platform repo would bring Node into the platform's CI, and another origin needs CORS and a bearer key in browser storage, which SDD-00 C-9 excludes. When Werd builds on a different host or mounted path than the gateway, copying `dist/` to the gateway's Linux filesystem at start (FR-14) means neither a later build nor another process changes what is served until a restart [analysis].

**D-11.2 Which chat components?**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. Hand-rolled React components | No dependency churn; the Full "chat" is a form, a step list and structured outputs | Nothing extra to review |
| B. assistant-ui primitives over `ExternalStoreRuntime` (`@assistant-ui/react` 0.15.32, MIT) | Saves streamed-message rendering, composer and auto-scroll work; a pre-1.0 API pinned through the capstone demo/rehearsal window | MIT, no runtime service |
| C. Vercel AI SDK `useChat` | The gateway would have to emit the SDK's UI message stream (clients-auth §1) | Apache-2.0; several releases a day |

Recommendation (PROPOSED): A. assistant-ui saves work on streamed free-text messages, which arrive only with MS-8 and only as drafts; revisit B for MS-8's draft panel. The brief priced hand-rolled UI at 2–3 h more than B1 with token streaming; without it the difference is about 1 h [estimate].

**D-11.3 How do the surfaces learn of new approvals and run events?**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. Poll: the inbox every 5 s, an open run view every 1 s, only while the tab is visible | No new route: the JSON cursor is the resume; a restart or a 401 is an ordinary envelope | Plain HTTP; at most 1 s of delay on a step and 5 s on a decision that may wait 24 h |
| B. Poll the inbox; the SSE form of the events route (SDD-00 §5.10) for run views, with the cursor as fallback | A route plus a closed-stream state machine: after a non-200 answer the browser "does not attempt to reconnect" (HTML Standard), so the client must fetch by cursor, go to sign-in or reopen the stream; 4.5 h [estimate] | Sub-second steps; the channel token deltas need |
| C. One multiplexed SSE stream per tab with approval notices (clients-auth §2) | B plus a scope filter, about 2 h more [estimate] | Instant inbox |
| D. Only the run stream the user watches | No inbox work | An approver who watches no run never sees the item |

Recommendation (PROPOSED): A in Full; B in Extended with token streaming (MS-8); C and D not planned. In Full every update is an audit event the JSON cursor already serves, so SSE would buy under a second for a route and a state machine; push matters once display-only deltas exist, which SDD-00 §5.10 keeps off the record. v0.2's condition for polling is met: SDD-00 §5.12 writes no `auth.event` for a valid session's ordinary requests (CR-92).

**D-11.5 How is the page built?**

| Option | Solo developer, 6.5 h of page code (MS-2) | On-prem buyer |
| --- | --- | --- |
| A. Static HTML and one vanilla JS module in `aia-gateway` package data, calling the same API as the CLI | No build step and no Node in the platform; about 600 to 800 lines [estimate]; its hasher is tested in Chromium by a platform pytest (§6) | Decisions go through one route and one role check |
| B. Server-rendered templates with form posts | Autoescaping helps, but form routes beside the API make a second decision path to secure and test | Two decision paths |
| C. A small React build | Reuses Werd's stack; brings Node into the platform for a few hours of UI | As A, with more tooling |

Recommendation (PROPOSED): A. The page is one more API client, so it cannot widen what the gateway allows, and `textContent` rendering meets SDD-00 C-9's escaping rule without a library.

**D-11.7 May `lightningcss` (MPL-2.0) enter Werd's lockfile?**

`vite` 8.3.6 depends on `lightningcss` ^1.33.0 and `@tailwindcss/node` 4.3.4 pins 1.33.0; it and its platform package `lightningcss-win32-x64-msvc` are MPL-2.0 (npm registry). SDD-00 C-15 allows MPL-2.0 for an unmodified transitive dependency listed with a reason; its one named case is certifi, and any other exception needs Chad's approval.

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| (a) Allow `lightningcss` and its platform packages as an unmodified, build-time entry in `license-allow.json` | No change to the stack; nothing MPL-licensed reaches the served bundle (C-4) | File-level copyleft on an unmodified build tool; a short note for a legal review [analysis] |
| (b) Vite 6.4.5, where `lightningcss` is only an optional peer, with plain CSS and no Tailwind | A lockfile with no MPL; loses Tailwind and plugin-react 6 and departs further from the C-2 stack | No exception to review |

Recommendation (PROPOSED): (a). File-level copyleft on an unmodified build tool places no obligation on Werd's code or on the served bundle [analysis]. Chad confirms it because C-15 names only certifi. No other exception is asked for: Vitest runs on `happy-dom`, not `jsdom`, whose `lru-cache` is BlueOak-1.0.0 (C-4).

**D-11.10 May an `admin` key sign in to Werd?**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A. Yes, through the same session exchange; the audit viewer appears only for `admin` | No new role. An admin's API powers are those SDD-00 D-00.4 grants `admin`: start, list, read and cancel runs, read outputs, events and approvals, and read and export the audit trail; it decides no approval (one principal never holds `admin` and `approver`, D-00.6), and keys, policy, the registry and verification are CLI-only on the gateway host | An IT reviewer reads the record in a browser; one more kind of session to expire and revoke |
| B. A read-only `auditor` role for the viewer; admin keys never sign in | Least privilege; a change to SDD-00 D-00.6 and to SDD-10's role check, about 1 h [estimate] | What a security review prefers |
| C. No browser audit viewer | Saves MS-6's 4 h | The record stays a file on the gateway host |

Recommendation (PROPOSED): A in Full; B if a buyer's review asks. A needs no contract change, and a browser session gives an admin no power its key does not already have.

**D-11.11 What does the desktop window add, and may it keep a session on disk?**

A Tauri window around `/ui/` adds nothing over a pinned browser tab unless it does something a tab cannot. The one buyer need it serves is reach: an approver told of a pending item, which expires in 24 h, without a browser tab open (G-7).

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| (a) A tray window that keeps FR-22's poller and OS notifications running with no tab; a session cookie only, so the user signs in again after a restart (FR-26) | 5 h [estimate]; an installer to build; the WebView2 notification path is `[unverified]` (§9.3) | Approvers are reached without a tab; no credential on disk |
| (b) As (a), with a persistent cookie (`Max-Age`) so the window keeps its session across restarts | About 0.5 h more; a usable session credential in WebView2's store on the user's disk (R-11.11) | Fewer sign-ins; one more credential store for IT to account for |
| (c) No desktop window; the VS Code panel stays Extended's reach feature | Saves 5 h | Approvers keep a tab open or rely on the tab-title count |

Recommendation (PROPOSED): (a). It ties the window to a named need, notification with no tab, and keeps the cookie rule of FR-13; (b) trades a credential on disk for fewer sign-ins, which a buyer's IT should choose, not the demo.

### 4.3 Data model

The browser keeps nothing but the session cookie; the gateway owns every record (SDD-00 §5.10 to §5.12). The decision body, the `seen` recipe and which side sets each field are SDD-00 §5.11's; the `ui` block is §5.21's. This SDD adds one table to `gateway.db` (SDD-10 §4.3 gains it), one directory and one marker file:

| Store | Surface | Content | Lifetime |
| --- | --- | --- | --- |
| `sessions` table | G | `session_sha256` (SHA-256 of the cookie value; the value itself is never stored), `principal_id`, `key_id` used at sign-in, `created_at`, `last_used_at`, `expires_at` (8 h idle, SDD-00 §5.2) | Until sign-out, idle expiry, or the key's revocation or expiry |
| `$AIA_DATA_DIR/ui-served/` and its manifest | G | The copied surface and `{path: sha256}` | Replaced at each start |
| `$AIA_DATA_DIR/testing-instance` marker | G | Written by a testing instance at first start (FR-15, §9.4 item 17) | The life of that data directory |
| Browser memory | P, W | The session; the pending list and loaded details; per run the Run record, events keyed by `seq`, the cursor and the output; the audit range in view | Rebuilt from the routes on reload |
| Werd's test fixtures | W | Each project's recorded output and events (D-11.9) and the `aia_contracts` vectors, copied by `npm run fixtures` with their source commit [choice] | Refreshed when a source changes |
| Extended: VS Code secret storage | W | The panel's bearer key (FR-27) | Until the key expires or is removed |

Werd's own shapes are the hand-written route types in `src/api/` and the project-output types in `src/views/projects/` (C-3). The tray window stores only its gateway URL.

### 4.4 Interfaces

**Consumes.** All routes are under `/api/v1` on the same origin and authenticated by the session cookie, except FR-27's bearer key. REVISIT at Gate 3: route and field names after the stage-2 schema freeze.

| Route | Built by | Tier | Use |
| --- | --- | --- | --- |
| `GET /approvals?state=pending`, `GET /approvals/{id}`, `POST /approvals/{id}/decision` | SDD-10 (P3-04) | Full | Inbox, detail, decision (P, W) |
| `POST /runs`, `GET /runs?project=&state=&after=`, `GET /runs/{id}`, `POST /runs/{id}/cancel`, `GET /runs/{id}/events?after_seq=` (JSON, with `line` per §9.4 item 11), `GET /runs/{id}/output` | SDD-10 | Full | Start, list, read, cancel, run view, output (W); the events route also for the page's timeline (P, FR-28) |
| `POST /session`, `DELETE /session`, `GET /session` | This SDD, FR-13 | Full | Sign-in, sign-out, who is signed in (P, W) |
| `GET /projects`; `GET /audit/export?after_seq=&limit=` (§9.4 item 10) | This SDD, FR-16, unless P3-04 built them | Full | Project list and schemas; audit viewer (W) |
| The SSE form of `GET /runs/{id}/events`, with `delta` events | This SDD, FR-20 and FR-21 | Extended | Live events and drafts |
| `GET /runs/{id}/chunks/{chunk_id}`, `GET /endpoints` (§9.4 item 14) | This SDD, FR-24 and FR-25 | Extended | Snippets, fleet view |
| The OIDC sign-in routes; `POST /enrollments/redeem` (§9.4 item 16) | SDD-10, GAP-00.29 and GAP-00.30 | Extended | FR-23 |

Contracts read: SDD-00 §5.1 Actor, §5.2 Principal, §5.3 labels, §5.7 Answer and Citation, §5.8 Finding and CheckReport, §5.9 preview kinds, §5.10 Run and RunEvent, §5.11 ApprovalRequest and ApprovalDecision, §5.12 event types and the hashing rule, §5.13 ModelEndpoint (FR-25), §5.14 RouteDecision, §5.18 `input_schema` and `output_schema`, §5.19 error envelope, §5.21 GatewayConfig; the `aia_contracts` hash vectors; the `aia_contracts.testing` fakes (FR-15); ReviewResult (SDD-14 §4.3) and TestGenResult (SDD-15 §4.3). Baseline for parity: SDD-10 FR-9's CLI approver.

**Produces.**

| Artifact | Tier | For whom |
| --- | --- | --- |
| Static bundle `aia-werd/dist/` (`index.html` and hashed assets, Vite `base: '/ui/'`) | Full | The `ui` mount |
| Page files in `aia_gateway/ui/page/` | Full | The `ui` mount |
| Gateway additions in `aia-gateway`: the session routes and browser controls (FR-13), the `ui` mount (FR-14), `aia-gateway serve --testing` (FR-15, in SDD-00 §6's command list; restartable on its own marked directory), `GET /projects`, the export range and RunEvent `line` (FR-16); Extended: the SSE form with `delta` events, the chunk and endpoints routes | Full, Extended | Any browser client; the tests of SDD-13 to SDD-16 |
| Deep links `http://localhost:8700/ui/#/approvals/<approval_id>` (page and Werd), `#/runs/<run_id>` and `#/projects/<name>` (Werd) | Full | SDD-10's CLI may print them; the demo scripts of SDD-13 to SDD-16 |
| A tray-window installer and a VS Code extension package | Extended | Workstations |

No surface defines an audit event type.

### 4.5 Failure handling

| Failure | What the surface does |
| --- | --- |
| Session expired or revoked (`auth.unauthenticated`) | Sign-in screen; after sign-in, back to the same view |
| Cookie not kept (`POST /session` succeeded but `GET /session` returns 401) | Explicit message: open `http://localhost:8700/ui/` (C-1) |
| Gateway unreachable or restarting | Banner; pollers back off to 30 s and resume; views keep their last data, marked stale; the session survives the restart (FR-13) |
| A restart while a run is `running` | The run fails with reason `interrupted` (SDD-00 §5.12); the view shows the final events and the error. A run in `waiting_approval` keeps waiting |
| A 2xx decision response that names another decider or other item decisions | "Already decided by <id>" with the recorded decisions (FR-5) |
| `conflict` | Re-fetch and show the recorded state |
| `approval.hash_mismatch` | Re-fetch the detail; controls stay disabled until it is rendered again |
| `approval.expired`, or `expires_at` passed | Controls disabled; state shown |
| `auth.forbidden` on a decision | The gateway's message (outside approver scope, self-approval refused, failed same-origin check) with the `request_id`; the item stays visible |
| Run `failed` with `route.refused`, `limit.exceeded` or `audit.write_failed` | The run's error envelope, including `details.rule_id` for a refusal: fail-closed shown as designed (SDD-00 C-4) |
| Unknown event type or field | A generic step line; unknown fields ignored (SDD-00 §5.1) |
| Output that fails its schema at the gateway | The error envelope; no partial rendering |
| A project output a view cannot read | FR-11's JSON text with a notice (FR-18) |
| An event or an export line whose hash does not match | Shown as "mismatch" or "failed", never hidden; the viewer names `aia-gateway audit verify` as the check that counts (FR-17, FR-19) |
| Another page frames the surface | The browser refuses to render it (`frame-ancestors 'none'`, `X-Frame-Options: DENY`; SDD-00 C-9) |
| Extended: a stream closes or answers non-200 | Fetch by cursor, sign in, stop at a terminal event or reopen the stream (FR-20) |
| Extended: the delta stream ends before `run.finished` | The draft panel waits for the output and never shows partial text as final (FR-21) |
| Extended: notification permission denied | The tab-title count only (FR-22) |
| Extended: an enrollment code expired or already redeemed | The gateway's message; the user asks the admin for a new code (FR-23) |
| Extended: the chunk route answers `not_found` | The citation stays a reference (FR-24) |

### 4.6 Governance and security

- **No authority in the client.** The gateway checks role, scope, self-approval, the `seen` and item hashes, override rules and labels on every request (SDD-00 D-00.4, D-00.6, D-00.8, D-00.9). A surface offers controls and shows the gateway's answer; it never infers policy, for example whether an override is allowed for a label.
- **Browser controls are the gateway's, built here** (FR-13, SDD-00 C-9). State-changing requests need `Sec-Fetch-Site: same-origin` exactly and an allowlisted `Origin`, because a page on another localhost port is same-site ("the port number is ignored when determining the site": MDN, Site) and receives `SameSite=Strict` cookies. `frame-ancestors 'none'` is named because it "does not fall back to the default-src setting" (MDN). API responses carry `no-store`, so restricted previews and outputs stay out of the disk cache. The browser checks run before authentication and body validation (FR-13), and the unauthenticated `POST /session` goes through the throttled key check. The surfaces' share: text nodes only (FR-7), no inline script or style in `index.html`, no external URL (C-5), no key persistence (FR-1). Script injection and framing are the main threats: either lets a page post a decision in the approver's session, and a forged decision is not a human decision (clients-auth §7).
- **Cookies and ports.** "Cookies do not provide isolation by port" (RFC 6265 §8.5): a server on another localhost port that the browser visits receives the session cookie. SDD-00 §2.5 already treats every local process of the workstation user as inside the trust boundary; the README says so, and a production deployment serves the gateway under its own host name.
- **Records.** No surface writes an audit event. The gateway records `auth.event` by SDD-00 §5.12's rule, plus one per session read of the audit export (§9.4 item 10), so reading the record in a browser leaves the same trace as reading it with a key; and `approval.decided` with `authn: session` (or `api_key` from FR-27), the seen hashes and any credential.
- **Claims** (SDD-00 C-29). A browser decision proves possession of an approver key, not a person's identity. In the solo build the requester and the approver are two principals held by one person; the demo uses two browser profiles (separate cookie jars), and the README and demo script say so. A hash match in the browser shows only that the displayed event is the one the gateway hashed (FR-17); the audit viewer's tamper-evidence line stops at the last anchored checkpoint and defers to the CLI verifier (FR-19).
- **Admin sessions** (D-11.10). An admin key may sign in; the audit viewer is the only admin-only view. The session gives no power beyond what SDD-00 D-00.4 grants the key, and the key is used once per sign-in and never stored.
- **Extended surfaces.** Deltas are display-only and never enter an approval view (FR-21); notifications carry no preview text (FR-22); the chunk route reads only chunks the run retrieved, label-checked and audited at `restricted` and above, and returns text only from sources whose entry allows `excerpt` (FR-24); the endpoints route returns no URL or secret reference (FR-25); enrollment sets the session on the server and shows a key once only on request, never on the clipboard (FR-23); the tray window keeps only a session cookie that ends with the window (FR-26, D-11.11); the VS Code panel holds a bearer key in VS Code's secret storage, a stored credential with an expiry like a CLI key, and its webview loads no remote content (FR-27).
- **On-prem.** No CDN, web font, telemetry or hosted service; the Vite dev server is a development tool and never the served surface.
- **Licenses.** Every direct dependency in §4.7 is MIT or Apache-2.0, or `[unverified]` until MS-10 pins it; transitive packages follow C-4 and D-11.7. The platform's one addition, `playwright` for the `browser` pytest, is a dev dependency under C-15's families (§4.7). Werd's own license and visibility follow SDD-00 D-00.17 (OPEN – Chad; default: all rights reserved, private until the first project is submitted).

### 4.7 Technology choices

Werd, plus one development dependency in the platform repo for the page's hasher test (last row); the page and the gateway work add no runtime dependency.

| Dependency | Version (verified 2026-11-05) | License | Why this one |
| --- | --- | --- | --- |
| React, react-dom | 19.3.1 (clients-auth, verification row 36) | MIT | A widely used component library; the C-2 stack |
| Vite | 8.3.6 (`latest`); engines Node 20.19+ or 22.12+ | MIT | A static bundle with a configurable `base`; 6.4.5 is tagged `previous` |
| @vitejs/plugin-react | 6.2.1; peer `vite ^8.0.0` | MIT | The React plugin for Vite 8 |
| TypeScript | 6.0.3 (`latest` is 7.0.2) | Apache-2.0 | Type check only (`tsc --noEmit`). 7.0 is a new major whose tooling has not caught up (`typescript-eslint` 8.72.1 peers `>=4.8.4 <6.1.0`) [analysis] |
| Tailwind CSS, `@tailwindcss/vite` | 4.3.4 | MIT | Utility CSS on the C-2 stack; builds an external stylesheet, which fits `style-src 'self'`; React style props are CSSOM writes that `style-src` does not restrict (MDN); brings `lightningcss` (D-11.7) |
| Zustand | 5.0.16 (peer: React 18 or later) | MIT | A small state store on the C-2 stack |
| json-schema-to-typescript | 16.0.0 | MIT | Types from SDD-00's normative schemas (C-3); brings `argparse` 2.0.1 (Python-2.0) |
| Vitest | 5.1.0; peer `vite ^6.4.0 \|\| ^7.0.0 \|\| ^8.0.0`; engines Node 22.12+, 24 or 26+ | MIT | Unit and render tests on the Vite configuration; components render with `react-dom/client` and `act`, so no testing-library package is added [choice] |
| happy-dom | 21.0.4; engines Node 20+; dependencies `ws`, `entities`, `whatwg-mimetype`, `buffer-image-size` and two `@types` packages (`entities` 9.0.0 is BSD-2-Clause and `buffer-image-size` 0.6.4 is MIT; the resolved versions are checked by C-4's report) | MIT | Vitest's DOM environment for the render tests; `jsdom` is excluded by C-4 (BlueOak-1.0.0 `lru-cache`) |
| @playwright/test | 1.65.0 | Apache-2.0 | End-to-end flows with two browser contexts and response alteration |
| Node.js, npm | A current LTS Node.js and its npm | – | Meet every engine range above; `npm query` produces the license report (C-4) |
| Extended: `tauri`, `@tauri-apps/api`, `@tauri-apps/cli` | `tauri` 2.12.5 and `@tauri-apps/api` 2.12.4 are the newest (clients-auth §1); the version is picked at MS-10 | Apache-2.0 OR MIT | FR-26; WebView2 on Windows (clients-auth §1) |
| Extended: `@types/vscode`, `@vscode/vsce`, `@vscode/test-electron` | `[unverified]`, pinned at MS-10 | `[unverified]` | FR-27's extension, its package and its tests |
| Platform repo, dev group only: `playwright` (Python) | 1.64.1; requires `pyee` >=13,<15 and `greenlet` >=3.1.1 (`pyee` 16.0.1 is MIT and `greenlet` 3.5.6 is MIT AND PSF-2.0; the `pyee` line it resolves is checked at MS-2, §9.3) | Apache-2.0 | Drives Chromium in the `browser` pytest that runs the page's hasher against the vectors (FR-5). Not `pytest-playwright` 0.10.0: it requires `python-slugify`, which requires `text-unidecode` 1.3, licensed Artistic or GPL (PyPI), outside C-15 |

There is no ESLint and no license-report package in Full. A guard script (`npm run guard`) searches `src/` for HTML sinks, storage APIs, `navigator.clipboard`, `EventSource` outside MS-8's stream client, and absolute URLs; it is all FR-1, FR-7, FR-23 and C-5 need, and it carries no dependency.

### 4.8 Repository shape and conventions

`aia-werd`:

- `src/api/` is the only code that calls `fetch`. It sends `credentials: 'same-origin'`, never an `Authorization` header, turns every non-2xx into the SDD-00 §5.19 envelope, and holds the hand-written route types (C-3), the pollers, the canonical-JSON hasher and the one line verifier that FR-17 and FR-19 share.
- `src/contracts/` holds generated types only (C-3); `npm run gen:types` regenerates them from the sibling platform checkout's `schemas/` (SDD-00 D-00.1).
- `src/store/` holds Zustand slices for session, inbox, runs and the audit range; the run slice keys events by `seq`.
- `src/views/projects/<name>/` holds one project view, its type and its fixture test; `test/fixtures/` holds the recorded outputs and the vectors with their source commits (`npm run fixtures`).
- Views render gateway text through one `Text` component (text nodes, `white-space: pre-wrap`); a diff is classified line by line and never parsed into markup.
- Routing uses the URL hash (`#/...`), so the gateway's static mount needs no fallback route.
- During development `vite build` writes `dist/` and a gateway restart serves it (FR-14 copies at start), so the browser controls are exercised from the first day. The Vite dev server is optional and needs a development-only `Origin` allowlist entry in a non-default gateway configuration.
- No dependency upgrades from final `freeze/core` through the final capstone rehearsal/recording except reviewed security fixes. Any fix that changes a core package requires all three Gate 4 evidence pairs to be rerun under SDD-00 D-00.21.
- `e2e/gateway.ts` runs the testing instance for Playwright: it starts it through the platform's start script (wrapped in `wsl.exe` when Playwright runs on a Windows client host) on a test data directory on the gateway's Linux filesystem, waits for `GET /healthz` for at most 30 s, stops it with SIGTERM using the pid file the script writes, and restarts it on the same directory, which the marker allows (FR-15) [choice]. A fresh directory per test file keeps cases independent.
- Extended: `desktop/` (the Tauri shell) and `vscode/` (the extension) are sibling folders with their own lockfiles [choice].

The page: three files in `aia_gateway/ui/page/`; the JS module calls only §4.4's routes and writes only through `textContent`; the gateway's test suite reads the files for HTML sinks, storage and clipboard calls (FR-7), and the `browser` pytest runs the module's exported hasher in Chromium (§6). The gateway work of every tier (FR-13 to FR-16, FR-20, FR-21, FR-24, FR-25) lives in `aia-gateway` beside SDD-10's routes and follows SDD-10's conventions.

Evidence homes [choice]: MS-1 and MS-2 in the platform repo's `docs/gates/gap-00.2/`; MS-3 to MS-10 in `aia-werd`'s `docs/gates/p3-06/`, with the pytest logs of their gateway parts copied there (SDD-00 C-30).

## 5. Work breakdown

There is no Core milestone: no gate and no track requirement needs a browser surface (§1), which is also why P5-02 stays Cut-first in the workbook. Every milestone carries its own tests, so deferring a milestone defers a feature with its tests and never strips tests from a feature that ships (ground rule 6). Hours are [estimate] unless a source is named.

| MS | Tier | Outcome | Main tasks | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Full | Gateway ready for a browser | In the platform repo, as one change to `aia-gateway` (C-9): FR-13 (the §9.3 cookie checks first; session rows that survive restarts and end on revocation, routes, hand-written middleware in FR-13's order, headers, the throttled sign-in, the `auth.event` rule, the two-origin framing fixture; 4.5 h), FR-14 (`ui` block, copy and manifest, refusals, a fixture `index.html`; 1 h), FR-15 (testing instance with the restart marker and the stateless script; 1.5 h), FR-16 (`GET /projects`, the export range with its `auth.event`, RunEvent `line`; 1 h), each with pytest | 8 | FR-13 to FR-16's pytest pass; `curl -sI http://localhost:8700/ui/` shows the C-9 headers; the framing fixture on `localhost:8701` is blocked; a testing instance restarts on its own directory | Sign in with a key at `/ui/`; the fixture page shows the principal |
| MS-2 | Full | The approval page | Three files (D-11.5): sign-in and principal line; inbox with visibility-aware polling and back-off; detail by preview kind with create items, flags, every finding field FR-4 lists and coverage; per-item decisions with reason and override; the canonical-JSON SHA-256 hasher; already-decided handling; FR-6's codes (5 h). Approval deep link and run timeline (FR-8, FR-28; 1.5 h). The `browser` pytest for the hasher and the no-sink, storage and clipboard test (1 h). README section, §8's page items and recording (1 h) | 8.5 | pytest: the page JS has no HTML sink, storage or clipboard call; the `browser` pytest passes every vector. On the testing instance one item approved and another denied in the browser; the blocked item shows banner, finding and coverage; the `m²` item is decided without a mismatch; the timeline shows `tool.executed`; the injection fixture renders literally; §8's page recording saved | Approve a write in the browser and watch it execute in the run's timeline |
| MS-3 | Full | Werd shell and approvals inbox | Create `aia-werd` (D-11.1); scaffold on the C-2 stack; `gen:types`; guard, license and fixtures scripts (3.5 h). API client, route types, error envelope; sign-in, sign-out, principal line; hash routes and deep links (FR-8) (2 h). Inbox, detail and decisions (FR-1 to FR-7) with create items, coverage, the hasher against the vectors, "approve all" and "deny all", per-code errors (6 h). Playwright harness: requester and approver contexts, response alteration, the gateway start, restart and stop helper (§4.8); approve, deny, altered preview, second decision (2.5 h) | 14 | `npm run guard` and the license report (with D-11.7 applied) pass; Vitest on the decision builder and the hasher passes; the Playwright approval flow passes; after sign-in the storage panes hold no key | The page's function in Werd, with deep links |
| MS-4 | Full | Ask, watch and verify a run | Project picker, schema form and label selector (FR-9, 2.5 h); polled run view, reducer, routing card, Cancel and terminal state from events (FR-10, 2.5 h); output (FR-11, 0.5 h). Hash checks over `line` with the shared line verifier (FR-17, 1.5 h). Run list, follow-ups and the event tree (FR-12, 2.5 h). Playwright: toggles and the testing-instance restart, NFR-2's median over 10 decisions, the refusal line on the default instance with its engine stopped (2 h) | 11.5 | Vitest: duplicated and out-of-order pages converge to one ordered list; the audit vectors pass. Playwright: FR-10's, FR-12's and FR-17's criteria and NFR-2's median | A `repo-qa` question (a `gate3-demo` run before P4-04) watched step by step with its routing decision and hash checks, then followed up in its thread |
| MS-5 | Full | Views of the three domain projects | FR-18: `pr-review-bot` (3 h), `test-generator` (2.5 h), `repo-qa` additions (0.5 h), each on its project's recorded output (D-11.9); one Playwright pass per view (0.5 h). REVISIT at Gate 4 | 6.5 | Vitest renders the three recorded outputs and their injection copies; a broken fixture shows the fallback notice | Each domain project shown in its own terms |
| MS-6 | Full | Audit viewer | FR-19: range paging and filters, the linkage check over MS-4's line verifier, the checkpoint line with its backward search, the download, the C-29 wording (3.5 h); Playwright with an altered byte (0.5 h) | 4 | FR-19's criteria pass | An administrator checks and exports a run's slice of the chain |
| MS-7 | Full | Evidence and release | README (quickstart, the two-profile demo, the C-29 statements, the download), `CLAUDE.md` (§10), the final license report, §8's Werd recording (at most three minutes, default instance, live models, two browser profiles), actual hours (SDD-00 C-30) | 3 | §8's Full Werd items saved under `aia-werd`'s `docs/gates/p3-06/` | The full story recorded in three minutes |
| MS-8 | Extended | Live events and token streaming | FR-20: the SSE route (2.5 h) and Werd's stream client with the cursor fallback (2 h). FR-21: streaming in SDD-10's model client for llama.cpp and `mlx_lm.server`, with `response_format` and tool calls, per-run fan-out to open streams, equal completion hashes, llama.cpp's non-standard usage chunk (clients-auth §4), mid-stream failures recorded as `model.failed`, the per-project `stream` setting (6.5 h); the partial-JSON field reader (1 h); the draft panel (1.5 h) | 13.5 | FR-20's and FR-21's criteria pass | Steps appear as they happen; a `repo-qa` answer types itself out, then is replaced by the record |
| MS-9 | Extended | Buyer features in the browser | FR-23: SSO button, enrollment page and scope line, with Playwright driving the Keycloak login page and a single-use code (3.5 h). FR-24: chunk route with the excerpt rule, and snippets (3 h). FR-25: endpoints route and fleet view (2.5 h). FR-22: notifications (1.5 h) | 10.5 | The criteria of each of FR-22 to FR-25 that is built pass | Sign in with SSO; check an answer against its source lines; watch a node go down |
| MS-10 | Extended | Beyond the browser tab | FR-26: the tray window with notifications and its unsigned installer (5 h). FR-27: the VS Code approvals panel: a host-side client with secret storage, a webview with its own bundle and CSP, host-to-webview messaging, FR-4 and FR-5 code shared by two bundles, `@vscode/test-electron` tests and `vsce` packaging (12 h) | 17 | FR-26's and FR-27's criteria pass | Approve from VS Code; get a tray notification with no browser open |

**Totals:** workbook 20 h · Core 0 h · Full 55.5 h · Extended 41 h

MS-1 and MS-2 re-estimate SDD-00 GAP-00.2 at 15.5 h, against its 8.5 h (page 3.5, session work 3, `ui` mount 0.5, testing instance 1, evidence 0.5): page code 5 h and its deep link and timeline 1.5 h (added for SDD-16 FR-22), the `browser` hasher test 1 h, session work and browser controls 4.5 h, `ui` mount 1 h, testing instance 1.5 h, evidence 1 h (§9.4 item 15); FR-16 adds 1 h. MS-3, MS-4 and MS-7 are the workbook's P5-02 scope at its honest size, 28.5 h against 20 h: clients-auth §8's 20 h split held 6 h of chat streaming, now MS-8, and none of the generated types, guard, license report, hash checks, deep links or restart harness. MS-5 and MS-6 are what the feature-rich direction adds to Full.

**If time runs short.** Defer Extended first, then Full; there is no Core. In this order, with what each deferral loses:

1. MS-10's VS Code panel: approvers who live in VS Code switch to the browser.
2. MS-10's tray window: notifications need an open browser tab (FR-22).
3. MS-8's token streaming: answers appear whole at `run.finished`.
4. MS-8's SSE: steps arrive by 1 s polling (D-11.3).
5. MS-9's notifications: approvers watch the inbox; the 24 h expiry still applies.
6. MS-9's fleet view: each routing card still names every candidate's health.
7. MS-9's SSO and enrollment: keys only; a second approver gets a key from the CLI.
8. MS-9's citation snippets: citations stay references to path, lines and commit.
9. MS-6: the record is read with `aia-gateway audit export` and checked with `verify` on the gateway host.
10. MS-5, `test-generator` first, then `pr-review-bot`, then `repo-qa`'s additions: outputs render as JSON text (FR-11).
11. MS-4's run list, follow-ups and event tree (FR-12): one run at a time, flat steps.
12. The rest of MS-4: Werd is an inbox; runs start from the CLI.
13. MS-3: no Werd; the page is the browser surface.
14. MS-2's deep link and timeline (FR-8 for P, FR-28): the page shows only the approval; the capstone's timeline comes from `aia-gateway audit timeline` (SDD-16 FR-8).
15. MS-1 and the rest of MS-2, last, as SDD-00 §9.4 orders GAP-00.2 among its Full rows: approvals on the CLI only, as Gate 3 already provides.

MS-7 is never deferred on its own: it records whatever shipped.

**Sequencing notes.**

- **The gateway half and the core freeze (C-9).** MS-1, MS-2 and gateway parts of MS-8/MS-9 change `aia-gateway`; any `aia-contracts` changes share C-9’s rule. They merge before `freeze/core` at passing Gate 3 or after the last Gate 4 confirmation. The current phase-5 placement uses the latter window. The stage-2 rehearsal establishes schemas and may use fakes; it is not the final all-seven-package code freeze. MS-1/MS-2 depend on the gateway Core routes and cost 16.5 h. A pre-demo browser must complete these dependencies and its evidence before rehearsal. Development may use a branch/testing instance before the merge window; any change to the frozen core requires all three Gate 4 evidence pairs to be rerun. No historical scenario margin establishes current capacity.
- **Werd outside the hash.** MS-3 to MS-7 change only `aia-werd`. Once MS-1 is merged they may proceed without changing `core_tree_sha256`; before then they can use MS-1’s branch on the testing instance. `gen:types` needs the stage-2 schemas. The current calendar places Werd in phase 5, not automatically in Phase 4 or after the demo.
- **Project views.** MS-5 needs each project's recorded output: after the first milestone of P4-04, P4-05 and P4-06 (R40 starts: 2026-12-31, 2027-01-11, 2027-01-17). Output schemas may move until each project's Gate 4 run (REVISIT at Gate 4).
- **Extended.** MS-8's and MS-9's gateway routes land after the last Gate 4 run; FR-23 waits for SDD-10's GAP-00.29 and GAP-00.30 and for §9.4 item 16, which SDD-00 §9.3 places in the product horizon.
- **Gate 3.** Nothing here is Gate 3 evidence, and no domain project waits on this SDD. Gate 3 stays a rule (HANDOFF §7).
- **Current calendar placement.** The live cutoff is 2027-02-11 and Gate 4 targets 2027-02-05. Page/Werd work is in the 2027-02-18 to 2027-03-21 capstone/product window; the demo target is around 2027-03-04, with capstone work continuing past the target if needed. Normal capacity is 40 h/week; 572 h live, 32 h blog/portfolio tail and 178 h Phase 5 reference are shared allocations. Full remains 55.5 h and Extended 41 h. Schedule the complete page or Werd slice before rehearsal if capacity permits; otherwise use the CLI fallback and preserve the remaining scope beyond the demo, explicitly reporting any overrun of the target window. The following older scenarios are historical comparisons only:
  - **Historical R40:** workbook-sized 20 h Werd and 3.5 h GAP-APPR allowances do not schedule the current Full/Extended estimates.
  - **Historical R45/R45-C:** these are not the current capacity choice and establish no pre-demo browser slot.
  - **Historical R50:** this is not the current capacity choice and establishes no expanded-tier completion promise.
  - `docs/plan/tiered-schedule.md`, once it exists, replaces these readings with simulated dates.

## 6. Test and evaluation plan

| Level | Surface | Key cases |
| --- | --- | --- |
| Unit (Vitest, `happy-dom` environment) | W | Run reducer: duplicates, out-of-order pages, sparse `seq`, terminal detection from events. Decision builder: per-item hashes, `seen` against the `aia_contracts` vectors, reason and override rules, refusal without a loaded detail, "approve all", the already-decided comparison. The one line verifier (FR-17, FR-19) against the audit vectors and a gateway-written event with every optional field absent. The create-item renderer. Error mapping for each FR-6 code. Poller visibility and back-off. Project views on recorded outputs, injection copies and broken fixtures. Extended: the stream state machine, the partial-JSON field reader, the notification schedule |
| Gateway (pytest, platform repo) | G, P | FR-13: the same-origin and `Origin` checks, the middleware order (a form post gets `auth.forbidden`, not `validation.failed`), headers, sessions across a restart, the throttled sign-in, the `auth.event` rule, unauthenticated `/ui/*` and `POST /session`. FR-14: copy and manifest, missing bundle, eval-profile refusal. FR-15: the unsafe-configuration refusals, the marker and the restart, the blocked fixture. FR-16: projects, the export range and its `auth.event`, RunEvent `line` with every optional field absent. The page (P): no HTML sink, storage or clipboard call; the `browser` pytest (marked `browser`, run locally with `pytest -m browser`, not in hosted CI) starts a testing instance, opens `/ui/` in Chromium through `playwright` and runs the module's exported hasher over every `aia_contracts` vector. The Python hasher passes the same vectors. Extended: SSE resume, 204 and shutdown; the `delta` rules and the `stream` parameter; the chunk route's excerpt rule; the endpoints route |
| End to end (Playwright, testing instance) | W | Two browser contexts (requester and approver): a write approved and seen as `tool.executed` in the requester's view; a denial; the altered preview; a second decision; "approve all"; the injection fixture in every view; the testing-instance restart and network-toggle case; NFR-2's timing; a follow-up and the tree; an altered event `line` (FR-17) and an altered export byte (FR-19); a network log limited to §4.4's routes |
| Manual checklist (testing instance, then the default instance) | P; Extended FR-26 and FR-27 | Approve, deny, blocked item, self-approval refused, injection fixture, `m²` item, framing fixture, deep link and timeline, a restart of the default instance with the inbox open, recording; the tray window and the VS Code panel |

The testing instance (FR-15) runs `gate3-demo` with the scripted model and the fake check, so every case is deterministic and needs no GPU; project views are tested on recorded outputs, so no domain project has to run; the live runs on the default instance are the recordings.

**Baseline and thresholds.** The baseline is the CLI approver (SDD-10 FR-9): for twin approvals, a browser decision and a CLI decision must produce `approval.decided` events with equal item decisions and override, each with `seen` equal to the request's stored hashes, differing only in `authn` (FR-5). Thresholds: zero HTML sinks and zero off-origin requests (guard, network log); zero `approval.hash_mismatch` on unaltered previews across the fixtures, non-ASCII text included, and exactly one, with no `tool.executed`, on the altered preview; zero "mismatch" on unaltered events and exactly one on the altered event (FR-17); zero failed lines on an unaltered export range and exactly the altered line on the tampered one (FR-19); NFR-2's median at most 2 s; the view's `seq` list equal to the server's after the forced interruptions (FR-10). There is no gate; §8 is the completion evidence.

**Failure modes most likely to bite.**

1. A framed surface takes a click from the approver → FR-13's framing fixture and the `curl -sI` header check; FR-26 re-runs the fixture in the tray window.
2. Markup in an answer, diff, finding, path, event or project output executes → the injection fixture in every view (Vitest and E2E in Werd, manual on the page) and the guard in CI.
3. Client and gateway hash non-ASCII text differently, so honest decisions fail or honest events show "mismatch", or the hashes match whatever was received → the `aia_contracts` vectors in Vitest, in the page's `browser` pytest and in pytest; events checked over `line`, never re-serialized; the `m²` item, and the altered-preview and altered-event cases.
4. A decision posted without a rendered detail, through a list-level shortcut or "approve all" → the builder's unit test, and the E2E checks that the list holds no decision control and that "approve all" stays disabled until every item has rendered.
5. Sign-in fails silently on `127.0.0.1`, or a restart signs everyone out → the E2E signs in at `http://localhost:8710`; FR-13's restart test and FR-10's testing-instance restart (§9.4 item 17); the "cookie not kept" message of §4.5.

## 7. Risks

R-11.2 of v0.2 is merged into R-11.5, and R-11.8 (polling floods the audit chain) is retired under SDD-00 §5.12 (CR-92). R-11.1 applies only when a pre-demo browser slot has actually been scheduled; phase-5 placement alone does not require either a browser or a CLI-only capstone.

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-11.1 | A scheduled phase-5 browser slice misses its pre-demo rehearsal slot after Gate 4 confirmation | Medium | The demo uses the CLI; the browser segment follows later | MS-1/MS-2 and required evidence no longer fit before rehearsal, or MS-1 exceeds 8 h | Allocate the complete 16.5 h page/gateway slice only after dependencies and evidence work are scheduled; cookie checks first; defer the deep link/timeline first (§5 item 14) | Verified CLI approver at the demo; preserve browser scope and report its revised completion target |
| R-11.3 | Script injected through model, corpus, path, event or output text, or a framing page, posts a decision in the approver's session | Low with FR-7 and FR-13 | A write approved that no human approved | A guard hit; a CSP violation in the console; the injection or framing fixture fails | Text nodes only in every view; C-9's headers; exact same-origin checks; the guard in CI | Set `ui.surface: none` and approve by CLI until fixed |
| R-11.4 | Sign-in fails silently because of cookie rules on `127.0.0.1` or the `__Host-` prefix over HTTP | Medium | The demo stops at sign-in | `POST /session` succeeds and `GET /session` returns 401 | Open `http://localhost:8700/ui/`; §4.5's explicit message; the §9.3 checks in MS-1's first hour | Drop the prefix and `Secure` on loopback |
| R-11.5 | Drift: SDD-10 trims or renames a route Werd needs, a stage-2 contract changes by a version bump, or a project's output schema changes after its view is built | Medium | Broken views while demos are recorded | `gen:types` or a fixture test shows a diff | Generated types; the stage-2 schema freeze; recorded outputs per project; unknown fields ignored; FR-18's JSON fallback | Pin the gateway and project commits Werd was last tested with; build a missing route in MS-1 (about 0.5 h each [estimate]) |
| R-11.6 | Frontend dependency churn or a license finding | Medium | Hours lost to upgrades or a blocked report | An advisory, a peer-range conflict, a license-report failure | Exact pins; `npm ci`; security fixes only through the final capstone rehearsal/recording; no ESLint in Full; D-11.7 decided before MS-3 | Freeze at the MS-3 lockfile; D-11.7 option (b) |
| R-11.7 | A viewer reads a browser approval as proof of identity or of separated duties, or "hash matches" as tamper evidence | Medium | An overstated claim in front of a firm | Questions about who approved, or whether the record is tamper-proof | SDD-00 C-29 wording in the README, the demo script and on screen (FR-17, FR-19); principal and credential on each decision | OIDC (GAP-00.29, FR-23); `aia-gateway audit verify` shown in the demo |
| R-11.9 | The gateway half overruns, for example on cookie behavior or header tests | Medium | Less of Werd, or no browser surface in its window | More than 8 h (MS-1's estimate) spent before MS-1's pytest passes | FastAPI middleware written directly, no library; the §9.3 cookie checks first | Defer from §5's list; the page stays |
| R-11.10 | An admin session in a browser widens what a stolen session cookie can read (D-11.10) | Low | Every run and the audit trail readable from that browser | An `auth.event` for an admin session nobody started | 8 h idle expiry; sign-out; exact same-origin checks; admin keys expire | D-11.10 option B, an `auditor` role |
| R-11.11 | Extended surfaces hold or show credentials: the VS Code panel a bearer key in its secret storage; the tray window a persistent cookie on disk if D-11.11 (b) is chosen; FR-23's one display of a CLI key | Medium if built | A usable key on a workstation's disk or screen | A key in a settings file; a cookie with `Max-Age` in WebView2's store; a clipboard call in the guard | Secret storage only; short key expiry; session cookies only (D-11.11 (a)); the key shown only on request and never copied; FR-7 and the fixtures re-run in each surface | Ship the browser surfaces only (§5 items 1 and 2); enrollment without the key option |
| R-11.12 | Streamed drafts are read as the answer, or differ from the recorded output (Extended) | Medium if built | A person acts on text that is not the record | A draft panel visible after `run.finished`; a delta in an approval view | The "draft, not the record" label; replacement at `run.finished`; no deltas in approval views | Defer FR-21 (§5 item 3) |

## 8. Acceptance checklist

Evidence goes where §4.8 names [choice], as SDD-00 C-30 asks: MS-1 and MS-2 to the platform repo's `docs/gates/gap-00.2/`, Werd's to `aia-werd`'s `docs/gates/p3-06/`. A run's record is read from the events route P3-04 ships, or with `aia-gateway audit timeline <run_id>` once GAP-00.21 lands:

```sh
curl -s -H "Authorization: Bearer $REQUESTER_KEY" "http://localhost:8700/api/v1/runs/<run_id>/events?after_seq=0"
```

With the page, the requester starts a run with `curl -s -X POST -H "Authorization: Bearer $REQUESTER_KEY" -H "Content-Type: application/json" -d @run.json http://localhost:8700/api/v1/runs`, where `run.json` is `{"project":"gate3-demo","input":{…}}` and `input` follows `gate3-demo`'s `input_schema` (SDD-10 FR-16 and §4.3; `GET /api/v1/projects` returns it). On the testing instance the port is 8710.

Full, both surfaces (MS-1 to MS-3):

- [ ] `curl -sI http://localhost:8700/ui/` shows every SDD-00 C-9 header → `headers.txt`.
- [ ] The framing fixture on `localhost:8701` shows a blocked frame, and its form post gets `auth.forbidden` → screenshot, `framing.txt`.
- [ ] Sign-in leaves no key in browser storage; the session survives a gateway restart; failed sign-ins are throttled → screenshot or E2E log, pytest log.
- [ ] The page's `browser` pytest passes every `aia_contracts` vector → pytest log.
- [ ] The page's deep link opens its approval after sign-in, and the run timeline shows `approval.decided` then `tool.executed` → screenshot.
- [ ] Approve: a `gate3-demo` write approved in the browser; the events route shows `approval.decided` (`authn: session`) followed by `tool.executed` → `approve-events.json`.
- [ ] Deny with a reason: `tool.denied`, workspace unchanged → `deny-events.json`, `git-status.txt`.
- [ ] Testing instance: a blocked request is refused without `override`, and its finding and coverage are shown → screenshot.
- [ ] Testing instance: the principal holding `user` and `approver` has its own decision refused with the gateway's message → screenshot.
- [ ] Testing instance: an item whose preview holds `m²` and `°` is decided without `approval.hash_mismatch` → events JSON.
- [ ] CLI parity for twin approvals (FR-5) → `parity.txt`.
- [ ] A second decision on a decided item shows "already decided" → screenshot.
- [ ] The injection fixture renders literally and runs nothing → screenshot or E2E log.
- [ ] The guard or the page test passes; FR-15's refusal tests pass; no off-origin request → CI log and network log.
- [ ] A screen recording of approve and deny on the default instance, at most three minutes → `approval-demo.mp4`.
- [ ] Actual hours per milestone recorded (SDD-00 C-30).

Full, Werd (MS-3 to MS-7):

- [ ] The altered-preview case gets `approval.hash_mismatch` and no `tool.executed`; "approve all" sends one hash per item → E2E log.
- [ ] After two network toggles and one restart of the testing instance, the view's `seq` list equals the events route's → `seq-diff.txt`.
- [ ] A `repo-qa` question (a `gate3-demo` run before P4-04) answered with citations, live steps and the routing card → recording.
- [ ] A raised-label run with the local engine stopped shows the refusal and every candidate → screenshot.
- [ ] An altered event shows "mismatch"; unaltered fixtures show none → E2E log.
- [ ] A follow-up keeps its `thread_id`; the tree nests `approval.requested` under `tool.proposed` → E2E log.
- [ ] Each project view renders its recorded output and its injection copy; a broken fixture falls back → Vitest log, screenshots.
- [ ] Audit viewer: an unaltered range verifies, an altered byte fails its line, the download equals the range; the session read wrote one `auth.event` → E2E log, file, events JSON.
- [ ] Vitest, Playwright, the gateway pytest and the license report (with D-11.7's answer applied) pass → CI and local logs.
- [ ] The full story in one recording of at most three minutes → `werd-demo.mp4`.

Extended (each milestone that is built):

- [ ] FR-20: the `seq` lists match over SSE; with the route off, the view completes by polling → E2E log.
- [ ] FR-21: no `delta` in the events route; the `model.returned` hash matches; the panel holds the output after `run.finished` → pytest and E2E logs.
- [ ] FR-22: a notification carries no preview text → screenshot.
- [ ] FR-23: SSO sign-in against the Keycloak realm; an enrollment code works once; no key reaches the response, storage or clipboard unless asked for → E2E log.
- [ ] FR-24: a chunk the run did not retrieve gets `not_found`; an `index`-only source returns no text; a restricted read writes one `auth.event` → pytest log.
- [ ] FR-25: the endpoints body holds no URL or secret reference; a stopped engine shows `down` → pytest log, screenshot.
- [ ] FR-26: the tray window notifies with no browser open, asks for sign-in after a restart, passes the framing and injection fixtures; the installer installs and uninstalls → checklist, screenshot.
- [ ] FR-27: the VS Code panel approves and denies with `authn: api_key`; no settings file holds the key → checklist.

## 9. Open decisions and questions

### 9.1 Decisions for Chad

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-11.8 | Which browser surfaces are built, and when does the gateway half land? | A page then Werd in phase 5; B Werd only. After final Gate 4 confirmation, schedule before the demo if complete dependencies/evidence fit, otherwise later in the capstone/product window | A; preserve capstone readiness and use the CLI fallback when no complete browser slice fits before rehearsal | Before accepting the phase-5 dependency schedule | A; no browser segment promised until its evidence passes |
| D-11.9 | Who builds Werd's views of the three domain projects? | A this SDD; B each domain SDD; C each project serves its own page | A | P4-04 start (R40: 2026-12-31) | A |
| D-11.3 | How do the surfaces learn of new approvals and run events? | A poll; B SSE for run views; C a multiplexed stream; D the run stream only | A in Full; B in Extended, with token streaming | P3-04 start (R40: 2026-12-09) | A |
| D-11.1 | How is Werd built, and where does it live? | A a single-page app in `aia-werd`, served by the gateway; B a Tauri app; C a chat product; D a LangGraph-native UI; E grow the page | A | Werd's start, MS-3 (R40: P5-02 start, 2027-03-05) | A |
| D-11.10 | May an `admin` key sign in to Werd? | A yes; B a new `auditor` role; C no browser audit viewer | A; B if a buyer's review asks | Werd's start (R40: 2027-03-05) | A |
| D-11.7 | May `lightningcss` (MPL-2.0) enter Werd's lockfile? | (a) allow as an unmodified build-time entry; (b) Vite 6.4.5 with plain CSS and no Tailwind | (a) | Werd's start (R40: 2027-03-05) | (a) |
| D-11.2 | Which chat components? | A hand-rolled; B assistant-ui; C the AI SDK | A | Werd's start (R40: 2027-03-05) | A |
| D-11.5 | How is the page built? | A static HTML and vanilla JS; B server templates; C a small React build | A | MS-2 start in phase 5, after final Gate 4 confirmation; before demo rehearsal only if scheduled | A |
| D-11.11 | What does the desktop window add, and may it keep a session on disk? | (a) a tray window with notifications and a session cookie only; (b) as (a) with a persistent cookie; (c) no window, the VS Code panel stays | (a): it serves a named need, notification with no tab open, and keeps FR-13's cookie rule | MS-10 start (product horizon) | (a) |

Calendar decisions are settled at 40 h/week, live cutoff 2027-02-11, and capstone/product target 2027-03-21 with a demo around 2027-03-04. Program deliverables, blogs and the portfolio are live scope. The current dependency schedule must allocate browser work without displacing capstone readiness. D-11.8 retains the technical surface/order choice, not an unanswered weekly-capacity or end-date choice.

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| Whether a `Secure` cookie is kept on `http://localhost` and on `http://127.0.0.1`, and whether a `__Host-` cookie is accepted over HTTP (clients-auth risks; SDD-00 §11.3) | C-1, FR-13 | First hour of MS-1 |
| That a browser on a Windows client host reaches a WSL2 gateway at `http://localhost:8700` under the SDD-00 §7.1 networking recipe (Microsoft WSL networking page) for a gateway bound to `127.0.0.1` `[unverified]` | C-1 | MS-1 |
| That Chrome, Edge and Firefox refuse to render `/ui/` framed from `localhost:8701` with both frame headers | FR-13 | MS-1 |
| That `crypto.subtle.digest` is available on `http://localhost` in the three browsers (MDN lists `http://localhost` as a secure context) | FR-5, FR-17, FR-19 | MS-2 |
| How SDD-10's diff renderer writes a `content` create item's `preview.text` (verbatim content or a synthesized all-added diff), so FR-4's fixture matches it | FR-4 | MS-2 |
| The license of the `pyee` release that `playwright` 1.64.1's range (>=13,<15) resolves to; only 16.0.1 was opened (MIT) | §4.7, C-15 | MS-2 |
| That `wsl.exe -d <distro> -- <command>`, started from Playwright's Node process on a Windows client host, keeps the testing instance running until SIGTERM and lets the helper read its pid file `[unverified]` | §4.8 | MS-3 |
| That Vitest 5.1.0's `happy-dom` environment works with happy-dom 21.0.4 and that `crypto.subtle` is available in it (Node provides `globalThis.crypto`) `[unverified]` | §4.7, FR-5 | MS-3 |
| That Vite 8's built `index.html` has no inline script (clients-auth §7, unverified by build) | FR-14, C-9 | MS-3 |
| That `npm query '*'` reports the license of platform packages such as `lightningcss-win32-x64-msvc` (npm documents `license` in its output; optional packages untested) | C-4 | MS-3 |
| The newest patches of the §4.7 packages, pinned at MS-3 | C-2 | MS-3 |
| Whether P3-04 built `GET /projects` and the export range, and whether GAP-00.30 has landed (FR-3) | §10 preconditions | Before MS-1 |
| ASSUMPTION: a gateway restart takes seconds, so restarting to serve a new build is acceptable in development | §4.8 | MS-3 |
| Extended: whether `llama-server` and `mlx_lm.server` stream deltas for requests that carry `response_format` or tools in a shape the draft panel can read `[unverified]` | FR-21 | MS-8 |
| Extended: the Notification API's permission behavior on `http://localhost` in the three browsers `[unverified]` | FR-22 | MS-9 |
| Extended: whether the web Notification API works inside a Tauri 2 WebView2 window on Windows, or the Tauri notification plugin is needed (and its version and license) `[unverified]`; the VS Code extension packages' versions and licenses and the webview CSP pattern `[unverified]` | FR-26, FR-27 | MS-10 |

### 9.4 Shared-contract integration (requests retained for traceability)

SDD-00 v0.4 Appendix E reconciles items 10–17 below. Its current contracts control implementation: canonical hashing follows §5.12 (UTF-16 key order, safe integers, rejection of duplicate keys/lone surrogates/floats), using shared vectors including non-BMP object keys; event verification hashes exact exported bytes. Enrollment backend is Full in SDD-10, while this UI is Extended. The final all-seven-package freeze follows the real checker at Gate 3; stage-2 rehearsal is preliminary. Any later core change invalidates all three Gate 4 evidence pairs.

v0.2's nine requests, items 1 to 9, became CR-89 to CR-97 in that order in SDD-00 v0.3, Appendix D: seven accepted and two merged (CR-90 with CR-79, so stored hashes are never returned; CR-96 with CR-76, so GAP-00.2 is 8.5 h), none declined, so nothing here is adjusted for a declined request. They are applied, and this SDD now references them instead of restating them: the `seen` recipe (§5.11), `GET /session` and `GET /projects` (D-00.4), the unauthenticated routes (§2.5, §7.4), the repeated-decision rule (§5.11), the `ui` block (§5.21), the `auth.event` rule (§5.12), the browser controls (C-9), the testing profile (§3.2, C-22), the page's home (§6), GAP-00.2 at 8.5 h (§9) and the SSE framing (§5.10, as its Full form). New requests continue the numbering:

10. **D-00.4 and §5.12, an export range (Full).** `GET /audit/export?after_seq=&limit=` (role `admin`; `limit` up to 1,000 [choice]) returns exported lines exactly as §5.12 defines them, in chain order. In §5.12's `auth.event` row, add: a session request to `GET /audit/export` writes one `auth.event` with the range (`after_seq`, `limit`). Why: a browser cannot page or check an unbounded chain, and checking exact lines needs no re-serialization (FR-16, FR-19); and without the event, an admin who reads the whole chain in a browser leaves only a sign-in on the record, while the same read with a key is recorded on every request.
11. **§5.10, RunEvent fields (Full; stage 2, so before the rehearsal, P3-05 start, R40: 2026-12-23).** State that each RunEvent carries `line`, its exported line exactly as §5.12 defines it (the stored `body` with the hash segment inserted), and that its other JSON fields are a convenience; "without bodies" means without payload-store bodies; the `aia_contracts` audit vectors are the JavaScript line verifier's test. Why: FR-17 verifies events in the browser over their exact bytes, as FR-19 does for exports; re-serializing parsed JSON would show "mismatch" on every honest event whose route output differs from the stored key set by one added `null`. Fallback if declined: FR-17 shows `seq`, `prev_hash` and `hash` without checking them.
12. **D-00.4 Tiers, SSE.** Move SSE from Full to Extended, built with Werd's token streaming (MS-8). Why: the Full surfaces poll (D-11.3), so no Full client needs push.
13. **§5.10, a display-only `delta` event (Extended; only if MS-8 is built).** On the SSE form, `event: delta` with no `id:` line, so `Last-Event-ID` resume is unaffected [analysis], carrying the `seq` of its `model.called` event and a text or tool-argument fragment; never written to the chain, never replayed; the gateway still hashes the full completion before `model.returned`, as the facade does. With it, §5.21 gains a per-project `stream` setting in `gateway.yaml` (default `false`), recorded as `stream` among the `model.called` parameters (§5.12). Why: one framing for any streaming client, a rule that streamed text is not the record, and engine requests that do not depend on whether anyone is watching a run (FR-21).
14. **D-00.4, two read routes (Extended).** `GET /runs/{id}/chunks/{chunk_id}` (run owner, approver within scope, `admin`; only a chunk the run's `retrieval.performed` events list; the chunk's label at or below the run's; `text` only when the chunk's CorpusManifest entry allows `excerpt` under C-18, otherwise the header and citation only; a read at `restricted` or `controlled` joins §5.12's list of reads that write `auth.event`) and `GET /endpoints` (role `user`; each registry entry's id, location, `max_label`, models, health and last change; no URL, socket path or secret reference). Why: snippets let an engineer check an answer against its source, which NCEES PS 6.10 asks for ("AI-generated results should be verifiable": gateway-governance §7), and the fleet view shows the routing of the capstone demo outcomes (FR-24, FR-25).
15. **§9.1 and §9.3, GAP-00.2 (Full; reconciled re-estimate).** Status remains “In estimate (SDD-11 MS-1 and MS-2)”; hours remain 15.5 h (§5: page code 5, deep link/timeline 1.5, browser hasher test 1, sessions/controls 4.5, mount 1, testing instance 1.5, evidence 1). Current calendar placement is phase 5 after final Gate 4 confirmation, within the 2027-02-18 to 2027-03-21 target window. A pre-demo browser around 2027-03-04 needs a complete scheduled slice; otherwise the CLI is the fallback. C-9’s technical merge and all-three-pair evidence rules remain unchanged. The ledger and schedule must use these hours rather than old R40/R45/R50 margins.
16. **D-00.4, §2.5, §7.4 and §5.12, enrollment redemption (Extended; with GAP-00.30).** `POST /api/v1/enrollments/redeem`: no role, the code in the body; single-use with D-00.6's 15-minute TTL; throttled through the same failed-key-check path as `POST /session`; the same `Host`, `Origin` and `Sec-Fetch-Site` checks; on success it creates the key, sets the session cookie on the server and returns the secret only when the body asks for it; one `auth.event` naming issuer and redeemer. Add it to §2.5's and §7.4's lists of unauthenticated routes. Why: D-00.6's enrollment needs a route that cannot carry a key, and FR-23 must not put a key in page script unless the user asks to see it.
17. **C-22 and §3.2, a testing instance that can restart (Full; before MS-1).** `serve --testing` accepts a non-empty data directory only when it carries the `testing-instance` marker a testing instance wrote at first start; the default and eval-profile instances refuse a directory with that marker. The `aia_contracts.testing` scripted `ModelClient` selects each reply by `task` and the number of assistant messages in `messages`, never by a counter in process memory. Why: FR-10, FR-13 and NFR-4 restart the testing instance on its own directory, which C-22's "refuses a non-empty data directory" forbids, and a resumed run must continue its script in the new process; the marker keeps a fake checker off any real data directory, which is C-22's intent. Fallback if declined: the restart cases run on the default instance with live models, outside the deterministic suite.

Requests to other SDDs:

- **SDD-10:** build `GET /projects`, the export range and RunEvent `line` (items 10 and 11) inside P3-04 if convenient, otherwise MS-1 builds them (1 h, counted here); set the failed-key throttle's values in FR-7, which FR-13's sign-in reuses; review MS-8's streaming path in the model client, which this SDD builds and counts (FR-21); in GAP-00.30, build `POST /enrollments/redeem` as item 16 defines it, calling FR-13's session-creation function, which FR-23 calls. SDD-10 v0.2 cites SDD-11 §9.4 items and GAP-11.1 from earlier drafts: cite SDD-00 Appendix D (CR-89 to CR-97) instead, read GAP-11.1 as MS-1's session work inside GAP-00.2, and return no stored hashes from `GET /approvals/{id}` (CR-79 with CR-90).
- **SDD-13, SDD-14, SDD-15:** commit one recorded output (a `GET /runs/{id}/output` body) and its events as a fixture at each project's first milestone, and size no Werd view (D-11.9); SDD-13 FR-21 stays the `repo-qa` acceptance test.
- **SDD-16:** the capstone’s browser segment follows D-11.8. Phase 5 includes the demo target around 2027-03-04, so “product work” does not mean “after the capstone”. If the page and its evidence finish before rehearsal, FR-22 uses the page timeline (FR-28) and S5.1 its `#/approvals/<approval_id>` deep link (FR-8). Werd’s run view and other deep links require MS-3/MS-4, scheduled separately. If those slices are unfinished, the CLI approver and `aia-gateway audit timeline` remain the fallback. Old GAP-APPR dates are historical only; G-1 and G-3 keep their numbers.

### 9.5 Gaps against the workbook

None. Every hour this SDD needs sits in its milestones (§5). SDD-00 §9.1 lists GAP-00.2 as SDD-11's own row (In estimate); v0.2's GAP-11.1 (the session exchange and browser controls, 3 h) and GAP-11.2 (the testing instance, 1 h) are MS-1 tasks inside it, and the IDs are kept only for traceability. The workbook's 20 h are a reference column (ground rule 6), so the 76.5 h beyond them (Full 55.5 h plus Extended 41 h, less 20 h) are this SDD's estimate, not a gap; GAP-00.2's re-estimate from 8.5 h to 15.5 h is SDD-00's row to update (§9.4 item 15).

## 10. Handoff to implementation

**Preconditions.**

- SDD-00 v0.3 accepted with its Appendix D applied; D-11.8 answered against the current phase-5 dependency schedule; D-11.1, D-11.3, D-11.7, D-11.9 and D-11.10 answered or defaulted; §9.4 items 10, 11, 15 and 17 accepted before MS-1, items 12 to 14 before MS-8 or MS-9, item 16 before MS-9; D-11.11 before MS-10.
- The phase-5 merge window for MS-1/MS-2 is after final Gate 4 confirmation (C-9). Any pre-demo slice has a complete allocation for dependencies and evidence before rehearsal; otherwise the demo uses the CLI and the browser follows. Keep C-9’s all-three-pair revalidation for any core change.
- P3-04 done: SDD-00 D-00.4's run, approvals, events, output and audit routes, `gate3-demo`, the role-check function, the `Host` allowlist and the CLI approver. Known: whether P3-04 built `GET /projects` and the export range, and whether GAP-00.30 has landed (FR-3).
- P3-05's stage-2 rehearsal run and the schemas committed in the platform repo's `schemas/` (`aia-contracts export`), before MS-3.
- Principals on the default instance as SDD-10 §4.6 sets them: a requester (`user`) and an approver (`approver` only, its scope covering `gate3-demo` and the project to be shown), keys from `aia-gateway keys create`; an `admin` key for MS-6 (D-11.10). The testing instance creates its own principals (FR-15). The `Host` allowlist contains `localhost:8700`.
- The SDD-00 §7.1 recipe in place: the gateway on `127.0.0.1:8700`, reachable from the client browser.
- Werd: a current LTS Node.js and its npm; `aia-werd`'s license and visibility per SDD-00 D-00.17. MS-5: each project's recorded output (D-11.9).

**First session** (MS-1, in the platform repo):

1. Read this SDD, SDD-10 §4.4, and SDD-00 D-00.4, D-00.6, D-00.8, D-00.21, §5.10 to §5.12, §5.19, §5.21, C-9 and C-22; check the preconditions above, the merge window included, and record any that fail.
2. Run the §9.3 cookie, reachability and framing checks by hand and record the results, because FR-13's cookie flags depend on them.
3. Enter plan mode and produce an implementation plan for MS-1 only, carrying §3.3 C-1 to C-9 verbatim; stop for Chad's approval (workspace convention: plan-mode approval before multi-file changes). `aia-werd` is created at MS-3.

**Conventions for `aia-werd`'s `CLAUDE.md`** (SDD-00 C-26):

- Commands: `npm ci`, `npm run gen:types`, `npm run fixtures`, `npm run guard`, `npm run licenses`, `npm test`, `npm run e2e` (against the testing instance on `localhost:8710`), `npm run build`; restart the gateway to serve a new build.
- The surface has no authority: never encode policy in the client; show the gateway's answer.
- Gateway text is untrusted: text nodes only, no HTML sink, no markdown; the guard enforces it. Forge URLs are text, not links.
- Never persist or copy the key: the session cookie is the only credential the browser keeps, and no code calls `navigator.clipboard`.
- Events are checked over their `line`, never re-serialized; views render from `JSON.parse(line)`.
- Vitest runs on `happy-dom`; `jsdom` is excluded by the license rule (C-4). E2E starts the testing instance through `e2e/gateway.ts` (§4.8).
- Contract types are generated: change SDD-00 first, then regenerate. Route and project-output types are hand-written and name their source.
- `seen` hashes and event checks are computed from the received objects with the shared canonicalizer and the `aia_contracts` vectors; never echo or invent them.
- Claims follow SDD-00 C-29: "hash matches" never means "tamper-evident".
- Poll in Full; `EventSource` only in MS-8's stream client.
- Same origin only (C-5); open `http://localhost:8700/ui/`.
- Link to this SDD, which moves to the repo's `docs/sdd/` once the repo exists (SDD-00 C-26).

**Definition of done.** Full: MS-1 to MS-7 complete, or deferred in §5's order with each loss recorded in DECISIONS.md; §8's Full evidence saved; SDD-00 C-30 met. Extended: each milestone that is built passes its §8 items. There is no Core to complete.

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| [clients-auth](../research/clients-auth.md) §1, §2, §4, §7, §8, Recommended defaults, risks, Contradicts 1, 2, 7 and 8, verification rows 1 to 9, 25 and 36 | Candidate UIs and their status; SSE facts and the connection limit; OIDC providers; the browser security baseline and its CSP; the 20 h split and its cut list; the page; Open WebUI's license; React, Vite and Tauri versions |
| [gateway-governance](../research/gateway-governance.md) §2, §3, §4, §6, §7, Contradicts 8 | Exposure options; who reads the audit record and what tamper evidence needs; approval content and per-item batch decisions; output escaping and ASI09; the responsible-charge and NCEES texts; Agent Inbox archived |
| [SDD-00](SDD-00-system-architecture.md) v0.3: §2.3, §2.5, §3.2, §3.4, §5, §6, §7.1, §9, §11.3, D-00.1, D-00.4 to D-00.10, D-00.17, D-00.21, C-4, C-9, C-14 to C-16, C-20 to C-22, C-25, C-26, C-28 to C-30, Appendix D (CR-76, CR-79, CR-89 to CR-97) | Every contract, rule, ledger row and disposition this SDD consumes |
| [SDD-10](SDD-10-governance-gateway.md) FR-6, FR-7, FR-9, §4.3, §4.4, §4.6 | What P3-03 builds; the CLI baseline; the solo principals |
| [SDD-13](SDD-13-repo-qa-gis.md) FR-21; [SDD-14](SDD-14-pr-review-bot-aec.md) §4.3; [SDD-15](SDD-15-test-generator-ms.md) §4.3; [SDD-16](SDD-16-capstone.md) | The `repo-qa` acceptance test; ReviewResult; TestGenResult; the capstone's surface |
| The separate Herd project | Herd's place behind the gateway (§2.2) |
| schedule facts (historical) §3; executable schedule (historical) §1 and §2 (R40, R40-C, R45, R45-C, R50) | P3-06's hours and priority; R40 dates, the W15 chain after P5-05, gate margins and the horizon readings |
| npm registry, opened 2026-11-05: `vite/8.3.6`, `vite/6.4.5`, `@vitejs/plugin-react/latest`, `@tailwindcss/node/4.3.4`, `@tailwindcss/vite/4.3.4`, `lightningcss/1.33.0`, `lightningcss-win32-x64-msvc/1.33.0`, `json-schema-to-typescript/16.0.0`, `js-yaml/5.2.3`, `argparse/2.0.1`, `vitest/5.1.0`, `@playwright/test/1.65.0`, `scheduler/latest`, `tailwindcss/latest`, `zustand/latest`, `typescript-eslint/latest`, and the dist-tags of `typescript` and `vite` (`https://registry.npmjs.org/<name>/<version>`) | Versions, licenses, dependency and peer ranges in C-2, C-4, §4.7 and D-11.7 |
| npm registry, opened 2026-11-05: `happy-dom/21.0.4`, `jsdom/31.0.0`, `lru-cache/11.5.3`, `entities/latest` (9.0.0), `buffer-image-size/latest` (0.6.4) | happy-dom's license, engines and dependencies; `jsdom`'s `lru-cache` ^11.5.3 and its BlueOak-1.0.0 license (C-4, §4.7) |
| PyPI JSON, opened 2026-11-05: `playwright` (1.64.1), `pyee` (16.0.1), `greenlet` (3.5.6), `pytest-playwright` (0.10.0), `python-slugify` (9.1.3), `text-unidecode` (1.3) (`https://pypi.org/pypi/<name>/json`) | The `browser` pytest's dependency and its licenses; why `pytest-playwright` is not used (§4.7) |
| https://docs.npmjs.com/cli/v11/commands/npm-query | `npm query` output includes each package's `license` (C-4) |
| https://html.spec.whatwg.org/multipage/server-sent-events.html | A failed connection is not retried; 204 stops reconnection (D-11.3, FR-20) |
| https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors; https://developer.mozilla.org/en-US/docs/Glossary/Site; https://developer.mozilla.org/en-US/docs/Web/Security/Secure_Contexts | No `default-src` fallback for `frame-ancestors`; the port is ignored when determining the site; `http://localhost` is a secure context |
| https://www.rfc-editor.org/rfc/rfc6265#section-8.5 | "Cookies do not provide isolation by port" |
| https://learn.microsoft.com/windows/wsl/networking | Windows apps reach Linux apps through `localhost` in NAT mode; mirrored mode |
| https://pypi.org/pypi/fastapi/json (opened 2026-11-05) | FastAPI 0.162.0, MIT; built-in SSE (FR-20) |

### B. Glossary

- **Surface**: a client in which an approver decides: the approval page, Werd and, in Extended, the tray window and the VS Code panel.
- **Gateway half**: the parts of this SDD that change `aia-gateway`: MS-1, MS-2 and the gateway work of MS-8 and MS-9 (C-9).
- **Testing instance**: a gateway started with `serve --testing` (FR-15) on fakes, on an empty data directory or one its own marker identifies (§9.4 item 17), used for deterministic browser evidence; never the default instance.
- **Page timeline**: FR-28's read-only list of the open approval's run events in the page.
- **Seen hashes**: the hashes of the preview and check objects a client received and rendered (SDD-00 §5.11).
- **Project view**: Werd's rendering of one domain project's output (FR-18).
- **Draft panel**: FR-21's display of streamed deltas, replaced by the run's output at `run.finished`.
- **Deep link**: a `#/...` address that opens one view of Werd.
- **Guard**: the dependency-free script that fails the build on HTML sinks, storage APIs, `navigator.clipboard`, `EventSource` outside the stream client, or absolute URLs in Werd's source.

### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft. Both branches of D-PLAN.3 designed; five SDD-00 changes proposed; all decisions PROPOSED |
| v0.2 | 2026-11-05 | After review A (builder, conformance, discipline) and review B (technical soundness). SDD-10 is now the baseline: the session exchange, `GET /session` and the C-9 controls are built here (FR-13, GAP-11.1 at 3 h, review B's sizing over review A's 1.25 h), and evidence reads the JSON events route because `audit timeline` arrives in P4-04. `seen` hashes are computed by the client over what it received, with JavaScript and Python vectors, matching SDD-10 FR-9; stored hashes are no longer exposed. Polling replaces SSE for run events (D-11.3); SSE is stretch, with its framing proposed for SDD-00 only if chosen. Framing and caching closed (`frame-ancestors 'none'`, `X-Frame-Options`, exact same-origin checks, `no-store`); sessions survive restarts; the served bundle is copied and hashed at start; a testing instance (FR-15, GAP-11.2) makes browser evidence deterministic. Hours re-priced: Branch P 8.5 h with 11.5 h released; Branch W re-split inside 20 h, moving recent runs, thread continuation, the causal timeline (FR-12) and "approve all" to stretch. New: D-11.6 (page priority), D-11.7 (`lightningcss`), D-11.1 option E, a §9.1 row for SDD-10 D-10.1, R-11.9; R-11.2 now covers SDD-10's cut of the output route. Corrected: C-2 and §4.7 (the UI stack), C-4 widened to the C-15 families with a named report, FR-10's restart test, sparse `seq`, NFR-2 measured in one browser, preview kind `none`, the repeated-decision response, header dependencies (P3-05), the page's home. §9.4 grows to nine items. Declined: review A's GAP-11.2 for exposed hashes (none are exposed now); review A's statement that self-approval refusal is unfunded (SDD-10 D-10.2 and MS-3 build it; only approver-scope filtering is deferred); review B's `argparse` 3.0.4 (`js-yaml` 5.2.3 resolves `argparse` ^2.0.1, which is 2.0.1 under Python-2.0; the license family is unchanged) |
| v0.3 | 2026-11-05 | Feature-rich direction and the 2027-02-14 calendar (ground rules 6 and 12); SDD-00 v0.3 adopted. **Tiers:** Core 0 h, because no gate or track requirement needs a browser surface; Full 40 h; Extended 30 h; the workbook's 20 h become a reference column. **Promoted to Full:** both surfaces as one plan (the page, SDD-00 GAP-00.2, then Werd); v0.2's stretch items FR-12 (run list, follow-ups in a thread, the event tree) and "approve all" for one request; the label selector (a v0.2 non-goal); the routing card; in-browser hash checks of run events (FR-17); views of the three domain projects (FR-18); an audit viewer (FR-19); `coverage` and create items in the detail (FR-4). **Extended:** SSE live events and display-only token deltas (v0.2 stretch, and the plan's "chat with streaming", moved out of Full with the reason in §4.2), notifications, SSO sign-in and enrollment, citation snippets, a fleet view, a Tauri window (v0.2 roadmap) and a VS Code approvals panel. **Withdrawn**, because they existed only to fit the old budget: Branches W, P and C as the input to D-PLAN.3, D-11.6 (the page's priority), v0.2's cut lines and stretch list, the "11.5 h released" figure, and the §9.1 row for SDD-10 D-10.1 (SDD-00 v0.3 places the session work here: CR-76, CR-95, CR-96). **Adopted from SDD-00 v0.3:** v0.2's nine requests are CR-89 to CR-97 (seven accepted, two merged, none declined), so the `seen` recipe, the `ui` block, the `auth.event` rule, the C-9 controls, the testing profile, `GET /session`, `GET /projects` and the SSE framing are referenced, not restated; stored hashes are never returned (CR-79 with CR-90); the gateway half follows the core freeze (D-00.21, new C-9). **New:** D-11.8 (surfaces and their window), D-11.9 (who builds the project views), D-11.10 (admin sign-in); FR-16 to FR-27; R-11.10 to R-11.12; §9.4 items 10 to 15, with v0.2's items 1 to 9 mapped to CR-89 to CR-97; requests to SDD-10, SDD-13 to SDD-16. Goals G-5 to G-7 serve the promoted features; the goals are ordered so that G-1 and G-3 keep the numbers SDD-16 cites. D-11.4 merged into D-11.1; R-11.2 merged into R-11.5; R-11.8 retired (SDD-00 §5.12 adopted the rule, CR-92); GAP-11.1 and GAP-11.2 are MS-1 tasks inside GAP-00.2. **Declined from the plan's expansion list:** a CAD-side panel (roadmap, unsized: one SDK per tool and C-16's GPL exclusions) and markdown rendering of model text (the approver reads the bytes). Dates moved to R40 events; the old calendar's dates removed. **Schedule readings:** R40's GAP-APPR row (the page on 2026-12-30, inside the freeze) is resolved in favor of SDD-00 v0.3 (§4.2); D-11.8's window (i) is priced as a delay to the Core chain, which takes all of R40's Gate 4 margin, and window (ii) as 1.7 days of the capstone's; the horizon readings in §5 follow R45, which still leaves P3-06 after the course end, and R50, which holds only P3-06's workbook 20 h |
| v0.3 (after review) | 2026-11-05 | After the independent review of v0.3 (20 findings). **Schedule (blocker):** D-11.8 no longer spends course-horizon hours at 40 h/week: window (i) at 45 h/week or more with D-PLAN.22, otherwise window (iii), the product horizon, with the capstone on the CLI approver; window (ii) is priced with what it pushes back (P1-08 past 2027-02-14 in R40; P5-08 and P5-09 in R40-C); D-PLAN.22 joins the dependencies; the R50 reading shows the displacement; R-11.1 now applies at 45 h/week or more; §9.4 item 15 is a re-estimate and window alignment, not editorial. **Hours re-priced:** Full 40 → 55.5 h (MS-1 5.5 → 8, MS-2 4 → 8.5, MS-3 10 → 14, MS-4 9 → 11.5, MS-6 3.5 → 4, MS-7 1.5 → 3), Extended 30 → 41 h (MS-8 10 → 13.5, MS-9 8.5 → 10.5, MS-10 11.5 → 17); GAP-00.2 15.5 h; R-11.9's early signal at 8 h. **Majors:** a restartable testing instance (FR-15, §9.4 item 17, with a stateless scripted model); enrollment as SDD-00 item 16, with the session set on the server, the key shown once only on request and no clipboard (FR-23); RunEvents verified over `line` (FR-17, item 11); the page gains an approval deep link and a run timeline for SDD-16 (FR-8, new FR-28), and SDD-16 is told which surface carries what; `happy-dom` for Vitest, `jsdom` excluded (BlueOak-1.0.0 `lru-cache`); the page's hasher tested by a local `browser` pytest; session export reads write `auth.event` and the download is G-4's one exception (item 10). **Minors:** FR-26 is a tray window for notifications without a tab, with a session cookie only (new D-11.11); `POST /session` throttled; no `/` redirect; middleware order stated; terminal state from events for approver-only principals (FR-10, FR-20); D-11.10 cites D-00.4 exactly; FR-4 shows `basis`, `kind`, `suppression`, `citation` and `subject`; FR-18 shows the accepted file's path, hash, test ids and `added_lines`; FR-24 returns text only for `excerpt` sources; FR-21 streams per project with `stream` in `model.called`. **Builder questions settled:** canonical form, the line rule, roles, label order, `gate3-demo`'s input and coverage reasons point to SDD-00 and SDD-10; the DOM environment, the hasher runner, middleware order, the start/stop helper (§4.8), evidence homes (§4.8), the checkpoint search (FR-19), create-item rendering (FR-4) and per-project streaming are decided here [choice]. **Declined, with reasons:** `pytest-playwright` as the hasher runner, because it requires `python-slugify` and so `text-unidecode` 1.3 (Artistic or GPL), outside C-15: the test drives `playwright` directly; the review's reading of `added_lines` as "the lines it adds", because SDD-15 §4.3 defines it as the uncovered lines the file reaches; a scripted model keyed by `run_id` and an ordinal, because `run_id` is minted at run time and an ordinal kept in memory is what a restart loses: it is keyed by `task` and the assistant-message count instead; `@testing-library/react`, not needed with `react-dom/client` and `act` |
| v0.3 (completion integration) | 2026-11-05 | Shared requests reconciled with SDD-00 v0.4 Appendix E; exact canonical-byte/vector rules, enrollment backend/UI tiers and final freeze made explicit. Current merge windows now name final `freeze/core` at passing Gate 3 rather than the schema rehearsal; all course-horizon browser slots require regenerated tiered-capacity proof instead of old R40/R45/R50 margin arithmetic. Existing after-review requirements and estimates retained. |
