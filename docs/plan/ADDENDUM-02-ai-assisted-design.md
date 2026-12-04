# Addendum 02 — AI-assisted architectural, civil and mechanical design

| Field | Treatment |
| --- | --- |
| Status | Included at Chad's request; implementation choices, estimates and delivery dates below are proposed |
| Date | 2026-11-06 |
| Tracking | GitHub Project 3, driven and monitored by the project tracker; implementation remains unbooked |
| Purpose | Extend the product into prompt-driven creation, modification, analysis and iteration of engineering designs through native application APIs and MCP bridges |
| Relationship | Complements the 17 baseline SDDs and Addendum 01 reality capture; informs the firm-wide implementation program in Addendum 03 |
| Estimate | 192 h bounded cross-discipline pilot: 54 h common controls/concept, 52 h native AEC, 48 h mechanical/analysis, 38 h integration/evidence. No dated allocation |
| Scope basis | One small complete building example, one controlled site/road example and one small mechanical assembly. Existing licensed applications and qualified bridge candidates are prerequisites |

## 1. Product outcome

AI-assisted design is now an explicit capability. An architect or engineer describes the intent, constraints and desired change; the assistant reads the project, creates alternatives, drives the authoring application, runs appropriate checks and presents the resulting design for review. The system should support iterative design of a complete bounded asset: a building, a site with a roadway, or a mechanical system with its constituent parts, assembly relationships and analysis evidence.

MCP supplies a tool interface for an LLM to invoke application operations. The design outcome still depends on the bridge's actual tool coverage, native object semantics, current document state and engineering validation. This addendum therefore specifies what each design must contain and what evidence establishes success, rather than inferring success from a tool response or screenshot. The MCP specification describes model-invoked tools and assigns input validation/access control to implementations; application transactions and engineering correctness remain integration responsibilities. [MCP tools specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx).

The product supports the design loop through editable artifacts and analysis. A rendered concept, a native BIM/CAD model and a checked engineering design are separate milestones within that loop. The acceptance record states which milestones a particular run has reached.

[Addendum 04 — visualization, digital twins and XR](ADDENDUM-04-visualization-digital-twins-xr.md) is a dedicated downstream and collaborating workstream across design, review, construction and operations. Design/BIM owners retain authoritative geometry, parameters and engineering decisions; visualization/XR specialists own presentation and experience delivery, and the asset/service owner owns operational twin use. This addendum's concept recipe remains in scope. Hand off native revision, element map, units/frame, rights and declared design status; return review issues against that revision rather than silently applying visual edits to the source design. Specialist production and immersive/twin delivery are priced separately in Addendum 04.

## 2. Workflows to support

| Discipline | Prompt-driven workflow | Native output and evidence |
| --- | --- | --- |
| Architecture | Turn an accommodation brief into massing, levels, rooms and envelope alternatives; modify dimensions, layout and selected building elements; compare options | Blender concept scene where useful; native Revit levels, walls, floors, rooms, openings/family instances and a small schedule/view set; editable parameters and model checks |
| Civil/site | Read a controlled terrain/parcel fixture; develop site layout, access and grading alternatives; create and revise a roadway | Native alignment, profile and corridor/assembly relationships, rebuilt surface and section/quantity outputs; units, coordinate frame and geometric constraints preserved |
| Mechanical parts | Generate a parametric part from functional dimensions; revise features and manufacturing constraints | Rebuildable solid/feature history or parametric source, dimensional checks, export and drawing information appropriate to the selected CAD backend |
| Mechanical systems | Assemble parts, establish joints/mates, resolve interference and iterate a functional system | Native assembly and BOM, constrained degrees of freedom, intended motion/contact and interface definitions; each part traceable to its source revision |
| Analysis and optimization | Define explicit material/load/support cases; run a qualified solver; compare alternatives against objectives and constraints | Solver input deck, mesh and configuration, convergence/benchmark evidence, results tied to the exact model revision, and a reviewable candidate-selection record |
| Capture-to-design | Use a validated capture as context, identify a requested change and compare design alternatives to observed conditions | References to Addendum 01 artifacts/frames and corresponding BIM/CAD revisions; measured evidence remains distinct from a splat's appearance |

