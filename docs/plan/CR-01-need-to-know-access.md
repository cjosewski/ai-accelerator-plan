# CR-01 — Need-to-know access control

| Field | Treatment |
| --- | --- |
| Status | Design chosen by Chad on 2026-11-14 (option A, with a per-client path to a policy engine); estimate PROPOSED; scheduled in the [implementation plan](IMPLEMENTATION-PLAN.md) as block D10 before Gate 3 |
| Decision | [D-PLAN.41](DECISIONS.md) |
| Changes | SDD-00 §5.2 Principal, §5.3 PolicyBundle, §5.4 corpus manifest entry, §5.5 chunk provenance, §5.6 index manifest, §5.7 retrieval query and hit, §5.12 audit events, §5.20 ports; SDD-07 FR-9 filters; SDD-10 read tools, approval previews and the PolicyEngine port |
| Freeze | Lands before the Gate 3 freeze because it changes core contracts. The policy-engine adapter (part 5) is not built before the freeze |
| Estimate | 18 h for the built-in engine and the engine contract [estimate, not yet reconciled with the SDD owners' §5 ledgers]. A Cedar or OPA adapter is a separate, unbooked item |

## 1. Problem

Some projects hold information that only named people may see. The current design gives each person a label ceiling (`max_label`) and binds service keys to a gateway project, but a gateway project is an agent application (Repo Q&A, the review bot, the test generator), not a client job. Client work lives in the data: each corpus source carries a `data_label` that travels with every chunk and search hit. Nothing therefore stops a user cleared for `restricted` from reading every restricted source, and SDD-07 filters by label, not by who may see the source. Approver scope (GAP-00.30) is recorded but enforced only in Full.

## 2. The rule

A person may read a source, a chunk built from it, a search hit, a file range, a sandbox mount or an approval preview that contains its content if and only if all three hold:

1. the source's `data_label` is within the person's `max_label` (unchanged);
2. the person holds **every** compartment tag on the source;
3. none of the source's compartments is on the person's wall list.

A compartment is a need-to-know tag such as `client:example-highway` or `site:water-plant-12`. A source with no compartments is governed by its label alone. Sources labelled `restricted` or `controlled` must carry at least one compartment: ingestion refuses them otherwise, so a missing tag fails closed instead of exposing the source to everyone at that label.

Routing is unaffected. Need-to-know decides who may read; the label alone still decides where data may travel (SDD-00 §5.3, D-PLAN.38).

## 3. Contract changes

| Contract | Field | Type | Meaning |
| --- | --- | --- | --- |
| Principal (§5.2) | `compartments` | list of str | Tags the person is cleared for |
| Principal (§5.2) | `walls` | list of str | Tags the person is barred from even if granted elsewhere; a wall always wins |
| CorpusManifest entry (§5.4) | `compartments` | list of str | Set from the project's contract or NDA (D-PLAN.42); required for `restricted` and `controlled` |
| Chunk provenance (§5.5) | `compartments` | list of str | Copied from the manifest entry, like `data_label` |
| IndexManifest (§5.6) | `compartments` | list of str | Union over the indexed sources, so an index a person cannot use at all is skipped before search |
| RetrievalHit (§5.7) | `compartments` | list of str | Travels with the hit, like `data_label` and `license_spdx` |
| AuditEvent (§5.12) | `access.decided` | event | `{decision, reason, rule, principal_id, resource_ref, engine, engine_version}`; one per denied read, and per allowed read of a compartmented resource |
| AuditEvent (§5.12) | `access.changed` | event | A compartment or wall granted or removed: who, by whom, when |
| PolicyBundle (§5.3) | `access` | section | `engine: builtin` in Core; the access rules' SHA-256 joins `policy_version` |

All new fields are optional on input and default to empty, so existing fixtures stay valid. Service and eval keys carry their own `compartments`.

## 4. Requirements that keep the engine replaceable

These three are acceptance requirements, not guidance:

- **R1 One decision point.** Every read path calls `authorize(principal, action, resource) -> AccessDecision` behind the existing `PolicyEngine` port. Read tools (`code.search`, `code.read_range`, `code.grep`, `code.find_symbol`, `code.graph_neighbors`), file reads, sandbox mounts and approval previews go through it. A conformance test fails if a handler checks labels or compartments itself.
- **R2 Attributes, not code.** Compartments, walls and labels are data on principals and resources. No client, project or person name appears in source code or in rule logic; the built-in engine evaluates only the rule in §2.
- **R3 Every decision has a reason.** `AccessDecision` is `{allowed, reason, rule, engine, engine_version}` and is written to the audit chain as `access.decided`. This record is what lets two engines be compared later.

Search needs a filter before ranking, not a per-item check after it, or restricted text could shape the results. The port therefore also exposes `prefilter(principal) -> {max_label, allowed_compartments, walls}`. SDD-07 applies it with the other FR-9 filters before ranking, and `authorize()` re-checks each returned hit and each graph-expansion step.

## 5. Path to a policy engine, per client

Some clients' security teams will want a named policy engine; others will not care. The engine is a per-deployment choice in `policy.yaml`:

| `access.engine` | Engine | When |
| --- | --- | --- |
| `builtin` | The §2 rule in Python | Default; Core; every demo |
| `cedar` | Cedar through `cedarpy` (in-process) | A client that wants analyzable policies; the gateway-governance brief lists Cedar as the enterprise path |
| `opa` | OPA with Rego (sidecar) | A client that already runs OPA |

Moving a client from `builtin` to `cedar` or `opa`:

1. Write the client's policies. The §2 rule maps to two `permit` policies and one `forbid` for walls; the client may add its own.
2. **Shadow mode:** run the new engine beside `builtin` and log both decisions on every request, with any disagreement as an audit event, until the client's acceptance set and a recorded period show full agreement.
3. Search prefiltering: keep the built-in `prefilter()` and use the engine for per-item decisions, or compile the engine's policies into a filter with partial evaluation where the engine supports it (`[unverified]` for Cedar; to check before relying on it).
4. Switch `access.engine`; the policy hash in every event changes with it.
5. Re-run the three domain suites on the changed core hash, as SDD-00's revalidation rule requires.

Not booked: a Cedar adapter with its shadow-mode comparison is estimated at 10 to 16 h plus the domain re-runs [estimate], scheduled only when a client asks for it. Importing compartments from document systems (SharePoint, Autodesk Construction Cloud, ProjectWise) is a later tier, not researched.

## 6. Work breakdown

| ID | Deliverable | Hours |
| --- | --- | ---: |
| ACC-1 | Contract fields in §3, schema versions, fixtures and validation, including the ingestion refusal for untagged `restricted` and `controlled` sources | 2 |
| ACC-2 | `authorize()` and `prefilter()` behind the PolicyEngine port, the built-in engine, `AccessDecision` and the `access.decided` event | 3 |
| ACC-3 | SDD-07: prefilter before ranking, index skip by compartment union, per-hit and graph-expansion re-checks | 3 |
| ACC-4 | SDD-10: read tools, file reads, sandbox mounts and approval previews through `authorize()`; an approver must be cleared for a change to see its preview | 3 |
| ACC-5 | Compartment and wall administration through config and the admin CLI, with `access.changed` events | 2 |
| ACC-6 | Tests: the conformance test for R1, negative cases (non-member search, read range, grep, preview, wall override, untagged restricted ingestion, service key), and Gate 3 case T-G3-A below | 3 |
| ACC-7 | Engine contract for part 5: the `access.engine` setting, the shadow-mode hook and a written mapping of the §2 rule to Cedar | 2 |
| | **Total** | **18** |

## 7. Gate 3 acceptance case

**T-G3-A Need-to-know holds for agents.** Two principals with the same `max_label: restricted`; one holds `client:demo-restricted`. A fixture source labelled `restricted` with that compartment is indexed with public sources. Both ask Repo Q&A the same question whose answer is only in the restricted source. The cleared principal gets a cited answer; the other gets an answer with no citation to that source, no restricted text in any prompt sent to a model, and `access.decided` deny events naming the rule. A `code.read_range` call on the source by the second principal is refused. The audit timeline shows both runs and every decision.

## 8. Open items

- Reconcile the 18 h with the SDD-00, SDD-07 and SDD-10 owners' §5 ledgers, and record the contract changes as change requests in each SDD.
- Whether GAP-00.30 (approver scope, Full, 3 h) moves to Core, since previews now check compartments directly.
- Who may grant compartments at a client: the contract owner, IT, or both with approval.
