# SDD-05 — Corpora selection, licensing and provenance

**Document home:** this planning repository (D-PLAN.58); this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.4 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P1-05** Open corpora plus code-task datasets — 22 h reference, Must, Phase 1, target 2026-11-19 to 2026-11-22. Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | Gate 1 (M1), 2026-11-23: exclusion-checked, licensed corpora and reproducible manifests. |
| Repo | The platform repository, directory `corpora/`, distribution `aia-corpora`; the read functions in `aia_contracts.corpus` (PROPOSED: SDD-00 D-00.1, D-00.18, §3.1) |
| Depends on | SDD-00 v0.3: the CorpusManifest model as code (§5.4; GAP-00.4) and the platform repository with CI (GAP-00.3), both built in MS-1; storage paths (D-00.12); the container profile (D-00.13); rules C-1, C-14, C-18. Chad's D-00.17 to D-00.19 (license, name and creation of the platform repo) and SDD-06 D-06.1 (the Gate 2 fixture set), both needed by P1-05 start (R40: 2026-11-19). The environment session (R40: 2026-11-05): uv, Python 3.12, Docker reachable from the Linux or WSL2 environment, `$AIA_DATA_DIR` on ext4 (GAP-00.5, GAP-00.6). Three domains with a corpus per project, settled under D-PLAN.12. The revised workbook makes Gate 1 depend on P1-05; the old E-03 erratum is resolved |
| Consumed by | SDD-06 (Gate 2 fixtures; Full and Extended fixture sources), SDD-07 (the GIS index), SDD-08 (the AEC basis, `selection/aec.json`), SDD-09 (`corpus_ref` in every case), SDD-12 (pool rows, test repositories, the benchmark entry), SDD-13 to SDD-15 (project corpora and generated entries), SDD-16 (cards and notices for the buyer kit) |
| Evidence | [corpora-gis](../research/corpora-gis.md), [corpora-aec](../research/corpora-aec.md), [corpora-ms](../research/corpora-ms.md), [finetuning](../research/finetuning.md), [engineering-formats](../research/engineering-formats.md), [evals-sandboxing](../research/evals-sandboxing.md), course requirements (course material, not reproduced here; D-PLAN.20), [standards-numerics](../research/standards-numerics.md) (the AEC basis and federal criteria only); [SDD-00](SDD-00-system-architecture.md) v0.3 with Appendix D; exec-schedule (historical) (R40), schedule-facts (historical); GitHub REST API reads made for v0.2 (Appendix A) |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course work finishes per the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P1-05**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