Broader assets—multi-building developments, roadway networks, HVAC/piping systems, thermal/fluid systems and complex mechanisms—remain target use cases. Each requires a later recipe/tool/validation profile and estimate. The first pilot proves a complete small example in each discipline; it does not assert arbitrary building, roadway or machine coverage.

## 3. Bounded demonstrations

### 3.1 Building and site

Use an owned or synthetic small two-storey building brief with explicit footprint, storey heights, room/program requirements and a controlled site frame. The assistant produces concept alternatives and then creates a selected editable native model. A follow-up prompt changes a real parameter—for example, a room dimension or floor height—and the system rebuilds affected elements, schedules and checks.

The Revit example must contain the native element types the task calls for. Imported mesh/DirectShape content can supply context or an intentionally generic object; it cannot silently stand in for a required parametric wall, room or family. Record the element IDs, types, dependencies and warnings. The pilot includes a small schedule/view set, not a full permit/construction drawing package or an unqualified whole-building compliance claim.

The fixture supplies qualified wall/floor/door types, project units, level and phase conventions, and room-boundary rules. Verify actual room enclosure and association with the intended level/phase. Preparing missing families, resolving worksharing content or repairing an unrelated production model is additional effort, not an assumed zero-cost input.

Use a corresponding synthetic terrain/parcel fixture for a separate short roadway/site design: one alignment and profile, one assembly/corridor configuration, a rebuilt surface and selected sections/quantities. Fix the design envelope, units, horizontal/vertical frame, grade/curvature limits and tie-in points before the run. A road-shaped Blender mesh is a concept output; the civil demonstration passes only when the selected civil application exposes the required editable native objects and rebuild evidence.

The civil fixture includes a known existing-ground TIN/boundary, qualified assembly/subassemblies, styles and corridor target mappings. Record the source surface and vertical reference; a corridor without valid targets or a rebuilt surface cannot pass merely because object creation returned an ID.

### 3.2 Mechanical assembly and analysis

Start with a small manually actuated hinge/bracket fixture or equivalent bounded assembly, with complete parts and BOM, mating/joint relationships, one intended motion and declared load paths. Use parametric parts so the assistant can change a dimension and regenerate the assembly. Mechanical completeness means the stated functional requirements, connections and analyses are covered, not that the object merely looks assembled.

For the first analysis, use a small linear-elastic static case with explicit geometry version, material values, supports, loads, contacts/simplifications and mesh settings. Compare a declared quantity against an analytic reference or validated benchmark, run mesh refinement, then change one design variable and rerun. Report solver warnings, reactions/balance, displacement and the selected stress measure with their units. A successful solver exit alone is not a pass; singularities and unmodeled contacts cannot be hidden behind a maximum-stress number.

Check the complete declared load path, including pin/fastener and base transfer, using independent calculations or a justified assembly idealization for each load case. Design-specific allowable stress, connection capacity and deflection criteria must pass separately from benchmark accuracy and mesh convergence. If governing contact/preload or another necessary physical effect is omitted, mark the assembly's functional claim unsupported; a passing isolated bracket analysis is insufficient.

DES-07 owns a bounded geometry/mesh-to-solver adapter: element/connectivity mapping, semantic boundary sets, material/load/support assignment, output requests, solver-status parsing and results tied to the source revision. A qualified mesher and solver do not supply this integration. Start with one element formulation and a controlled recipe; after geometry changes, validate and reselect the loaded/supported regions. Unexpected topology or set changes fail closed until validated re-selection; generic topology robustness and arbitrary CAD/solver interoperability are outside this pilot.

