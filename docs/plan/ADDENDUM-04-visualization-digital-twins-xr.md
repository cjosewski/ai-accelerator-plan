# Addendum 04 — AI visualization, digital twins and XR

| Field | Treatment |
| --- | --- |
| Status | Inclusion requested; workstream organization, implementation choices, estimates and dates proposed |
| Date | 2026-11-06 |
| Tracking | GitHub Project 3, driven and monitored by the project tracker; implementation remains unbooked |
| Purpose | Add specialist visual production, immersive experiences and data-connected asset experiences across the engineering lifecycle |
| Placement | A dedicated workstream alongside design and reality capture, with explicit handoffs to construction, training and operations |
| Relationship | Consumes Addenda 01/02 artifacts and is a selectable departmental workstream in Addendum 03; complements the 17 baseline SDDs |
| Estimate | 168 h for one operator-run visual/desktop/PCVR/synthetic-twin demonstrator; prerequisite platform work and live client delivery remain separate |
| Calendar | Unbooked; the November 7 February–March calendar is historical. Use the current registry and D-PLAN.51: mini-course learning windows extend through the February 14, 2027 bootcamp end without hard individual deadlines. Continued capstone support is unchanged |

## 1. Where this belongs

Treat **Visualization, Digital Twins and XR** as a dedicated product workstream spanning concept, design development, stakeholder review, construction/commissioning and asset operation. Design is a major producer and consumer of its work. The workstream also serves communication, training, maintenance and operational decisions after a design team has finished its assignment.

This structure accommodates a visualization specialist or department without requiring every firm to create one. In a small firm, a designer or external partner can fill the visualization role. As the firm grows, a studio lead can own production standards, visual quality, asset libraries, rendering and delivery. Digital-delivery/BIM specialists manage model exchange and identity. The owner/operator remains accountable for operational twin data and service use; the visualization studio does not acquire that authority merely by building its interface. These are proposed responsibilities, not a claim that every firm uses the same organization chart.

| Capability | Primary outcome | Accountable role and supporting roles |
| --- | --- | --- |
| AI visualization | Images, animation, visual alternatives, explainers and interactive presentation assets | Visualization lead; designer reviews design fidelity; communications/project owner approves audience and release |
| XR review and training | Immersive inspection, spatial review, assembly/maintenance rehearsal and guided experiences | XR/experience lead; workflow SME accepts the task; IT/device owner supports deployment and access |
| Digital twin | An identified asset model connected to versioned state and relationships for a declared decision | Asset/service owner; data/integration owner maintains state; visualization/XR leads supply the experience; engineer owns engineering interpretation |

AI is a capability within each workflow. A realtime viewer or headset application does not become AI-enabled just by displaying a model, and an interactive model does not by itself establish an operational digital twin. Acceptance records identify the actual AI contribution and the state/data connection demonstrated.

There are concrete industry precedents for a specialist delivery function: Gensler's DXD content-production offering includes architectural visualization, realtime/generative content and AR/VR. This supports the organizational option without implying that every firm has the same maturity or structure. [Gensler DXD content production](https://dxd.gensler.com/offerings/content-production).

## 2. Lifecycle placement and handoffs

```mermaid
flowchart LR
  C["Reality capture: Addendum 01"] --> P["Qualified asset and identity handoff"]
  D["Native design: Addendum 02"] --> P
  P --> V["Visualization production"]
  P --> X["Desktop and XR experiences"]
  P --> T["Twin asset and relationship model"]
  E["Approved state sources"] --> T
  T --> X
  V --> R["Stakeholder decisions and review issues"]
  X --> R
  R --> D
  T --> O["Operator decisions and maintenance workflows"]
```

| Lifecycle | Workstream contribution | Handoff / acceptance owner |
| --- | --- | --- |
| Brief and concept | AI-assisted storyboards, massing alternatives, material/lighting exploration and communication intent | Designer identifies which features are exploratory; visualization lead records assumptions and audience |
| Design development | Model federation, presentation assembly, visual option comparison and immersive design reviews | Design/BIM owner supplies a named revision and element map; reviewer returns issues against that revision |
| Construction and commissioning | Sequence visualization, installation/assembly rehearsal and comparison with capture/progress evidence | Construction/commissioning owner supplies approved sequence and status; visual appearance does not establish installed condition |
| Operations and maintenance | Asset navigation, state overlays, grounded questions and anomaly summaries; XR task guidance where appropriate | Asset/data owner supplies authoritative identifiers, timestamp/quality rules and approved procedures; service owner accepts operation |
| Mechanical/product engineering | Exploded views, mechanism explanation, assembly and maintenance training, system-state visualization | Mechanical designer supplies validated configuration/analysis; trainer or operator accepts the experience |

