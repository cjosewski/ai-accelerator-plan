# AEC computer vision: geometry evidence and visual triage

Research checked 2026-11-05. **PROPOSED design input**, not implementation evidence or approval of a new dependency. This brief supports the AEC photogrammetry/Gaussian-splatting addendum; its owner assigns tiers, hours and schedule. No package, model or dataset was installed or downloaded. No exact package/checkpoint version is selected here.

## Recommended scope

Start with a reproducible geometry baseline and a human-reviewed observation report. Add prompt-assisted segmentation only when it improves a frozen evaluation. Keep two artifact classes explicit:

- **Visual aid:** photographs, masks, camera/BIM overlays and splat views. Useful for navigation, comparison and annotation; no dimensional accuracy claim follows from visual alignment or photorealism.
- **Measured observation:** points/mesh tied to calibrated capture, verified scale and coordinate frames, independent checkpoints, stated coverage and an uncertainty budget. Only this path can support a reported distance from a selected BIM surface. A splat view may display that independently established result; it does not supply its measurement authority.

These are proposed uses, not measured capabilities:

| Use | Proposed output | Evidence needed before making the claim |
| --- | --- | --- |
| Construction progress | Per-element/time observation: visible installed, visibly incomplete, or unknown | Dated capture and BIM revision; reviewed element association; independent status labels. Occlusion is unknown, not absence. Installation visibility does not establish inspection, quality or contractual completion |
| As-built comparison | Localized scan-to-design distance and coverage, linked to IFC GlobalId | Independent registration checks, calibrated metric scale, corresponding surfaces, coverage and uncertainty. An old design revision or wrong surface must not produce a pass/fail conclusion |
| Deviation triage | Candidate region exceeding a project-specific comparison threshold | Frozen threshold and units; independent dimensional reference; uncertainty small enough to distinguish the threshold. Partial coverage and ambiguous correspondence stay indeterminate |
| Surface-defect triage | Suspected crack/spall/other visual anomaly, source pixels and reviewer disposition | Labels for each claimed class; hard negatives such as joints, shadows and texture. No crack width from uncalibrated pixels, no hidden-defect inference, and no automatic structural-safety conclusion |

## Geometry and BIM tooling