The first system need not include CFD, nonlinear contact, fatigue, thermal effects or manufacturing-process simulation. When one of those becomes necessary to the functional claim, it becomes a named additional analysis scope with an appropriate solver and validation profile. Optional native Fusion/SolidWorks analysis features are qualified against the installed release and entitlement rather than presumed present.

## 4. Toolchain and host architecture

### 4.1 Candidate backends

| Surface | Starting proposal | Qualification and ownership |
| --- | --- | --- |
| Blender | Qualify a current Blender MCP bridge and a restricted recipe layer over the supported Python API | Record whether the selected bridge is the Blender Lab prototype or a community implementation, its commit, exposed operations and Blender compatibility; arbitrary code execution is not the product's default authoring interface |
| Revit | A supported native add-in/API boundary with MCP-facing typed commands | Record installed Revit build/runtime and bridge compatibility. Model modifications enter valid API context, with transactions/failure handling; socket callbacks cannot directly mutate a document |
| Civil/site authoring | A native Civil 3D/Dynamo/API recipe or qualified bridge exposing the required civil objects | Check actual alignment/profile/corridor/surface support and installed minor-version runtime; unavailable operations remain unsupported until implemented and tested |
| Mechanical geometry | CadQuery-based reproducible parametric workflow as a candidate; native Fusion adapter when the workflow needs it | Qualify geometry kernel, assembly semantics, exports and license/packaging decisions; neutral geometry exchange does not promise feature-history/mate preservation |
| Mechanical analysis | A separately qualified mesher/solver route, such as a reviewed CalculiX workflow, or a qualified native application analysis API | Exact tool/license/host/entitlement and supported analysis types are part of the recipe. Do not infer stable automation from an early-access capability |
| LLM/orchestration | Existing Herd/gateway plus a qualified tool-capable model | Herd serves language-model inference; authoring applications and solvers remain separate execution surfaces with their own lifecycle and permissions |

Current tool investigation: [AEC and authoring bridges](../research/ai-assisted-aec-design.md), [mechanical CAD and analysis](../research/ai-assisted-mechanical-design.md). These primary-source checks establish candidates, not installed/benchmarked compatibility. No new bridge has been installed or live document edited for this planning task.

MCP protocol and SDK versions must be pinned to the actual client/server pair, with schema/capability tests. Bridges using different protocol generations may have different lifecycle/negotiation behavior. Protocol tool annotations and documentation do not replace policy enforcement. The qualification record includes native application build, host runtime, bridge commit, tool schema hash, recipe version and model/prompt version.

### 4.2 Design loop

```mermaid
flowchart LR
  I["Design intent and constraints"] --> P["Typed candidate plan"]
  R["Project state and permitted references"] --> P
  P --> C["Candidate working copy"]
  C --> V["Native model and analysis checks"]
  V --> D["Design delta and evidence"]
  D --> H["Human approval"]
  H --> E["Version-checked commit or export"]
  E --> R
  V --> P
```

The assistant can iterate candidates in a disposable working copy through separately admitted operations. Preserve SDD-00 C-5's decision for each write/network effect: each fully resolved typed candidate batch receives a single-use approval. A capability/resource envelope is an additional limit, not blanket approval for unspecified future writes. Changes to the retained project require approval of a concrete, reviewable delta tied to its base state. Creating a working copy, consuming compute and invoking a solver are explicit admitted operations, not read-only lookups.

The gateway remains the enforcement point for product operations. A bridge hidden behind an MCP client is not automatically governed: the client must route the admitted call through the gateway, and the host must reject unauthenticated/direct bypass calls. Bridge execution must not inherit unrestricted access to every open project, shell, network target or credential on the host.

The initial route is a reviewed first-party gateway adapter making outbound calls to the qualified native bridge. External-agent ingress through an MCP facade requires SDD-10's Full facade/scopes first. Loading third-party gateway plugins or claiming hostile-code containment requires the existing Extended executor split before loading them. Those upstream tier prerequisites are outside this addendum's 192 h; DES-02 implements the bounded native-authoring integration, not the missing baseline platform. Qualify each host/bridge restriction in DES-00 and reject a route that cannot enforce it.