A review issue is a request for the design owner to evaluate. It cannot silently modify the authoritative BIM/CAD model. Operational observations likewise do not automatically become approved design changes or equipment commands.

## 3. AI use cases and bounded pilot

### 3.1 Visualization production

Support assisted scene organization, material suggestions, lighting/camera alternatives, storyboard/narration drafts and selected image enhancement. Keep source geometry and the authored presentation layers separate. Use an owned or permitted model and approved assets; generation of a decorative texture or entourage asset must not change a load-bearing feature, opening, roadway width or equipment clearance without becoming an explicit design change.

The pilot produces a small coherent presentation of one synthetic building and its selected equipment: a baseline scene, two reviewed visual alternatives, a short walkthrough and an annotated comparison. Include one measurable AI-assisted task with a manual baseline and recorded review/correction time. Generated imagery is labeled by its role—concept, presentation or evidence—and keeps its source model/camera/version record. Image-to-image changes that invent windows, delete objects or alter dimensions fail the design-fidelity check when presented as the current design.

### 3.2 Interactive and XR experience

Reuse the qualified scene for one desktop review mode and one PC-connected VR device/runtime profile. Include navigation, element selection, an issue/annotation workflow and one short equipment inspection or assembly-review task. AI assistance summarizes the selected element's permitted documentation and proposes a review note; the user sees the sources and confirms any retained note. A scripted narration without model assistance is identified as a non-AI feature.

VTX-02 owns one bounded selected-entity evidence-to-model-to-cited-note adapter using supplied permitted text fixtures and a qualified existing inference endpoint. No new general chat UI, document-ingestion service or vector index is assumed. VTX-04 reuses this model/evidence boundary for its deterministic state-query results. Model-service setup or broader retrieval/interaction requirements trigger a separate estimate.

Provide a usable desktop alternative, legible controls, seated/standing choices where supported, teleport or another qualified locomotion option, recenter/reset and a clear exit. Test scale and interaction on the actual headset; desktop rendering is not headset acceptance. AR/MR alignment to a physical asset, persistent spatial anchors, hands/eye tracking, multi-user sessions and standalone-device optimization are later profiles with separate qualification and estimates. The broader workstream includes them; this first pilot does not claim their completion.

### 3.3 Digital-twin demonstrator

Use the same synthetic building/equipment identifiers with a small asset/relationship model and a bounded replay of synthetic state events. An equipment value carries its unit, event time, ingestion time, quality and source. The display shows the active model revision, selected replay time and freshness; unavailable or stale data is visibly unknown rather than healthy.

Demonstrate grounded questions such as “Which modeled unit exceeded this fixture's threshold during the selected interval?” A deterministic query computes the answer; the LLM explains the returned permitted evidence and cites entity, interval and event references. Compare an AI summary with the underlying rule/query baseline. Test unsupported questions and evidence conflicts. An LLM-generated explanation is not an independently validated prediction or engineering diagnosis.

This is a **synthetic state-replay twin demonstrator**, not a live operational twin of a real building. A real deployment needs verified physical-to-digital identity, approved live/historical connectors, time synchronization, source semantics, commissioned data quality, service objectives and an asset owner. Live BMS/IoT/enterprise connectors, forecasting model development, calibrated simulation and equipment control require separate scope. The initial demonstrator is read-only toward every represented asset: it cannot actuate equipment or claim closed-loop optimization.

## 4. Asset, state and execution architecture

### 4.1 Exchange and identity

Qualify one authoring/export/engine path rather than assuming a universal scene format preserves BIM/CAD meaning. Candidate exchange formats include OpenUSD for composed scenes, glTF for a delivery asset and a selected native engine import. The chosen profile records what it preserves and loses: element IDs, hierarchy, instances, units, axes, origin, materials, animation, properties and design parameters. Visual similarity alone is insufficient. Keep native design files and analysis records as their authoritative sources.

