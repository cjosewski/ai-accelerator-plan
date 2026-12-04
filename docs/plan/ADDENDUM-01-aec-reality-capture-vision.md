# Addendum 01 — AEC reality capture, Gaussian splatting and computer vision

| Field | Treatment |
| --- | --- |
| Status | Included in project scope at Chad's request. Implementation design, tool choices, estimates and delivery slot below are proposed |
| Date | 2026-11-05 |
| Tracking | GitHub Project 3, driven and monitored by the project tracker; implementation remains unbooked |
| Purpose | Close the investigation/design gap between engineering code agents and the imagery, geometry and visual evidence used in AEC |
| Applies to | AEC, with GIS georeferencing and M&S visualization/asset reuse; complements the existing PR Review Bot |
| Calendar | The November 7 February–March calendar is historical; use the current registry and [SCHEDULE.md](SCHEDULE.md). D-PLAN.51 records flexible mini-course windows through the February 14, 2027 bootcamp end, without hard individual deadlines. This addendum has no booked delivery dates; capstone work continues past the target if needed |
| Estimate | 88 h bounded pilot; another 68 h for governed processing jobs; another 64 h for selected domain/viewer extensions. Incremental, separately tracked, not already in the workbook or SDD totals |

## 1. Why this belongs in the plan

The AEC scope now explicitly includes **photogrammetry, Gaussian splatting and computer vision**. Engineering-firm workflows involve interpreting site photographs, scans and reconstructed scenes alongside drawings, BIM, GIS and code. A governed AEC assistant should help inspect the processing pipeline, locate its evidence and prepare reviewable findings, not stop at reviewing design-automation source code.