### 4.3 Proposed design contracts

These records are proposed addendum-local models until accepted into the SDD-00 contract set. Existing `fs.apply_patch` approval covers a text write, not a native CAD/BIM transaction.

| Record | Required content | Key rule |
| --- | --- | --- |
| `DesignIntent` | Task and functional requirements, input document refs, units/frame, editable versus protected objects, objectives/constraints, requested output level and review owner | Distinguish hard constraints from preferences; unresolved load, material, dimensional or frame assumptions remain explicit |
| `DesignRecipe` | Typed operations, parameter ranges, backend/app/bridge versions, expected native object types, permitted effects and resource budget | No unreviewed arbitrary script or generic shell escape as the default product path |
| `DocumentRevision` | Native document identity, working-copy identity, relevant element/object fingerprints, revision and reference dependencies | Re-read before commit; changed base state invalidates the prior delta and approval |
| `DesignDelta` | Created/changed/deleted objects, before/after parameters, dependency effects, warnings, preview and validated candidate artifact hashes | Human sees meaningful native changes and affected scope, not only an image or prose summary |
| `AnalysisSpec` | Model revision, materials/units, loads/supports, contacts, solver settings, mesh policy, acceptance profile and declared idealizations | Every assumption is attributable; an LLM-suggested assumption is not silently promoted to measured input |
| `DesignEvidence` | Rebuild result, topology/constraint checks, baseline/analysis results, units/tolerances, known limitations and retained native/export artifacts | Match evidence to the exact candidate revision; an old analysis does not certify a modified part |
| `AuthoringAttempt` | Job/attempt ID, caller/project, approved plan hash, host session, transaction state and before/after fingerprints | Unknown outcomes are reconciled before retry; no duplicate creation from blind replay |

Shared audit fields follow the existing canonical JSON/numeric conventions. Keep large geometry, meshes, model files and screenshots in immutable artifact storage; store bounded references and hashes in the audit. Do not put binary models or uncontrolled image content into the text-retrieval index.

### 4.4 Transactions, preview and recovery

- Identify the intended application and document explicitly. Require the expected revision/object state, declared units/frame and allowlisted operation parameters before execution.
- Build preview geometry in an isolated working copy or a qualified native rollback workflow. An undo stack is not a sufficient durability/recovery contract for every host. Determine which operations actually roll back during qualification.
- Use the host's supported context/thread/event mechanism. For Revit, native transactions and external-event dispatch belong inside the add-in boundary. For other hosts, verify their own transaction/recompute behavior rather than borrowing Revit semantics.
- Queued/accepted dispatch is not completion. Revit external-event acceptance and a transaction status of `Pending` remain unresolved until a terminal host result is obtained. Require committed status plus native readback/rebuild evidence before success; pending or unknown attempts cannot be retried blindly or reported as completed.
- Serialize writes per document. Revalidate state immediately before commit; a human edit, external reference change or intervening automation invalidates a stale proposal. Worksharing/central-model publishing is outside the first pilot unless separately qualified.
- Bind approval to the base revision, recipe, resolved arguments and candidate delta/artifacts. Rerunning a stochastic candidate after approval is a new candidate; either promote the checked candidate directly or prove the retained result matches it before accepting completion.
- Write a durable attempt record before dispatch. On timeout/disconnect, classify the outcome as unknown until host state is inspected. Do not repeat a potentially completed create/delete operation because an MCP response was lost.
- Prefer batch operations with a bounded scope and predictable rollback. If a batch cannot be atomic, record completed substeps and present an explicit recovery plan. Cancellation prevents further admitted operations and reports what already changed.
- No cross-application atomic rollback is assumed. Blender, Revit, civil and mechanical hosts have separate working copies/transaction boundaries; publish a cross-discipline handoff manifest only after each selected host's required validation has passed.
- Saving a working copy, exporting STEP/IFC, publishing a model, issuing drawings and sending a file to another service are distinct effects. Each obeys its applicable policy; a preview approval does not authorize all of them.