Use a manifest mapping source document/revision and stable element identifiers to scene objects and twin entities. Re-export tests must detect deleted, merged or remapped objects; do not match identity by display name or world position alone. Fix local/geospatial transforms, scale, handedness and large-coordinate handling before testing. A splat can supply visual context, with its measurement limits preserved; add explicit selectable proxy geometry and a verified mapping when the experience needs semantic selection or collision. That proxy does not make the splat a measured solid model.

An OpenUSD namespace path is a scene address, not a durable source-element GUID. Renames and recomposition require reconciliation of the separate identity map. Unit/up-axis metadata does not replace the transforms required when composing assets with different conventions; test the actual composed scene against the known-dimension/frame fixture. The [investigation](../research/visualization-digital-twins-xr.md) records these format limitations and the current source documentation.

### 4.2 Proposed addendum-local records

| Record | Required fields and rule |
| --- | --- |
| `ExperienceAssetManifest` | Source and derived hashes, native revision, rights, entity/object map, units/frame transforms, geometry/LOD/material versions and declared export losses |
| `PresentationVariant` | Base asset, intent/audience, AI tool/model/prompt version, generated layers, camera state, review decisions and approved output hashes; do not overwrite the source design |
| `ExperienceProfile` | Engine/plugin/runtime/device versions, interaction modes, supported formats, performance/comfort/accessibility thresholds and content/access policy |
| `TwinStateObservation` | Entity and source IDs, value/unit, event and ingestion times, quality, ordering/deduplication key and simulation/live designation |
| `ReviewIssue` | Entity/source revision, view/pose, observation and evidence, author/reviewer, proposed change and disposition; export does not approve a design edit |
| `ExperienceEvidence` | Fixture/profile versions, AI/manual results, import/identity tests, device measurements, failed cases and known limitations |

These are local proposal records until their shared-contract owners adopt them. They do not silently extend SDD-00, Herd, Werd or the gateway APIs. Keep scenes, textures, binaries and state streams in suitable artifact/state storage; retrieval receives bounded metadata and permitted evidence references.

### 4.3 Execution and access boundaries

The first pilot uses **operator-run authoring, import, rendering and engine sessions**. AI can propose typed presentation changes and draft explanations/notes; native execution is performed through the qualified application workflow by the operator. Existing gateway approval applies only to supported, fully resolved local text/report writes. It does not supply a renderer, engine sandbox, telemetry connector or GPU queue.

Automated native execution is a later integration choice requiring the applicable Addendum 02 execution profile or Addendum 01 governed-job stage, a reviewed effect contract and the selected SDD-10 tier. A resource envelope is not approval for unspecified future writes. Preserve per-effect decisions, exact candidate/revision binding, durable attempt records, terminal host results and recovery before retry. Generated scripts, downloaded assets and model-provided instructions never gain execution rights merely because an engine can import them.

Use a local synthetic fixture for the pilot. Do not upload private models or operational data to a generative/cloud service as an assumed workflow. Qualify rights, redistribution, provider data handling and any external transfer when selecting tools. Public sharing, cloud streaming and collaboration links are distinct publication/access decisions. A production viewer needs entity/data permissions enforced before retrieval and at delivery, with revocation and cache behavior tested; a hidden UI element is not access control.

Reserve GPU and host resources explicitly when inference, rendering and XR compete. Record actual GPU memory, frame-time and processing measurements on the selected profile. Run preprocessing separately when concurrent inference would violate the headset budget. Avoid recording gaze, room scans, voices or identifiable session traces unless the workflow requires and governs them.

### 4.4 State and failure behavior

Keep the entity model and latest/replayed state distinct. Validate units and event schemas; retain enough provenance to reproduce the displayed result. Handle duplicate, late, out-of-order, missing, invalid and unknown-entity events deterministically. Reconnect cannot reset an old observation's event time to “now.” Model changes invalidate affected mappings and explanations until reconciled. The replay clock and any live clock are explicit modes with no ambiguous mixture.

Display stale/unknown/unsupported states and stop a dependent claim when the required evidence is absent. The assistant must cite the requested time interval, not silently answer a historical question from the latest state. Device disconnect, missing texture/plugin, failed import or blocked evidence access produces a visible limitation and a usable fallback where possible. A review-session failure must not corrupt the original model or discard already confirmed issue records.