P1-05 turns three corpus briefs into the corpora every later deliverable reads: per domain, pinned sources with a role, a license family that fixes their uses, and a check of every source against a private exclusion list kept outside the repository ([program operating constraints](../plan/PROGRAM.md#operating-constraints)). Nothing third-party is committed; `aia-corpora fetch` rebuilds every source from the manifests. Gate 1 passes on a clean re-fetch, the license matrix and per-project selection evidence. **Core, 20.25 h** (workbook 12 h): tooling, three verified sets, the Gate 1 run, the M&S fine-tune pool. **Full, 20.5 h**: swap-ready backups and fixture sources, checks against the private exclusion list, corpus cards, history mirrors, AEC depth, federal criteria. **Extended, 11.5 h**: a buyer-archive mode with ScanCode, GIS pool rows, a drift monitor. Core targets Gate 1 on November 27; its 20.25 h estimate exceeds the workbook row by 8.25 h and requires the capacity reconciliation in [SCHEDULE.md](../plan/SCHEDULE.md). Biggest risk: a license statement in a header, README or subfolder that contradicts the root license reaches a published artifact.

**Decisions Chad needs to make** (detail in §4.2 and §9.1)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-05.6 | What changes if scope narrows to one vertical or one shared corpus? | Pre-planned variants: one domain's set only (fitness ranks AEC, GIS, M&S), or one shared project corpus (Blueprints) with the three sets kept for Gate 2 | P1-05 start (R40: 2026-11-19); the plan asks for 2026-11-13 (D-PLAN.12) |
| D-05.1 | Which license families allow indexing for a public demo, publishing excerpts, and fine-tuning (RC 17)? | Five families, eleven rules. Permissive and public domain: all three uses. CC BY and vendor-permissive: index and excerpt. Copyleft: index only, pointers in everything published. Own work: owner's choice. AGPL, no-derivatives, non-commercial, source-available and unlicensed: excluded. Privately published design-code text is never stored | P1-05 start (R40: 2026-11-19) |
| SDD-00 D-00.17 to D-00.19 | License, name and creation date of the platform repo | Blocks MS-1; defaults in SDD-00 §11.1 | P1-05 start (R40: 2026-11-19) |
| D-05.3 | AEC set | Blueprints (MIT, clause-labeled Eurocode formulas, 644 merged PRs) primary; structuralcodes backup; Revit only as a DynamoRevit slice; OpenSees excluded by its license; SDD-08 then checks a Eurocode basis | P1-05 start (R40: 2026-11-19) |
| D-05.2, D-05.4 | GIS and M&S sets | GIS: gems-tools-pro and geopandas plus ORStools (index-only), invest backup, pyogrio and TIGER/Line ground truth. M&S: scikit-fem and crest, trimesh and ml-agents backup | P1-05 start (R40: 2026-11-19) |
| D-05.5 | Which repositories train the fine-tunes, by tier? | Core: six M&S pool rows, scikit-fem held out. Full: six AEC rows. Extended: six GIS rows | P1-05 start, so that MS-6 lands before P3-02 start (R40: 2026-12-16) |
| D-05.8 | Does this policy govern P2-02's source documents? | Yes, with US Government works only (UFC, FHWA, USACE), delivered by MS-9's federal-criteria set | P2-02 start (R40: 2026-11-25) |
| D-05.11 | May Gate 1 pass with a criterion pending? | Waivers only for the M&S run and for backups that are not Gate 2 sources | Gate 1 (R40: 2026-11-22) |

Also in §9.1: D-05.9 (carried into SDD-00 v0.3 §3.1 by CR-28) and D-05.12 (an owner decision on non-public material; its content is not reproduced). Withdrawn in v0.3, because they existed only to fit the 12 h budget: D-05.7 (tooling scope) and D-05.10 (who pays for the CRS fixtures) (Appendix C).

## 2. Goals

### 2.1 Goals

- **G-1 (Core)** Each domain has a named, pinned source set that serves its Track 5 project: a primary and a backup that meet that project's selection criterion (§4.2), ground truth, and the fixtures Gate 2 needs.
- **G-2 (Core)** Every source is used in public exactly as far as its license allows: `check` holds each entry's uses within its family at commit time, consumers refuse a use the entry lacks at ingestion and in the fine-tune pipeline, and published records follow the pointer rule of §4.6.
- **G-3 (Core)** No third-party proprietary or confidential material enters any corpus ([program operating constraints](../plan/PROGRAM.md#operating-constraints)), and every source is checked against a private exclusion list kept outside the repository.
- **G-4 (Core)** Any corpus can be rebuilt on a fresh machine from the manifest alone, and no `aia-` repository contains a third-party corpus file.
- **G-5 (Core)** Gate 1 runs as a checklist (§8) whose items each name a command or a file, and the fine-tunes have permissive training repositories disjoint from their test repositories before P3-02 starts (SDD-00 §5.17).
- **G-6 (Full)** Material is checked against a private exclusion list kept outside the repository (FR-22, FR-23).
- **G-7 (Full)** A corpus swap never costs a phase: every primary role has a verified backup with selection evidence, and SDD-06's Tier 2 fixtures have licensed sources. Serves Gate 4, which holds by one day in R40, and the capstone demo outcomes.
- **G-8 (Full)** Provenance a reviewer can read and a standards story a US buyer recognizes: a card per corpus and a notices file, linked from each Evidence Pack and model card; history, a fix-PR catalog, units ground truth and federal criteria for the AEC domain.
- **G-9 (Extended)** The same pipeline ingests a firm's private archive on the firm's own box, with restricted labels, the firm's own exclusion list and file-level license detection. Serves the product (HANDOFF §1).

### 2.2 Non-goals

| Non-goal | Where it goes instead |
| --- | --- |
| Evaluation sets: GIS questions, the PR evaluation set, Test Generator cases | SDD-09 sets the minimums; SDD-13 to SDD-15 build them (GAP-00.11). SDD-05 supplies fix-PR pointers (FR-11, FR-25) and the rule that questions are written in Chad's own words |
| Training, pair mining, model and dataset cards | SDD-12 and SDD-15; SDD-05 supplies pool rows, `permits()` and card JSON (FR-18) |
| The code of the CRS and units fixture generator | SDD-13 MS-1 (Core, 2.5 h) under v0.2's D-05.10 (a); SDD-05 keeps FR-16's acceptance and the entry |
| Privately published design-code text (Eurocodes, ASCE, ACI, AISC, ICC, AASHTO) | Never stored (D-05.1 rule 6); a firm indexes its own licensed copies on-prem (corpora-aec option D) |
| Unreal engine code and content; Unity Companion and Reference-Only content | Excluded by their terms (C-11); Unreal appears only as third-party MIT code if a consumer asks (corpora-ms Contradicts 2) |
| Executing Unity or Godot tests | SDD-15; Unity and Godot content is parsed, never executed |
| Publishing anything derived from a corpus (chunk files, indexes, embeddings, span datasets) | Never; build scripts and cards are published instead (corpora-gis §3, policy point 5) |
| Counsel review of the license policy | GAP-05.4, before any commercial reliance on the policy (corpora-ms §7, policy point 7) |

### 2.3 Failure conditions

P1-05 fails, even if every command runs, when: copyleft text reaches a fine-tune or a published artifact, or CC BY or vendor-licensed text reaches a fine-tune; a fetched tree contains third-party proprietary or confidential material or anything on the private exclusion list; a corpus cannot be rebuilt from the manifest; a third-party corpus file is committed to an `aia-` repository; privately published design-code text is stored anywhere; a consumer reads a half-written or stale tree under a new commit; a source that evaluates a model also trains it; or a primary is found in Phase 4 to miss its project's selection criterion, which forces a corpus swap into a phase whose Gate 4 margin is one day in R40. Full and Extended add two: a card or notices file reproduces text from a source without `excerpt`; a `restricted` entry or its evidence reaches a public repository or a non-local endpoint.

## 3. Requirements

FR-1 to FR-17 keep their v0.2 numbers, because SDD-06 to SDD-15 cite them; FR-18 to FR-30 are the tiered additions.

### 3.1 Functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | Manifests hold several sources per domain, each with a role: `corpora/manifests/{gis,aec,ms}.yaml` hold each domain's entries, its `<domain>.stress` entries included; `stress.yaml` holds cross-domain sets (`herd.stress`, and the `general.*` entries in Full) | `aia-corpora check` validates every entry against SDD-00 §5.4 and reports at least one `primary` and one `backup` for `gis`, `aec` and `ms`, and ground truth for each (an entry, or primary paths named in the selection evidence) | Core | HANDOFF §7 item 5; Gate 1; SDD-00 §5.4; corpora-gis and corpora-ms, Contradicts 1 |
| FR-2 | `aia-corpora fetch` rebuilds every source at its pin into a temporary directory, verifies it, renames it into place and then writes a stamp (§4.3) | On an empty `$AIA_DATA_DIR`, fetch exits 0; every checkout's HEAD equals its 40-hex pin; every archive and every license file recorded in the evidence matches its SHA-256. Tests with a wrong pin, a pin shorter than 40 hex characters, a wrong archive hash, an edited license file and a fetch killed before the rename each exit non-zero or leave no stamp, and name the source | Core | Gate 1; SDD-00 C-18; review B of v0.1, M7 |
| FR-3 | Fetch keeps a tarball of each verified checkout under `$AIA_DATA_DIR/archives/`; `fetch --offline` rebuilds from it | A test removes a `file://` remote; `fetch --offline` rebuilds and the `files_sha256` matches the fetch log | Core | R-05.3 |
| FR-4 | No third-party corpus file is committed to an `aia-` repository | `aia-corpora check --repo`, run in CI, fails when `corpora/` holds a file outside the §4.8 allowlist; a test plants a fetched `.py` and fails | Core | HANDOFF §2; SDD-00 C-18 |
| FR-5 | Each entry has a license evidence record (§4.3) | `corpora/evidence/license/<corpus_id>.<source_id>.json` holds license-file hashes, statement counts by family including `unknown`, copyright holders, README and packaging statements, nested notice files and the decision; `check` fails if one is missing, or while an `unknown` statement, a family other than the root's or a copyright holder other than the root's has no recorded disposition | Core | corpora-gis §3 and risks; corpora-ms §7 points 2–3 |
| FR-6 | The license matrix is enforced | `check` refuses an entry whose `uses_allowed` exceeds its family; tests: GPL with `finetune`, CC-BY-4.0 with `finetune`, AGPL with any use, an unknown license id, a URL on the excluded list | Core | D-05.1; SDD-00 C-18 |
| FR-7 | One implementation of scope, use and freshness checks: `in_scope()`, `files()`, `permits()` and `source_root()` in `aia_contracts.corpus` (§4.4; SDD-00 §3.1, CR-28) | Unit tests over a fixture tree cover the C-12 glob vectors, `uses_allowed` narrower than the family, a failed exclusion check and a stale stamp; `files()` yields only files tracked at the pin, never `.git/**` or an untracked file (SDD-06 FR-1) | Core | SDD-00 §5.4; SDD-06 §4.4 |
| FR-8 | Every entry passes the exclusion check (§4.6) against a private exclusion list kept outside the repository | The entry is admitted only after it passes; nothing about the list is committed | Core | HANDOFF §2; ground rule 1; Gate 1 |
| FR-9 | A pin change invalidates the evidence | Changing an entry's `commit` makes `check` fail until the scan, the exclusion check and the decision are redone at the new commit | Core | corpora-gis risks (license drift) |
| FR-10 | GIS selection evidence for Repo Q&A | `corpora/evidence/selection/gis.json`: each tool family (`arcpy`, `pyqgis`, `geopandas_gdal`) is covered by a primary source with at least 50 issues and discussions [choice]; at least two primaries are family P; counts are corpora-gis §6's, dated 2026-11-05, unless a source changes | Core | §4.2; corpora-gis §6 |
| FR-11 | AEC selection evidence for the PR bot | `selection/aec.json`: at least 200 merged PRs in the primary; at least 10 merged fix PRs across primary and backup whose class is `constant`, `unit`, `formula`, `clause`, `bounds` or `table`, at least 5 of them with `has_test: true`; each recorded as `{repo, number, merge_sha, class, has_test}`, no comment text | Core | §4.2; corpora-aec §4 and option C |
| FR-12 | M&S selection evidence for the Test Generator | `selection/ms.json` records a run of the primary's suite over its full checkout at the pin, mounted read-only, in a clean Python 3.12 container with no network during the run (§4.6): selector `-k "not test_mamba"` only; over the tests outside `tests/test_examples.py`, at least 200 collected, failures plus errors at most 5% of collected, at least 100 tolerance assertions; skips and xfails reported, not counted; `test_examples` reported separately; image digest, Dockerfile hash and installed package list recorded | Core | §4.2; evals-sandboxing Contradicts 6 |
| FR-13 | The sets supply SDD-06's declared Gate 2 set | The fetch log's `ext_counts` and `format_facts` show, across included paths: at least five `.gpkg`; `.ifc` files whose `FILE_SCHEMA` is IFC2X3, IFC4 and an IFC4X3 variant; Unity YAML from projects whose `m_EditorVersion` is 2022.3.x and 6000.x; `.shader`; Python, C# and HLSL sources | Core | SDD-06 D-06.1 and §6; engineering-formats risks (Unity 6 fixture) |
| FR-14 | No privately published design-code text is stored | `check --trees` fails when an included path ends in `.pdf`, `.doc`, `.docx` or `.epub` and is not named individually in that entry's `include`; Chad confirms in the §8 checklist that no entry is a standards publisher's document; US Government documents enter only as named files (FR-27, rule 11) | Core | corpora-aec §5; SDD-00 C-18 |
| FR-15 | Gate 1 evidence is saved | `docs/gates/gate1/` in the platform repository holds both fetch logs, the license matrix, the selection evidence and the completed §8 checklist; the decision is in `DECISIONS.md` | Core | SDD-00 C-30 |
| FR-16 | CRS and units fixtures | Entry `gis.ground_truth`/`crs-units-fixtures` with `generated_by`: `fetch` runs the committed generator with the network blocked and pyproj pinned by the lockfile, writing GeoPackage, shapefile and an expected-values JSON for at least four CRSs (geographic; UTM in meters; one projected CRS in US survey feet, one in international feet) that records the PROJ and EPSG data versions; two runs give identical `files_sha256` | Core; code and hours in SDD-13 MS-1 (its FR-17, 2.5 h) | corpora-gis §4 and option D1; SDD-13 FR-17 |
| FR-17 | Training sources follow one rule, and the Core pool exists | `check` refuses a `finetune_pool` entry outside families P and O, and any `finetune_pool` entry whose URL is also a `primary` entry's URL; a source that evaluates a model leaves that model's training data (SDD-00 §5.17 enforces it per run); the six `ms.finetune_pool` entries of D-05.5 pass `check --strict --trees` before P3-02 starts | Core | finetuning Contradicts 2; corpora-ms Choice 3; SDD-00 §5.17; SDD-12 D-12.3; SDD-15 D-15.3 |
| FR-18 | Corpus cards and notices: `aia-corpora card` writes `corpora/cards/<corpus_id>.md` and `.json` from the manifests and evidence (§4.3); `aia-corpora notices --use excerpt\|finetune` writes a THIRD_PARTY_NOTICES file with the license texts, NOTICE contents and copyright lines of the named sources | Regenerating every card is byte-identical (NFR-3); `check` fails when a committed card's `inputs_sha256` differs from its inputs; a card holds no third-party text other than notices and nothing about the private exclusion list; `notices` for Mesa reproduces its NOTICE file | Full | corpora-ms §7 points 4–5; finetuning §7 (card contents) |
| FR-19 | Generated and own-work entries that consumers request (FR-16's fixtures, SDD-13's `repo-qa-planted` and `qgis-fixture-project`, SDD-15's `tg-policy-fixtures`) follow one path: a generator lives in `corpora/generators/` and runs with the network blocked, or the own-work files sit in a pinned git source like any other; every such entry passes the exclusion check with an authorship record | Two fetches give identical `files_sha256`; each exclusion record carries `authorship`; `check` fails for a `generated_by` script outside `corpora/generators/` | Core | SDD-13 §9.4; SDD-15 §4.3; §4.6 step 7 |
| FR-20 | Swap-ready backups: every primary role has a backup whose selection evidence meets the role's criterion or records the shortfall. `gis.backup` adds lizmap-plugin (PyQGIS) and large-network-analysis-tools (ArcPy, the only `.pyt`); `ms.backup` adds GraphicsTools (ShaderLab); trimesh's core tests run in MS-4's image | `gis.json` names a backup per tool family with its counts (large-network-analysis-tools' 15 issues recorded as below FR-10's 50); `ms.json` holds a trimesh block with FR-12's fields; `check --strict --trees` passes for each backup | Full | corpora-gis recommended defaults; corpora-ms Choice 2; R-05.4 |
| FR-21 | Fixture and benchmark sources for consumers' Full work: an FMEData workspace subset, Unity-Robotics-Hub's `.shadergraph` files, `general.benchmark/humaneval-infilling` | The fetch log shows at least 20 `.fmw` or `.fmwt` and no FMEData data file, 4 `.shadergraph`, and lizmap-plugin's 8 `.qgs` and 1 `.gpkg`; the benchmark entry carries `uses_allowed: [excerpt]` (SDD-00 §5.4) | Full | SDD-06 §4.4; SDD-12 FR-12; engineering-formats §B |
| FR-22 | Material is checked against a private exclusion list kept outside the repository before it is fetched or indexed; a match blocks the entry | A seeded match is blocked and reported; a clean entry passes | Full | C-7 |
| FR-23 | Each check's result (entry, list version hash, outcome, date) is recorded in the corpus manifest | Every manifest entry carries a check record; a missing record fails `aia-corpora check` | Full | D-05.1 rule 4; E-26 |
| FR-24 | History mirrors: `aia-corpora mirror` keeps a verified bare mirror with full history of each source in `policy.yaml` `mirror_sources` [choice: blueprints, structuralcodes, concrete-properties], plus the head refs of cataloged PRs; `fetch --offline --from-mirror` rebuilds a checkout from it | Tests on `file://` fixture repositories: a mirror without the pinned commit fails; every cataloged `merge_sha` and `parent_sha` resolves; an offline rebuild from the mirror matches the stamp's `files_sha256` | Full | corpora-aec §6; SDD-08 FR-16; SDD-14 MS-1 and MS-8 |
| FR-25 | Extended fix-PR catalog: `selection/aec.json` lists at least 20 merged fix PRs [choice] across Blueprints, structuralcodes and concrete-properties, in at least 4 classes, at least 8 with `has_test: true`, each with `parent_sha` and `files[]`; IfcOpenShell unit PRs may be added as pointers (family C) | `check --strict` validates the fields and the counts; no record holds comment text or usernames | Full | corpora-aec §3 point 4 and §4; SDD-08 recall report; SDD-14 MS-8 |
| FR-26 | AEC depth entries: concrete-properties (`aec.stress`), QUDT (`general.ground_truth`, family A) and the six `aec.finetune_pool` rows of D-05.5 | `check --strict --trees` passes; FR-17's rule holds for the pool rows; QUDT carries no `finetune` | Full | corpora-aec §1a and §5; SDD-12 D-12.3 (b) |
| FR-27 | Federal criteria set (if D-05.8 a): three to five named US federal criteria PDFs, UFC 3-301-01 first, as `aec.ground_truth` entries with `archive_sha256` and `LicenseRef-PublicDomain`; the extracted text is checked like any other entry; the pages a document marks as copyrighted at their point of use are recorded and kept out of `excerpt` | Each file is named in `include`, so FR-14 passes; `notice` names the issuing agency and the public-release statement | Full | standards-numerics, federal-criteria row and verification log; corpora-aec option D; D-05.8 |
| FR-28 | Buyer-archive mode: every command takes `--root <dir>`, a corpora root outside every public repository with its own manifests, policy and evidence; entries there may carry `data_label: internal` or `restricted`, `LicenseRef-Firm-<name>` and `file://` sources; the firm keeps its own exclusion list outside every repository; `scan --scancode` adds a ScanCode cross-check | A `restricted` `file://` source fetches and chunks with `restricted` provenance under a buyer root; the same entry in the platform root fails `check --repo` (C-9); a ScanCode detection that disagrees with the pattern scan fails `check` until dispositioned | Extended | HANDOFF §1; SDD-00 §5.3 and D-00.9; finetuning §2 (ScanCode in The Stack v2) |
| FR-29 | Drift monitor: `aia-corpora outdated` reports, per git source, the upstream default-branch head, tags newer than the pin, and whether the root license files differ at that head; it changes no file | A `file://` fixture with a new commit and an edited `LICENSE` is reported; the manifests are byte-identical after the run | Extended | corpora-gis risks (license drift); corpora-aec risks |
| FR-30 | GIS pool rows and Tier 3 fixture sources: six `gis.finetune_pool` entries (D-05.5), Godot demo projects (`ms.stress`) and a QGIS `tests/testdata` subset (`gis.stress`) | `check --strict --trees` passes; the fetch log counts `.tscn`, `.gdshader`, `.qgs` and `.gpkg` files | Extended | corpora-gis §1; corpora-ms §5; SDD-12 D-12.3 (c); SDD-06 §4.4 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | Reproducible rebuild | Two fetches into two empty data directories give fetch logs identical apart from `run_at` (G1-3); results then map to one tree through `corpus_refs` (SDD-00 §5.16) | Core | SDD-00 §5.16 |
| NFR-2 | Network only at setup | Importing the read functions and calling `in_scope()`, `files()`, `permits()` and `source_root()` opens no socket (test with sockets blocked); only `fetch`, `mirror`, `outdated` and the evidence collectors use the network | Core | SDD-00 C-1, C-14 |
| NFR-3 | Deterministic evidence | `scan`, `check --format json` and `card` output is byte-identical for the same inputs apart from date fields (sorted keys and paths), so evidence diffs can be reviewed in git | Core | Gate 1 review |
| NFR-4 | Evidence travels with its pin | `check` fails when an evidence record's commit differs from its entry's; a manifest change and its evidence land in one commit | Core | corpora-gis risks |
| NFR-5 | Bounded download | Every git source is fetched at depth 1 with `--filter=blob:none` and a sparse checkout of its include paths; the fetch log records bytes per source; no checkout and no mirror exceeds 1 GB [choice] | Core | ml-agents is a 3.0 GB repository (GitHub API `size` 3,028,653 KB), fetched as its `Project/` text files only; DynamoRevit (996 MB) as two path sets |
| NFR-6 | The exclusion list's contents never appear in the repository, logs or outputs; only its version hash is recorded | A search of committed files and logs for a seeded list entry finds nothing | Full | G-6 |

### 3.3 Constraints

| ID | Constraint |
| --- | --- |
| C-1 | Hours: P1-05's workbook 12 h is a reference column; §5 holds the honest tiered estimates (ground rule 6). P1-05's Core work comes first; Full and Extended follow by their needed-by events |
| C-2 | Home: the platform repository's `corpora/`, distribution `aia-corpora`, import `aia_corpora`; `in_scope`, `files`, `permits` and `source_root` in `aia_contracts.corpus` (SDD-00 v0.3 §3.1, CR-28; D-05.9) |
| C-3 | Toolchain: Python 3.12 from uv (SDD-00 D-00.2); the CorpusManifest model from `aia-contracts`; PyYAML 6.0.3 (MIT; PyPI, uploaded 2025-09-25); the git CLI; a Docker engine reachable from the development environment, for MS-4 and MS-7 runs only; `gh` with a fine-grained token limited to read access on public repositories [unverified: that scope exists as described], never the default `gh auth login` token, which carries the `repo` scope. Full: a PDF text extractor for FR-27 (§4.7). Extended: ScanCode toolkit 32.5.0 in its own environment, never in the platform lockfile |
| C-4 | Data: `$AIA_DATA_DIR/corpora/<corpus_id>/<source_id>/`, its stamp `<source_id>.fetch.json` beside it, `$AIA_DATA_DIR/archives/`, and in Full `$AIA_DATA_DIR/mirrors/`, all on a native Linux (ext4) filesystem, never under a mounted host path (SDD-00 D-00.12, D-00.15) |
| C-5 | Pins: commits as 40 lowercase hex characters (Appendix D); archives and license files as `sha256:` plus 64 hex (SDD-00 §5.1). A tag, a branch or an abbreviation is refused: a depth-1 fetch of an abbreviated SHA fails against GitHub |
| C-6 | Vendoring: no third-party corpus file in any `aia-` repository. Allowed under `corpora/`: manifests, `policy.yaml`, code, evidence JSON and JSONL, Chad's generators with their expected-values files, upstream license texts kept only as notices in `LICENSES/`, and in Full `cards/` |
| C-7 | Exclusion: the [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion is a hard constraint, checked against a private exclusion list kept outside the repository (§4.6) |
| C-8 | License uses: the D-05.1 matrix once approved; SDD-00 C-18 until then |
| C-9 | Label: `data_label: public` for every entry in the platform root (SDD-00 §5.3); `internal` and `restricted` only in a buyer root (FR-28) |
| C-10 | Execution: third-party code, tests included, runs only in a container with no network during the run, a read-only source mount and the SDD-00 D-00.13 limits; never on the host and never under bubblewrap, which SDD-00 D-00.13 does not build. Without a container engine the run is pending under D-05.11 |
| C-11 | Excluded by name, and listed in `policy.yaml` so `check` refuses them: OpenSees and OpenSeesPy (UC Regents noncommercial grant); Unity Companion License repositories (BoatAttack, Graphics, EntityComponentSystemSamples) and UnityCsReference; Epic engine code and content; AGPL repositories (ladybug, pycba, BIMserver, IfcOpenShell `src/opencdeserver`); the CC BY-ND buildingSMART repositories (IFC4.x-development, IDS, IFC4.x-specification-models); qfieldsync (conflicting licenses); Autodesk/revit-ifc (no license file); RevitSdkSamples (Autodesk SDK content under an individual's MIT notice, 1.85 GB); FME Hub items; Esri documentation and system toolboxes; the OGC sample GeoPackages and QGIS-Sample-Data (no license); the unlicensed repositories the briefs name (corpora-gis §2, corpora-aec §2, corpora-ms §1) |
| C-12 | Glob semantics for `include` and `exclude`, the same in every reader: a pattern matches the POSIX path relative to the source root by `fnmatch.fnmatchcase` (case-sensitive; `*` also matches `/`); a pattern that starts with `**/` also matches with that prefix removed; a path is in scope when it matches an `include` pattern (or `include` is empty) and no `exclude` pattern. Why: several consumers read the globs, and Python 3.12's standard library has no recursive `**` matcher. SDD-00 §5.4 cites this rule (CR-26) |

## 4. Design

### 4.1 Overview

A corpus is a set, not a repository: no public repository was found that combines ArcPy, QGIS and data schemas (corpora-gis BL 1, a negative search result), and none serves both Unity YAML with ShaderLab and a numeric pytest suite (corpora-ms BL 1). Each domain therefore gets a set of manifest entries (SDD-00 §5.4) grouped by `corpus_id` = `<domain>.<role>`. A source enters only through an entry, which pins a full commit SHA or an archive hash, scopes paths with globs (C-12), names a license and the uses that license allows, and records the exclusion result. Three Core commands do the work: `fetch` (rebuild at the pin, verify, stamp, keep a tarball), `scan` (collect license statements for a human decision) and `check` (schema, policy, evidence and pin agreement, the vendoring guard; `--format md` prints the license matrix). Consumers never read globs or licenses themselves: they call `files()`, `permits()` and `source_root()`. Policy is enforced once, at commit time, by `check`; at run time an entry's own `uses_allowed` and exclusion result are enough. Gate 1 is the output of `check`, two clean fetches and the selection evidence.

**Tiers.** Core is that design plus the M&S fine-tune pool. Full adds, on the same manifests and evidence: more sources (swap-ready backups, Tier 2 fixture and benchmark sources, AEC depth and AEC pool rows, federal criteria); checks against a private exclusion list kept outside the repository (FR-22, FR-23); readable provenance (`card`, `notices`); and history (`mirror`). Extended points every command at a firm's private root and adds ScanCode, GIS pool rows, Tier 3 fixture sources and a drift monitor. No Full or Extended feature changes a Core contract or relaxes a Core check.

```mermaid
flowchart LR
  briefs[Corpus briefs] --> man[Manifests and policy in corpora]
  up[Upstream repos and archives] --> fetch[aia-corpora fetch]
  man --> fetch
  fetch --> tree[Pinned trees and stamps in AIA_DATA_DIR]
  fetch --> tar[Tarballs and mirrors for offline rebuild]
  tree --> scan[license scan and exclusion check]
  scan --> ev[Committed evidence]
  ev --> check[aia-corpora check]
  man --> check
  check --> gate[Gate 1 evidence]
  ev --> cards[Cards and notices]
  tree --> api[files permits source_root]
  api --> cons[Chunker, retrieval, evals, fine-tune]
```

### 4.2 Design decisions

#### D-05.1 License policy matrix (resolves RC 17) — PROPOSED

**Question.** Which license families allow (a) indexing for a public demo, (b) publishing derived question or evaluation sets that contain excerpts, and (c) fine-tuning and publishing adapters? The three briefs disagree on CC BY 4.0 for fine-tuning, on AGPL and on copyleft excerpts, and propose different manifest fields (RC 17).

| Option | Solo developer at ~40 h/week | On-prem buyer |
| --- | --- | --- |
| A. SDD-00 C-18 as written: the strictest reading of each use | Already the default; leaves conflicting headers, own work, public domain and "what counts as publishing" to judgment each time | Defensible, but the edge cases are where a reviewer looks |
| B. corpora-aec's three tiers: CC BY 4.0 fine-tunable; short copyleft quotes allowed in published demo output | Larger fine-tune pool on paper; no planned fine-tune uses CC BY data | "Copyleft text in published output" invites a procurement question |
| C. Permissive and public domain only; drop copyleft entirely | Simplest rule; loses every QGIS source (all GPL by header) and the IfcOpenShell unit-PR history | Cleanest story, but under-represents QGIS, which buyers use heavily (corpora-gis option B1) |
| D. A, made explicit: five named families, conflict rules and a definition of publication, as data in `policy.yaml` | About 0.5 h inside MS-1 [estimate]; every case decided once, in code | Shows per-source license policy as a governance feature (corpora-aec option B, corpora-gis option B2) |

**Recommendation: D.** It keeps C-18's strictest reading, which SDD-00 already chose, and closes the cases the briefs leave open. Once Chad approves it, this matrix is C-18's one home (SDD-00 v0.3 C-18, CR-27).

| Family | Members (SPDX id or LicenseRef) | (a) `index`: retrieve and show in the live demo | (b) `excerpt`: publish | (c) `finetune` | Obligations |
| --- | --- | --- | --- | --- | --- |
| P permissive code and public domain | MIT, BSD-2-Clause, BSD-3-Clause, Apache-2.0, ISC, Zlib, Unlicense, CC0-1.0, `LicenseRef-PublicDomain` (US Government works, Natural Earth) | Yes | Yes | Yes | Copyright and permission notice with every excerpt; Apache-2.0: license copy, NOTICE text, changes marked; BSD-3-Clause and CC0: no endorsement implied; TIGER/Line: cite the Census Bureau and keep the trademark statement |
| A attribution data and vendor-permissive terms | CC-BY-4.0, `LicenseRef-Safe-FMEData` | Yes, with credit | Yes, with credit and an indication of changes | No | Credit line; Safe Software: copyright notice, as-is disclaimer, no endorsement |
| C copyleft | MPL-2.0, CDDL-1.0, LGPL-2.1 and LGPL-3.0, GPL-2.0 and GPL-3.0 (`-only` and `-or-later`), CC-BY-SA | Yes: every displayed excerpt shows the license id, the copyright line and a link to the file at the pinned commit | No: published records hold pointers (`source_id`, `rel_path`, lines, `commit`) and Chad's own words | No | No index, chunk file or embedding store built from it is published |
| O own work | `LicenseRef-Own-<name>` for Chad's standalone work; in a buyer root (Extended), `LicenseRef-Firm-<name>` for the data owner's material | Owner's choice | Owner's choice | Owner's choice | The §4.6 exclusion check still applies, with an authorship statement |
| X excluded | AGPL-3.0, CC BY-ND, CC BY-NC, source-available and custom noncommercial terms (Unity Companion, Unity Reference-Only, Epic EULA, the OpenSees grant, Speckle EE), vendor sample and "free to use" terms, no license, an unresolved conflict | No | No | No | Not fetched |

Rules that decide the edge cases (each is a `check` or scan test):

1. **Conflicting statements** in one source (license file, headers, README, packaging metadata): the strictest stated family governs and `license.note` (SDD-00 §5.4, CR-24) records the rest. ORStools has an MIT `LICENSE.md`, GPL headers in 32 of 33 package files and a GPLv3 README, so it is family C (corpora-gis §1b); lizmap-plugin likewise. A family-X statement excludes those paths or the source (qfieldsync).
2. **Per-directory terms**: exclude differently licensed directories by glob until one family covers every included file, or split the source into two entries (crest, gems-tools-pro, scikit-fem, trimesh, IfcOpenShell, FMEData's bundled data, pymunk's bundled C source: §4.2 tables).
3. **Least privilege**: an entry grants at most its family's uses and may grant fewer. crest grants no `finetune` because no planned fine-tune needs Unity YAML.
4. **Publication** is anything outside the live demo session: datasets in a public repository, committed evaluation results, blog posts, READMEs, slides, recorded and posted demo videos, model and dataset cards. Only the live session follows the `index` rule; a posted video shows family-C sources as pointers, as SDD-13 already plans.
5. **Fine-tuning** uses families P and O only. A source used to evaluate a model never trains it, so promoting a backup to primary (R-05.4, R-05.6) removes it from that model's training data; the model card lists every source, commit and license; span datasets are not published (finetuning §7).
6. **Privately published design-code text** (Eurocodes, ASCE, ACI, AISC, ICC, AASHTO) is never fetched, stored, indexed or quoted. Clause identifiers are facts; formulas and values come from family-P implementations (corpora-aec §5).
7. **Issue, PR and review text** and Stack Exchange posts are not corpus content: records carry numbers and URLs, never comment text or usernames; questions are written in Chad's own words with a link (corpora-aec §3 policy point 4; corpora-gis §3 policy point 3).
8. **GitHub's license field is not evidence**: eight candidate repositories report `NOASSERTION` over a standard license (corpora-ms risks); the decision rests on the files (§4.6).
9. **Third-party content under another holder's notice** (ezdxf's DXF files, the unofficial built-in-shaders mirror, the KIT "FZK Haus" model inside `ifc-to-citygml3-fme`): `index` only until its own terms are found. RevitSdkSamples stays excluded (C-11).
10. **Derived records** (a generated question, a mined test pair, a FIM span, a model answer) carry the family of every source whose text they contain; a record that holds only pointers and newly written words carries none. Mined pairs and spans therefore stay inside families P and O and are not published as datasets (corpora-gis option E3; finetuning §7).
11. **US Government works** (UFC, FHWA, USACE documents) are `LicenseRef-PublicDomain` (17 U.S.C. 105; corpora-aec §3) when entered one named document at a time. Material a document marks as copyrighted at its point of use keeps its holder's terms and is kept out of `excerpt`; UFC 3-301-01's cover states that rule (standards-numerics, verification log).

| Point of RC 17 | corpora-gis | corpora-aec | corpora-ms | Chosen | Why |
| --- | --- | --- | --- | --- | --- |
| CC BY 4.0 and fine-tuning | No CC BY source | All three uses | Data files, uses (a) and (b) only | No fine-tuning | Strictest; no planned fine-tune needs data files |
| AGPL | Avoid in a hosted demo; pointers only | Excluded | Not addressed | Excluded | Strictest; the demo is shown to outsiders and no candidate needs AGPL |
| Copyleft excerpts | Pointer-only eval records; notices on displayed excerpts | Short attributed quotes in demo output; no published sets | Avoid copyleft | Shown in the live session with notices; pointers in everything published | The licenses allow verbatim copies with notices (GPLv2 §1, corpora-gis §3); whether a dataset with excerpts is an aggregate is unsettled |
| MPL-2.0, CDDL-1.0 | Not addressed | Possible with per-record licenses | Not addressed | Family C | Per-record license plumbing serves no consumer |
| Weights as derivative works | Unsettled | Unsettled | Unsettled | Families P and O only | No ruling found (finetuning §7; *Ross* concerns a non-generative tool) |
| Manifest fields | SPDX id, globs, notice text | `tier`, hashes | License-file path and hash, date checked | SDD-00 §5.4 with `license.note`; hashes in evidence records | One shape (SDD-00 C-27); one home for each fact |

**Status:** PROPOSED. Until Chad approves it, SDD-00 C-18 governs. D-05.1 keeps every C-18 outcome and adds the classes C-18 does not name: public-domain works, ISC and the Unlicense (family P), CDDL and CC BY-SA (family C), and Chad's own work (family O, which HANDOFF §2 allows). Rules 10 and 11 are new in v0.3.

#### Selection criteria (used by D-05.2 to D-05.4)

Each corpus is chosen for the project that consumes it. A primary that misses its criterion is replaced by its backup before Gate 1, not discovered in Phase 4.

| Project (domain) | Criterion | Threshold | Why | Evidence |
| --- | --- | --- | --- | --- |
| Repo Q&A (GIS) | Real questions and issues about the code being indexed | Each tool family HANDOFF §3 names (ArcPy, PyQGIS, geopandas/GDAL) covered by a primary with at least 50 issues and discussions [choice]; at least 2 family-P primaries | A gate set of at least 100 cases plus a development set (evals-sandboxing, RC 15) needs several candidate sources per kept case; a published case may quote only a source whose family allows `excerpt` | `selection/gis.json` (FR-10) |
| PR Review Bot (AEC) | Pull-request history with numeric and standards-relevant changes | At least 200 merged PRs; at least 10 merged fix PRs of a numeric class, 5 of them with a test [choice] | Review comments are too thin for ground truth (0 to 6 per sampled PR); the fix diff is not, and the scored set reverses real fixes beside seeded defects (corpora-aec §4, option C) | `selection/aec.json` (FR-11) |
| Test Generator (M&S) | A pytest suite that runs headless on Linux | Over the tests outside `test_examples.py`: at least 200 collected; failures plus errors at most 5% in a clean Python 3.12 container, network off, no GPU, no display; at least 100 tolerance assertions [choice] | Execution accuracy needs oracle tests that pass in the sandbox (evals-sandboxing §2 and Contradicts 6); tolerance assertions are where numerical drift shows | `selection/ms.json` (FR-12) |
| All three (Gate 2) | Fixtures for SDD-06's declared set | FR-13 | The chunker's exit test parses files from these sets (SDD-06 D-06.1) | Fetch log |
| Backups (Full) | The criterion of the role they back | The primary's threshold, or the shortfall recorded | A Phase 4 swap then costs a manifest edit, not a search (FR-20) | `gis.json`, `ms.json` |

#### D-05.2 GIS set — PROPOSED

| Option (corpora-gis §A) | Solo developer at ~40 h/week | On-prem buyer |
| --- | --- | --- |
| A1. gems-tools-pro (ArcPy) + geopandas, both family P, + ORStools (QGIS plugin, family C, index-only) | Two license treatments in one set; about 2.7 MB of Python; the ArcPy part has no tests and cannot run in WSL2 | Looks like a firm's estate: an agency toolbox, a QGIS plugin, a geopandas layer |
| A2. geopandas + pyogrio + pyproj | Easiest evaluation: thousands of issues, strong pytest suites | Weak demo: libraries, no ArcPy or QGIS |
| A3. QGIS-centered GPL set (QGIS processing, lizmap, QuickOSM) | Richest project-file coverage; nothing publishable beyond pointers; no fine-tuning | A copyleft-only corpus muddies the message about handling a firm's proprietary archive |
| A4. natcap/invest alone | One repository, one license, runs in WSL2 | No ArcPy, QGIS or FME |

**Recommendation: A1**, the only option that covers the three tool families HANDOFF §3 names for GIS with real issue history. In Core, FME is one MIT workspace (corpora-gis option C2). Option C1's 20 to 40 FMEData workspaces are Full (MS-7) and land with SDD-06's Tier 2 FME handler (GAP-00.14, Full), since without that handler they would only become `manifest_record` chunks.

| Tier | `corpus_id` | `source_id` | Pin | License, family | `uses_allowed` | Scope and notes |
| --- | --- | --- | --- | --- | --- | --- |
| Core | `gis.primary` | `gems-tools-pro` | `f6008e7a5d0c` (v2.13.7) | CC0-1.0, P | index, excerpt, finetune | Exclude `Scripts/docx/**`, `Scripts/docxModified.py` (third-party, embeds a GPL function), `Resources/mp.exe`, `**/*.docx`, `**/*.dotx`; notice keeps the USGS disclaimer; 103 issues, 23 discussions |
| Core | `gis.primary` | `geopandas` | `ead9a4fe380b` (HEAD of `main`, 2026-10-31; tag v1.2.0 is `199fc53c8a1b`) | BSD-3-Clause, P | index, excerpt, finetune | 1,758 issues and 140 discussions; pytest |
| Core | `gis.primary` | `orstools-qgis-plugin` | `e2d403304ab1` | GPL-2.0-or-later, C (rule 1; note: MIT `LICENSE.md`) | index | PyQGIS and CRS transforms; 233 issues |
| Core | `gis.backup` | `invest` | `b13d46576034` (tag 3.20.2) | Apache-2.0, P | index, excerpt, finetune | Application-level GDAL pipeline; 1,336 issues; may train while it evaluates nothing |
| Core | `gis.ground_truth` | `pyogrio-fixtures` | `7ae07d4ff0cf` | MIT, P | index, excerpt | Include `pyogrio/tests/fixtures/**`: five GeoPackages and the Natural Earth low-resolution shapefile, provenance recorded per file upstream |
| Core | `gis.ground_truth` | `tiger-county` | `archive_sha256` at MS-2 | `LicenseRef-PublicDomain`, P | index, excerpt | One county shapefile in NAD83 geographic, a second datum beside WGS 84; notice carries the Census citation and trademark statement |
| Core | `gis.ground_truth` | `crs-units-fixtures`, `repo-qa-planted` | `generated_by` | `LicenseRef-Own-aia`, O | index, excerpt; index | FR-16 and FR-19; both generators are built in SDD-13 MS-1 |
| Core | `gis.stress` | `ifc-to-citygml3-fme` | `febf1269fc20` | MIT, P | index | One FME workspace (1.33 MB) and `input/AC20-FZK-Haus.ifc`, a KIT example model under TUM's MIT notice: rule 9 |
| Full | `gis.backup` | `lizmap-plugin` | `cc34ae4d8f5d` | GPL-2.0-only, C (rule 1; note: 41 files declare "GPL version 3", README carries an MPL/GPL/LGPL notice) | index | PyQGIS backup, 348 issues; 8 `.qgs` and 1 `.gpkg` for SDD-06's QGIS handler |
| Full | `gis.backup` | `large-network-analysis-tools` | `b436c8f2de7a` (v5.1.5) | Apache-2.0, P | index, excerpt, finetune | ArcPy backup and the only `.pyt`; 15 issues, below FR-10's threshold (recorded); its tests need ArcGIS credentials and never run |
| Full | `gis.stress` | `fmedata-workspaces` | `1b8c77fb2af9` | `LicenseRef-Safe-FMEData`, A | index, excerpt | 20 to 40 `.fmw` and `.fmwt` [choice: the first 40 by path]; bundled data excluded (mixed third-party terms); Safe's four notice conditions |
| Full | `gis.ground_truth` | `qgis-fixture-project` | the commit of the repository that holds it | `LicenseRef-Own-aia`, O | index, excerpt | Authored in SDD-13 MS-8 over the generated fixtures (FR-19) |
| Extended | `gis.stress` | `qgis-testdata` | resolved at MS-10 | GPL-2.0-or-later, C | index | QGIS `tests/testdata` `.qgs`, `.gpkg` and `.qml` [choice], partial clone (corpora-gis §1b) |

#### D-05.3 AEC set — PROPOSED

| Option (corpora-aec §A) | Solo developer at ~40 h/week | On-prem buyer |
| --- | --- | --- |
| A. Blueprints (MIT), with structuralcodes (Apache-2.0) | Pure Python 3.12, pytest runs in WSL2, every use allowed; standards content is native, so the standards sub-agent has real work | Shows a wrong factor, unit or clause being caught; Eurocode, not US codes |
| B. IfcOpenShell `ifcopenshell-python` (LGPL) | Large; index-only; unit PRs but no design code | IFC is the exchange format buyers recognize |
| C. pyRevit (GPL) or DynamoRevit (Apache-2.0) | Matches the HANDOFF §4 wording; nothing executes without Revit; no numeric or code content to check | Recognizable to any Revit shop |
| D. A Chad-authored AEC repository | No license questions; a credible codebase with history costs more than the corpus work it replaces | Looks like a toy unless substantial |

**Recommendation: A**, with IfcOpenShell and three small permissive vendor slices as index-level stress entries. It is the only candidate with clause-labeled numeric code, a tested codebase and 644 merged PRs under a license that allows all three uses. This changes the corpus inside the settled AEC domain, not the domain (corpora-aec Contradicts 2). The workbook title names Revit, AutoCAD and OpenSees: Revit appears only through the DynamoRevit slice, AutoCAD and SolidWorks through two small MIT libraries, and OpenSees fails the screen, because its grant limits distribution to noncommercial educational, research and non-profit entities (corpora-aec §2); it may appear only as an installed tool that Chad's own scripts drive. **Consequence for SDD-08 (RC 16):** the checkable content of this corpus is Eurocode (EN 1992, 1993, 1995) cited by clause, so a rule pack tied to a US document would have nothing to check in it (standards-numerics option E); SDD-08 D-08.2 owns that choice once Gate 1 fixes the corpus. The Full federal-criteria set gives a US-facing review the text the Eurocode library cannot: UFC criteria that may be quoted (rule 11).

| Tier | `corpus_id` | `source_id` | Pin | License, family | `uses_allowed` | Scope and notes |
| --- | --- | --- | --- | --- | --- | --- |
| Core | `aec.primary` | `blueprints` | `f5c1dd8804b4` (`main`, 2026-11-03, where corpora-aec measured; tag v0.8.0 is `f009af354cd1`) | MIT, P | index, excerpt, finetune | 451 `formula_*.py` with clause labels, 566 `test_*.py`, 644 merged PRs, 451 issues; Python 3.12+; DISCLAIMER kept in the notice |
| Core | `aec.backup` | `structuralcodes` | `3a1c45868d6e` (tag v0.7.3) | Apache-2.0, P (no NOTICE file) | index, excerpt, finetune | EC2 2004 and 2023, Model Code 2010 and 2020; 203 merged PRs, 69 titled "fix"; never a pool source (D-05.5) |
| Core | `aec.ground_truth` | `certification-datasets` | `80d976a9b193` | CC-BY-4.0, A | index, excerpt | IFC 2x3 TC1, IFC4 ADD2 TC1 and IFC 4.3 ADD2 sample models: SDD-06's three IFC schemas |
| Core | `aec.ground_truth` | `ezdxf-dxf` | `c498560bb491` | MIT, P | index | Include `**/*.dxf` and `**/*.DXF` (102 plus 1); `excerpt` only after per-file provenance is checked (rule 9) |
| Core | `aec.stress` | `ifcopenshell-python` | `d6bebed2b69b` (branch `v0.9.0`, 2026-11-05) | LGPL-3.0-or-later, C | index | Include `src/ifcopenshell-python/**` only, which leaves out GPL Bonsai and ifcsverchok and AGPL opencdeserver; 195 `.ifc` fixtures; unit PRs #9281, #9285, #8481, #8282 |
| Core | `aec.stress` | `dynamorevit` | `ae5daa908847` (`master`, 2026-11-05) | Apache-2.0, P | index, excerpt | Include `src/**/*.cs` (210 Revit-node C# files) and `test/System/**/*.dyn` (394 Dynamo graphs) [choice]; `.dyn` is a Tier 2 format, so those files are `manifest_record` chunks until SDD-06's Full handler lands |
| Core | `aec.stress` | `codestack` | `0cde3849a184` | MIT, P | index, excerpt | SolidWorks VBA and C# macros |
| Core | `aec.stress` | `autocad-codepack` | `341b5bd15399` | MIT, P | index, excerpt | AutoCAD .NET helpers |
| Full | `aec.stress` | `concrete-properties` | resolved at MS-9 (v0.8.0 was 2026-07-06) | MIT, P | index, excerpt | `design_codes/as3600.py` and `nzs3101.py`; fix PR #147 "Fix NZ code density units"; Python 3.12+ (corpora-aec §1a) |
| Full | `aec.ground_truth` | `ufc-<number>` per document | `archive_sha256` at MS-9 | `LicenseRef-PublicDomain`, P (rule 11) | index, excerpt | If D-05.8 (a): UFC 3-301-01 (2023, Change 3) first, then two to four structural or civil UFC, FHWA or USACE documents, each checked for its public-release marking at MS-9 |

Expected numeric values come from the primary's and backup's own tests; no separate entry. Fix-PR seeds for FR-11, checked through the PR files API on 2026-11-05: Blueprints #1050 (a `table` correction in `hem.py`, no test), Blueprints #1087 (`bounds`, with a test), structuralcodes #307 (`formula`, with a test), #285 (`bounds`, with a test), #265 (`formula`), #323 (`unit` in a docstring, no test). The Full catalog (FR-25) adds the Blueprints geometry corrections #942, #829 and #712, structuralcodes' other "fix" PRs, concrete-properties #147 and, as pointers, IfcOpenShell's unit PRs (corpora-aec §4). The six AEC pool rows are in D-05.5.

#### D-05.4 M&S set — PROPOSED

| Option (corpora-ms Choices 1 and 2) | Solo developer at ~40 h/week | On-prem buyer |
| --- | --- | --- |
| A. ml-agents alone | One entry; Python pinned to 3.10.1–3.10.12 and `numpy<1.24`; three shader files; tests assert RL plumbing, not physics | "One repo, every format", but not engineering numbers |
| B. scikit-fem (tests) + crest (Unity YAML, ShaderLab) | Two simple entries; a `pip install` container; real ShaderLab depth for the chunker | Analysis code in one repository, simulation assets in another, as in a firm |
| C. B plus ml-agents as backup | One more entry; ml-agents is the only candidate saved by a Unity 6 editor (6000.0.77f1) | Adds a mixed C#, Python and YAML repository with 2,981 issues |
| D. Godot demos with GUT | Cleanest licensing and headless runs, but `.tscn` and GDScript are not Gate 2 formats and there are no tests to mine | Low relevance to target firms [unverified] |

**Recommendation: C.** ml-agents is Core, not optional, because Gate 2 needs a Unity 6 scene and prefab and crest was saved by 2022.3.62f3 (engineering-formats risks). Unity and Unreal content is parsed, never executed; Unreal is absent because Epic's terms restrict redistribution and its assets are binary (corpora-ms Contradicts 2). Godot's demo projects return as an Extended Tier 3 fixture source, not as a corpus.

| Tier | `corpus_id` | `source_id` | Pin | License, family | `uses_allowed` | Scope and notes |
| --- | --- | --- | --- | --- | --- | --- |
| Core | `ms.primary` | `scikit-fem` | `2a2884ba5b04` (2026-11-01) | BSD-3-Clause, P | index, excerpt, finetune | The Test Generator's evaluation target: 165 `test_` functions plus 117 `runTest` methods, 298 tolerance assertions. Exclude `docs/examples/**` from every use (its README says it may carry other terms); it is never a target source for SDD-15. The checkout keeps it, because `tests/test_examples.py` (52 of the 117 `runTest` methods) imports `docs.examples` and `tests/test_mesh.py` reads `docs/examples/meshes`, so the FR-12 run mounts the full checkout |
| Core | `ms.primary` | `crest` | `db0658ff0b2e` (4.23.0) | MIT, P | index, excerpt | Include `crest/**`, which leaves out the root `logo/` (MIT under a second holder). Under `crest/Assets/Crest/Crest-Examples/`: exclude `LakesAndRivers/**` (Unity Asset Store EULA) and `Shared/Effects/LightFlares/**` (Unity Companion License), required; and `Examples/Audio/**` (CC BY 3.0, CC0) and `Examples/Sprites/MaterialIcons/**` (Apache-2.0) [choice]. Counts after exclusion: 9 scenes, 28 prefabs, 68 materials, 47 `.asset`, 56 `.shader`, 31 `.hlsl`, 11 `.compute` |
| Core | `ms.backup` | `trimesh` | `6c158cce2265` | MIT, P | index, excerpt, finetune | 786 test functions, 736 tolerance assertions; exclude `models/**` (no license manifest) from every use, kept in the checkout for local test runs only. A training source for SDD-12 and SDD-15 while it evaluates nothing |
| Core | `ms.backup` | `ml-agents` | `4649106d0908` | Apache-2.0, P (GitHub reports NOASSERTION) | index, excerpt | Include under `Project/`: `**/*.unity`, `**/*.prefab`, `**/*.mat`, `**/*.asset`, `**/*.meta`, `**/*.cs` and `ProjectSettings/ProjectVersion.txt`: 25 scenes, 62 prefabs, editor 6000.0.77f1. Carry the root `Third Party Notices.md`. Never dropped: Gate 2's only Unity 6 source. Its Python is not executed |
| Core | `ms.stress` | `unity-builtin-shaders` | `6a63f93bc1f2` (archived) | MIT by `license.txt`, P | index | 192 `.shader`, 48 `.cginc`; an unofficial mirror, so `excerpt` waits (rule 9) |
| Core | `ms.ground_truth` | `tg-policy-fixtures` | `generated_by` | `LicenseRef-Own-aia`, O | index, excerpt | SDD-15's planted policy fixtures (FR-19); its generator moves to `corpora/generators/` |
| Full | `ms.backup` | `graphicstools` | `7d9f916` (resolved to a full SHA at MS-7) | MIT, P, plus a third-party MIT component in `NOTICE.md` | index, excerpt | ShaderLab backup: 50 `.shader`, 9 `.hlsl`, 153 `.mat`; carry `LICENSE.md` and `NOTICE.md` (corpora-ms §4) |
| Full | `ms.stress` | `robotics-hub-shadergraph` | resolved at MS-7 | Apache-2.0, P | index, excerpt | Unity-Robotics-Hub, include `**/*.shadergraph` only (4 files) for SDD-06's Shader Graph handler |
| Extended | `ms.stress` | `godot-demo-projects` | `b761b4c` (resolved at MS-10) | MIT, P | index, excerpt | 396 `.tscn`, 137 `.tres`, 46 `.gdshader`, 461 `.gd`; no tests (corpora-ms §5) |

M&S ground truth is the physics already encoded in scikit-fem's manufactured-solution and convergence tests (corpora-ms §10); `selection/ms.json` names those paths.

#### Cross-domain entries

| Tier | `corpus_id` | `source_id` | Pin | License, family | `uses_allowed` | Why |
| --- | --- | --- | --- | --- | --- | --- |
| Core | `herd.stress` | `stress` | pinned at MS-1 | `LicenseRef-Own`, O (all rights reserved) | index, excerpt | A private codebase, run locally; results reported in aggregate. The mixed-language stress test, reported but not gating at Gate 2 (SDD-06 G2-10), and the first entry the tooling is tested on. Fetched by pin; a working checkout is never touched |
| Full | `general.ground_truth` | `qudt` | resolved at MS-9 | CC-BY-4.0, A | index, excerpt | Unit and quantity-kind vocabularies for SDD-08's Full units rules; paths resolved at MS-9 [unverified] (corpora-aec §5) |
| Full | `general.benchmark` | `humaneval-infilling` | the archived repository's HEAD, resolved at MS-7 | MIT, P (finetuning §4; file read at MS-7) | excerpt | SDD-12 FR-12's regression check, 1,033 single-line tasks; the role and domain come from SDD-00 §5.4 (CR-101) |

#### D-05.5 Fine-tune pool by tier — PROPOSED

**Question.** A leak-free fine-tune evaluation needs training repositories disjoint from its test repositories (finetuning Contradicts 2), and the test repositories are the Gate 1 primaries (SDD-12 D-12.3). Which repositories train, in which tier?

| Option | Solo developer at ~40 h/week | On-prem buyer |
| --- | --- | --- |
| A. No pool: public datasets only | No hours; but no suitable public FIM or SFT dataset was confirmed for these projects (SDD-12 D-12.1, SDD-15 D-15.3) | Loses "fine-tuned on engineering code" |
| B. M&S pool: pint, build123d, Mesa, CadQuery, pymunk, PyDy as `ms.finetune_pool`, plus trimesh through its backup entry; scikit-fem held out | 4 h (finetuning Contradicts 2); about 1,000 `.py` files for the FIM (SDD-12 D-12.3 a) and the pairs SDD-15 mines | Many repositories in, one adapter out: the pipeline a firm would run |
| C. B plus AEC rows: ezdxf code, COMPAS, specklepy, handcalcs, Pynite, section-properties (structuralcodes stays out because it implements Blueprints' formulas) | +2 h [estimate] (SDD-12 D-12.3 b); about 2,000 more `.py` files (ezdxf alone 1,078) | The AEC result stops being out-of-domain |
| D. C plus GIS rows: pyproj, rasterio, osmnx, agwa, ArcNLET-Py, Fiona (invest trains as a backup) | +2.5 h [estimate]; the GIS primaries hold only about 2.4 MB of permissive code (corpora-gis Contradicts 6), so GIS gains need other repositories | Three in-domain results |

**Recommendation: B in Core, C in Full, D in Extended.** B is what the Core SFT (SDD-00 §5.17; SDD-15 D-15.3 trains on trimesh and pint) and the FIM that P3-02 holds (HANDOFF §7; SDD-12 D-12.1 B) need before P3-02 starts. C and D change only how in-domain SDD-12's AEC and GIS results are, which serves the product claim rather than a gate. If SDD-12 moves the FIM out of Core, pint and Mesa stay Core (the SFT and its R-05.4 fallback) and the other four rows move to Full, about 2.7 h [estimate]. Timing: the Core rows land in MS-6, after the Gate 1 run and before P3-02 start (R40: 2026-12-16); early signal: absent at P3-01 start (R40: 2026-12-14). If R-05.4 promotes trimesh to the Test Generator's primary, trimesh leaves the pool and SDD-15's SFT trains on pint plus Mesa (pure wheel, Python 3.12+, 925 test functions: corpora-ms §2).

| Tier | `corpus_id` | `source_id` | Pin (corpora-ms §2; full SHA at MS-6) | License, family | Notes |
| --- | --- | --- | --- | --- | --- |
| Core | `ms.finetune_pool` | `pint` | `5eba2c87f340` | BSD-3-Clause, P (GitHub: NOASSERTION) | 1,044 test functions; Python 3.12+; the SFT's row (SDD-15 D-15.3) |
| Core | `ms.finetune_pool` | `build123d` | `4f9404c` (branch `dev`) | Apache-2.0, P; carry NOTICE | 2,425 test functions; tests need the OpenCascade wheel |
| Core | `ms.finetune_pool` | `mesa` | `013d2bb` | Apache-2.0, P; carry NOTICE | 925 test functions; repository moved to `mesa/mesa` |
| Core | `ms.finetune_pool` | `cadquery` | `8178185` | Apache-2.0, P (preamble names "Apache Public License, v 2.0"; GitHub: NOASSERTION) | 645 test methods, 288 of them named `testXxx` |
| Core | `ms.finetune_pool` | `pymunk` | `b004851` | MIT, P | Python package and tests only; the bundled C source is recorded and excluded [choice] (rule 2) |
| Core | `ms.finetune_pool` | `pydy` | `7ca52b7` | BSD-3-Clause, P | 96 test functions; sdist only on PyPI |
| Full | `aec.finetune_pool` | `ezdxf`, `compas`, `specklepy`, `handcalcs`, `pynite`, `section-properties` | resolved at MS-9 | MIT (ezdxf, COMPAS, Pynite, section-properties), Apache-2.0 (specklepy, handcalcs), P | Python files only; `ezdxf` is a second entry beside `ezdxf-dxf`, which FR-17 allows |
| Extended | `gis.finetune_pool` | `pyproj`, `rasterio`, `osmnx`, `agwa`, `arcnlet-py`, `fiona` | resolved at MS-10 (pyproj HEAD was `406aa51754ee`) | MIT (pyproj, osmnx), BSD-3-Clause (rasterio, Fiona), CC0-1.0 (agwa, ArcNLET-Py), P | rasterio and agwa report NOASSERTION; the files decide (rule 8) |

#### D-05.6 Variants if scope narrows to one vertical or a shared corpus — PROPOSED

| Variant | What P1-05 builds | Recommendation |
| --- | --- | --- |
| One named vertical | That domain's set only (primary, backup, ground truth, stress) plus `herd.stress`; Gate 2 narrows to that domain's formats; the other two sets are not built, which shortens MS-2 to MS-4 | The vertical is Chad's (D-PLAN.12). Fitness when one domain must serve Repo Q&A, the PR bot and the Test Generator: AEC first (Blueprints: 451 issues, 644 merged PRs, clause-labeled formulas, 566 test files), GIS second (geopandas: 1,758 issues, 2,005 PRs, pytest; checkable standards content limited to CRS and units), M&S third (scikit-fem: 432 issues, 540 merged PRs, about 280 tests; no design-code content) |
| One corpus for all three projects | All three domain sets, unchanged, for Gate 2 fixtures and stress; one shared project corpus | Blueprints with structuralcodes. Issue supply (451 issues), PR history (644 merged PRs) and a headless pytest suite (566 `test_*.py` files counted, never run, so its fit is [unverified]) carry over; GIS tool-family coverage does not. MS-3 then adds 0.5 h: `pytest --collect-only` and a full run of Blueprints in MS-4's container. The change lands in each project's `corpora` and the gateway's `indexes` (SDD-00 §5.18, §5.21), not in the manifests |
| Both | The one-vertical variant, with that domain's primary as the shared corpus | As the one-vertical variant |

#### D-05.7 Tooling scope inside 12 h — WITHDRAWN in v0.3

It chose a tooling scope to fit the workbook's 12 h (Appendix C). The Core keeps v0.2's choice on its merits, because it meets Gate 1: depth-1 sparse checkouts by full SHA with tarballs (FR-3), a fail-closed pattern scan (§4.6) and the matrix from `check --format md`. Checkouts carry no history; history comes from `mirror` in Full (FR-24), and ScanCode returns as an Extended cross-check (FR-28). SDD-08's reading of this decision (depth-1 checkouts, no history) still holds for the Core.

#### D-05.9 Where the read functions live — PROPOSED, carried into SDD-00 v0.3 (CR-28)

`in_scope`, `files`, `permits` and `source_root` live in `aia_contracts.corpus` (standard library only); `load`, `family` and the commands stay in `aia_corpora`, and the chunker's CLI imports `aia_corpora.load` under SDD-00 §3.1's named same-layer exception (CR-37). The options were A (this), B (everything in `aia_corpora`, which leaves SDD-06 and the plugins a second implementation kept equal by tests) and C (all of `corpora/` at layer 0, which puts fetch code in the contracts package). Why A: `permits()` needs no policy file at run time, because `check` already holds every `uses_allowed` within its family at commit time, so the functions are pure. The decision is approved or rejected with SDD-00 §3.1.

#### D-05.10 Funding of the CRS and units fixtures — WITHDRAWN in v0.3

It existed to place a 3 h generator against the old budget. SDD-13 v0.3 builds it in its MS-1 (Core, 2.5 h) by extending SDD-06 FR-8's GeoPackage generator, which was this decision's option (a); FR-16 keeps the acceptance.


### 4.3 Data model and schemas owned by this component

Manifest entries are SDD-00 §5.4 CorpusManifest entries, validated by the `aia_contracts` model and not redefined here. SDD-05 owns the files that hold them and the records around them. Every committed record is JSON with sorted keys (NFR-3) and carries `schema_version: 1`.

**Manifest files** `corpora/manifests/{gis,aec,ms,stress}.yaml`: a YAML list of entries. Example (values from corpora-ms and Appendix D):

```yaml
- corpus_id: ms.primary
  source_id: crest
  domain: ms
  role: primary
  url: https://github.com/wave-harmonic/crest
  commit: db0658ff0b2e93e4a9e28cc2867509658b0ecc00
  license:
    spdx: MIT
    evidence: {file: LICENSE, headers_checked: true, readme_checked: true, checked_on: "2026-11-20"}
    note: "four example folders excluded by rule 2; crest/Assets/Crest/Crest/LICENSE repeats the root license"
  uses_allowed: [index, excerpt]
  include: ["crest/**"]
  exclude:
    - crest/Assets/Crest/Crest-Examples/LakesAndRivers/**
    - crest/Assets/Crest/Crest-Examples/Shared/Effects/LightFlares/**
    - crest/Assets/Crest/Crest-Examples/Examples/Audio/**
    - crest/Assets/Crest/Crest-Examples/Examples/Sprites/MaterialIcons/**
  notice: <copyright line copied from LICENSE at the pin>
  data_label: public
```

**`corpora/policy.yaml`**: the D-05.1 matrix as data. `families` maps P, A, C, O and X to their allowed uses and obligation texts; `licenses` maps every admitted SPDX id or LicenseRef to a family; `own_prefixes` lists `LicenseRef-Own-` (and `LicenseRef-Firm-` in a buyer root); `scan_patterns` holds the §4.6 statement patterns per family; `excluded_sources` lists URL patterns with reasons (C-11). An id that is not listed is refused, so the policy fails closed. Full adds `mirror_sources` (FR-24).

**License evidence** `corpora/evidence/license/<corpus_id>.<source_id>.json`, the one home of license-file hashes (`fetch` verifies them from here):

| Field | Type | Meaning |
| --- | --- | --- |
| `corpus_id`, `source_id`, `commit` | str | The entry and the pin the evidence was collected at (NFR-4) |
| `license_files[]`, `nested_notices[]` | `{path, sha256}`; `{path, sha256, disposition}` with `disposition` `excluded`, `out_of_scope` or `recorded` | Root license files; every file below the root whose name matches the §4.6 notice pattern |
| `statements` | `{files_scanned, by_family: {P, A, C, X, unknown: int}, sample_paths: {family: [up to 3]}, unknown_paths: [all]}` | License statements found in included files by the §4.6 patterns |
| `copyright_holders[]` | `{holder, files, disposition}` | Each distinct holder; a holder other than the root license's needs a disposition |
| `readme_statement`, `packaging_license` | str | The license the README names and the one `pyproject.toml`, `setup.py` or another package manifest declares, as identifiers, not quotations |
| `decision` | `{spdx, family, rule}` | The recorded license, its family and the D-05.1 rule number that decided a conflict; the explanatory note lives only in the manifest's `license.note` |
| `checked_on`, `checked_by` | Ts, str | Date and person |
| `scancode` (Extended) | `{version, by_expression: {<expression>: int}, disagreements: [{path, pattern_family, scancode_expression, disposition}]}` | FR-28's cross-check; an undecided disagreement fails `check` |

**Exclusion records.** Kept with the private exclusion list outside the repository; no committed file holds them.

**Selection evidence** `corpora/evidence/selection/{gis,aec,ms}.json`. GIS: `counted_on`, per source `{source_id, issues, discussions, doc_pages}`, per tool family (`arcpy`, `pyqgis`, `geopandas_gdal`) the covering primaries and, in Full, the backup with its counts or shortfall, and the count of family-P primaries. AEC: `counted_on`, `merged_prs`, and `fix_prs[]` as `{repo, number, merge_sha, class, has_test}`, with `class` one of `constant`, `unit`, `formula`, `clause`, `bounds`, `table`; Full adds `parent_sha` and `files[]` per PR (FR-25). M&S: `run_on`, `image_digest`, `dockerfile_sha256`, `packages` (name and version, the dependency set SDD-15 C-6 reuses), `docker_run` (the exact line), `mount: full_checkout`, `python`, `selector`, `collected`, `passed`, `failed`, `errors`, `skipped`, `xfailed` and `tolerance_assertions` over the tests outside `tests/test_examples.py`, `test_examples` with the same counts, `duration_s` and `oracle_paths[]`; Full adds `backups[]` with the same fields for trimesh's core tests (FR-20).

**Stamp** `$AIA_DATA_DIR/corpora/<corpus_id>/<source_id>.fetch.json`, written last by `fetch`: `commit`, `files_sha256` (SHA-256 over the sorted lines `<sha256>  <rel_path>` of every checked-out file), `globs_sha256` (of the entry's `include` and `exclude`) and `fetched_at`. Kept beside the tree so the tree's file list stays untouched (SDD-06 G2-9).

**Fetch log** `$AIA_DATA_DIR/corpora/fetch-log.json`, copied into the Gate 1 evidence: `run_at`, `platform_commit`, `result`, and per entry `{corpus_id, source_id, commit_expected, commit_actual, files_sha256, archive_ok, license_files_ok, bytes, files_included, ext_counts, format_facts}`. `format_facts` holds the `FILE_SCHEMA` of each included `.ifc` and the `m_EditorVersion` of each included `ProjectSettings/ProjectVersion.txt`.

**Full and Extended records.**

| Record | Where | Fields and rules |
| --- | --- | --- |
| Card | `corpora/cards/<corpus_id>.json` and `.md` (committed) | `corpus_id`, `inputs_sha256` (over the entries and evidence files it was built from), `purpose`, `consumers` and `limits` (copied from Chad's `corpora/cards/notes/<corpus_id>.yaml`), `sources[]` `{source_id, url, commit, spdx, family, uses_allowed, obligations, notice}`, `selection` (the summary counts), `fetch` `{files_included, bytes, ext_counts}`, `rebuild` (the exact `fetch` line). Nothing about the private exclusion list; no third-party text beyond `notice` |
| Mirror log | `$AIA_DATA_DIR/mirrors/<source_id>.mirror.json` | `source_id`, `url`, `fetched_at`, `bytes`, `pin_present`, `pr_refs[]`, `verified_shas[]`; `mirror_path()` trusts a mirror only when its pin and every cataloged SHA verify |
| Buyer root (Extended) | A private directory or repository on the firm's box | `manifests/`, `policy.yaml`, `evidence/`; the firm's own exclusion list stays outside every repository; never inside the platform repository or another public repository |

### 4.4 Interfaces

**Consumes.** SDD-00 v0.3 §5.1 (ids, `Hash`, `Ts`), §5.3 (labels, for C-9 and the buyer root), §5.4 (CorpusManifest entry, with `license.note` and the glob rule), §5.5 (the `provenance` fields consumers copy), §5.16 (`corpus_ref`), §5.17 (a training source must allow `finetune` and may not evaluate the same model), D-00.12 (paths), D-00.13 (the container profile), D-00.21 (the core freeze; §5 sequencing), C-1 and C-14 (network at setup time only), C-18 (until D-05.1 is approved). SDD-06 D-06.1 and §6 (the declared Gate 2 set and its fixture minimums).

**Produces.** A command-line tool and Python functions; SDD-00 §6 lists the Core commands (CR-28) and §9.4 below asks for the Full ones.

| Command | Tier | Behavior | Exit |
| --- | --- | --- | --- |
| `aia-corpora fetch [--corpus ID]... [--source ID]... [--offline [--from-mirror]]` | Core; `--from-mirror` Full | For each requested entry: `git init`, a sparse checkout of the include paths, `git fetch --depth 1 --filter=blob:none <url> <sha>`, checkout, into `<source_id>.tmp`; an archive is downloaded and hashed instead; a `generated_by` entry runs its script with the network blocked. Verifies commit, archive and license-file hashes, renames into place, writes the tarball, the stamp and the fetch log. `--offline` rebuilds from tarballs, `--from-mirror` from a verified mirror, and both verify `files_sha256` | 0 when every requested source verifies; 1 with the failing sources named |
| `aia-corpora scan --corpus ID --source ID [--scancode]` | Core; `--scancode` Extended | Writes a license evidence record with empty `decision` and disposition fields for a person to fill; `--scancode` adds FR-28's cross-check | 0; 1 if the source is not fetched |
| `aia-corpora check [--repo] [--strict] [--trees] [--format md or json]` | Core | Default (hosted CI, no trees): entries against §5.4 and `policy.yaml`, evidence completeness, dispositions and pin agreement, the excluded list, roles per domain, the FR-17 pool rule, labels (C-9) and, in Full, card staleness. `--repo` adds the vendoring allowlist (§4.8); `--strict` requires the selection evidence; `--trees` (local) adds stamp agreement, FR-13 and FR-14; `--format md` prints the license matrix: per entry the SPDX id, family, uses, obligations, the rule that limited it and the evidence date | 0 or 1 with one line per failure |
| `aia-corpora card [--corpus ID]... [--format md or json]` | Full | Writes the cards of §4.3 | 0; 1 on missing evidence |
| `aia-corpora notices --source ID... --use excerpt or finetune --out PATH` | Full | Writes THIRD_PARTY_NOTICES for an artifact that quotes or trains on the named sources; refuses a source whose entry lacks that use | 0 or 1 |
| `aia-corpora mirror [--source ID]...` | Full | FR-24: `git clone --mirror`, PR head refs for cataloged PRs, verification, the mirror log | 0 or 1 |
| `aia-corpora outdated [--corpus ID]...` | Extended | FR-29's report; `git ls-remote` for heads and tags, a depth-1 sparse fetch of the license paths at the upstream head | 0; never modifies a file |
| `--root DIR` on every command | Extended | FR-28's buyer root; the default is the platform repository's `corpora` | As the command |

```python
# aia_contracts.corpus (D-05.9 A, SDD-00 §3.1); standard library only, no network
Use = Literal["index", "excerpt", "finetune"]
def in_scope(rel_path: str, include: Sequence[str], exclude: Sequence[str]) -> bool: ...  # C-12
def source_root(entry: CorpusManifestEntry, data_dir: Path) -> Path: ...  # raises StaleSourceError unless the stamp's commit and globs_sha256 match the entry
def files(entry: CorpusManifestEntry, data_dir: Path) -> Iterator[Path]: ...  # source_root, then in_scope; tracked files only; sorted
def permits(entry: CorpusManifestEntry, use: Use) -> bool: ...  # use in uses_allowed and the entry passed the exclusion check
# aia_corpora only
def load(manifest_dir: Path, corpus_id: str | None = None) -> list[CorpusManifestEntry]: ...  # validated; refuses an id policy.yaml does not list
def family(license_id: str) -> Literal["P", "A", "C", "O", "X"]: ...
def mirror_path(entry: CorpusManifestEntry, data_dir: Path) -> Path: ...  # Full; raises MirrorUnverifiedError unless the mirror log verifies the pin
```

The chunker copies `provenance` (SDD-00 §5.5) from the entry, so a hit carries its license id and label. Family C also requires the copyright line and a link beside every displayed excerpt, which provenance does not carry: the component that displays an excerpt (the gateway's answer renderer or Repo Q&A) looks up `notice` and `url` by `(corpus_id, source_id)` from the manifests at answer time. The C-12 test vectors live in `corpora/tests/glob_vectors.json` so every reader can run the same cases.

### 4.5 Failure handling

| Failure | What the component does |
| --- | --- |
| A pinned commit is gone upstream (repository deleted, history rewritten) | `fetch` fails and names the source; `fetch --offline` rebuilds from the tarball, or from a mirror in Full; Chad promotes the backup if the source cannot return, and records it in `DECISIONS.md` |
| A fetch is interrupted (crash, Ctrl-C, disk full) | The `.tmp` directory is discarded on the next run; no rename, no stamp, so `source_root()` refuses the source |
| A pin is bumped without a re-fetch | The stamp's commit differs from the entry; `source_root()` raises `StaleSourceError` and `check --trees` fails |
| A license file's hash differs at the pin | `fetch` fails; nothing is accepted automatically; `scan` and a new decision follow |
| An archive's hash differs, or a generator's output differs between runs | `fetch` fails and deletes the partial output |
| `scan` meets a statement no pattern maps, a second family or a second copyright holder | It is recorded as `unknown` or with an empty disposition; `check` fails until Chad decides it |
| An entry has not passed the exclusion check | `check` exits 1; Gate 1 is blocked |
| Upstream relicenses after the pin | No effect until a pin bump, which requires new evidence (FR-9); in Extended, `outdated` reports it early |
| A takedown or license dispute upstream (Blueprints tabulates Eurocode values: corpora-aec risks) | Remove the entry; consumers rebuild chunks and indexes from the manifests, since nothing derived is published; the backup takes the role |
| No container engine for the M&S run | FR-12 is pending with Chad's written waiver at Gate 1 (D-05.11); the run moves to the first hour of P4-06 (evals-sandboxing §2) |
| GitHub rate limits while mining fix PRs | Cache responses; the GIS counts come from corpora-gis §6, dated 2026-11-05 |
| A consumer asks `permits()` for a use the entry lacks | `False`; the chunker skips the source with a reason and the fine-tune pipeline aborts the run |
| A mirror lacks the pin or a cataloged SHA | `mirror` fails and names it; `mirror_path()` raises; consumers fall back to their own fetch (SDD-08, SDD-14 Core plans) |
| A card is stale | `check` fails until `card` is rerun |
| A PDF's text cannot be extracted (FR-27) | The exclusion check cannot cover it, so the entry is refused |
| A non-public entry sits in the platform root, or ScanCode disagrees with the pattern scan | `check --repo` fails (C-9); a disagreement is `unknown` until decided |

### 4.6 Governance and security

**Exclusion ([program operating constraints](../plan/PROGRAM.md#operating-constraints)).** A hard constraint for every entry, Chad's own work and generated fixtures included. Every source is checked against a private exclusion list kept outside the repository. Own work carries an authorship statement.

**License verification, per source.** Checked at the pinned commit, in five places, because a license file, headers, a README and subfolders can disagree (corpora-gis risks; corpora-ms risks):

1. Root license files (`LICENSE*`, `LICENCE*`, `COPYING*`, `LICENSING*`): path and SHA-256 recorded.
2. Statements: `scan` reads the first 40 lines of each included text file [choice] and every notice file, and maps lines by these patterns, case-insensitively. P: an `SPDX-License-Identifier` naming a family-P id; "Permission is hereby granted, free of charge"; "Redistribution and use in source and binary forms"; "Licensed under the Apache License"; "CC0"; "public domain". A: "Creative Commons Attribution 4.0" or "CC BY 4.0" without SA, ND or NC. C: "GNU General Public License", "GNU Lesser", "GNU Library General", "Mozilla Public License", "Common Development and Distribution", "ShareAlike", an SPDX id of family C. X: "GNU Affero", "NoDerivatives", "NonCommercial", "Companion License", "Reference-Only", "End User License Agreement", "Asset Store", "internal purposes only", and "All rights reserved" with no family-P grant in the same file. Any other line containing `licen`, `copyright`, `(c)`, `©`, `terms of use` or `proprietary` is `unknown`. Copyright holders are taken from `Copyright` lines and compared with the root license's holder.
3. README and packaging metadata (the lizmap-plugin and anaStruct pattern).
4. Nested notices: every file whose name matches `(?i)(licen[cs]e|copying|notice|third[ _-]?party)`, so `Third Party Notices.md` (ml-agents), `NOTICE.md` (GraphicsTools) and `logo/license` (crest) are found; each is excluded by glob, out of scope, or recorded.
5. Decision by the D-05.1 rules: one family covers every included file, the strictest governs a conflict, a family-X statement excludes the paths or the source. The entry records the SPDX id or LicenseRef, uses no wider than the family, the notice text and the date.

Core sources with files or statements under other terms, handled by these steps: ORStools (headers), crest (example folders), gems-tools-pro (vendored and modified third-party files), scikit-fem (`docs/examples`), trimesh (`models/`) and IfcOpenShell (GPL and AGPL directories). Full adds lizmap-plugin (version statements), FMEData (bundled data), GraphicsTools (`NOTICE.md`) and pymunk (bundled C source).

**Scan method (PROPOSED).** The pattern scan is Core because it fails closed: any license-like line it cannot map is `unknown` and blocks `check`, which is what Gate 1 needs over about twenty-five curated sources. ScanCode toolkit (file-level detection, the method behind The Stack v2: finetuning §2) is an Extended cross-check rather than the Core scanner: its install and run time buy detection breadth that matters on a firm's archive of many repositories (FR-28), not on sources each read by hand.

**Execution of third-party tests** (MS-4, MS-7; C-10). Until P3-05 builds `run_sandboxed()`, the D-00.13 profile is written out as one line; the image is throwaway, so SDD-00 GAP-00.12 is unchanged and SDD-15 C-6 reuses only the recorded package list. Values marked [choice]:

```text
docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL \
  --security-opt no-new-privileges --user 1000:1000 --pids-limit 512 --memory 4g --cpus 4 \
  -e PYTHONDONTWRITEBYTECODE=1 -v <checkout>:/src:ro -v <out>:/out -w /src <image@digest> \
  timeout 1800 python -m pytest -p no:cacheprovider -k "not test_mamba" --junitxml=/out/junit.xml tests
```

The cache plugin and bytecode writes are off because the source mount is read-only; the image is `python:3.12-slim` pinned by digest, with scikit-fem's test dependencies installed at build time, the only time it has network. trimesh's core-test run in MS-7 uses the same line with its own image and selector.

**Publication.** Every committed result, posted video, blog post and other published artifact (rule 4) quotes only sources whose entry allows `excerpt`; for a case or answer that cites any other source, it keeps the case id, the verdict, the metrics and the citation pointers and drops the answer and excerpt text (SDD-13 already does this for ORStools). In Core, review at each Evidence Pack checks it and SDD-07 FR-18 checks the GIS project's committed files mechanically.

**Buyer-archive mode (Extended).** A firm's archive never enters the platform repository: its root sits on the firm's box, its entries carry `internal` or `restricted` labels, and chunk provenance carries the label, so the gateway's routing policy keeps them on local endpoints (SDD-00 §5.3, D-00.9). The firm's own exclusion list stays on its box, outside every repository. ScanCode runs by default there.

**Other controls.** Fetching is the setup-time exception of SDD-00 C-1; the read functions open no connection (NFR-2), and a firm can mirror every pin. Fetched trees are untrusted data: format handlers never execute their content (SDD-00 C-10), third-party tests run only as above, and retrieved text reaches a model as delimited, provenance-tagged data (SDD-00 C-5). Every entry in the platform root is `public` (C-9). Nothing derived from a corpus (chunk files, indexes, embeddings, span datasets) is published; build scripts and cards are (corpora-gis §3, policy point 5). The manifests, code, evidence, cards and generated fixtures are Chad's work under the platform repository's license (D-00.17, OPEN – Chad); fixtures derived from TIGER/Line carry the Census citation.

### 4.7 Technology choices

| Dependency | Version floor | License | Why this one |
| --- | --- | --- | --- |
| git CLI | One that supports `--filter=blob:none`, `git sparse-checkout`, fetching a full SHA at depth 1 and `clone --mirror` [unverified on the development environment; review B of v0.1 ran the fetch sequence against GitHub] | GPL-2.0 [unverified] (a tool, never imported) | Pins, sparse fetches, tarballs and mirrors without a library |
| `aia-contracts` (pydantic 2.14.3) | As SDD-00 D-00.2 pins it | MIT | The §5.4 model is the validator; no second schema |
| PyYAML | 6.0.3 (PyPI, uploaded 2025-09-25; Python 3.8+) | MIT | Manifests in the same format as the platform's other configuration files |
| Docker engine (Docker Desktop allowed as a development convenience) | Version recorded at MS-1 | Docker Desktop is proprietary, a development convenience only (SDD-00 C-19) | The M&S runs under the D-00.13 profile |
| GitHub CLI `gh` | A current release | MIT [unverified] | Fix-PR mining for FR-11 and FR-25; read-only token (C-3) |
| pypdf | Pinned at MS-9 [unverified] | BSD-3-Clause [unverified] | Full: extracts PDF text for FR-27, pure Python, no system package |
| ScanCode toolkit | 32.5.0 (PyPI, 2026-01-15; Python 3.10+) | Apache-2.0 and CC-BY-4.0 parts | Extended: the FR-28 cross-check, in its own environment |

### 4.8 Repository shape

```text
platform-repository/
  corpora/                    workspace member: distribution aia-corpora, import aia_corpora
    src/aia_corpora/          fetch, scan, check, load, family; card, notices, mirror (Full); outdated (Extended)
    manifests/                gis.yaml, aec.yaml, ms.yaml (each with its domain's stress and pool entries), stress.yaml (herd.stress, general.*)
    policy.yaml               the D-05.1 matrix, admitted license ids, scan patterns, excluded sources; mirror_sources (Full)
    evidence/                 license/, selection/
    generators/               Chad's fixture generators, those SDD-13 and SDD-15 write included (FR-19)
    cards/                    Full: generated cards; notes/ holds Chad's purpose and limits lines
    LICENSES/                 upstream license texts kept as notices only
    tests/                    synthetic fixture trees built in the tests, glob_vectors.json
  docs/gates/gate1/           Gate 1 evidence (FR-15)
```

Conventions that cannot be looked up: the allowlist that `check --repo` enforces is exactly the directories above; a manifest change and its evidence travel in one commit (NFR-4); test fixtures are synthetic trees built in the test itself, so no third-party file is ever copied in; the private exclusion list, `$AIA_DATA_DIR` and any buyer root never sit inside a public repository; cards are regenerated, never edited by hand.

## 5. Work breakdown

Milestone numbers MS-1 to MS-5 keep their v0.2 meaning, because SDD-08 and SDD-15 cite MS-3 and MS-4. Hours are honest estimates [estimate] unless a cell cites a brief; v0.2 compressed MS-1 to MS-5 into 12 h, and its own risk R-05.7 put that scope at 12–15 h.

| MS | Tier | Outcome | Main tasks | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Core | Platform scaffold, contracts and corpus tooling | GAP-00.3: workspace, CI workflow, import contracts, project template (1.0). GAP-00.4: the CorpusManifest model with `license.note` and its schema export (0.5). `fetch`: sparse depth-1 fetch by SHA, archives, generated entries, `.tmp` and rename, stamp, tarball and `--offline`, fetch log with `ext_counts` and `format_facts` (1.75). `scan`: the §4.6 patterns, `unknown`, notice names, copyright holders (1.0). The check against the private exclusion list (1.0). `check` with `--repo`, `--strict`, `--trees` and `--format` (0.75). `aia_contracts.corpus`, `load`, `family`, glob vectors (0.75). `policy.yaml`, synthetic-tree tests for §6 (0.5). the stress entry fetched and verified (0.25) | 7.5 | `uv run pytest corpora` green in CI, the FR-2 and FR-5 planted-failure tests included; `aia-corpora check --strict --trees` passes on `stress.yaml` and fails on each planted bad entry | `aia-corpora fetch --corpus herd.stress` on an empty data directory |
| MS-2 | Core | GIS set verified | D-05.2 Core entries at the Appendix D pins and the TIGER/Line archive hash; `scan` and decide (ORStools by rule 1); the exclusion check; `selection/gis.json` from the corpora-gis §6 counts | 1.75 | `check --strict --trees` passes for `gis.*`; `gis.json` meets FR-10 | GIS rows of the license matrix |
| MS-3 | Core | AEC set verified | D-05.3 Core entries with the IfcOpenShell and DynamoRevit include paths; `scan`; the exclusion check; classify the six seed PRs and find at least four more fix PRs | 2.5 | `check --strict --trees` passes for `aec.*`; `aec.json` meets FR-11 | The fix-PR pointer list SDD-14 starts from |
| MS-4 | Core | M&S set verified, headless run | D-05.4 Core entries with the crest, trimesh and ml-agents globs; `scan` (crest's 622 `.meta` files are YAML, not license text); the exclusion check; build the throwaway image; run the suite over the full checkout with the §4.6 line | 3.0 | `check --strict --trees` passes for `ms.*`; `ms.json` meets FR-12 | The baseline test report |
| MS-5 | Core | Gate 1 run | Two fetches into empty data directories and the log diff; `check --repo --strict --trees`; FR-13 from the fetch log; the matrix; the §8 checklist; evidence into `docs/gates/gate1/`; decision recorded | 1.25 | Every §8 item passes or carries Chad's written waiver under D-05.11 | The Gate 1 evidence folder |
| MS-6 | Core | Fine-tune pool and consumer entries | The six `ms.finetune_pool` entries of D-05.5 with full SHAs, license evidence (Mesa's and build123d's NOTICE files recorded), the exclusion check and FR-17's checks (4.0, finetuning Contradicts 2). Generated-entry contract check with a synthetic own-work fixture and integration handoff for SDD-15's later `tg-policy-fixtures` (0.25) | 4.25 | `check --strict --trees` passes for `ms.finetune_pool` and `ms.ground_truth`; FR-17's tests refuse a primary's URL as a pool row | The training-source table SDD-12's model card cites |
| MS-7 | Full | Swap-ready backups, fixture and benchmark sources | lizmap-plugin and large-network-analysis-tools as `gis.backup` (0.8); GraphicsTools as `ms.backup` with its `NOTICE.md` (0.3); trimesh's core-test run with MS-4's line, recorded in `ms.json` (1.25); the FMEData workspace subset (0.75); Unity-Robotics-Hub's `.shadergraph` files (0.4); `general.benchmark/humaneval-infilling` (0.25); selection evidence for the backups (0.25) | 4.0 | `check --strict --trees` passes for each new entry; `gis.json` names a backup per tool family; `ms.json` holds a trimesh block that meets FR-12's thresholds or records the shortfall; the fetch log meets FR-21's counts | A role swap shown as a one-line manifest change |
| MS-8 | Full | Exclusion checks and readable provenance | FR-22 and FR-23 against a private exclusion list kept outside the repository (4.5); `card` for every corpus in Markdown and JSON, the notes files, and `notices` (3.0) | 7.5 | Regenerated cards are byte-identical and `check` fails on a stale card | A corpus card |
| MS-9 | Full | AEC depth and federal criteria | If D-05.8 (a), the federal-criteria set: three to five named documents, archive hashes, extracted text checked, point-of-use copyright pages recorded (1.5). `mirror` for `mirror_sources` with PR head refs, and `fetch --from-mirror` (3.0). The fix-PR catalog to at least 20, with `parent_sha` and `files` (1.5). concrete-properties and QUDT entries (1.0). The six AEC pool rows (2.0, SDD-12 D-12.3 b) | 9.0 | `check --strict --trees` passes for every new entry; every cataloged `merge_sha` and `parent_sha` resolves in a verified mirror; `aec.json` meets FR-25 | A reversed fix replayed from the mirror; a UFC page in the federal-criteria set |
| MS-10 | Extended | Buyer-archive mode, ScanCode, GIS pool, drift monitor, Tier 3 sources | `--root` on every command, non-public labels and `LicenseRef-Firm-` ids in a buyer root, the platform-root refusal, and a demo root generated from a synthetic archive Chad writes (3.5). The ScanCode cross-check, run once on every Gate 1 source (3.0). The six GIS pool rows (2.5). `outdated` (1.5). Godot demo projects and the QGIS `tests/testdata` subset (1.0) | 11.5 | A `restricted` `file://` source ingests under a buyer root and fails `check --repo` in the platform root; its chunks carry `restricted`; a ScanCode disagreement fails `check` until decided; `outdated` reports a planted upstream commit and license change; `check --strict --trees` passes for the new entries | A "firm archive" answered only by local endpoints; a drift report for every pin |

**Totals:** workbook 12 h · Core 20.25 h · Full 20.5 h · Extended 11.5 h

**If time runs short.** Defer Extended first, then Full; Core is never deferred (ground rule 6). Inside MS-10, in this order: the Tier 3 sources (SDD-06's Tier 3 handlers test on synthetic files), `outdated` (pins are re-checked by hand at each bump), the GIS pool rows (SDD-12's GIS result measures transfer from M&S code), ScanCode (the pattern scan alone, which fails closed), then buyer-archive mode (the claim that the pipeline runs on a firm's archive stays a design). Then Full, in this order, with what each deferral loses:

1. History mirrors (MS-9): SDD-08 and SDD-14 fetch history themselves, as their Core plans already do; no offline rebuild from history.
2. AEC pool rows (MS-9): SDD-12's AEC FIM result measures transfer from M&S code.
3. concrete-properties and QUDT (MS-9): SDD-08's Full units rules use synthetic fixtures.
4. The fix-PR catalog beyond 10 (MS-9): SDD-08's recall per class rests on 10 PRs; SDD-14 picks its live-replay PRs itself.
5. Cards and notices (MS-8): Evidence Packs cite the license matrix; model cards are written by hand.
6. FMEData, Unity-Robotics-Hub and HumanEval-Infilling (MS-7): SDD-06's Tier 2 FME and Shader Graph handlers test on the single MIT workspace and synthetic graphs; SDD-12's regression check has no pinned source.
7. Swap-ready backups (MS-7): a Phase 4 swap costs about an hour [estimate] plus the risk that the backup misses its criterion (R-05.4).
8. The federal-criteria set (MS-9): P2-02's source documents are chosen without this set; the US-facing standards story has no quotable text.
9. MS-8's checks against the private exclusion list, last.

**Sequencing notes.**

- **Gate 1.** R40 places P1-05 at 13.5 h on 2026-11-19 to 11-21, a day before Gate 1 (2026-11-22). MS-1 to MS-5 are 16 h, 2.5 h more, about 0.4 day at 40 h/week [analysis], so Gate 1's margin thins to about half a day unless MS-1 starts earlier.
- **Can start early.** MS-1 needs only the platform repository (D-00.17 to D-00.19) and the environment session (R40: 2026-11-05), so its tooling can use any free hours before P1-05 start; that is the main protection for Gate 1. Entries can be drafted once D-05.1 to D-05.4 are approved; MS-7's backup entries reuse MS-2 to MS-4's work.
- **Blocks on.** The platform repository and SDD-06 D-06.1 (P1-05 start, R40: 2026-11-19); Docker reachable from the development environment before MS-4; the settled three-domain, corpus-per-project scope (D-PLAN.12).
- **Needed by (R40).** P2-02 start, 2026-11-25: MS-9's federal-criteria part, if D-05.8 (a). P2-04 start, 2026-11-29: the Gate 2 fixtures of MS-1 to MS-4. P2-05 start, 2026-12-05: `gis.primary`. P3-02 start, 2026-12-16: MS-6 (early signal: missing at P3-01 start, 2026-12-14). P4-04 start, 2026-12-31: SDD-13 MS-1 builds FR-16's generator and `repo-qa-planted`; MS-7's GIS backups and FMEData for SDD-06's GIS Tier 2 handlers. P4-05 start, 2027-01-11: MS-9's mirrors and catalog for SDD-08 and SDD-14. P4-06 start, 2027-01-17: MS-6's `tg-policy-fixtures`, and MS-7's trimesh run, which turns R-05.4's swap into a manifest edit.
- **Gates and the freeze.** Corpus preparation is core work that the Gate 3 rule allows before Gate 3, because it builds no domain agent. Between the final `freeze/core` tag at the passing Gate 3 review and the last Gate 4 run (by Gate 4, R40: 2027-01-24), `aia_contracts.corpus` is part of the frozen core (SDD-00 D-00.21), and no pin of an entry that a gate suite cites in `corpus_ref` changes; new Full entries may be added, since they change neither.
- **E-03 resolved.** The revised workbook makes Gate 1 and P2-04 depend on P1-05; D-PLAN.5 records the correction.
- **Horizons.** Core targets Gate 1, 2026-11-23, with the M&S pool ready before fine-tuning. The live window ends 2027-02-11. Full work follows its actual consumers and license/publication prerequisites; no historical R45/R50 margin proves that it fits. The product window starts 2027-02-18, includes the capstone, and targets 2027-03-21. Remaining Full/Extended work may extend beyond that target. Scope stays estimated rather than being reduced to the workbook allowance.

## 6. Test and evaluation plan

- **Unit tests** (hosted CI, no network, synthetic trees): each D-05.1 rule and family-use pair; unknown and excluded license ids; the FR-17 pool rule; the C-12 glob vectors through `in_scope()` and `files()`; `files()` with an untracked file and a `.git/` path (FR-7); evidence completeness, dispositions and pin agreement; the document rule (FR-14); `permits()` with a failed exclusion check; `source_root()` with a stale stamp; notice files named `Third Party Notices.md`, `sub/license` and `LICENCE.txt`; a `generated_by` script outside `corpora/generators/` (FR-19); a non-public label in the platform root (C-9); NFR-2 with sockets blocked; NFR-3 by running `scan` and `check --format json` twice and comparing bytes.
- **Integration tests** (marker `net`, run locally): `fetch` from a `file://` git fixture with a correct, a wrong and an abbreviated pin, an edited license file and an archive with a wrong hash; `fetch` killed after checkout and before the rename; `fetch --offline` after the remote is removed; `fetch` of the stress entry by pin. Full: `mirror` and `fetch --from-mirror` against `file://` fixtures with PR refs. Extended: `outdated` against a fixture with a new commit and an edited license.
- **Full and Extended checks**: cards byte-identical on regeneration and stale after an evidence edit; `notices` for Mesa reproduces its NOTICE; a buyer root with a `restricted` `file://` source; a ScanCode disagreement on a synthetic tree.
- **Acceptance**: the §8 checklist at MS-5, on two empty data directories; the completion table of §8 for MS-6 to MS-10.
- **Metrics**: none on models. The thresholds are the selection criteria of §4.2, measured once and recorded in the selection evidence; a source that misses one is replaced by its backup before Gate 1.

**Failure modes most likely to bite**

| # | Failure mode | Test that pins it |
| --- | --- | --- |
| 1 | Material from an excluded source is admitted | The exclusion check against the private list, kept outside this repository |
| 2 | A nested notice with a non-standard name, or a statement no pattern maps, passes silently (crest, ml-agents) | A synthetic tree with `Third Party Notices.md`, `sub/license` under a second holder and a vendor "free to use" line: `check` fails until each has a disposition |
| 3 | Root license MIT, headers GPL (the ORStools pattern) | A synthetic tree: `scan` reports family C and `check` refuses `excerpt` and `finetune` |
| 4 | An interrupted or stale fetch is read under a new commit | Kill `fetch` before the rename, then bump a pin without re-fetching: `source_root()` raises both times |
| 5 | The M&S run sees only the included paths and errors on `docs.examples` imports | `check --strict` refuses an `ms.json` without `mount: full_checkout`; `test_examples` is reported separately |

## 7. Risks

R-05.8 and R-05.11 of v0.2 are merged into R-05.7 and R-05.5.

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-05.1 | Scope narrows to one vertical or a shared corpus | Medium | The source sets change a week before P1-05 | A scope review (settled: three domains, D-PLAN.12) | D-05.6 variants written in advance | Build the single-vertical set |
| R-05.2 | A license statement that contradicts the root is missed, or a federal document holds unmarked copyrighted material | Medium: six Core and four Full sources carry such statements, and the scan is new code | A copyleft or non-free excerpt in a published artifact | `scan` finds a second family, an `unknown` line or a second holder | The five-place check (§4.6); `unknown` fails closed; FR-5, FR-9; FR-27's marked pages; ScanCode cross-check (Extended) | Exclude the paths or drop to `index`; withdraw the artifact |
| R-05.3 | Upstream deletes a repository or rewrites history | Low | The corpus cannot be rebuilt | `fetch` fails | Tarballs and `--offline` (FR-3); mirrors in Full (FR-24) | Promote the backup |
| R-05.4 | scikit-fem fails the headless criterion | Medium: nothing has been executed, and a fifth of its suite imports `docs/examples` | The Test Generator's primary changes | The MS-4 run | Full-checkout mount, the upstream CI selector, `test_examples` reported apart; MS-7's trimesh run makes the swap a manifest edit | trimesh core tests; trimesh then leaves the pool and SDD-15 trains on pint and Mesa (D-05.5) |
| R-05.5 | Third-party proprietary, confidential or privately listed material slips through | Low | High: the [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion broken in public | A hit in a later check; a review | The private exclusion list kept outside the repository | Remove the source; purge derived chunks and indexes; recheck |
| R-05.6 | An upstream license dispute or takedown (Blueprints tabulates Eurocode values) | Low | The pinned source looks infringing | An upstream notice | Publish only code lines; cite tables by clause | structuralcodes becomes primary; it is in no pool, so no training data changes |
| R-05.7 | Schedule: P1-05's Core (16 h) exceeds R40's 13.5 h placement, (the historical R40-L case no longer applies: D-PLAN.7 planned course time separately on November 14) | Medium | Gate 1 late; Phase 2 work displaced | More than 8.5 h used before MS-2 starts (MS-1 is 7.5 h); the weekly review | Build MS-1 before P1-05 start when hours are free; draft entries early; MS-6 after Gate 1 | Gate 1 on primaries, Gate 2 sources and ground truth (ml-agents' `Project/` and the Certification-datasets never waived), backups under D-05.11 waivers |
| R-05.9 | The AEC corpus moves away from a Python code-check library (a corpus-fit risk) | Medium | The PR bot's corpus changes | Gate 1 or a fit review | The Full federal-criteria set adds quotable US text (rule 11) | Blueprints for the scored evaluation; the vendor stress entries (DynamoRevit, AutoCAD, SolidWorks) lead the demo |
| R-05.10 | The law on training moves before Gate 4 | Medium | The fine-tune policy tightens | Re-check at Gate 4, R40: 2027-01-24 (corpora-ms risks) | Families P and O only; no dataset publication | Do not publish adapters |
| R-05.13 | A `restricted` buyer entry or its evidence reaches a public repository or a non-local endpoint (Extended) | Low | High: client data leaves the box | `check --repo` fails on a non-public label; a routing refusal in the audit trail | C-9; buyer roots outside public repositories; labels in provenance; SDD-00 D-00.9 routing | Remove, purge derived artifacts, rotate credentials, record |

## 8. Acceptance checklist (Gate 1)

Run at MS-5. Evidence goes to the platform repository's `docs/gates/gate1/`; the decision goes to `DECISIONS.md`.

| # | Item | Passes when | Evidence |
| --- | --- | --- | --- |
| G1-1 | Manifests valid and within policy | `aia-corpora check --repo --strict --trees` exits 0 | `check.txt` (command output) |
| G1-2 | Roles per domain | The report lists at least one primary and one backup for `gis`, `aec` and `ms`, and ground truth for each | `check.txt` |
| G1-3 | Clean re-fetch, twice | On two empty data directories `fetch` exits 0; every `commit_actual` equals `commit_expected`; every archive and license-file hash verifies; the two fetch logs differ only in `run_at` (NFR-1) | `fetch-log-1.json`, `fetch-log-2.json`, the diff |
| G1-4 | License matrix | Every entry shows its SPDX id or LicenseRef, family, uses within the family, obligations and evidence date; ORStools, crest, gems-tools-pro, scikit-fem, trimesh, IfcOpenShell, ezdxf-dxf, unity-builtin-shaders and ifc-to-citygml3-fme show the rule or exclusion that limited them | `license-matrix.md` from `check --format md` |
| G1-5 | Exclusion check | Every entry passed the check against a private exclusion list kept outside the repository; authorship statements for own work | `checklist.md` |
| G1-6 | Exclusion result recorded | Each entry records its exclusion result | The exclusion result in each entry |
| G1-7 | Selection criteria | `gis.json`, `aec.json` and `ms.json` meet FR-10, FR-11 and FR-12, or FR-12 carries Chad's written waiver (D-05.11) | The three files |
| G1-8 | Gate 2 formats present | `ext_counts` and `format_facts` meet FR-13: the three IFC schemas and both Unity editor lines among them | `fetch-log-1.json` |
| G1-9 | No vendoring | `check --repo` passes and `git ls-files corpora` lists only the §4.8 directories | `check.txt`, the listing |
| G1-10 | No privately published design-code text | FR-14 passes; Chad confirms no entry is a standards document | `checklist.md` |
| G1-11 | Excluded sources absent | No entry matches the C-11 list in `policy.yaml` | `check.txt` |
| G1-12 | Scope decision applied | The D-PLAN.12 scope is recorded and the matching D-05.6 variant is in the manifests | `DECISIONS.md` entry |
| G1-13 | Decision recorded | Go or no-go, with the evidence folder linked, each waiver signed under D-05.11 and actual hours recorded (SDD-00 C-30) | `DECISIONS.md` |

**Completion checks after Gate 1.**

| MS | Tier | Passes when | Evidence |
| --- | --- | --- | --- |
| MS-6 | Core | The six pool rows pass `check --strict --trees`; the generated-entry contract passes on a synthetic fixture, with `tg-policy-fixtures` checked when SDD-15 supplies its generator; FR-17's tests are green; done before P3-02 start (R40: 2026-12-16) | `check.txt`; the CI run |
| MS-7 | Full | FR-20 and FR-21 pass | `gis.json`, `ms.json`, the fetch log |
| MS-8 | Full | FR-18 passes; FR-22, FR-23 and NFR-6 pass with a seeded test list | Test output; one card per corpus |
| MS-9 | Full | FR-24 to FR-26 pass, and FR-27 under D-05.8 (a) | Mirror logs; `aec.json`; `check.txt` |
| MS-10 | Extended | FR-28 to FR-30 pass | Test output; the ScanCode report; the drift report |

## 9. Open decisions and questions

### 9.1 Decisions for Chad

**Settled November 28, 2026 (D-PLAN.57):** Chad adopted every recommendation below (D-05.1 D, D-05.2 A1, D-05.3, D-05.4 C, D-05.5 B, D-05.8 (a), D-05.9 A, D-05.11 (b); D-05.12 concerns non-public material and is not reproduced), and SDD-00 D-00.17 to D-00.19 are answered. D-05.6's variants are not needed: the three-domain scope stands (D-PLAN.12). The table keeps the options for traceability.

SDD-05 also waits on SDD-00's D-00.17 (license and visibility of the platform repository), D-00.18 (its name) and D-00.19 (creation before P4-08), all needed by P1-05 start (R40: 2026-11-19).

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-05.1 | License matrix (RC 17) | A, B, C, D (§4.2) | D: five families and eleven rules | P1-05 start (R40: 2026-11-19) | SDD-00 C-18 governs, read with HANDOFF §2 for Chad's own work |
| D-05.2 | GIS set | A1 to A4 | A1 with one MIT FME workspace in Core; lizmap-plugin, large-network-analysis-tools and FMEData in Full | P1-05 start | The recommended set |
| D-05.3 | AEC set, given that the workbook names Revit, AutoCAD and OpenSees | Blueprints; IfcOpenShell; pyRevit or DynamoRevit; own repository | Blueprints, structuralcodes backup, DynamoRevit, AutoCAD and SolidWorks as index-level stress entries; concrete-properties and federal criteria in Full | P1-05 start | The recommended set |
| D-05.4 | M&S set | A to D | C: scikit-fem and crest, with trimesh and ml-agents; GraphicsTools and Robotics Hub in Full | P1-05 start | The recommended set |
| D-05.5 | Fine-tune pool by tier | A none; B M&S; C B plus AEC; D C plus GIS | B in Core, C in Full, D in Extended | P1-05 start, so that MS-6 lands before P3-02 start (R40: 2026-12-16) | B in Core; C and D wait for SDD-12's Full and Extended tiers |
| D-05.6 | Scope variants | One-vertical set; shared project corpus; both | As tabled in §4.2 | P1-05 start; the plan asks for 2026-11-13 (D-PLAN.12) | Plan stands (approved, D-PLAN.12) |
| D-05.8 | Does this policy govern P2-02's source documents? | (a) Yes: US Government works only (UFC, FHWA, USACE), delivered by MS-9; (b) standards PDFs Chad holds licenses for, used locally and never committed, accepting that their text would be sent to a third-party embedding service; (c) out of SDD-05's scope | (a): a purchased standard's terms are unlikely to allow upload to a third-party API [unverified per publisher], and federal criteria cost nothing and may be quoted (rule 11) | P2-02 start (R40: 2026-11-25) | (c), with a note in `DECISIONS.md`; MS-9 then drops its 1.5 h federal-criteria part |
| D-05.9 | Where do the read functions live? | A `aia_contracts.corpus`; B `aia_corpora`; C all of `corpora/` at layer 0 | A, carried into SDD-00 v0.3 §3.1 (CR-28) | With SDD-00 §3.1, before MS-1 | A, as SDD-00 states it |
| D-05.11 | May Gate 1 pass with a criterion pending? | (a) No waivers; (b) waivers only for the M&S run (moved to the first hour of P4-06) and for backups that are not Gate 2 sources, never for license evidence, the exclusion check, the re-fetch or Gate 2 sources; (c) any item with a written note | (b): the run confirms a selection the briefs already made and a missing backup costs about 0.3 h to add later, while license and exclusion evidence protect hard constraints | Gate 1 (R40: 2026-11-22) | (b), each waiver signed at the gate |

Withdrawn in v0.3 (Appendix C): D-05.7 and D-05.10. Their identifiers stay reserved, so the references in SDD-06, SDD-08 and SDD-13 resolve to §4.2's notes.

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| Each pin re-read at its commit; IfcOpenShell's `v0.9.0` branch and DynamoRevit's `master` move daily, so their Appendix D pins may be bumped with new evidence | §4.2 tables | MS-2 to MS-4 |
| Whether `unity-builtin-shaders`' `license.txt` matches Unity's own download [unverified] | D-05.4; `excerpt` stays off until then | Before any excerpt |
| Per-file provenance of the ezdxf DXF files and KIT's terms for `AC20-FZK-Haus.ifc` [unverified] | D-05.2, D-05.3; rule 9 | Before any excerpt |
| scikit-fem's test dependencies and pass rate in a clean container; nothing has been executed (corpora-ms) | FR-12 | MS-4 |
| The `FILE_SCHEMA` strings in the Certification-datasets; ml-agents' `Project/` text-file bytes against NFR-5 | FR-13, NFR-5 | MS-3, MS-4 |
| Sparse depth-1 fetch by SHA and `clone --mirror` with the environment's git; a fine-grained `gh` token limited to public read access [unverified] | NFR-5, C-3, FR-24 | MS-1, MS-3, MS-9 |
| A Docker engine reachable from the development environment (evals-sandboxing BL 5) | MS-4, MS-7 | The environment session |
| TIGER/Line vintage and archive hash; the EPSG codes for FR-16, confirmed with `projinfo` (corpora-gis §4); EPSG's own terms (pyproj's database, never republished) [unverified] | FR-16 | MS-2; SDD-13 MS-1 |
| Epic's live EULA and the GNU GPL FAQ were not readable for the briefs (corpora-ms); this SDD quotes neither and no rule depends on them | D-05.1 | Before any document quotes them |
| Full and Extended pins and paths: Unity-Robotics-Hub's commit and `.shadergraph` paths, GraphicsTools' full SHA, concrete-properties' and QUDT's commits and vocabulary paths, HumanEval-Infilling's data path and license file, the pool rows' full SHAs; lizmap-plugin's statements at `cc34ae4d8f5d`; the license of pymunk's bundled C source | D-05.2 to D-05.5; FR-20, FR-21, FR-26, FR-30 | MS-6, MS-7, MS-9, MS-10 |
| Each federal document's public-release marking and its point-of-use copyright pages; pypdf's current version and license | FR-27; §4.7 | MS-9 |
| ScanCode 32.5.0's command-line flags and its run time over the Gate 1 sources | FR-28 | MS-10 |

### 9.4 Proposed changes to SDD-00 and to consumer SDDs

Reconciled in SDD-00 v0.4 Appendix E; the requests below are disposition history. They remain PROPOSED for Chad, and future changes use the shared-contract owner rather than redefining contracts here.


v0.2's five requests were accepted in SDD-00 v0.3 and are applied there (Appendix D, CR-24 to CR-28): `license.note`, the gems-tools-pro example, the glob semantics, C-18's deferral to D-05.1 with the pointer rule, and the `aia-corpora` commands with `aia_contracts.corpus` on layer 0. New requests to SDD-00:

1. **§6 command list.** Add the Full commands other components call: `aia-corpora card` (SDD-12's model card, SDD-16's buyer kit), `aia-corpora mirror` (SDD-08, SDD-14); and, Extended, `--root` and `aia-corpora outdated`. Additive.
2. **C-18 wording** (under D-05.8 a). "design-code text is never stored" becomes "privately published design-code text is never stored; US Government works enter only as named documents under SDD-05 D-05.1 rule 11". Why: UFC criteria are public-domain federal works, and the present sentence reads as if they were barred.
3. **§5.17 example.** Replace `ms.finetune_pool`/`trimesh` with `ms.finetune_pool`/`pint`: trimesh is an `ms.backup` entry here (it trains while it evaluates nothing) and pint is a real pool row, so the example matches the manifests. Optional; examples are illustrative.
4. **§9.4's component gaps.** GAP-05.1 is now built and counted in SDD-13 MS-1 (Core, 2.5 h) and GAP-05.2 in SDD-05 MS-6 (Core, 4.25 h with SDD-15's entry); GAP-05.3 moved into MS-8 (Full). The tiered schedule should count them there, not as gaps.

To consumer SDDs (each owner decides):

5. **SDD-06.** Its Full fixture sources are MS-7's (lizmap-plugin, the FMEData subset, Unity-Robotics-Hub, GraphicsTools) and its Extended ones MS-10's (Godot demo projects, QGIS `tests/testdata`). `files()` yields tracked files only (FR-7).
6. **SDD-07.** FR-18 keeps its 60-character threshold.
7. **SDD-08 and SDD-14.** In Full, read history through `mirror_path()` and fix PRs from FR-25's catalog; their Core plans (their own fetches of merge commits and PR refs) stand.
8. **SDD-12.** Pool by tier (D-05.5): the M&S rows are Core and land before P3-02 start (R40: 2026-12-16); the AEC rows are Full (D-12.3 b) and the GIS rows Extended (D-12.3 c); `general.benchmark/humaneval-infilling` is MS-7's; `card --format json` supplies the model card's source table. Its R-12.2 early signal becomes P3-01 start (R40: 2026-12-14).
9. **SDD-13.** FR-17's generator in its MS-1 is accepted (D-05.10 withdrawn); `repo-qa-planted` (its MS-1) and `qgis-fixture-project` (its MS-8) follow FR-19, with generators under `corpora/generators/`.
10. **SDD-15.** `tg-policy-fixtures` follows MS-6's generated-entry contract; its actual fetch and exclusion check complete when SDD-15 MS-1 supplies the generator, before the M&S index and gate cases freeze; its generator moves from `evals/fixtures/build.py` to `corpora/generators/` so that `fetch` can run it (FR-19); pint's row is in MS-6; the scikit-fem run report and package list stay MS-4's.
11. **SDD-16.** Cards and notices can fill the controls matrix's data-provenance row (GAP-00.27); MS-10's demo buyer root is available if the capstone shows `restricted` routing.

### 9.5 Gaps against the workbook

Work that no component owns:

| ID | Item | Tier | Hours | Needed by | Why | Candidate owner | If not done |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GAP-05.4 | A counsel-review packet for the license policy: the D-05.1 matrix and rules, the evidence formats, and the open legal questions (weights as derivative works, aggregates that hold excerpts) | Full, product horizon | About 2 to prepare [estimate]; counsel's time is outside the plan | Before any commercial reliance on the policy (corpora-ms §7, point 7); D-PLAN.23 sets the product horizon | No software component owns a legal review | Chad, in the product horizon | Commercial reliance waits |

Referenced, not new: GAP-00.3 and GAP-00.4 (inside MS-1, "In estimate" in SDD-00 §9.1); GAP-00.11 (golden sets: SDD-07 and SDD-13 to SDD-15; SDD-05 supplies pointers); GAP-00.12 (SDD-15's image, which reuses MS-4's package list); GAP-00.14 (SDD-06's Tier 2 handlers, Full, the reason MS-7's fixture sources are Full). Retired in v0.3: GAP-05.1 (to SDD-13 MS-1), GAP-05.2 (to MS-6), GAP-05.3 (to MS-8).

## 10. Handoff to implementation

**Preconditions.**
1. D-00.17 to D-00.19 are answered or their defaults taken, so that MS-1 can create the platform repository with GAP-00.3's workspace and CI and GAP-00.4's CorpusManifest model.
2. The environment session is done (R40: 2026-11-05): uv with Python 3.12, Docker reachable from the Linux or WSL2 environment, `$AIA_DATA_DIR` on ext4, a read-only `gh` token (C-3).
3. D-05.1 to D-05.4, D-05.9 and D-05.11 approved or their defaults accepted; SDD-06 D-06.1 answered; the D-PLAN.12 scope recorded.
4. The private exclusion list is in place outside every repository.

**First session.**
1. Read this SDD; SDD-00 §3.1, §5.1, §5.4, §5.5, §5.17, §8 (C-1, C-14, C-18, C-27, C-30), D-00.10, D-00.12, D-00.13 and D-00.21; SDD-06 D-06.1 and §6.
2. Check `git -C <platform repository> status --short --branch` (or create the repository under D-00.18), that `$AIA_DATA_DIR` is on ext4 and that the private exclusion list is outside every repository.
3. Enter plan mode and produce an implementation plan for MS-1 only, carrying §3.3 constraints C-1 to C-12 verbatim; stop for Chad's approval (workspace convention: plan-mode approval before multi-file changes).

**Answered elsewhere.** Interpreter, lockfile and lint rules: SDD-00 D-00.2. Paths: SDD-00 D-00.12 and §7.1. Which project reads which `corpus_id`: SDD-07 C-7, SDD-13 C-3, SDD-15 C-3. What `AEC003` checks against: SDD-08 D-08.2. Commit identity: the workspace `CLAUDE.md`.

**Conventions to record in the platform repository's `CLAUDE.md`** (corpora section):
- Corpora enter only through `corpora/manifests/*.yaml`. Never commit a fetched file; tests build synthetic trees.
- A manifest change and its evidence go in one commit. Never widen `uses_allowed` beyond the family in `policy.yaml`.
- Pins are full 40-hex SHAs; a bump means `fetch`, `scan`, the exclusion check and a new decision. No pin a gate suite cites changes between the final all-package `freeze/core` tag and the last Gate 4 run.
- The private exclusion list stays outside every repository.
- Third-party code, tests included, runs only in a container with no network and a read-only source mount.
- Consumers call `files()`, `permits()` and `source_root()`; globs follow C-12; there is no second license check.
- Full: cards are regenerated, never edited. Extended: a buyer root never lives in a public repository.

**Definition of done.** Core: every §8 Gate 1 item passes or carries Chad's written waiver under D-05.11; MS-6's completion check passes before P3-02 starts; CI is green; SDD-00 contracts are unchanged or the §9.4 changes are recorded in its Appendix C or D; actual hours are recorded; every `[unverified]` item this deliverable relies on is checked; no placeholder, skipped test or stub remains (SDD-00 C-30). Full and Extended: each milestone's row in §8's completion table, under the same C-30 conditions.

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| [corpora-gis](../research/corpora-gis.md) | GIS candidates, pins and counts; the GPL index-only rule; ORStools and lizmap conflicts; ground-truth data; FME options; question supply; the GIS pool candidates |
| [corpora-aec](../research/corpora-aec.md) | AEC candidates and PR history; the OpenSees and CC BY-ND screens; the three-tier policy; design-code material; the evaluation design; concrete-properties, QUDT and the AEC pool candidates |
| [corpora-ms](../research/corpora-ms.md) | M&S candidates, measured test counts, crest's per-folder terms, the Unity Companion License, the permissive pool, GraphicsTools, Robotics Hub and the Godot demos, the seven-point policy |
| [finetuning](../research/finetuning.md) | Disjoint training and evaluation repositories; the 4 h pool estimate; ScanCode in The Stack v2; licensing of weights; model and dataset card contents; HumanEval-Infilling |
| [engineering-formats](../research/engineering-formats.md) | Gate 2 formats; the Unity 6 fixture need; the Tier 2 and Tier 3 formats behind MS-7 and MS-10 |
| [evals-sandboxing](../research/evals-sandboxing.md) | Headless execution as an M&S selection criterion; gate-set sizes; Docker under WSL2 |
| [standards-numerics](../research/standards-numerics.md) | Open code-checking libraries cover Eurocode, not US codes; option E; UFC 3-301-01's public-release marking and point-of-use copyright note |
| Course requirements (course material, not reproduced here) | Dataset availability and E-25, as neutral pointers |
| [SDD-00](SDD-00-system-architecture.md) v0.3 with Appendix D; SDD-06 v0.4, SDD-07 v0.3, SDD-08 v0.3, SDD-12 v0.2, SDD-13 v0.3, SDD-14 v0.2, SDD-15 v0.3 | §3.1 layers, the §5.4 entry, storage paths, the container profile, D-00.21, C-1, C-14, C-18, the §9 ledger; CR-24 to CR-28; the consumer requests answered in §9.4 |
| exec-schedule (historical) (R40, R40-L, R45, R50), schedule-facts (historical) | P1-06's hours and R40 dates, Gate 1's margin, every needed-by event |
| PyPI JSON API, opened 2026-11-05 for v0.2: `https://pypi.org/pypi/PyYAML/json`, `https://pypi.org/pypi/scancode-toolkit/json`, `https://pypi.org/pypi/pyproj/json` | PyYAML 6.0.3 (MIT); ScanCode toolkit 32.5.0; pyproj 3.8.0 (MIT, Python 3.12+) |
| GitHub REST API through `gh api`, read-only, 2026-11-05 (for v0.2) | The full SHAs of Appendix D; the geopandas v1.2.0 and Blueprints v0.8.0 tags; ml-agents' `Project/` counts, `Third Party Notices.md` and size; scikit-fem's `tests/test_examples.py` and `tests/test_mesh.py`; crest's `logo/license` and optional folders; DynamoRevit's tree; the files of Blueprints #1050 and #1087 and structuralcodes #307 and #323; the KIT data line in `ifc-to-citygml3-fme` |
| Reviews A and B of v0.1 (planning artifacts, not published) | The findings v0.2 answered |

### B. Glossary

- **Corpus**: the entries that share a `corpus_id` (`<domain>.<role>`); a source is one repository, archive or generated set.
- **Family**: one of P, A, C, O, X in the D-05.1 matrix; it bounds an entry's `uses_allowed`.
- **Publication**: anything outside the live demo session: datasets, committed results, posts, READMEs, slides, posted videos, model and dataset cards.
- **Stamp**: the `<source_id>.fetch.json` file written last by `fetch`; `source_root()` trusts a tree only when its stamp matches the entry.
- **Tarball**: the archive of a verified checkout under `$AIA_DATA_DIR/archives/` that `fetch --offline` rebuilds from; never committed.
- **Mirror** (Full): a verified bare clone with full history and the cataloged PR refs under `$AIA_DATA_DIR/mirrors/`.
- **Card** (Full): the generated per-corpus summary of sources, licenses, obligations, exclusion result and selection evidence.
- **Private exclusion list**: kept outside every repository; its contents are never committed.
- **Buyer root** (Extended): a corpora root on a firm's box with its own manifests, policy, evidence and exclusion list.
- **Pool**: the training-only sources (`role: finetune_pool`) plus permissive backups that evaluate nothing.

### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft from the three corpus briefs, finetuning, engineering-formats, evals-sandboxing and SDD-00 v0.2. All decisions PROPOSED |
| v0.2 | 2026-11-05 | After reviews A (builder, conformance, discipline) and B (technical soundness). Blocker: exclusion handling reworked (FR-8). Majors: tooling cut to fit 12 h (D-05.7: sparse depth-1 fetch by full SHA, tarballs instead of mirrors, a fail-closed pattern scan with `unknown`, case-insensitive notice names and copyright holders, the matrix from `check --format md`); read functions proposed for `aia_contracts.corpus` (D-05.9), glob semantics C-12; the fine-tune pool kept here under GAP-05.2; scikit-fem run over the full checkout with `test_examples` apart; `.tmp`, rename and stamp for every fetch; publication extended to committed results and posted videos; FR-11 no longer requires a test on every fix PR and adds `table`; sequencing corrected. Minors: D-05.8, D-05.10 and D-05.11 added; `format_facts` and FR-13 tied to SDD-06 D-06.1; bubblewrap dropped; the MS-4 container line written out; one home for license-file hashes; GAP-05.1 placed before P4-04; pins resolved to full SHAs; rule 9; hosted-CI and `--trees` checks split. Declined: review B's "SDD-12 owns the pool"; review A's claim that SDD-08's `GIS003` needs GAP-05.1; review B's clause-text detection in `.html` and `.txt` files |
| v0.3 | 2026-11-05 | Direction and calendar (ground rules 6 and 12); adopts SDD-00 v0.3. **Tiers:** every requirement, milestone and entry carries Core, Full or Extended; §5 is the tiered table (Core 20.25 h: MS-1 to MS-6; Full 20.5 h: MS-7 to MS-9; Extended 11.5 h: MS-10) with the exact totals line, a deferral order and R40 sequencing for both horizons; header dates and every needed-by are R40 events (P1-06 2026-11-19 to 11-21; Gate 1 2026-11-22). **Honest Core:** v0.2's scope re-estimated at 14.5 h, inside the 12–15 h its own R-05.7 gave; GAP-00.3 and GAP-00.4 (1.5 h) sit inside MS-1, as SDD-00 v0.3 marks them "In estimate"; the cut line is gone and its five rungs are plain Core; the M&S pool (v0.2's GAP-05.2) is Core MS-6, because the Core SFT and P3-02's FIM need it before P3-02 starts. **Promoted, with hours and a named goal each:** v0.1's mirror (FR-24; the matrix command is not repeated, since `check --format md` renders the matrix and FR-18's cards render it per corpus); the cross-domain pool as AEC rows (Full) and GIS rows (Extended); swap-ready, evidenced backups (FR-20); corpus cards and notices (FR-18, v0.2's stretch item); FR-22 and FR-23; the extended fix-PR catalog (FR-25); concrete-properties, QUDT and federal criteria (FR-26, FR-27, rules 10 and 11); Tier 2 fixture and benchmark sources SDD-06 and SDD-12 asked for (FR-21); buyer-archive mode with ScanCode, a drift monitor, GIS pool rows and Tier 3 sources (FR-28 to FR-30). Not promoted, for lack of a consumer: MuJoCo models, MixedRealityToolkit, QGIS's processing plugin. **Withdrawn**, because they existed only to fit the 12 h budget: D-05.7 (its Core choice stays on its merits) and D-05.10 (SDD-13 v0.3 builds the CRS fixtures in its MS-1 under option a); the cut line; GAP-05.1 to GAP-05.3 as gaps. **New:** D-05.12; GAP-05.4; R-05.12 and R-05.13; R-05.8 merged into R-05.7 and R-05.11 into R-05.5. **SDD-00 v0.3:** CR-24 to CR-28 accepted and applied there, so §9.4 lists only new requests; D-05.9 carried by CR-28; C-12 cited by §5.4. **Consumer requests answered:** SDD-06's fixture sources and tracked-files rule, SDD-13's `repo-qa-planted` and `qgis-fixture-project`, SDD-15's `tg-policy-fixtures`, SDD-12's benchmark entry. Links into planning folders replaced by plain-text references |

### D. Pins resolved on 2026-11-05

Full SHAs read from the GitHub REST API on 2026-11-05 for v0.2. MS-2 to MS-4 re-read each license at its pin; a pin that moves needs new evidence (FR-9). Full and Extended entries carry the brief's short SHA in §4.2 and get their full SHA at their milestone (C-5).

| `source_id` | Repository | Commit |
| --- | --- | --- |
| `gems-tools-pro` | DOI-USGS/gems-tools-pro | `f6008e7a5d0c10a0a56ed631a88d704d43a47c71` |
| `geopandas` | geopandas/geopandas | `ead9a4fe380b3e5cb189fca03328af4e1db5fa33` |
| `orstools-qgis-plugin` | GIScience/orstools-qgis-plugin | `e2d403304ab1e0fda0ace3236abd5e6b1c12710a` |
| `invest` | natcap/invest (tag 3.20.2) | `b13d4657603463d4e567471be5d1235555623bc7` |
| `pyogrio-fixtures` | geopandas/pyogrio | `7ae07d4ff0cf37d84f3b17aec452fe55b3c481db` |
| `ifc-to-citygml3-fme` | tum-gis/ifc-to-citygml3-fme | `febf1269fc208113789411191abdca6b2f395588` |
| `blueprints` | Blueprints-org/blueprints | `f5c1dd8804b407b61ba7ef3fb650d62ef02c70dc` |
| `structuralcodes` | fib-international/structuralcodes (tag v0.7.3) | `3a1c45868d6e7268a89fa24fcb1a3a93a7860cf6` |
| `certification-datasets` | buildingSMART/Certification-datasets | `80d976a9b193a26a8e928c3e79bff67af1de68a8` |
| `ezdxf-dxf` | mozman/ezdxf | `c498560bb491c357deda538360ed0c8fdb11f5a7` |
| `ifcopenshell-python` | IfcOpenShell/IfcOpenShell (branch v0.9.0) | `d6bebed2b69b94396b259830368cfa00a2708e58` |
| `dynamorevit` | DynamoDS/DynamoRevit | `ae5daa908847b105c4d1cb34e2c2b077bc10ca00` |
| `codestack` | xarial/codestack | `0cde3849a184cdbbface61238ef431a6ebb9d530` |
| `autocad-codepack` | luanshixia/AutoCADCodePack | `341b5bd153994f4016fc2aa86038e60b36e855c9` |
| `scikit-fem` | kinnala/scikit-fem | `2a2884ba5b040ea977bcb8d346413d2dac070472` |
| `crest` | wave-harmonic/crest | `db0658ff0b2e93e4a9e28cc2867509658b0ecc00` |
| `trimesh` | mikedh/trimesh | `6c158cce226500fc64b12acd265af0cf01d1c212` |
| `ml-agents` | Unity-Technologies/ml-agents | `4649106d09088a6135397e0f8ed7015ec600834a` |
| `unity-builtin-shaders` | TwoTailsGames/Unity-Built-in-Shaders | `6a63f93bc1f20ce6cd47f981c7494e8328915621` |
| `pint` (pool, MS-6) | hgrecco/pint | `5eba2c87f340e1fad53bfbeb554c9d07e17d1917` |
| v0.4 | 2026-11-05 | Completion integration: final shared core-freeze event, SDD-13 FR-17 ownership, and generated-fixture timing clarified. SDD-05 MS-6 proves the generator contract; SDD-15 supplies and checks its real policy fixtures before its index and gate freeze. Contract requests reconciled with SDD-00 v0.4; decisions and source/license verification remain proposed or build-time as marked. Tier totals unchanged. |
| v0.4 | 2026-11-05 | Removed unsupported R45/R50 scope-fit promises. Current milestones require a regenerated dependency-aware schedule and the shared core-freeze constraints before a course-horizon placement is claimed. Estimates unchanged. |