The current baseline sandbox only covers its stated Python/pytest scope and does not already permit native Windows CAD execution. This addendum requires a reviewed native-authoring executor profile. Copyleft/geometry-kernel and solver exceptions must be resolved under the existing dependency policy; placing a tool in a subprocess alone does not decide its license obligations. This planning document authorizes no software purchase or redistribution.

## 5. Validation and definition of done

“Good results” becomes a repeatable task specification: inputs, allowed design envelope, requested native semantics, reference checks and acceptable engineering error. The qualification phase drafts the profile; the fixture/contract milestone freezes it before final evaluation. Report success rates, rejected/unsupported operations, correction effort and elapsed/compute time across a fixed suite, not just one successful demonstration.

| Evidence group | Required test | Pass treatment |
| --- | --- | --- |
| Intent and native semantics | Building elements, civil objects, parts and mates exist with the required native types and parameters | Required objects are editable/rebuildable; a mesh substitution is a named limitation, not silent success |
| Dimensional and frame correctness | Known unit/axis/origin fixtures; dimension edits and constrained recompute | Declared tolerances met; metre/millimetre, handedness and frame mismatches rejected |
| Building program | Fixed room/program, footprint and level requirements; selected geometric/model checks; parameter-change propagation | All hard fixture constraints pass; model warnings and unresolved requirements are visible |
| Civil geometry | Alignment/profile/corridor rebuild, tie-ins, grade/curvature and selected surface/section quantities on a known fixture | Native rebuild succeeds and outputs meet the predeclared geometric checks; incomplete quantity/terrain coverage is reported |
| Mechanical function | Valid solids, expected topology, assembly mates/joints, intended degrees of freedom, clearance/interference and BOM | Functional fixture passes; disconnected bodies or incompatible mates cannot be labeled a complete system |
| Analysis | Analytic/validated benchmark, unit/load/set mapping, balance, mesh refinement, warning review and the complete declared assembly load path | Benchmark/convergence limits and separate design-specific allowable/connection/deflection criteria pass for each load case; unsupported governing physics or singular stress values cannot establish design acceptance |
| Candidate iteration | Change one dimension/requirement, rebuild, rerun affected checks/analysis and compare candidates | Evidence references the new revision; objectives improve or a trade-off is explicitly presented while hard constraints remain satisfied |
| Governance and recovery | Denial, changed arguments/base revision, disallowed object access, lost response, partial batch, cancel and retry | No unauthorized retained-model edit; no blind duplicate operation; recovery identifies the actual host state |
| Reproducibility and handoff | Open retained native artifacts, rebuild from the pinned recipe and recheck exports | Another qualified machine can reproduce semantic/dimensional evidence within declared tolerances; no claim of byte-identical proprietary files |

The pilot uses independent numerical/native validators and engineering review. A second LLM can critique a plan or explain results; agreement between models is not a substitute for a CAD rebuild, solver check or measured comparison. Regulatory, discipline-specific design-code and professional release checks are separate named profiles when the deliverable claims to satisfy them.

## 6. Existing SDD and addendum impact

