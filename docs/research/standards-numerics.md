# Standards-check hook: units, CRS, design codes, numerical drift — research brief
_Feeds: SDD-08, SDD-09, SDD-14. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions used below: `PROPOSED` marks a recommendation for Chad to accept or reject. `[unverified]` marks a claim I could not confirm against a primary source in this pass. `GAP` marks work the workbook does not budget. Versions and licenses were read from PyPI's JSON API and the GitHub API on 2026-11-05 unless a different source is linked. Hour figures for the hook are my estimates, not workbook numbers.

## Bottom line

- **The hook is unbudgeted (E-07). A credible v1 is about 23 h: 8 rules (about 17 h) plus shared scaffolding (about 6 h). Twelve rules is about 30 h.** `GAP`. Cheapest funding path: build the literal-drift and tolerance rules inside P3-05 (eval harness, 16 h), the domain rules inside P4-04/05/06, and ask for about 6 h of new budget for the scaffolding only (findings model, rule loader, CLI, SARIF export).
- **One deterministic Python library, three thin entry points.** A pure function `check(paths | diff) -> list[Finding]` serves a pre-commit/CI CLI, a LangGraph node that attaches findings to the HITL `interrupt()` payload, and a tool for the PR bot's standards sub-agent. LLMs may propose candidates (inferred units, suspected clause); only deterministic checks may emit a blocking finding.
- **Units engine: pint 0.26.2 (BSD-3-Clause, Python >= 3.12).** Its default registry already defines `survey_foot = 1200 / 3937 * meter`, `ksi` and `psi`, so the table of known conversion constants can be generated from the registry instead of typed by hand.
- **GIS ground truth: pyproj 3.8.0 (MIT) is enough; do not require GDAL.** `CRS.axis_info[].unit_name`, `is_geographic`, `is_deprecated`, `Transformer.from_crs(always_xy=...)` and `TransformerGroup.best_available` cover axis order, units, deprecation and missing-grid checks. ArcPy exists only inside a licensed Esri install (ArcGIS Pro, or ArcGIS Server, which has a Linux Python 3 runtime), which the WSL2 build environment does not have. PyQGIS can run in WSL2 Ubuntu (`python3-qgis` is in the Ubuntu archive: 3.34.4 on 24.04, 3.40.15 on 26.04), but only as a system-level QGIS install, not a pip dependency. v1 rules for both are static (syntax-tree) rules; executing PyQGIS in tests is a roadmap option, not a v1 dependency.
- **The US survey foot was deprecated on 2022-12-31 (NIST), but the modernized NSRS (SPCS2022) is still in beta and not adopted**, so ftUS State Plane codes such as EPSG:2236 remain in production data. The rule must be "confirm which foot" (`review`), never "ftUS is an error". The two feet differ by 2 ppm, about 2 ft at a 1,000,000 ft easting.
- **AEC ground truth: IDS 1.0 + ifctester 0.9.0 (LGPL-3.0-or-later) for IFC information checks; design-code text cannot go in a public repo.** ASCE 7, ACI 318, the ICC codes and the Eurocodes are copyrighted. Every case that favors copying (D.C. Cir. 2023, 5th Cir. 2024, 3d Cir. 2026) concerns verbatim republication of codes that are law, which the hook does not need. Safe pattern: rule packs that hold clause number, parameter name, value and unit, authored independently, with no code text.
- **Open code-checking libraries cover Eurocode and fib Model Code, not US codes.** structuralcodes 0.7.3 (Apache-2.0) implements `ec2_2004`, `ec2_2023`, `mc2010`, `mc2020`; Blueprints 0.8.0 (MIT) implements EN 1992/1993/1995 parts. For US codes nothing of comparable maturity exists: `pyaisc360` 0.1.1 (MIT, AISC 360-16 only, first released 2026-09-22, single author), `asce7` 0.1 (MIT, one release, 2021) and `libtalley` 5.0.0 (MIT, a personal utility package with a `steeldesign` module, last released 2023-12-11) are on PyPI; no ACI 318 library was found `[unverified: search not exhaustive]`.
- **Numerical drift needs four separate detectors**: (a) literal drift at syntax-tree level with an allow-list, (b) result drift against golden values with unit-normalized absolute and relative tolerance, (c) answer drift by extracting numbers from prose and grounding them in sources, (d) run-to-run variance. vLLM states it "does not guarantee the reproducibility of the results by default", so (d) must be measured, not assumed.
- **SARIF 2.1.0 is a good export format and a poor internal model.** GitHub code scanning accepts only SARIF 2.1.0; private repos need a GitHub Code Security license. Keep a small native `Finding` model as the source of truth and serialize to SARIF, JSON and Markdown. `sarif-om` on PyPI was last released in 2019; validate against the official JSON schema instead.
- **Tolerance defaults differ by orders of magnitude between tools** (`math.isclose` rel 1e-9; `pytest.approx` rel 1e-6, abs 1e-12; `assert_allclose` rtol 1e-7, atol 0; `numpy.isclose` rtol 1e-5, atol 1e-8). The harness must store tolerance with each golden value and never rely on a library default.

## Findings

### 1. Units in code

**Where the hook sits in the plan.** The shared core lists "standards-check hook (units, design codes)" (`HANDOFF.md`); the PR Review Bot's core contribution is the "Standards-compliance sub-agent" (`HANDOFF.md`); the workbook has no line for the hook (discrepancy E-07).

**Python unit libraries** (PyPI JSON API, 2026-11-05):