## 5. Acceptance evidence

Freeze the one-asset/device/task profile before evaluation, including measurable dimensions, fidelity requirements, quality thresholds, scene complexity, frame-time target, permitted tasks and twin freshness rules. Select thresholds during qualification; do not invent universal frame rates, positional accuracy or prediction quality. All reported performance names the actual hardware/runtime and scene configuration.

| Area | Required evidence |
| --- | --- |
| AI contribution | Repeat a fixed task set against a manual/rule baseline; report accepted outputs, correction effort, failures, end-to-end time and inference/production cost |
| Asset fidelity | Known dimensions/frame fixtures, source/entity-map coverage, missing/deleted object tests, re-export consistency and explicit material/LOD losses |
| Visual production | Designer reviews critical geometry and configuration; visualization reviewer checks declared visual targets; retain AI provenance and concept/evidence labels |
| XR | Actual device test of scale, selection and workflow completion; frame-time/memory under representative load; locomotion, accessibility fallback, tracking loss/recenter/disconnect and exit checks |
| Twin state | Known event fixtures for ordering, duplicates, stale/missing/invalid values and entity changes; verify displayed values/units/time and simulation labels |
| Grounded AI | Source and interval-correct answers from deterministic queries, unsupported/conflicting-evidence behavior and denial of unavailable evidence |
| Release and recovery | Rebuild the versioned package, open on the qualified target, preserve confirmed review notes, demonstrate fallback/recovery and record release limitations |

Production acceptance additionally requires the client's access, source-data, operational recovery and service evidence under Addendum 03's gates. A polished demonstration or a passed tabletop does not establish those results.

## 6. Ownership and overlap with the existing plan

| Owner | New responsibility / retained boundary |
| --- | --- |
| Addendum 01 | Owns capture, reconstruction, splat creation, CV and its existing evidence viewer. This addendum consumes those outputs; it does not charge reconstruction again |
| Addendum 02 | Owns authoritative native design, analysis and design iteration. Its concept recipe remains; this addendum owns downstream presentation packaging and immersive review |
| Addendum 03 | Owns firm readiness, selection, departmental roles, training, rollout and operations; specialist production is an additional client workstream |
| SDD-00/05 | Own proposed shared-contract review, rights and provenance; no automatic native-tool or license-policy exception |
| The separate Herd project | Continues to own inference/deployment resources; no new renderer or twin data service is implied |
| SDD-06–09 | Consume metadata and support evaluation; media/scene conversion, state semantics and headset evidence need their own qualified profiles |
| SDD-10 | Owns supported approval/audit effects; production native automation, state integrations and publication require explicit integration |
| SDD-11 | May later link an experience or evidence package; an embedded 3D/XR client, cloud streaming or operational dashboard is not already delivered by Werd |
| SDD-12–16 | Existing training/domain/capstone requirements remain; a passing extra experience can contribute a separate demo segment, not replace a required domain |

Reuse a previously qualified asset/importer/viewer when it meets the profile. Before consolidating estimates, identify the same deliverable, assign one owner and remove its hours from the other line. Do not count a vague “shared visualization pipeline” as a saving. The planned experience extends beyond Addendum 01's single-format evidence browser and Addendum 02's concept scene.

Core-touching feature work must land before final passing Gate 3 freeze or after the last Gate 4 confirmation. The intervening exception covers a discovered contract defect. Applicable core changes require replacement baseline, system and confirmation evidence for all three domains, with rerun effort separately estimated.

## 7. Implementation sequence and estimate

All hours are incremental, unmeasured attended effort. The **168 h** estimate assumes one usable permitted synthetic building with a small equipment-entity set, one qualified existing engine/import profile, one desktop host and a PCVR headset, one local operator, a qualified permitted inference/model endpoint for VTX-01/02/04, and the delivered gateway's existing text-write path. Gateway writes alone do not supply model inference. It includes the asset-to-scene mapping and local state-replay adapter, rather than assuming those exist. It does not include building the source BIM model, new native automation, new platform authentication, live connectors or an inference/GPU job service. Qualification failure triggers re-estimation. A **126–252 h** sensitivity range is an estimate scenario, not a statistical confidence interval.