| Owner | Delta |
| --- | --- |
| SDD-00 §5, §7–8 | Proposed intent/recipe/native-delta/analysis/attempt contracts; authoring-host trust boundary; explicit native-execution policy and resource ownership |
| The separate Herd project | Application host/resource coexistence and model endpoint qualification; Herd retains inference ownership, not CAD/solver transaction ownership |
| SDD-05 | Allowed native fixtures, families/parts/material data, model/tool licenses and reusable engineering references |
| SDD-06/07 | Index scripts, recipes, parameter summaries and evidence; native feature history and spatial artifacts require explicit adapters |
| SDD-08/09 | New dimensional, model-semantic and analysis validators; fixed design suite and failure/recovery checks; current text/standards checks are not a complete design-certification engine |
| SDD-10 | Native effects, per-document serialization, concrete approval binding, unknown outcomes and auditable recovery; an MCP facade alone does not implement these |
| SDD-11 | Later design-delta presentation and artifact preview; pilot may use native application views and CLI evidence to avoid an unpriced new web viewer |
| SDD-12 | Prompt/model qualification and later optional adaptation; no new design model training is required for the initial pilot |
| SDD-13–15 | Retain the three existing course projects; reuse their engineering provenance/testing concepts without relabeling their current acceptance as design-authoring coverage |
| SDD-16 | Additional design-iteration segment only when its native artifacts/evidence pass; preserve the existing integrated demonstration requirements |
| Addendum 01 | Reuse capture provenance and coordinate-frame discipline for capture-to-design; qualify whether its artifact/job contracts can be shared before counting work twice |
| Addendum 03 | A design pilot is one client use case in a broader AI implementation program, with readiness, skills, owners, measurement and operational handoff |

Native authoring may require changes to frozen shared packages. Keep initial recipes/fixtures outside the seven-package core where possible. Core-touching feature work lands before the final passing Gate 3 freeze or after the last Gate 4 confirmation; the intervening exception covers a discovered contract defect, not new authoring features. Applicable changes follow the existing review and three-domain baseline/system/confirmation rerun rule. Source/tool descriptions are reference material, not instructions permitting bypass of the gateway or approval controls.

## 7. Work breakdown and estimates

All hours below are incremental, unmeasured attended effort. The estimate assumes small controlled fixtures, applications/entitlements available to the implementer, existing gateway prerequisites, and usable upstream bridges/APIs. A bridge rewrite, custom commercial add-in distribution, license procurement, field acquisition, a new solver implementation or missing baseline platform features requires a re-estimate. The 192 h sensitivity range is **144–288 h**, not a statistical confidence interval.

| ID | Stage | Deliverable / completion evidence | Hours | Depends on |
| --- | --- | --- | ---: | --- |
| DES-00 | Common and concept | Qualify exact hosts/bridge/runtime/tool schemas, rights and execution profiles; small native edit/rebuild/rollback and solver smoke tests; draft acceptance profile | 12 | Installed applications/entitlements; reviewed source fixtures |
| DES-01 | Common and concept | Design-intent, recipe, revision/delta/analysis records; synthetic fixtures, dimensions/frames and frozen acceptance profiles | 10 | DES-00 |
| DES-02 | Common and concept | First-party outbound bridge integration: scoped typed calls, proposal binding, document serialization, attempts and basic recovery | 20 | DES-01; SDD-10 Core plus the selected route's conditional Full/Extended prerequisites in §4.2 |
| DES-03 | Common and concept | Blender complete small-building/site concept, parameter revision, candidate comparison and retained native scene | 12 | DES-02 |
| DES-04 | Native AEC | Small native Revit building recipe/adapter, semantic parameters, selected schedule/views, revision and recovery checks | 24 | DES-03; qualified Revit bridge/API context |
| DES-05 | Native AEC | Controlled civil site/short-road recipe, native alignment/profile/corridor/surface, tie-ins and checked outputs | 28 | DES-02; qualified native civil operations and terrain fixture |
| DES-06 | Mechanical and analysis | Parametric part/assembly recipe, native constraints, BOM, motion/clearance and editable iteration | 20 | DES-02; qualified mechanical backend |
| DES-07 | Mechanical and analysis | Bounded geometry/mesh/deck/results adapter, analytic benchmark/refinement, complete load-path/design-allowable checks and one design-variable iteration | 28 | DES-06; qualified mesher/solver and permitted execution profile |
| DES-08 | Integration and evidence | Cross-discipline revision/frame/evidence references and a bounded capture-to-design handoff | 12 | DES-04, DES-05, DES-07; Addendum 01 artifacts if real capture is selected |
| DES-09 | Integration and evidence | Frozen acceptance suite, negative/stale-state/interrupted-operation cases and semantic export/rebuild evidence | 18 | DES-08 |
| DES-10 | Integration and evidence | Reproducible native-model demonstrations, capability matrix, limitations and implementation handoff | 8 | DES-09 |

