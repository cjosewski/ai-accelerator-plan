# Whether llama-server router mode gives several models per node without the P5-04 refactor — research brief
_Feeds: the separate Herd project (P5-04 scope), SDD-16 (endpoint layout), SDD-07 (served embedder and reranker), SDD-00 (node registry). Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

**How to read the citations.** llama.cpp links point at tag `b12128` (published 2026-11-05T14:03Z). The router sources at `b12128` were diffed against `master` (`45b6604b`, 2026-11-05T16:47Z, 28 commits after the tag): `server-models.cpp` and `common/preset.cpp` are identical except three `u8path` lines that do not move any line number; `server-context.cpp` differs (+51/−35), so its line numbers hold at `b12128` only. `master` keeps moving (tag `b12129` at 18:47Z, head `fecdc81e` at 18:55Z). `v0.9.0` (2026-11-04) is on the same code line; its only asset, `nightly-tag.txt`, reads `b12110` ([releases API](https://api.github.com/repos/ggml-org/llama.cpp/releases)). Herd is described at the interface level only; its internals belong to the separate Herd project.

**What was and was not executed.** Router mode was **not run** on any machine for this brief. Every behavioral statement comes from reading upstream source and documentation at the cited lines. The router flags are present in the `b8702` source ([server.cpp:315](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/server.cpp#L315)).

## Bottom line

1. **Yes for llama.cpp nodes, no for vLLM and MLX nodes.** `llama-server` started with no model is a router: one port, one child `llama-server` process per loaded model on `127.0.0.1:<free port>`, requests routed by the `model` field ([server.cpp:103-111](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L103-L111), [README:2017-2025](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2017-L2025)). It was merged 2025-12-01 in [PR #17470](https://github.com/ggml-org/llama.cpp/pull/17470) and is in `b8702`, in `b12110` (`v0.9.0`) and in `b12128`.
2. **A chat model, an embedder and a reranker can sit behind one port, each pinned to chosen GPUs.** A preset file (`--models-preset file.ini`) takes any server flag as a key, per model: `device`, `tensor-split`, `main-gpu`, `ctx-size`, `parallel`, `jinja`, `lora`, `embedding`, `pooling`, `reranking` ([README:2080-2137](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2080-L2137), [preset.cpp:251-262](https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L251-L262)). Per-model **environment variables are not supported** (so no per-model `CUDA_VISIBLE_DEVICES`); the request for them was auto-closed as stale by the repository bot on 2026-11-05 (state reason "not planned"), with no maintainer reply ([#29073](https://github.com/ggml-org/llama.cpp/issues/29073)). Pin with `device = CUDA0`.
3. **Upstream no longer labels router mode experimental, but it is young and changing weekly.** The startup line "router mode is experimental" is in `b8702` and `b10000` (2026-07-14) and gone from `b10250` (2026-08-04) onward; `b12128` prints only a security warning ([server.cpp:258-260](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L258-L260), [server.cpp:306-313](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L306-L313)). No use is excluded: embeddings, rerank and infill are all proxied ([server.cpp:496-523](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L496-L523)). Upstream's router test file has no embedding or rerank case ([test_router.py:1-931](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/tests/unit/test_router.py#L1-L931)).
4. **Whether Herd adopts router mode is the separate Herd project's decision.** At the interface, a router node is one OpenAI-compatible endpoint that serves several model names; a server given a model is never a router.
5. **A supervisor's readiness and status probes change meaning in router mode.** `GET /health` returns 200 as soon as the router's HTTP server is up, before any model is loaded ([server.cpp:557-562](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L557-L562), [server-context.cpp:5728-5739](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L5728-L5739)), so a `/health`-based readiness check reports Ready with nothing in VRAM. `GET /v1/models` lists every configured model, loaded or not, each with a `status.value`; a status check that reads the first model id gets the alphabetically first configured name ([server-models.cpp:2133-2261](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2133-L2261)).
6. **Clients must send a correct `model`.** A missing or unknown name is an invalid-request error (HTTP 400) ([server-models.cpp:1949-1966](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1949-L1966), [README:1227](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L1227)); single-model mode ignores the field. `/metrics`, `/slots` and per-model `/props` need `?model=<id>`, and a GET with `?model=` loads that model unless `autoload=false` is added ([server-models.cpp:2052-2064](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2052-L2064)).
7. **Run a fixed model set with eviction off.** Default eviction is count-based LRU at `--models-max 4`. Memory-aware eviction (`--models-memory-margin`) was merged only on 2026-10-27 ([PR #21231](https://github.com/ggml-org/llama.cpp/pull/21231)); it is absent from `b8702` and `b11869`, present in `b12110`, and does not yet count `mmproj` or draft models ([README:2183](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2183), [#31351](https://github.com/ggml-org/llama.cpp/issues/31351)). PROPOSED: `--models-max` equal to the number of models, no memory margin, `load-on-startup = true`, and a pinned `c` (context) per model.
8. **Child cleanup is cooperative, not enforced.** A child exits when its stdin reaches EOF (router died), but the watcher thread starts only after the model has finished loading ([server-common.cpp:2244-2268](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L2244-L2268), [server.cpp:672-705](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L672-L705)). llama.cpp creates no Job Object and no process group ([subprocess.h:1241-1289](https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L1241-L1289)). A Windows stop has no SIGTERM equivalent and ends in a hard kill, so the supervisor needs a Job Object with kill-on-close on Windows and a process-group kill on Linux to guarantee VRAM is released.
9. **Platform coverage.** Router mode needs only `LLAMA_SUBPROCESS`, which defaults ON everywhere except iOS, Android and WASM ([CMakeLists.txt:104-110](https://github.com/ggml-org/llama.cpp/blob/b12128/CMakeLists.txt#L104-L110)); it is not tied to a GPU backend. Official assets on `b12128` include `win-cuda-13.4-x64`, `win-cuda-12.4-x64`, `ubuntu-vulkan-x64`, `ubuntu-cuda-12.8-x64`, `ubuntu-cuda-13.4-x64` and `macos-arm64`.
10. **The MLX server has nothing comparable.** `mlx_lm.server` 0.32.2 keeps exactly one model in memory; a request naming a different `model` unloads the current one and loads the new one ([server.py:410-423](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L410-L423), [server.py:477-484](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L477-L484)). It has no embeddings or rerank endpoint ([server.py:1239-1247](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L1239-L1247)). Two models at once means two processes and the sum of their memory.

## Findings

### 1. How router mode loads and unloads; experimental status; excluded uses

**Starting it.** "A server given no model is a router": no `--model`, no `-hf`, no docker repo ([server.cpp:103-111](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L103-L111)). Models come from three sources: the download cache (`LLAMA_CACHE`), `--models-dir PATH`, and `--models-preset PATH` ([README:2027-2046](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2027-L2046)). Router flags ([README:230-234](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L230-L234), defaults at [common.h:703-705](https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h#L703-L705)):

| Flag | Default | Meaning |
| --- | --- | --- |
| `--models-dir PATH` | disabled | Directory of GGUF files; multi-file models go in a subfolder |
| `--models-preset PATH` | disabled | INI file of per-model settings |
| `--models-max N` | 4 (0 = unlimited) | Maximum models loaded at once |
| `--models-memory-margin N` | 0 (disabled) | MiB to keep free per device; unload LRU until the new model fits |
| `--models-autoload`, `--no-models-autoload` | enabled | Load a model on the first request that names it |

**Each loaded model is a separate OS process.** The router picks a free port, renders the model's preset to a command line, forces `--host 127.0.0.1`, `--port <free>`, `--alias <name>` and spawns the same binary ([server-models.cpp:1215-1270](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1215-L1270), [server-models.cpp:312-329](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L312-L329), [server-common.h:775](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.h#L775)). The router "never touches a GPU" ([README:2180](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2180)). Child logs are forwarded to the router's own output ([README-dev:265-274](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README-dev.md?plain=1#L265-L274)), so a supervisor that reads one stdout/stderr still sees everything.

| Trigger | What happens | Source |
| --- | --- | --- |
| First request naming an unloaded model (autoload on) | Router queues the request, spawns the child, and the request **blocks until the model is loaded**, then is proxied. The wait is the full load time | [server-models.cpp:2084-2113](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2084-L2113), [server-models.cpp:1567-1600](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1567-L1600) |
| `?autoload=false` on a request, or `--no-models-autoload` | Request for an unloaded model fails with "model is not loaded" | [server-models.cpp:1961-1964](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1961-L1964), [server-models.cpp:1968-1975](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1968-L1975), [README:2165](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2165) |
| `POST /models/load {"model": "<id>"}` | Spawns the child and returns `{"success": true}` without waiting for the load. Errors: "model is not found", "model is already running" | [server-models.cpp:2115-2131](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2115-L2131), [README:2343-2363](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2343-L2363) |
| Preset key `load-on-startup = true` | Loaded when the router starts. Applies at startup only. More startup models than `--models-max` is a startup error; the check has no exemption for 0, so `--models-max 0` ("unlimited") with any startup model also fails (source reading, not run) | [README:2135](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2135), [server-models.cpp:914-917](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L914-L917) |
| `POST /models/unload {"model": "<id>"}` | Router writes an exit command to the child's stdin; force-kills after `stop-timeout` seconds (preset key, default 10). A model still loading is force-killed at once | [server-models.cpp:1340-1365](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1340-L1365), [server-models.cpp:40-48](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L40-L48), [server-models.cpp:237-238](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L237-L238), [README:2136](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2136) |
| Count limit reached (`--models-max`) | The least recently used model that is idle and ready (or sleeping) is unloaded. A model with a request in flight is never picked; the new request waits in a FIFO queue | [server-models-sched.cpp:85-110](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models-sched.cpp#L85-L110), [server-models-sched.cpp:269-306](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models-sched.cpp#L269-L306), [test_router.py:195-320](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/tests/unit/test_router.py#L195-L320) |
| Explicit `/models/load` when nothing can be evicted | Error "model limit reached, try again later" | [server-models.cpp:1206-1213](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1206-L1213) |
| Memory margin set (`--models-memory-margin N`) | Router measures each model with a short-lived child (`min` at `--fit-ctx`, `max` at the largest context that fits), then unloads idle LRU models until `min` fits on every device with N MiB to spare. If nothing is left to unload it "is loaded anyway and `--fit` in the instance decides" | [README:2167-2199](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2167-L2199), [server-models-sched.cpp:236-267](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models-sched.cpp#L236-L267) |
| `--sleep-idle-seconds N` | The child frees the model after N idle seconds, but the child process stays alive and keeps its CUDA context | [README:2551-2557](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2551-L2557), [#25570](https://github.com/ggml-org/llama.cpp/issues/25570) (open) |
| `GET /models?reload=1` | Re-reads sources; a running model whose preset changed or vanished is unloaded | [README:2228-2232](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2228-L2232) |

**Experimental label.** PR #17470 described the first version as one that "aims to be **experimental**" ([PR body](https://github.com/ggml-org/llama.cpp/pull/17470)). Checked per tag by fetching `tools/server/server.cpp` and `tools/server/README.md`:

| Tag | Published | "NOTE: router mode is experimental" log line | `--models-memory-margin` |
| --- | --- | --- | --- |
| `b6153` | 2025-08-14 | no router mode (1,065 commits before the merge) | no |
| `b8702` | 2026-04-08 | present ([server.cpp:315](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/server.cpp#L315)) | no |
| `b10000` | 2026-07-14 | present | no |
| `b10250` | 2026-08-04 | absent | no |
| `b11869` | 2026-10-24 | absent | no (61 commits before the merge) |
| `b12110` = `v0.9.0` | 2026-11-04 | absent | yes |
| `b12128` | 2026-11-05 | absent | yes |

At `b12128` the README section "Using multiple models" carries no experimental or stability note ([README:2017-2165](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2017-L2165)). The server prints `security: router mode enabled - do not expose to untrusted environments` ([server.cpp:258-260](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L258-L260), [server.cpp:306-313](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L306-L313)). The flags that *are* still tagged experimental in the flag table are unrelated to routing (`--tools`, MCP, `--connect`, `-sm tensor`).

**Excluded uses.** None documented and none in code. The router rebinds these handlers to its proxy: completions, chat, responses, Anthropic messages, **infill**, **embeddings**, **rerank**, tokenize, detokenize, apply-template, LoRA adapters, slots, metrics, audio and the realtime WebSocket ([server.cpp:496-523](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L496-L523); paths at [server.cpp:170-214](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L170-L214)). The capability check happens in the child: an instance without `--embeddings` answers "This server does not support embeddings" ([server-context.cpp:6891](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L6891)), one without `--reranking` answers "This server does not support reranking" ([server-context.cpp:7010](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L7010)). Gap: `test_router.py` contains no test that sends an embedding or rerank request through a router (a search of [test_router.py:1-931](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/tests/unit/test_router.py#L1-L931) for "embedding" and "rerank" finds nothing), so this path relies on a local smoke test.

### 2. What a per-model preset can carry

**Format.** INI; one section per model; keys are command-line arguments without leading dashes, short forms (`c`, `ngl`) or `LLAMA_ARG_*` names; `[*]` is a global section ([README:2080-2125](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2080-L2125)). The key table is built from **every** option the server accepts ([preset.cpp:251-262](https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L251-L262), [preset.cpp:279-283](https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L279-L283)), so there is no allowlist for local presets; an unknown key is a hard error "option '%s' not recognized in preset" ([preset.cpp:325-331](https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L325-L331)). Flags become `--flag` when the value is truthy; a falsy value uses the `--no-` form if one exists, otherwise the flag is dropped ([preset.cpp:37-78](https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L37-L78)).

| Node need | Preset key | Help text or behavior at `b12128` | Source |
| --- | --- | --- | --- |
| Embedder | `embedding = true` | "restrict to only support embedding use case; use only with dedicated embedding models" | [arg.cpp:3465-3471](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L3465-L3471) |
| Pooling | `pooling = last` (or `none`, `mean`, `cls`, `rank`) | "pooling type for embeddings, use model default if unspecified" | [arg.cpp:2264-2274](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2264-L2274) |
| Reranker | `reranking = true` | Sets `embedding = true` **and** pooling `rank` in that instance | [arg.cpp:3472-3479](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L3472-L3479) |
| GPU choice | `device = CUDA0` or `device = CUDA0,CUDA1` | "comma-separated list of devices to use for offloading"; names from `--list-devices` (e.g. `CUDA0`) | [arg.cpp:2689-2695](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2689-L2695) |
| Split across GPUs | `split-mode = layer`, `tensor-split = 3,1`, `main-gpu = 0` | `split-mode` is `none`, `layer` (default), `row` or `tensor` ("EXPERIMENTAL"); `main-gpu` applies with `none` or `row` | [arg.cpp:2768-2830](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2768-L2830) |
| Context | `c = 16384` (or `ctx-size`) | Pinning it also stops `--fit` from taking all free memory | [arg.cpp:1589](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L1589), [README:2175](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2175) |
| Slots | `parallel = 2` | "number of server slots (default: -1, -1 = auto)"; auto means 4 slots with a unified KV cache | [arg.cpp:2495-2503](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2495-L2503), [server.cpp:126-131](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L126-L131) |
| Tool calling | `jinja = true` | Negatable (`no-jinja`); shown in the README example | [arg.cpp:3666-3673](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L3666-L3673), [README:2110-2111](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2110-L2111) |
| Adapter | `lora = /path/a.gguf` | "path to LoRA adapter (use comma-separated values to load multiple adapters)" | [arg.cpp:2916-2924](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2916-L2924) |
| Second name | `alias = code,fim` | Parsed into router-level aliases; a request may use the section name or any alias | [server-models.cpp:442-450](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L442-L450), [server-models.cpp:1959-1960](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1959-L1960) |
| Always loaded | `load-on-startup = true` | Preset-only key | [README:2135](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2135) |
| Unload grace | `stop-timeout = 10` | Preset-only key, seconds | [README:2136](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2136) |

**Rules that bite.**

- **Router command-line arguments override every preset.** Precedence is CLI, then the model's section, then `[*]` ([README:2129-2132](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2129-L2132)), and "model instances inherit both command line arguments and environment variables from the router server" ([README:2076](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2076)). A `--ctx-size`, `--embedding`, `--reranking` or `--device` on the router's own command line therefore applies to all models. An open request describes `--reranking` on the router breaking every embedding model until each preset sets `reranking = false` ([#29760](https://github.com/ggml-org/llama.cpp/issues/29760)). A supervisor that appends node-wide `--ctx-size`, `--n-gpu-layers` or `--threads` must omit them in a router launch, or they flatten the per-model values.
- **The router strips or overwrites** `host`, `port`, `alias` (replaced by the section name; the preset's aliases are kept at router level), API key and key file, TLS files and the `--models-*` flags ([server-models.cpp:268-286](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L268-L286), [server-models.cpp:312-316](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L312-L316), [README:2127](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2127)).
- **No per-model environment.** Children get the router's environment plus the router's own variables ([server-models.cpp:1232-1235](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1232-L1235)). `CUDA_VISIBLE_DEVICES` on the router narrows all models at once; it cannot pin model A to GPU 0 and model B to GPU 1. Use `device`.
- **`--fit` is on by default** and "an instance takes the largest context that fits at load time" ([README:2175](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2175)). On 2 x 16 GB, the first model loaded can consume the headroom meant for the next. Pin `c` in every section.
- **`--embedding` makes that instance embeddings-only**, which is fine here because each model has its own instance.

**Illustrative preset for a two-GPU node** (assembled from the documented keys; **not run**; file names are placeholders; the first build session should smoke-test it):

```ini
version = 1

[*]
jinja = true

[coder]
model = <models-dir>/qwen2.5-coder-7b-instruct-q4_k_m.gguf
device = CUDA0
c = 16384
parallel = 2
load-on-startup = true

[embed]
model = <models-dir>/Qwen3-Embedding-0.6B-Q8_0.gguf
device = CUDA1
embedding = true
pooling = last
c = 8192
load-on-startup = true

[rerank]
model = <models-dir>/qwen3-reranker-0.6b-q8_0.gguf
device = CUDA1
reranking = true
c = 8192
load-on-startup = true
```

Launch: `llama-server --host 127.0.0.1 --port 8080 --models-preset <file> --models-max 3`. Model choices are from `docs/research/retrieval-stack.md` and `docs/research/models-fleet-rental.md`; whether llama.cpp's `/v1/rerank` scores a Qwen3-Reranker GGUF correctly is that brief's question and is `[unverified]` here.

### 3. Endpoints in router mode, and what a supervisor's probes receive

| Endpoint | Single-model server | Router | Source |
| --- | --- | --- | --- |
| `GET /health`, `/v1/health` | 503 `{"error":{"message":"Loading model","type":"unavailable_error","code":503}}` until the model is loaded, then 200 `{"status":"ok"}`. No API key needed | Answered by the router itself ("routes.get_health stays the same"). `is_ready` is set right after the HTTP server starts and **before** startup models load, so it is 200 almost at once and says nothing about any model | [server-http.cpp:308-325](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-http.cpp#L308-L325), [server-context.cpp:5728-5739](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L5728-L5739), [server.cpp:497](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L497), [server.cpp:557-580](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L557-L580), [server-http.cpp:252-258](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-http.cpp#L252-L258) |
| `GET /v1/models`, `/models` | One entry, the loaded model | Every configured model (preset, directory, cache), ordered by name, each with `id`, `aliases`, `tags`, `status {value, args, preset, failed, exit_code}`, `architecture`, `source`, `can_remove`, and `memory` when the margin is on; fields from the child's own `/v1/models` are merged in for loaded models. `status.value` is `unloaded`, `loading`, `loaded`, `sleeping`, `downloading`, `downloaded` or `incomplete` ([server-models.h:52-63](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.h#L52-L63)). Needs the API key when one is set | [server-models.cpp:2133-2261](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2133-L2261), [README:2201-2232](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2201-L2232), [README:2265-2330](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2265-L2330), [server-models.h:180](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.h#L180) |
| `GET /props` | Model properties | Without `?model=`: a stub with `"role": "router"`, `max_instances`, `models_autoload`, `model_path: "none"`, `n_ctx: 0`, `build_info`. With `?model=<id>`: proxied to the child | [server-models.cpp:2021-2050](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2021-L2050) |
| `GET /slots`, `GET /metrics`, `GET /lora-adapters` | Direct | Proxied; **`?model=<id>` is required**, else 400 "model name is missing from the request". `/metrics` still needs `--metrics` (give it on the router so children inherit it) | [server.cpp:498](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L498), [server.cpp:520-523](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L520-L523), [README:1227](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L1227), [server-context.cpp:5744](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L5744) |
| `POST /v1/chat/completions`, `/v1/completions`, `/v1/responses`, `/v1/messages`, `/infill`, `/v1/embeddings`, `/v1/rerank`, `/tokenize`, `/detokenize`, `/apply-template` | `model` field ignored | Routed by the JSON body's `model`; missing → "model name is missing from the request"; unknown → "model '<x>' not found" | [server-models.cpp:2084-2113](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2084-L2113), [server-models.cpp:1949-1966](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1949-L1966), [README:2139-2165](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2139-L2165) |
| `POST /models`, `POST /models/load`, `POST /models/unload`, `GET /models/sse`, `DELETE /models` | Not registered | Router only: download, load, unload, live status events (`model_status`, `download_progress`, `model_remove`, `model_memory`, `models_reload`), delete from cache | [server.cpp:529-533](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L529-L533), [README:2343-2515](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2343-L2515) |

Side effects worth designing around:

- **A GET with `?model=` autoloads** ([server-models.cpp:2052-2064](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2052-L2064)). A status poller that calls `/slots?model=x` every few seconds will load `x`. Add `autoload=false`, or poll only `/v1/models`. Only POST requests refresh the LRU timestamp ([server-models.cpp:2084-2113](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2084-L2113)).
- **Router-to-child traffic is unauthenticated.** With `--api-key` on the router, children are started without a key on `127.0.0.1:<port>`, so any local process can call a child directly ([#30349](https://github.com/ggml-org/llama.cpp/issues/30349), open; key options stripped at [server-models.cpp:268-272](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L268-L272)).
- **Default proxy timeout** is the server read/write timeout, 3600 s ([common.h:634](https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h#L634), [arg.cpp:3540-3545](https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L3540-L3545)).

**What a supervisor's checks receive before any model is loaded.**

| Supervisor check | Single-model contract | In router mode |
| --- | --- | --- |
| Readiness poll: any 2xx on `/health` treated as Ready | 503 during load, 200 when loaded | **200 within moments of the port binding.** Ready is reported with zero models loaded, and stays Ready if a `load-on-startup` model later fails |
| Status probe: the first model id from `/v1/models` | The loaded model's id | 200 with the full configured list; `data[0].id` is the alphabetically first name whatever its state; with no models configured, `data` is empty |

A router-aware readiness rule is available from `/v1/models` alone: ready when every model the node is expected to serve has `status.value == "loaded"`; failed when any has `status.failed == true` ([README:2265-2296](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2265-L2296)).

### 4. Build coverage and open upstream issues

**Is router mode in each build?** It is compiled in whenever `LLAMA_SUBPROCESS` is on ("use subprocess, required by server tools and server router mode"), which is the default on every desktop and server OS ([CMakeLists.txt:104-110](https://github.com/ggml-org/llama.cpp/blob/b12128/CMakeLists.txt#L104-L110), [CMakeLists.txt:146](https://github.com/ggml-org/llama.cpp/blob/b12128/CMakeLists.txt#L146)); otherwise the router refuses to start with "subprocess is not enabled on this build" ([server-models.cpp:2017-2019](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2017-L2019)). Nothing in it depends on CUDA, Vulkan or Metal.

| Target | Evidence that the code is present | Evidence that someone runs it | Run for this brief |
| --- | --- | --- | --- |
| Windows CUDA, `b8702` | The router flags (`--models-dir`, `--models-preset`, `--models-max`, `--models-autoload`) are present in source | — | Source only |
| Windows CUDA, `b12128` | Asset `llama-b12128-bin-win-cuda-13.4-x64.zip` ([release](https://github.com/ggml-org/llama.cpp/releases/tag/b12128)); the Windows spawn path uses `CreateProcessW` with `CREATE_NO_WINDOW` and an explicit inherited-handle list ([subprocess.h:897-899](https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L897-L899), [subprocess.h:1241-1289](https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L1241-L1289)) | Bug report from an MSVC build 10902 with CUDA 12.9 using `--models-preset` and `--models-max 1` ([#28829](https://github.com/ggml-org/llama.cpp/issues/28829)) | No |
| Linux CUDA | Assets `ubuntu-cuda-12.8-x64`, `ubuntu-cuda-13.4-x64` | Report on build 10872 with `--device CUDA0` and a preset file ([#28774](https://github.com/ggml-org/llama.cpp/issues/28774)) | No |
| Linux Vulkan | Asset `ubuntu-vulkan-x64`; a Vulkan build uses `-DGGML_VULKAN=ON` | None found for Linux specifically; a Windows report says the same router bug reproduced on "CUDA, Vulkan, and CPU-only" ([#18170](https://github.com/ggml-org/llama.cpp/issues/18170)) | No |

What `b8702` lacks compared with `b12128`: `--models-memory-margin`; the eviction-queue fix ([PR #29217](https://github.com/ggml-org/llama.cpp/pull/29217), merged 2026-09-22); the explicit Windows handle list (first seen between `b10375` and `b10700`; `b8702` uses `CreateProcessA` with plain handle inheritance, [subprocess.h:738-743 at b8702](https://github.com/ggml-org/llama.cpp/blob/b8702/vendor/sheredom/subprocess.h#L738-L743)); and the change that put `/models` behind the API key ([PR #26347](https://github.com/ggml-org/llama.cpp/pull/26347), commit dated 2026-08-19). It does include the earlier deadlock and `models_max` race fix ([commit c1b91165](https://github.com/ggml-org/llama.cpp/commit/c1b911654a), 2026-03-19).

**Open and recently closed issues** (GitHub issue search, 2026-11-05):

| Issue | State | What it says | Bearing on this plan |
| --- | --- | --- | --- |
| [#28774](https://github.com/ggml-org/llama.cpp/issues/28774) | open, stale, unconfirmed | Three concurrent cold requests with `--models-max 1` on build 10872: two fail at once with HTTP 500 "model limit reached, try again later" | Eviction under concurrency. Whether PR #29217 fixed it is `[unverified]`. Avoided by not evicting |
| [#28829](https://github.com/ggml-org/llama.cpp/issues/28829) | closed "not planned" (stale) 2026-10-29 | Windows CUDA, `--models-max 1`: a request for a non-resident preset returns 500 "resource deadlock would occur" until restart (build 10902) | Same. Fix status `[unverified]` |
| [#29815](https://github.com/ggml-org/llama.cpp/issues/29815) | open, stale | Child port chosen by bind-then-close; another process can take it before the child binds | Rare load failure; retry |
| [#31351](https://github.com/ggml-org/llama.cpp/issues/31351) | open | Memory measurement ignores a draft model | VRAM accounting undercounts |
| README note | documented | "Multimodal projectors (`mmproj`) are not included in the measurements yet" ([README:2183](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2183)) | Undercounts a vision model |
| [#25570](https://github.com/ggml-org/llama.cpp/issues/25570) | open | Sleeping workers keep the process and its CUDA context | Idle VRAM is not fully returned |
| [#30349](https://github.com/ggml-org/llama.cpp/issues/30349) | open, unconfirmed | Children run without the router's API key on loopback | Local bypass of auth |
| [#29760](https://github.com/ggml-org/llama.cpp/issues/29760) | open, stale | `--reranking` on the router breaks embedding models; the reporter also says the router needed the flag to expose the rerank endpoint | Keep it in the reranker's section only. At `b12128` the rerank routes are registered and proxied unconditionally ([server.cpp:195-198](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L195-L198), [server.cpp:513](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L513)), so the router should not need the flag; the smoke test must confirm it `[unverified]` |
| [#27687](https://github.com/ggml-org/llama.cpp/issues/27687) | open | ROCm build under WSL2 spins two threads at 100% CPU when idle in router mode | Watch idle CPU on a Vulkan node; whether it applies there is `[unverified]` |
| [#18170](https://github.com/ggml-org/llama.cpp/issues/18170) | open since 2025-12-18, labeled `bug` | A long image request fails through the router on Windows and works direct; the last comments (2026-06-11) blame a fixed 10-minute proxy timeout | Vision model for drawings. `b12128` uses a 3600 s default; status at `b12128` `[unverified]` |
| [#29073](https://github.com/ggml-org/llama.cpp/issues/29073) | closed "not planned" 2026-11-05 by the stale bot; no maintainer reply | Per-preset `env =` keys | No per-model environment exists and none is in progress; the closure is not a maintainer rejection |

**VRAM overcommit, stated plainly.** With the memory margin off (the default), nothing in the router checks VRAM. A model that does not fit either has its context shrunk by `--fit` in its own instance or fails to load, in which case its status becomes `unloaded` with `failed: true` and an `exit_code` ([README:2279-2286](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2279-L2286)). With the margin on and no idle model left to evict, the model "is loaded anyway" ([README:2176](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2176)). There is no admission control that refuses a load on memory grounds.

### 5. What happens to the children when the router stops or dies

Three mechanisms exist in llama.cpp, all cooperative:

1. **Graceful router shutdown.** SIGINT or SIGTERM on Unix, or Ctrl+C on a Windows console (the handler accepts `CTRL_C_EVENT` only), stops the HTTP server; the router then calls `unload_all()`, which writes `cmd_router_to_child:exit` to each child's stdin and waits; a monitor thread force-kills any child still alive after its `stop-timeout` (10 s default) ([server.cpp:318-331](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L318-L331), [server.cpp:564-571](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L564-L571), [server.cpp:600-603](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L600-L603), [server-models.cpp:1367-1395](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1367-L1395), [server-models.cpp:233-240](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L233-L240)).
2. **Router death detected by the child.** Each child runs a thread blocked on `getline(std::cin)`. EOF means "the router server is unexpectedly exit or killed" and the child calls `exit(1)` ([server-common.cpp:2244-2268](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L2244-L2268)).
3. **Force kill** is `TerminateProcess` on Windows and `kill(pid, 9)` elsewhere, for one process ([subprocess.h:2002-2018](https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L2002-L2018)).

What llama.cpp does **not** do: no Job Object, no `CREATE_NEW_PROCESS_GROUP`, no `setsid` or `setpgid`, no `PR_SET_PDEATHSIG` (text search of `subprocess.h`, `server-models.cpp`, `server-common.cpp` and `server.cpp` at `b12128`). Children are created with plain `CreateProcessW` plus `CREATE_NO_WINDOW` ([subprocess.h:1279-1289](https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L1279-L1289)).

Two gaps in mechanism 2:

- **The stdin watcher starts only after the model is loaded** ([server.cpp:672](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L672) loads; [server.cpp:703-705](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L703-L705) starts the thread). A child that is still loading when the router is killed keeps loading, then notices EOF and exits. `SIGPIPE` is ignored ([server.cpp:778-779](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L778-L779)), so a broken log pipe does not end it earlier. For a large model that is VRAM held for the remainder of the load.
- **A hung child never reads EOF.** Nothing outside the child enforces the exit.

| Scenario | Router | Loaded children | Children still loading |
| --- | --- | --- | --- |
| Linux, supervisor stop: SIGTERM, a grace period, then SIGKILL | Starts graceful unload | Receive the exit command. If any child outlasts the grace period, the supervisor SIGKILLs the router first; children then exit on EOF | Force-killed by the router during graceful unload ([server-models.cpp:1376-1380](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1376-L1380)); if the router is SIGKILLed first, they finish loading and then exit |
| Linux, supervisor crashes: a parent-death signal reaches the router only; the setting "is cleared for the child of a fork(2)" ([man page](https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html)) | Killed | Exit on EOF | Finish loading, then exit |
| Windows, supervisor stop: no SIGTERM equivalent, so straight to `TerminateProcess` | Killed, no cleanup. "When the system is terminating a process, it does not terminate any child processes that the process has created" ([Microsoft Learn](https://learn.microsoft.com/windows/win32/procthread/terminating-a-process)) | Exit on EOF | Finish loading, then exit |
| Windows, supervisor crashes | Survives (no parent-death mechanism today) | Keep serving | Keep loading |

**What closes the gaps.**

- **Windows: a Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`.** "After a process is associated with a job, by default any child processes it creates using CreateProcess are also associated with the job", and with that flag "closing the last job object handle terminates all associated processes" ([Job Objects](https://learn.microsoft.com/windows/win32/procthread/job-objects); [limit flags](https://learn.microsoft.com/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information)). llama.cpp does not pass `CREATE_BREAKAWAY_FROM_JOB`, so router children stay in the supervisor's job. Router mode makes such a job mandatory rather than optional. `TerminateJobObject` also gives Stop a whole-tree kill.
- **Linux: a process group.** Children inherit the router's process group because llama.cpp sets none. If the supervisor starts the router in its own process group (for example with `process_group(0)` in [tokio's `Command`](https://docs.rs/tokio/latest/tokio/process/struct.Command.html), Unix only), a signal to the negative pid reaches router and children together. Supervisor-crash coverage for grandchildren still rests on the EOF path, because `PR_SET_PDEATHSIG` does not propagate.
- **Either OS:** raise the supervisor's stop grace above the router's 10 s `stop-timeout`, or set `stop-timeout` below that grace, so graceful unload can finish.

### 6. Apple silicon: does `mlx_lm.server` offer anything comparable?

Version checked: mlx-lm **0.32.2**, released 2026-10-16 ([PyPI](https://pypi.org/pypi/mlx-lm/json), [releases](https://github.com/ml-explore/mlx-lm/releases)). It is started as `python -m mlx_lm.server` with a model, host and port.

| Question | Answer | Source |
| --- | --- | --- |
| Several models loaded at once in one server? | **No.** `ModelProvider` holds one `(model, adapter, draft)` key and one model object | [server.py:369-407](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L369-L407) |
| Switch by the request's `model` field? | **Yes.** `model` (default `"default_model"`, meaning the `--model` argument) is passed to `load()`; if the key differs, the server drops the current model, runs `gc.collect()` and `mx.clear_cache()`, then loads the requested one | [server.py:1301](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L1301), [server.py:477-484](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L477-L484), [server.py:410-423](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L410-L423) |
| What may `model` name? | "A string path to a local model or Hugging Face repo id"; no allowlist was found in `server.py` | [SERVER.md](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/SERVER.md), "Request Fields" |
| Memory cost | One model resident at a time, so no added memory. The cost is a full reload on every switch (time not measured; `[unverified]`), and requests for the other model wait behind it | same |
| Embeddings or rerank? | **No.** POST routes are `/v1/completions`, `/v1/chat/completions`, `/chat/completions`; GET routes are `/v1/models` and `/health` | [server.py:1239-1247](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L1239-L1247), [server.py:1787-1798](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L1787-L1798) |
| `/v1/models` content | Every MLX-format repo in the Hugging Face cache, then the `--model` argument appended last when it is an existing local path; not the loaded model. A status check that reads the first id therefore shows an arbitrary cached repo whenever the cache holds one | [server.py:1814-1862](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L1814-L1862) |
| Production stance | "The MLX LM server is not recommended for production as it only implements basic security checks" | [SERVER.md](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/SERVER.md), line 8 |

A second model beside MLX on an Apple-silicon node means a second server process with additive memory (for example 69.6 GB for Qwen3.5-122B-A10B 4-bit plus the second model; size from `docs/research/models-fleet-rental.md`). Serving several models per node is the separate Herd project's concern; for this plan an MLX node stays single-model and the embedder and reranker run elsewhere. Third-party MLX servers with multi-model support were not surveyed `[unverified]`.

## Options and trade-offs

### A. How a llama.cpp node gets several models (P5-04 scope for the llama.cpp engine)

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| A1. llama.cpp router mode under Herd | Herd's decision (separate project) | – |
| A2. Several managed servers per node under Herd | Herd's decision (separate project) | – |
| A3. `llama-swap` in front of plain `llama-server` processes ([repo](https://github.com/mostlygeek/llama-swap); MIT; release `v270` on 2026-11-05) | A config file, but a second binary to ship, supervise and explain; a supervisor still manages one process (the proxy). Not evaluated beyond repository metadata `[unverified]` | One more third-party component in the trust boundary |
| A4. One model per node; get "several models" from the set of endpoints through the gateway's route-by-task policy | 0 h in Herd. The embedder and reranker then need their own node or stay in process | The simplest form for this plan; does not demonstrate "each pinned to its GPUs" on one node, which the plan names for the 8-GPU rented node |

### B. Eviction policy on a node with a fixed model set

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| B1. No eviction: `--models-max` = number of models, no memory margin, `load-on-startup = true`, pinned `c` per model | Deterministic; sidesteps every open eviction and accounting issue; the VRAM budget is checked once by hand | Predictable latency (no cold loads after start); capacity is a planning exercise, which a buyer expects |
| B2. Count-based LRU (`--models-max` below the model count) | Free; exposes cold-load waits and the concurrency reports (#28774, #28829) | Unpredictable first-token latency |
| B3. `--models-memory-margin` | Nine days old at the time of writing; undercounts `mmproj` and draft models; needs `b12110` or later | Attractive later for mixed large and small models; not yet something to promise |

### C. GPU pinning per model

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| C1. `device = CUDAn` (and `tensor-split` for a model spanning GPUs) in each preset section | Supported today; names come from `--list-devices` | Visible in `GET /v1/models` (`status.preset`), so auditable |
| C2. `CUDA_VISIBLE_DEVICES` | Works only node-wide in router mode; per-model use needs several managed servers per node (A2) or A3 | The standard idiom for vLLM, so A2 would use it there |

### D. Readiness and status contract for a router node (SDD-00 node registry)

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| D1. Keep `/health` only | 0 h; reports Ready with nothing loaded | Misleading health in the endpoint view |
| D2. Poll `GET /v1/models`; node ready when all expected models are `loaded`; registry stores a list of `{id, aliases, status}` per node | 2–3 h `[estimate]`; one endpoint, no stream handling | Per-model state and failure (`failed`, `exit_code`) visible |
| D3. Subscribe to `GET /models/sse` | More code (reconnects); live load progress | Nicer UI; no extra guarantee over D2 |

### E. Guaranteeing children die with the router

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| E1. Rely on llama.cpp's stdin-EOF exit | 0 h; leaves the loading-child and hung-child gaps | Occasional stranded VRAM that needs a manual kill |
| E2. Job Object (Windows) plus process group (Linux) owned by the supervisor | A kill-on-close job on Windows; Linux about 1–2 h `[estimate]` | Deterministic cleanup on stop, and on a supervisor crash under Windows; "Stop frees the GPU" becomes testable |

### F. Which build to use for router mode

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| F1. An older build such as `b8702` | Router mode there prints "experimental", has no memory margin and predates the queue fix | Seven months old |
| F2. Pinned nightly `b12128` (or `b12110`, the build `v0.9.0` names) | One download per OS; all sources in this brief apply | A named build with a published attestation link in its release notes |
| F3. Track `master` | Router code changes weekly; flags and behavior drift between machines | Not reproducible |

## Recommended defaults

All PROPOSED, for Chad to accept or reject.

- **A (P5-04 scope): A1 for llama.cpp nodes; A2 separately for vLLM; both adopted or not in the separate Herd project.** Router mode delivers "several models pinned to GPUs on one node" for a two-GPU node and a Linux node. A2 remains the only route to two models on a vLLM node. If only A2 is cut, the rented node runs one vLLM model and the embedder and reranker sit on a llama.cpp router node. If P5-04 is cut, the embedder and reranker stay in process (the SDD-07 default below).
- **B: B1, no eviction.** Reason: every open stability and accounting issue found is on the eviction path.
- **C: C1, `device =` per section.** Reason: per-model environment variables do not exist.
- **D: D2.** Reason: `/health` no longer means "model loaded"; `/v1/models` already carries the per-model state the node registry needs.
- **E: E2.** Reason: the EOF mechanism does not cover a child that is still loading or hung, and a Windows stop is a hard kill.
- **F: F2, the same pinned tag on every llama.cpp node.** Reason: router behavior differs materially between `b8702`, `b11869` and `b12110`.
- **SDD-07:** keep the in-process embedder and reranker as the P2-05 default (`docs/research/retrieval-stack.md`); treat "served by a Herd router node" as an upgrade that becomes available if a Herd node offers a router endpoint, with a smoke test of `/v1/embeddings` and `/v1/rerank` through the router as its acceptance check.
- **SDD-00:** model a node as `{engine, base_url, models: [{id, aliases, kind: chat|embed|rerank, status}]}` rather than one model per node, so router nodes and single-model nodes share one shape.
- **MLX nodes:** stay single-model under MLX (Finding 6).

## Risks, gotchas and unknowns

- **Nothing here was run.** The preset in Finding 2, embeddings and rerank through the router, and the kill scenarios in Finding 5 are source readings. First build task: a 1–2 h smoke test on a single-GPU node with `b12128` (three models, three endpoints, then kill the router and watch `nvidia-smi`).
- **Churn.** `server.cpp` alone took router-related commits on 2026-07-27, 08-19 and 08-20 (two), the eviction-queue fix landed 2026-09-22, and the memory margin landed 2026-10-27 ([commit history](https://github.com/ggml-org/llama.cpp/commits/master/tools/server/server.cpp)). A pin is required; re-verify on every bump.
- **Cold-load latency.** The first request for an unloaded model blocks for the whole load; client and gateway timeouts must allow for it, or models must be `load-on-startup`.
- **`model` is now mandatory and exact.** Any client or test that sent a placeholder model name to single-model llama-server gets an error from a router. The gateway needs a name map.
- **Monitoring can load models.** GETs with `?model=` autoload unless `autoload=false`.
- **Auth.** With `--api-key`, `/v1/models` needs the key (only `/health` and `/v1/health` are public, [server-http.cpp:252-258](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-http.cpp#L252-L258)), so an unauthenticated status probe would read 401 as "not running". Children stay unauthenticated on loopback (#30349).
- **`--fit` default** can let one model take the VRAM planned for another; pin `c`.
- **Router flags on the command line flatten presets**; node-wide `--ctx-size`, `--n-gpu-layers` and `--threads` must not be passed to a router.
- **Default port.** A bare `llama-server` now listens on 9931, not 8080 ([common.h:632](https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h#L632)); harmless when the supervisor passes `--port`.
- **Unknowns.** Whether #28774 and #28829 are fixed at `b12128`; whether #18170 (long vision requests through the router on Windows) still reproduces; Vulkan device naming and memory reporting for a Vulkan node under router mode; whether `exit(1)` from the child's watcher thread always completes while GPU work is in flight; Qwen3-Reranker GGUF behavior on `/v1/rerank`; idle CPU on the Vulkan build (#27687 is ROCm); the hour estimates in options D2 and E2.

## Things that contradict the plan's assumptions

1. **P5-04 is budgeted as a Herd refactor for multi-model serving (24 h, Cut-first, Phase 5).** For the llama.cpp engine, upstream router mode already provides process-per-model, port allocation and `model`-field routing; whether Herd adopts it is the separate Herd project's decision.
2. **`docs/research/retrieval-stack.md` (bottom line 9) ties served embeddings and reranking to P5-04, that is to March 2027.** A llama.cpp router node could serve them earlier, but no earlier schedule line carries that work, and whether Herd offers a router endpoint is the separate Herd project's decision.
3. **A readiness contract that treats a 2xx on `/health` as "model loaded and serving" breaks in router mode.** `/health` answers 200 with no model loaded. Any SDD that reuses such a probe for a router node inherits a false Ready.
4. **HANDOFF.md §3 describes Herd as one OpenAI-compatible API per node, and the plan has each node running one model under one engine; the node registry is implicitly one model per node.** A router node exposes several models at one URL, so SDD-00's registry needs a model list per node.
5. **An older build such as `b8702` is not a sound base for router work**: it self-describes router mode as experimental and lacks the eviction-queue fix and memory accounting. This adds a concrete reason to move to the pinned tag before P5-04 or SDD-07 rely on it.

## Sources

All accessed 2026-11-05.

- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md — router flags (lines 230–234), "Using multiple models" (2017–2165), presets and precedence (2080–2137), memory-based unloading (2167–2199), `/models` status values (2201–2330), load, unload, SSE and download endpoints (2343–2515), sleeping on idle (2551–2557), `/metrics` needs `?model=` (1227)
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp — role detection, route table, router proxies, readiness order, shutdown and signal handlers, child watcher start
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp and `server-models.h` — spawn, reserved arguments, aliases, load and unload, validation errors, `/v1/models` and `/props` in router mode
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models-sched.cpp — capacity check, LRU victim choice, queue, memory limits
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp and `server-common.h` — child stdin watcher, `CHILD_ADDR`, exit command
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp and `server-http.cpp` — `/health` handler, embeddings and rerank guards, public endpoints, "Loading model" 503
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp, `common/preset.cpp`, `common/common.h` — flag definitions and help text, preset key mapping and rendering, defaults (port 9931, timeout 3600 s, `models_max` 4)
- https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h — Windows and POSIX spawn and terminate
- https://github.com/ggml-org/llama.cpp/blob/b12128/CMakeLists.txt — `LLAMA_SUBPROCESS` default and purpose
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/tests/unit/test_router.py — what upstream tests cover in router mode
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README-dev.md — router-to-child protocol, log forwarding
- https://raw.githubusercontent.com/ggml-org/llama.cpp/TAG/tools/server/server.cpp and `.../README.md` for TAG in b8702, b10000, b10250, b10375, b10700, b10874, b11000, b11500, b11869, b12110 — presence of the "experimental" log line and of the memory-margin flag per tag
- https://api.github.com/repos/ggml-org/llama.cpp/releases and `/releases/tags/<tag>` — tag dates, asset names, `v0.9.0` → `nightly-tag.txt` = `b12110`
- https://api.github.com/repos/ggml-org/llama.cpp/compare/85cc432e2c...b11869 (behind by 61) and `...b12110` (ahead by 180); `compare/ec18edfcba...b6153` (behind by 1,065) — which builds contain the memory margin and router mode
- https://github.com/ggml-org/llama.cpp/pull/17470 — router mode introduced, merged 2025-12-01, "experimental"
- https://github.com/ggml-org/llama.cpp/pull/21231 — `--models-memory-margin`, merged 2026-10-27
- https://github.com/ggml-org/llama.cpp/pull/29217 — router eviction race fix, merged 2026-09-22
- https://github.com/ggml-org/llama.cpp/commits/master/tools/server/server.cpp — commit dates for #26137, #26347, #27416, #27424
- https://github.com/ggml-org/llama.cpp/issues/28774, /28829, /29815, /31351, /25570, /30349, /29760, /27687, /18170, /29073 — the issues in Finding 4
- https://learn.microsoft.com/windows/win32/procthread/job-objects — child processes join the parent's job by default; kill-on-close
- https://learn.microsoft.com/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information — `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, breakaway flags
- https://learn.microsoft.com/windows/win32/procthread/terminating-a-process — terminating a process does not terminate its children
- https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html — the parent-death signal is cleared in a forked child
- https://docs.rs/tokio/latest/tokio/process/struct.Command.html — `process_group` (Unix), tokio 1.54.1
- https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py and `SERVER.md` — single-model provider, `model` field switching, routes, production note
- https://pypi.org/pypi/mlx-lm/json and https://api.github.com/repos/ml-explore/mlx-lm/releases — mlx-lm 0.32.2, 2026-10-16
- https://api.github.com/repos/mostlygeek/llama-swap and `/releases/latest` — MIT, `v270`, 2026-11-05
- Herd's documented behavior (interface level)
- `gpu-env-vllm.md`, `retrieval-stack.md` and `models-fleet-rental.md` — sibling briefs referenced for the pin and the model picks

## Verification log (2026-11-05)

Checked by opening each source on 2026-11-05. llama.cpp files were fetched at tag `b12128` from `raw.githubusercontent.com`; pull requests, issues, releases and compares through the GitHub API. Nothing was run except one read-only flag check of an older build.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| Tags and dates: `b12128` published 2026-11-05T14:03Z; `v0.9.0` (2026-11-04) has one asset, `nightly-tag.txt` = `b12110`; `b8702` 2026-04-08; `b12128` assets include win-cuda-12.4/13.4, ubuntu-cuda-12.8/13.4, ubuntu-vulkan and macos-arm64; release notes link an attestation | CONFIRMED | https://api.github.com/repos/ggml-org/llama.cpp/releases and `/releases/tags/<tag>`; https://github.com/ggml-org/llama.cpp/releases/download/v0.9.0/nightly-tag.txt | None |
| Sources at `b12128` equal `master` `45b6604b` except three `u8path` lines | CORRECTED | https://api.github.com/repos/ggml-org/llama.cpp/compare/b12128...45b6604b (28 commits; `server-models.cpp` +2/−2, `preset.cpp` +1/−1, `server-context.cpp` +51/−35) | Citation note now says `server-context.cpp` differs on `master` and that `master` has moved on (`b12129`) |
| A server given no model is a router; one child process per model on `127.0.0.1:<free port>`; routing by the `model` field; missing or unknown name is HTTP 400 | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L103-L111; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L312-L329 and #L1949-L1966; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L95-L100 | None |
| Router mode merged 2025-12-01 (PR #17470, "aims to be experimental"); memory margin merged 2026-10-27 (PR #21231); eviction-queue fix 2026-09-22 (PR #29217); `/models` behind the API key 2026-08-19 (PR #26347) | CONFIRMED | https://api.github.com/repos/ggml-org/llama.cpp/pulls/17470, /21231, /29217, /26347 (`merged_at`) | None |
| "router mode is experimental" log line present at `b8702` (line 315) and `b10000`, absent from `b10250`, `b11869`, `b12110`, `b12128`; `--models-memory-margin` absent through `b11869`, present from `b12110` | CONFIRMED | https://raw.githubusercontent.com/ggml-org/llama.cpp/TAG/tools/server/server.cpp and `README.md` for each tag; compare `b11869...85cc432e2c` (ahead 61) | None |
| Preset keys cover every server option; unknown key is a hard error; flag rendering; router strips host, port, alias, keys, TLS and `--models-*`; children get the router's environment only | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/common/preset.cpp#L37-L78, #L251-L262, #L325-L331; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L268-L286 and #L1232-L1235 | None |
| Per-model environment request #29073 "closed not planned", read as confirmation | CORRECTED | https://api.github.com/repos/ggml-org/llama.cpp/issues/29073/events (closed by `github-actions[bot]` after the stale label; only reply is from a contributor offering to implement it) | Bottom line 2 and the issue table now say the stale bot closed it and that it is not a maintainer rejection. The source still has no per-model environment |
| `/health` is 200 on a router before any model loads; single-model server answers 503 "Loading model" until loaded; only `/health` and `/v1/health` are public | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L557-L580; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-http.cpp#L252-L258 and #L308-L325; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L5728-L5739 | None |
| Router `/v1/models` lists every configured model in name order with a `status` object; six `status.value` strings | CORRECTED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.h#L52-L63 and #L180; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L2133-L2177 | Added the seventh value, `downloaded`. Readiness rule D2 is unchanged |
| `/models/sse` event names | CORRECTED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md?plain=1#L2392-L2466; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1545 | Added `model_remove` to the list |
| Defaults: `--models-max` 4 (0 = unlimited), margin 0, autoload on, `stop-timeout` 10 s, port 9931, timeout 3600 s; more startup models than `--models-max` is a startup error | CORRECTED | https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h#L632-L634 and #L700-L705; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L914-L917 (no guard for 0; other `models_max` uses test `<= 0`) | Defaults confirmed. Added that `--models-max 0` with any `load-on-startup` model also fails at startup (source reading, not run); supports B1's explicit count |
| `--reranking` sets `embedding` and pooling `rank`; `--embedding`, `--pooling`, `--device`, `--split-mode`, `--tensor-split`, `--main-gpu`, `--lora`, `--jinja` help text and lines; embeddings and rerank are proxied; no router test covers them | CORRECTED | https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp#L2264-L2274, #L2495-L2503, #L2689-L2695, #L2768-L2830, #L3465-L3479; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L195-L198 and #L511-L513; `test_router.py` has no "embedding" or "rerank" string | Fixed the `--parallel` help quote. Issue #29760 row now records the reporter's claim that the router needed `--reranking` and the unconditional route registration at `b12128`, tagged `[unverified]` until smoke-tested |
| Child cleanup: stdin watcher starts after the model loads; exit on EOF; force kill is `TerminateProcess` / `kill -9` on one process; no Job Object, process group, `setsid` or `PR_SET_PDEATHSIG`; Windows spawn is `CreateProcessW` with `CREATE_NO_WINDOW`; `b8702` uses `CreateProcessA` | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L672 and #L703-L705; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L2244-L2268; https://github.com/ggml-org/llama.cpp/blob/b12128/vendor/sheredom/subprocess.h#L1279-L1289 and #L2002-L2018 (text search of the four files); https://raw.githubusercontent.com/ggml-org/llama.cpp/b8702/vendor/sheredom/subprocess.h lines 738-743 | None |
| Job Object, process termination, `PR_SET_PDEATHSIG` and tokio `process_group` quotations; tokio 1.54.1 | CONFIRMED | https://learn.microsoft.com/windows/win32/procthread/job-objects; https://learn.microsoft.com/windows/win32/procthread/terminating-a-process; https://man7.org/linux/man-pages/man2/PR_SET_PDEATHSIG.2const.html; https://docs.rs/tokio/latest/tokio/process/struct.Command.html; https://crates.io/api/v1/crates/tokio | None |
| Issue states and contents: #28774, #28829, #29815, #31351, #25570, #30349, #29760, #27687, #18170; router proxy timeout follows `--timeout` at `b12128` | CONFIRMED | https://api.github.com/repos/ggml-org/llama.cpp/issues/<n> and `/comments`; https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-models.cpp#L1723-L1724 and #L2643-L2645 | None. Whether #28774, #28829 and #18170 are fixed at `b12128` stays `[unverified]`, as the brief already says |
| `mlx_lm.server` 0.32.2 (2026-10-16): one model in memory, switch by `model`, no embeddings or rerank route, not recommended for production; `/v1/models` lists cached repos | CORRECTED | https://pypi.org/pypi/mlx-lm/json; https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py#L369-L423, #L477-L484, #L1239-L1247, #L1787-L1798, #L1814-L1862; `SERVER.md` lines 7-8 and 120 | `/v1/models` row now says a local `--model` path is appended after the cached repos |
| vLLM cannot serve several models from one server (basis of "no for vLLM") | CONFIRMED | https://docs.vllm.ai/en/latest/usage/faq/ ("that is not currently supported") | None |
| `llama-swap`: MIT, release `v270` on 2026-11-05 | CONFIRMED | https://api.github.com/repos/mostlygeek/llama-swap and `/releases/latest` | None. Its behavior was not evaluated; option A3 stays `[unverified]` |
| Herd interface behavior | CONFIRMED | Herd's documented behavior | None |
| `b8702` lists the four router flags | CONFIRMED | The `b8702` source | None |
| P5-04 is 24 h, Cut-first, Phase 5; if P5-04 is cut the embedder and reranker stay on a llama.cpp router node | CORRECTED | The schedule: 24 h, Cut-first, depends on P3-04 and P2-06, 2027-03-09 to 03-14 | Recommendation A now states that cutting P5-04 leaves the in-process embedder and reranker |
| Router mode behavior on real hardware: three models behind one port, embeddings and rerank through the router, child cleanup on kill, a Vulkan node | UNVERIFIABLE | No source can establish it; the brief states nothing was run, and this check ran nothing | None. The 1–2 h smoke test on `b12128` remains the first build task and gates B1 and E2 |
| Hour estimates for D2 (2–3 h) and E2 Linux part (1–2 h) | UNVERIFIABLE | Estimates, not measurements | None; already tagged `[estimate]` |