| ID | Stage | Deliverable / completion evidence | Hours | Depends on |
| --- | --- | --- | ---: | --- |
| VTX-00 | Foundation | Host/engine/device/model-endpoint qualification, source rights, asset/entity/frame/export manifest, known-dimension tests and frozen acceptance profile | 20 | Usable permitted source fixture; existing engine, inference endpoint and PCVR device access |
| VTX-01 | Visualization | Reviewed AI scene/storyboard proposals, presentation variants, stills and short walkthrough; fidelity, provenance, manual comparison and reproducible render package | 24 | VTX-00 |
| VTX-02 | Interactive and XR | Desktop navigation/selection/layers, metadata and bounded selected-entity text-to-cited-AI-note adapter; revision-linked annotations, missing-map and source-update tests | 20 | VTX-01; permitted text fixtures and qualified inference endpoint |
| VTX-03 | Interactive and XR | One-headset PCVR review task, qualified interaction/locomotion, scale/accessibility fallback and measured device performance/failure checks | 28 | VTX-02 |
| VTX-04 | Twin replay | Local entity/state/replay adapter, fixed synthetic equipment signals, deterministic evidence queries and grounded AI summaries; temporal/unit/quality/unknown-state tests | 40 | VTX-02; permitted synthetic state fixtures |
| VTX-05 | Integration and handoff | Existing-gateway local report/proposal integration with artifact hashes, concrete approvals and denial/tamper/stale-proposal tests | 16 | VTX-01, VTX-03, VTX-04; delivered gateway text-write capability |
| VTX-06 | Integration and handoff | Integrated acceptance, fresh-session rebuild/replay, scoped recovery, asset refresh, recorded limitations and owner/support handoff | 20 | VTX-05 |

| Increment | Hours |
| --- | ---: |
| Qualification and common asset intake | 20 |
| Visualization production | 24 |
| Desktop and PCVR experience | 48 |
| Read-only synthetic twin replay | 40 |
| Integration and final handoff | 36 |
| **Total** | **168** |

The initial visualization slice is 44 h; adding desktop review reaches 64 h. PCVR and twin work can branch after desktop readiness; their hours remain separate attended effort even when specialists work concurrently. The full 168 h includes integrated acceptance; an earlier slice claims only its own demonstrated coverage. VTX-04 provisionally allocates 16 h to entity/state/replay and temporal failure handling, 12 h to grounded AI/query integration, and 12 h to fixtures and independent evaluation. Additional predictors, state sources or asset classes are outside that bounded allocation.

Within VTX-02's 20 h, provisionally allow 10 h for scene interaction/metadata, 6 h for the bounded cited-note adapter and 4 h for revision/failure checks. These allocations depend on the qualified existing endpoint and supplied evidence fixtures; they do not fund a new serving stack or general assistant application.

The [estimate manifest](visualization-twins-xr-hours.json) reports these seven milestones independently of Addenda 01–03 and the adopted **37-row, 672 h reference**. This adds 168 h to the other addenda's 508 h: **676 h** of separate, unbooked scope. The [current schedule](SCHEDULE.md) keeps this inventory outside the **900.75/934.75 h Core-only gross diagnostics**, which also omit named Full capabilities. No combined inventory sum is presented as a complete budget or remaining-work forecast; conditional upstream tiers and regression reruns still need their own allocation.

Dates depend on qualified inputs, available specialist/device access and remaining capacity; no delivery by March 4 or March 21 follows from inclusion. The adopted 40 h/week reference leaves only 18 h of gross margin before holidays or rework; course time sits outside the 40 h. Broader AR/MR, live twin integrations, multi-user review, hosted distribution and production support receive a separate profile and estimate before commitment. The course gates, three required domain projects and supported-capstone rules remain intact.

## 8. Decisions and sources

First select the intended audience and decision, accountable visualization/XR/data owners, one source asset and engine/export path, actual device/runtime, and the initial AI task. Qualify fidelity, rights, performance and the required source information before committing the production estimate. Choose whether the next stage is an immersive review or a data-connected experience according to its own value and readiness; neither is mandatory for every visualization job.

The [supporting investigation](../research/visualization-digital-twins-xr.md) records current primary sources and candidate capabilities. Tool selection, integrations and professional/operational claims require implementation evidence. This addendum records scope and a proposed delivery approach, not installed software, a passed XR test or a commissioned operational twin.