Photogrammetry creates geometry from overlapping images; Gaussian splatting creates an appearance representation useful for visual review; computer vision extracts observations such as masks, candidate objects and visible changes. These capabilities can share imagery and camera poses, but their outputs establish different things. A convincing rendering is not, by itself, evidence of geometric accuracy, element identity, installed quantity or structural condition. This distinction is a design rule for the project, rather than a claim that splats can never be used in a measured workflow. [Autodesk reality-capture process](https://help.autodesk.com/cloudhelp/ENU/Reality-Capture/files/Getting_Started/about_reality_capture.html), [Esri Gaussian-splat workflow](https://doc.arcgis.com/en/3d/workflows/content/create-gaussian-splat-from-reality-capture.htm).

This is an extension of the shared core and thin-adapter strategy. It does not replace the GIS Repo Q&A, AEC PR Review Bot or M&S Test Generator, change their course assessment mapping, or adopt an M&S cut. It makes the missing capabilities visible in the investigation, technical plan, estimates and eventual capstone story.

## 2. AEC workflows and delivery boundaries

| Workflow | Inputs | Result and useful agent action | Delivery stage |
| --- | --- | --- | --- |
| Existing-condition capture and pipeline QA | Overlapping photographs, calibration, controls/checkpoints and processing configuration | Reconstructed cameras and surface; explain rejected images, missing coverage, configuration changes and measured errors | Pilot |
| Visual site/facility walkthrough | Same eligible imagery and camera poses | Gaussian-splat model plus a recorded/local walkthrough; compare representations and cite source views | Pilot |
| Image-based element review | Images, explicit prompts/class definitions and human labels | Prompt-assisted masks, candidate opening/element observations and supporting source images; reviewer confirms meaning | Pilot |
| Small scan-versus-BIM comparison | Validated metric geometry, known transform and a pinned IFC fixture | Bounded deviation/visibility report tied to IFC GlobalIds; distinguish missing evidence from a missing element | Pilot fixture; real-site breadth later |
| Construction progress across visits | Multiple dated captures, BIM revisions and visibility evidence | Candidate state changes, review queue and traceable evidence; observations do not automatically become completed quantities | Extension |
| Surface-defect triage | Close-range images and an appropriate labeled dataset | Candidate crack/spall-like regions for inspection; image evidence and uncertainty accompany each result | Extension; task-specific validation required |
| Site mapping and GIS context | Controlled aerial capture, CRS/vertical reference and checkpoints | Ortho/terrain products, mapped observations and GIS-to-BIM alignment | Extension; optional ODM path |
| Design/construction issue handoff | Accepted observations and artifact provenance | Human-approved report or issue attachment; later, an approved BCF/forge integration | Pilot report; external integrations separately scoped |

LiDAR is a complementary input, not a requirement to purchase capture hardware. Imported point clouds can serve as independent reference geometry when their own provenance and accuracy are known. The first pilot does not include autonomous drone operation, a new foundation model, complete scan-to-BIM authoring, automatic engineering sign-off or fleet-scale production deployment.

## 3. First vertical slice

**Proposed pilot:** one small facade, room or construction-like test scene, using owned/permitted images, plus a synthetic IFC fixture with known dimensions and element IDs. Prefer an already available capture with known scale; creating a survey-quality dataset or traveling to a site is outside the estimate. If no physical capture qualifies, use a synthetic scene for contract/evaluation development and label the real-capture validation unfinished.

Keep two evidence tracks explicit: real capture establishes reconstruction/rendering behavior; a synthetic scene rendered from its matching IFC establishes known-transform and element-matching behavior. Only a real capture with its corresponding BIM and independently checked scale/alignment supports a real as-built deviation claim. An unrelated IFC fixture cannot validate that claim.

The pilot produces:

1. A screened capture manifest, hashes, camera/calibration records and a fixed train/development/evaluation split.
2. A reproducible photogrammetry run and a geometry-quality report. Unscaled reconstruction remains explicitly unscaled until checked controls establish metric scale.
3. A splat built from the eligible training views, with held-out rendering comparisons and a local demonstration.
4. Prompt-assisted image masks and a small, labeled element/visibility comparison against the IFC fixture.
5. An evidence bundle connecting each finding to image IDs, image regions, artifact hashes, coordinate-frame IDs, tool configuration and IFC revision/GlobalId where applicable.
6. A small JSON/Markdown report proposed for publication through the existing approval boundary. The source images and large spatial artifacts remain outside the LLM context and audit payloads.

**Execution boundary:** the 88 h pilot uses operator-run, pinned local tools. Processing history is reproducible provenance, not a claim that the gateway approved or audited every GPU operation. The governed action is a local JSON/Markdown report write through the existing `fs.apply_patch` approval boundary, in its permitted workspace. That approval does not authorize GPU processing, source-image upload, binary publication or BIM modification. If the report integration is not complete, demonstrate the operator report as a partial result; do not label it a governed pipeline. Durable gateway-controlled reconstruction jobs are a separate 68 h stage.

The pilot verifier checks the immutable artifact bytes against the manifest before proposing a report; the existing gateway binds approval to the proposed report write. It does not acquire a new bulk-artifact validation service by accepting a report. Keep artifact references content-addressed, reverify them when evidence is read, and mark the report invalid if the referenced bytes cannot be verified. Report fixtures must distinguish an altered report proposal from tampered external artifact bytes.

The existing AEC bot can review the pipeline's Python/configuration/manifest changes and cite bounded textual summaries. Binary image/point-cloud ingestion, image embeddings and a 3D viewer are not capabilities already supplied by the code chunker or text retrieval API.

## 4. Processing architecture

```mermaid
flowchart LR
  C["Permitted captures and reference BIM"] --> M["Screened manifests and coordinate frames"]
  M --> P["Photogrammetry worker"]
  M --> V["Vision worker"]
  P --> S["Gaussian splat worker"]
  P --> G["Geometry and BIM comparison"]
  V --> G
  S --> A["Immutable artifact bundle"]
  G --> A
  A --> E["Independent evaluation and evidence report"]
  E --> R["Human review and approved report publication"]
```

In the pilot these are reproducible command stages operated locally. In the later governed-job stage, approved job specifications feed a bounded worker executor; status/results return as small records referencing immutable artifacts. The gateway owns authorization, not the photogrammetry implementation. A plugin does not receive permission to spawn arbitrary processes or make network calls.

### 4.1 Proposed tool choices

| Role | Proposed starting point | Boundary / qualification |
| --- | --- | --- |
| Cameras and reconstruction | COLMAP for the small capture | Pin a working build and validate camera conventions, reconstruction/export path and GPU compatibility on the target machine |
| Aerial/site products | OpenDroneMap, later and only when the use case needs it | Separate memory/runtime qualification; do not infer that all stages accelerate on the available GPU |
| Gaussian splatting | A pinned gsplat-backed Nerfstudio/Splatfacto workflow | Exporter/viewer compatibility and rendering quality tested together; no universal splat-PLY schema assumed |
| Geometry comparison | Open3D | Explicit alignment/registration and distance tests; registration fitness is not survey accuracy |
| BIM geometry and identity | A separate IfcOpenShell geometry worker | Preserve IFC units, placements, revision and GlobalIds; current chunker metadata extraction is not geometry extraction |
| Computer vision | SAM 2 as an optional prompt-assisted segmentation candidate | Masks require prompts/labels and review; it is not an AEC defect classifier or automatic BIM identifier |
| Reports and existing agent tools | Current gateway, text retrieval and AEC project surfaces | Read small provenance summaries and publish approved sidecars; no implicit multimodal endpoint or image embedding support |

These are proposed tool families, not new pinned dependency commitments. The first executable spike checks repository license, checkpoint license, dataset terms and redistribution separately; a permissive Python package does not license all model weights or datasets. The existing SDD-05 restrictions and source licensing rules still apply. Investigation detail and primary-source links: [reality capture](../research/aec-reality-capture.md), [computer vision and BIM](../research/aec-computer-vision.md).

### 4.2 Artifact formats and coordinate discipline

- Keep original images and calibration/pose outputs. Preserve source hashes even when derivative images are resized or redacted; record the transformation and parent IDs.
- Accept a small, declared format profile first: JPEG/PNG capture images, pinned COLMAP model exports, a geometric PLY/mesh, one qualified splat export, IFC, masks, and JSON/Markdown reports. Geometric PLY and splat PLY have different semantics; identify the exporter, attribute layout and version. An extension alone cannot choose the decoder.
- LAS/LAZ, E57, GeoTIFF and external scene-streaming formats are later import/export adapters when a selected workflow needs them. Do not imply that every file is already supported by the chunker, viewer or worker.
- Define camera-to-world versus world-to-camera, axis order, handedness, linear/angular units, origin, scale and transform direction. Retain the raw reconstruction frame and the transform to local engineering, BIM and GIS frames. A local frame can be valid without an EPSG code; it must not be presented as georeferenced.
- Record horizontal and vertical references separately when relevant. Transform controls and independent check points are disjoint. A good fit to the controls used to align the scene is not an independent accuracy test.
- Report geometric errors only where there is observable coverage. Occlusion, texture failure, reflective surfaces and an absent observation produce `unknown`/`not_observed`, not proof that construction is missing or complete.

### 4.3 Proposed records, not existing shared contracts

The current SDDs have no generic spatial-artifact or durable reconstruction-job contract. The following are addendum-local sidecars in the pilot. Promoting them to shared contracts requires the governed-job design stage and the normal SDD-00 review.

| Record | Required information | Validation rule |
| --- | --- | --- |
| `CaptureManifest` | Scene/site and session IDs; capture time; image hashes; camera/calibration IDs; permission/license and classification; split assignment; controls versus checkpoints | Every input resolves to a screened source; no split overlap or silent missing files |
| `SpatialFrame` | Frame ID; units/axes/handedness; source/target transform; scale status; CRS and vertical reference or explicit absence; control and checkpoint provenance | Round-trip and known-transform tests; unverified scale blocks dimensional claims |
| `SpatialArtifact` | Artifact ID/hash; kind and format profile; tool/build/config hashes; input/parent IDs; byte count; frame ID; quality report; restricted local storage reference | Immutable content; no arbitrary path or URL supplied by a model; no splat-to-metric relabeling |
| `VisionObservation` | Source image/frame; region/mask reference; task/class ontology; model/checkpoint and prompt version; confidence or score meaning; visibility; reviewer state; optional IFC GlobalId plus BIM revision | Semantic claims require task evidence; a segmentation score alone does not establish object identity |
| `CaptureEvidence` | Observation/result IDs; permitted claims; reference measurement and uncertainty; evaluated region; metric values/thresholds; acceptance or abstention; reviewer | Every reported dimension/deviation cites the validated frame and comparison method |
| `ProcessingJob` — later | Principal/project; approved job/config/input hashes; worker profile; resource limits; state/attempt IDs; artifact outputs; audit correlation; failure/cancellation | One approved spec, bounded worker capabilities and immutable attempts; retries do not mutate earlier evidence |

Large numeric arrays and media remain in hashed artifacts. Small numeric values embedded in the canonical audit representation follow the existing SDD-00 §5.12 rules: decimal quantities are strings with explicit units; no floating-point JSON or lossy serialization is introduced into that audit format. `SpatialFrame` mathematics and GPU results are not required to be bit-identical across different drivers; equivalence is assessed with pinned inputs and declared tolerances.

### 4.4 Governed-job stage

The existing CPU/pytest sandbox is not a GPU reconstruction runner. The new executor must be designed and tested for pinned native binaries or container images, explicit GPU access, bounded persistent outputs and long-running work before a gateway tool may invoke it.

The proposal/approval binds the input hashes, tool and model identities, full resolved configuration, write root, resource/time limit and any permitted egress. Worker execution uses a fixed allowlisted command template, not model-authored shell text. Unknown inputs, altered configs, unqualified output profiles and unavailable resource reservations fail closed.

Proposed job states are `proposed`, `approved`, `queued`, `running`, `succeeded`, `failed`, `cancel_requested`, `cancelled` and `interrupted`. A persisted state transition and attempt ID accompany each change. Cancellation kills the process tree and releases resources only after termination is confirmed; partial outputs remain quarantined until explicit validation. Restart does not infer success from files being present. An unknown worker/process outcome stays interrupted and blocks duplicate execution or GPU reassignment until reconciled. Retrying uses a new attempt under the same immutable approved spec or requests new approval when that spec changes. Atomic publication makes accepted artifacts visible only after validation and hash verification.

Inputs are read-only, outputs stay under a dedicated job root, path traversal/symlinks and external file references are checked, and runtime networking is off unless explicitly allowed by policy. Remote model downloads are setup-time activity. A read request must still enforce project and data-label access when serving a thumbnail, mask, log or point cloud. Retention deletes derived artifacts only through the recorded lifecycle; evidence needed for an accepted report remains resolvable.

## 5. Existing SDD impact and ownership

This table is a **proposed change list**, not a statement that the current contracts already support these features. Addendum milestone hours include the listed delta once; do not add the same time again as component gaps.

| Existing owner | Specific addition or boundary | Pilot / later |
| --- | --- | --- |
| SDD-00 §5.4–5.8, §5.15–5.21, §7–8 | Spatial provenance, artifact/job lifecycle, resource ownership, access rules and typed evidence references; preserve numerical/audit conventions | Local sidecars first; shared schema/executor changes later |
| The separate Herd project; SDD-00 GpuMode | Qualified local runtime and exclusive GPU use; Herd remains the language-model serving layer | Operator reservation first; durable reservation and admission later; no new Herd serving engine for COLMAP or gsplat |
| SDD-05 | Image/capture/BIM/model-weight provenance, permissions and derived-output use; eligible source manifests | Pilot; separate per-weight/data review. Existing index/excerpt/finetune permissions do not automatically authorize reconstruction, derivatives or public imagery |
| SDD-06 | Text summaries/configuration metadata and explicit binary-artifact records | Pilot consumes sidecar text only; IFC geometry and media decoders are separate workers |
| SDD-07 and SDD-13 | Search provenance reports and link a GIS frame/location to evidence | Text-first pilot; image embeddings and spatial search separately scoped |
| SDD-08 | Reject inconsistent units, frames, stale BIM references and unsupported measurement claims in reports | Addendum-local validator first; shared checker integration later |
| SDD-09 | Geometry, rendering and vision metrics; split/coverage rules; negative and interrupted-job evidence | Local benchmark first; new shared scorers/runner integration later |
| SDD-10 | Approval of report publication; later durable effect execution, audit and job control | Publication-only boundary in pilot; new GPU job surface later |
| SDD-11 | Evidence links/thumbnails, later a qualified point-cloud/splat/BIM view and review state | Local demo first; Werd extension depends on its own baseline availability |
| SDD-12 | Optional task-specific CV adaptation and training provenance | No task-specific CV/foundation-model adaptation in pilot; per-scene splat optimization belongs to A04 |
| SDD-14 | Review capture pipeline/configuration changes and evidence-backed AEC findings | Complements the existing PR bot; does not replace its required course behavior |
| SDD-15 | Reuse qualified captured assets for M&S only with frame/license/quality information | Optional consumer, not a new dependency of its existing gate |
| SDD-16 | An additional reality-capture evidence segment, clearly distinguishing operator processing from governed publication/execution | Only if completed and rehearsed; existing capstone acceptance remains required |

After the final Gate 3 freeze, the pilot stays outside the seven core packages wherever existing interfaces suffice. If a required interface change touches a frozen package, schedule the actual change and all three baseline/system/confirmation reruns before claiming the new deployed core. Calling a change “an addendum” does not exempt it from the freeze or create spare calendar time.

## 6. Data, evaluation and acceptance

### 6.1 Corpus and split strategy

Use owned/permitted capture plus a known synthetic geometry/BIM fixture first. Per-scene splat evaluation can partition one capture session into distinct view blocks for training, tuning and final evaluation; near-duplicate frames stay in the same block. Record whether evaluation views contributed to camera-pose estimation and exclude their pixels from splat optimization and parameter tuning. CV crops from one source photo stay together. Later claims about generalization require whole held-out sessions/sites/dates; a single-scene view split cannot establish those claims.

Human labels record visible regions, element/task definitions, ambiguity and occlusion. Synthetic truth tests the math and bookkeeping; it does not prove real-site model performance. Public defect datasets may support a specific classifier experiment, but a crack/no-crack crop dataset cannot establish crack width, structural severity or reliable performance across all AEC materials. No model weights or raw site images are published just because the inference library is open source.

### 6.2 Acceptance matrix

All acceptance below is proposed. Freeze the fixture, evaluation protocol and numerical thresholds before tuning. No measured result exists yet.

| Check | Evidence | Pass/fail treatment |
| --- | --- | --- |
| Provenance and access | Input/output hashes, permitted uses, exact tool/config/checkpoint IDs and derivative lineage | Every reported result resolves; a denied source, stale hash or cross-project access attempt is rejected |
| Frame correctness | Known synthetic transforms, units and IFC placements; inverse transform; deliberate metre/millimetre, axis and stale-revision faults | All deterministic fixtures pass at their recorded numeric tolerances; injected faults are rejected, not silently corrected |
| Metric reconstruction | Independently withheld checkpoints, horizontal/vertical or local 3D residuals, RMSE, maximum error and evaluated coverage | Report against a predeclared scene-specific tolerance and measurement uncertainty. No control/checkpoint independence or no verified scale means no metric-accuracy pass |
| Geometry/BIM comparison | Known offset/absence/occlusion cases keyed to IFC revision and GlobalId; distance statistics and visible surface coverage | Recover known synthetic changes within the frozen tolerance; `not_observed` never becomes `missing` or `installed` automatically |
| Splat rendering | Held-out views, PSNR/SSIM and optionally LPIPS; fixed camera convention/resolution/exposure; memory/time/model size and artifact review | Meet a predeclared rendering target or outperform the chosen fixed baseline on the same views. This is a rendering pass only, not a dimensional-accuracy pass |
| Vision observations | Masks/labels, IoU/Dice for segmentation; precision/recall for defined detection/triage classes; unknown/abstention counts | Must meet the frozen quality floor and paired-baseline improvement rule at the same prompt budget; raw model outputs and human-corrected masks are scored separately. Small pilot results are fixture results, not general AEC accuracy |
| Human-approved local publication | One changed proposal after approval, a denied proposal, a successful identical approved report and a separately tampered artifact | No local report write without matching approval; changed proposal hash blocks execution; artifact verification rejects tampered/missing evidence; audit resolves to the exact report, without implying that the gateway validated bulk artifacts or approved processing |
| Resource and failure behavior | Peak GPU/RAM/disk, timeout, malformed input, out-of-memory and interrupted-run examples | No silent substitution or partial success; failed artifacts remain non-publishable; machine time is reported separately |
| Governed jobs — later | Persisted attempts, cancellation, restart, duplicate request, unavailable GPU and changed-spec tests | Every effect is attributable to the approved spec; no duplicate publication, bypassed approval or resource leakage |

A00 drafts `acceptance-profile.json`; A01/A02 finalize its task, fixture hashes, split IDs, units, thresholds, uncertainty assumptions and baseline identity before tuning. Threshold selection is a documented engineering choice, not an unsupported universal tolerance. At least one known passing and one intentionally failing case are required for every hard validator; tuning after looking at the final set requires a new holdout.

For the proposed prompted-mask task, start with a **pilot choice** of mean IoU at least 0.70 and at least 0.05 absolute improvement over the filled prompt-box baseline on the same held-out instances. Freeze or explicitly revise that choice on development data in A02, before locking the final evaluation. Use one human-specified box per instance for the raw score, with the annotator unable to see the reference mask. Report up to two later correction clicks as a separate assisted result, including interaction time; do not use the ground-truth mask as an oracle prompt or present corrected masks as raw predictions. A different CV task needs its own explicit quality floor and baseline rule before it can pass.

No LLM-generated narrative may turn an unverified coordinate frame into a measurement, infer hidden construction from an occluded view, or treat a pretty splat as an inspection result. The report states what was observed, the evidence that supports it and what remains unknown.

## 7. Hardware and resource plan

Start with a single GPU, using a bounded scene and measured settings. Qualify the exact CUDA/driver/PyTorch/native-extension combination during the spike; no benchmark or compatibility result is assumed by this document.

Keep a per-job device, RAM, temporary-disk and wall-time budget. Cap image resolution/count, dense-reconstruction settings, training steps and splat growth explicitly; record any reduced-quality rerun as a new configuration. Local LLM serving and other GPU work must not compete for a device without a qualified sharing plan. The pilot uses an operator-controlled reservation; the later worker stage introduces durable leases and startup/recovery checks consistent with GpuMode.

GPU time, reconstruction wall time, capture/labeling effort, storage and backup costs are different quantities. The estimates below cover attended software/integration work under the stated small-scene assumption, not unlimited training, survey acquisition, rented nodes or full-scale deployment. Portability to other operating systems, multi-GPU training and a remote worker remain later qualification work; their availability is not inferred from Herd's serving support.

## 8. Incremental milestones and estimates

Hours are unmeasured planning estimates. The executable spike may re-estimate subsequent tasks; it must not quietly reduce evidence requirements. A sensible working range for the 88 h pilot is **66–132 h** (0.75–1.5 times the planning estimate), reflecting native-extension, data and alignment uncertainty; this is a sensitivity range, not a statistical confidence interval.

| ID | Stage | Deliverable / completion evidence | Hours | Depends on |
| --- | --- | --- | ---: | --- |
| AEC-A00 | Pilot | Executable feasibility: licensed pinned tool/weight paths, reconstruction/splat smoke runs, actual IFC geometry kernel/export with GlobalId/units/placement fixture, resource log and draft acceptance profile | 8 | Qualified environment; usable input capture; actual IFC wheel/kernel disposition under SDD-06 D-06.3 and SDD-00 C-15 |
| AEC-A01 | Pilot | Screened capture/IFC fixtures, source hashes, controls/checkpoints, grouped splits and labels | 6 | A00 |
| AEC-A02 | Pilot | Versioned local sidecars, frame/scale rules, known-transform fixtures and final frozen acceptance profile before pipeline tuning | 10 | A01 |
| AEC-A03 | Pilot | Reproducible photogrammetry pipeline, reconstruction and checkpoint/coverage report | 12 | A02 |
| AEC-A04 | Pilot | Splat pipeline, one qualified export/local viewer and held-out rendering comparison | 10 | A03 |
| AEC-A05 | Pilot | Prompt-assisted CV observations, baseline and labeled mask evaluation | 8 | A02 |
| AEC-A06 | Pilot | Small IFC geometry/alignment comparison with element IDs and negative/occlusion cases | 8 | A03, A05 |
| AEC-A07 | Pilot | Searchable evidence sidecars and hash-verified human-approved report publication; no governed-job claim | 8 | A04, A06; working existing gateway approval path |
| AEC-A08 | Pilot | Final independent quality, provenance, resource and failure evidence against the frozen profile | 12 | A07 |
| AEC-A09 | Pilot | Reproducible walkthrough, limitations, handoff and optional capstone segment | 6 | A08 |
| AEC-B01 | Governed jobs | Reviewed shared spatial/job contracts, immutable artifact access and migration fixtures | 12 | Pilot evidence; shared-core change/freeze review |
| AEC-B02 | Governed jobs | Single-worker isolated GPU executor, durable queue/attempts, timeout/cancel/restart and resource ownership | 24 | B01; qualified worker profile |
| AEC-B03 | Governed jobs | Gateway proposal/approval, admitted job invocation, scoped artifact reads and canonical audit correlation | 16 | B02; SDD-10 integration |
| AEC-B04 | Governed jobs | Adversarial input, denied access, duplicate/restart/cancel and failed-publication tests | 8 | B03 |
| AEC-B05 | Governed jobs | Single-worker operational guide, quotas, retention, recovery and resource evidence | 8 | B04 |
| AEC-C01 | Extension | Multi-date construction-progress comparison with visibility/unknown states | 20 | Pilot; multiple eligible capture sessions and labels |
| AEC-C02 | Extension | Controlled aerial/ortho and GIS-to-BIM workflow, selected ODM/import/export adapters | 16 | Pilot; qualified controlled aerial dataset |
| AEC-C03 | Extension | One localized defect-triage task, dataset/model qualification and held-out evaluation | 16 | Pilot; task-specific labels and permitted model weights |
| AEC-C04 | Extension | Werd evidence browser and one qualified spatial view with access checks | 12 | B01, B03 artifact access; existing SDD-11 baseline available |

| Increment | Hours | Cumulative addendum h |
| --- | ---: | ---: |
| Bounded operator-run pilot with governed report publication | 88 | 88 |
| Single-worker governed processing | 68 | 156 |
| All four listed extensions | 64 | 220 |

The dependency labels A00/B01/etc above abbreviate the corresponding `AEC-` IDs. Extension tasks can be selected independently once their own prerequisites exist. Their estimates assume the necessary existing SDD capabilities have been delivered; building Werd, new shared retrieval or the gateway baseline is not included a second time. If shared-core changes require the three existing suites to be regenerated, schedule the actual regression work explicitly; no unmeasured cross-project rerun allowance is hidden in these estimates.

The 68 h job stage is limited to one qualified worker and the recorded local deployment. Distributed scheduling, production multitenancy, cloud billing and a general-purpose spatial viewer are outside that increment. The 12 h viewer extension assumes one already qualified artifact format and authenticated retrieval; broader viewer compatibility needs a separate estimate.

### 8.1 Effect on the current plan

The adopted [37-row, 672 h reference](../generated/schedule.md) contains no rows for this addendum. Its **220 h** remains incremental, unbooked scope: 88 h pilot, 68 h governed processing and 64 h selected extensions. All four addenda total **676 h**, separate from the reference and baseline SDD estimates. [SCHEDULE.md](SCHEDULE.md) records the 900.75 h Core-only diagnostic, or 934.75 h with 34 h of unresolved overlap provisionally uncredited. Those gross comparisons omit named Full features and all addenda; they are neither a complete named-scope estimate nor remaining work. No additive total here establishes delivery capacity.

Do not book this work into apparent March slack: the 672 h reference leaves 128 h against 800 gross hours before holidays or rework (it left 18 h before the Herd rows left and four blogs were added, D-PLAN.55/.56) (course time sits outside the 40 h), and the Core-only diagnostic omits major Full features. The recommended placement remains an additional supported-capstone/product workstream after required live work, with an exact start chosen from available capacity and prerequisites. If it changes the frozen core before the demo, include all required reruns; otherwise keep the pilot standalone and add its governed integration after that evidence baseline. This recommendation does not commit the 88 h pilot to March 4 or March 21.

If this becomes a graded capstone centerpiece, confirm the assessment mapping and explicitly replan the selected implementation scope. The inclusion of these capabilities is already requested; deciding their build slot does not reopen that inclusion or remove a domain project.

## 9. Decisions and implementation handoff

| Decision | Proposed treatment | Evidence needed before implementation |
| --- | --- | --- |
| First scene and task | Small facade/room, owned/permitted capture plus known IFC fixture | Usable images, permitted uses, reliable scale/checks and manageable scene size |
| First implementation boundary | Operator-run reconstruction plus governed report publication | Pilot can pass without a new job service; explain the governance boundary in the demo |
| Tool/export profile | COLMAP, one gsplat-backed workflow, Open3D, isolated IFC geometry and optional prompt segmentation | Target-machine smoke results; code, weight and dataset license records; one interoperable export/viewer pair |
| Metric/vision/rendering targets | Fixture-specific profile fixed before tuning | Independent checks, baseline scores, visibility rules and declared uncertainty |
| Governed jobs and delivery slot | Follow the pilot; date only after capacity and freeze impacts are reconciled | Accepted pilot evidence, workload estimate and explicit shared-core change list |
| Later commercial/production use | Broader site validation and operational hardening follow demonstrated requirements | Multiple-site holdouts, qualified datasets, deployment/resource/retention evidence and appropriate review of outputs |

First implementation session: select the scene and explicit workflow, verify permissions, freeze the capture split, qualify one tool path on one GPU, and write the acceptance profile with the pass/fail fixtures. Stop the executable spike at its timebox if native dependencies, data quality or alignment are not viable; record the blocker and revised estimate. Do not substitute a video render for missing geometry or vision evidence.

## 10. Research and maintenance

[Addendum 04 — visualization, digital twins and XR](ADDENDUM-04-visualization-digital-twins-xr.md) owns downstream specialist presentation, immersive review and data-connected experiences. This addendum retains capture/reconstruction, splat creation, CV and its existing single-format evidence-viewer scope. Handoff includes source rights, revision, coordinate frame, quality/uncertainty and artifact hashes. A visually convincing captured scene does not establish a live twin's asset identity or operational state. Identify and transfer any duplicate viewer task before changing either estimate.

- [Photogrammetry and Gaussian-splat investigation](../research/aec-reality-capture.md): primary technical sources, formats, hardware and license qualifications.
- [Computer vision and BIM investigation](../research/aec-computer-vision.md): geometry/BIM boundaries, segmentation options, datasets and evaluation.
- [Autodesk reality-capture process](https://help.autodesk.com/cloudhelp/ENU/Reality-Capture/files/Getting_Started/about_reality_capture.html): capture, reconstruction and CAD/BIM context.
- [Esri Gaussian-splat workflow](https://doc.arcgis.com/en/3d/workflows/content/create-gaussian-splat-from-reality-capture.htm): scene visualization, capture coverage and export ecosystem.

Maintain this as an addendum alongside the 17 baseline SDDs. If governed processing is adopted for implementation, promote the accepted shared contracts and worker design through their named owners rather than silently extending an existing endpoint or sandbox. The addendum's estimate manifest is `aec-addendum-hours.json`; the schedule generator reports it separately from the adopted 39 reference deliverables.