| Library | Version (released) | License | Python | Notes |
| --- | --- | --- | --- | --- |
| [pint](https://pypi.org/project/pint/) | 0.26.2 (2026-10-19) | BSD-3-Clause | >= 3.12 | Registry is a text file; defines `survey_foot = 1200 / 3937 * meter`, `kip_per_square_inch ... = ksi`, `pound_force_per_square_inch ... = psi` ([default_en.txt](https://github.com/hgrecco/pint/blob/master/pint/default_en.txt)). `check` and `wraps` decorators and `DimensionalityError` exist ([registry_helpers.py](https://github.com/hgrecco/pint/blob/master/pint/registry_helpers.py), [errors.py](https://github.com/hgrecco/pint/blob/master/pint/errors.py)). Companions: pint-pandas 0.8.0, pint-xarray 0.6.1 |
| [astropy](https://pypi.org/project/astropy/) (`astropy.units`) | 8.0.2 (2026-10-15) | BSD-3-Clause | >= 3.11 | Units are one module of a large astronomy package; heavy dependency for a lint hook `[unverified: size not measured]` |
| [unyt](https://pypi.org/project/unyt/) | 3.2.0 (2026-10-19) | BSD-3-Clause | >= 3.11 | "Handle, manipulate, and convert data with units in Python" (repo description) |
| [forallpeople](https://pypi.org/project/forallpeople/) | 3.4.0 (2026-11-01) | Apache-2.0 | not declared | "Python SI units library: your 'daily driver' for calculations"; same author as handcalcs |
| [quantities](https://pypi.org/project/quantities/) | 0.16.4 (2026-01-16) | not declared in PyPI metadata; the repo's [`doc/user/license.rst`](https://github.com/python-quantities/python-quantities/blob/master/doc/user/license.rst) carries a 3-clause BSD text | >= 3.10 | Older NumPy-based package |
| [impunity](https://pypi.org/project/impunity/) | 1.0.5 (2024-11-18) | MIT | – | "Static checking for consistency of physical units"; needs unit annotations on functions; no release in two years |

**Detecting unit errors in existing scripts without instrumenting them.** Four signals, cheapest first. All are static; none requires running ArcPy, Revit or Unity.

| Signal | What it catches | Determinism | False-positive risk |
| --- | --- | --- | --- |
| Known conversion constants as literals (`* 25.4`, `/ 0.3048`, `* 0.3048006`, `1200/3937`) | Where conversions happen; wrong direction when paired with a name suffix (`length_m = length_ft / 0.3048` is inverted); truncated constants (`3.28`) | Deterministic table lookup | Low for exact matches, medium for near-misses |
| Name suffixes and prefixes (`_m`, `_ft`, `_mm`, `_in`, `_kN`, `_kip`, `_psi`, `_deg`, `_rad`) | Assignment or arithmetic across different suffixes with no conversion between them | Deterministic given a suffix table | Medium; suffix conventions are per-repo, so the table is configurable |
| Comments and docstrings (`# feet`, `:param span: mm`, `Units: kN`) | Declared unit of a parameter or return; conflict between docstring and call site | Regex plus pint parsing of the unit string | Medium; prose is loose |
| API-implied units (`arcpy.SpatialReference(...).linearUnitName`, `gdf.crs.axis_info[0].unit_name`, `ifcopenshell.util.unit.calculate_unit_scale`, Unity model-import scale) | The unit the data actually carries | Deterministic when the data file is present | Low |

**LLM-assisted inference with deterministic verification.** The pattern with the best published evidence is: the LLM annotates, a mechanical checker finds mismatches. Trail of Bits' `dimensional-analysis` plugin (2026-03-25) uses the model as a "vocabulary-building/categorization machine that directly annotates the codebase", then validates mismatches at assignments, arithmetic and call boundaries; on dimensional bugs from unpublished audits they report 93% recall (standard deviation 12%) against 50% (standard deviation 20%) for a baseline prompt, 10 samples per codebase ([blog post](https://blog.trailofbits.com/2026/03/25/try-our-new-dimensional-analysis-claude-plugin/)). Caveats: the target is arithmetic-heavy blockchain code ("a smart contract or blockchain node"; the examples are Solidity-style), the benchmark is not public, and the repo's license is CC-BY-SA-4.0 (GitHub API), so reuse the idea, not the files. For this project the equivalent is: the model proposes `{symbol: unit}` for a function; pint builds quantities from the proposal; the hook evaluates each arithmetic expression's dimensionality; a `DimensionalityError` becomes a `review` finding that quotes the model's proposal as evidence. A proposal the checker cannot confirm produces nothing.

**Prior art in static unit checking.**

| Work | Language | Method | Result |
| --- | --- | --- | --- |
| Phriky Units, Ore, Detweiler, Elbaum, ISSTA 2017 ([paper](https://par.nsf.gov/servlets/purl/10059721)) | C++ (ROS) | No annotations; maps shared-library attributes to units, propagates by dimensional-analysis rules | 213 systems, 900,000+ LOC; inconsistencies in 11% of systems; 87% true-positive rate for the high-confidence class |
| SA4U ([arXiv 2210.09136](https://arxiv.org/pdf/2210.09136)) | C/C++ firmware | Constraint generation from inference rules; predecessor Phys used variable names | Not opened beyond the search summary `[unverified]` |
| CamFort units ([paper](https://www.cl.cam.ac.uk/~mrd45/se4science19.pdf)) | Fortran | Partial annotations, inference of the rest; proposes names and comments as hints | Search summary only `[unverified]` |
| impunity | Python | Annotation-based static check with minimal rewriting | See table above |
| Ruff `PLR2004` magic-value-comparison ([docs](https://docs.astral.sh/ruff/rules/magic-value-comparison/)) | Python | Flags unnamed literals, but only in comparisons; ignores `0`, `1`, `-1`, `0.0`, `1.0`, `-1.0`, `""`, `"__main__"` by default | Not a unit checker; useful as a model for an ignore list |

Takeaway for the SDD: annotation-free, library-anchored propagation (Phriky) had usable precision only for a high-confidence class. Plan for the same split: a small deterministic class that may block, and a heuristic class that only annotates.

### 2. GIS ground truth

**Pitfalls that produce wrong numbers, and how to detect each.**

| Pitfall | Evidence | Detection |
| --- | --- | --- |
| Axis order. EPSG:4326 is latitude, longitude by authority definition | epsg.io lists `Geodetic latitude` then `Geodetic longitude` for 4326 ([epsg.io/4326.json](https://epsg.io/4326.json)). GDAL: since 3.0 "CRS created with the 'EPSG:4326' or 'WGS84' strings use the latitude first, longitude second axis order"; `OAMS_AUTHORITY_COMPLIANT` is the default, `SetAxisMappingStrategy(OAMS_TRADITIONAL_GIS_ORDER)` restores long/lat ([GDAL OSR tutorial](https://gdal.org/en/stable/tutorials/osr_api_tut.html)). pyproj: "The axis order may be swapped if the source and destination CRS's are defined as having the first coordinate component"; `always_xy` makes the transformer "accept as input and return as output coordinates using the traditional GIS order" ([pyproj Transformer](https://pyproj4.github.io/pyproj/stable/api/transformer.html)) | Static: `Transformer.from_crs(...)` without `always_xy=True`; `osr.SpatialReference()` + `ImportFromEPSG` on a geographic code with no `SetAxisMappingStrategy` call in scope. Data: coordinate ranges (abs(first) > 90 for a geographic CRS) |
| Deprecated pyproj idioms that skip datum shifts | "`pyproj.Proj` is limited to converting between geographic and projection coordinates within one datum"; `+init=<auth>:<code>` is deprecated; `pyproj.transformer.transform()` and `itransform()` are deprecated; "PROJ strings can be lossy" ([pyproj gotchas](https://pyproj4.github.io/pyproj/stable/gotchas.html), page shows 3.7.2) | Static: `+init=`, `Proj(init=...)`, `pyproj.transform(`, CRS built from a PROJ string where an authority code exists |
| Datum shift accuracy and missing grids | pyproj wheels ship no grids; a `TransformerGroup` with a missing grid warns, sets `best_available=False` and lists `unavailable_operations`; `only_best=True` makes PROJ error out (PROJ 9.2+); `allow_ballpark=False` disallows ballpark transformations ([transformation grids](https://pyproj4.github.io/pyproj/stable/transformation_grids.html), [Transformer](https://pyproj4.github.io/pyproj/stable/api/transformer.html)) | Runtime check on each CRS pair a script names: `TransformerGroup(src, dst).best_available`. On-prem note: grid download uses `cdn.proj.org`; an air-gapped install must mirror the grids (`pyproj sync` or a `proj-data` package) |
| US survey foot versus international foot | NIST: international foot = 0.3048 m exactly; US survey foot = 1200/3937 m exactly; "The U.S. survey foot is obsolete. Only use for historical and legacy applications"; last day of use 2022-12-31; final determination FR Doc 2020-21902 ([NIST](https://www.nist.gov/pml/us-surveyfoot)). "1 international foot = 0.999 998 U.S. survey foot exactly" ([NIST SP 811 App. B.6](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors)). EPSG:2236 "NAD83 / Florida East (ftUS)" and EPSG:6438 use `US survey foot`; EPSG:26958 "NAD83 / Florida East" uses `metre` ([epsg.io/2236.json](https://epsg.io/2236.json), [6438](https://epsg.io/6438.json), [26958](https://epsg.io/26958.json)) | Data: `CRS.axis_info[i].unit_name == "US survey foot"` (attribute names confirmed in [pyproj `_crs.pyi`](https://github.com/pyproj4/pyproj/blob/main/pyproj/_crs.pyi)). Static: a ftUS CRS code in the same function as a `0.3048` literal, or an international-foot CRS with `0.3048006` / `1200/3937` |
| Projected units assumed to be metres | ArcPy exposes `linearUnitName`, `linearUnitCode`, `metersPerUnit` (projected only) and `factoryCode` on `SpatialReference` ([Esri docs](https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/spatialreference.html)) | Static: buffer/distance literals next to a CRS whose unit is not metre; resolve the code with pyproj and report the unit in the finding |
| Vertical datums and height units | EPSG:5703 "NAVD88 height" is metre; EPSG:6360 "NAVD88 height (ftUS)" is US survey foot ([epsg.io/5703.json](https://epsg.io/5703.json), [6360](https://epsg.io/6360.json)). GDAL: elevations on a geographic or projected CRS "are assumed to be ellipsoidal heights"; a compound CRS relates them to a vertical datum ([GDAL OSR tutorial](https://gdal.org/en/stable/tutorials/osr_api_tut.html)). ArcPy takes the vertical system as a second argument, `arcpy.SpatialReference(32145, 5714)`, and ignores it when a WKT string is given ([Esri docs](https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/spatialreference.html)) | Data: Z values present and `CRS.is_compound` false or no vertical CRS. Roadmap, not v1 |
| Area, length, distance or buffer in a geographic CRS | geopandas warns at runtime: "Geometry is in a geographic CRS. Results from '...' are likely incorrect. Use 'GeoSeries.to_crs()' to re-project geometries to a projected CRS before this operation." ([geopandas `array.py`](https://github.com/geopandas/geopandas/blob/main/geopandas/array.py), `check_geographic_crs`). QGIS: without a valid ellipsoid "all calculations will be performed using Cartesian formulas only"; result units come from `lengthUnits()` / `areaUnits()` ([QgsDistanceArea](https://qgis.org/pyqgis/master/core/QgsDistanceArea.html)) | Static: `.area`, `.length`, `.distance(`, `.buffer(` on a frame last assigned `to_crs(4326)` / `set_crs("EPSG:4326")` in the same function; PyQGIS `QgsDistanceArea()` with no `setEllipsoid` and `setSourceCrs`. Runtime (tests): promote the geopandas `UserWarning` to an error |
| Datum transformation not specified (ArcPy) | `arcpy.env.geographicTransformations` sets the methods; "If a projection requires more than one transformation method, use the Project tool" ([Esri docs](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/environment-settings/geographic-transformations.html)). The page does not state the default when none is set | Static: a Project call between CRSs with different datums and no transformation argument or env setting. Datum of each code resolved with pyproj |
| Deprecated or unknown CRS codes | `CRS.is_deprecated`, `CRS.get_non_deprecated()`, `CRS.to_epsg(min_confidence=70)` ([pyproj CRS](https://pyproj4.github.io/pyproj/stable/api/crs/crs.html)) | Resolve every `EPSG:\d+` literal; error if it does not resolve, warning if deprecated |

**Status of the survey-foot replacement.** The NGS progress page marks NATRF2022, NAPGD2022 and SPCS2022 as "BETA PUBLIC FEEDBACK PERIOD COMPLETE" and gives no adoption date ([NGS Track Our Progress](https://geodesy.noaa.gov/datums/newdatums/TrackOurProgress.shtml)). Secondary sources from 2026 expect FGCS approval in 2026 and production use in 2027 `[unverified: secondary sources via search]`. Consequence: NAD83 State Plane ftUS codes are still what engineering data uses; the rule cannot treat them as wrong.

**GeoPackage conformance.**

| Tool | What it is | Fit |
| --- | --- | --- |
| `gdal driver gpkg validate [--full-check] <DATASET>` | Added in GDAL 3.13; exit 0 on success; "requires the GDAL Python bindings" ([GDAL docs](https://gdal.org/en/stable/programs/gdal_driver_gpkg_validate.html)). PyPI `gdal` is 3.13.3 (MIT) | Best coverage; needs GDAL >= 3.13 with its Python bindings. Ubuntu's packaged GDAL is older: 3.8.4 in 24.04 (noble) and 3.12.2 in 26.04 (resolute) ([gdal-bin noble](https://packages.ubuntu.com/noble/gdal-bin), [resolute](https://packages.ubuntu.com/resolute/gdal-bin)), so a stock WSL2 Ubuntu cannot run the command without a separately built or conda-installed GDAL |
| `validate_gpkg.py` | Older GDAL sample script; a 2020 gdal-dev post notes it was not derived from the OGC test suite ([thread](https://lists.osgeo.org/pipermail/gdal-dev/2020-March/051883.html)) | Fallback for older GDAL |
| OGC ETS `ets-gpkg12` | The official GeoPackage 1.2 test suite (also 1.1, 1.0), run through TEAM Engine ([site](https://opengeospatial.github.io/ets-gpkg12)); repo last pushed 2025-02-07 | Authoritative, Java, too heavy for a commit hook. The current spec is version 1.4 ([geopackage.org/spec](https://www.geopackage.org/spec/)) |
| `sqlite3` (stdlib) subset | Requirement 11: `gpkg_spatial_ref_sys` must hold `srs_id` 4326, -1 (undefined Cartesian) and 0 (undefined geographic); Requirement 12: it must define every SRS used by contents; `application_id` must be 0x47504B47 ("GPKG") ([spec source `1_base.adoc`](https://github.com/opengeospatial/geopackage/blob/master/spec/core/1_base.adoc)) | A dozen lines of SQL: header check, foreign keys from `gpkg_contents.srs_id` and `gpkg_geometry_columns.srs_id`, and a warning when a layer uses `srs_id` 0 or -1. No GDAL needed |

**What concrete rules look like, per API** (all static unless marked):

- geopandas: planar operation in a geographic CRS; `Transformer.from_crs` without `always_xy=True`; `set_crs(..., allow_override=True)` used where `to_crs` was intended (CRS relabelled, coordinates not transformed; `allow_override` is in the `set_crs` signature in [geopandas `geodataframe.py`](https://github.com/geopandas/geopandas/blob/main/geopandas/geodataframe.py)).
- ArcPy: `SpatialReference(<code>)` resolved through pyproj to report unit and datum; `DefineProjection` on a dataset that already has a CRS; `Project` across datums without a transformation; buffer or distance strings whose unit word (`"100 Feet"`) disagrees with the CRS linear unit. ArcPy runs only inside a licensed Esri install (ArcGIS Pro, or ArcGIS Server, which offers a Linux Python 3 runtime through the `arcgis-server-py3` conda package, [Esri docs](https://doc.esri.com/en/arcgis-enterprise/latest/administer/linux-python.html)), so none of this executes ArcPy.
- PyQGIS: `QgsDistanceArea` without `setEllipsoid`/`setSourceCrs`; `QgsCoordinateTransform` constructed without a transform context `[unverified]`; `QgsCoordinateReferenceSystem("EPSG:...")` codes resolved as above. PyQGIS itself is installable in WSL2 Ubuntu (`apt install python3-qgis`, [QGIS install guide](https://qgis.org/resources/installation-guide/), [Ubuntu package](https://packages.ubuntu.com/noble/python3-qgis)), so these rules could later run against a headless QGIS; v1 keeps them static to avoid a system-level dependency.
- GDAL/OGR: missing `SetAxisMappingStrategy` on GDAL >= 3; `GetLinearUnits()` ignored before distance math.

### 3. AEC ground truth

**IFC validation.**

| Tool | Version, license | What it checks | Limits |
| --- | --- | --- | --- |
| IDS (Information Delivery Specification) | v1.0.0, "v1.0 Final buildingSMART Standard", released 2024-06-03 ([releases](https://github.com/buildingSMART/IDS/releases)); schema `version="1.0.0"`; `ifcVersion` values `IFC2X3`, `IFC4`, `IFC4X3_ADD2` ([ids.xsd](https://github.com/buildingSMART/IDS/blob/development/Schema/ids.xsd)); the standard is CC BY-ND 4.0 ([LICENSE](https://github.com/buildingSMART/IDS/blob/development/LICENSE)) | "simple information requirements from IFC models"; applicability plus requirements built from entity, attribute, classification, property, material and partOf facets ([user manual](https://github.com/buildingSMART/IDS/blob/development/Documentation/UserManual/README.md)) | Measure values are always SI: "you cannot use IDS to request that the length is measured with a particular unit"; checkers must convert project values to SI first ([property facet](https://github.com/buildingSMART/IDS/blob/development/Documentation/UserManual/property-facet.md)). No geometry or design-rule checks. Float equality is defined: `x` matches inside `x*(1 ± 1e-6) ± 1e-6` ([developer guide](https://github.com/buildingSMART/IDS/blob/development/Documentation/ImplementersDocumentation/developer-guide.md)) |
| [ifctester](https://pypi.org/project/ifctester/) | 0.9.0 (2026-09-29), LGPLv3+ | Runs an `.ids` against an `.ifc`. CLI: `python -m ifctester <ids> <ifc> -r <reporter> -o <file>` (also `--no-color`, `--excel-safe`); reporters `Console`, `Txt`, `Json`, `Sqlite`, `Html`, `Ods`, `OdsSummary`, `Bcf` (read from the v0.9.0 tag: [`__main__.py`](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifctester/ifctester/__main__.py), [`reporter.py`](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifctester/ifctester/reporter.py)) | Flags and reporter names confirmed on the v0.9.0 git tag; `Sqlite` is new since v0.8.0. That the tag is identical to the PyPI 0.9.0 wheel was not checked `[unverified]`. The `Json` reporter is the one to map to findings |
| [ifcopenshell](https://pypi.org/project/ifcopenshell/) | 0.9.0.post1 (2026-10-15), LGPL-3.0-or-later, Python >= 3.10, < 3.16 | Schema validation: `python -m ifcopenshell.validate model.ifc --rules --json`; `validate(f, logger, express_rules=False)`; `json_logger` ([validate.py, v0.9.0](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifcopenshell-python/ifcopenshell/validate.py)). Units: `ifcopenshell.util.unit.calculate_unit_scale(ifc_file, unit_type="LENGTHUNIT")` where `ifc_project_length * unit_scale = si_meters`; also `get_project_unit`, `convert`, `convert_file_length_units` ([unit.py, v0.9.0](https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifcopenshell-python/ifcopenshell/util/unit.py)) | LGPL: fine as an imported dependency; modifications to the library itself must be shared |
| bSDD (buildingSMART Data Dictionary) | Hosted service; repo MIT, "We don't publish here the data" ([repo](https://github.com/buildingSMART/bSDD)); Python client `bsdd` 0.9.0 (LGPLv3+) on PyPI | Classification and property definitions looked up through an online API | A runtime call to a hosted service conflicts with the on-prem premise (the on-prem rule). Content licensing and offline use were not stated on the page `[unverified]`. Exclude from v1 |

**IFC unit checks worth having** (deterministic): the file has a unit assignment with a length unit; the length scale is one of the expected values for the project (1.0 for metres, 0.001 for millimetres, 0.3048 for feet); a script that writes coordinates into an IFC uses the same scale the file declares; property values with measure types are compared in SI.

**Copyright status of the design codes.**

| Document | Rights holder | Access today | Use in a public repo |
| --- | --- | --- | --- |
| ASCE/SEI 7-22 | ASCE | Sold in print, PDF and on ASCE's platform; hazard data is open through the ASCE 7 Hazard Tool ([ICC BSJ article](https://www.iccsafe.org/building-safety-journal/bsj-technical/release-of-asce-sei-7-22-brings-important-changes-to-structural-loading-standard/), [asce.org/asce-7](https://asce.org/asce-7)) `[unverified: read through search summaries]` | No text, tables or figures. Section numbers and parameter names only |
| ANSI/AISC 360-22 | AISC | Free PDF download for members and non-members ([AISC](https://aisc.org/publications/steel-standards/aisc-360)) `[unverified: search summary]` | Free to read is not free to republish; AISC's reuse terms were not read `[unverified]`. Same rule: numbers and citations only |
| ACI 318 | ACI | Not confirmed in this pass `[unverified]` | Same rule |
| ICC I-Codes (IBC etc.) | ICC | ICC maintains that the I-Codes "retain copyright protection regardless of whether or not they are later adopted into law" ([ICC statement](https://www.iccsafe.org/building-safety-journal/bsj-hits/supreme-court-decision-bolsters-the-code-councils-copyright-case/)) `[unverified: search summary]` | Same rule |
| Eurocodes (EN 1990 to EN 1999) | "It is CEN and its members who own the copyright exploitation rights on the Eurocodes" ([JRC FAQ](https://eurocodes.jrc.ec.europa.eu/faq)) `[unverified: search summary]` | Sold by national standards bodies. Second generation: all parts distributed to national bodies by 2026-03-30, conflicting national standards withdrawn by 2028-03-30 ([JRC](https://eurocodes.jrc.ec.europa.eu/second-generation-eurocodes)) `[unverified: search summary]` | Same rule. Two editions are live at once until 2028, so every citation needs its edition |
| Unified Facilities Criteria (e.g. UFC 3-301-01 Structural Engineering) | US Department of Defense | Free PDF at WBDG, marked "APPROVED FOR PUBLIC RELEASE; DISTRIBUTION UNLIMITED" ([UFC 3-301-01, 2023 c3](https://www.wbdg.org/FFC/DOD/UFC/ufc_3_301_01_2023_c3.pdf)) | Usable. The cover warns: "Any copyrighted material included in this UFC is identified at its point of use. Use of the copyrighted material apart from this UFC must have the permission of the copyright holder" |
| FHWA and other federal manuals | US Government | 17 U.S.C. 105(a): "Copyright protection under this title is not available for any work of the United States Government" ([Cornell LII](https://www.law.cornell.edu/uscode/text/17/105)) | Usable; check each document for contractor-authored or embedded third-party material. Individual FHWA manuals were not checked `[unverified]` |
| State DOT standard specifications | The state | Section 105 does not cover states. Florida courts held a county official could not assert copyright in public records (Microdecisions, Inc. v. Skinner, Fla. 2d DCA 2004, [opinion](https://law.justia.com/cases/florida/second-district-court-of-appeal/2004/2d03-3346.html)) `[unverified: search summary]`; other states differ | Check per state before quoting; no state DOT's own terms were checked `[unverified]` |

**What the case law says about codes incorporated into law.** Background only; none of it is needed to justify the hook.

| Case | Holding as reported | Limit |
| --- | --- | --- |
| Veeck v. SBCCI (5th Cir. 2002, en banc) | Model codes enacted into law may be copied as "the law" ([trade-press summary](https://constructiondive.com/news/icc-v-upcodes-can-a-private-organization-copyright-the-law/558723)) `[unverified: opinion not opened]` | Fifth Circuit; codes adopted wholesale |
| Georgia v. Public.Resource.Org (US 2020) | Works authored by legislators or judges in their official duties cannot be copyrighted; ICC reads it as not reaching privately authored codes ([ICC statement](https://www.iccsafe.org/building-safety-journal/bsj-hits/supreme-court-decision-bolsters-the-code-councils-copyright-case/)) `[unverified: search summary]` | The doctrine turns on who the author is |
| ASTM v. Public.Resource.Org, 82 F.4th 1262 (D.C. Cir. 2023) | Non-commercial dissemination of standards incorporated by reference into law is fair use ([Copyright Office summary](https://www.copyright.gov/fair-use/summaries/amsoc-publicresourceorg-dccirc2023.pdf)). The 2017 district ruling had held the copyrights "were not stripped upon the incorporation by reference" ([Copyright Office summary](https://www.copyright.gov/fair-use/summaries/am-soc'y-public-resource-org-13-cv-01215.pdf)) `[unverified: 2017 summary not re-opened in the fact-check]` | Fair use, not loss of copyright; non-commercial defendant |
| Canadian Standards Association v. P.S. Knight, No. 23-50081 (5th Cir. July 16, 2024); reporter citation 112 F.4th 298 and cert. denied 2025-01-21 are `[unverified: not in the opinion PDF]` | Applying Veeck, the court reversed summary judgment and vacated a permanent injunction that had favored the code publisher; the seven model codes had been incorporated by reference into Canadian law and none into US law ([opinion](https://www.ca5.uscourts.gov/Opinions/pub/23/23-50081-CV0.pdf)) | Fifth Circuit; rests on Veeck, 293 F.3d 791 (5th Cir. 2002) (en banc) |
| ASTM v. UpCodes, 172 F.4th 253 (3d Cir. 2026) | Affirmed denial of a preliminary injunction: a for-profit site is likely to succeed on fair use for posting, free and verbatim, standards incorporated by reference into law ([Copyright Office summary](https://www.copyright.gov/fair-use/summaries/ASTM-v-UpCodes-Inc-172-F-4th-253-3d-Cir-2026.pdf)) | Preliminary-injunction posture, not a final merits ruling |
| Pro Codes Act (H.R. 4072, introduced 2025-06-23; S. 4145, "Pro Codes Act of 2026", introduced 2026-03-19; each referred to the Judiciary committee of its chamber) | Would let a standard incorporated by reference retain copyright protection if the publisher makes it publicly accessible online at no monetary cost ([S. 4145 text](https://www.govinfo.gov/content/pkg/BILLS-119s4145is/html/BILLS-119s4145is.htm), [H.R. 4072 text](https://www.govinfo.gov/content/pkg/BILLS-119hr4072ih/html/BILLS-119hr4072ih.htm)). Action after introduction was not checked `[unverified]` | Could change the picture |

**A legally safe approach for the hook** (`PROPOSED`; not legal advice, and worth an hour of counsel before any commercial distribution):

1. A rule-pack entry holds only: document identifier and edition, clause / equation / table number, parameter name, numeric value, unit, and a one-line rationale written in the author's own words. 17 U.S.C. 102(b) excludes any "idea, procedure, process, system, method of operation, concept, principle, or discovery" from protection ([Cornell LII](https://www.law.cornell.edu/uscode/text/17/102)); the expression is what is protected, so none of it is copied.
2. No quoted sentences, no figures, no bulk transcription of a table. A full table copied cell by cell is the riskiest thing a pack could contain; hold only the values a rule actually checks.
3. Each entry links to the publisher's page for the document, not to a copy.
4. Packs for copyrighted codes stay small in the public repo (the handful of parameters the demo exercises). A buyer's full pack is authored on-prem from the buyer's licensed copy and never shipped.
5. Prefer federal sources (UFC, FHWA) wherever a rule needs explanatory text in the repo or in a RAG corpus.
6. Follow the pattern the open libraries already use: structuralcodes and Blueprints implement formulas as functions organized by code document and edition, under Apache-2.0 and MIT, with a disclaimer that "Users are responsible for verifying results and ensuring compliance with applicable codes" ([Blueprints README](https://github.com/Blueprints-org/blueprints), [DISCLAIMER](https://github.com/Blueprints-org/blueprints/blob/main/DISCLAIMER.md)).

**Open-source code-checking and calculation libraries.**

| Library | Version (released) | License | Scope |
| --- | --- | --- | --- |
| [structuralcodes](https://github.com/fib-international/structuralcodes) (fib) | 0.7.3 (2026-10-29) | Apache-2.0 | Concrete: `ec2_2004`, `ec2_2023`, `mc2010`, `mc2020` (directory listing of `structuralcodes/codes`) |
| [Blueprints](https://github.com/Blueprints-org/blueprints) (PyPI `blue-prints`) | 0.8.0 (2026-10-24) | MIT | Eurocode formulas by document: `en_1992_1_1_2004`, `en_1993_1_1_2005`, `en_1993_1_1_2022`, `en_1993_1_8_2005`, `en_1995_1_1_2004`, `en_1995_1_1_2023`, `nen_9997_1_c2_2017`, national annex, and more |
| [PyNite](https://github.com/JWock82/Pynite) (PyPI `PyNiteFEA`) | 3.2.1 (2026-10-29) | MIT | 3D frame finite-element analysis; a deterministic source of golden values |
| [concreteproperties](https://github.com/robbievanleeuwen/concrete-properties) | 0.8.0 (2026-07-06) | MIT | Reinforced-concrete section analysis; Python >= 3.12 |
| [eurocodepy](https://github.com/pcachim/eurocodepy) | 2027.0.12 (2026-10-20) | LGPLv3 per PyPI classifier; GitHub reports NOASSERTION `[unverified]` | Eurocode calculations; 60 stars |
| [handcalcs](https://github.com/connorferster/handcalcs) | 1.11.0 (2026-01-23) | Apache-2.0 | Renders Python calculations as LaTeX; useful for showing a check in the audit trail, not a checker |

US codes (PyPI JSON API and repository metadata, 2026-11-05): [`pyaisc360`](https://pypi.org/project/pyaisc360/) 0.1.1 (2026-09-22, MIT) describes itself as "AISC 360-16 steel design checks as a typed, traceable Python library"; its repository was created 2026-08-18 and has one author and no stars. [`asce7`](https://pypi.org/project/asce7/) 0.1 (2021-10-27, MIT) has a single release. [`libtalley`](https://pypi.org/project/libtalley/) 5.0.0 (2023-12-11, MIT) is "A collection of helpful functions and doodads" with a `steeldesign.py` module; its code-check coverage was not read `[unverified]`. None was evaluated for correctness.

### 4. M&S ground truth

**Invariants usable as checks.**

| Invariant | Check | Type |
| --- | --- | --- |
| Dimensional consistency | Call the function under test with pint quantities; a `DimensionalityError` fails the test. Statically: the suffix and constant rules from section 1 | Deterministic at test time; heuristic statically |
| Conservation (energy, momentum, mass) | Property test: after N fixed steps of a closed system the conserved quantity stays within a stated relative tolerance of its initial value | Deterministic given a fixed step and seed |
| Stability conditions | An explicit time step must satisfy the scheme's bound (for example the Courant condition for advection); the check asserts the bound from the step size, grid spacing and maximum speed the code declares | Deterministic. Textbook material; no source opened `[unverified]` |
| Fixed-timestep determinism | Same inputs, same step count, same binary: outputs equal within a tight tolerance across two runs. Unity's fixed step is a project setting: `Time.fixedDeltaTime` is "The interval in seconds of in-game time at which physics and other fixed frame rate updates ... are performed" ([Unity 6000.6 docs](https://docs.unity.com/en-us/engine/current/script-reference/unityengine/time/fixeddeltatime)); a Unity sample project carries `Fixed Timestep: 0.02` and `Maximum Allowed Timestep: 0.33333334` in `ProjectSettings/TimeManager.asset` ([example](https://github.com/Unity-Technologies/EntityComponentSystemSamples/blob/master/EntitiesSamples/ProjectSettings/TimeManager.asset)) | Literal drift on `TimeManager.asset` is a cheap, text-level rule. Bit-identical results across CPUs or platforms are not a safe assumption `[unverified]` |
| Tolerance constants | Any change that loosens an `rtol`, `atol`, `abs`, `rel`, `epsilon` or `tolerance` literal, or replaces a tolerance compare with none, is flagged | Deterministic |
| Unit scale and axis conventions between tools | Blender's FBX exporter (add-on version 5.15.0 in Blender `main`): `global_scale` default 1.0; `apply_unit_scale` ("Apply Unit") default True; `apply_scale_options` with `FBX_SCALE_NONE` "All Local", `FBX_SCALE_UNITS`, `FBX_SCALE_CUSTOM`, `FBX_SCALE_ALL`; default axes `axis_forward='-Z'`, `axis_up='Y'`; `bake_space_transform` ("Apply Transform") default False and labelled experimental ([source](https://github.com/blender/blender/blob/main/scripts/addons_core/io_scene_fbx/__init__.py)). Unity's importer: "Unity's physics system expects 1 m in the game world to be 1 unit in the imported file"; `Convert Units` "Converts the model scaling defined in the model file to Unity's scale"; `Bake Axis Conversion` bakes axis conversion into asset data ([Unity 6000.6 manual](https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/importing/fbximporter-model)) | The rule compares export call arguments in Blender scripts and importer fields in Unity `.meta` files against one declared project convention. `globalScale`, `useFileScale`, `useFileUnits` and `bakeAxisConversion` are documented `ModelImporter` properties, and Unity's axis system is "left handed, Z forward, Y-up" ([Unity 6000.6 scripting reference](https://docs.unity.com/en-us/engine/current/script-reference/unityeditor/modelimporter)). That the serialized keys in a `.fbx.meta` file carry the same names was seen only in a third-party sample file `[unverified]`; read the keys from a real `.meta` in the chosen corpus before fixing the rule. Blender being Z-up right-handed is consistent with the exporter defaults but was not read from a primary page `[unverified]` |

**Floating-point comparison practice** (defaults read from each tool's documentation):

| Tool | Defaults | Formula | Symmetric? |
| --- | --- | --- | --- |
| `math.isclose(a, b)` ([Python 3.15 docs](https://docs.python.org/3/library/math.html#math.isclose)) | `rel_tol=1e-09`, `abs_tol=0.0` | `abs(a-b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)` | Yes. Comparing to 0 always fails unless `abs_tol` is set |
| `numpy.testing.assert_allclose(actual, desired)` ([NumPy 2.5 docs](https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html)) | `rtol=1e-07`, `atol=0`, `equal_nan=True`, `strict=False` | difference compared to `atol + rtol * abs(desired)` | No; `desired` is the reference. Use `strict=True` to stop scalar broadcasting hiding a shape error |
| `numpy.isclose` / `allclose` | `rtol=1e-05`, `atol=1e-08` (as stated in the [pytest docs](https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx)) | relative to `b` | No |
| `pytest.approx(expected)` ([pytest docs](https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx), page shows 9.0.2; PyPI has 9.2.0) | `rel=1e-6`, `abs=1e-12` | passes if either tolerance is met; passing only `abs` disables `rel` | No; relative to `expected`. NaN equals nothing unless `nan_ok=True` |
| `pytest-regressions` `num_regression.check` ([API](https://pytest-regressions.readthedocs.io/en/latest/api.html); 2.11.0, MIT) | "If not provided, will use defaults from numpy's isclose function"; per-key `tolerances`, `default_tolerance=dict(atol=..., rtol=...)` | golden values stored as CSV | – |
| IDS (IFC property values) | 1e-6 relative plus 1e-6 absolute | `x*(1 ± 1e-6) ± 1e-6` | – |

Engineering rounding: NIST SP 811 B.7.2 says a converted value is rounded "to the number of significant digits" consistent with the unconverted value ([SP 811 App. B](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors)). That is the rule for answer drift: a prose number is compared at the precision it was written with.

### 5. Operational definitions of numerical drift

| Kind | Definition | Detector | Fails when |
| --- | --- | --- | --- |
| (a) Literal drift | Between a base and a head revision, a numeric literal, unit-conversion constant, tolerance or CRS code is changed, added or removed without a matching allow-list entry | Syntax-tree literal diff with context | A protected literal changes and no allow-list entry covers it |
| (b) Result drift | The output of a deterministic computation differs from its golden value beyond the tolerance stored with that value | Golden-value comparison after unit normalization | `abs(actual - golden) > atol + rtol * abs(golden)` in SI |
| (c) Answer drift | A number in generated prose (answer, PR comment, docstring, commit message) has no matching value in the sources the generation was given | Numeric-claim extraction and grounding | A quantity in the output matches no source quantity at the precision written |
| (d) Run-to-run nondeterminism | Repeating the same task with the same inputs and seed yields different numeric results | N repeated runs, compare extracted numbers | Any variance in a deterministic tool's output; for LLM prose, report the rate and fail above a threshold |

**(a) Literal drift detector.**

- Parse both revisions to syntax trees and collect numeric-literal nodes with context: file, enclosing function or class, and role (assignment target name, call name plus keyword or argument position, config key path). Match literals across revisions by that context key, not by line number, so reformatting and moved code do not fire.
- Parsers: Python stdlib `ast` plus `tokenize` (keeps the literal's spelling, `1e-3` versus `0.001`), or LibCST 1.9.0 (MIT) for lossless trees; Tree-sitter 0.26.0 (MIT) for C#, C++, shell and others, reusing the chunker's parse. YAML and JSON (Unity `TimeManager.asset`, QGIS and FME project files) diff by key path.
- Classify each literal: conversion constant (exact or near match in the constant table generated from pint), CRS code (argument of a CRS constructor or the pattern `EPSG:\d+`), tolerance (keyword or name in a configurable set: `rtol`, `atol`, `abs`, `rel`, `tol`, `eps`, `tolerance`), code parameter (name in a rule pack), other.
- Severity: changed conversion constant, changed CRS code, loosened tolerance, changed rule-pack parameter: `error`. New literal that near-misses a known constant (`0.3048006`, `3.28`, `2.54` where `25.4` fits the names): `warning`. Any other changed literal in a path the repo marks protected: `warning`; elsewhere: `note`.
- Allow-list: a reviewed file (for example `.stdcheck/allow.yaml`) with entries `{path, context, old, new, reason, approved_by, expires}`. In the gateway, a human approving a flagged literal change writes the entry and the audit record in one step, so the allow-list is itself audited.

**(b) Result drift detector.** Golden record: `{id, value, unit, rtol, atol, source, produced_by, env}`. Compare after converting both sides to SI with pint. Use the `assert_allclose` form (`atol + rtol * |golden|`, golden as the reference) so the behaviour near zero is explicit. Arrays use `strict=True`. Golden values come from an independent path where possible (a closed-form solution, pyproj for a known control point, PyNite for a frame, a worked example in a federal manual), not from the code under test.

**(c) Answer drift detector.** Extract `(value, unit, span)` triples from the generated text by regex plus pint unit parsing; [quantulum3](https://pypi.org/project/quantulum3/) 0.10.0 (MIT, "Extract quantities from unstructured text") is an optional helper. Exclude dates, ordinals, list numbers, version strings, clause numbers and line references by pattern. Build the source set the same way from retrieved chunks and tool outputs. A claim is grounded if a source value in the same dimension equals it after unit conversion at the claim's written precision. v1 accepts direct matches and single unit conversions; sums and other derived values are reported as `review`, not failed.

**(d) Nondeterminism detector.** Run each eval case N times (3 to 5) with a fixed seed and compare the numbers extracted in (b) and (c). vLLM: "does not guarantee the reproducibility of the results by default, for the sake of performance"; in V1 `seed` defaults to 0; reproducibility holds only on the same hardware and version; online serving needs batch invariance ([vLLM docs](https://docs.vllm.ai/en/latest/usage/reproducibility/)). A deployment may run several engines on different hardware, so identical text across endpoints is not a valid pass criterion; identical verified numbers is. llama.cpp and MLX determinism were not researched `[unverified]`.

**Tolerance practice** (`PROPOSED` defaults, each overridable per golden value): pure arithmetic in one environment, `rtol=1e-9`; floating-point pipelines across platforms, `rtol=1e-6`; projected coordinates, `atol=0.001` m; geographic coordinates, `atol=1e-8` degree (about 1 mm on the ground, my arithmetic); IFC property values, the IDS rule; prose numbers, the written precision. Never compare floats with `==` in generated tests.

### 6. Hook mechanics

**One library, three entry points.**

| Entry point | Call | Behaviour |
| --- | --- | --- |
| Pre-commit and CI | Console script, for example `stdcheck check --diff <base>..<head> --format sarif|json|md`, shipped with a `.pre-commit-hooks.yaml`. pre-commit 4.7.0 passes staged filenames after `args`; a hook fails by exiting non-zero; `language: python` installs the package in an isolated environment ([pre-commit docs](https://pre-commit.com/)) | Exit 1 if any `error` finding is not suppressed or allow-listed |
| Gateway (LangGraph) | A node that calls the same Python function on the proposed edit (post-edit, pre-approval) and puts the findings in the HITL payload. `interrupt` is imported from `langgraph.types`, needs a checkpointer and a `thread_id`, and resumes with `Command(resume=...)`; when a node resumes it restarts from the beginning, so code before `interrupt()` runs again ([LangGraph docs](https://docs.langchain.com/oss/python/langgraph/interrupts); the page's only version floor, `langgraph>=1.2.12`, applies to interrupt response schemas, not to `interrupt()` itself; PyPI has langgraph 1.2.20). The `interrupt()` payload must be a JSON-serializable value, so `Finding` must serialize to plain JSON | The check must be pure and idempotent because the node re-executes on resume; a deterministic library satisfies that. `error` blocks or forces an explicit override with a reason; `warning` annotates the approval card. Findings and the decision go to the audit trail |
| PR bot sub-agent tool | A tool `standards_check(diff | files, packs) -> findings` with a JSON schema; the sub-agent explains and prioritizes findings, and may propose candidates for `review`, but cannot create or delete a finding | The review comment cites rule ID, clause citation and the deterministic evidence |

**Findings schema: is SARIF 2.1.0 a good interchange format?** Yes for export, no as the internal model.

- It is the only version GitHub code scanning accepts ("Code scanning only supports SARIF version `2.1.0`"); limits include 10 MB gzip-compressed per file, 25,000 results per run with the top 5,000 shown, and 20 runs per file ([GitHub docs](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)). The current standard is "Version 2.1.0 Plus Errata 01", 2023-08-28 ([OASIS](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)).
- The schema has what the hook needs ([official JSON schema](https://github.com/oasis-tcs/sarif-spec/blob/main/sarif-2.1/schema/sarif-schema-2.1.0.json)): `result.level` in `none | note | warning | error`; `result.kind` in `notApplicable | pass | fail | review | open | informational`; `baselineState` in `new | unchanged | updated | absent`; `suppressions[]` with `kind` `inSource | external`, `status` `accepted | underReview | rejected` and `justification`; `fixes[]`; `partialFingerprints`; `properties` bags for domain data; `reportingDescriptor.helpUri` and `relationships` for clause citations.
- Costs: only `message` is required by the schema, but GitHub also requires `locations[]` with a physical file region and uses `partialFingerprints` (`primaryLocationLineHash`) to de-duplicate; alerts show in a pull request only when every flagged line is in the diff. Result drift and answer drift have no natural source line, so they map poorly.
- Availability: "If you want to use code scanning on private repositories, you need a GitHub Code Security license" ([GitHub docs](https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning)); code scanning is among the features "enabled for public repositories by default" ([GitHub docs](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)). The `aia-` repos are public, so the demo works; a buyer on a self-hosted forge needs the Markdown or JSON path. Whether Gitea ingests SARIF was not checked `[unverified]`.
- Tooling: [`sarif-om`](https://pypi.org/project/sarif-om/) 1.0.4 dates from 2019-10-05. Write the few needed objects by hand and validate with `jsonschema` 4.26.0 (MIT) against the official schema.

**Native `Finding` (`PROPOSED` fields):** `rule_id`, `pack`, `domain`, `level` (`error | warning | note`), `kind` (`fail | review | informational`), `basis` (`deterministic | heuristic | llm_proposed_verified`), `message`, `location` (file, region, symbol) or `subject` (eval case ID, artifact ID), `expected` and `actual` as `{value, unit}`, `tolerance`, `citation` (`{document, edition, clause, url}`), `evidence` (snippet, command, library versions), `fingerprint`, `suppression`.

**Severity model (`PROPOSED`).**

| Level | Meaning | Who may emit | Effect |
| --- | --- | --- | --- |
| `error` | A deterministic check proved a wrong or changed number | `deterministic` rules only | Fails CI and the eval case; gateway blocks or requires an override with a reason |
| `warning` | Likely wrong; needs a human | `deterministic` or `heuristic` | Annotates; does not fail unless the repo opts in |
| `note` | Informational (a conversion happens here; this CRS is ftUS) | Any | Shown on request |

`kind = review` marks findings that ask a question rather than assert a fault (which foot, which edition). An LLM proposal alone never yields a finding.

**Rule-pack format (`PROPOSED`): YAML manifest plus Python plugins.** A pack is a directory with `pack.yaml` (pack ID, version, domain, source documents with edition and URL) and rule entries: `id`, `title`, `level`, `kind`, `detector` (name of a registered Python callable), `params`, `citation`, `rationale` (own words), `fixtures` (`bad/` and `good/` examples that double as the rule's tests). Detectors are Python functions registered through an entry-point group, so a buyer can add a private pack without forking. IFC rules stay in native `.ids` files that the pack references and ifctester runs; do not re-express IDS in YAML. Prior art for YAML pattern rules: Semgrep 1.183.0 (LGPL-2.1-or-later) and ast-grep 0.51.1 (MIT); either could later host the pure-pattern rules, but neither resolves units or CRS codes.

**False-positive handling.**

1. Inline suppression with a mandatory reason, for example `# stdcheck: ignore[GIS002] reason="lat/long order intended for this API"`, exported as a SARIF `inSource` suppression with `justification`.
2. Baseline file at adoption: existing findings are recorded and reported as `unchanged`; only `new` findings gate. This is what lets the hook be switched on for a legacy repo.
3. The allow-list for intended literal changes (section 5a), with expiry.
4. Per-rule precision: every rule ships seeded good and bad fixtures and is run over the Gate 1 corpora before it may emit `error`; a rule with poor measured precision is demoted to `warning` or `note`. Record the measured counts in the pack.
5. Per-repo configuration for the name-suffix table, protected paths and the project's declared conventions (CRS, units, up axis, scale).

### 7. The smallest honest, demonstrable hook

Twelve rules, ranked by credibility per hour. The first eight are the v1 floor; the last four are added inside the domain projects if time allows. Hours are my estimates for a solo build with tests.

| # | Rule | Domain | Basis | What it proves in a demo | Est. h |
| --- | --- | --- | --- | --- | --- |
| 1 | `NUM001` literal drift: protected numeric literal changed without allow-list entry | all | deterministic | An agent that "tidies" `0.3048` to `0.305`, or changes a load factor, is stopped before human approval | 4 |
| 2 | `NUM002` tolerance loosened, or float `==` in tests | all, M&S | deterministic | Generated tests cannot pass by widening `rtol` | 1.5 |
| 3 | `UNIT001` conversion constant: exact match annotated, near-miss and wrong-direction flagged (table generated from pint) | all | deterministic for exact; heuristic for direction | Catches truncated and inverted conversions | 2 |
| 4 | `GIS001` planar area, length, distance or buffer in a geographic CRS | GIS | heuristic static; deterministic on data | The classic silent GIS error, with geopandas' own warning text as evidence | 2 |
| 5 | `GIS002` axis order: `Transformer.from_crs` without `always_xy`; deprecated `+init=` / `pyproj.transform`; missing GDAL axis mapping strategy | GIS | deterministic | Swapped latitude and longitude | 1.5 |
| 6 | `GIS003` CRS code resolution: unknown or deprecated EPSG code; reports unit and datum; ftUS versus international foot mismatch with nearby constants | GIS | deterministic (pyproj) | The survey-foot story, with EPSG:2236 versus 26958 as the fixture | 2 |
| 7 | `AEC001` IFC units: unit assignment present, length scale as declared by the project, script scale equals file scale | AEC | deterministic (ifcopenshell) | A millimetre model read as metres | 1.5 |
| 8 | `AEC003` design-code citation and parameter integrity: every cited clause exists in the pack for that edition; parameter literals equal the pack values | AEC | deterministic | The reviewer bot checks a factor against the cited clause, with no code text in the repo | 2.5 |
| 9 | `AEC002` IDS conformance through ifctester (`Json` reporter mapped to findings) | AEC | deterministic | Uses the buildingSMART standard the buyer's BIM team already knows | 2 |
| 10 | `GIS004` GeoPackage metadata: `application_id`, required SRS rows, every layer's `srs_id` defined and not 0 or -1 | GIS | deterministic (`sqlite3`) | A data-level check, no GDAL | 1.5 |
| 11 | `MS001` scale and axis convention at the Blender to Unity boundary (FBX export arguments, importer settings) | M&S | deterministic against a declared convention | The 100x scale error | 2 |
| 12 | `MS002` fixed-timestep and physics settings drift (`TimeManager.asset` and similar) | M&S | deterministic | A changed physics step is a changed simulation | 1 |

Rules 1 to 8 total 17 h; rules 9 to 12 add 6.5 h. Shared scaffolding not counted above (`Finding` model, pack loader, CLI, JSON, Markdown and SARIF output, suppression and baseline) is about 6 h. So: 23 h for the v1 floor, 29.5 h for all twelve. Result drift (b), answer drift (c) and nondeterminism (d) are eval-harness detectors and belong to SDD-09's 16 h, not to this list.

What makes it honest: every `error` is reproducible from the command line with library versions in the evidence; each rule has a seeded failing fixture; the README states what is not checked (no geometric clash detection, no full design-code compliance, no vertical-datum transformation checks, no ArcPy or Revit execution).

## Options and trade-offs

**A. Units engine**

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| pint | Text registry, string parsing, US customary and survey units built in; needs Python >= 3.12 | BSD-3-Clause; registry can be extended with firm-specific units |
| astropy.units | Mature, but pulls a large package for one module | BSD-3-Clause; unusual choice outside astronomy |
| unyt | NumPy-first; smaller community | BSD-3-Clause |
| forallpeople | Pleasant for hand calculations; SI-centred, smaller project | Apache-2.0; pairs with handcalcs for calc sheets |

**B. Detecting unit errors in un-instrumented scripts**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Static heuristics (constants, name suffixes, docstrings) | Hours, not days; precision depends on naming discipline | Works on legacy scripts as they are; explainable |
| LLM annotates, deterministic checker verifies | More recall; needs the model, a prompt and a verification pass; candidate set varies run to run | Must run on the local model; every finding still has deterministic evidence |
| Annotation-based static checker (impunity style) | Requires annotating the corpus first | Firms will not annotate decades of scripts |
| Runtime instrumentation (pint `wraps`/`check`) | Precise, but only on code that can execute in WSL2 | ArcPy, Revit and Unity code cannot run in the hook |

**C. CRS engine**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| pyproj only | One wheel; all needed properties | MIT; grids must be mirrored for air-gapped use |
| GDAL/OGR bindings | Needs system libgdal matching the binding; install friction in WSL2 | MIT; many firms already have GDAL through QGIS or ArcGIS |
| Both | Widest coverage, two install paths to maintain | Same as above |

**D. GeoPackage conformance**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| `sqlite3` subset (three requirements) | About 1.5 h; no dependency | Covers the CRS-related failures only |
| `gdal driver gpkg validate` | One subprocess call if GDAL >= 3.13 is present; Ubuntu 24.04 and 26.04 package 3.8.4 and 3.12.2, so it is absent on a stock WSL2 install | Fuller check; optional integration |
| OGC ETS in TEAM Engine | Java service; out of budget | The authoritative result, if a contract demands it |

**E. AEC design-code ground truth**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Eurocode or fib Model Code through structuralcodes / Blueprints | Formulas already implemented under Apache-2.0 / MIT; least authoring | A US firm does not design to Eurocode; reads as a proof of mechanism |
| Small independently authored US pack (a few AISC 360 or ASCE 7 parameters with clause numbers) | A few hours of careful authoring; no mature library to lean on (`pyaisc360` 0.1.1 covers AISC 360-16 but is weeks old and single-author) | Recognizable to the buyer; needs the legal hygiene in section 3 |
| Federal criteria (UFC 3-301-01 and the values it sets) | Public-release text can be quoted and indexed | Directly relevant to firms doing federal work |
| A synthetic "firm standard" written for the demo | Free of rights issues; fast | Mirrors what a firm really enforces (its own CAD/BIM standards), but is not a recognized code |

**F. IFC checks**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| IDS files run by ifctester | Declarative; reporters exist | An open standard their BIM tools also read; LGPL dependency |
| Custom ifcopenshell code | Needed anyway for units; more code to test | Opaque to BIM staff |
| bSDD lookups | Extra integration | Hosted service; breaks the on-prem rule |

**G. Literal parser**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| stdlib `ast` + `tokenize` | No dependency; Python only | – |
| LibCST | Lossless Python trees; one more dependency | – |
| Tree-sitter (reuse the chunker's parse) | Multi-language; couples the hook to the chunker's API | One parsing stack to audit |

**H. Findings format**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Native JSON only | Fastest | No standard viewer |
| SARIF only | Forces file locations onto drift results that have none | Standard, but verbose |
| Native model with SARIF, JSON and Markdown serializers | A few extra hours | SARIF for GitHub-style viewers, Markdown for any forge, JSON for the audit store |

**I. Rule packs**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| YAML manifest + Python plugins | Small loader; rules testable by fixtures | Private packs without forking; citations visible to reviewers |
| Semgrep or ast-grep rules | Pattern rules for free; cannot resolve CRS or units | Familiar to security teams; a second tool to run |
| Python only | Least code now | Rules are not reviewable by non-programmers |

**J. Where the code lives and how it is funded**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Own small repo; 6 h scaffolding as new budget; `NUM001`, `NUM002`, `UNIT001` inside P3-05; domain rules inside P4-04/05/06 | Clean reuse by the three projects. Takes 7.5 h of P3-05's 16 h and adds 6 h on top of the 19.1 h deficit in E-01 | A separately installable, auditable component |
| Module inside the eval-harness repo, same funding split | No new repo overhead; hook and harness share the tolerance and golden-value code | Less visible as a product piece |
| A new workbook line for the full 23 h | Honest accounting; the largest addition to the deficit | Same component |
| Built only inside the PR bot (P4-05) | No new budget | GIS and M&S get no hook; contradicts "one shared core" |

**K. Gateway behaviour on findings**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Block on `error`, annotate on `warning` | Simple policy; needs an override path | Matches "wrong number = liability" |
| Annotate only | Trivial | Leaves the decision entirely to the reviewer |
| Block on `error`, with override recorded as an allow-list entry and audit event | A little more gateway work | Every exception has a name, a reason and an expiry |

## Recommended defaults

All `PROPOSED`.

- **A: pint.** Built-in survey foot, ksi and psi; the constant table is generated, not typed.
- **B: static heuristics in v1; LLM-annotate-then-verify as an optional mode in the PR bot.** Keeps every blocking finding deterministic.
- **C: pyproj only.** One wheel answers every CRS question the rules ask.
- **D: `sqlite3` subset in v1; `gdal driver gpkg validate` only as a roadmap integration for hosts that already have GDAL >= 3.13.** No hard dependency. Ubuntu 24.04 and 26.04 package GDAL 3.8.4 and 3.12.2, so the stock WSL2 environment cannot run the command; do not spend v1 hours on the integration or build demo content on it.
- **E: a small independently authored pack tied to one recognizable US document, plus UFC 3-301-01 where quotable text is needed; structuralcodes only as an independent source of golden values.** Recognizable to the buyer without reproducing code text. If the document chosen is AISC 360, evaluate `pyaisc360` (MIT; implements the 2016 edition, not 360-22) as a second golden-value source before authoring; it is too young to trust without spot checks against published worked examples. Which US document is Chad's call and belongs with the AEC corpus choice at Gate 1.
- **F: IDS + ifctester for information requirements, ifcopenshell for units; no bSDD in v1.** Open standard, on-prem.
- **G: stdlib `ast` + `tokenize` for Python first; Tree-sitter for other languages once the chunker's API is stable (after Gate 2).** Avoids blocking the hook on the chunker.
- **H: native `Finding` with SARIF 2.1.0, JSON and Markdown serializers.** SARIF where a viewer exists; nothing forced through it.
- **I: YAML manifest + Python plugins, IDS files referenced as-is.** Reviewable citations, extensible on-prem.
- **J: first row (own small repo, 6 h `GAP`, cross-domain rules in P3-05, domain rules in P4-04/05/06, v1 floor of eight rules).** The only option that keeps one shared core without a large new budget line. The cost is real: P3-05 keeps 8.5 h for the rest of the harness.
- **K: block on `error` with an audited override that writes the allow-list.** The override is the HITL demo.
- **Tolerances: stored per golden value; `assert_allclose` semantics with the golden value as reference.** Library defaults differ by orders of magnitude.

## Risks, gotchas and unknowns

- **Heuristic rules will be noisy on real corpora.** Phriky Units reached 87% true positives only for its high-confidence class. Trigger: more than one false positive in five on a Gate 1 corpus. Fallback: demote the rule to `note` and keep the demo on the deterministic rules.
- **P3-05 is squeezed.** If the cross-domain rules take 7.5 h of its 16 h, result drift, answer drift and nondeterminism detection share 8.5 h with the rest of the harness. Trigger: P3-05 past 12 h with answer drift not started. Fallback: ship answer drift as a reported metric, not a gate.
- **Python floor.** pint 0.26.2, pyproj 3.8.0, NumPy 2.5.4 and concreteproperties 0.8.0 require Python >= 3.12; ifcopenshell 0.9.0.post1 supports 3.10 to 3.15. The WSL2 environment needs Python 3.12 or newer for the hook.
- **ifctester's interface moves between releases.** CLI flags and reporter names were re-read on the v0.9.0 tag (a `Sqlite` reporter was added since v0.8.0). Pin the `ifctester` and `ifcopenshell` versions when the SDD freezes an interface.
- **PROJ grids on an air-gapped box.** Without mirrored grids, the best datum transformation is unavailable; a rule that checks `best_available` will fire on every affected pair until grids are installed.
- **Allow-list abuse.** If an agent can write the allow-list, literal drift is unguarded. The allow-list path must be a protected write behind HITL.
- **Answer-drift extraction is the least mature detector.** Numbers in prose are ambiguous (ranges, percentages, counts, clause numbers). Expect to tune exclusion patterns per project; report a grounding rate before making it a hard fail.
- **Design-code packs carry professional-liability optics.** A demo that says "complies with ASCE 7" overclaims. Wording must stay at "matches the cited parameter", with a disclaimer like Blueprints'.
- **Legal landscape is moving.** The Third Circuit ruling is at the preliminary-injunction stage and the Pro Codes Act is pending. The numbers-and-citations pattern does not depend on either outcome.
- **Second-generation Eurocodes** overlap the first generation until 2028; a clause number without an edition is ambiguous.
- **GitHub pull-request annotations from SARIF** appear only for lines inside the diff; a finding about an unchanged line that the change makes wrong will not show inline.
- **Unknowns:** AISC, ACI and ICC reuse terms; state DOT terms; whether Gitea or GitLab self-managed ingest SARIF; llama.cpp and MLX run-to-run determinism; the serialized key names in Unity `.meta` files for importer scale (the `ModelImporter` API names are confirmed); which Ubuntu release the WSL2 environment runs; whether `pyaisc360` produces correct results (not evaluated); whether any open-source library implements ACI 318 checks (none found; the search was not exhaustive).

## Things that contradict the plan's assumptions

1. **The hook has no hours (E-07), and an honest v1 costs about 23 h including scaffolding** (eight rules), about 29.5 h for twelve. HANDOFF.md §3 places it in Phases 2–3; the workbook mentions it only inside P4-05. If it is built only inside P4-05's 30 h, the PR bot loses most of its budget and the GIS and M&S projects have no hook. Any new line adds to the 19.1 h deficit recorded in E-01.
2. **A design-code ground truth for AEC cannot mean a design-code document in a public repo or a public RAG corpus.** ASCE 7, ACI 318, the ICC codes and the Eurocodes are copyrighted; AISC 360 is free to download but not free to republish. The standards-check sub-agent needs a design-code reference; that reference has to be a federal document (UFC, FHWA), an independently authored parameter pack, or a synthetic firm standard.
3. **Mature open code-checking libraries do not cover the US codes a US buyer uses.** structuralcodes and Blueprints implement Eurocode and fib Model Code. The US-code packages found are young or narrow (`pyaisc360` 0.1.1, AISC 360-16, first released 2026-09-22; `asce7` 0.1, one release in 2021). A US-code demo needs an authored pack; a library can at most cross-check it.
4. **The survey foot's 2022 deprecation does not make ftUS data wrong.** NIST deprecated the unit on 2022-12-31, but SPCS2022 is not adopted and NAD83 State Plane ftUS codes remain in everyday use. A rule that errors on ftUS would be wrong on real data; it must be a `review` finding.
5. **GIS ground truth should not depend on running the buyer's tools in the build environment.** ArcPy needs a licensed Esri install, which WSL2 does not have; PyQGIS can be installed in WSL2 Ubuntu, but only as a system-level QGIS package; GDAL's GeoPackage validator needs GDAL >= 3.13 with Python bindings, and Ubuntu 24.04 and 26.04 package 3.8.4 and 3.12.2. Ground truth comes from pyproj and SQLite; ArcPy and PyQGIS rules are static in v1.
6. **"Numerical drift = fail" cannot be applied to raw model output.** vLLM does not guarantee reproducible results by default, and when configured only on the same hardware and version; the capstone may route across several engines on different hardware. The pass criterion has to be on verified numbers extracted from outputs and on deterministic tool results, with nondeterminism measured as its own metric.
7. **SARIF in pull requests depends on GitHub code scanning**, which needs a Code Security license for private repositories. Fine for the public `aia-` repos; not a given for an on-prem buyer's forge.

## Sources

All accessed 2026-11-05.

Repository and planning files
- Planning notes (private) — shared-core definition; PR bot standards sub-agent.
- Planning notes (private) — E-01 (19.1 h deficit), E-07 (hook unbudgeted); P3-05 16 h, P4-05 30 h, P4-06 30 h.

Package metadata
- `https://pypi.org/pypi/<name>/json` for pint, astropy, unyt, forallpeople, quantities, impunity, pint-pandas, pint-xarray, pyproj, geopandas, gdal, ifcopenshell, ifctester, bsdd, structuralcodes, blue-prints, PyNiteFEA, concreteproperties, eurocodepy, handcalcs, libcst, tree-sitter, pytest, numpy, pytest-regressions, sarif-om, jsonschema, semgrep, ast-grep-cli, quantulum3, pre-commit — versions, release dates, licenses, Python requirements.
- `https://api.github.com/repos/<owner>/<repo>` for the repositories named in the tables — SPDX license, last push, stars.

Units
- https://github.com/hgrecco/pint/blob/master/pint/default_en.txt — `survey_foot`, `ksi`, `psi` definitions.
- https://github.com/hgrecco/pint/blob/master/pint/registry_helpers.py and https://github.com/hgrecco/pint/blob/master/pint/errors.py — `check`, `wraps`, `DimensionalityError`.
- https://par.nsf.gov/servlets/purl/10059721 — Phriky Units paper (213 systems, 11%, 87%).
- https://arxiv.org/pdf/2210.09136 — SA4U (search summary only).
- https://www.cl.cam.ac.uk/~mrd45/se4science19.pdf — CamFort units and ML hints (search summary only).
- https://blog.trailofbits.com/2026/03/25/try-our-new-dimensional-analysis-claude-plugin/ — LLM-annotate, mechanical-verify method; 93% versus 50% recall.
- https://docs.astral.sh/ruff/rules/magic-value-comparison/ — PLR2004 scope and default ignore list.

GIS
- https://pyproj4.github.io/pyproj/stable/gotchas.html — `Proj` versus `Transformer`, `+init=` deprecation, lossy PROJ strings.
- https://pyproj4.github.io/pyproj/stable/api/transformer.html — `always_xy`, `only_best`, `allow_ballpark`, `TransformerGroup`.
- https://pyproj4.github.io/pyproj/stable/api/crs/crs.html — `is_geographic`, `is_deprecated`, `axis_info`, `to_epsg`.
- https://github.com/pyproj4/pyproj/blob/main/pyproj/_crs.pyi — `Axis.unit_name`, `unit_conversion_factor`.
- https://pyproj4.github.io/pyproj/stable/transformation_grids.html — missing grids, `best_available`, `cdn.proj.org`, `pyproj sync`.
- https://gdal.org/en/stable/tutorials/osr_api_tut.html — axis mapping strategy, default since GDAL 3.0, vertical and linear units.
- https://gdal.org/en/stable/programs/gdal_driver_gpkg_validate.html — `gdal driver gpkg validate`, GDAL 3.13.
- https://lists.osgeo.org/pipermail/gdal-dev/2020-March/051883.html — `validate_gpkg.py` versus the OGC suite (search summary).
- https://opengeospatial.github.io/ets-gpkg12 — OGC GeoPackage test suite (search summary).
- https://www.geopackage.org/spec/ — GeoPackage 1.4.
- https://github.com/opengeospatial/geopackage/blob/master/spec/core/1_base.adoc — Requirements 11 and 12, `application_id`.
- https://www.nist.gov/pml/us-surveyfoot — definitions, deprecation date, Federal Register documents.
- https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors — B.6 foot relationship, B.7.2 rounding.
- https://geodesy.noaa.gov/datums/newdatums/TrackOurProgress.shtml — NSRS modernization status.
- https://epsg.io/2236.json, https://epsg.io/6438.json, https://epsg.io/26958.json, https://epsg.io/4326.json, https://epsg.io/5703.json, https://epsg.io/6360.json — CRS names, axes, units.
- https://github.com/geopandas/geopandas/blob/main/geopandas/array.py — geographic-CRS warning text.
- https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html — area note.
- https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/spatialreference.html — ArcPy `SpatialReference` properties.
- https://doc.esri.com/en/arcgis-pro/latest/tool-reference/environment-settings/geographic-transformations.html — `arcpy.env.geographicTransformations`.
- https://qgis.org/pyqgis/master/core/QgsDistanceArea.html — ellipsoidal versus Cartesian measurement.

AEC
- https://github.com/buildingSMART/IDS (releases, `Schema/ids.xsd`, `LICENSE`, `Documentation/UserManual/README.md`, `property-facet.md`, `ImplementersDocumentation/developer-guide.md`) — IDS 1.0 status, facets, SI rule, precision rule, CC BY-ND 4.0.
- https://github.com/IfcOpenShell/IfcOpenShell/tree/v0.9.0/src/ifctester — CLI flags and reporters.
- https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifcopenshell-python/ifcopenshell/validate.py and https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifcopenshell-python/ifcopenshell/util/unit.py — validation CLI, unit functions.
- https://github.com/buildingSMART/bSDD — bSDD description.
- https://github.com/fib-international/structuralcodes — implemented codes.
- https://github.com/Blueprints-org/blueprints (README, DISCLAIMER, `blueprints/codes/eurocode`) — scope and disclaimer.
- https://aisc.org/publications/steel-standards/aisc-360 — AISC 360-22 free download (search summary).
- https://asce.org/asce-7 and https://www.iccsafe.org/building-safety-journal/bsj-technical/release-of-asce-sei-7-22-brings-important-changes-to-structural-loading-standard/ — ASCE 7-22 access (search summary).
- https://eurocodes.jrc.ec.europa.eu/faq and https://eurocodes.jrc.ec.europa.eu/second-generation-eurocodes — Eurocode copyright and second-generation dates (search summary).
- https://www.wbdg.org/FFC/DOD/UFC/ufc_3_301_01_2023_c3.pdf — UFC public-release marking and embedded-copyright notice.
- https://www.law.cornell.edu/uscode/text/17/102 and https://www.law.cornell.edu/uscode/text/17/105 — 17 U.S.C. 102(b), 105(a).
- https://www.copyright.gov/fair-use/summaries/ASTM-v-UpCodes-Inc-172-F-4th-253-3d-Cir-2026.pdf — Third Circuit 2026.
- https://www.copyright.gov/fair-use/summaries/am-soc'y-public-resource-org-13-cv-01215.pdf — D.D.C. 2017 ruling.
- https://www.copyright.gov/fair-use/summaries/amsoc-publicresourceorg-dccirc2023.pdf — D.C. Circuit 2023 (Copyright Office summary; replaces the Justia and law-firm links, which were never opened).
- https://tushnet.com/2024/10/16/for-profit-company-can-republish-astm-standards-incorporated-by-reference-into-law/ — E.D. Pa. 2024 ruling that the Third Circuit affirmed.
- https://www.ca5.uscourts.gov/Opinions/pub/23/23-50081-CV0.pdf — CSA v. P.S. Knight (opinion, pages 1–3 read in the fact-check).
- https://www.iccsafe.org/building-safety-journal/bsj-hits/supreme-court-decision-bolsters-the-code-councils-copyright-case/ — ICC's position after Georgia v. Public.Resource.Org (search summary).
- https://constructiondive.com/news/icc-v-upcodes-can-a-private-organization-copyright-the-law/558723 — Veeck and ICC v. UpCodes background (search summary).
- https://law.justia.com/cases/florida/second-district-court-of-appeal/2004/2d03-3346.html — Microdecisions v. Skinner (search summary).

M&S and numerics
- https://github.com/blender/blender/blob/main/scripts/addons_core/io_scene_fbx/__init__.py — FBX exporter options and defaults.
- https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/importing/fbximporter-model — Scale Factor, Convert Units, Bake Axis Conversion.
- https://docs.unity.com/en-us/engine/current/script-reference/unityengine/time/fixeddeltatime — `fixedDeltaTime`.
- https://github.com/Unity-Technologies/EntityComponentSystemSamples/blob/master/EntitiesSamples/ProjectSettings/TimeManager.asset — `Fixed Timestep: 0.02`.
- https://docs.python.org/3/library/math.html#math.isclose — `math.isclose`.
- https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html — `assert_allclose`.
- https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx — `pytest.approx` and its comparison of other tools.
- https://pytest-regressions.readthedocs.io/en/latest/api.html — `num_regression`.
- https://docs.vllm.ai/en/latest/usage/reproducibility/ — vLLM reproducibility.

Hook mechanics
- https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html — SARIF 2.1.0 plus Errata 01.
- https://github.com/oasis-tcs/sarif-spec/blob/main/sarif-2.1/schema/sarif-schema-2.1.0.json — enumerations and fields.
- https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning — GitHub SARIF support and limits.
- https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning — Code Security license for private repositories.
- https://pre-commit.com/ — hook definition and behaviour.
- https://docs.langchain.com/oss/python/langgraph/interrupts — `interrupt`, checkpointer, resume semantics.

## Verification log (2026-11-05)

Method: each row was checked against a source opened on 2026-11-05 (PyPI JSON API, raw files on GitHub at the named branch or tag, official documentation pages, court and government PDFs). A row is CONFIRMED only where the opened source states the claim. Rows not listed here were not re-checked; their existing `[unverified]` tags stand.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| pint 0.26.2, BSD-3-Clause, Python >= 3.12; registry defines `survey_foot = 1200 / 3937 * meter`, `ksi`, `psi`; `check` and `wraps` exist | CONFIRMED | https://pypi.org/pypi/pint/json ; https://github.com/hgrecco/pint/blob/master/pint/default_en.txt (lines 315, 316, 595) ; https://github.com/hgrecco/pint/blob/master/pint/registry_helpers.py (lines 256, 403) | Nothing |
| pyproj 3.8.0, MIT, Python >= 3.12; `Axis.unit_name`, `is_geographic`, `is_deprecated`, `is_compound`, `get_non_deprecated`, `to_epsg(min_confidence=70)`, `always_xy`, `only_best`, `allow_ballpark`, `TransformerGroup.best_available` and `unavailable_operations` | CONFIRMED | https://pypi.org/pypi/pyproj/json ; https://github.com/pyproj4/pyproj/blob/main/pyproj/_crs.pyi ; https://github.com/pyproj4/pyproj/blob/main/pyproj/crs/crs.py ; https://github.com/pyproj4/pyproj/blob/main/pyproj/transformer.py | Nothing |
| "ArcPy and PyQGIS cannot run in WSL2"; "ArcPy itself is Windows-only" | CORRECTED | PyQGIS: https://packages.ubuntu.com/noble/python3-qgis (3.34.4), https://packages.ubuntu.com/resolute/python3-qgis (3.40.15), https://qgis.org/resources/installation-guide/ (apt repositories for Ubuntu 22.04 to 26.04). ArcPy on Linux: https://doc.esri.com/en/arcgis-enterprise/latest/administer/linux-python.html ("Python 3 runtime for ArcGIS Server on Linux ... including ArcPy") | Bottom line, the ArcPy and PyQGIS bullets in section 2 and item 5 of "Things that contradict" now say: ArcPy needs a licensed Esri install (not available in WSL2); PyQGIS can be installed in WSL2 Ubuntu but only as a system package. v1 rules stay static; the reason given is now cost and dependency weight, not impossibility |
| `gdal driver gpkg validate` was added in GDAL 3.13 and requires the Python bindings; Ubuntu's packaged GDAL "may not" be new enough | CORRECTED | https://gdal.org/en/stable/programs/gdal_driver_gpkg_validate.html ("Added in version 3.13", "requires the GDAL Python bindings") ; https://packages.ubuntu.com/noble/gdal-bin (3.8.4) ; https://packages.ubuntu.com/resolute/gdal-bin (3.12.2) | The `[unverified]` is replaced by the package versions. Recommendation D now treats the GDAL validator as a roadmap integration, not a v1 conditional call, because stock Ubuntu 24.04 and 26.04 cannot run it. Options table D and the Unknowns list updated |
| US survey foot: 1200/3937 m; international foot 0.3048 m; "obsolete"; last day of use 2022-12-31; "1 international foot = 0.999 998 U.S. survey foot exactly" | CONFIRMED | https://www.nist.gov/pml/us-surveyfoot ; https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors (B.6, B.7.2) | Nothing |
| NATRF2022, NAPGD2022 and SPCS2022 are at "BETA PUBLIC FEEDBACK PERIOD COMPLETE" with no adoption date | CONFIRMED | https://geodesy.noaa.gov/datums/newdatums/TrackOurProgress.shtml | Nothing. The 2026/2027 expectations from secondary sources keep their `[unverified]` tag |
| EPSG:2236 and 6438 use US survey foot; 26958 metre; 4326 latitude then longitude; 5703 metre; 6360 US survey foot | CONFIRMED | https://epsg.io/2236.json , /6438.json , /26958.json , /4326.json , /5703.json , /6360.json | Nothing |
| GDAL axis order since 3.0, `OAMS_AUTHORITY_COMPLIANT` default, ellipsoidal-height assumption; pyproj gotchas and missing-grid behaviour | CONFIRMED | https://gdal.org/en/stable/tutorials/osr_api_tut.html ; https://pyproj4.github.io/pyproj/stable/gotchas.html (page title "pyproj 3.7.2 documentation") ; https://pyproj4.github.io/pyproj/stable/transformation_grids.html | Nothing |
| geopandas warns on planar operations in a geographic CRS (quoted text); `set_crs(..., allow_override=True)` | CONFIRMED | https://github.com/geopandas/geopandas/blob/main/geopandas/array.py (lines 435–445) ; https://github.com/geopandas/geopandas/blob/main/geopandas/geodataframe.py (`set_crs` signature, line 1677) | Removed `[unverified: parameter name from memory]` and cited the source |
| GeoPackage: `application_id` 0x47504B47; Requirement 11 (srs_id 4326, -1, 0); Requirement 12 | CONFIRMED | https://github.com/opengeospatial/geopackage/blob/master/spec/core/1_base.adoc (lines 48, 228, 245) | Nothing |
| IDS v1.0.0 released 2024-06-03; schema version 1.0.0; `IFC2X3`, `IFC4`, `IFC4X3_ADD2`; CC BY-ND 4.0; SI-only measures; float tolerance `x*(1 ± 1e-6) ± 1e-6` | CONFIRMED | GitHub API `repos/buildingSMART/IDS/releases` ; https://github.com/buildingSMART/IDS/blob/development/Schema/ids.xsd (lines 1, 232–234) ; `LICENSE` ; `Documentation/UserManual/property-facet.md` (lines 96–97, 109) ; `Documentation/ImplementersDocumentation/developer-guide.md` (line 48) | Nothing |
| ifctester CLI flags and reporter list, "read from the v0.8.0 tag ... `[unverified for 0.9.0]`" | CORRECTED | https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifctester/ifctester/__main__.py (lines 30–35, 57–64) ; `reporter.py` at the same tag (class `Sqlite`, line 885) ; v0.8.0 `__main__.py` for comparison | Reporter list now includes `Sqlite` (new in 0.9.0) and the flags `--no-color`, `--excel-safe`; links point at the v0.9.0 tag; the tag-versus-wheel identity is flagged `[unverified]`; the matching risk item is reworded to "pin versions" |
| ifcopenshell 0.9.0.post1, LGPL-3.0-or-later, Python >= 3.10, < 3.16; `validate` CLI (`--rules`, `--json`), `json_logger`, `calculate_unit_scale`, `get_project_unit`, `convert`, `convert_file_length_units` | CONFIRMED | https://pypi.org/pypi/ifcopenshell/json ; https://github.com/IfcOpenShell/IfcOpenShell/blob/v0.9.0/src/ifcopenshell-python/ifcopenshell/validate.py (lines 91, 419, 824–825) ; `util/unit.py` at the same tag (lines 494, 774, 873–881, 1057) | Links moved from the v0.8.0 tag to v0.9.0, in the table and in Sources |
| structuralcodes 0.7.3 is Apache-2.0 and implements `ec2_2004`, `ec2_2023`, `mc2010`, `mc2020`; Blueprints 0.8.0 is MIT with the listed Eurocode packages and the quoted disclaimer | CONFIRMED | https://pypi.org/pypi/structuralcodes/json ; https://github.com/fib-international/structuralcodes/blob/main/LICENSE ; `structuralcodes/codes/__init__.py` (line 6) ; https://pypi.org/pypi/blue-prints/json ; GitHub API listing of `blueprints/codes/eurocode` ; https://github.com/Blueprints-org/blueprints/blob/main/README.md (line 80) | Nothing |
| "I found no maintained open library for ASCE 7, AISC 360 or ACI 318 checks" | CORRECTED | https://pypi.org/pypi/pyaisc360/json (0.1.1, 2026-09-22, MIT, "AISC 360-16 steel design checks ...") ; GitHub API `repos/ahmedalisteel-star/pyaisc360` (created 2026-08-18, 0 stars) ; https://pypi.org/pypi/asce7/json (0.1, 2021-10-27) ; https://pypi.org/pypi/libtalley/json (5.0.0, 2023-12-11) and its repo listing (`steeldesign.py`) | Bottom line, a note under the library table, options table E, recommendation E, "Things that contradict" item 3 and the Unknowns list now name these packages and describe them as young or narrow. Recommendation E gains: evaluate `pyaisc360` as a second golden-value source if AISC 360 is the chosen document. No ACI 318 library found; that part stays `[unverified]` |
| vLLM "does not guarantee the reproducibility of the results by default, for the sake of performance"; V1 `seed` defaults to 0; same hardware and version only; online mode needs batch invariance | CONFIRMED | https://github.com/vllm-project/vllm/blob/main/docs/usage/reproducibility.md | Nothing |
| SARIF 2.1.0 schema enumerations (`level`, `kind`, `baselineState`, `suppressions`, `fixes`, `partialFingerprints`, `helpUri`, `relationships`); only `message` required | CONFIRMED | https://github.com/oasis-tcs/sarif-spec/blob/main/sarif-2.1/schema/sarif-schema-2.1.0.json (parsed) | Nothing |
| GitHub accepts only SARIF 2.1.0; 10 MB gzip limit; 25,000 results per run, top 5,000 shown; 20 runs per file; location required; pull-request display only when all lines are in the diff | CONFIRMED | https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning | Nothing |
| Private repositories need a GitHub Code Security license; public repositories are covered `[unverified: search summary]` | CORRECTED | https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning (private-repository sentence; silent on public) ; https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security ("enabled for public repositories by default") | The public-repository half now cites the page that states it; tag removed |
| Tolerance defaults: `math.isclose` 1e-9 / 0.0; `assert_allclose` rtol 1e-7, atol 0, `strict=False`; `numpy.isclose` 1e-5 / 1e-8; `pytest.approx` 1e-6 / 1e-12 | CONFIRMED | https://docs.python.org/3/library/math.html (Python 3.15.2) ; https://github.com/numpy/numpy/blob/main/numpy/testing/_private/utils.py (line 1684) ; https://github.com/numpy/numpy/blob/main/numpy/_core/numeric.py (lines 2252, 2346) ; https://docs.pytest.org/en/stable/reference/reference.html (page shows 9.0.2) | Nothing |
| LangGraph `interrupt`: import path, checkpointer and `thread_id`, `Command(resume=...)`, node restarts from its beginning; "page requires `langgraph>=1.2.12`" | CORRECTED | https://docs.langchain.com/oss/python/langgraph/interrupts ("Interrupt response schemas require `langgraph>=1.2.12`"; "accepts any JSON-serializable value") ; https://pypi.org/pypi/langgraph/json (1.2.20) | The version floor is now attributed to response schemas only; added that the interrupt payload must be JSON-serializable, which constrains the `Finding` model |
| ASTM v. UpCodes, 172 F.4th 253 (3d Cir. 2026): affirmed denial of a preliminary injunction; for-profit defendant; fair use likely | CONFIRMED | https://www.copyright.gov/fair-use/summaries/ASTM-v-UpCodes-Inc-172-F-4th-253-3d-Cir-2026.pdf | Nothing |
| ASTM v. Public.Resource.Org, 82 F.4th 1262 (D.C. Cir. 2023): non-commercial posting of incorporated standards is fair use `[unverified: search summary]` | CORRECTED | https://www.copyright.gov/fair-use/summaries/amsoc-publicresourceorg-dccirc2023.pdf | Citation switched to the Copyright Office summary, tag removed; the 2017 district-court quotation was not re-opened and is now tagged `[unverified]` |
| CSA v. P.S. Knight (5th Cir. 2024) `[unverified: search summary]` | CORRECTED | https://www.ca5.uscourts.gov/Opinions/pub/23/23-50081-CV0.pdf (pages 1–2: filed 2024-07-16; reverses under Veeck, 293 F.3d 791; codes incorporated into Canadian law only) | Holding restated from the opinion; docket number and date confirmed; the reporter citation 112 F.4th 298 and the cert.-denied date are not in the PDF and are now tagged `[unverified]` |
| Pro Codes Act "(H.R. 4072; S. 4145, introduced 2026-03-19) ... `[unverified: bill trackers]`" | CORRECTED | https://www.govinfo.gov/content/pkg/BILLS-119s4145is/html/BILLS-119s4145is.htm (introduced 2026-03-19, referred to Judiciary) ; https://www.govinfo.gov/content/pkg/BILLS-119hr4072ih/html/BILLS-119hr4072ih.htm (introduced 2025-06-23) | Separate introduction dates given for each bill; substance restated from the bill text; status after introduction tagged `[unverified]` |
| UFC 3-301-01 (2023, Change 3) is marked "APPROVED FOR PUBLIC RELEASE; DISTRIBUTION UNLIMITED" and carries the embedded-copyright warning | CONFIRMED | https://www.wbdg.org/FFC/DOD/UFC/ufc_3_301_01_2023_c3.pdf (cover and page iii; Change 3 dated 2025-02-03) | Nothing |
| Phriky Units: 213 systems, 900,000+ LOC, inconsistencies in 11%, 87% true positives for the high-confidence class, no annotations, C++ on ROS | CONFIRMED | https://par.nsf.gov/servlets/purl/10059721 (abstract; Table 3: 40 TP, 6 FP) | Nothing |
| Trail of Bits `dimensional-analysis` plugin: quoted method, 93% versus 50% recall, "the domain is Solidity smart contracts", repo CC-BY-SA-4.0 | CORRECTED | https://blog.trailofbits.com/2026/03/25/try-our-new-dimensional-analysis-claude-plugin/ ; GitHub API `repos/trailofbits/skills` (CC-BY-SA-4.0) | Added the reported standard deviations and sample count; the domain is now worded as the post words it ("a smart contract or blockchain node") |
| Unity `.meta` field names `globalScale`, `useFileScale`, `bakeAxisConversion` "from memory `[unverified]`"; Unity is Y-up left-handed `[unverified]` | CORRECTED | https://docs.unity.com/en-us/engine/current/script-reference/unityeditor/modelimporter (Unity 6000.6: the three properties plus `useFileUnits`; "left handed, Z forward, Y-up") | API property names and Unity's axis system are now cited; the serialized `.meta` key names remain `[unverified]` (seen only in a third-party sample); Blender's handedness remains `[unverified]` |
| Blender FBX exporter 5.15.0: `global_scale` 1.0, `apply_unit_scale` True, `apply_scale_options` values, `bake_space_transform` False and experimental, axes `-Z` forward and `Y` up; Unity sample `TimeManager.asset` `Fixed Timestep: 0.02` | CONFIRMED | https://github.com/blender/blender/blob/main/scripts/addons_core/io_scene_fbx/__init__.py (lines 10, 312 and the `ExportFBX` properties) ; https://github.com/Unity-Technologies/EntityComponentSystemSamples/blob/master/EntitiesSamples/ProjectSettings/TimeManager.asset | Nothing |
| `quantities` license "not declared ... NOASSERTION `[unverified]`" | CORRECTED | https://github.com/python-quantities/python-quantities/blob/master/doc/user/license.rst (3-clause BSD text) | Table cell now cites the license file; removed from Unknowns |
| bSDD is a hosted service; repo MIT; "We don't publish here the data" | CONFIRMED | GitHub API `repos/buildingSMART/bSDD` (the quotation is the repository description, not the README) ; `README.md` line 7 ("an online service") | Nothing |
| Other versions, dates and licenses quoted from PyPI: astropy 8.0.2, unyt 3.2.0, forallpeople 3.4.0, quantities 0.16.4, impunity 1.0.5, pint-pandas 0.8.0, pint-xarray 0.6.1, PyNiteFEA 3.2.1, concreteproperties 0.8.0, eurocodepy 2027.0.12, handcalcs 1.11.0, gdal 3.13.3, libcst 1.9.0, tree-sitter 0.26.0, pre-commit 4.7.0, pytest 9.2.0, pytest-regressions 2.11.0, quantulum3 0.10.0, jsonschema 4.26.0, sarif-om 1.0.4 (2019-10-05), semgrep 1.183.0, ast-grep-cli 0.51.1, bsdd 0.9.0, ifctester 0.9.0; NumPy 2.5.4 requires Python >= 3.12 | CONFIRMED | `https://pypi.org/pypi/<name>/json` for each, read 2026-11-05 | Nothing |
| Local citations and arithmetic: `HANDOFF.md`; E-01 (19.1 h), E-07; workbook (P3-05 16 h, P4-05 30 h, P4-06 30 h); 17 h + 6 h = 23 h; 6.5 h more = 29.5 h; 7.5 h of P3-05 leaves 8.5 h | CONFIRMED | Workspace HANDOFF.md; planning notes (private) | Nothing. The per-rule hour figures are the author's estimates and cannot be verified |
| Copyright and access status of ASCE 7-22, AISC 360-22, ACI 318, the ICC codes and the Eurocodes; Veeck; Georgia v. Public.Resource.Org; Microdecisions v. Skinner | UNVERIFIABLE | Not opened in this pass (the brief's own sources for these are search summaries) | Nothing; existing `[unverified]` tags stand. The numbers-and-citations pattern in section 3 does not depend on them, but do not quote these rows as fact |
| ets-gpkg12 details, `validate_gpkg.py` thread, QGIS `QgsDistanceArea` quotation, ArcPy `geographicTransformations` page, Ruff PLR2004 defaults (confirmed in source), pre-commit behaviour, OASIS Errata 01 date, `num_regression` defaults, SA4U, CamFort, llama.cpp and MLX determinism | UNVERIFIABLE | Not opened in this pass, except Ruff: https://github.com/astral-sh/ruff/blob/main/crates/ruff_linter/src/rules/pylint/rules/magic_value_comparison.rs (ignore list confirmed) and ArcPy `SpatialReference` (https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/spatialreference.html, properties and the `(32145, 5714)` example confirmed) | Nothing |