**Open3D** is a suitable proposed geometry worker. Its registration tools evaluate a transform using correspondence fitness and inlier RMSE. These depend on the overlap and correspondence cutoff; notably, the documented no-correspondence case can return both zero fitness and zero RMSE. A zero residual must therefore never be treated alone as successful alignment. This is a design inference from the documented metrics, not an accuracy certification. [ICP evaluation](https://www.open3d.org/docs/latest/tutorial/pipelines/icp_registration.html), [no-correspondence example](https://www.open3d.org/docs/latest/tutorial/t_pipelines/t_icp_registration.html).

`RaycastingScene` offers nearest surface points, unsigned distances and triangle/geometry IDs. Preserve an explicit lookup from those IDs to IFC elements. Signed distance and occupancy require watertight meshes with well-defined interiors and no intersecting meshes; many federated BIM models do not meet that condition. Default to unsigned surface distance and explicit coverage/correspondence tests. Do not label signed distance as penetration merely because a function returned a number. [RaycastingScene API](https://www.open3d.org/docs/latest/python_api/open3d.t.geometry.RaycastingScene.html), [distance-query assumptions](https://www.open3d.org/docs/latest/tutorial/geometry/distance_queries.html).

**IfcOpenShell** can extract bulk geometry with its iterator and retain element identifiers, triangulated faces and shape transforms. Preserve the IFC file hash, schema, GlobalId, representation and geometry settings. Local shape vertices require their placement transform; `use-world-coords` changes that convention. Geometry uses metres by default, while `convert-back-units` changes the output convention. Do not apply project-unit scaling again to already converted geometry. Record every conversion explicitly. [Geometry processing](https://docs.ifcopenshell.org/ifcopenshell-python/geometry_processing.html), [geometry settings](https://docs.ifcopenshell.org/ifcopenshell/geometry_settings.html), [unit utilities](https://docs.ifcopenshell.org/autoapi/ifcopenshell/util/unit/index.html).

IFC local placements, engineering coordinates and projected map coordinates are separate stages. `auto_xyz2enh` uses stored map-conversion parameters and returns unchanged coordinates when they are absent. Successful function return therefore does not verify georeferencing. Require a declared project frame, map/vertical reference where applicable, axis conventions and surveyed/control transform; reject unresolved or contradictory metadata for metric comparison. Keep a reversible local origin to avoid precision loss with large coordinates. [IfcOpenShell geolocation API](https://docs.ifcopenshell.org/autoapi/ifcopenshell/util/geolocation/index.html).

**Integration boundary:** [SDD-06 FR-9](../sdd/SDD-06-engineering-chunker.md) explicitly excludes IFC geometry. This proposed worker is additional scope; existing IFC metadata chunks are not a mesh pipeline. Its immutable outputs may be indexed as evidence, but raster/mesh processing belongs outside text chunking. Any report write, BIM edit or issue creation goes through the existing governed effect path. Captured text and imported metadata remain untrusted input.

## Segmentation option and licensing

**SAM 2 is the candidate for prompted masks**, not an adopted AEC detector. Its image predictor accepts points, boxes or a prior mask; its video predictor propagates prompted masks across frames. The upstream project licenses its model checkpoints and code under Apache-2.0. Demo fonts and optional third-party components have separate notices. Use only the reviewed inference subset if adopted; no hosted demo, download-at-runtime behavior, fine-tuning requirement or checkpoint-size commitment is introduced. [Official README and license statement](https://github.com/facebookresearch/sam2/blob/main/README.md), [image predictor](https://github.com/facebookresearch/sam2/blob/main/sam2/sam2_image_predictor.py).

A mask and its predicted quality score are not a semantic defect label, calibrated confidence of safety, or measurement. Human/BIM-selected regions supply the initial task. Automatic defect detection would require its own class labels, model/data review and evaluation; it is not implied by adding SAM 2. A model upgrade is accepted only after the same held-out protocol, including runtime/memory checks on the selected machine.

| Component/artifact | Verified upstream position | Project handling |
| --- | --- | --- |
| Open3D | MIT | Preserve notices and inventory the selected distribution's dependencies. [License](https://raw.githubusercontent.com/isl-org/Open3D/main/LICENSE) |
| IfcOpenShell | Library source is LGPL-3.0-or-later; the repository also contains GPL components | Inherit SDD-06 D-06.3/C-15 restrictions. Geometry-kernel and wheel composition require artifact-specific review; do not equate the library label with a permissive bundled distribution, or bundle it in the default product image. Operator installation does not itself resolve distribution obligations. [Library notice](https://raw.githubusercontent.com/IfcOpenShell/IfcOpenShell/v0.9.0/src/ifcopenshell-python/ifcopenshell/__init__.py), [repository](https://github.com/IfcOpenShell/IfcOpenShell) |
| SAM 2 checkpoint | Apache-2.0 per upstream README | Record selected source revision, config, checkpoint hash, license/NOTICE and dependency inventory. Checkpoint permission does not grant rights to unrelated images or training datasets |

Library and model versions must be pinned together when implementation begins, with a compatibility probe against the intended device and source links/license files saved in the manifest. This research did not verify any local installation or redistribution package.

## Corpus and leakage controls

**Primary corpus:** an own-authored IFC fixture plus a standalone, authorized capture of a small assembly or space, repeated at known construction states. Include held-out check distances/targets that are not used to register the scan. Keep permission to capture/use/publish, notices, equipment/calibration records, images, poses, transformations and annotations. Private client material requires explicit authorization and stays local under its data label; public accessibility alone is not a license. Use no third-party proprietary or confidential material. Synthetic perturbations test known unit/pose/deviation faults but do not establish performance on real sites.

**Public candidate:** SDNET2018 is released by Utah State University under CC-BY-4.0. It provides crack/no-crack patch labels from 230 source photographs of concrete surfaces. It can support limited classification/triage research; it does not provide BIM alignment, construction-progress truth or pixel-accurate segmentation ground truth. Segmentation evaluation needs separately created/reviewed masks. Verify parent-photo identity before splitting; if it cannot be recovered, do not claim an independent patch-level test. [Dataset and methodology](https://digitalcommons.usu.edu/all_datasets/48/).

Proposed split policy:

1. Freeze a site/building grouping before choosing models, prompts or thresholds. All views, tiles, video frames, reconstructions, splat renders and augmentations of a capture inherit that group. Exact and near-duplicate checks cover source and derived assets.
2. Report **held-out-site generalization** separately from **later-time evaluation on a known site**. In the latter, freeze the time boundary and reveal only earlier records to development; no future labels, future reconstruction frames or later BIM revision leaks into the prediction inputs. A reconstruction used for a time-specific progress test uses only captures available then.
3. Keep related geometry instances, repeated material textures and synthetic scene families together. Reserve a final test set unseen during threshold/model/prompt selection. Log prompt time and information; oracle boxes drawn from the test mask are a distinct oracle-assisted experiment.
4. Independent annotators label a review subset before seeing predictions; adjudicate disagreements and retain uncertain/occluded labels. With only one available site, report a single-site pilot, not cross-site validity. Public-data pretraining contamination cannot be ruled out; report it and emphasize new authorized captures for independent evidence.

## Baselines, metrics and proposed acceptance

Freeze an evaluation manifest containing source/split hashes, site/time groups, BIM revision, prompts, model/config hashes, transforms/units, target tolerances, coverage rules and metric definitions. Choose numerical thresholds on development data before opening the final test set. Until that manifest exists and its checks pass, outputs remain demonstration/triage evidence.

| Track | Baseline and metrics | Acceptance rule |
| --- | --- | --- |
| Geometry correctness | Independently calculated planes/boxes, known transforms and unit conversions; exact zero/known-offset fixtures | Every mandatory unit, axis, transform and element-ID case matches its declared numeric tolerance. Unknown scale, wrong datum, no overlap and invalid signed-distance inputs refuse metric classification |
| Measured deviation | Fixed control-based registration plus deterministic distance/coverage rule; independent checkpoints excluded from fitting. Report checkpoint error, distance error/bias, 95th-percentile error, overlap and observed-surface coverage | Meet the preregistered project uncertainty/coverage requirements and detect every seeded must-pass deviation above that uncertainty. Registration refinement must not erase an injected physical offset by fitting the affected element itself. Missing or boundary-overlapping evidence is indeterminate |
| Progress | Reviewer element/time labels; simple registered occupancy/visibility rule. Report class precision/recall, macro-F1, false completion rate and unknown/coverage rate | Compare on identical site/time groups. A learned addition must improve the frozen primary measure without exceeding the declared false-completion limit or hiding misses as unknown; the known occlusion cases must remain unknown |
| Mask assistance | Fixed prompt budget, classical region baseline where applicable and manual annotation workflow. Report IoU/Dice, boundary error, correction time and runtime/memory | Report raw and human-corrected masks separately. Promotion needs the preregistered mask-quality floor and paired improvement over the chosen baseline in quality or annotation time, with the other measure within its frozen non-inferiority margin |
| Defect triage | Human class labels and a fixed classical detector/classifier; hard negatives retained. Report per-class precision/recall, false positives per image, PR-AUC and review workload | The candidate must beat its frozen labeled baseline on the primary measure at the same review budget, and meet the recall floor. No mask-only success becomes a defect-classification claim |

All improvements use paired cases, with intervals/resampling at the independent site or source-photo group rather than treating adjacent frames/patches as independent observations. Report raw counts and subgroup failures; too few independent groups means descriptive pilot evidence only. Registration residuals and model quality scores are diagnostics, not the independent reference.

Required negative cases include changed scale, mirrored axis, absent georeferencing, wrong BIM revision, repeated geometry, no overlap, open meshes, occluded elements, lighting/shadows, texture joints and post-registration physical changes. Preserve the full unchanged baseline even when the candidate fails. Reports cite pixels/frames/GlobalIds, distinguish suspected from reviewed observations, and require human acceptance before any downstream record change. None of these tests certifies structural capacity, code compliance or fitness for occupancy.

## Research record and unresolved implementation choices

Context7 resolve/query pairs used `/websites/open3d`, `/ifcopenshell/ifcopenshell` and `/facebookresearch/sam2`; linked primary documentation and license files were also read directly. Documentation pages were current at the research date; branch URLs are references, not frozen implementation pins.

Still to select: authorized site/fixture, calibration/control procedure, IFC geometry kernel and distribution, measured error/coverage thresholds, prompt/annotation protocol, checkpoint/device fit and the independent test population. The design can retain the deterministic geometry/manual-review baseline if segmentation adds no measured value. Existing gates and their budgets are not changed by this brief.