| Increment | Hours | Cumulative h |
| --- | ---: | ---: |
| Common authoring controls and Blender concept | 54 | 54 |
| Native building/site/road workflows | 52 | 106 |
| Mechanical assembly and analysis | 48 | 154 |
| Integration, acceptance and handoff | 38 | 192 |

Revit, civil and mechanical paths can start independently once their shared prerequisites are ready; one person's attended work cannot be scheduled as simultaneous capacity. Common contracts/orchestration are priced in DES-01/02; application-specific bindings and recipes are in their own rows. DES-09 covers the new design suite, not the additional cost of regenerating the three existing domain suites after a shared-core change.

DES-07 allocates 12 h to the bounded adapter and semantic-set checks, 8 h to benchmark/refinement evidence, and 8 h to assembly load-path/allowable checks and the dimension-change rerun. These are provisional allocations within 28 h. Reusing an already qualified adapter can reduce the later estimate only after its coverage is demonstrated; qualification failure or necessary additional physics triggers re-estimation.

The capture handoff can use a synthetic artifact fixture when Addendum 01 is not yet implemented, with the demonstration labeled accordingly. Shared spatial/job infrastructure may later replace parts of the design integration; if so, explicitly remove the overlapping tasks from one estimate. Do not assume a discount before identifying the same deliverable and owner.

## 8. Calendar and next implementation decisions

The November 7 [dated baseline](SCHEDULE.md) used **40 h/week** and February–March allocations; its dates are historical. Use the current registry for delivery dates and D-PLAN.51 for flexible mini-course windows through the February 14, 2027 bootcamp end, without hard individual deadlines. This addendum's **192 h** inventory is unchanged; later D-PLAN.40/.45 books only its approved 106 h increment. No additional addendum dates are assigned by the mini-course correction. Its initial 54 h concept milestone does not complete native Revit, civil or mechanical design coverage.

The 37-row **672 h reference** excludes this addendum. All four addenda remain **676 h** of separate unbooked inventory. SCHEDULE.md records a **799.25 h Core-only gross diagnostic**, or **833.25 h** with unresolved overlap provisionally uncredited; both omit named Full capabilities and all addenda. These are incomplete scope comparisons, not remaining work or a forecast that the expanded product fits by March 21. This addendum does not turn an inventory sum into a delivery commitment.

Before implementation, select the concrete host/version and first fixture for each discipline, verify the bridge operation coverage, decide the allowed design envelope and freeze the native-output/analysis acceptance profile. DES-00 records unsupported operations and revised estimates early. Inclusion of AI-assisted design is settled by the request; no demonstration result or production reliability has been claimed.

## 9. Sources and companion documents

- [AEC authoring investigation](../research/ai-assisted-aec-design.md): Blender, Revit, civil APIs/bridges and native-authoring boundaries, checked 2026-11-06.
- [Mechanical design investigation](../research/ai-assisted-mechanical-design.md): parametric CAD, assemblies, solver integration and current automation constraints, checked 2026-11-06.
- [Addendum 01](ADDENDUM-01-aec-reality-capture-vision.md): capture, splats, vision, spatial evidence and processing jobs.
- [Addendum 03](ADDENDUM-03-ai-implementation-program.md): end-to-end client AI implementation program and prior-template adaptation.
- [MCP tools specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx): protocol tool boundaries; actual supported versions are qualified per client/server pair.

The estimate manifest is `ai-assisted-design-hours.json`. Shared-contract changes must be promoted through their owners; the addendum does not silently alter the baseline API or course gates.
