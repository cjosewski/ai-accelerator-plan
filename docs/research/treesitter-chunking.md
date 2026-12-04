# Tree-sitter ecosystem, code-chunking prior art and open-source contribution options — research brief
_Feeds: SDD-06, MASTER_PLAN (open-source contribution). Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions: every recommendation is `PROPOSED` for Chad to accept or reject. `[unverified]` marks a claim not confirmed against a primary source today. Repository "last push" dates are the GitHub `pushed_at` value read on 2026-11-05; PyPI dates are the upload date of the latest release. Hour figures in this brief that are not from the workbook are estimates and are labeled as such.

## Bottom line

1. **Core library:** `tree-sitter` (py-tree-sitter) **0.26.0**, released 2026-06-30, MIT, Python >= 3.10, precompiled wheels, loads grammar ABI 13 to 15 ([PyPI](https://pypi.org/project/tree-sitter/), [docs](https://tree-sitter.github.io/py-tree-sitter/)). Release 0.25 moved query execution to a new `QueryCursor` class and 0.26 removed `Language.query()`, `Language.version` and the `timeout_micros` properties ([releases](https://github.com/tree-sitter/py-tree-sitter/releases)). Sample code written before mid-2025 does not run unmodified.
2. **`tree-sitter-language-pack` changed character.** It is now **1.23.1** (2026-11-02), MIT, hosted at `xberg-io/tree-sitter-language-pack`, 372 languages, and it **downloads parser binaries from GitHub releases on first use** into a user cache instead of bundling them in the wheel ([PyPI](https://pypi.org/project/tree-sitter-language-pack/), [download model](https://docs.tree-sitter-language-pack.xberg.io/concepts/download-model/)). Honoring the on-prem rule needs an explicit prefetch step. `get_language()` and `get_parser()` still return py-tree-sitter `Language` and `Parser` objects (source read at tag v1.23.1, not run). The pack also now ships its own `process()` chunker with byte-sized chunks. A `v1.24.0` GitHub release was published on 2026-11-05; PyPI still served 1.23.1 when checked.
3. **Grammar coverage is not the problem.** Of the 28 languages and file formats checked (section 2 table), 26 have a maintained MIT grammar in the language pack, and 24 of those also ship as a per-language PyPI wheel. The two gaps are **ShaderLab** and **AutoLISP**: each has only unpublished hobby repositories with no LICENSE file (three for ShaderLab, one for AutoLISP; two of the ShaderLab repositories and the AutoLISP one declare `MIT` in their package manifests only), and neither is in the language pack, nvim-treesitter or the Tree-sitter wiki parser list.
4. **Unity YAML is not standard YAML.** Unity documents it as "a custom subset of YAML", and the `--- !u!{classID} &{fileID} stripped` header form is rejected by standard YAML parsers ([Unity manual](https://docs.unity.com/en-us/engine/current/manual/working-with-scenes/text-scene-format/format-description), [Unity forum](https://discussions.unity.com/t/scene-files-invalid-yaml/597942)). Whether `tree-sitter-yaml` yields a clean tree on it is `[unverified]` (no Tree-sitter install was available to test). Plan on a header-regex document splitter, not on the YAML grammar.
5. **Of the four engineering formats named for the chunker, only ShaderLab is a Tree-sitter-shaped problem.** GeoPackage is an SQLite container ([geopackage.org](https://www.geopackage.org/)); IFC and Unity YAML need dedicated readers. The 30 h for P2-04 therefore covers one Tree-sitter path plus four non-Tree-sitter parsers.
6. **Best-evidenced chunking algorithm:** cAST, a recursive split-then-merge over the AST with size counted in non-whitespace characters (max 2000) and no overlap. Reported gains over fixed-size line chunking: Recall@5 +1.8 to +4.3 points on RepoEval and Pass@1 +2.67 points on SWE-bench Lite ([arXiv 2506.15655](https://arxiv.org/abs/2506.15655)). The reference implementation `astchunk` 0.1.0 is MIT but covers only Python, Java, C# and TypeScript.
7. **Metadata is where an engineering-aware chunker adds value.** LlamaIndex `CodeSplitter`, LangChain's language splitters, Chonkie `CodeChunker` and `code-splitter` attach no symbol path, signature, imports or units; cAST names missing higher-level context as its own limitation. Only Continue's chunker and the language pack's `process()` carry enclosing-scope context.
8. **Open-source contribution, PROPOSED primary:** get a permissively licensed `tree-sitter-shaderlab` into `tree-sitter-language-pack` (either by getting an existing grammar properly licensed or by publishing an MIT one; the most complete existing grammar, `msagca`, declares no license anywhere, while `ownself` declares MIT in its manifests but has no LICENSE file), as a PR to the pack, which accepts external "add parser" PRs and publishes its acceptance criteria. **PROPOSED backup:** a vLLM documentation or bug-fix PR arising from the Herd vLLM engine work (P3-04).
9. **Avoid as the contribution target:** aider (last commit on `main` 2026-05-22, 535 open PRs, CLA), goose (PRs that do not implement an issue already marked "Ready" are closed, and a goose "extension" is a standalone MCP server, not a PR into goose), Continue's indexing code (`@Codebase` is deprecated).
10. **Timing:** P5-06 is scheduled 2027-03-24 to 03-27 (the workbook). For a PR to be in review in substance by late March, upstream contact has to happen during the chunker work in December and the PR has to open no later than the week of 2027-03-08.

## Findings

### 1. The Tree-sitter Python stack as of November 2026

**Versions**

| Item | Version | Date | License | Source |
| --- | --- | --- | --- | --- |
| `tree-sitter` (py-tree-sitter) | 0.26.0 | 2026-06-30 | MIT | [PyPI](https://pypi.org/project/tree-sitter/) |
| Tree-sitter core library and CLI | v0.27.1 | 2026-10-08 | MIT | [releases](https://github.com/tree-sitter/tree-sitter/releases) |
| `tree-sitter-language-pack` | 1.23.1 | 2026-11-02 | MIT | [PyPI](https://pypi.org/project/tree-sitter-language-pack/) |

- py-tree-sitter requires Python >= 3.10, "has no library dependencies and provides pre-compiled wheels for all major platforms" ([README](https://github.com/tree-sitter/py-tree-sitter)).
- ABI: `LANGUAGE_VERSION = 15`, `MIN_COMPATIBLE_LANGUAGE_VERSION = 13` ([docs](https://tree-sitter.github.io/py-tree-sitter/)). Language-pack grammars are ABI 14 except 16 at ABI 15 (including `cpp`, `csharp`, `fortran`, `zsh`), which need a runtime >= 0.25 ([architecture](https://docs.tree-sitter-language-pack.xberg.io/concepts/architecture/)).
- The Python binding (0.26.0) trails the core library (0.27.1). The 0.27 release notes announce no ABI bump ([releases](https://github.com/tree-sitter/tree-sitter/releases)), so the 0.26 binding should load grammars generated by a 0.27 CLI `[unverified]`.

**Current API (0.26.0)**, from the [PyPI page](https://pypi.org/project/tree-sitter/) and the [README](https://github.com/tree-sitter/py-tree-sitter):

```python
import tree_sitter_python as tspython
from tree_sitter import Language, Parser, Query, QueryCursor

PY_LANGUAGE = Language(tspython.language())
parser = Parser(PY_LANGUAGE)
tree = parser.parse(source_bytes)            # bytes, or a read callable plus encoding
query = Query(PY_LANGUAGE, "(function_definition name: (identifier) @function.def)")
cursor = QueryCursor(query)
captures = cursor.captures(tree.root_node)   # dict[str, list[Node]]
matches = cursor.matches(tree.root_node)     # list[tuple[int, dict[str, list[Node]]]]
walker = tree.walk()                         # TreeCursor: goto_first_child / goto_next_sibling / goto_parent
```

- Incremental reparse exists: `tree.edit(...)`, then `parser.parse(new_src, old_tree)`; `old_tree.changed_ranges(new_tree)` returns the changed ranges ([README](https://github.com/tree-sitter/py-tree-sitter)). It suits an editor. For batch indexing a per-file content hash is simpler.
- Input must be UTF-8 or UTF-16 ([README](https://github.com/tree-sitter/py-tree-sitter)). Windows-authored engineering files (batch, AutoLISP, older C#) may be CP-1252 or UTF-16 with a BOM; detect and decode before parsing.

**Breaking changes to design around** ([releases](https://github.com/tree-sitter/py-tree-sitter/releases)):

| Release | Change |
| --- | --- |
| 0.23.0 (2024-08-27) | `Parser.set_language()` removed; `Language()` takes a capsule from a grammar wheel; `Query.captures()` returns `dict[str, list[Node]]`; `Node.sexp()` removed |
| 0.25.0 (2025-07-20) | New `QueryCursor`; `captures`, `matches`, match limit and range setters moved from `Query` to `QueryCursor`; `Language.query()` deprecated |
| 0.26.0 (2026-06-30) | `Language.query()` and `Language.version` removed (use `Query(language, source)` and `Language.abi_version`); `timeout_micros` removed in favor of a `progress_callback`; `Point` is a tuple subclass |

**How grammars are distributed: two routes**

| | Per-language wheels | `tree-sitter-language-pack` 1.x |
| --- | --- | --- |
| Install | `pip install tree-sitter-python` and so on | `pip install tree-sitter-language-pack` |
| Grammar binaries | Inside each wheel | Downloaded on first use from a per-platform GitHub-release bundle (for example `parsers-linux-x86_64.tar.zst`), sha256 in the manifest, cached under `~/.cache/tree-sitter-language-pack/v{version}/libs` on Linux ([download model](https://docs.tree-sitter-language-pack.xberg.io/concepts/download-model/)) |
| Offline use | Works after `pip install` | Works once cached. Prefetch with `ts-pack download ...` or `download([...])`; the cache can be baked into a container image (same page) |
| API | py-tree-sitter objects: `Language(mod.language())` | `get_language(name)` and `get_parser(name)` return py-tree-sitter `Language` and `Parser` objects (see the note below the table). The rest is pack-specific: `process`, `get_tags_query`, `download`, `prefetch`, `downloaded_languages`, `cache_dir`, and documented `Parser`, `Tree`, `Node`, `TreeCursor` types ([Python API](https://docs.tree-sitter-language-pack.xberg.io/reference/api-python/)) |
| Dependency on py-tree-sitter | Optional extra `core` | `tree-sitter>=0.23` ([PyPI JSON](https://pypi.org/pypi/tree-sitter-language-pack/json)) |
| Coverage of the 28 languages checked in section 2 | 24 | 26 |
| Grammar licenses | MIT for every one checked (table in section 2) | Pack policy: permissive only, copyleft not accepted ([contributing](https://docs.tree-sitter-language-pack.xberg.io/contributing/)) |

- The pack's `get_language()` returns a py-tree-sitter `Language`: the Python binding wraps the grammar pointer in a capsule and calls `tree_sitter.Language(capsule)`, and `get_parser()` calls `tree_sitter.Parser(language)` ([`crates/ts-pack-core-py/src/lib.rs` at v1.23.1](https://github.com/xberg-io/tree-sitter-language-pack/blob/v1.23.1/crates/ts-pack-core-py/src/lib.rs), lines 3086-3117; `packages/python/tree_sitter_language_pack/api.py` imports `Language, Parser` from `tree_sitter`). This was read from source, not run; keep a smoke test in the SDD test plan. The API reference also documents pack-specific classes whose method names differ from py-tree-sitter (`Node.kind()`, `Parser.set_language(name)`); what returns them from Python is `[unverified]`. LlamaIndex's `CodeSplitter` checks that the returned parser has a `parse` method and otherwise tells the user to install a pack version below 1.0 ([source](https://raw.githubusercontent.com/run-llama/llama_index/main/llama-index-core/llama_index/core/node_parser/text/code.py)), which indicates an API break at 1.0 (the break itself was not examined).
- The older `tree-sitter-languages` package (1.10.2, 2024-02-04, Apache-2.0) has had no release since February 2024 ([PyPI](https://pypi.org/project/tree-sitter-languages/)). Do not use it.
- The pack bundles query files per grammar (`get_tags_query`, `get_highlights_query`, `get_locals_query`) ([Python API](https://docs.tree-sitter-language-pack.xberg.io/reference/api-python/)). Tags queries are what aider's repo map runs on (section 3).

**Performance for a few thousand files.** No primary source gives a per-file parse time for the Python binding and nothing was measured for this brief `[unverified]`. Facts that bear on the design:

- The pack documents `prefetch()` as loading grammars "before parallel work" ([Python API](https://docs.tree-sitter-language-pack.xberg.io/reference/api-python/)). Design for a process pool keyed by file, with one parser per worker per language.
- py-tree-sitter 0.26.0 does not release the GIL in `Parser.parse()`: there is no `Py_BEGIN_ALLOW_THREADS` around the `ts_parser_parse*` calls ([`tree_sitter/binding/parser.c` at v0.26.0](https://github.com/tree-sitter/py-tree-sitter/blob/v0.26.0/tree_sitter/binding/parser.c), lines 140-185). Threads will not parallelize parsing; use processes.
- aider caches extracted tags per file in a `diskcache` store keyed by filename and validated by mtime, and rebuilds the cache on SQLite errors ([repomap.py](https://raw.githubusercontent.com/Aider-AI/aider/main/aider/repomap.py)). The same pattern keyed by content hash makes re-indexing cost proportional to changed files.
- First build task: time a full parse of the stress codebase and of one corpus on the build machine, and record the result in the SDD test plan.

### 2. Grammar availability, maintenance and license

"Pack" means listed at [docs.tree-sitter-language-pack.xberg.io/languages](https://docs.tree-sitter-language-pack.xberg.io/languages/). "PyPI wheel" is the latest version and upload date from the PyPI JSON API (`https://pypi.org/pypi/<name>/json`). License and last push come from the GitHub repository metadata. All read 2026-11-05.

| Language | Repository | License | Last push | PyPI wheel | Pack | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Python | [tree-sitter/tree-sitter-python](https://github.com/tree-sitter/tree-sitter-python) | MIT | 2026-09-13 | 0.25.0 (2025-09-11) | Yes | ArcPy and QGIS plugin code |
| C# | [tree-sitter/tree-sitter-c-sharp](https://github.com/tree-sitter/tree-sitter-c-sharp) | MIT | 2026-09-29 | 0.23.5 (2026-04-14) | Yes (ABI 15) | Unity scripts, Revit and AutoCAD .NET add-ins |
| C++ | [tree-sitter/tree-sitter-cpp](https://github.com/tree-sitter/tree-sitter-cpp) | MIT | 2026-09-17 | 0.23.4 (2024-11-11) | Yes (ABI 15) | Unreal reflection macros are not C++ syntax; expect ERROR nodes around them `[unverified]` |
| C | [tree-sitter/tree-sitter-c](https://github.com/tree-sitter/tree-sitter-c) | MIT | 2026-09-16 | 0.24.2 (2026-04-22) | Yes | Pack builds from a fork, `xberg-io/tree-sitter-c` |
| Rust | [tree-sitter/tree-sitter-rust](https://github.com/tree-sitter/tree-sitter-rust) | MIT | 2026-09-16 | 0.24.2 (2026-03-27) | Yes | Private stress codebase |
| TypeScript and TSX | [tree-sitter/tree-sitter-typescript](https://github.com/tree-sitter/tree-sitter-typescript) | MIT | 2026-09-17 | 0.23.2 (2024-11-11) | Yes (two entries) | One repository, two grammars; `.tsx` files must use the TSX grammar |
| JavaScript | [tree-sitter/tree-sitter-javascript](https://github.com/tree-sitter/tree-sitter-javascript) | MIT | 2026-09-17 | 0.25.0 (2025-09-01) | Yes | |
| Bash | [tree-sitter/tree-sitter-bash](https://github.com/tree-sitter/tree-sitter-bash) | MIT | 2026-09-13 | 0.25.1 (2025-12-02) | Yes | Pack builds from a fork, `xberg-io/tree-sitter-bash`. Zsh is a separate grammar: in the pack (ABI 15) and on PyPI as `tree-sitter-zsh` 0.63.4 (2026-05-19) |
| PowerShell | [airbus-cert/tree-sitter-powershell](https://github.com/airbus-cert/tree-sitter-powershell) | MIT | 2026-10-28 | 0.26.4 (2026-05-04) | Yes | Third-party, active |
| Windows batch | [wharflab/tree-sitter-batch](https://github.com/wharflab/tree-sitter-batch) | MIT | 2026-11-04 | 0.11.1 (2026-04-21) | Yes, but from a different repository | The pack uses [davidevofficial/tree-sitter-batch](https://github.com/davidevofficial/tree-sitter-batch) (MIT, last push 2025-02-21, 2 stars). The PyPI wheel is the active wharflab grammar. Node types will differ between the two |
| Tcl | [tree-sitter-grammars/tree-sitter-tcl](https://github.com/tree-sitter-grammars/tree-sitter-tcl) | MIT | 2026-09-13 | none on PyPI | Yes | OpenSees input scripts are Tcl. Pack-only for Python |
| HLSL | [tree-sitter-grammars/tree-sitter-hlsl](https://github.com/tree-sitter-grammars/tree-sitter-hlsl) | MIT | 2026-09-13 | 0.2.0 (2025-03-23) | Yes | Parses the body of ShaderLab `HLSLPROGRAM`/`CGPROGRAM` blocks once extracted |
| GLSL | [tree-sitter-grammars/tree-sitter-glsl](https://github.com/tree-sitter-grammars/tree-sitter-glsl) | MIT | 2026-09-13 | 0.2.0 (2025-03-16) | Yes | |
| ShaderLab (Unity `.shader`) | [msagca/tree-sitter-shaderlab](https://github.com/msagca/tree-sitter-shaderlab) (3 commits, last push 2026-10-01); [ownself/tree-sitter-shaderlab](https://github.com/ownself/tree-sitter-shaderlab) (8 commits, 2026-05-31); [alexmalyutindev/tree-sitter-shaderlab](https://github.com/alexmalyutindev/tree-sitter-shaderlab) (1 commit, 2026-03-09) | **No LICENSE file in any of the three.** `msagca`: no license declared anywhere. `ownself`: `MIT` declared in `package.json`, `Cargo.toml` and `tree-sitter.json`. `alexmalyutindev`: `MIT` declared in `package.json` and `tree-sitter.json` | see left | none | **No** | No grammar is usable as it stands. The most complete one (msagca) has no license and cannot be redistributed; the two MIT-declared ones have no LICENSE file, no Python binding or wheel, and no evidence of coverage on real Unity shaders. The msagca README claims all 361 shader files from Unity 6000.6 and its URP, HDRP, Core and UGUI packages parse without errors, and it uses an external scanner to capture program blocks as raw `code` nodes for HLSL injection |
| YAML | [tree-sitter-grammars/tree-sitter-yaml](https://github.com/tree-sitter-grammars/tree-sitter-yaml) | MIT | 2026-05-22 | 0.7.2 (2025-10-07) | Yes | Targets YAML 1.2. See the Unity note below |
| JSON | [tree-sitter/tree-sitter-json](https://github.com/tree-sitter/tree-sitter-json) | MIT | 2026-09-13 | 0.24.8 (2024-11-11) | Yes | |
| XML | [tree-sitter-grammars/tree-sitter-xml](https://github.com/tree-sitter-grammars/tree-sitter-xml) | MIT | 2026-09-13 | 0.7.0 (2024-11-13) | Yes | Gives element structure only; semantics of QGIS project or `.csproj` files need format-specific handling |
| TOML | [tree-sitter-grammars/tree-sitter-toml](https://github.com/tree-sitter-grammars/tree-sitter-toml) | MIT | 2025-07-10 | 0.7.0 (2024-12-03) | Yes | Quiet repository, stable format |
| SQL | [DerekStride/tree-sitter-sql](https://github.com/DerekStride/tree-sitter-sql) | MIT | 2026-10-30 | 0.3.11 (2025-10-01) | Yes, but from a different repository | The pack uses [Goldziher/tree-sitter-sql](https://github.com/Goldziher/tree-sitter-sql) (MIT, last push 2026-10-16). Coverage of SQLite, SpatiaLite and GeoPackage DDL is `[unverified]` |
| GDScript | [PrestonKnopp/tree-sitter-gdscript](https://github.com/PrestonKnopp/tree-sitter-gdscript) | MIT | 2026-10-21 | 6.1.0 (2026-09-04) | Yes | |
| Godot resource files (`.tscn`, `.tres`, `project.godot`) | [PrestonKnopp/tree-sitter-godot-resource](https://github.com/PrestonKnopp/tree-sitter-godot-resource) | MIT | 2025-09-27 | none on PyPI | Yes | Pack-only for Python. Godot shaders: the pack has `gdshader` from [airblast-dev/tree-sitter-gdshader](https://github.com/airblast-dev/tree-sitter-gdshader) |
| Common Lisp | [tree-sitter-grammars/tree-sitter-commonlisp](https://github.com/tree-sitter-grammars/tree-sitter-commonlisp) | MIT | 2026-09-13 | 0.4.1 (2025-03-16) | Yes | The pack also has Emacs Lisp, Scheme, Racket and Fennel |
| AutoLISP | [shioshosho/tree-sitter-autolisp](https://github.com/shioshosho/tree-sitter-autolisp) (5 commits, last push 2026-02-17) | No LICENSE file; `MIT` declared in `package.json` and `tree-sitter.json` | see left | none | **No** | No packaged grammar. Fallback: run the Common Lisp or Scheme grammar on `.lsp` files to recover s-expression structure; fidelity on AutoLISP specifics is `[unverified]` |
| Fortran | [stadelmanma/tree-sitter-fortran](https://github.com/stadelmanma/tree-sitter-fortran) | MIT | 2026-10-27 | 0.6.0 (2026-04-24) | Yes (ABI 15) | |
| MATLAB | [acristoffers/tree-sitter-matlab](https://github.com/acristoffers/tree-sitter-matlab) | MIT | 2026-09-02 | 1.3.1 (2026-08-26) | Yes | |
| Julia | [tree-sitter/tree-sitter-julia](https://github.com/tree-sitter/tree-sitter-julia) | MIT | 2025-11-08 | 0.23.1 (2024-11-11) | Yes | Least recently pushed of the official grammars |
| Lua | [tree-sitter-grammars/tree-sitter-lua](https://github.com/tree-sitter-grammars/tree-sitter-lua) | MIT | 2026-06-19 | 0.5.0 (2026-02-26) | Yes | The pack lists `MunifTanjim/tree-sitter-lua` as its source |
| Markdown | [tree-sitter-grammars/tree-sitter-markdown](https://github.com/tree-sitter-grammars/tree-sitter-markdown) | MIT | 2026-10-24 | 0.5.4 (2026-10-24) | Yes (`markdown` and `markdown_inline`) | Two grammars: block structure and inline content |

**Does a stock YAML grammar parse Unity's multi-document streams with tagged document headers?** `[unverified]`. Established facts:

- Unity's manual (Unity 6.6) says the scene format "uses a custom subset of the YAML data serialization language". Each object is its own document introduced by `--- !u!{classID} &{fileID}`, and objects reference each other as `{fileID: 6}` ([Unity manual](https://docs.unity.com/en-us/engine/current/manual/working-with-scenes/text-scene-format/format-description)).
- Values can be IEEE 754 hex floats (`0x3F800000`) and compact hex arrays with a trailing type character (`0100000002000000i`). When a hex float is present only the hex is parsed on load (same page). A chunker that preserves numeric fidelity must decode these, not treat them as strings.
- Headers can carry a trailing `stripped` keyword (`--- !u!4 &41387171 stripped`). A Unity forum thread reports that standard YAML parsers reject it; the workarounds posted there are a regex that removes ` stripped`, a patched libyaml and a Unity-aware YAML parser (splitting on the header comes from the prior art in the next bullet but one, not from this thread) ([Unity forum, thread started 2015, replies to 2023](https://discussions.unity.com/t/scene-files-invalid-yaml/597942)). The manual page does not mention `stripped`.
- `tree-sitter-yaml` targets YAML 1.2 ([README](https://github.com/tree-sitter-grammars/tree-sitter-yaml)), and its issue tracker returns no results for "unity" ([search](https://github.com/tree-sitter-grammars/tree-sitter-yaml/issues?q=unity)). Tree-sitter parsers are error-tolerant, so the likely outcome is a tree with ERROR nodes at `stripped` headers and not a hard failure `[unverified]`.
- Prior art splits first. One JavaScript prefab parser uses the header pattern `/--- !u!(\d+) &(-?\d+)( stripped)?/` and parses each section separately ([unity-find-fault PrefabParser](https://app.unpkg.com/unity-find-fault@1.0.28/files/dist/unity/PrefabParser.js)). UnityAssetDB uses `serde_yaml` for Unity YAML and Tree-sitter only for C# ([UnityAssetDB](https://github.com/song-chaoyang/UnityAssetDB)). The Python `unityparser` package is at 4.0.0, last released 2024-04-12, MIT ([PyPI](https://pypi.org/project/unityparser/)).
- Ten-minute check for the SDD author: `pip install tree-sitter tree-sitter-yaml`, parse one `.unity` scene and one `.prefab` that contains a `stripped` header, and count `ERROR` and `MISSING` nodes.

**Formats that are not Tree-sitter targets.** GeoPackage "is the SQLite container" ([geopackage.org](https://www.geopackage.org/)); read its schema with `sqlite3`. IFC's common `.ifc` encoding is a STEP physical file `[unverified here; the engineering-formats brief owns this]`. No `tree-sitter-step` package exists on PyPI, and none of STEP, EXPRESS, DXF, WKT or FME appears in the [Tree-sitter wiki parser list](https://github.com/tree-sitter/tree-sitter/wiki/List-of-parsers) or in [nvim-treesitter's supported languages](https://github.com/nvim-treesitter/nvim-treesitter/blob/main/SUPPORTED_LANGUAGES.md). A `tree-sitter-gcode` wheel exists (0.1.1, 2025-06-15, MIT, [PyPI](https://pypi.org/project/tree-sitter-gcode/)).

### 3. Prior art in chunking code for retrieval

| Tool | Boundaries | Size unit and default | Overlap | Metadata carried | Reported gains | Status and license |
| --- | --- | --- | --- | --- | --- | --- |
| cAST / `astchunk` | Recursive split-then-merge over the AST: whole file if it fits, else greedily merge adjacent sibling nodes and recurse into any node over the limit | Non-whitespace characters, max 2000 | None by design (chunks concatenate back to the file); `astchunk` adds an optional `chunk_overlap` in AST nodes | Paper: none. `astchunk`: optional `metadata_template`, `repo_level_metadata`, `chunk_expansion` (metadata headers) | Versus fixed-size line chunks: RepoEval Precision +1.2 to +3.3 and Recall@5 +1.8 to +4.3; SWE-bench Lite Precision +0.5 to +1.4, Recall +0.7 to +1.1, Pass@1 +2.67; CrossCodeEval up to +4.3 | Preprint v2 2025-10-02, no venue listed ([arXiv](https://arxiv.org/abs/2506.15655), [HTML](https://arxiv.org/html/2506.15655)). `astchunk` 0.1.0 (2025-06-19), MIT, 4 commits, Python/Java/C#/TypeScript only ([repo](https://github.com/yilinjz/astchunk)) |
| aider repo map | Not a chunker. Runs `tags.scm` queries; captures named `name.definition.*` become definitions and `name.reference.*` become references; Pygments backfills references when a grammar yields none | Map budget in tokens, default 1024 (x8 when no files are in the chat) | n/a | Per tag: file, line, name, kind. Output shows files with the signature lines of the top-ranked symbols | None published | PageRank over a file graph with identifier-based edge weights; tags cached by mtime ([repomap.py](https://raw.githubusercontent.com/Aider-AI/aider/main/aider/repomap.py), [docs](https://aider.chat/docs/repomap.html)). Grammars via `grep-ast` 0.9.0, which depends on an unpinned `tree-sitter-language-pack` ([PyPI](https://pypi.org/project/grep-ast/)) |
| LlamaIndex `CodeSplitter` | Greedy walk of AST children; recurse into a child over the limit; hard-split an oversized leaf | `max_chars` 1500 or, with `count_mode="token"`, `max_tokens` 512 | `chunk_lines_overlap=15` is declared but unused in the splitting code | None from the splitter itself | None | `llama-index-core` 0.14.25 (2026-09-21), MIT. Raises if the first root child is an ERROR node. Requires `tree_sitter_language_pack` ([source](https://raw.githubusercontent.com/run-llama/llama_index/main/llama-index-core/llama_index/core/node_parser/text/code.py)) |
| LangChain language splitters | Not AST. `RecursiveCharacterTextSplitter.from_language` uses a separator list per language (Python: `\nclass `, `\ndef `, ...) | Characters, caller-set | Caller-set `chunk_overlap` | None (`metadata={}`) | None | `langchain-text-splitters` 1.1.3 (2026-10-02), MIT ([docs](https://docs.langchain.com/oss/python/integrations/splitters/code_splitter)) |
| Chonkie `CodeChunker` | AST-based | `chunk_size` 2048 in units of the configured tokenizer (default `character`) | None documented | `text`, `start_index`, `end_index`, `token_count`; AST nodes are not kept | None | `chonkie` 1.7.0 (2026-07-07), MIT; grammars from `tree-sitter-language-pack>=1.8.0`; `language="auto"` uses Magika ([docs](https://docs.chonkie.ai/oss/chunkers/code-chunker)) |
| `code-splitter` | Merge sibling AST nodes into the largest chunk under the limit | Pluggable sizer: characters, words, Hugging Face `tokenizers`, `tiktoken-rs` | None documented | Not documented | None | Rust crate with Python bindings, 0.1.5 (2024-09-23), MIT ([repo](https://github.com/wangxj03/code-splitter)). No release in two years |
| Continue chunker | Yield a class or function whole if it fits; else yield a collapsed form (signature plus `{ ... }` bodies) and recurse so each child also appears in full | Tokens (`maxChunkSize`) | Structural: the collapsed parent and the full child both contain the child's signature | `content`, `startLine`, `endLine`; a method chunk is prefixed with its class header | None | Source: [code.ts](https://raw.githubusercontent.com/continuedev/continue/main/core/indexing/chunk/code.ts). The `@Codebase` provider that used it is deprecated ([docs](https://docs.continue.dev/reference/deprecated-codebase)) |
| Language pack `process()` | Top-level declarations as atomic units with their leading comments and decorators; pack units up to the limit; split an oversized unit at method or statement-block boundaries; imports grouped into one chunk | Bytes (`chunk_max_size`) | None documented | `language`, `chunk_index`, `total_chunks`, `node_types`, `context_path`, `symbols_defined`, `comments`, `docstrings`, `has_error_nodes`, byte and line spans | None | MIT ([chunking guide](https://docs.tree-sitter-language-pack.xberg.io/guides/chunking/)) |
| Sourcegraph SCIP | Not a chunker. A protocol for precise definitions and references produced by per-language indexers | n/a | n/a | Globally unique symbol strings, occurrences, relationships | n/a | Apache-2.0, now under the `scip-code` organization. Indexers exist for Java/Scala/Kotlin, TypeScript/JavaScript, Rust, C/C++, Ruby, Python, C#/VB, Dart, PHP ([repo](https://github.com/sourcegraph/scip)). None for ShaderLab, GDScript, Tcl or the data formats |
| GitHub stack-graphs | Not a chunker. Name resolution built on Tree-sitter | n/a | n/a | Definition and reference graph | n/a | **Archived 2025-09-09**; "no longer supported or updated by GitHub" ([repo](https://github.com/github/stack-graphs)). Do not build on it |
| universal-ctags | Not a chunker. Regex and hand-written parsers emit tags | n/a | n/a | JSON fields include `name`, `path`, `pattern`, `language`, `kind`, `scope`, `scopeKind`, optional `end` ([docs](https://docs.ctags.io/en/latest/man/ctags-json-output.5.html)) | n/a | GPL-2.0 (GitHub license metadata for `universal-ctags/ctags`): call it as a separate executable only, never bundle or link it. A fallback symbol source for languages with weak tags queries |
| ast-grep | Not a chunker. Structural search and rewrite on Tree-sitter | n/a | n/a | Matched nodes | n/a | `ast-grep-py` 0.51.1 (2026-11-02), MIT ([Python API](https://ast-grep.github.io/guide/api-usage/py-api.html)). Custom-language support from Python is `[unverified]`. Better suited to the standards-check hook than to chunking |

Points for the SDD:

- **Typical chunk sizes** cluster at 1500 to 2000 characters or about 512 tokens (LlamaIndex, cAST). Chonkie's 2048 default is larger and is in tokenizer units.
- **Overlap is not used by AST chunkers.** cAST, the language pack and Chonkie produce disjoint chunks. Context is supplied by headers, not by overlapping text.
- **The only quantified evidence for AST chunking is cAST**, and its gains are single-digit points against a line-based baseline, measured on Python-heavy benchmarks with general-purpose embedding models. Nothing in the literature found measures chunking on shader, scene or GIS project files.
- **Evidence for prepending context to chunks** comes from a different technique: Anthropic's contextual retrieval reports the top-20 retrieval failure rate falling from 5.7% to 3.7% with contextual embeddings, to 2.9% with contextual BM25 added, and to 1.9% with reranking, across domains that included codebases; the prepended context is "usually 50-100 tokens" and is generated by an LLM per chunk ([Anthropic, 2024](https://www.anthropic.com/news/contextual-retrieval)). A deterministic header built from the AST (path, symbol path, signature) is the zero-inference-cost analogue; its gain on these corpora is unmeasured.

### 4. Design guidance for an engineering-aware chunker

Everything in this subsection is a `PROPOSED` design input drawn from the prior art above, not a settled design.

**Chunk schema fields worth having**

| Field | Purpose | Prior art |
| --- | --- | --- |
| `chunk_id` | Stable identity for incremental re-index, audit trail and eval ground truth | See "Deterministic ids" below |
| `content_hash` | Detects whether the text changed and the embedding must be recomputed | aider's mtime-validated cache |
| `repo`, `rel_path`, `language`, `format` | Routing and filtering | all |
| `start_byte`, `end_byte`, `start_line`, `end_line` | Citation back to source; the language pack uses zero-indexed lines | language pack, Continue |
| `kind` | `function`, `class`, `method`, `module_header`, `shader_pass`, `unity_object`, `table_schema`, ... | tags `kind`, ctags `kind` |
| `symbol_path` | Enclosing scopes, for example `module.Class.method` or `Shader "X"/SubShader[0]/Pass "Forward"` | language pack `context_path`, ctags `scope` |
| `signature` | Declaration line(s) without the body | aider map, Continue collapsed form |
| `docstring`, `leading_comments` | Natural-language handle for retrieval | language pack |
| `imports` | File-level dependencies | language pack `ProcessConfig(imports=True)`; a result-level list, not one of the documented chunk metadata fields |
| `symbols_defined`, `symbols_referenced` | Cross-file linking by name | aider tags (`def` and `ref`) |
| `header_text` | Deterministic prefix embedded with the chunk: path, symbol path, signature | Continue class header; contextual retrieval |
| `part_index`, `part_count` | Marks pieces of one oversized symbol | language pack `chunk_index`, `total_chunks` |
| `numeric_literals` | List of `{text, value, line, name, unit}`; `text` is the literal exactly as written | none found; this is the engineering-specific addition |
| `units`, `crs` | Units and coordinate reference systems named in the chunk | none found |
| `is_generated`, `has_error_nodes`, `parse_fallback` | Quality flags for retrieval and evals | language pack `has_error_nodes` |
| `token_counts` | Map of tokenizer id to count | Chonkie `token_count` |
| `chunker_version`, `grammar_rev` | Invalidation when the chunker or a grammar changes | none found |

**Oversized functions.** Three documented strategies: recurse into child nodes and merge siblings (cAST); split at statement-block boundaries (language pack); emit a collapsed parent plus full children (Continue). Whichever is chosen, each part should repeat the header (path, symbol path, signature) and carry `part_index` and `part_count`, because a part without its signature loses the parameter names and units that give the numbers meaning. An oversized leaf (a large array literal or lookup table) has no children to recurse into: LlamaIndex hard-splits it character by character. For engineering code a lookup table is data; split it by lines, flag it, and keep the declaration line in every part.

**Generated and vendored files.** None of the surveyed chunkers detect generated files. Candidate signals, all `[unverified]` as a complete list: a header marker such as `<auto-generated>` or `DO NOT EDIT`; filename patterns such as `*.Designer.cs`, `*.g.cs`, `*.min.js`; a `linguist-generated` attribute in `.gitattributes`; lock files; very long average line length; Unity `Library/` and `.meta` files. Default action: emit one summary chunk (path, size, what generated it if known), set `is_generated`, and skip body chunks. Unity scenes and prefabs are machine-written but are primary content for the M&S domain, so they must not be caught by this rule.

**Numeric constants and units in metadata.** Take literals from the AST's number nodes and keep the exact source text; never round-trip through a float for storage, because the eval harness treats numerical drift as failure. Attach a name from the nearest assignment target, parameter or keyword argument, and a unit hint from identifier suffixes, adjacent comments or docstrings. Format-specific sources: Unity hex floats and compact arrays (decode and keep both forms), ShaderLab `Properties` ranges, EPSG codes and unit names in GIS code. The unit vocabulary belongs to the standards-numerics brief; the chunker only needs a slot for it.

**Cross-file references.** The inexpensive route is name-based: run each grammar's tags query for definitions and references, as aider does, and store names per chunk; let the retrieval layer (SDD-07) build the graph. Format-specific references need their own extraction: Unity `{fileID, guid}` pairs resolve through `.meta` files; ShaderLab `UsePass`, `Fallback` and `#include` name other shaders and files. SCIP gives precise references but needs a per-language indexer and build setup, covers none of the engineering formats, and does not fit the 30 h budget. stack-graphs is archived.

**Deterministic chunk ids for incremental re-indexing.** Three bases, with different churn:

| Basis | Stable across | Changes when |
| --- | --- | --- |
| Position: `hash(path, start_byte, end_byte)` | Nothing above the chunk changing | Any edit earlier in the file shifts every later id |
| Content: `hash(text)` | File moves and renames | Any edit to the chunk; identical chunks in two files collide unless the path is mixed in |
| Identity: `hash(repo, rel_path, kind, symbol_path, ordinal, part_index)` | Edits to the body and to code elsewhere in the file | Rename or move of the symbol or file |

An identity-based `chunk_id` plus a separate `content_hash` gives stable references (for audit records and eval ground truth) and an exact re-embed trigger. `ordinal` disambiguates overloads and repeated anonymous blocks. Include `chunker_version` in the cache key, not in the id, so a chunker upgrade invalidates embeddings without breaking stored references.

**Counting tokens for arbitrary local models.**

- The limit that binds chunk size is the embedding model's maximum sequence length, not the generator's context window (the retrieval-stack brief owns the model choice).
- Exact, offline: Hugging Face `tokenizers` (0.23.3, 2026-10-09, [PyPI](https://pypi.org/project/tokenizers/)) loading the model's `tokenizer.json`. `tiktoken` (0.14.0, MIT, [PyPI](https://pypi.org/project/tiktoken/)) only covers OpenAI encodings and is the wrong count for local models.
- Exact, via the serving engine: llama.cpp's server exposes `POST /tokenize` with `content`, `add_special`, `parse_special`, `with_pieces` ([llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)); vLLM exposes `/tokenize` and `/detokenize` as a wrapper over the Hugging Face tokenizer ([vLLM docs, v0.8.5 snapshot](https://docs.vllm.ai/en/v0.8.5/_sources/serving/openai_compatible_server.md)); the route was not confirmed against the current vLLM release `[unverified]`. Whether Herd's API forwards these routes is unknown to this brief; it is a question for SDD-00.
- Approximate: aider counts short text exactly and estimates long text by tokenizing about 100 sampled lines and scaling ([repomap.py](https://raw.githubusercontent.com/Aider-AI/aider/main/aider/repomap.py)). cAST avoids the question by sizing in non-whitespace characters.
- Design consequence: size chunks in a tokenizer-independent unit with headroom (characters, as cAST does), and record exact token counts per tokenizer as metadata when a tokenizer is configured. That keeps chunk boundaries, and therefore chunk ids, independent of which model is deployed.

### 5. The open-source contribution

**Which target formats lack a usable Tree-sitter grammar**

| Format | Grammar status | Grammar-shaped? |
| --- | --- | --- |
| ShaderLab | Three hobby repositories, none with a LICENSE file (two declare MIT in manifests only), none published, none in a registry (section 2) | Yes. Small declarative outer language with embedded HLSL blocks |
| AutoLISP | One hobby repository, no LICENSE file (MIT declared in manifests only), 5 commits | Yes. S-expression language |
| Unity YAML | No grammar; stock YAML grammar behavior on `stripped` headers `[unverified]` | Partly. A thin grammar for the document headers is possible, but a regex splitter does the same job and `tree-sitter-yaml` would not accept non-standard syntax `[unverified]` |
| IFC (STEP physical file) | No `tree-sitter-step` on PyPI; not in the wiki list or nvim-treesitter | Yes in principle, but a library reader is the practical route (engineering-formats brief) |
| GeoPackage | Not applicable: binary SQLite container | No |
| FME workspace | Not in any registry; format details belong to the engineering-formats brief | `[unverified]` |

**What publishing a new grammar involves** ([getting started](https://tree-sitter.github.io/tree-sitter/creating-parsers/1-getting-started.html), [`init` reference](https://tree-sitter.github.io/tree-sitter/cli/init.html)):

1. Prerequisites: a JavaScript runtime (Node.js) and a C compiler; the CLI from `cargo install tree-sitter-cli --locked`, the npm package or a release binary. Current CLI: v0.27.1.
2. Name the repository `tree-sitter-<language>`. `tree-sitter init` creates `tree-sitter.json` (grammar `scope`, `file-types`, `injection-regex`, query paths; metadata `version`, `authors`, `license`, `links`), `package.json`, `grammar.js`, and bindings. C, Go, Node, Python and Rust bindings default on. The Python binding files are `pyproject.toml`, `setup.py`, `binding.c`, `__init__.py`, `py.typed` and a test.
3. Write `grammar.js`; run `tree-sitter generate`; add corpus tests under `test/corpus`; run `tree-sitter test` and `tree-sitter parse` over real files. An external scanner, if needed, must be C (the wiki list and nvim-treesitter both require this).
4. Write queries: `highlights.scm`, `injections.scm` (ShaderLab to HLSL), and `tags.scm` if symbol extraction should work in aider-style tools.
5. Publish: a tagged release, and optionally a PyPI wheel so `pip install tree-sitter-shaderlab` works.
6. Get listed. The options differ sharply in bar:

| Registry | Requirements | Feasible in 16 h? |
| --- | --- | --- |
| `tree-sitter-language-pack` | Permissive license (MIT, Apache-2.0, BSD, ISC, Unlicense); public Git repository; valid `parser.c` from `tree-sitter generate`; compiles on Linux, macOS and Windows; entry in `sources/language_definitions.json` pinned to a commit; a fixture; `mise run build`, `test`, `lint` pass; PR titled `feat: add <language> parser`. No CLA or DCO mentioned. The page does not say whether a LICENSE file is required or a manifest declaration is enough `[unverified]` ([contributing](https://docs.tree-sitter-language-pack.xberg.io/contributing/)) | Yes |
| Tree-sitter wiki parser list | ABI >= 13, external scanner in C; ask on Discord or Matrix or open a discussion ([wiki](https://github.com/tree-sitter/tree-sitter/wiki/List-of-parsers)) | Yes, but it is a wiki entry, not a PR |
| nvim-treesitter | Filetype detected by Neovim nightly; "feature complete, tested by users, and actively maintained"; hosted on GitHub; CI with upstream workflows; reference queries; latest ABI ([CONTRIBUTING](https://github.com/nvim-treesitter/nvim-treesitter/blob/main/CONTRIBUTING.md)). The msagca README notes Neovim maps `.shader` to `gdshader` by default | No |
| `tree-sitter-grammars` organization | "Not currently accepting new third-party grammar contributions" ([org page](https://github.com/tree-sitter-grammars)) | No |

Evidence that the language pack merges external additions: `feat: add AL (Business Central) language support` merged 2026-03-24, Gherkin merged 2026-05-28, a multi-language declarations PR merged 2026-09-11, all by external contributors; the repository had 2 open issues and was pushed on 2026-11-05 ([closed PR search](https://github.com/xberg-io/tree-sitter-language-pack/pulls?q=is%3Apr+is%3Aclosed+add+parser)). Open-to-merge latency from the GitHub API for four external add-language PRs: AL (#83) opened and merged 2026-03-24; batch, diff and pkl (#74) 2026-03-13 to 03-14; gren (#93) 2026-04-11 to 04-14; Gherkin (#132) 2026-05-25 to 05-28. That is zero to three days on a sample of four, not a commitment. No issue or PR in the pack repository mentions ShaderLab.

**The alternative: fix or extend an existing grammar.** Realistic small contributions found:

- Ask the author of `msagca/tree-sitter-shaderlab` to add a license, then contribute a `tags.scm`, Python bindings or corpus cases found while running it over the M&S corpus. Depends on a single unknown maintainer responding. `ownself/tree-sitter-shaderlab` is a second upstream to ask: it already declares MIT in its manifests, so the request there is only for a LICENSE file, but it has 8 commits, Node and Rust bindings only, and no stated coverage of Unity's shipped shaders.
- Propose that the language pack switch its Windows batch source from the repository last pushed 2025-02-21 to the active `wharflab/tree-sitter-batch`, with a fixture written for the PR as evidence. The pack gained batch support through an external PR (#74, opened 2026-03-13); `wharflab/tree-sitter-batch` was created on 2026-03-10 and is the batch grammar on the Tree-sitter wiki parser list. Whether the pack maintainers would accept the swap is `[unverified]`.
- Report and fix parse failures that the chunker's corpus runs surface in HLSL, PowerShell, Tcl or Godot-resource grammars. Supply is unknown until Gate 2 runs exist.

**Contribution routes into the agent and serving projects**

| Project | Where | License | Agreement | Process facts | Latency and starter supply |
| --- | --- | --- | --- | --- | --- |
| vLLM | [vllm-project/vllm](https://github.com/vllm-project/vllm) | Apache-2.0 | DCO: every commit needs `Signed-off-by` (`git commit -s`) | PR title needs bracketed tags such as `[Bugfix]`, `[Doc]`; AI-assisted code must be disclosed in the PR description and attributed with a commit trailer; pure agent PRs not allowed; changes over 500 LOC need an RFC issue; contributors without write access are capped at 6 open PRs ([contributing](https://docs.vllm.ai/en/latest/contributing/)) | Stated expectation: reviewer status updates every 2 to 3 days; ping after 7 days without review. 16 open `good first issue` items, newest dated 2026-03-28; about 2.8k open issues and about 7.1k open PRs, per the GitHub search API ([label search](https://github.com/vllm-project/vllm/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)) |
| goose | Now [aaif-goose/goose](https://github.com/aaif-goose/goose) (Agentic AI Foundation at the Linux Foundation) | Apache-2.0 | No DCO or CLA mentioned in CONTRIBUTING | Issue first: implementation must not start until the issue reaches "Ready"; PRs that do not implement a Ready issue are closed; PR titles follow Conventional Commits; an AI reviewer's comments must each be addressed ([CONTRIBUTING](https://raw.githubusercontent.com/aaif-goose/goose/main/CONTRIBUTING.md)) | No timeframe given for reaching Ready. 396 open issues, 168 open PRs. goose's docs point to an extensions directory; how an extension gets listed in it was not found `[unverified]` |
| aider | [Aider-AI/aider](https://github.com/Aider-AI/aider) | Apache-2.0 | Individual CLA completed during the PR | Small PRs may go direct; discuss large changes in an issue first ([CONTRIBUTING](https://github.com/Aider-AI/aider/blob/main/CONTRIBUTING.md)) | Latest commit on `main`: 2026-05-22. 535 open PRs against 737 closed ([pulls](https://github.com/Aider-AI/aider/pulls), [commits](https://github.com/Aider-AI/aider/commits/main)). The last external merges include a tags-query PR ("add bash tree-sitter tags", merged 2026-05-16) |
| Continue | [continuedev/continue](https://github.com/continuedev/continue) | Apache-2.0 | CLA accepted by a PR comment (CLA-Assistant) | Open or comment on an issue before writing code; `good-first-issue` label; maintainer assigned as reviewer ([CONTRIBUTING](https://github.com/continuedev/continue/blob/main/CONTRIBUTING.md)) | Latency not stated. The chunking and indexing code sits behind the deprecated `@Codebase` provider |
| OpenHands | [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | MIT | Not found | No `CONTRIBUTING.md` at the repository root (404); `AGENTS.md` says backend behavior belongs in `OpenHands/software-agent-sdk` and the PR description's `HUMAN:` section must be written by a human | 608 open issues, 534 open PRs. Starter-issue supply and review latency `[unverified]` |

**Candidates, with risks**

| # | Candidate | What "in review" looks like | Estimated effort | Risks |
| --- | --- | --- | --- | --- |
| A | ShaderLab grammar into `tree-sitter-language-pack` | An open PR `feat: add shaderlab parser` pointing at a permissively licensed grammar repository | Reuse route (existing author adds a license): about 6 to 8 h for bindings, tags query, fixture and the pack PR. Own-grammar route: about 12 to 16 h for grammar, external scanner for program blocks, corpus tests and the pack PR (estimates) | Reuse route depends on an unknown maintainer responding: `msagca` (most complete, no license at all) or `ownself` (MIT in manifests, no LICENSE file, coverage unproven). Own-grammar route duplicates three existing efforts and consumes the whole budget. The pack's toolchain (`mise`, `alef`, cross-platform compile) is unfamiliar. Whether a Tree-sitter grammar is an acceptable contribution target is an open question |
| B | vLLM documentation or bug-fix PR from the P3-04 work | An open PR with a reviewer assigned, DCO signed, AI assistance disclosed | 4 to 10 h if the fix is found during P3-04 (estimate) | Cannot be planned in advance: depends on hitting a real defect or documentation gap. High PR volume. Most tests need a GPU. vLLM is a widely used serving engine, so the contribution's relevance is not in doubt |
| C | Language-pack batch-grammar swap or grammar bug fixes surfaced by the chunker's corpus runs | A small open PR with a reproducing fixture | 3 to 6 h each (estimate) | Small; may read as minor on a portfolio. Supply unknown until corpus runs exist |

Not recommended: a goose extension (not a contribution to goose; the issue-to-Ready gate has no stated duration), aider (inactive `main`), Continue indexing (deprecated feature), a new AutoLISP grammar (the AEC adapter does not otherwise depend on it).

**When work must start.** P5-06 has 16 h on 2027-03-24 to 03-27 and depends on P2-04 (the workbook); E-14 already records that this is the last week (planning notes).

| When | Action | Hours (estimate) |
| --- | --- | --- |
| During P2-04, by Gate 2 (2026-12-31) | Open an issue on `msagca/tree-sitter-shaderlab` asking for a license, and one on `ownself/tree-sitter-shaderlab` asking for a LICENSE file that matches its MIT manifest entry; note every grammar parse failure the corpus runs expose | 0.5 to 1, inside P2-04 |
| During P3-04 (vLLM engine) | Log every vLLM defect or documentation gap hit under WSL2 and on the rented node as a backup candidate | 0, a note-taking habit |
| By 2027-02-01 | Decide route: reuse (license granted) or own grammar or backup B | decision only |
| Week of 2027-03-01 | Start the 16 h | 16 |
| No later than the week of 2027-03-08 | PR open | |
| 2027-03-15 onward | Respond to review; vLLM's guide allows a ping after 7 days | 1 to 2 |

Opening the PR in the week of 2027-03-08 instead of 2027-03-24 is a schedule change inside Phase 5 and is a `PROPOSED` item for `DECISIONS.md`.

## Options and trade-offs

### A. Where grammars come from

| Option | Solo developer on a fixed budget | On-prem enterprise buyer |
| --- | --- | --- |
| 1. Per-language PyPI wheels, pinned | One `pip install` line per language; standard py-tree-sitter API; no Tcl or Godot-resource wheel | Everything arrives through the Python package index mirror the firm already controls; no runtime downloads |
| 2. `tree-sitter-language-pack` 1.x with a prefetch step | One dependency, 26 of the 28 languages checked, bundled tags queries; `get_language` and `get_parser` return py-tree-sitter objects, the rest of the API is pack-specific; a release cadence of several versions a month | Needs a documented prefetch or a baked cache; first-use download from GitHub must be blocked or pre-satisfied; cache directory ownership rules apply |
| 3. Hybrid: wheels for the main languages, pack only for languages without a wheel | Two code paths behind one `get_language(name)` function | Same as 1 for most languages; the pack path needs the prefetch step |
| 4. Vendor grammar sources and compile them | Full control and the only route for an unpublished ShaderLab grammar; needs a C toolchain and build scripting | Auditable source, no binary downloads; slowest to maintain |

### B. Chunking algorithm

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| 1. Own cAST-style split-then-merge on py-tree-sitter with a per-language node table | Most control over metadata and ids; about a day to get right; the published algorithm is small | Deterministic, explainable, no extra dependency |
| 2. Language pack `process()` for code, own code for the engineering formats | Fastest to a working chunker; metadata already includes `context_path` and docstrings; sizes in bytes only; behavior can change between pack releases | Chunk boundaries depend on a third-party release; must pin the version |
| 3. `astchunk` | Reference implementation of the measured algorithm; four languages, one release, four commits | Low maintenance signal |
| 4. LlamaIndex `CodeSplitter` | Familiar from tutorials; no metadata; pulls in `llama-index-core` | Large dependency for a small function |

### C. Chunk size unit

| Option | Trade-off |
| --- | --- |
| 1. Non-whitespace characters (cAST) | Model-independent boundaries and ids; needs headroom against the embedding model's token limit |
| 2. Tokens of one configured tokenizer | Exact fit; boundaries and ids change when the model changes |
| 3. Bytes (language pack) | Simple; non-ASCII comments and identifiers skew the count |

### D. Unity YAML

| Option | Trade-off |
| --- | --- |
| 1. Header-regex splitter into one object per document, then a tolerant line or YAML reader per document | Handles `stripped`, class ids and file ids directly; small, testable; matches prior art |
| 2. `tree-sitter-yaml` on the whole file | Reuses the Tree-sitter path; behavior on `stripped` and on multi-megabyte scenes `[unverified]`; class id and file id still need extraction |
| 3. `unityparser` package | Purpose-built; last release 2024-04-12; loads whole files into objects |

### E. ShaderLab in chunker v1 (Gate 2 is 2026-12-31)

| Option | Trade-off |
| --- | --- |
| 1. Hand-written block scanner (Shader, Properties, SubShader, Pass, program blocks) plus `tree-sitter-hlsl` on the program blocks | Fits inside P2-04; no licensing dependency; not reusable by others |
| 2. Write the Tree-sitter grammar now and use it in the chunker | One artifact serves both P2-04 and P5-06; pulls 12 to 16 h (estimate) into a 30 h deliverable |
| 3. Use an existing ShaderLab grammar | `msagca`: blocked until a license is granted. `ownself` or `alexmalyutindev`: MIT declared in manifests only, no Python wheel, so the source would have to be vendored and compiled (option A.4); coverage on real Unity shaders is untested |

### F. Chunk identity

| Option | Trade-off |
| --- | --- |
| 1. Identity-based id plus content hash | Stable references across edits; needs an ordinal rule for duplicates |
| 2. Content hash only | Simplest; every edit creates a new id, which breaks audit and eval references |
| 3. Position-based | Trivial; unstable under any edit above the chunk |

### G. Token counting

| Option | Trade-off |
| --- | --- |
| 1. Local Hugging Face `tokenizers` file per model | Exact and offline; needs the tokenizer file for each model in use |
| 2. Serving engine's `/tokenize` route | Exact for whatever is deployed; needs the server up and the route reachable through Herd |
| 3. Character heuristic with a safety margin | No dependency; inexact |

### H. Open-source contribution target

| Option | Solo developer | Enterprise-buyer signal |
| --- | --- | --- |
| 1. ShaderLab into the language pack (candidate A) | Reuses chunker knowledge; clear acceptance criteria; 6 to 16 h depending on route | Shows format expertise in the M&S niche |
| 2. vLLM fix or documentation (candidate B) | Opportunistic; cannot be scheduled | Strongest name recognition for an on-prem serving practice |
| 3. Small grammar fixes (candidate C) | Cheapest; may be several small PRs | Modest |
| 4. goose or aider extension | High process risk (goose) or inactive upstream (aider) | Weak if the PR sits unreviewed |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| A. Grammar source | Hybrid: pinned per-language wheels on py-tree-sitter 0.26; the language pack, prefetched, only for Tcl and Godot resource files | Keeps the standard API and the on-prem rule; limits exposure to the pack's API and download model. Both paths yield a py-tree-sitter `Language`, so one `Parser` and `QueryCursor` code path serves both (source read at v1.23.1; confirm with a smoke test) |
| B. Algorithm | Own cAST-style split-then-merge with a per-language table of declaration node types | The only measured algorithm; small enough for the budget; full control of metadata and ids |
| C. Size unit | Non-whitespace characters, default cap 2000, with token counts recorded as metadata | Matches the measured configuration; keeps ids independent of the deployed model |
| Overlap | None; a deterministic header (path, symbol path, signature) on every chunk and every part | AST chunkers do not overlap; headers carry the context |
| D. Unity YAML | Header-regex splitter, one chunk per object or per GameObject group | Works regardless of what `tree-sitter-yaml` does with `stripped` |
| E. ShaderLab v1 | Hand-written block scanner plus `tree-sitter-hlsl` | Protects Gate 2; the grammar becomes P5-06 work |
| F. Identity | Identity-based `chunk_id` plus `content_hash`; `chunker_version` in the cache key | Stable references for the audit trail and eval ground truth |
| G. Token counting | A `TokenCounter` interface with a Hugging Face `tokenizers` implementation first and an HTTP `/tokenize` implementation second | Exact, offline, and not tied to one engine |
| Parse errors | Never reject a file for ERROR nodes; set `has_error_nodes` and fall back to line-window chunks for that file | Unreal macros, Unity YAML and dialect SQL will produce errors |
| H. Contribution | Candidate A, reuse route first (ask `msagca` for a license and `ownself` for a LICENSE file); fall back to own grammar on 2027-02-01 if neither answers; keep candidate B as the backup | Clear criteria, reuses chunker work, starts early enough to be in review |

v1 scope that fits 30 h (estimate, for the SDD author to refine): the Tree-sitter path for the corpus languages actually selected at Gate 1, the Unity splitter, the ShaderLab scanner, and thin GeoPackage and IFC readers defined by the engineering-formats brief. Deferred: tags-based reference graph for every language, AutoLISP, generated-file heuristics beyond a marker and path list. Cut first if over: exact token counts (keep characters only), then reference extraction.

## Risks, gotchas and unknowns

- **API churn.** py-tree-sitter broke its query API in 0.23, 0.25 and 0.26; the language pack broke its parser API at 1.0 and ships several releases a month. Pin exact versions and wrap both behind one internal module.
- **Runtime download.** A default `tree-sitter-language-pack` install fetches binaries from GitHub on first use. In an air-gapped install that is a failure at first parse; the documented behavior with no network and no cache was not found.
- **Two different batch grammars and two different SQL grammars** exist under the same language name depending on whether the wheel or the pack is used. Node-type tables written against one will not match the other.
- **ShaderLab licensing.** None of the three existing grammars has a LICENSE file. `msagca` declares no license at all; `ownself` and `alexmalyutindev` declare MIT only in package manifests, which may be a scaffold default and should be confirmed with the author before relying on it `[unverified]`. Reading them for ideas and then publishing a similar grammar raises a provenance question; the clean routes are a license grant or an independent implementation from Unity's ShaderLab reference.
- **Unity scene size.** Scene files can be very large `[unverified size range]`; whole-file parsing and per-object chunking both need a size guard.
- **Encodings.** Tree-sitter needs UTF-8 or UTF-16 input; legacy Windows engineering scripts may be neither.
- **The cAST numbers may not transfer.** They come from Python-centric benchmarks; no evidence was found for shader, scene or GIS project files. The Repo Q&A evals are the only way to know.
- **Contribution target.** Whether a Tree-sitter grammar or a goose extension is the right contribution target is D-PLAN.17.
- **Review latency is outside Chad's control.** Only vLLM states an expectation (ping after 7 days). The language pack's latency is unmeasured.
- **Could not determine:** py-tree-sitter parse throughput; whether pack `get_language()` objects work with py-tree-sitter's `Parser` and `QueryCursor` at run time (the source says yes; nothing was executed); `tree-sitter-yaml` behavior on Unity files; goose's extension-listing process; OpenHands' contribution rules for its SDK repository; GitHub-wide search for STEP, DXF, WKT and FME grammars (the API rate limit was reached; the registries were checked instead).

## Things that contradict the plan's assumptions

1. **"Tree-sitter + GeoPackage, IFC, Unity YAML, ShaderLab" reads as Tree-sitter extended to four formats** (HANDOFF). Tree-sitter can serve one of the four (ShaderLab) and only after a grammar exists. GeoPackage is a binary SQLite container; Unity YAML is a non-standard YAML subset that standard parsers reject; IFC has no grammar in any registry. P2-04's 30 h therefore pays for four separate non-Tree-sitter parsers in addition to the Tree-sitter path. This is a budget risk for Gate 2, not a reason to change the decision.
2. **The open-source rationale that stock tools lack Unity YAML, ShaderLab, GeoPackage and FME support.** ShaderLab now has three public grammar attempts, one claiming to parse all of Unity 6000.6's shipped shaders. The remaining gap is a licensed, packaged, registry-listed grammar. GeoPackage is not a grammar target at all.
3. **`tree-sitter-language-pack` is no longer a self-contained wheel.** Since 1.0 it downloads parser binaries from GitHub releases at first use. Used as most tutorials show, it violates the on-prem rule on a machine without internet access.
4. **P5-06 in the last week of March cannot deliver a contribution in review for the listed agent projects.** goose closes PRs that do not implement an issue already marked Ready; vLLM's own guidance is to ping after 7 days without review; aider's `main` has had no commit since 2026-05-22 and holds 535 open PRs.
5. **A goose or aider extension as a contribution.** goose has moved to `aaif-goose/goose`; a goose extension is a standalone MCP server in the author's own repository, so it produces no PR to an existing project unless a listing PR exists, and no listing process was found. aider is effectively dormant upstream.
6. **Continue as a project to plug the chunker into.** Continue has deprecated the `@Codebase` provider that used its chunker and indexing; integration would go through its agent-mode tooling instead.
7. **Older sample code.** Tutorials built on `Language.query()`, `query.captures(node)` returning tuples, `tree-sitter-languages` or a bundled language pack no longer run on current versions; budget a short adaptation step inside P2-04.

## Sources

All accessed 2026-11-05.

- workspace `HANDOFF.md` — architecture row for the shared core (line 25), open-source contribution row (line 36), Herd license (line 17).
- Planning notes (private) — P2-04, P5-06 and Gate 2 float; discrepancies E-03 and E-14; open-source rationale.
- https://pypi.org/project/tree-sitter/ — py-tree-sitter 0.26.0, date, license, Python requirement, usage example, release history.
- https://github.com/tree-sitter/py-tree-sitter/releases — breaking changes in 0.23.0, 0.25.0, 0.26.0.
- https://tree-sitter.github.io/py-tree-sitter/ — ABI constants, class list.
- https://github.com/tree-sitter/py-tree-sitter — wheels, encodings, incremental parsing, cursor and query usage.
- https://github.com/tree-sitter/tree-sitter/releases — core and CLI v0.27.1 (2026-10-08) and recent changes.
- https://pypi.org/project/tree-sitter-language-pack/ and https://pypi.org/pypi/tree-sitter-language-pack/json — version 1.23.1, date, license, `tree-sitter>=0.23`, 372 languages.
- https://github.com/xberg-io/tree-sitter-language-pack — maintainer organization, on-demand download, license policy.
- https://docs.tree-sitter-language-pack.xberg.io/ — overview, `process` example.
- https://docs.tree-sitter-language-pack.xberg.io/languages/ — which languages are in the pack and their upstream repositories and ABI.
- https://docs.tree-sitter-language-pack.xberg.io/concepts/architecture/ — ABI 14 and 15 statement, manifest on GitHub releases.
- https://docs.tree-sitter-language-pack.xberg.io/concepts/download-model/ — bundle names, cache paths, sha256, prefetch commands.
- https://docs.tree-sitter-language-pack.xberg.io/reference/api-python/ — Python functions and classes.
- https://docs.tree-sitter-language-pack.xberg.io/guides/chunking/ — `chunk_max_size` in bytes, three-pass algorithm, chunk metadata.
- https://docs.tree-sitter-language-pack.xberg.io/contributing/ — requirements and steps for adding a grammar.
- https://github.com/xberg-io/tree-sitter-language-pack/pulls?q=is%3Apr+is%3Aclosed+add+parser — merged external add-language PRs and dates.
- https://pypi.org/pypi/<package>/json for `tree-sitter-python`, `-c-sharp`, `-cpp`, `-c`, `-rust`, `-typescript`, `-javascript`, `-bash`, `-powershell`, `-batch`, `-hlsl`, `-glsl`, `-yaml`, `-json`, `-xml`, `-toml`, `-sql`, `-gdscript`, `-commonlisp`, `-fortran`, `-matlab`, `-julia`, `-lua`, `-markdown`, `-zsh`, `-gcode`, `tree-sitter-languages` — latest versions, dates, licenses; 404 for `tree-sitter-tcl`, `-godot-resource`, `-shaderlab`, `-unity`, `-step`, `-elisp`, `-scheme`, `-ini`.
- GitHub repository metadata (`api.github.com/repos/<owner>/<repo>`) for every repository in the section 2 table — license, last push, archived flag, stars.
- https://github.com/msagca/tree-sitter-shaderlab, https://github.com/ownself/tree-sitter-shaderlab, https://github.com/alexmalyutindev/tree-sitter-shaderlab — ShaderLab grammar attempts: no LICENSE file, commit counts, design.
- https://github.com/shioshosho/tree-sitter-autolisp — AutoLISP grammar attempt, no LICENSE file.
- https://github.com/wharflab/tree-sitter-batch — active batch grammar, MIT, PyPI name.
- https://github.com/tree-sitter-grammars/tree-sitter-yaml and its issue search for "unity" — YAML 1.2 target, no Unity issues.
- https://docs.unity.com/en-us/engine/current/manual/working-with-scenes/text-scene-format/format-description — Unity 6.6 text scene format, class id and file id, hex floats, "custom subset of YAML".
- https://discussions.unity.com/t/scene-files-invalid-yaml/597942 — the `stripped` keyword breaking standard YAML parsers (2015 thread).
- https://app.unpkg.com/unity-find-fault@1.0.28/files/dist/unity/PrefabParser.js — header regex used to split Unity documents.
- https://github.com/song-chaoyang/UnityAssetDB — `serde_yaml` for Unity YAML, Tree-sitter for C# only.
- https://pypi.org/project/unityparser/ — version 4.0.0, 2024-04-12, MIT.
- https://www.geopackage.org/ — GeoPackage is an SQLite container.
- https://github.com/tree-sitter/tree-sitter/wiki/List-of-parsers — formats absent from the list; listing criteria.
- https://github.com/nvim-treesitter/nvim-treesitter, its `CONTRIBUTING.md` and `SUPPORTED_LANGUAGES.md` — parser acceptance criteria; ShaderLab, AutoLISP, batch, STEP absent.
- https://github.com/tree-sitter-grammars — organization not accepting new third-party grammars.
- https://tree-sitter.github.io/tree-sitter/creating-parsers/1-getting-started.html and https://tree-sitter.github.io/tree-sitter/cli/init.html — grammar authoring steps, generated files, `tree-sitter.json` fields.
- https://arxiv.org/abs/2506.15655 and https://arxiv.org/html/2506.15655 — cAST algorithm, size unit, datasets, reported gains, limitations.
- https://github.com/yilinjz/astchunk and https://pypi.org/project/astchunk/ — reference implementation, options, languages, version.
- https://aider.chat/docs/repomap.html, https://aider.chat/2023/10/22/repomap.html, https://raw.githubusercontent.com/Aider-AI/aider/main/aider/repomap.py — repo map contents, tags queries, ranking, caching, token estimation, default budget.
- https://pypi.org/project/grep-ast/ — 0.9.0, depends on `tree-sitter-language-pack`.
- https://raw.githubusercontent.com/run-llama/llama_index/main/llama-index-core/llama_index/core/node_parser/text/code.py — `CodeSplitter` defaults and algorithm.
- https://docs.langchain.com/oss/python/integrations/splitters/code_splitter — separator-based language splitters, no metadata.
- https://docs.chonkie.ai/oss/chunkers/code-chunker and https://pypi.org/project/chonkie/ — `CodeChunker` parameters, version 1.7.0.
- https://github.com/wangxj03/code-splitter and https://pypi.org/project/code-splitter/ — algorithm, sizers, version 0.1.5.
- https://raw.githubusercontent.com/continuedev/continue/main/core/indexing/chunk/code.ts — Continue's collapsed-chunk algorithm.
- https://docs.continue.dev/reference/deprecated-codebase — `@Codebase` deprecated.
- https://github.com/sourcegraph/scip — SCIP license and indexer list.
- https://github.com/github/stack-graphs — archived 2025-09-09.
- https://docs.ctags.io/en/latest/man/ctags-json-output.5.html — ctags JSON fields.
- https://ast-grep.github.io/guide/api-usage/py-api.html and https://pypi.org/project/ast-grep-py/ — Python API, version 0.51.1.
- https://www.anthropic.com/news/contextual-retrieval — retrieval failure-rate figures for prepended chunk context.
- https://pypi.org/project/tokenizers/ and https://pypi.org/project/tiktoken/ — tokenizer library versions.
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md — `POST /tokenize`, `/detokenize`, `/apply-template`.
- https://docs.vllm.ai/en/v0.8.5/_sources/serving/openai_compatible_server.md — vLLM `/tokenize` and `/detokenize` (older documentation snapshot).
- https://docs.vllm.ai/en/latest/contributing/ — vLLM DCO, PR conventions, AI policy, review expectations.
- https://github.com/vllm-project/vllm/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22 — 16 open starter issues.
- https://github.com/aaif-goose/goose and https://raw.githubusercontent.com/aaif-goose/goose/main/CONTRIBUTING.md — goose location, license, issue-first rule.
- https://github.com/Aider-AI/aider/blob/main/CONTRIBUTING.md, https://github.com/Aider-AI/aider/pulls, https://github.com/Aider-AI/aider/commits/main — aider CLA, PR backlog, last commit date.
- https://github.com/continuedev/continue/blob/main/CONTRIBUTING.md — Continue CLA and process.
- https://github.com/OpenHands/OpenHands and its `AGENTS.md` — location, license, contributor boundaries.

## Verification log (2026-11-05)

Checked by a second pass against primary sources opened on 2026-11-05. "Source read" means the code or page was read; nothing was installed or executed. GitHub figures come from the GitHub REST and search APIs (`api.github.com/repos/<owner>/<repo>`, `search/issues`).

| Claim | Verdict (CONFIRMED / CORRECTED / UNVERIFIABLE) | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- |
| py-tree-sitter is 0.26.0, released 2026-06-30, MIT, Python >= 3.10; ABI constants 15 and 13 | CONFIRMED | https://pypi.org/pypi/tree-sitter/json (version, upload 2026-06-30T12:13:42, MIT classifier, `requires_python >=3.10`); https://tree-sitter.github.io/py-tree-sitter/ (`LANGUAGE_VERSION` 15, `MIN_COMPATIBLE_LANGUAGE_VERSION` 13) | Nothing |
| 0.25.0 moved `captures`/`matches` to `QueryCursor`; 0.26.0 removed `Language.query()`, `Language.version`, `timeout_micros`; 0.23.0 removed `Parser.set_language()` and `Node.sexp()` | CONFIRMED | https://github.com/tree-sitter/py-tree-sitter/releases/tag/v0.26.0, `/v0.25.0`, `/v0.23.0` (release bodies) | Nothing |
| Tree-sitter core and CLI v0.27.1, 2026-10-08, license `[unverified]` | CORRECTED | https://github.com/tree-sitter/tree-sitter/releases (v0.27.1 published 2026-10-08T17:43:54Z); repository license metadata: MIT | Removed the `[license unverified]` tag |
| `tree-sitter-language-pack` 1.23.1 (2026-11-02), MIT, `xberg-io`, 372 languages, depends on `tree-sitter>=0.23`, downloads parsers on first use | CONFIRMED, with one addition | https://pypi.org/pypi/tree-sitter-language-pack/json (1.23.1, 2026-11-02T02:05:50, `license_expression` MIT, summary "372 programming languages", wheels 2.2 to 2.5 MB so grammars are not bundled); https://docs.tree-sitter-language-pack.xberg.io/concepts/download-model/ ("fetch parsers on first use and cache them locally"); https://github.com/xberg-io/tree-sitter-language-pack/releases (v1.24.0 published 2026-11-05T15:11:45Z) | Added that v1.24.0 was tagged on GitHub today while PyPI still served 1.23.1. Note: `main` and the architecture page now say 371 grammars |
| Whether pack `get_language()` returns an object py-tree-sitter accepts is `[unverified]` | CORRECTED | https://github.com/xberg-io/tree-sitter-language-pack/blob/v1.23.1/crates/ts-pack-core-py/src/lib.rs lines 3086-3117 (`tree_sitter.Language(capsule)`, `tree_sitter.Parser(language)`); `packages/python/tree_sitter_language_pack/api.py` line 12 (`from tree_sitter import Language, Parser`) | Replaced the `[unverified]` statement with the source finding in section 1, the distribution table, option A.2, recommended default A and the "could not determine" list. Run-time behavior remains untested |
| Whether py-tree-sitter releases the GIL during `parse()` is `[unverified]` | CORRECTED | https://github.com/tree-sitter/py-tree-sitter/blob/v0.26.0/tree_sitter/binding/parser.c lines 140-185 (no `Py_BEGIN_ALLOW_THREADS` around `ts_parser_parse*`; the only use is in `parser_print_dot_graphs`, line 228) | Stated as fact: `parse()` holds the GIL; use processes. Recommendation unchanged |
| ShaderLab: three repositories, "none licensed"; AutoLISP: one repository, "unlicensed" | CORRECTED | GitHub API: no LICENSE file in `msagca`, `ownself`, `alexmalyutindev` `/tree-sitter-shaderlab` or `shioshosho/tree-sitter-autolisp` (license `null`; commit counts 3, 8, 1, 5). `msagca` `tree-sitter.json` has no `license` key. `ownself`: `"license": "MIT"` in `package.json:25`, `tree-sitter.json:15`, `Cargo.toml:8`. `alexmalyutindev`: `package.json:9`, `tree-sitter.json:18`. `shioshosho`: `package.json:5`, `tree-sitter.json:17` | Rewrote the license cells and notes in section 2, bottom-line items 3 and 8, the section 5 format table, candidate A's risk, the "alternative" bullet, the schedule row, option E.3, recommended default H and the licensing risk. The reuse route now names two upstreams to ask |
| The msagca README claims 361 Unity 6000.6 shader files parse cleanly and uses an external scanner for program blocks | CONFIRMED | https://github.com/msagca/tree-sitter-shaderlab/blob/HEAD/README.md | Nothing. It is the author's claim, not an independent test |
| Language-pack acceptance criteria (permissive licenses only, public Git repository, `parser.c`, three platforms, `sources/language_definitions.json` pinned to a commit, fixture, PR title, no CLA or DCO) | CONFIRMED | https://docs.tree-sitter-language-pack.xberg.io/contributing/ | Added that the page does not say whether a LICENSE file is required `[unverified]` |
| The pack merges external add-language PRs (AL 2026-03-24, Gherkin 2026-05-28, declarations PR 2026-09-11); latency `[unverified]` | CORRECTED | GitHub search API on `xberg-io/tree-sitter-language-pack`: #83 opened and merged 2026-03-24; #74 2026-03-13 to 03-14; #93 2026-04-11 to 04-14; #132 2026-05-25 to 05-28; #190 merged 2026-09-11; zero results for "shaderlab" | Replaced the `[unverified]` latency sentence with the four measured intervals |
| Pack coverage: ShaderLab and AutoLISP absent; batch from `davidevofficial`, SQL from `Goldziher`; 16 grammars at ABI 15 including `cpp`, `csharp`, `fortran`, `zsh` | CONFIRMED | https://github.com/xberg-io/tree-sitter-language-pack/blob/main/sources/language_definitions.json (no `shaderlab` or `autolisp` key; `batch` and `sql` repo fields); https://docs.tree-sitter-language-pack.xberg.io/concepts/architecture/ ("with 16 exceptions at ABI 15") | Nothing. The pack lists Tcl, HLSL, GLSL and Common Lisp under their former owners' URLs, which redirect to the `tree-sitter-grammars` repositories named in the table |
| Per-language wheel versions and dates in the section 2 table; no wheel for Tcl, Godot resource, ShaderLab, STEP | CONFIRMED | `https://pypi.org/pypi/tree-sitter-<name>/json` for the 24 wheels (every version and upload date matched); 404 for `-tcl`, `-godot-resource`, `-shaderlab`, `-step` | Nothing |
| Batch: whether the pack chose the older grammar deliberately is `[unverified]` | CORRECTED | GitHub API: `wharflab/tree-sitter-batch` created 2026-03-10, pushed 2026-11-04; pack PR #74 opened 2026-03-13; https://github.com/tree-sitter/tree-sitter/wiki/List-of-parsers lists the wharflab grammar for batch | Replaced the sentence with the dates; acceptance of a swap stays `[unverified]` |
| cAST: non-whitespace characters, max 2000; Recall@5 +1.8 to +4.3 on RepoEval; Pass@1 +2.67 on SWE-bench; missing higher-level context named as a limitation; v2 2025-10-02 | CONFIRMED | https://arxiv.org/abs/2506.15655 (version history); https://arxiv.org/html/2506.15655 ("We set max_chunk_size = 2000", section 3.2 ranges, limitations) | Nothing |
| `astchunk` 0.1.0 (2025-06-19), MIT, 4 commits, Python/Java/C#/TypeScript only, optional `chunk_overlap` in AST nodes | CONFIRMED | https://pypi.org/pypi/astchunk/json; GitHub API (4 commits, license MIT); https://github.com/yilinjz/astchunk/blob/HEAD/README.md lines 56 and 86-91 | Nothing |
| LlamaIndex `CodeSplitter`: `max_chars` 1500, `max_tokens` 512, `chunk_lines_overlap` declared but unused, raises on a leading ERROR node, tells the user to install pack `<1.0` | CONFIRMED | https://raw.githubusercontent.com/run-llama/llama_index/main/llama-index-core/llama_index/core/node_parser/text/code.py lines 13-16, 130-134, 299-315 | Softened "confirms an API break at 1.0" to "indicates" |
| Unity: "custom subset of YAML", hex floats, compact arrays; forum thread says users regex-strip `stripped` or split on the header | CORRECTED | https://docs.unity.com/en-us/engine/current/manual/working-with-scenes/text-scene-format/format-description (quote and both numeric forms confirmed; page is Unity 6.6; no mention of `stripped`); https://discussions.unity.com/t/scene-files-invalid-yaml/597942 (regex strip, patched libyaml, a Unity-aware parser; no header splitting) | Fixed the list of workarounds attributed to the thread. Recommendation D unchanged |
| aider: last commit on `main` 2026-05-22, 535 open PRs against 737 closed, individual CLA, bash-tags PR merged 2026-05-16; license `[unverified]` | CORRECTED | GitHub API (`pushed_at` and latest commit 2026-05-22T14:02:20Z; search counts 535 open, 737 closed; PR #5132 merged 2026-05-16; license Apache-2.0); https://github.com/Aider-AI/aider/blob/main/CONTRIBUTING.md line 37 | Filled in the license |
| goose: now `aaif-goose/goose`, Apache-2.0, PRs that do not implement a Ready issue are closed, an extension is an MCP server | CONFIRMED, one figure adjusted | https://raw.githubusercontent.com/aaif-goose/goose/main/CONTRIBUTING.md lines 50 and 59; `documentation/docs/tutorials/custom-extensions.md` ("built as MCP servers"); search API: 396 open issues, 168 open PRs | 169 to 168 open PRs; noted that the docs reference an extensions directory whose listing process is still `[unverified]` |
| vLLM: DCO, bracketed PR tags, AI disclosure, no pure-agent PRs, RFC above 500 LOC, cap of 6 open PRs, ping after 7 days, 16 open starter issues; license `[unverified]`; "over 5k PRs in total" | CORRECTED | https://docs.vllm.ai/en/latest/contributing/ (all process points quoted there); search API: 16 open `good first issue`, newest 2026-03-28, 2,791 open issues, 7,148 open PRs; repository license Apache-2.0 | Filled in the license; PR figure changed to about 7.1k open |
| Continue `@Codebase` is deprecated; Continue license `[unverified]` | CORRECTED | https://docs.continue.dev/reference/deprecated-codebase ("This feature is deprecated."); repository license Apache-2.0; CONTRIBUTING.md lines 280-288 (CLA by PR comment) | Filled in the license |
| `tree-sitter-grammars` is not accepting new third-party grammars; nvim-treesitter criteria | CONFIRMED | https://github.com/tree-sitter-grammars ("We are not accepting new third-party grammar contributions at this time."); https://github.com/nvim-treesitter/nvim-treesitter/blob/main/CONTRIBUTING.md lines 18-26 | Nothing |
| universal-ctags license `[unverified]` | CORRECTED | GitHub license metadata for `universal-ctags/ctags`: GPL-2.0 | Stated the license and that it may only be called as a separate executable |
| Language-pack `process()`: sizes in bytes, three passes, metadata fields, imports grouped into one chunk; schema table cites pack `imports` | CONFIRMED, one cell adjusted | https://docs.tree-sitter-language-pack.xberg.io/guides/chunking/ ("upper bound in bytes"; `ChunkContext` field list; "imports group into a single chunk at the top") | Section 4 `imports` row now says it is a `ProcessConfig` option and result-level, not chunk metadata |
| Remaining versions: `llama-index-core` 0.14.25, `langchain-text-splitters` 1.1.3, `chonkie` 1.7.0, `code-splitter` 0.1.5, `ast-grep-py` 0.51.1, `tokenizers` 0.23.3, `tiktoken` 0.14.0, `grep-ast` 0.9.0, `unityparser` 4.0.0, `tree-sitter-languages` 1.10.2 | CONFIRMED | `https://pypi.org/pypi/<name>/json` for each | Nothing |
| Contextual-retrieval figures (5.7%, 3.7%, 2.9%, 1.9%; "usually 50-100 tokens") | CONFIRMED | https://www.anthropic.com/news/contextual-retrieval | Nothing |
| llama.cpp `POST /tokenize` fields; vLLM `/tokenize` and `/detokenize` | CONFIRMED for llama.cpp; vLLM confirmed only for the v0.8.5 snapshot | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md lines 687-697; https://docs.vllm.ai/en/v0.8.5/_sources/serving/openai_compatible_server.md lines 426-434 | Tagged the vLLM route as not confirmed for the current release `[unverified]` |
| File citations: HANDOFF, planning notes (private) | CONFIRMED | Those files, read today | Nothing |
| `tree-sitter-yaml` yields ERROR nodes, not a hard failure, on Unity `stripped` headers | UNVERIFIABLE | No Tree-sitter install was available; nothing was run | Already tagged `[unverified]`; recommendation D does not depend on it |
| A 0.26 py-tree-sitter binding loads grammars generated by the 0.27 CLI | UNVERIFIABLE | The v0.27.0 release notes mention ABI 15 only; no statement of the default generated ABI was found | Already tagged `[unverified]` |
| An MIT entry in a grammar's `package.json` or `tree-sitter.json`, without a LICENSE file, satisfies the language pack's license rule | UNVERIFIABLE | The contributing page is silent | Tagged `[unverified]` in the registry table and the licensing risk |
| Not re-checked in this pass: LangChain splitter behavior beyond the version number, SCIP indexer list, the `unity-find-fault` and UnityAssetDB prior art, the Tree-sitter "getting started" prerequisites, `tree-sitter-yaml`'s YAML 1.2 statement, starter-issue supply for OpenHands | UNVERIFIABLE (not opened by the checker) | None opened. Opened and matched without a row of their own: Chonkie `CodeChunker` docs (`chunk_size` 2048, tokenizer `character`, Magika), Continue `code.ts` collapse logic, aider `repomap.py` (1024-token default, x8 multiplier, mtime-validated `diskcache`), OpenHands counts (608 issues, 534 PRs) and `AGENTS.md`, `tree-sitter init` file list | Nothing; no recommendation rests on the unopened items |
