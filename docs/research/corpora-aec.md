# AEC corpus candidates and licenses — research brief
_Feeds: SDD-05, SDD-14. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Method note: repository facts (license id, size, push date, languages, releases, merged-PR and issue counts, file trees, PR details) were read from the GitHub REST API on 2026-11-05 and from the LICENSE/COPYING/README files in each repository. The repository URL next to each claim is the source. "Merged PRs" is the GitHub search count for `repo:<r> is:pr is:merged`; "issues" is `repo:<r> is:issue`. File counts are from the recursive tree of the default branch at HEAD. Lines of code were not counted; sizes are given as file counts and kilobytes of source. Nothing in this brief is legal advice; the license section states what the license texts say and marks what no court has decided.

## Bottom line

- **Primary corpus (PROPOSED): [Blueprints-org/blueprints](https://github.com/Blueprints-org/blueprints), MIT**, pinned at tag `v0.8.0` (2026-10-24) or commit `f5c1dd8804b4` (2026-11-03). 1,398 Python files (5.6 MB): 451 `formula_*.py` files that each carry a Eurocode clause label (`label = "3.1"`, `source_document = EN_1992_1_1_2004`, docstring "EN 1992-1-1:2004 art.3.1.2(6) - Formula (3.1)"), typed unit aliases (`MPA`, `DIMENSIONLESS`), a `unit_conversion.py` constants module, steel profile tables, 644 Python files under `tests/` (566 of them named `test_*.py`), 644 merged PRs (478 with an approving review, 446 not from bots) and 451 issues. It is the only candidate that combines a permissive license, clause-referenced numeric code and a deep PR history.
- **Backup (PROPOSED): [fib-international/structuralcodes](https://github.com/fib-international/structuralcodes), Apache-2.0**, `v0.7.3` (2026-10-29). 174 Python files; code modules `ec2_2004`, `ec2_2023`, `mc2010`, `mc2020`; 203 merged PRs, 69 with "fix" in the title, many of them numeric (for example #307 "use fck when deriving the ultimate strain for sargin in ConcreteEc2_2004"). Smaller and with thinner review discussion than Blueprints, but the same shape, so it can also be added to the primary as a second repository at no design cost.
- **Stress-test set (PROPOSED, index-only): `src/ifcopenshell-python` of [IfcOpenShell](https://github.com/IfcOpenShell/IfcOpenShell) (LGPL-3.0-or-later)** for IFC files (195 `.ifc` test fixtures) and unit-conversion PRs (#9281, #9285, #8481, #8282), plus one small permissive vendor-automation slice so the adapter visibly touches the tools HANDOFF.md §3 names: [DynamoDS/DynamoRevit](https://github.com/DynamoDS/DynamoRevit) (Apache-2.0), [luanshixia/AutoCADCodePack](https://github.com/luanshixia/AutoCADCodePack) (MIT), [xarial/codestack](https://github.com/xarial/codestack) (MIT, SolidWorks macros).
- **OpenSees and OpenSeesPy fail the Gate 1 screen.** Their license is a custom UC Regents grant: distribution only "by educational, research, and non-profit entities for noncommercial purposes"; other entities get "use, reproduction and modification ... for internal purposes only" ([COPYRIGHT](https://github.com/OpenSees/OpenSees/blob/master/COPYRIGHT)). The OpenSeesPy docs add that commercial redistribution, including "an application or cloud-based service" that imports it, needs a license ([openseespydoc](https://openseespydoc.readthedocs.io/)). Do not index, excerpt or fine-tune on OpenSees source or its example models in anything public. OpenSees may still appear as an installed tool that Chad's own model scripts call.
- **The vendor-automation repositories with real PR history are copyleft or contain little numeric content.** pyRevit is GPL-3.0 (1,456 merged PRs) and is UI/API automation; Dynamo is Apache-2.0 (10,034 merged PRs) but is a C# visual-programming runtime. Neither gives the standards-compliance sub-agent anything to check. Revit, AutoCAD, Fusion and SolidWorks native files (`.rvt`, `.dwg`, `.f3d`, `.sldprt`) are proprietary binaries; the text formats available from this ecosystem are `.dyn` (JSON), `.ifc` (STEP text), `.dxf`, Python, C#, VBA and AutoLISP.
- **License policy (PROPOSED):** permissive (MIT, BSD, Apache-2.0, CC BY 4.0) is cleared for all three uses with attribution; weak and strong copyleft (MPL-2.0, CDDL-1.0, LGPL, GPL) is index-only by manifest, no published excerpts beyond short attributed quotes in a demo, no fine-tuning; AGPL, CC BY-ND, source-available, custom noncommercial and no-license repositories are excluded.
- **Design-code text is copyrighted and stays out of every repo, index and dataset.** CEN and its members own the Eurocode copyright ([JRC FAQ](https://eurocodes.jrc.ec.europa.eu/faq)). The standards-check uses clause identifiers (facts), formulas as implemented by the MIT/Apache libraries above, unit definitions from the BIPM SI Brochure (CC BY 4.0), and Chad's own paraphrased rule statements.
- **Demonstrate on both (PROPOSED):** a scored evaluation on a standalone mirror (not a GitHub fork) with defects re-introduced from historical fix PRs plus hand-seeded mutations, and a small live replay of 5 to 10 real merged PRs for the demo. Historical review comments are too thin to serve as ground truth (sampled standards-relevant PRs had 0 to 6 review comments) and third-party comment text is not clearly covered by the repository license.
- **Ground-truth data (all cleared):** IFC files from [buildingSMART/Certification-datasets](https://github.com/buildingSMART/Certification-datasets) (CC BY 4.0); DXF files from [ezdxf](https://github.com/mozman/ezdxf) (MIT, 102 `.dxf`); unit definitions from the [BIPM SI Brochure](https://www.bipm.org/en/publications/si-brochure) (CC BY 4.0) and [QUDT](https://github.com/qudt/qudt-public-repo) (CC BY 4.0); expected numeric results from the Blueprints, structuralcodes, concreteproperties and Pynite test suites (MIT/Apache-2.0).
- **GAP:** building the PR evaluation set (selecting and labeling roughly 30 cases) is not a line in the workbook. Estimate 6 to 8 h; it has to come out of P4-05's 30 h or P3-05's 16 h unless Chad adds hours.

## Findings

### 1. Candidate inventory

#### 1a. Structural and code-check libraries (the numeric, standards-bearing candidates)

| Repository | License (SPDX) | Size at HEAD | Activity | Tests | Formats | Merged PRs / issues | Suitability |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Blueprints-org/blueprints](https://github.com/Blueprints-org/blueprints) | MIT ([LICENSE](https://github.com/Blueprints-org/blueprints/blob/main/LICENSE)); separate [DISCLAIMER.md](https://github.com/Blueprints-org/blueprints/blob/main/DISCLAIMER.md) (liability only, adds no license restriction) | 1,539 files; 1,398 `.py` (5,634 KB): 748 in the package, 644 under `tests/`; 10 `.ipynb` | Last commit 2026-11-03; `v0.8.0` on 2026-10-24; 27 releases; 30 contributors | pytest 9.2.0 with pytest-cov, pytest-describe, pytest-xdist ([pyproject.toml](https://github.com/Blueprints-org/blueprints/blob/main/pyproject.toml)); README claims 100% coverage; PR template requires tests | Python, notebooks | 644 / 451 | Best fit. Eurocode EN 1992-1-1 (2004 and 2023 draft), EN 1992-2, EN 1993-1-1 (2005, 2022), EN 1993-1-8, EN 1993-1-9, EN 1993-5, EN 1995-1-1 (2004, 2023, 2025), EN 338, NEN 9997-1, CUR 228, national annex. Requires Python 3.12+ |
| [fib-international/structuralcodes](https://github.com/fib-international/structuralcodes) | Apache-2.0 | 291 files; 174 `.py` (1,398 KB): 98 package, 60 tests | Last commit 2026-10-29; `v0.7.3` same day; 20 releases | pytest and pytest-cov (installed by the `deps` target of the [makefile](https://github.com/fib-international/structuralcodes/blob/main/makefile)); `tox.ini` lists py311 to py315 | Python | 203 / 130 | Strong backup. Published by the fib (International Federation for Structural Concrete). Codes: EC2 2004, EC2 2023, Model Code 2010, Model Code 2020 |
| [robbievanleeuwen/concrete-properties](https://github.com/robbievanleeuwen/concrete-properties) | MIT | 95 files; 33 `.py` (571 KB); 13 test files | Last push 2026-09-17; `v0.8.0` on 2026-07-06 | pytest 9.1.1 | Python, notebooks | 75 (51 non-bot) / 48 | Has `design_codes/as3600.py` and `nzs3101.py`. Too small alone; good extra source of unit and code-factor PRs (#147 "Fix NZ code density units") |
| [robbievanleeuwen/section-properties](https://github.com/robbievanleeuwen/section-properties) | MIT | 168 files; 52 `.py` (801 KB); 2 `.dxf`, 5 `.3dm` | Last push 2026-04-16; `v3.10.2` on 2026-01-24 | pytest 9.0.2 | Python, DXF, 3DM | 304 / 141 | Numeric (cross-section analysis) but no design-code content. A Blueprints dependency |
| [JWock82/Pynite](https://github.com/JWock82/Pynite) | MIT | 144 files; 82 `.py` (1,312 KB) | Last push 2026-10-31; `3.2.1` on 2026-10-29; 94 releases | pytest; `Testing/` includes `test_AISC_PDelta_benchmarks.py` | Python, notebooks | 103 / 175 | 3D frame FEA. Many merged PRs are dependency bumps; real fixes exist (#355, #340). Good numeric ground truth, weak on clause references |
| [anastruct/anaStruct](https://github.com/anastruct/anaStruct) | Conflict: GitHub reports LGPL-3.0; `pyproject.toml` says `GPL-3.0-or-later` | 197 files; 83 `.py` (486 KB) | Last push 2026-11-03; `release-v1.7.1` on 2026-10-31 | pytest 9.2.0 | Python | 265 / 121 | Copyleft either way: index-only. #469 "Fix incorrect unit label for HEA/IPE section properties" is a clean unit example |
| [compas-dev/compas](https://github.com/compas-dev/compas) | MIT | 784 files; 494 `.py` (3,126 KB) | Last push 2026-11-05; `v2.15.1` on 2026-03-19 | pytest [unverified] | Python, OBJ/STL/PLY/glTF | 743 / 651 | Geometry and data-structure framework for architecture research. Rich PR history, little units or code content |
| [pcachim/eurocodepy](https://github.com/pcachim/eurocodepy) | LGPL-3.0-or-later ([LICENSE.md](https://github.com/pcachim/eurocodepy/blob/master/LICENSE.md); GitHub cannot classify it) | repo 11.6 MB | Last push 2026-10-20 | not checked | Python | 1 / 4 | Fails the PR-history need |
| [connorferster/handcalcs](https://github.com/connorferster/handcalcs) | Apache-2.0 | 123 `.py` (983 KB) | `v1.11.0` on 2026-01-23 (latest stable; pre-release `v2.0.0rc2` on 2026-10-29) | not checked | Python | 120 / 214 | Renders calculations; no code-check content |
| [ccaprani/pycba](https://github.com/ccaprani/pycba) | AGPL-3.0 | Python 705 KB | `v1.0.2` on 2026-09-15 | not checked | Python | 104 / 18 | Excluded by policy (AGPL) |
| [ladybug-tools/ladybug](https://github.com/ladybug-tools/ladybug) | AGPL-3.0 | Python 1.5 MB | Released almost daily (`v0.44.64` on 2026-11-04) | not checked | Python | 499 / 102 | Excluded by policy (AGPL). Environmental analysis, not structural codes |
| [BHoM/BHoM_Engine](https://github.com/BHoM/BHoM_Engine) | LGPL-3.0 | C# 8.2 MB | Last push 2026-11-05 | not checked | C# | 1,374 / 2,090 | Large C# engineering-object model; copyleft, index-only |
| [buddyd16/Structural-Engineering](https://github.com/buddyd16/Structural-Engineering) | BSD-3-Clause | repo 52.8 MB | Last push 2024-12-09 | none seen | Python | not measured | Stale; US-code (AISC/ACI/ASCE) scripts by one author. Possible seed material only |

#### 1b. IFC, BIM and CAD-format tooling

| Repository | License (SPDX) | Size at HEAD | Activity | Tests | Formats | Merged PRs / issues | Suitability |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [IfcOpenShell/IfcOpenShell](https://github.com/IfcOpenShell/IfcOpenShell) | Per directory ([README table](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/README.md)): library and most utilities LGPL-3.0-or-later; `src/bonsai` GPL-3.0-or-later; `src/ifcsverchok` GPL-3.0-or-later; `src/opencdeserver` AGPL-3.0 (its own `LICENSE` file; it has no row in the README table). The repository root and the LGPL utility directories (for example `src/ifcpatch`) each ship `COPYING` (GPL-3.0 text) and `COPYING.LESSER`; that is the standard LGPL-3.0 layout, not a license conflict | 4,253 files; 1,932 `.py` (25.1 MB): 866 in `src/ifcopenshell-python`, 664 in `src/bonsai`; 375 `.cpp`; 293 `.ifc` (195 under `src/ifcopenshell-python/test`) | Commits daily (2026-11-05); default branch `v0.9.0`; Bonsai alpha builds daily | pytest (`conftest.py`; 294 test files under `src/ifcopenshell-python/test`) | Python, C++, IFC, Gherkin | 1,836 / 6,299 | Best IFC corpus and the best source of unit-conversion PRs (`ifcopenshell/util/unit.py`). Copyleft: index-only |
| [ThatOpen/engine_web-ifc](https://github.com/ThatOpen/engine_web-ifc) | MPL-2.0 | 290 files; C++ 2.3 MB, TypeScript 5.7 MB; 107 `.ifc` (406 MB) | Last push 2026-11-05; `0.78` on 2026-09-21 | `tests/functional` directory [framework unverified] | C++, TS, IFC | 1,436 / 639 | IFC parser in C++/WASM. File-level copyleft; large fixtures |
| [ThatOpen/engine_components](https://github.com/ThatOpen/engine_components) | MIT | repo 267 MB | Last push 2026-10-22 | not checked | TypeScript | 206 / 569 | BIM viewer components; no numeric or code content |
| [xBimTeam/XbimEssentials](https://github.com/xBimTeam/XbimEssentials) | CDDL-1.0 text under the heading "XBIM Licence" ([LICENCE.md](https://github.com/xBimTeam/XbimEssentials/blob/master/LICENCE.md); GitHub cannot classify it) | C# 19.6 MB | Last push 2026-08-28; latest GitHub release 2025-04-18 | not checked | C# | 114 / 513 | .NET IFC toolkit. File-level copyleft; thin PR history |
| [specklesystems/specklepy](https://github.com/specklesystems/specklepy) | Apache-2.0 | 347 files; 254 `.py` (1,020 KB) | `2026.9.1` on 2026-10-21 | not checked | Python | 395 / 107 | AEC data-exchange SDK; has unit handling but no design codes |
| [specklesystems/speckle-sharp-connectors](https://github.com/specklesystems/speckle-sharp-connectors) | Apache-2.0 | repo 21 MB | Last push 2026-11-05 | not checked | C# | 1,471 / 17 | Revit/AutoCAD/Rhino connectors in C#; little public discussion (17 issues) |
| [specklesystems/speckle-server](https://github.com/specklesystems/speckle-server) | Apache-2.0 except `packages/server/modules/workspaces/` and `.../gatekeeper/`, which are under "The Speckle Enterprise Edition (EE) license" ([LICENSE](https://github.com/specklesystems/speckle-server/blob/main/LICENSE)) | repo 419 MB | Last push 2026-10-29 | not checked | TypeScript | not measured | Mixed-license monorepo: exclude, or exclude the two EE directories by manifest |
| [mozman/ezdxf](https://github.com/mozman/ezdxf) | MIT | 2,246 files; 1,078 `.py` (8.0 MB); 102 `.dxf` (14.9 MB) | Last push 2026-11-02; no GitHub releases (ships on PyPI) | 419 `test_*.py` files; framework pytest [unverified] | Python, DXF | 141 / 647 | Best DXF source. PR history is thin relative to size |
| [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD) | LGPL-2.1 (GitHub); per-workbench third-party terms not checked [unverified] | C++ 45 MB, Python 38 MB | `1.1.4` on 2026-09-28 | not checked | C++, Python | 15,397 / 13,479 | Far too large for a 30 h project; the BIM and FEM workbenches would have to be carved out. Copyleft |
| [opensourceBIM/BIMserver](https://github.com/opensourceBIM/BIMserver) | AGPL-3.0 | repo 632 MB | Last push 2026-03-13 | not checked | Java | not measured | Excluded by policy (AGPL) |

#### 1c. Vendor-tool automation (Revit, Dynamo, AutoCAD, Civil 3D, Fusion, SolidWorks) and OpenSees

| Repository | License (SPDX) | Size / activity | Merged PRs / issues | Suitability |
| --- | --- | --- | --- | --- |
| [pyrevitlabs/pyRevit](https://github.com/pyrevitlabs/pyRevit) | GPL-3.0 ([LICENSE.txt](https://github.com/pyrevitlabs/pyRevit/blob/develop/LICENSE.txt)); `licenses/` lists about 40 bundled third-party licenses | 4,418 files; 1,247 `.py` (502 in `extensions/`, 483 vendored in `site-packages/`, 223 in `pyrevitlib/`), 533 `.cs`, 495 `.xaml`, 444 `.yaml` bundle files, 17 `.dyn`, 55 `.dll`; `v7.0.0` on 2026-10-06 | 1,456 / 2,296 | Largest Revit-automation corpus with real review history. Copyleft: index-only. Tests need a Revit host, so nothing executes in WSL2. No units or design-code content |
| [DynamoDS/Dynamo](https://github.com/DynamoDS/Dynamo) | Apache-2.0 | C# 21.5 MB (29.6 MB of HTML is documentation); `v4.3.0` on 2026-10-16; NUnit projects present | 10,034 / 4,272 | Permissive and deeply reviewed, but it is the visual-programming runtime, not engineering logic |
| [DynamoDS/DynamoRevit](https://github.com/DynamoDS/DynamoRevit) | Apache-2.0 | repo 996 MB; last push 2026-11-05 | 2,249 / 908 | Revit nodes for Dynamo in C#, with `.dyn` test graphs [count unverified]. Best permissive Revit/Dynamo slice |
| [DynamoDS/DynamoSamples](https://github.com/DynamoDS/DynamoSamples) | MIT | repo 219 KB; last push 2025-12-15 | not measured | Small permissive sample of custom nodes |
| [jeremytammik/RevitSdkSamples](https://github.com/jeremytammik/RevitSdkSamples) | LICENSE says MIT, "Copyright (c) 2019 Jeremy Tammik"; the README says the content is "the official Revit SDK ... installed from REVIT_2020_SDK.msi" | repo 1.85 GB; last push 2024-12-12 | no PR history | Provenance risk: an individual's MIT notice over Autodesk-authored SDK samples. The Revit SDK's own license terms were not located [unverified]. Exclude from (b) and (c) |
| [jeremytammik/the_building_coder_samples](https://github.com/jeremytammik/the_building_coder_samples) | MIT | repo 3.4 MB; last push 2025-05-04 | not measured | The author's own Revit API samples (C#). Fine as a permissive index slice; not a PR-replay source |
| [Autodesk/revit-ifc](https://github.com/Autodesk/revit-ifc) | No LICENSE file (GitHub reports none); README states "Library General Public License version 2.0 (LGPLv2)" and that a bundled proprietary DLL is under the Autodesk Terms of Use | C#; last push 2026-10-30 | not measured | Unclear-license screen: exclude |
| [ErikFrits/EF-Tools](https://github.com/ErikFrits/EF-Tools), [CyrilWaechter/pyRevitMEP](https://github.com/CyrilWaechter/pyRevitMEP) | GPL-3.0 | small pyRevit extensions | not measured | Index-only; thin history |
| [gtalarico/revitpythonwrapper](https://github.com/gtalarico/revitpythonwrapper) | No LICENSE file | last push 2024-05-09 | not measured | Exclude |
| [luanshixia/AutoCADCodePack](https://github.com/luanshixia/AutoCADCodePack) | MIT | C#; 567 stars; last push 2024-05-26 | not measured | Permissive AutoCAD .NET helper library; dormant |
| [wtertinek/Linq2Acad](https://github.com/wtertinek/Linq2Acad), [gileCAD/Gile.AutoCAD.Extension](https://github.com/gileCAD/Gile.AutoCAD.Extension), [ADN-DevTech/MgdDbg](https://github.com/ADN-DevTech/MgdDbg) | MIT | small C# libraries | not measured | Permissive AutoCAD .NET slices |
| [ADN-DevTech/AutoCADDotnetTrainingMaterial](https://github.com/ADN-DevTech/AutoCADDotnetTrainingMaterial), [ADN-DevTech/Civil3DSnoop](https://github.com/ADN-DevTech/Civil3DSnoop) | No license | — | — | Exclude |
| [Autodesk/civilconnection](https://github.com/Autodesk/civilconnection) | Apache-2.0 per [LICENSING.md](https://github.com/Autodesk/civilconnection/blob/master/LICENSING.md) (GitHub reports none because the file is not named LICENSE) | C#; last push 2022-12-01 | not measured | Civil 3D to Revit via Dynamo; dormant |
| [mzjensen/Camber](https://github.com/mzjensen/Camber) | BSD-3-Clause | C#; last push 2025-06-02 | not measured | Dynamo package for Civil 3D; the best permissive Civil 3D slice |
| [shtirlitsDva/Autocad-Civil3d-Tools](https://github.com/shtirlitsDva/Autocad-Civil3d-Tools) | GPL-3.0 | C#; last push 2026-11-03 | not measured | Active but copyleft |
| [Autodesk-AutoCAD/AutoLispExt](https://github.com/Autodesk-AutoCAD/AutoLispExt) | Apache-2.0 | last push 2026-05-27 | not measured | The VS Code AutoLISP extension; contains LISP sources. [dtgoitia/civil-autolisp](https://github.com/dtgoitia/civil-autolisp) is MIT but last pushed 2017. Other AutoLISP collections found ([jdsandifer/AutoLISP](https://github.com/jdsandifer/AutoLISP), [alexeispirit/AutoCAD-Utils](https://github.com/alexeispirit/AutoCAD-Utils)) carry no license: exclude |
| Fusion: [AutodeskFusion360/Fusion360DevTools](https://github.com/AutodeskFusion360/Fusion360DevTools), [FusionMCPSample](https://github.com/AutodeskFusion360/FusionMCPSample) (MIT); [thomasa88/ParametricText](https://github.com/thomasa88/ParametricText) (MIT); [TimPaterson/Fusion360-Batch-Post](https://github.com/TimPaterson/Fusion360-Batch-Post) (Unlicense) | as stated | small Python add-ins | not measured | Several official samples in the same organization have no license (`ParameterIO_Python`, `SketchChecker_Python`, `DXFSplineToPolyline_Python`, `SpurGear`): exclude those |
| SolidWorks: [xarial/codestack](https://github.com/xarial/codestack), [xarial/xcad](https://github.com/xarial/xcad) | MIT | codestack: VBA and C# macro library, 391 stars, last push 2026-05-07 | not measured | Best permissive SolidWorks API source. [angelsix/solidworks-api](https://github.com/angelsix/solidworks-api) is unclassified by GitHub: not checked |
| [OpenSees/OpenSees](https://github.com/OpenSees/OpenSees) | Custom UC Regents license, not OSI, no SPDX id ([COPYRIGHT](https://github.com/OpenSees/OpenSees/blob/master/COPYRIGHT)) | C++ 45.5 MB, C 6.0 MB, Fortran 4.6 MB, Tcl 1.2 MB; `v3.8.0` on 2026-02-18 | 1,156 / 444 | Fails the screen (see section 2) |
| [zhuminjie/OpenSeesPy](https://github.com/zhuminjie/OpenSeesPy) | Same COPYRIGHT file; docs: "OpenSeesPy is free for research, education, and internal use"; commercial redistribution needs a license ([openseespydoc](https://openseespydoc.readthedocs.io/), version 3.8.0.0) | last push 2026-10-28 | 19 / 148 | Fails the screen |

### 2. Hard screens applied

| Screen | Result |
| --- | --- |
| No clear license | Excluded: Autodesk/revit-ifc (no LICENSE file), gtalarico/revitpythonwrapper, ADN-DevTech/AutoCADDotnetTrainingMaterial, ADN-DevTech/Civil3DSnoop, the unlicensed AutodeskFusion360 samples, jdsandifer/AutoLISP, alexeispirit/AutoCAD-Utils, DynamoDS/DynamoPrimer (no license reported) |
| Terms forbid redistributing derived excerpts | Excluded: OpenSees and OpenSeesPy (distribution limited to noncommercial educational, research and non-profit entities; everyone else internal use only). Excluded for derivatives: anything under CC BY-ND 4.0, which covers the IFC specification repository ([IFC4.x-development LICENSE.md](https://github.com/buildingSMART/IFC4.x-development/blob/ifc4.3-main/LICENSE.md)), [buildingSMART/IDS](https://github.com/buildingSMART/IDS/blob/development/LICENSE) and [IFC4.x-specification-models](https://github.com/buildingSMART/IFC4.x-specification-models) (README: "All Rights reserved until formal release") |
| Uncertain provenance | Flagged: jeremytammik/RevitSdkSamples (MIT notice by a third party over Autodesk SDK content); anaStruct (LGPL vs GPL conflict between GitHub metadata and `pyproject.toml`) |

OpenSees detail. The grant has two limbs: (a) "use, reproduction, modification, and distribution ... by educational, research, and non-profit entities for noncommercial purposes only" and (b) "use, reproduction and modification of this software by other entities for internal purposes only". A portfolio with commercial use in view is not safely inside limb (a), and limb (b) grants no distribution right. A forum post reports that UC Berkeley extended its commercial license to project-based use in August 2022 ([OpenSees community forum](https://opensees.berkeley.edu/community/viewtopic.php?p=123785)); that is a user's account, not an official document [unverified].

### 3. Permitted uses by license class

Use (a) = index for a public RAG demo with attribution, fetched by manifest at a pinned commit, nothing vendored. Use (b) = publish derived Q&A or evaluation sets that contain excerpts. Use (c) = fine-tune and publish adapters or datasets.

| License class | Candidates | (a) Index for public demo | (b) Publish sets with excerpts | (c) Fine-tune and publish | Reasoning from the license text |
| --- | --- | --- | --- | --- | --- |
| MIT, BSD-3-Clause, Unlicense | Blueprints, Pynite, section-properties, concrete-properties, COMPAS, ezdxf, That Open components, AutoCADCodePack, codestack, Camber | Yes | Yes: ship the upstream LICENSE text and a per-record provenance field (repo, commit, path, lines) | Dataset: yes, same conditions. Adapter: yes, with attribution in the model card | MIT's only condition is keeping the copyright and permission notice with copies or substantial portions ([Blueprints LICENSE](https://github.com/Blueprints-org/blueprints/blob/main/LICENSE)) |
| Apache-2.0 | structuralcodes, Dynamo, DynamoRevit, specklepy, AutoLispExt, civilconnection | Yes | Yes: include a copy of the license, keep notices, state changes, carry any NOTICE file | Same as MIT, plus the NOTICE conditions for the dataset | §4(a) to (d) of the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt): give recipients the license, mark modified files, retain notices, reproduce NOTICE attributions |
| CC BY 4.0 (data) | buildingSMART Certification-datasets, QUDT, BIPM SI Brochure | Yes | Yes, with credit and an indication of changes | Yes, with credit | Stated in each source's license ([Certification-datasets LICENSE](https://github.com/buildingSMART/Certification-datasets/blob/main/LICENSE)) |
| MPL-2.0, CDDL-1.0 (file-level copyleft) | web-ifc, xBIM Essentials | Yes | Possible but awkward: excerpts of covered files stay under MPL/CDDL, so the set needs per-record licenses | Dataset: only with per-record licenses. Adapter: unsettled | [MPL-2.0](https://www.mozilla.org/en-US/MPL/2.0/) §3.1: source-form distribution "must be under the terms of this License"; §3.3 allows a larger work under other terms if the covered files keep theirs |
| LGPL-3.0, GPL-3.0 (copyleft) | IfcOpenShell (LGPL parts), BHoM, eurocodepy, anaStruct, pyRevit, Bonsai, EF-Tools | Yes: indexing on your own machine conveys nothing, and a hosted demo that only answers questions is "mere interaction with a user through a computer network, with no transfer of a copy" (GPL-3.0 §0). Showing retrieved source excerpts does transfer a partial copy, so each excerpt must carry its license id and source link | Only as a separately licensed GPL/LGPL part of an aggregate; never merged into a permissively licensed set | Dataset: as (b). Adapter: unsettled; treat as no | GPL-3.0 §5, last paragraph: inclusion of a covered work in an "aggregate" "does not cause this License to apply to the other parts" (text read from [IfcOpenShell COPYING](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/COPYING)) |
| AGPL-3.0 | ladybug, pycba, BIMserver, IfcOpenShell `opencdeserver` | Technically possible: §13 is triggered by running a modified version of the Program for remote users, and a RAG index is not a modified version. Excluded by conservative policy | No | No | AGPL-3.0 §13 ([text](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/opencdeserver/LICENSE)): "if you modify the Program, your modified version must prominently offer all users interacting with it remotely ... the Corresponding Source" |
| CC BY-ND 4.0 | IFC specification, IDS, IFC specification models | Whole unmodified files only, with credit | No: a derived Q&A set is modified material and may not be distributed | No | License summary in the repository: "If you remix, transform, or build upon the material, you may not distribute the modified material" |
| Source-available, custom noncommercial | OpenSees, OpenSeesPy; Speckle EE directories; any vendor EULA (the Unity Companion License and Epic's EULA belong to the `corpora-ms` brief and fall in this class) | No in public. Private local use only | No | No | No public distribution right for a commercial or individual user (section 2) |
| Vendor "free to use" samples, no license file | Unlicensed Autodesk samples; Autodesk sample `.rvt`/`.dwg` models (terms not located [unverified]) | No: link to them, never fetch into a public index | No | No | Without a license, default copyright applies; GitHub's terms only let other users view and fork on GitHub (ToS D.5) |

What is settled, what is not:

- **Settled.** License conditions bind any redistribution of verbatim excerpts. Works of the US Government have no copyright in the US ([17 U.S.C. §105(a)](https://www.law.cornell.edu/uscode/text/17/105)). Copyright does not extend "to any idea, procedure, process, system" ([17 U.S.C. §102(b)](https://www.law.cornell.edu/uscode/text/17/102)), so a formula, a clause number or a single tabulated value is not itself protected expression in the US.
- **Not settled: is a fine-tuned model or adapter a derivative work of its training data, and does copyleft reach it?** No court has held that a model trained on GPL code must be GPL ([terms.law, December 2025](https://terms.law/2025/12/05/training-on-open-source-code-what-gpl-mit-and-other-licenses-actually-say-about-ai/), secondary source). In *Doe v. GitHub* the Ninth Circuit on 2026-09-16 affirmed dismissal of the DMCA §1202(b) claim on the output theory and did not reach whether training itself violates §1202(b) ([Ropes & Gray](https://www.ropesgray.com/en/insights/alerts/2026/09/ninth-circuit-rules-generative-ai-outputs-are-not-stripped-copies-under-the-dmca), [Gibson Dunn](https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/)).
- **Not settled: is training fair use?** District courts split on their facts in 2025: *Bartz v. Anthropic* and *Kadrey v. Meta* found training fair use; *Thomson Reuters v. Ross* did not ([OSU Libraries, March 2026](https://library.osu.edu/site/copyright/2026/03/20/fair-use-and-artificial-intelligence-2026-update/), secondary). The Third Circuit heard the *Ross* interlocutory appeal on 2026-06-11 ([Business Law Today](https://businesslawtoday.org/?p=36581)) and affirmed on 2026-09-29 (No. 25-2153): the headnotes are protectable and copying them to train a competing legal-research tool was not fair use. It is reported as the first federal appellate ruling on fair use in AI training; the opinion was issued under seal pending redactions and its text was not read for this brief ([Haynes Boone](https://www.haynesboone.com/news/alerts/third-circuit-rejects-fair-use-for-rosss-copying-of-westlaw-headnotes), [IPWatchdog](https://ipwatchdog.com/2026/09/30/third-circuit-affirms-revised-fair-use-ruling-against-ross-ai-legal-research-platform-in-sealed-opinion/); both secondary). The ruling concerns unlicensed copying for a competing product, so the general question stays open, but no design here should lean on fair use for training. It supports rules 2 and 5 of the policy below and changes neither. The US Copyright Office's Part 3 report (pre-publication, 2025-05-09) calls the question fact-specific; no final version was found ([Wiley](https://www.wiley.law/alert-Copyright-Office-Issues-Key-Guidance-on-Fair-Use-in-Generative-AI-Training)).
- **Not settled: PR and issue text.** GitHub's Terms of Service (effective 2026-04-27) say content added "to a repository containing notice of a license" is licensed under that license (D.6), and that making a repository public grants other users a license "to use, display, perform" content through GitHub and to fork it (D.5) ([GitHub ToS](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service)). Whether a review comment is content added "to a repository" is not stated. GitHub's Acceptable Use Policies §7 permit researchers to use "public, non-personal information from the Service for research purposes" if resulting publications are open access ([GitHub AUP](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies)).

Conservative policy (PROPOSED):

1. Tier 1 (permissive, CC BY): all three uses, with a `THIRD_PARTY.md`, the upstream license files, and per-record provenance.
2. Tier 2 (MPL, CDDL, LGPL, GPL): use (a) only, fetched by manifest. Demo output may quote short excerpts with the license id and a link. No published datasets, no fine-tuning.
3. Tier 3 (AGPL, CC BY-ND, source-available, custom, no license, vendor sample terms): not in any public artifact.
4. Published evaluation records store code diffs (covered by the repository license) and Chad's own labels. They store PR and issue numbers and URLs, not the text of other people's comments, and no usernames or emails.
5. Fine-tuning (workbook P3-02 and P4-06 belong to other briefs, but the rule is shared): Tier 1 sources only; the model card lists every source repository, commit and license.

### 4. PR history ranked for a PR Review Bot

Ranking criterion: merged-PR volume, share of PRs with human review, and the presence of numeric, unit or clause-relevant changes.

| Rank | Repository | Merged PRs | Review signal | Numeric / units / standards PRs | License tier |
| --- | --- | --- | --- | --- | --- |
| 1 | Blueprints | 644 (446 non-bot) | 478 merged PRs have an approving review; 262 have more than 3 comments | Many (list below) | 1 |
| 2 | structuralcodes | 203 | 134 with an approving review; sampled fix PRs had 0 inline review comments | Many: 69 "fix" PRs, largely numeric | 1 |
| 3 | IfcOpenShell | 1,836 | not sampled beyond #9281 (0 comments) | 27 merged PRs with "unit" in the title | 2 |
| 4 | section-properties | 304 | not sampled | Numeric, no clause content | 1 |
| 5 | concrete-properties | 75 | #147 had 3 comments | AS3600/NZS3101 factors and units | 1 |
| 6 | Pynite | 103 | not sampled | FEA fixes; many dependency bumps | 1 |
| 7 | anaStruct | 265 | #469 had 2 comments | A few unit fixes | 2 |
| 8 | Dynamo, DynamoRevit, pyRevit, web-ifc, COMPAS | 10,034 / 2,249 / 1,456 / 1,436 / 743 | not sampled | Little or none | 1 / 1 / 2 / 2 / 1 |

Concrete PRs that make the standards-compliance sub-agent demonstrable (all merged):

| PR | Date | What changed | Size | Why it is useful |
| --- | --- | --- | --- | --- |
| [Blueprints #1050](https://github.com/Blueprints-org/blueprints/pull/1050) | 2026-06-01 | `HEM280` row in `HEM_PROFILES_DATABASE`: two values `39` corrected to `33` (issue #1049 "wrong data steel profiles") | 1 file, +1/−1 | A wrong tabulated section value; reversing it is a perfect seeded defect |
| [Blueprints #1087](https://github.com/Blueprints-org/blueprints/pull/1087) | 2026-08-01 | "allow negative sigma_n in EN 1992-1-1 formula 6.25" | 2 files, +41/−5; 1 review comment | Input-validity rule tied to a named formula |
| [Blueprints #1093](https://github.com/Blueprints-org/blueprints/pull/1093) | 2026-07-29 | "Feature units concrete ch8" | 55 files, +1101/−205; 6 review comments | Large unit-annotation change; tests review scaling |
| Blueprints #942, #829, #712 | 2025-08 to 2026-01 | Corrosion and corner-radius geometry corrections in steel profiles | not sampled | Geometric numeric logic |
| [structuralcodes #307](https://github.com/fib-international/structuralcodes/pull/307) | 2026-01-07 | "use fck when deriving the ultimate strain for sargin in ConcreteEc2_2004" | 2 files, +28/−2 | Wrong material parameter in a code formula, with a test |
| [structuralcodes #265](https://github.com/fib-international/structuralcodes/pull/265) | 2025-09-19 | `k_sargin` "computed using fcd and not fcm" | 4 files, +64/−82 | Design value vs mean value: a classic code-compliance error |
| [structuralcodes #285](https://github.com/fib-international/structuralcodes/pull/285) | 2025-09-29 | "make sure VRdc according to EC2-2004 is non-negative" | 2 files, +24/−2 | Bound check on a code resistance |
| [structuralcodes #323](https://github.com/fib-international/structuralcodes/pull/323) | 2026-03-09 | Docs: return unit of `vrdc` (issue #322: "incorrectly documented as MPa") | not sampled | Unit mismatch between docstring and code |
| [concrete-properties #147](https://github.com/robbievanleeuwen/concrete-properties/pull/147) | 2024-11-27 | "Fix NZ code density units" | 5 files, +45/−36 | Units error inside a design-code module |
| [IfcOpenShell #9281](https://github.com/IfcOpenShell/IfcOpenShell/pull/9281) | 2026-08-09 | "raise SI prefix to the length exponent in calculate_unit_scale for prefixed SQUARE_METRE/CUBIC_METRE" | 2 files, +48/−1 | Unit-scale bug for prefixed area and volume units, with a regression test |
| IfcOpenShell #9285, #8481, #8282 | 2026-07 to 2026-08 | Length-unit conversion error; double unit conversion; precision scaling on unit conversion | not sampled | IFC unit handling |
| [anaStruct #469](https://github.com/anastruct/anaStruct/pull/469) | 2026-10-24 | "Fix incorrect unit label for HEA/IPE section properties" | 1 file, +2/−2 | Label-only unit defect |

Observation that drives the evaluation design: review discussion on these PRs is short (0 to 6 inline review comments in the sample). The reliable ground truth is the fix diff and its test, not what a human reviewer wrote.

### 5. Design-code reference material

What cannot be used: the text, tables and figures of the Eurocodes. "It is CEN and its members who own the copyright exploitation rights on the Eurocodes" ([JRC Eurocodes FAQ](https://eurocodes.jrc.ec.europa.eu/faq)); the second-generation parts were due to be distributed to national standards bodies "no later than 30 March 2026", with national publication due by 2027-09-30 ([JRC status page](https://eurocodes.jrc.ec.europa.eu/2nd-generation/road-second-generation-eurocodes-where-are-we)). The FAQ sends users to CEN's member bodies for copies; that those bodies charge for them is not stated on either page [unverified]. The US model codes and standards (ICC, ASCE, AISC, ACI, AASHTO) are likewise sold by their publishers [not individually verified].

Case law is narrower than it is often described:

- *ASTM v. Public.Resource.Org*, 82 F.4th 1262 (D.C. Cir. 2023): non-commercial posting of standards that have been incorporated by reference into law is fair use ([Justia](https://law.justia.com/cases/federal/appellate-courts/cadc/22-7063/22-7063-2023-09-12.html)) [the Justia page returned HTTP 403 to the fact-checker: the reporter citation and the "non-commercial" qualifier are unverified; the fair-use holding is confirmed by the EFF post cited below]. It is fact-specific, turns on non-commercial use and incorporation into law, and does not put code text in the public domain. In *ASTM v. UpCodes* a for-profit republisher also prevailed at the preliminary-injunction stage: the district court denied the injunction (E.D. Pa., 2024-10-02; [Tushnet blog](https://tushnet.com/2024/10/16/for-profit-company-can-republish-astm-standards-incorporated-by-reference-into-law/)) and the Third Circuit affirmed on 2026-04-07, finding that publishing standards incorporated by reference into law is likely fair use ([LawSites](https://www.lawnext.com/2026/04/third-circuit-rules-that-upcodes-publication-of-incorporated-building-standards-is-likely-fair-use.html), [EFF](https://www.eff.org/deeplinks/2026/04/another-court-rules-copyright-cant-stop-people-reading-and-speaking-law); both secondary; the Copyright Office fair-use index files it as 172 F.4th 253, text not read). It is not a final merits judgment, and like the D.C. Circuit case it reaches only standards that a US jurisdiction has incorporated into law, which the Eurocodes are not, so option D below is unchanged. The status of *ICC v. UpCodes* in New York was not confirmed [unverified].
- CJEU, C-588/21 P (2024-03-05): the Commission had to grant access to four harmonised standards because an overriding public interest outweighed CEN's copyright ([Morrison Foerster summary](https://www.mofo.com/resources/news/240305-morrison-foerster-and-fp-logue-achieve-full-reset), [OJ C/2024/2900](https://eur-lex.europa.eu/eli/C/2024/2900/oj/eng)). It is an access-to-documents ruling about four standards; it grants no license to republish the Eurocodes.

What can lawfully be used in a public portfolio:

| Material | Terms | Use |
| --- | --- | --- |
| Clause identifiers: document, edition, clause or formula number (for example "EN 1992-1-1:2004 art.3.1.2(6), formula (3.1)") | Facts; not protected expression (17 U.S.C. §102(b)) | The citation target the sub-agent reports |
| Formula implementations with clause labels in Blueprints (MIT) and structuralcodes (Apache-2.0); AS 3600 and NZS 3101 modules in concreteproperties (MIT) | Tier 1 | The executable form of the rule; the sub-agent's check calls or compares against these |
| [BIPM SI Brochure](https://www.bipm.org/en/publications/si-brochure), 9th edition (2019), text updated 2026 | CC BY 4.0 | Unit definitions, prefixes, derived-unit relations |
| [NIST SP 811](https://www.nist.gov/pml/special-publication-811), Guide for the Use of the SI, 2008 edition | US Government work; the page itself does not state a status [unverified] | Conversion factors and unit-style rules |
| [QUDT](https://github.com/qudt/qudt-public-repo) | CC BY 4.0 | Machine-readable unit and dimension tables |
| [pint](https://github.com/hgrecco/pint) default unit registry | BSD-style text ("Redistribution and use in source and binary forms ... permitted"); GitHub cannot classify it | Runtime unit checking |
| US federal design criteria (Unified Facilities Criteria, USACE engineer manuals, FHWA manuals) | US Government works under §105(a); individual documents may embed third-party material by permission [unverified per document] | A real "design-code-like" PDF corpus for retrieval, if one is wanted (also a candidate corpus for P2-02) |
| A short "house standard" written by Chad (unit conventions, required clause-citation format, a factor table taken from a Tier 1 library with attribution) | Chad's own work | The policy the bot enforces in the demo; avoids every copyright question |

Open libraries that already encode code formulas with clause references:

| Library | License | Codes | How the reference is carried |
| --- | --- | --- | --- |
| Blueprints | MIT | EN 1992-1-1:2004, EN 1992-2:2005, FprEN 1992-1-1:2023, EN 1993-1-1 (2005, 2022), EN 1993-1-8:2005, EN 1993-1-9:2005, EN 1993-5:2007, EN 1995-1-1 (2004, 2023, 2025), EN 338:2016, NEN 9997-1+C2:2017, CUR 228 ([codes tree](https://github.com/Blueprints-org/blueprints/tree/main/blueprints/codes)) | One class per formula; file `formula_3_1.py`; `label` and `source_document` attributes; article number in the docstring; LaTeX rendering |
| structuralcodes | Apache-2.0 | EC2 2004, EC2 2023, fib Model Code 2010 and 2020 ([codes tree](https://github.com/fib-international/structuralcodes/tree/main/structuralcodes/codes)) | Functions grouped by code module; equation references in docstrings (for example "Defined in EN 1992-1-1 (2005), Eq. (6.2)." in [`codes/ec2_2004/shear.py`](https://github.com/fib-international/structuralcodes/blob/main/structuralcodes/codes/ec2_2004/shear.py)) |
| concreteproperties | MIT | AS 3600, NZS 3101 | `design_codes/as3600.py`, `nzs3101.py` |
| eurocodepy | LGPL-3.0-or-later | Eurocodes | Tier 2: index-only |
| Pynite | MIT | AISC P-Delta benchmark problems in tests | Benchmark numbers, not clause checks |

No comparable permissive, actively reviewed library was found for US codes (AISC 360, ACI 318, ASCE 7): GitHub repository searches for those terms returned only small, stale or unlicensed repositories. The demo's design code is therefore a Eurocode, referenced by clause number.

### 6. Fork with replayed PRs, sandbox with seeded defects, or both

Facts that constrain the choice:

- A PR's head commit can be fetched from the upstream repository with `git fetch origin pull/ID/head:BRANCH_NAME`; the remote `refs/pull/` namespace is read-only ([GitHub Docs](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally)). Replay therefore means: mirror the repository, push base and head as branches, open a new PR in the mirror.
- Review comments do not transfer and, per section 3, should not be copied.
- Commits and PR bodies that mention `#123` or `@user` inside a GitHub fork network may create cross-references or notifications on the upstream project [unverified; the autolink documentation does not address forks]. A standalone mirror (a new repository pushed from a clone, not created with the Fork button) avoids the question.
- Most merged PRs contain no defect, so replaying history alone measures false positives well and recall poorly.

See option table C below; the recommendation is both, with the scored set built from reversed fix PRs.

## Options and trade-offs

### A. Primary AEC corpus

| Option | Solo developer, 30 h for P4-05 | On-prem enterprise buyer |
| --- | --- | --- |
| Blueprints (MIT), optionally with structuralcodes (Apache-2.0) | Pure Python 3.12, pytest runs in WSL2, no vendor software, every use permitted. Standards content is native, so the sub-agent has real work. Not a Revit/AutoCAD codebase | Shows the thing a structural firm fears most (a wrong factor, unit or clause) being caught. Eurocode rather than US codes; a US buyer has to map it to AISC/ACI |
| IfcOpenShell `ifcopenshell-python` (LGPL) | Large (866 files), copyleft limits published artifacts to index-only, unit PRs exist but no design code | IFC is the open exchange format buyers recognize; shows BIM data handling |
| pyRevit (GPL-3.0) or DynamoRevit (Apache-2.0) | Matches HANDOFF.md §4 wording. Nothing executes without Revit on the Windows host; no numeric or code content, so the standards sub-agent would be demonstrated on synthetic changes only | Recognizable to any Revit shop; closest to the scripts a firm actually owns |
| Chad-authored AEC sample repository | Full control and no license questions, but writing a credible codebase plus history costs more than the 12 h of P1-06 | Looks like a toy unless it is substantial |

### B. Copyleft and restricted sources

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Exclude everything that is not permissive | Simplest rule; loses IfcOpenShell (the best IFC and unit-PR source) | Cleanest story: "nothing copyleft touched the model" |
| Three tiers: permissive = all uses; copyleft = index-only by manifest; restricted = excluded | One manifest field (`tier`) and one check in the ingestion script; keeps IFC coverage | Mirrors what a firm must do with its own mixed-license dependencies; the tiering itself is a governance feature |
| Use copyleft fully, publishing GPL-licensed dataset parts as an aggregate | Defensible for datasets but adds per-record license plumbing and leaves the adapter question open | Raises questions in procurement review |

### C. Where the bot is demonstrated and scored

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Replay historical PRs on a mirror | Cheap to set up (fetch `pull/N/head`); ground truth is weak because most PRs are clean and review text is thin | Realistic: real diffs from a real engineering library |
| Purpose-built sandbox with hand-seeded defects | Exact ground truth and deterministic scoring; authoring realistic defects takes hours | Can look staged |
| Both: scored set = reversed historical fix PRs + a few hand-seeded mutations + clean merged PRs as negatives; live demo = 5 to 10 replayed real PRs | About 6 to 8 h to build roughly 30 cases (estimate); ground truth comes from history, so little authoring | Real defects that really shipped, measured recall and false-positive rate, plus a live run |

### D. Design-code reference for the standards-check

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Index purchased code text privately; publish nothing | Depends on the purchase terms [unverified per publisher]; cannot be shown or evaluated publicly | This is what the buyer will do on-prem with its own licensed copies |
| Clause identifiers + formulas from Tier 1 libraries + SI references + a Chad-written house standard | No copyright exposure; everything is reproducible from the manifest | Demonstrates the mechanism; the buyer plugs in its own licensed standards |
| US Government design criteria (UFC, USACE, FHWA) as the retrievable document set | Free and public; needs per-document checking for embedded third-party content | Familiar to US federal-work firms |

### E. How corpora are delivered

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Manifest (`repo`, `commit`, `license`, `tier`, `paths`, `sha256`) and a fetch script; nothing vendored | One small script; reproducible; no redistribution by Chad's repositories | Auditable provenance, which the gateway's audit trail can reference |
| Git submodules | Zero code; awkward for partial paths and for data files | Familiar, less explicit about license |
| Vendored copies | Simplest to run offline; redistributes third-party code and bloats the repository | Fine privately, poor in a public portfolio |

## Recommended defaults

All PROPOSED, for Chad to accept or reject.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| Primary corpus | Blueprints at `v0.8.0` (MIT) | Only candidate with clause-labelled numeric code, a tested Python codebase and 644 merged PRs under a license that permits all three uses |
| Backup / second repository | structuralcodes at `v0.7.3` (Apache-2.0) | Same shape, different authorship and codes; rich in numeric fix PRs |
| Stress-test set | `src/ifcopenshell-python` (index-only) plus DynamoRevit, AutoCADCodePack and codestack slices | Covers IFC, `.dyn`, C#, VBA and the vendor names in HANDOFF.md §3 without making the project depend on them |
| OpenSees | Exclude as a corpus; allow only as an installed tool driven by Chad's own scripts | Its license grants no public redistribution to a commercial or individual user |
| License policy | Three tiers (option B, row 2) | Keeps IFC coverage with one manifest field; no published copyleft or restricted material |
| PR and issue text | Store numbers and URLs, not comment text or usernames | Third-party comment licensing is unclear; avoids personal data |
| Evaluation and demo | Both (option C, row 3), on a standalone mirror, not a GitHub fork | Measured recall and false positives from real historical defects; no upstream side effects |
| Design-code reference | Clause identifiers + Tier 1 library formulas + SI Brochure + a house standard (option D, row 2) | Zero code text in any public artifact |
| Delivery | Manifest and fetch script, pinned commits (option E, row 1) | Matches "fetched by manifest at a pinned commit, no vendoring" and gives the audit trail something to cite |
| Sample data | Certification-datasets (IFC), ezdxf examples (DXF), SI Brochure and QUDT (units), Tier 1 test suites (expected values) | All CC BY 4.0, MIT or Apache-2.0 |

Public sample data files needed as ground truth:

| Data | Source | License | Notes |
| --- | --- | --- | --- |
| IFC 2x3 TC1, IFC4 ADD2 TC1, IFC 4.3 ADD2 sample models | [buildingSMART/Certification-datasets](https://github.com/buildingSMART/Certification-datasets) | CC BY 4.0 (LICENSE file) | Formerly `Sample-Test-Files`; the old name redirects here |
| Community IFC models | [buildingsmart-community/Community-Sample-Test-Files](https://github.com/buildingsmart-community/Community-Sample-Test-Files) | README says contributions are published under CC BY 4.0; there is no LICENSE file | Use only folders whose own README names the author; otherwise skip |
| IFC unit and parsing fixtures (195 files) | `src/ifcopenshell-python/test` in IfcOpenShell | LGPL-3.0-or-later (repository license) | Tier 2: fetch by manifest, do not republish |
| DXF drawings (102 files) | [mozman/ezdxf](https://github.com/mozman/ezdxf) | MIT | Per-file provenance inside the repository not checked [unverified] |
| Unit definitions | BIPM SI Brochure; QUDT | CC BY 4.0 | — |
| Steel section dimensions | Blueprints `structural_sections/steel/standard_profiles` | MIT | The table PR #1050 corrected |
| Expected numeric results for Eurocode formulas | Blueprints `tests/` (644 files), structuralcodes `tests/` (60 files) | MIT, Apache-2.0 | The eval harness can assert against these |
| Frame-analysis benchmarks | Pynite `Testing/test_AISC_PDelta_benchmarks.py` | MIT | Benchmark values as test assertions |
| Structural model scripts for OpenSees | Chad's own | Chad's choice | Upstream example models are under the UC Regents license: do not copy |

## Risks, gotchas and unknowns

- **Corpus fit.** A structural code-check library (with a Eurocode basis) may prove a weak fit as the AEC corpus for a US-facing PR Review Bot. Fallback: keep Blueprints for the scored evaluation and lead the demo with the DynamoRevit slice.
- **Eurocode, not US codes.** No permissive, reviewed US-code library was found. A US buyer sees EN clause numbers. Mitigation: the house standard and the clause-citation mechanism are code-agnostic; say so in the demo.
- **Blueprints is pre-1.0** (`v0.8.0`) and moves fast. Pin the commit; do not track `main`.
- **Blueprints' own position relative to CEN copyright is untested.** It implements formulas and tabulates values (for example EN 338 strength classes) and labels them by clause. Formulas and individual values are not protected expression in the US; EU database-right exposure for whole tables was not researched [unverified]. The risk sits with the upstream project, but a takedown there would affect how a pinned mirror looks.
- **Python 3.12+ is required** by Blueprints and concreteproperties; structuralcodes and Pynite need 3.11+. Confirm the WSL2 environment before Gate 1.
- **Review text is thin.** Any metric defined as "agreement with the human reviewer" will be starved of data. Define metrics against the fix diff.
- **Fork-network side effects** on upstream (cross-references, mentions) are unverified; using a standalone mirror removes the risk regardless.
- **GitHub search rate limit:** the search API returned "API rate limit exceeded" during this research at roughly 30 requests per minute for an authenticated user. A replay harness that mines PRs must cache API results.
- **anaStruct license conflict** (LGPL-3.0 on GitHub, GPL-3.0-or-later in `pyproject.toml`): treat as GPL until upstream clarifies.
- **RevitSdkSamples** carries a third party's MIT notice over Autodesk SDK content. Keep it out of published datasets and fine-tuning.
- **Vendor sample models** (`.rvt`, `.dwg` shipped with Autodesk products) were not license-checked; whether they can be parsed at all is a question for the `engineering-formats` brief.
- **Not found out:** the Revit SDK license text; per-file provenance of the `.ifc` fixtures in web-ifc and of the `.dxf` files in ezdxf; the count of `.dyn` graphs in DynamoRevit; merged-PR counts for the small vendor-automation repositories; the unsealed text of the Third Circuit's 2026-09-29 opinion in *Thomson Reuters v. Ross*; whether a final Copyright Office Part 3 report exists; current status of *ICC v. UpCodes*; EU text-and-data-mining rules as they apply to code corpora.

## Things that contradict the plan's assumptions

1. **OpenSees is not usable as an open corpus.** HANDOFF.md §3 and §4 and the P1-06 schedule entry list it as a corpus candidate. Its UC Regents license limits distribution to noncommercial educational, research and non-profit entities and gives everyone else internal use only, so it cannot meet Gate 1's "licensed for public portfolio use". OpenSeesPy additionally requires a license for commercial applications or cloud services that import it.
2. **The vendor-automation candidates HANDOFF.md §4 names do not exercise the standards-compliance sub-agent.** The Revit, Dynamo, AutoCAD, Civil 3D, Fusion and SolidWorks repositories that are licensed and have PR history contain UI and API automation with almost no units, load factors or clause references; the largest Revit one (pyRevit) is GPL-3.0. The recommended primary corpus (Blueprints) is a structural code-check library that HANDOFF.md does not name. This is a change of corpus within the settled AEC domain, not a change to the domain or the architecture.
3. **The standards-check sub-agent's design-code reference cannot be the code text.** Eurocode text is copyrighted and distributed through CEN's national members, and nothing found makes it lawful to place it in a public repository, index or dataset. The reference has to be clause identifiers plus openly licensed implementations.
4. **Synthetic datasets built from pull-request reviews or issue threads are on weaker licensing ground than code excerpts.** GitHub's terms place repository contributions under the repository license but do not clearly do so for review and issue comments. Publishing those texts is not cleared by an MIT or Apache license on the repository.
5. **The PR evaluation set has no hours in the workbook.** P1-06 (12 h across three domains) covers selection and license checks only; P4-05 (30 h) has to absorb an estimated 6 to 8 h of case selection and labeling, or the work moves into P3-05. This compounds E-07 (the standards-check hook also has no budget line).
6. **`buildingSMART/Sample-Test-Files` no longer exists under that name.** It is now `buildingSMART/Certification-datasets` (CC BY 4.0), and the community-contributed models moved to `buildingsmart-community/Community-Sample-Test-Files`, which has no LICENSE file.

## Sources

All accessed 2026-11-05.

Repositories (license files, READMEs, trees, PR and issue counts via the GitHub REST API):

- https://github.com/Blueprints-org/blueprints — LICENSE (MIT), DISCLAIMER.md, README, pyproject.toml (version 0.8.0, Python >=3.12, pytest), file tree, `blueprints/codes/eurocode/en_1992_1_1_2004/chapter_3_materials/formula_3_1.py`, `blueprints/unit_conversion.py`, PRs #1050, #1087, #1093, PR template, PR and issue counts
- https://github.com/fib-international/structuralcodes — Apache-2.0, tree, codes modules, PRs #265, #285, #307, #323, #339, issue #322
- https://github.com/robbievanleeuwen/concrete-properties — MIT, design_codes modules, PR #147, pyproject.toml
- https://github.com/robbievanleeuwen/section-properties — MIT, tree, releases
- https://github.com/JWock82/Pynite — MIT, Testing directory, pyproject.toml, PR list
- https://github.com/anastruct/anaStruct — license metadata vs pyproject.toml, PR #469
- https://github.com/compas-dev/compas, https://github.com/pcachim/eurocodepy (LICENSE.md), https://github.com/connorferster/handcalcs, https://github.com/ccaprani/pycba, https://github.com/ladybug-tools/ladybug, https://github.com/BHoM/BHoM_Engine, https://github.com/buddyd16/Structural-Engineering — license and activity
- https://github.com/IfcOpenShell/IfcOpenShell — README license table, COPYING (GPL-3.0 text, §0 and §5), `src/bonsai/COPYING`, `src/opencdeserver/LICENSE` (AGPL-3.0 text, §13), tree, PRs #9281, #9285, #8481, #8282
- https://github.com/ThatOpen/engine_web-ifc, https://github.com/ThatOpen/engine_components, https://github.com/ThatOpen/engine_fragment — licenses, tree, counts
- https://github.com/xBimTeam/XbimEssentials — LICENCE.md (CDDL text)
- https://github.com/specklesystems/specklepy, https://github.com/specklesystems/speckle-sharp-connectors, https://github.com/specklesystems/speckle-server — licenses; speckle-server LICENSE (EE directories)
- https://github.com/mozman/ezdxf — MIT, tree (102 `.dxf`), counts
- https://github.com/FreeCAD/FreeCAD, https://github.com/opensourceBIM/BIMserver — license and size
- https://github.com/pyrevitlabs/pyRevit — LICENSE.txt (GPL-3.0), `licenses/` directory, tree, counts
- https://github.com/DynamoDS/Dynamo, https://github.com/DynamoDS/DynamoRevit, https://github.com/DynamoDS/DynamoSamples, https://github.com/DynamoDS/DynamoPrimer — licenses and counts
- https://github.com/jeremytammik/RevitSdkSamples (LICENSE, README), https://github.com/jeremytammik/the_building_coder_samples — license and provenance
- https://github.com/Autodesk/revit-ifc — README license section; no LICENSE file
- https://github.com/ErikFrits/EF-Tools, https://github.com/CyrilWaechter/pyRevitMEP, https://github.com/gtalarico/revitpythonwrapper — licenses
- https://github.com/luanshixia/AutoCADCodePack, https://github.com/wtertinek/Linq2Acad, https://github.com/gileCAD/Gile.AutoCAD.Extension, https://github.com/ADN-DevTech/MgdDbg, https://github.com/ADN-DevTech/AutoCADDotnetTrainingMaterial, https://github.com/ADN-DevTech/Civil3DSnoop — AutoCAD candidates
- https://github.com/Autodesk/civilconnection (LICENSING.md), https://github.com/mzjensen/Camber, https://github.com/shtirlitsDva/Autocad-Civil3d-Tools — Civil 3D candidates
- https://github.com/Autodesk-AutoCAD/AutoLispExt, https://github.com/dtgoitia/civil-autolisp, https://github.com/jdsandifer/AutoLISP, https://github.com/alexeispirit/AutoCAD-Utils — AutoLISP candidates
- https://github.com/AutodeskFusion360 (organization search), https://github.com/thomasa88/ParametricText, https://github.com/TimPaterson/Fusion360-Batch-Post — Fusion candidates
- https://github.com/xarial/codestack, https://github.com/xarial/xcad, https://github.com/angelsix/solidworks-api — SolidWorks candidates
- https://github.com/OpenSees/OpenSees/blob/master/COPYRIGHT, https://github.com/zhuminjie/OpenSeesPy/blob/openseespy/COPYRIGHT — UC Regents license text
- https://github.com/buildingSMART/Certification-datasets (LICENSE, README), https://github.com/buildingsmart-community/Community-Sample-Test-Files (README), https://github.com/buildingSMART/IDS (LICENSE), https://github.com/buildingSMART/IFC4.x-development (LICENSE.md), https://github.com/buildingSMART/IFC4.x-specification-models (README) — IFC data and specification terms
- https://github.com/qudt/qudt-public-repo, https://github.com/hgrecco/pint — unit resources and licenses

Documentation, licenses and law:

- https://openseespydoc.readthedocs.io/ — OpenSeesPy licensing statement, version 3.8.0.0
- https://opensees.berkeley.edu/community/viewtopic.php?p=123785 — forum report on project-based commercial licensing (unofficial; seen in search results only)
- https://www.apache.org/licenses/LICENSE-2.0.txt — §4 redistribution conditions
- https://www.mozilla.org/en-US/MPL/2.0/ — §1.4, §3.1, §3.3
- https://docs.github.com/en/site-policy/github-terms/github-terms-of-service — D.4 to D.6, effective 2026-04-27
- https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies — §7 information usage restrictions
- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally — `pull/ID/head` fetch; `refs/pull/` read-only
- https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/autolinked-references-and-urls — autolinks (does not address forks)
- https://www.law.cornell.edu/uscode/text/17/105 and https://www.law.cornell.edu/uscode/text/17/102 — US Government works; idea/expression
- https://eurocodes.jrc.ec.europa.eu/faq — Eurocode copyright ownership
- https://eurocodes.jrc.ec.europa.eu/2nd-generation/road-second-generation-eurocodes-where-are-we — second-generation timing (seen in search results only)
- https://law.justia.com/cases/federal/appellate-courts/cadc/22-7063/22-7063-2023-09-12.html — ASTM v. Public.Resource.Org, D.C. Cir. 2023 (seen in search results only)
- https://tushnet.com/2024/10/16/for-profit-company-can-republish-astm-standards-incorporated-by-reference-into-law/ — ASTM v. UpCodes, E.D. Pa. 2024, secondary (seen in search results only)
- https://www.mofo.com/resources/news/240305-morrison-foerster-and-fp-logue-achieve-full-reset and https://eur-lex.europa.eu/eli/C/2024/2900/oj/eng — CJEU C-588/21 P (seen in search results only)
- https://www.ropesgray.com/en/insights/alerts/2026/09/ninth-circuit-rules-generative-ai-outputs-are-not-stripped-copies-under-the-dmca and https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/ — Doe v. GitHub, Ninth Circuit, 2026-09-16 (seen in search results only)
- https://library.osu.edu/site/copyright/2026/03/20/fair-use-and-artificial-intelligence-2026-update/ and https://businesslawtoday.org/?p=36581 — AI-training fair-use rulings, secondary (seen in search results only)
- https://www.haynesboone.com/news/alerts/third-circuit-rejects-fair-use-for-rosss-copying-of-westlaw-headnotes and https://ipwatchdog.com/2026/09/30/third-circuit-affirms-revised-fair-use-ruling-against-ross-ai-legal-research-platform-in-sealed-opinion/ — Thomson Reuters v. Ross, Third Circuit, 2026-09-29, secondary (added by the fact-check)
- https://www.lawnext.com/2026/04/third-circuit-rules-that-upcodes-publication-of-incorporated-building-standards-is-likely-fair-use.html and https://www.eff.org/deeplinks/2026/04/another-court-rules-copyright-cant-stop-people-reading-and-speaking-law — ASTM v. UpCodes, Third Circuit, 2026-04-07, secondary (added by the fact-check)
- https://www.wiley.law/alert-Copyright-Office-Issues-Key-Guidance-on-Fair-Use-in-Generative-AI-Training — Copyright Office Part 3 pre-publication report, secondary (seen in search results only)
- https://terms.law/2025/12/05/training-on-open-source-code-what-gpl-mit-and-other-licenses-actually-say-about-ai/ — copyleft and model training, secondary (seen in search results only)
- https://www.bipm.org/en/publications/si-brochure — SI Brochure license and edition
- https://www.nist.gov/pml/special-publication-811 — NIST SP 811 edition

Local:

- workspace HANDOFF.md §1 to §4 — constraints, architecture, corpus candidates
- Planning notes (private) — datasets, synthetic-set list, P1-06, P4-05 and Gate 1 dates, discrepancies E-03 and E-07


## Verification log (2026-11-05)

Checked by opening the cited primary source on 2026-11-05. GitHub facts were re-read through the GitHub REST API (`gh api`) and from the LICENSE, README and `pyproject.toml` files in each repository; counts are from the recursive tree of the default branch and from the search API. CONFIRMED means the opened source says what the brief claims. Law-firm and blog pages are secondary sources and are marked as such.

| # | Claim | Verdict | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- | --- |
| 1 | Blueprints is MIT; `v0.8.0` published 2026-10-24; HEAD is `f5c1dd8804b4` (2026-11-03); 27 releases; 30 contributors; requires Python 3.12+; pytest 9.2.0 | CONFIRMED | https://github.com/Blueprints-org/blueprints/blob/main/LICENSE ; https://github.com/Blueprints-org/blueprints/releases/tag/v0.8.0 ; https://github.com/Blueprints-org/blueprints/blob/main/pyproject.toml (lines 6, 69) | Nothing |
| 2 | Blueprints PR history: 644 merged PRs, 451 issues, 478 merged with an approving review, 446 not from bots, 262 with more than 3 comments | CONFIRMED | GitHub search API, queries `repo:Blueprints-org/blueprints is:pr is:merged` (plus `review:approved`, `comments:>3`, bot-author exclusions) and `is:issue` | Nothing |
| 3 | Blueprints size: 1,539 files, 1,398 `.py`, 748 package / 644 under `tests/`, "452 `formula_*.py` files", "644 pytest files" | CORRECTED | Recursive tree of `main` at `f5c1dd8804b4`: 451 files match `formula_*.py` (452 only if the base class `blueprints/codes/formula.py` is counted); 644 `.py` files sit under `tests/`, 566 of them named `test_*.py` | Bottom line: 452 changed to 451; "644 pytest files" changed to "644 Python files under `tests/` (566 of them named `test_*.py`)" |
| 4 | Blueprints formula files carry a clause label (`label = "3.1"`, `source_document = EN_1992_1_1_2004`, docstring "EN 1992-1-1:2004 art.3.1.2(6) - Formula (3.1)", `MPA` / `DIMENSIONLESS` aliases); code list in the inventory | CONFIRMED | https://github.com/Blueprints-org/blueprints/blob/main/blueprints/codes/eurocode/en_1992_1_1_2004/chapter_3_materials/formula_3_1.py (lines 6, 15, 16, 25) ; https://github.com/Blueprints-org/blueprints/tree/main/blueprints/codes | Nothing |
| 5 | Blueprints PRs #1050 (HEM280, two values 39 to 33, +1/-1, issue #1049), #1087 (2 files, +41/-5, 1 review comment), #1093 (55 files, +1101/-205, 6 review comments) | CONFIRMED | https://github.com/Blueprints-org/blueprints/pull/1050/files ; https://github.com/Blueprints-org/blueprints/pull/1087 ; https://github.com/Blueprints-org/blueprints/pull/1093 | Nothing |
| 6 | structuralcodes is Apache-2.0 with no NOTICE file; `v0.7.3` on 2026-10-29; 291 files, 174 `.py` (98 package, 60 tests); 203 merged PRs, 130 issues, 69 with "fix" in the title, 134 approved; PRs #265, #285, #307, #323 and issue #322 as described; Python 3.11+ | CONFIRMED | https://github.com/fib-international/structuralcodes/blob/main/LICENSE ; https://github.com/fib-international/structuralcodes/blob/main/pyproject.toml (line 13) ; https://github.com/fib-international/structuralcodes/pull/307 ; GitHub search API | Nothing |
| 7 | structuralcodes: "framework pytest [unverified]" and "clause references in docstrings [format not inspected, unverified]" | CORRECTED | https://github.com/fib-international/structuralcodes/blob/main/makefile (line 10 installs pytest and pytest-cov) ; https://github.com/fib-international/structuralcodes/blob/main/structuralcodes/codes/ec2_2004/shear.py (line 13: "Defined in EN 1992-1-1 (2005), Eq. (6.2).") | Both `[unverified]` tags replaced by the confirmed fact and its source |
| 8 | OpenSees and OpenSeesPy license: the two-limb UC Regents grant, quoted | CONFIRMED | https://github.com/OpenSees/OpenSees/blob/master/COPYRIGHT ; https://github.com/zhuminjie/OpenSeesPy/blob/openseespy/COPYRIGHT (identical text); GitHub reports `NOASSERTION` for both | Nothing |
| 9 | OpenSeesPy docs: "free for research, education, and internal use"; commercial redistribution, including "an application or cloud-based service", requires a license; version 3.8.0.0 | CONFIRMED | https://openseespydoc.readthedocs.io/en/latest/ | Nothing |
| 10 | IfcOpenShell per-directory licenses: "`src/ifcsverchok` GPL-3.0"; "`src/ifcpatch` ships both `COPYING` (GPL text) and `COPYING.LESSER`" (presented as an oddity) | CORRECTED | https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/README.md (license table: ifcsverchok GPL-3.0-or-later, ifcpatch LGPL-3.0-or-later; no opencdeserver row); the tree shows `COPYING` plus `COPYING.LESSER` at the root and in 11 LGPL utility directories | ifcsverchok changed to GPL-3.0-or-later; the ifcpatch remark rewritten to say the two files are the normal LGPL-3.0 layout; noted that opencdeserver's AGPL comes from its own `LICENSE` file |
| 11 | IfcOpenShell size and PRs: 4,253 files, 1,932 `.py` (866 in `src/ifcopenshell-python`, 664 in `src/bonsai`), 293 `.ifc` (195 under the Python tests), 294 test files, 1,836 merged PRs, 6,299 issues, 27 merged PRs with "unit" in the title; PRs #9281, #9285, #8481, #8282; default branch `v0.9.0` | CONFIRMED | Recursive tree of `v0.9.0` ; https://github.com/IfcOpenShell/IfcOpenShell/pull/9281 ; GitHub search API | Nothing |
| 12 | GPL-3.0 §0 ("mere interaction with a user through a computer network, with no transfer of a copy"), GPL-3.0 §5 aggregate sentence, AGPL-3.0 §13, Apache-2.0 §4(a) to (d), MPL-2.0 §3.1 and §3.3 | CONFIRMED | https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/COPYING ; https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/opencdeserver/LICENSE (line 540 onward) ; https://github.com/fib-international/structuralcodes/blob/main/LICENSE (§4) ; https://www.mozilla.org/en-US/MPL/2.0/ | Nothing |
| 13 | Stress-test slices are permissive: DynamoRevit Apache-2.0, AutoCADCodePack MIT, codestack MIT; Dynamo Apache-2.0 with 10,034 merged PRs; pyRevit GPL-3.0 with 1,456 merged PRs and a `v7.0.0` release on 2026-10-06 | CONFIRMED | https://github.com/DynamoDS/DynamoRevit/blob/master/LICENSE.txt ; https://github.com/luanshixia/AutoCADCodePack (LICENSE) ; https://github.com/xarial/codestack (LICENSE) ; https://github.com/pyrevitlabs/pyRevit/blob/develop/LICENSE.txt ; GitHub search API. The pyRevit release tag is `v7.0.0.26278+2233` | Nothing |
| 14 | buildingSMART data terms: Certification-datasets is CC BY 4.0 and is the renamed `Sample-Test-Files`; the community repository has no LICENSE file; IFC4.x-development and IDS are CC BY-ND 4.0; IFC4.x-specification-models is "All Rights reserved until formal release" | CONFIRMED | https://github.com/buildingSMART/Certification-datasets/blob/main/LICENSE ; `https://github.com/buildingSMART/Sample-Test-Files` returns HTTP 301 to Certification-datasets ; https://github.com/buildingSMART/IFC4.x-development/blob/ifc4.3-main/LICENSE.md ; https://github.com/buildingSMART/IDS/blob/development/LICENSE ; https://github.com/buildingSMART/IFC4.x-specification-models (README line 49) | Nothing |
| 15 | Other license facts used by the tiering: anaStruct LGPL-3.0 `LICENSE.txt` vs `GPL-3.0-or-later` in `pyproject.toml`; xBIM CDDL; Speckle server EE directories; revit-ifc has no LICENSE file; civilconnection Apache-2.0 in `LICENSING.md`; RevitSdkSamples MIT notice over the Revit SDK; eurocodepy LGPL; pint BSD-style; QUDT CC BY 4.0; concreteproperties Python 3.12+; Pynite and section-properties Python 3.11+ | CONFIRMED | https://github.com/anastruct/anaStruct/blob/master/pyproject.toml (line 22) ; https://github.com/xBimTeam/XbimEssentials/blob/master/LICENCE.md ; https://github.com/specklesystems/speckle-server/blob/main/LICENSE ; https://github.com/Autodesk/revit-ifc (README lines 116 to 118) ; https://github.com/Autodesk/civilconnection/blob/master/LICENSING.md ; https://github.com/jeremytammik/RevitSdkSamples (LICENSE, README lines 5 and 9) ; https://github.com/hgrecco/pint (LICENSE) ; GitHub API `license.spdx_id` for qudt/qudt-public-repo | section-properties test framework changed from "pytest [unverified]" to "pytest 9.0.2" |
| 16 | Minor inventory figures: handcalcs "`v1.11.0` on 2026-01-23"; ezdxf "422 `test_*.py` files" and 102 `.dxf` | CORRECTED | https://github.com/connorferster/handcalcs/releases (`v1.11.0` is the latest stable; `v2.0.0rc2` pre-release on 2026-10-29) ; recursive tree of mozman/ezdxf `master`: 419 files match `test_*.py`; 102 `.dxf` plus one `.DXF` | handcalcs row notes the pre-release; ezdxf count changed to 419 |
| 17 | BIPM SI Brochure: 9th edition (2019), text updated 2026, CC BY 4.0. NIST SP 811 is the 2008 edition and the page states no copyright status | CONFIRMED | https://www.bipm.org/en/publications/si-brochure ; https://www.nist.gov/pml/special-publication-811 | Nothing |
| 18 | GitHub Terms of Service effective 2026-04-27, D.5 and D.6 as quoted; Acceptable Use Policies §7 research clause; `git fetch origin pull/ID/head:BRANCH_NAME` and the read-only `refs/pull/` namespace | CONFIRMED | https://docs.github.com/en/site-policy/github-terms/github-terms-of-service ; https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies ; https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/checking-out-pull-requests-locally | Nothing |
| 19 | 17 U.S.C. §102(b) and §105(a) as quoted | CONFIRMED | https://www.law.cornell.edu/uscode/text/17/102 ; https://www.law.cornell.edu/uscode/text/17/105 | Nothing |
| 20 | Eurocode copyright: "It is CEN and its members who own the copyright exploitation rights on the Eurocodes"; second-generation parts due to national bodies by 2026-03-30 "and are sold by them" | CORRECTED | https://eurocodes.jrc.ec.europa.eu/faq (quote confirmed) ; https://eurocodes.jrc.ec.europa.eu/2nd-generation/road-second-generation-eurocodes-where-are-we ("no later than 30 March 2026"; date of publication 30 September 2027; nothing about sale) | "are sold by them" replaced by what the two pages say, with the sale point tagged `[unverified]`; contradiction 3 reworded to match |
| 21 | *Doe v. GitHub*: Ninth Circuit, 2026-09-16, affirmed dismissal of the §1202(b) claim on the output theory and did not reach the training theory | CONFIRMED | https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/ (secondary; No. 24-7700). The Ropes & Gray page returned HTTP 403 and was not read | Nothing |
| 22 | *Thomson Reuters v. Ross*: argued in the Third Circuit on 2026-06-11 "with no decision found" | CORRECTED | https://www.haynesboone.com/news/alerts/third-circuit-rejects-fair-use-for-rosss-copying-of-westlaw-headnotes ; https://ipwatchdog.com/2026/09/30/third-circuit-affirms-revised-fair-use-ruling-against-ross-ai-legal-research-platform-in-sealed-opinion/ ; https://businesslawtoday.org/?p=36581 (argument date). All secondary; the opinion was issued under seal and was not read | Section 3 now states that the Third Circuit affirmed on 2026-09-29 (No. 25-2153) and rejected fair use; the "not found out" list and the sources were updated. The license policy is unchanged (the ruling supports it) |
| 23 | *ASTM v. UpCodes* described only as a 2024 district decision | CORRECTED | https://www.lawnext.com/2026/04/third-circuit-rules-that-upcodes-publication-of-incorporated-building-standards-is-likely-fair-use.html ; https://www.eff.org/deeplinks/2026/04/another-court-rules-copyright-cant-stop-people-reading-and-speaking-law ; https://tushnet.com/2024/10/16/for-profit-company-can-republish-astm-standards-incorporated-by-reference-into-law/ (district decision, confirmed) | Section 5 now records the Third Circuit's affirmance of 2026-04-07 and why it does not reach Eurocode text; option D is unchanged |
| 24 | *ASTM v. Public.Resource.Org*, 82 F.4th 1262 (D.C. Cir. 2023): non-commercial posting of incorporated standards is fair use | UNVERIFIABLE | https://law.justia.com/cases/federal/appellate-courts/cadc/22-7063/22-7063-2023-09-12.html returned HTTP 403. The EFF post above confirms that the D.C. Circuit found fair use, but not the reporter citation or the "non-commercial" qualifier | Tagged in section 5 |
| 25 | CJEU C-588/21 P, 2024-03-05: the Commission must grant access to four harmonised standards on overriding-public-interest grounds | CONFIRMED | https://www.mofo.com/resources/news/240305-morrison-foerster-and-fp-logue-achieve-full-reset (secondary). The EUR-Lex page returned no readable content | Nothing |
| 26 | US Copyright Office Part 3 report released 2025-05-09 as a pre-publication version and treats fair use as fact-specific; "no court has yet held that a trained model itself must be GPL" | CONFIRMED | https://www.wiley.law/alert-Copyright-Office-Issues-Key-Guidance-on-Fair-Use-in-Generative-AI-Training ; https://terms.law/2025/12/05/training-on-open-source-code-what-gpl-mit-and-other-licenses-actually-say-about-ai/ (both secondary). Whether a final Part 3 report now exists was not checked | Nothing |
| 27 | "No comparable permissive, actively reviewed library was found for US codes (AISC 360, ACI 318, ASCE 7)" | CONFIRMED | GitHub repository search on 2026-11-05 for `AISC 360`, `ACI 318`, `ASCE 7` and `AISC steel design python`, sorted by stars: the largest hit has 24 stars and no license; every MIT or Apache-2.0 hit has 17 stars or fewer. A negative result from four queries, not proof of absence | Nothing |
| 28 | Local citations: P1-06 is 12 h on 2026-11-24 to 26; P4-05 is 30 h; P3-05 is 16 h; Gate 1 is 2026-12-01 and the Gate 1 license requirement (per the course requirements, not reproduced); E-07; HANDOFF.md §1, §3 and §4 (AEC tool and corpus lists) | CONFIRMED | Planning notes (private); workspace HANDOFF.md | Nothing |
| 29 | Acceptance of a structural code-check library as the AEC corpus | CORRECTED | Planning notes (private) | Risk reworded as a corpus-fit risk with a fallback |

Not checked in this pass (left as the brief states them, with their existing `[unverified]` tags where present): stars, sizes and merged-PR counts of the smaller vendor-automation repositories in table 1c; the DynamoRevit `.dyn` count; the Revit SDK license and Autodesk sample-model terms; fork-network cross-reference behavior; EU database-right exposure of tabulated values; the status of *ICC v. UpCodes*; the OpenSees forum post on project-based commercial licensing.
