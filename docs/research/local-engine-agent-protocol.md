# Tool calling, structured output and concurrency on the engines Herd runs (llama.cpp, MLX) for the proposed models — research brief
_Feeds: SDD-10, SDD-00, SDD-13, SDD-14, SDD-15, SDD-09, SDD-16; also the separate Herd project (interface: node capability record). Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

**Method note.** Nothing in this brief was executed against a running server. Engine behavior is read from the source and docs at the exact tags (`llama.cpp` `b12128` and `b8702`, `mlx-lm` `v0.32.2`, `langchain-openai` `1.7.4`, `langchain` `1.4.9`) and from the models' published chat templates. Where a statement is a consequence of the code rather than a documented promise it is marked `[from source, not run]`. The conformance probe in Finding 7 is what turns these into measured facts per node. `b12128` is a rolling pre-release build. The latest stable release is `v0.9.0` (2026-11-04), built from the same commit as nightly `b12110`. The server, parser and README files this brief cites are byte-identical between `v0.9.0` and `b12128` (list in the verification log), so every `b12128` statement below also holds for `v0.9.0` / `b12110`.

## Bottom line

1. **The "native handler or Generic fallback" question no longer matches the code.** `docs/function-calling.md` is stale at both tags (it carries a maintainer TODO to update it). Both builds parse tool calls with a PEG parser generated from the chat template; the format enum has no Generic member. At **b12128** the Qwen3.8-27B, Qwen3.6-35B-A3B and Qwen3.5-122B-A10B templates all match the **specialized "Qwen3-Coder" handler** (format `peg-native`), added 2026-08-02. At **b8702** (2026-04-08) that handler does not exist; the same templates go through the differential auto-parser and miss at least nine later Qwen3 tool-call and reasoning fixes. Qwen2.5-Coder-7B-Instruct uses the auto-parser (JSON inside `<tool_call>`) on both builds.
2. **`tool_choice` on llama-server is a string only: `auto`, `none`, `required`.** The OpenAI object form that names a function is silently downgraded to `auto` with a log warning on both builds (open issue #30369, open PR #31564). `required` forbids finishing without a call but still allows unbounded text before it, so a request can run to `max_tokens` with no call. Always send `max_tokens` and treat `finish_reason: "length"` as a failure.
3. **`parallel_tool_calls` changed default between the two builds:** `false` at b8702, the template's detected capability at b12128. Send it explicitly on every request. Streamed tool-call deltas are OpenAI-shaped on both builds, and `stream_options.include_usage` produces a last chunk with `choices: []` and `usage`.
4. **`mlx_lm.server` v0.32.2 accepts `tools` and returns OpenAI-style `tool_calls`** (it infers the `qwen3_coder` parser from the Qwen3.5-122B-A10B template), honors `seed`, `chat_template_kwargs` and streamed usage, and batches concurrent requests. It has **no `response_format` / JSON-schema / grammar support, no `tool_choice`, no `parallel_tool_calls`**; unknown fields are ignored without an error (issue #1007 open since 2026-03-15; the maintainer declined an Outlines dependency in PR #845). Its default `max_tokens` is **512**, seeded requests are served one at a time, and a tool call that fails to parse is dropped while `finish_reason` still says `tool_calls`.
5. **Three engines, three reasoning conventions.** llama-server returns `reasoning_content`; `mlx_lm.server` returns `reasoning`; vLLM returns `reasoning` (renamed from `reasoning_content`). `ChatOpenAI` extracts none of them by design. The gateway needs its own thin model class to audit reasoning.
6. **Concurrency:** `--parallel` defaults to auto = **4 slots with a unified KV pool** on both builds. `--ctx-size` is the total pool: with `--kv-unified` every slot may use up to the whole pool but they share it; without it each slot gets `ctx / parallel`. A fifth request waits in an unbounded in-memory queue (no 429 or 503). A preset that gives four reviewer calls a known context is `--parallel 4 --ctx-size <4N> --no-kv-unified` (both builds) or `--parallel 4 --kv-unified-per-slot <N>` (b12128 only).
7. **LangChain:** current releases are `langchain` 1.4.9, `langgraph` 1.2.20, `langchain-openai` 1.7.4, `langchain-core` 1.7.6. `ChatOpenAI(base_url=...)` works against llama-server with four explicit settings (`use_responses_api=False`, `stream_usage=True`, a `timeout`, a `max_tokens`), `with_structured_output(method="json_schema")` for tool-less calls, and `tool_choice="any"` (sent as `required`) for forced tools. `method="function_calling"` must not be used: it sends a named `tool_choice`.
8. **Neither engine documents bit-reproducible output.** llama.cpp's server README says prompt caching "can cause nondeterministic results"; a user report describes temperature-0 tool-call flips on Qwen3.6-35B-A3B under Vulkan. The eval harness cannot treat a single differing run as model drift without a repeat policy.
9. **Apple Silicon alternative:** llama.cpp with Metal. Release b12128 ships `llama-b12128-bin-macos-arm64.tar.gz` (16.7 MB), which gives an Apple Silicon node the same protocol as llama.cpp nodes elsewhere. Costs: Herd would need to offer it on Apple Silicon, the GGUF is larger (Q4_K_M 76.5 GB against MLX 4-bit 69.6 GB), and generation is reported slower than MLX `[unverified: one blog measurement on a 9B model]`.
10. **Conformance probe:** seven chat requests in five checks (tool round trip, parallel call, JSON schema, seeded repeat, streamed usage) plus a capability preflight. Expected result at these versions: llama-server b12128 passes the four deterministic checks; `mlx_lm.server` v0.32.2 fails the JSON-schema check by design and is registered with `json_schema: false`.

## Findings

### 1. llama.cpp tool calling for the four proposed models at b12128 and b8702

**Builds.** `b12128` was published 2026-11-05 and `b8702` on 2026-04-08 ([release b12128](https://github.com/ggml-org/llama.cpp/releases/tag/b12128), [release b8702](https://github.com/ggml-org/llama.cpp/releases/tag/b8702)). `b12128` is flagged pre-release; the latest stable release is [`v0.9.0`](https://github.com/ggml-org/llama.cpp/releases/tag/v0.9.0) (2026-11-04), whose binaries are nightly [`b12110`](https://github.com/ggml-org/llama.cpp/releases/tag/b12110) at the same commit. `--jinja` is "default: enabled" at both ([README b12128](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md), [README b8702](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/README.md)), so the flag is redundant but harmless. The default `--port` changed from 8080 at b8702 to 9931 at b12128 (same READMEs); a supervisor that passes `--port` itself is unaffected, so only hand-launched servers and copied curl examples are affected.

**The documented taxonomy is stale.** [`docs/function-calling.md` at b12128](https://github.com/ggml-org/llama.cpp/blob/b12128/docs/function-calling.md) still lists "Native tool call formats" and a "Generic" fallback, and contains `<!-- TODO @ngxson : we should update this, since minja dependency has been removed -->`. It differs from the b8702 copy by five lines. The code says otherwise:

- The format enum is `CONTENT_ONLY`, `PEG_SIMPLE`, `PEG_NATIVE`, `PEG_GEMMA4` (plus `PEG_MINIMAX_M3` at b12128); there is no Generic format ([chat.h b12128 L241-L250](https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.h#L241-L250), [chat.h b8702 L147-L155](https://github.com/ggml-org/llama.cpp/blob/b8702/common/chat.h#L147-L155)).
- [`docs/autoparser.md`](https://github.com/ggml-org/llama.cpp/blob/b12128/docs/autoparser.md): "A few specialized templates are handled first ... then the auto-parser handles everything else". The auto-parser derives reasoning, content and tool-call markers by rendering the template with different inputs and diffing the results, then builds a PEG parser and a GBNF grammar.
- If analysis fails, the request fails with "Unable to generate parser for this template" instead of falling back ([chat.cpp b12128 L1577-L1609](https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp#L1577-L1609)).

**Which handler each model gets.** Template facts come from the official repositories and from the GGUF metadata the Hugging Face API exposes for the quantizations the models brief names.

| Model | Tool-call syntax in its template | b12128 | b8702 |
| --- | --- | --- | --- |
| Qwen3.8-27B | XML: `<tool_call>` / `<function=name>` / `<parameter=key>`; thinking on by default; `reasoning_effort` in `xhigh`, `medium`, `low` ([template](https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/chat_template.jinja)) | Specialized "Qwen3-Coder" handler, reasoning variant | Differential auto-parser (`TAG_WITH_TAGGED`); no Qwen3 handler exists |
| Qwen3.6-35B-A3B | Same XML syntax; `preserve_thinking` switch ([template](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/chat_template.jinja)) | Same handler | Auto-parser |
| Qwen3.5-122B-A10B | Same XML syntax ([template](https://huggingface.co/Qwen/Qwen3.5-122B-A10B/blob/main/chat_template.jinja)) | Same handler | Auto-parser |
| Qwen2.5-Coder-7B-Instruct | Hermes-style JSON object inside `<tool_call>`; no thinking ([tokenizer_config.json](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct/blob/main/tokenizer_config.json)) | Auto-parser (`JSON_NATIVE`); no specialized match | Auto-parser |

Evidence for the b12128 column: the detector returns the Qwen3-Coder initializer when the template source contains `<tool_call>`, `<function=` and `<parameter=` and does not contain the one-line variant; the comment reads "Qwen3-Coder XML tool calls, also used by Nemotron Nano 3, Qwen3.5 and StepFun-3.5-Flash" ([chat.cpp b12128 L1412-L1420](https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp#L1412-L1420)). All three official Qwen3.x templates contain the three markers (5, 5 and 3 occurrences in each template) and not the excluded string.

The GGUF-embedded templates in `unsloth/Qwen3.8-27B-GGUF`, `unsloth/Qwen3.6-35B-A3B-GGUF` and `unsloth/Qwen3.5-122B-A10B-GGUF` are **not identical** to the official ones but still contain the three markers ([HF API, `?expand[]=gguf`](https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF?expand[]=gguf)). Observed differences: the 3.8 file merges leading system messages and maps `reasoning_effort: "high"` to `xhigh`; the 3.6 and 3.8 files drop the "No user query found" exception, the 3.5 file keeps it.

Evidence for the b8702 column: its specialized list is Ministral 3, GPT-OSS, Functionary v3.2, Kimi K2, LFM2, LFM2.5, GigaChat v3 and Gemma 4 only ([chat.cpp b8702 L1860-L1920](https://github.com/ggml-org/llama.cpp/blob/b8702/common/chat.cpp#L1860-L1920)).

**What b8702 is missing for Qwen3.x.** Commits to `common/chat.cpp` and `common/parsers/qwen3-coder.cpp` after b8702 ([commit list](https://github.com/ggml-org/llama.cpp/commits/b12128/common/parsers/qwen3-coder.cpp)):

| Date | Change |
| --- | --- |
| 2026-05-04 | Auto-parser fixes for newline handling and forced tool calls ([#22654](https://github.com/ggml-org/llama.cpp/pull/22654)) |
| 2026-06-15 | "harden peg-native tool call parsing" (#24329) |
| 2026-08-02 | "add qwen3 specialized parser" ([#26252](https://github.com/ggml-org/llama.cpp/pull/26252)): accepts both `</think>` and `<tool_call>` as the end of reasoning because "Qwen 3 models may occasionally emit a `<tool_call>` after `<think>\n`"; accepts arguments in any order |
| 2026-08-11, 2026-08-25 | "tighten bare function parsing for Qwen models" (#26793); "scope qwen3-coder workarounds" (#27679) |
| 2026-09-13, 2026-09-16 | Complex argument types (#28742); force `\n</think>` at reasoning-budget end so the prompt cache is reused ([#28869](https://github.com/ggml-org/llama.cpp/pull/28869)) |
| 2026-10-28, 2026-10-31 | Stop reasoning and content before template separators (#30557); strip the think block with `reasoning_format: none` (#31380) |

Both builds define the `qwen35` and `qwen35moe` architectures ([llama-arch.cpp b8702](https://github.com/ggml-org/llama.cpp/blob/b8702/src/llama-arch.cpp)), but Qwen3.8-27B was released 2026-08-05, four months after b8702; whether its GGUF loads on b8702 was not tested `[unverified]`.

**Request features on `/v1/chat/completions`** (same server-level semantics for all four models; the handler decides enforcement).

| Feature | b12128 | b8702 | Source |
| --- | --- | --- | --- |
| `tool_choice: "auto"`, `"none"` | Yes | Yes | [chat.cpp L322-L333](https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp#L322-L333) |
| `tool_choice: "required"` | Accepted. The Qwen3 handler sets a minimum of one call and a non-lazy grammar, but content before the call is unbounded `[from source, not run]` | Accepted; enforcement through the auto-parser not established `[unverified]` | [qwen3-coder.cpp](https://github.com/ggml-org/llama.cpp/blob/b12128/common/parsers/qwen3-coder.cpp) |
| `tool_choice: {"type":"function","function":{"name":...}}` | **Silently becomes `auto`**; log line "Wrong type supplied for parameter 'tool_choice', using default value" | Same behavior; the log line adds "Expected 'string'" | [server-common.cpp L1360](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L1360), [server-common.h L45-L57](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.h#L45-L57), [issue #30369](https://github.com/ggml-org/llama.cpp/issues/30369) (open), [PR #31564](https://github.com/ggml-org/llama.cpp/pull/31564) (open, 2026-11-02) |
| `parallel_tool_calls` | Default = template capability `supports_parallel_tool_calls`; `true` allows repeated calls, `false` limits to one | Default `false` | [server-common.cpp b12128 L1447](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L1447), [b8702 L1015](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/server-common.cpp#L1015) |
| Streamed tool-call deltas | `delta.tool_calls[{index, id, type, function:{name, arguments}}]` with incremental `arguments`; `delta.reasoning_content` | Same shape | [server-chat.cpp b12128 L653-L681](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-chat.cpp#L653-L681) |
| `stream_options.include_usage` | Extra last chunk with `choices: []` and `usage`; a non-standard `timings` object is attached to the last chunk | Same | [server-task.cpp b12128 L454-L512](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-task.cpp#L454-L512), [b8702 L894-L906](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/server-task.cpp#L894-L906) |
| `response_format` `json_object` (optional `schema`) and `json_schema` | Yes | Yes | [server-common.cpp b12128 L1385-L1397](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L1385-L1397) |
| `logprobs` with tools and `stream` | Rejected: "logprobs is not supported with tools + stream" | Same | same file, L1536-L1539 |
| Custom `grammar` with tools | Rejected: "Cannot use custom grammar constraints with tools." | Same | same file, L1474-L1478 |

Caveats that follow from this:

- **`required` is weaker than OpenAI's.** In the Qwen3 handler the parser is reasoning, then content up to a tool-call start, then at least one tool call; nothing limits the content. User reports describe requests that "generate freely until `max_tokens` is exhausted" with `finish_reason: "length"` and no call on Qwen3.6-class templates ([#27217](https://github.com/ggml-org/llama.cpp/issues/27217), [#27767](https://github.com/ggml-org/llama.cpp/issues/27767)). Both were closed by the stale bot, not by a fix, so their status at b12128 is `[unverified]`.
- **`required` for Qwen2.5-Coder (`JSON_NATIVE`).** An open PR is titled "common: enforce required JSON_NATIVE tool calls" (#30173, updated 2026-10-10), which suggests enforcement is incomplete for that format `[unverified, PR title only]`.
- **Schema and tools in one request.** In the Qwen3 handler the response-format branch returns before the tool branch, so a request that carries both `response_format` and `tools` is constrained to the schema and cannot emit a tool call `[from source, not run]`.
- **Malformed output is an error, not text.** When the final output does not match the parser, the server throws "The model produced output that does not match the expected peg-native format" ([chat.cpp b12128 L1839-L1841](https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp#L1839-L1841)).
- **Template exceptions surface as request errors.** The official Qwen3.x templates raise "No user query found in messages." when no user message exists and "System message must be at the beginning." for a late system message; Qwen3.8 raises on a `reasoning_effort` outside `xhigh`, `medium`, `low`.
- **Capabilities are discoverable.** `GET /props` returns `chat_template`, `chat_template_caps`, `total_slots` and the per-slot `n_ctx` on both builds ([README b12128, `/props`](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md)). `supports_parallel_tool_calls` is set by rendering a message with two tool calls and checking that the template uses the second ([caps.cpp b12128](https://github.com/ggml-org/llama.cpp/blob/b12128/common/jinja/caps.cpp)); all four templates loop over every call, so the expected value is true `[from source, not run]`.

### 2. `mlx_lm.server` v0.32.2 on an Apple Silicon node

`mlx-lm` 0.32.2 was published 2026-10-16 and is the latest release; it requires Python 3.11+ and is MIT-licensed ([PyPI](https://pypi.org/project/mlx-lm/), [repository](https://github.com/ml-explore/mlx-lm)). [`SERVER.md`](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/SERVER.md) documents none of tools, seed or structured output, and says the server "is not recommended for production as it only implements basic security checks". The table below is from [`server.py`](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py) and [`tokenizer_utils.py`](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/tokenizer_utils.py).

| Capability | v0.32.2 | Evidence |
| --- | --- | --- |
| `tools` in the request | Yes; passed to the chat template. If the tokenizer has no tool-call markers a warning is logged and the request proceeds | `server.py` L636-L658 |
| `tool_calls` in the response | Yes: `{id, type: "function", function: {name, arguments: <JSON string>}}`; ids are UUID4; `finish_reason: "tool_calls"` | `server.py` L64-L101, L1670-L1671 |
| Parser for Qwen3.5-122B-A10B | `qwen3_coder`, inferred because the template contains `<tool_call>\n<function=`. The `mlx-community/Qwen3.5-122B-A10B-4bit` template is identical to the official one | `tokenizer_utils.py` L629-L672; [MLX repo template](https://huggingface.co/mlx-community/Qwen3.5-122B-A10B-4bit/blob/main/chat_template.jinja) |
| Streamed tool calls | Each call is emitted whole in one delta with an `index`; no incremental `arguments` | `server.py` L1627-L1661 |
| `tool_choice`, `parallel_tool_calls` | Not read; ignored without error | not present in `server.py` |
| `response_format`, JSON schema, grammar | **Not implemented; ignored without error** | not present in `server.py`; [issue #1007](https://github.com/ml-explore/mlx-lm/issues/1007) (open) |
| `seed` | Yes: `mx.random.seed(seed)` before generation; a seeded request is never batched | `server.py` L768-L773, L1063-L1064, L1329 |
| `chat_template_kwargs` per request; `--chat-template-args` at launch | Yes | `server.py` L651-L658, L1330 |
| `stream_options.include_usage` | Yes: a usage chunk before `data: [DONE]`; `usage.prompt_tokens_details.cached_tokens` is reported | `server.py` L1682-L1692 |
| More than one request at a time | Yes: continuous batching, `--decode-concurrency` 32 and `--prompt-concurrency` 8 by default. Batching is off for a request with a `seed`, with a draft model, or when `--kv-bits` is set | `server.py` L459-L471, L768-L773; `SERVER.md` |
| Default `max_tokens` | **512** (`--max-tokens`); `max_completion_tokens` is also read | `server.py` argument parser; L1307-L1311 |

Gaps that matter for agents:

- **Structured output.** Issue #1007 reports that passing `response_format` "returns an empty output (not even an error ...)"; a commenter on 2026-10-20 reports that `/v1/completions` "silently accepts and ignores a `grammar` constraint field" on 0.32.0. In [PR #845](https://github.com/ml-explore/mlx-lm/pull/845) the maintainer wrote "I don't think it makes sense to take outlines as a dependency here". No roadmap statement was found.
- **Dropped tool calls.** A tool call the parser cannot read is logged and skipped while `finish_reason` remains `tool_calls` (`server.py` L84-L101, L1670-L1671). [Issue #2019](https://github.com/ml-explore/mlx-lm/issues/2019) (open, 2026-10-29) describes the result: "not in `tool_calls`, not in `content`, `finish_reason` still reports `tool_calls`". A client must treat `finish_reason == "tool_calls"` with an empty list as a failed turn.
- **Defaults apply unless the launch or the request overrides them.** Without launch flags, `mlx_lm.server` runs with `max_tokens` 512 and thinking on, so every request should set both.

**Documented alternatives on Apple Silicon.**

| Alternative | What it gives | Cost |
| --- | --- | --- |
| llama.cpp with Metal | The full llama-server protocol of Finding 1 (schema, `required`, slots, `/props`). Prebuilt `llama-b12128-bin-macos-arm64.tar.gz`, 16.7 MB ([release](https://github.com/ggml-org/llama.cpp/releases/tag/b12128)); MIT | Needs Herd to offer llama.cpp on Apple Silicon, a change in the separate Herd project. Disk: Q4_K_M 76.5 GB against 69.6 GB. Speed: one secondary source reports MLX generating faster, 107.5 against 77.8 tokens/s for Qwen3.5 9B (4-bit) on an M3 Ultra ([terminalbytes](https://terminalbytes.com/ollama-vs-llama-cpp-vs-mlx-mac-2026/)); the page makes no long-prompt comparison. A blog measurement on a 9B model is not evidence for the 122B model `[unverified]`. No primary benchmark of Qwen3.5-122B-A10B on both engines was found |
| Keep `mlx_lm.server`; validate in the gateway | No engine change. Tool calls carry the structure; the gateway validates against the schema and retries | Unconstrained decoding: retries cost tokens; no guarantee |
| Third-party MLX server | `vllm-mlx` (Apache-2.0) advertises JSON-schema `response_format` and continuous batching ([wiki](https://github.com/waybarrios/vllm-mlx/wiki)); `mlx-openai-server` (MIT) | A second MLX engine for Herd to supervise; capabilities are search-level `[unverified]` |
| Out-of-tree Outlines wrapper around `mlx_lm.server` | Constrained JSON through a logits processor ([Outlines](https://github.com/dottxt-ai/outlines), Apache-2.0) | A user in issue #1007 reports that "the batching interaction is a real trap"; glue code to maintain |

### 3. Reasoning output and its control

**llama-server.**

| Control | Where | b12128 | b8702 |
| --- | --- | --- | --- |
| `--reasoning-format` `none`, `deepseek`, `deepseek-legacy` (default `auto`, which behaves as `deepseek`); `reasoning_format` per request | launch and request | Yes | Yes |
| `-rea, --reasoning` `on`, `off`, `auto` (sets the template's `enable_thinking`) | launch | Yes | Yes |
| `--chat-template-kwargs '{"enable_thinking":false}'`; `chat_template_kwargs` per request | launch and request | Yes | Yes |
| `--reasoning-budget N` ("-1 for unrestricted, 0 for immediate end, N>0 for token budget"), `--reasoning-budget-message` | launch | Yes | Yes |
| `thinking_budget_tokens` per request | request | Yes (also `reasoning_budget_tokens`) | Yes |
| `reasoning_effort` per request (`"none"` disables thinking; other values go to the template) | request | Yes | No handling found |
| `--reasoning-effort`, `--reasoning-preserve` | launch | Yes | No |

Sources: [README b12128](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md), [README b8702](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/README.md), [server-common.cpp b12128 L1469-L1531](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L1469-L1531), [common.h b12128 L428-L434](https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h#L428-L434).

With the default format, reasoning is returned in `message.reasoning_content` and in `delta.reasoning_content` while streaming; with `none` it stays inline in `content` as `<think>` text. The Qwen3.x templates open the assistant turn with `<think>\n` unless `enable_thinking` is false, in which case they emit an empty think block. Thinking is therefore **on by default** for all three Qwen3.x models.

Interaction with tools and schemas at b12128 `[from source, not run]`:

- **Tools.** The Qwen3 handler treats `\n</think>`, `</think>` and `<tool_call>` as reasoning end tags, so a call emitted straight out of the think block is parsed as a call.
- **JSON schema.** The grammar is an optional think block followed by schema-constrained JSON; the code comment reads "The answer must be bare JSON, so the think block is consumed even when it is not extracted". `content` is bare JSON whether or not reasoning is extracted (the `reasoning_format: none` case was fixed 2026-10-31, #31380).
- **Budget.** When the reasoning budget ends, the server forces `\n</think>` so later turns still hit the prompt cache (#28869).
- **Round trip.** All three templates re-render `reasoning_content` for assistant messages after the last user query. Qwen3.8 also re-renders it for older messages unless `preserve_thinking` is false; Qwen3.6 only when `preserve_thinking` is true; Qwen3.5 never. A client that drops `reasoning_content` (Finding 5) makes the templates render empty think blocks inside a multi-step tool loop.

At b8702 the same combinations run through the auto-parser without the fixes listed in Finding 1; their behavior was not established `[unverified]`.

**`mlx_lm.server`.** Reasoning is split out by a token state machine and returned as `message.reasoning` (or `delta.reasoning`), not `reasoning_content` (`server.py` L1510-L1513). Thinking defaults to on when the tokenizer has think tokens (`tokenizer_utils.py` L391-L395); it is switched per request with `chat_template_kwargs: {"enable_thinking": false}` or at launch with `--chat-template-args`. There is no reasoning budget parameter; `max_tokens` (default 512) covers reasoning and answer together.

**vLLM (for the gateway's normalizer).** The field is `reasoning`: "`reasoning` used to be called `reasoning_content`"; "tool calling only parses functions from the `content` field, not from the `reasoning`"; "Structured outputs apply from the first token, so constrained responses answer without reasoning"; the per-request limit is `thinking_token_budget` ([vLLM reasoning outputs](https://docs.vllm.ai/en/latest/features/reasoning_outputs.html)).

### 4. Slots, context and queueing in llama-server

- **Default `--parallel`.** "number of server slots (default: -1, -1 = auto)". Auto resolves to `n_parallel = 4` and `kv_unified = true` on both builds ([server.cpp b12128 L126-L131](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L126-L131), [b8702 L93-L97](https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/server.cpp#L93-L97)).
- **`--ctx-size` is the total.** In the core, `n_ctx_seq = n_ctx` when the KV buffer is unified, otherwise `n_ctx / n_seq_max` padded to a multiple of 256 ([llama-context.cpp b12128 L425-L437](https://github.com/ggml-org/llama.cpp/blob/b12128/src/llama-context.cpp#L425-L437)). Each slot's `n_ctx` is that per-sequence value.
- **`--kv-unified`** is "default: enabled if number of slots is auto". With an explicit `--parallel 4` and no `--kv-unified`, the pool is split: `-c 65536` gives four slots of 16,384. With unified KV each slot reports the whole pool as its limit, and what a request can actually use depends on what the other slots hold.
- **`--kv-unified-per-slot N`** (b12128 only): "context limit per parallel slot ... when set without -c/--ctx-size, the shared KV pool is sized to n_parallel*N" ([server.cpp b12128 L136-L144](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server.cpp#L136-L144)).
- **`--ctx-size` default is 0** ("loaded from model"; the Qwen3.x GGUFs declare 262,144) and **`--fit` is on by default** ("adjust unset arguments to fit in device memory", minimum context `--fit-ctx` 4096). An unset `-c` therefore yields whatever fits, not a known number.
- **A fifth request** is deferred: "if no slot is available, we defer this task for processing later" ([server-context.cpp b12128 L3040-L3042](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L3040-L3042)). The deferred queue is an in-memory deque with no size limit in the code read; no 429 or 503 is returned for completions. No server-side limit on queue wait was found: the request handler polls for its result once a second and stops only when the client disconnects ([server-context.cpp b12128 L46, L5404](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-context.cpp#L5404)). `--timeout` ("server read/write timeout in seconds", **3600 at b12128 and 600 at b8702**) is the HTTP socket timeout; whether it ever ends a queued request was not established `[unverified]`. Visibility: the `llamacpp:requests_deferred` gauge on `/metrics`, and `GET /slots?fail_on_no_slot=1`, which returns 503 when no slot is free.
- **Over-long requests** fail with "request (N tokens) exceeds the available context size" because context shift is "default: disabled".
- **Multi-GPU.** The default `--split-mode layer` places each layer's KV cache on the GPU that owns the layer; `tensor` mode is "EXPERIMENTAL", disables `--fit`, needs flash attention and an unquantized KV cache, and is new since b8702 ([multi-gpu.md](https://github.com/ggml-org/llama.cpp/blob/b12128/docs/multi-gpu.md)).

**Flags a preset needs for four reviewer calls with a known context on a CUDA node.** These are llama-server arguments; how Herd accepts them is the separate Herd project's concern.

```
--ctx-size 65536 --n-gpu-layers 999        # 4 x 16,384
--parallel 4 --no-kv-unified               # fixed 16,384 per slot on both builds
--fit off                                  # fail at load instead of shrinking or spilling to CPU
--split-mode layer                         # the default; stated for the audit record
--reasoning-format deepseek                # explicit; reasoning in reasoning_content
--alias qwen3.8-27b --metrics              # stable model id; deferred-request gauge
```

On b12128 the equivalent is `--parallel 4 --kv-unified-per-slot 16384` with `--ctx-size` unset. Whether 4 x 16,384 fits beside the 16.5 GB Q4_K_M weights in the GPU memory of a CUDA node was not measured `[unverified]`. The acceptance step is to start with `--fit off`, read the startup line `initializing, n_slots = 4, n_ctx_slot = <N>, kv_unified = 'false'` (b12128 wording; b8702 prints `initializing slots, n_slots = 4` and one `new slot, n_ctx = <N>` line per slot) and `/props`, and step the context down (4 x 8,192 = 32,768) until it loads.

### 5. LangChain chat-model class and documented incompatibilities

**Versions (PyPI, 2026-11-05):** `langchain` 1.4.9 (2026-11-04), `langgraph` 1.2.20 (2026-11-05), `langchain-openai` 1.7.4 (2026-11-04), `langchain-core` 1.7.6 (2026-11-05), `openai` 3.46.0; all need Python 3.10+.

**Class.** `ChatOpenAI` with `base_url` is the only first-party class that speaks chat completions to an arbitrary server, but its own docs put that outside its scope: "`ChatOpenAI` targets official OpenAI API specifications only. Non-standard response fields added by third-party providers (e.g., `reasoning_content`, `reasoning_details`) are **not** extracted or preserved. If you are pointing `base_url` at a provider such as OpenRouter, vLLM, or DeepSeek, use the corresponding provider-specific LangChain package instead" ([base.py 1.7.4](https://github.com/langchain-ai/langchain/blob/langchain-openai%3D%3D1.7.4/libs/partners/openai/langchain_openai/chat_models/base.py), [integration page](https://docs.langchain.com/oss/python/integrations/chat/openai)). No first-party package was found for llama-server or `mlx_lm.server`; `langchain-mlx` on PyPI is a 0.0.1 upload from 2025-11-29 with a placeholder description.

`ChatDeepSeek` (`langchain-deepseek` 1.1.1) shows the extension pattern: subclass `BaseChatOpenAI` and override `_create_chat_result` and `_convert_chunk_to_generation_chunk` to copy `reasoning_content` into `additional_kwargs` ([chat_models.py](https://github.com/langchain-ai/langchain/blob/master/libs/partners/deepseek/langchain_deepseek/chat_models.py)). It is not usable as-is because it rewrites `method="json_schema"` to `function_calling`. A gateway class should subclass `ChatOpenAI`, not `BaseChatOpenAI`: the base class's `with_structured_output` defaults to `method="function_calling"` (`base.py` 1.7.4 L2620-L2627), which sends a named `tool_choice`.

**Settings and what they avoid.**

| Setting | Default with `base_url` set | Why it must be explicit | Source (`base.py` 1.7.4) |
| --- | --- | --- | --- |
| `use_responses_api=False` | `None`; switches to `/v1/responses` when the model name starts with one of five OpenAI-only prefixes (`gpt-5-pro`, `gpt-5.2-pro`, `gpt-5.4-pro`, `gpt-5.5-pro`, `gpt-5.6-sol`) or contains `codex`, when it starts with `gpt-6` and the request carries tools, or when `reasoning`, `include`, `truncation`, `context_management`, `use_previous_response_id`, `output_version="responses/v1"` or a built-in tool is used | A collaborator on [#39320](https://github.com/langchain-ai/langchain/issues/39320) (2026-08-07): "generally we should move users to specify `use_responses_api` explicitly" | L767-L779, L2016-L2033, L4629-L4641 |
| `stream_usage=True` | Off: "enabled unless `openai_api_base` is set ... as many chat completions APIs do not support streaming token usage" | Both engines support it; without it streamed calls carry no token counts for the audit log | L896-L906 |
| `timeout=<seconds>` | `None`, which disables the SDK timeout ([#35597](https://github.com/langchain-ai/langchain/issues/35597), open, reconfirmed on 1.7.3) | A deferred llama-server request has no established server-side wait limit (Finding 4) | L886-L894 |
| `max_tokens=<n>` | Not sent. When set, `ChatOpenAI` sends it as `max_completion_tokens`, which llama-server (both builds) and `mlx_lm.server` read | `mlx_lm.server` defaults to 512; `required` on llama-server can run to the limit | L3853-L3856; Finding 1, Finding 2 |
| `seed`, `temperature` | Not sent | llama-server's default temperature is 0.80; `mlx_lm.server`'s is 0.0 | L922; READMEs |
| `extra_body={...}` | none | The documented channel for `chat_template_kwargs`, `cache_prompt`, `thinking_budget_tokens`, `id_slot`: "Do not use `model_kwargs` for custom parameters" | L1150-L1168 |
| `reasoning`, `reasoning_effort` | none | `reasoning` forces the Responses API; Qwen3.8's official template rejects any effort other than `xhigh`, `medium`, `low` | L2016-L2033; template |

**Structured output and tool choice.**

| LangChain call | What is sent | llama-server b12128 | `mlx_lm.server` 0.32.2 |
| --- | --- | --- | --- |
| `with_structured_output(schema)` (`ChatOpenAI` default `method="json_schema"`, L3886) | `response_format: {type: "json_schema", json_schema: {name, schema, strict}}` | Works (schema read from `json_schema.schema`) | Ignored; free text comes back |
| `with_structured_output(schema, method="function_calling")` | One tool, **named** `tool_choice`, `parallel_tool_calls: false` (L2793-L2811) | Named choice becomes `auto`; the call is not forced | `tool_choice` ignored |
| `bind_tools(tools, tool_choice="any")` | `tool_choice: "required"` (L2589-L2590) | Works with the `required` caveat | Ignored |
| `create_agent(..., response_format=Schema)` | Auto strategy: provider strategy only if the model profile declares structured output, otherwise a tool strategy with `tool_choice="any"` ([factory.py 1.4.9 L1409-L1419, L1475](https://github.com/langchain-ai/langchain/blob/langchain%3D%3D1.4.9/libs/langchain_v1/langchain/agents/factory.py)) | Tool strategy works. An explicit `ProviderStrategy` on an agent that also has tools sends schema and tools together, which blocks tool calls (Finding 1) | Neither is enforced |
| `bind_tools(..., strict=True)` | `strict: true` inside each function | The field is not read `[from source, not run]` | Not read |

**Other documented incompatibilities.**

- **Reasoning is dropped and not resent.** A request to preserve `reasoning_content` for OpenAI-compatible backends was closed as not planned ([#35901](https://github.com/langchain-ai/langchain/issues/35901)); a streaming variant is still open ([#38764](https://github.com/langchain-ai/langchain/issues/38764)).
- **Structured output over the Responses route fails on local servers** ([#38561](https://github.com/langchain-ai/langchain/issues/38561)): another reason to pin `use_responses_api=False`.
- **vLLM:** `parallel_tool_calls` defaults to true and `false` "ensures vLLM only returns zero or one tool call per request"; the "`user` parameter is ignored" ([online serving](https://docs.vllm.ai/en/latest/serving/online_serving/)). Named and `required` tool choice use the structured-outputs backend; under the response-template path "each tool call is emitted whole once its region parses" and a call that does not parse "is dropped" ([tool calling](https://docs.vllm.ai/en/latest/features/tool_calling.html)).
- **Tool-message content.** llama-server parses `content` as a string or an array of typed parts; how `mlx_lm.server` treats list-form tool content was not checked `[unverified]`. Send tool results as plain strings.
- **Usage chunk shape.** The llama-server usage chunk has `choices: []`, as OpenAI specifies, plus a `timings` object.

### 6. Reproducibility at temperature 0 with a fixed seed

**What is documented.**

| Engine | Statement | Source |
| --- | --- | --- |
| llama-server | `cache_prompt` (default `true`): "Because (depending on the backend) the logits are **not** guaranteed to be bit-for-bit identical for different batch sizes (prompt processing vs. token generation) enabling this option can cause nondeterministic results." | [README b12128](https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md); same text at b8702 |
| llama-server | `seed`: "Set the random number generator (RNG) seed. Default: `-1`, which is a random seed." No statement that a seed makes output reproducible | same |
| llama.cpp multi-GPU | No reproducibility statement. `tensor` split is experimental ("validate output quality before deploying"); CUDA peer-to-peer "may cause crashes or corrupted outputs on some motherboards or BIOS configurations" | [multi-gpu.md](https://github.com/ggml-org/llama.cpp/blob/b12128/docs/multi-gpu.md) |
| MLX / mlx-lm | No reproducibility statement found in `SERVER.md`. At temperature 0 the sampler is `argmax`, so the seed is unused; sending a seed still changes scheduling because seeded requests are not batched | [sample_utils.py](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/sample_utils.py), `server.py` L768-L773 |

**What users report (not maintainer-confirmed).**

- [llama.cpp #26817](https://github.com/ggml-org/llama.cpp/issues/26817) (closed by the stale bot): Qwen3.6-35B-A3B on Vulkan, `--parallel 2 --kv-unified`, temperature 0: "for prompts near the call/don't-call boundary, tool-call emission is nondeterministic at temperature 0 on this stack, in both cache modes, with direction flipping between runs and across restarts." This is a model and backend combination the plan proposes for an optional Vulkan node.
- [llama.cpp #28368](https://github.com/ggml-org/llama.cpp/issues/28368) (closed by the stale bot): on a CPU build, toggling only `cache_prompt` changed a top-2 log-probability margin from 0.131 to 0.866 for an identical context.
- Open nondeterminism issues exist for other Vulkan and ROCm paths ([#31560](https://github.com/ggml-org/llama.cpp/issues/31560), [#30175](https://github.com/ggml-org/llama.cpp/issues/30175)). No issue specific to a CUDA model split across several GPUs was found.
- [mlx-lm #1423](https://github.com/ml-explore/mlx-lm/issues/1423) (open): speculative decoding diverges from non-speculative output at temperature 0.

**Settings that change the computation path, and so may change output.**

| Setting | Effect |
| --- | --- |
| `cache_prompt` (request); `--cache-prompt` (launch) | A reused prefix means a different batch composition from a cold prefill (documented) |
| Slot reuse: `id_slot`, `--slot-prompt-similarity` (default 0.10), `--cache-reuse`, `--cache-ram`, idle-slot caching | Decide which cached state a request lands on |
| `--parallel` > 1 with continuous batching (default on) | Other requests share the batch; batch size varies run to run |
| `--batch-size` (2048), `--ubatch-size` (512) | Change how a prompt is chunked |
| `--split-mode`, `--tensor-split`, `--device`, `-ngl`, `--fit` | Change which device computes what; `--fit` can change the split between launches |
| KV quantization (`-ctk`, `-ctv`), `--flash-attn`, quantization file, build tag, driver version | Change kernels and precision |
| MLX: `seed` present or absent, `--kv-bits`, a draft model, concurrent load | Switch between batched and single-stream generation |

### 7. Smallest conformance probe

Purpose: prove a node is usable by the gateway, and record what it cannot do. Run it after P1-02 on the first inference node and before P3-03 on every node. Every request sets `temperature: 0`, `max_tokens`, and the node's model id.

**Preflight (no tokens).** `GET /v1/models` returns 200 and the expected id. llama-server only: `GET /props` gives `build_info`, `total_slots`, the slot `n_ctx`, and `chat_template_caps` with `supports_tool_calls: true`; record a SHA-256 of `chat_template`. `mlx_lm.server` has no `/props`; record `system_fingerprint` from the first response (it encodes the mlx-lm and mlx versions).

Shared tool definition: `get_layer_crs(layer: string, required)`.

| ID | Requests | Pass when |
| --- | --- | --- |
| C1 tool round trip (2 requests) | (a) user: "Which CRS does layer 'parcels' use? Call the tool." with `tools`, `tool_choice: "auto"`, `parallel_tool_calls: false`, `max_tokens: 1024`. (b) the same messages plus the returned assistant message and `{"role":"tool","tool_call_id":<id>,"content":"EPSG:2236"}` | (a) `finish_reason == "tool_calls"`; exactly one call; `function.name == "get_layer_crs"`; `json.loads(arguments) == {"layer":"parcels"}`; `content` contains neither `<tool_call>` nor `<think>`. (b) `finish_reason == "stop"`; no `tool_calls`; `content` contains `2236` |
| C2 parallel call (1) | user: "Get the CRS of 'parcels' and of 'roads' in one step." with `parallel_tool_calls: true`, `max_tokens: 1024` | Two calls with distinct ids and `layer` values `parcels` and `roads`. llama-server: required. `mlx_lm.server`: record the outcome as `parallel_tool_calls: true` or `false`; the field cannot be controlled there |
| C3 JSON schema (1) | No tools. `response_format: {"type":"json_schema","json_schema":{"name":"finding","strict":true,"schema":{"type":"object","properties":{"severity":{"enum":["info","warn","error"]},"line":{"type":"integer"},"message":{"type":"string"}},"required":["severity","line","message"],"additionalProperties":false}}}`; user asks for one finding about a given line; `max_tokens: 512` | `finish_reason == "stop"`; `content` parses as JSON and validates against the schema; no code fence, no think text. **Expected to fail on `mlx_lm.server` 0.32.2**; the node is then registered with `json_schema: false` |
| C4 seeded repeat (2) | The C3 prompt without `response_format`, sent twice with `seed: 42`, `max_tokens: 256`, thinking off (`chat_template_kwargs: {"enable_thinking": false}`), and on llama-server `cache_prompt: false` | Both `content` strings are byte-equal. A mismatch does not reject the node: record `repeatable: false` so the eval harness applies its repeat policy |
| C5 streamed usage (1) | The C1(a) request with `stream: true`, `stream_options: {"include_usage": true}` | Lines are `data: {json}` and end with `data: [DONE]`; one chunk has a non-null `finish_reason`; one chunk has `usage.prompt_tokens > 0` and `usage.completion_tokens > 0`; the concatenated `tool_calls[0].function.arguments` fragments parse to `{"layer":"parcels"}` (llama-server sends fragments, `mlx_lm.server` sends the call whole) |

Recommended additions (not in the minimum): **C6 reasoning separation**: with thinking on, the reasoning text is in `reasoning_content` (llama-server) or `reasoning` (`mlx_lm.server`) and `content` has no `<think>`. **C7 queueing**: `total_slots + 1` concurrent short requests all return 200.

Expected results at the versions in scope `[from source, not run]`:

| Check | llama-server b12128 | llama-server b8702 | `mlx_lm.server` 0.32.2 |
| --- | --- | --- | --- |
| C1 | pass | not established | pass |
| C2 | pass | not established | model-dependent, not controllable |
| C3 | pass | schema enforced; interaction with thinking not established | **fail by design** |
| C4 | not guaranteed | not guaranteed | not guaranteed |
| C5 | pass | pass | pass |

The probe's output is a small JSON capability record per node (`tools`, `tool_choice_required`, `named_tool_choice`, `parallel_tool_calls`, `json_schema`, `reasoning_field`, `stream_usage`, `repeatable`, `total_slots`, `slot_n_ctx`, engine, build, template hash). The gateway's routing policy and the audit log can both read it.

## Options and trade-offs

**A. llama.cpp build for agent work**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| Pin the stable release `v0.9.0` (binaries: nightly `b12110`) on every llama.cpp node | One behavior to test; Qwen3 handler and fixes present (cited server and parser files byte-identical to b12128); prebuilt binaries exist for Windows CUDA, Ubuntu Vulkan and macOS arm64. The Windows CUDA assets are built against CUDA 12.4 and 13.4; which one suits a given GPU generation is for the Herd project to confirm `[unverified]` | A named stable release in the audit record |
| Pin b12128 on every llama.cpp node | Same protocol behavior as `v0.9.0` (18 commits later, none touching the cited server or parser files); same asset set | A named, reproducible build, but a same-day rolling pre-release |
| Use the older b8702 build | No work now | Tool calls for Qwen3.x run through an older parser; `parallel_tool_calls` default differs; not defensible |
| Track the latest tag | Gets named `tool_choice` if PR #31564 merges | Behavior changes under the buyer; request and server defaults already changed between the two builds studied |

**B. MLX node protocol gap**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| Keep `mlx_lm.server`; route by capability | No Herd change; an MLX node serves steps that need no schema-bound output (for example long-context reasoning); schema-bound steps go to llama.cpp nodes | Honest: the capability record shows which node may serve which step |
| Add llama.cpp (Metal) as a second Apple Silicon engine in Herd | Unbudgeted engine-selection work in Herd; larger GGUF | Uniform protocol on every node; loses the multi-engine contrast |
| Third-party MLX server | A new engine to supervise and test | An extra dependency to vet |

**C. How the gateway gets structured output**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| `response_format` JSON schema for tool-less steps | One line with `with_structured_output(method="json_schema")`; grammar-enforced on llama.cpp and vLLM | Strongest guarantee; not available on MLX |
| Forced tool (`tool_choice="any"`, sent as `required`) | Works with `create_agent`; needs `max_tokens` and a `length` check | Weaker than it looks on llama.cpp (unbounded preamble) |
| Prompt, validate with Pydantic, bounded retry | Works on every engine; a few lines of code | Auditable (each retry is logged); costs tokens |

**D. LangChain model class**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| `ChatOpenAI` with the explicit settings | Zero code; reasoning text is lost | The audit trail lacks the model's reasoning |
| Thin subclass of `ChatOpenAI` (the `ChatDeepSeek` pattern) that copies `reasoning_content` or `reasoning` into `additional_kwargs` and pins the settings | A small class plus tests; rides `langchain-openai` minor releases | Reasoning captured and normalized across engines |
| LiteLLM (`langchain-litellm` 0.11.2, or the proxy) | Another moving part (`litellm` 1.108.0 was released 2026-11-04) | An extra component to vet |

**E. Slot and context layout for concurrent reviewers**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| Fixed slices: `--parallel 4 --no-kv-unified`, `-c 4N` | Works on both builds; each call has the same limit every time | Predictable failures (a request is too long or it is not) |
| Unified pool (the default) | Nothing to set; one long call can borrow | Whether a call fits depends on its neighbors; hard to explain in an audit |
| Unified with `--kv-unified-per-slot N` | b12128 only | Same predictability as fixed slices |

**F. Thinking policy**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| Per step: off for schema-bound and tool-selection steps, on with a budget for analysis steps | One `extra_body` per step type | Bounded latency; fewer `length` failures |
| Always on, unbounded (the template default) | Nothing to set | Slow; MLX's 512-token default can be spent before any answer |
| Always off | Simplest, most repeatable | Gives up quality on the reasoning model an MLX node serves |

**G. Where the probe lives**

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| A `pytest` module in the gateway repo that takes a base URL and writes the capability JSON | Reused as the gateway's node-registration check and in CI against a stub | An evidence file per node |
| A Herd diagnostic check | More Herd work in a phase that is already over budget | Visible in Herd |
| Manual curl checklist | Fastest today; not repeatable | No record |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| A. Build | Pin the stable release `v0.9.0` (binaries: nightly `b12110`) on every llama.cpp node; move to a later build only for a named fix; record the build in the node capability record | A stable release with the Qwen3 handler whose cited server and parser files are byte-identical to b12128; prebuilt assets exist. b12128 itself is a rolling pre-release published the day this brief was written |
| B. MLX | Keep `mlx_lm.server`; route by capability; ask the Herd project for MLX launch settings covering `--max-tokens` and `--chat-template-args` | No unbudgeted Herd work; steps routed to an MLX node do not need schema-bound output |
| C. Structured output | JSON schema for tool-less steps on llama.cpp and vLLM; validate-and-retry (at most 2) as the universal fallback; never `method="function_calling"` | Named `tool_choice` is not honored by llama-server |
| D. Model class | A thin `ChatOpenAI` subclass in the gateway with `use_responses_api=False`, `stream_usage=True`, `timeout`, `max_tokens` and reasoning capture | LangChain will not preserve reasoning; the audit trail needs it |
| E. Slots | `--parallel 4 --no-kv-unified` with `--ctx-size` = 4 x per-call context, `--fit off` | Same flags on both builds; a known per-call limit |
| F. Thinking | Off for schema and tool-selection steps; on with `thinking_budget_tokens` for analysis | Removes the two failure modes found (run to `length`, 512-token cap) |
| Request hygiene | Every request sets `max_tokens`, `temperature`, `parallel_tool_calls`; the gateway caps concurrency per node at `total_slots` | The server queue is unbounded and defaults differ per build and engine |
| Reproducibility for evals | An eval preset: `--parallel 1`, `cache_prompt: false`, fixed `seed`, fixed build, quantization and split; the C4 result stored with every eval run | Removes the one documented source of nondeterminism; the rest is measured |
| G. Probe | A `pytest` module in the private platform repository, first run by hand after P1-02 | Reusable; produces the capability record |
| Node capability record (interface) | Each endpoint reports, per model, the build, tool-call handling, reasoning field, JSON-schema support and parallel-tool-call default the gateway needs; how Herd provides it is the separate Herd project's concern | Findings 1 to 3 show each differs per model, engine and build; an unset `--ctx-size` makes context unpredictable |

## Risks, gotchas and unknowns

- **Nothing here was run.** Every `[from source, not run]` item should be confirmed by the probe on the first node before an SDD treats it as fact.
- **`required` can spend the whole token budget** and return prose. Set `max_tokens`; treat `length` as failure; do not use `required` as a guarantee.
- **Named `tool_choice` fails silently** (HTTP 200, no call). Any third-party agent or LangChain path that sends it will appear to work. PR #31564 may change this after b12128.
- **`mlx_lm.server` fails silently in three ways:** ignored `response_format`, ignored `tool_choice`, and dropped unparseable tool calls with `finish_reason: "tool_calls"`.
- **The 512-token default on an MLX node** truncates answers and can cut a thinking model off before it answers.
- **Template variants.** Official and unsloth GGUF templates differ. Only the unsloth GGUF repositories were checked; record the template hash per node. A sub-agent call with no user message fails on the official Qwen3.x templates and on the unsloth Qwen3.5 GGUF.
- **Schema plus tools in one request** blocks tool calls on the Qwen3 handler; keep them in separate steps.
- **An unbounded queue and no client timeout by default** combine into hangs under load; the gateway must own the semaphore.
- **A distribution-packaged llama.cpp may be too old for the proposed models.** Some current Linux distributions package builds as old as b5904/b6153. b6153 has no `qwen35` architecture, and `--jinja` is "default: disabled" there ([llama-arch.cpp b6153](https://github.com/ggml-org/llama.cpp/blob/b6153/src/llama-arch.cpp), [arg.cpp b6153](https://github.com/ggml-org/llama.cpp/blob/b6153/common/arg.cpp)). Every llama.cpp node needs a current build (`v0.9.0` / `b12110` or later); whether the prebuilt `ubuntu-vulkan-x64` binary runs on other distributions is `[unverified]`.
- **Qwen2.5-Coder-7B is the FIM model, not a tool caller.** Its template supports tools, but `required` enforcement for its format may be incomplete; do not route agent steps to it.
- **Unknowns:** memory headroom for 4 x 16,384 context with Qwen3.8-27B Q4_K_M on a CUDA node; whether b8702 loads a Qwen3.8 GGUF; the `supports_parallel_tool_calls` value each node actually reports; run-to-run variance for a CUDA model split across GPUs; MLX batched against single-stream variance; a primary MLX-against-Metal benchmark for a 122B model; the merge state of LangChain PRs #35411 and #38825 (the 1.7.4 source still says reasoning fields are not extracted); vLLM behavior beyond the documented points (the `gpu-env-vllm` brief owns vLLM).

## Things that contradict the plan's assumptions

1. **"OpenAI-compatible API" is not one protocol** (HANDOFF.md §3, Herd row). The two engines in scope (llama.cpp and MLX) differ on JSON-schema output, `tool_choice`, `parallel_tool_calls`, the reasoning field name, streamed tool-call granularity, default `max_tokens` and default temperature. A gateway that treats nodes as interchangeable will get silent failures on an MLX node. SDD-00 needs a node capability contract.
2. **`docs/research/models-fleet-rental.md:102` repeats llama.cpp's stale handler list** (native handlers for Qwen 2.5 and others, Generic for the rest). At b12128 and b8702 no Generic handler exists, and the proposed Qwen3.x models have a specialized handler at b12128. Line 103 of that brief left mlx-lm tool parsing unverified; it is now established (Finding 2).
3. **The older b8702 build is not a usable baseline for agent work.** It predates the Qwen3 handler and Qwen3.8-27B itself. The gateway (P3-03) depends in practice on P1-02 pinning a build that has the Qwen3 handler (`v0.9.0` / `b12110` or later), although the workbook lists P3-03's dependency as P2-04 only.
4. **`mlx_lm.server` without generation or template flags caps output at 512 tokens**, so an MLX node serving long-context reasoning runs with that cap unless every client sets `max_tokens`. No workbook line covers MLX launch flags.
5. **"Numerical drift = fail" assumes repeatable inference** (HANDOFF.md §3, eval harness). Neither engine documents it, and there is a user report of temperature-0 tool-call flips on a model and backend the plan proposes for an optional Vulkan node. SDD-09's 16 h must include a repeat policy, or the gate can fail on noise.
6. **The four parallel reviewers** (`docs/research/prbot-testgen.md:135`, `:431`) do get four slots by default, but the slots share one context pool, and an unset `--ctx-size` means "whatever fits". A preset is required.
7. **`ChatOpenAI` with `base_url` is outside the scope LangChain supports**, by its own documentation. The plan's LangGraph gateway needs a small model class of its own. Unbudgeted; estimated 2 h (a judgment, not a measurement).
8. **`GAP`: the conformance probe has no workbook line.** Estimated 4 h (script, capability record, first run on each node; a judgment, not a measurement). It could be absorbed into P3-03 (30 h) or run in part during P1-02.

## Sources

All accessed 2026-11-05.

Repository files (read-only):
- workspace `HANDOFF.md` — architecture, inference endpoints, schedule.
- Herd interface notes — an OpenAI-compatible endpoint per node.
- `docs/research/models-fleet-rental.md:33, 102-103, 111-117` — proposed models and sizes; the statements this brief corrects.
- `docs/research/prbot-testgen.md:135, 431` — four parallel reviewers.

llama.cpp (tags `b12128`, `b8702`, `b6153`):
- https://github.com/ggml-org/llama.cpp/releases/tag/b12128 and https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b12128 — publish date, asset list (macOS arm64, Windows CUDA, Ubuntu Vulkan). https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b8702 — publish date. https://github.com/ggml-org/llama.cpp/releases/tag/v0.9.0 and https://github.com/ggml-org/llama.cpp/releases/tag/b12110 — latest stable release and its nightly binaries (added by the fact-checker).
- https://github.com/ggml-org/llama.cpp/blob/b12128/docs/function-calling.md (and the `b8702` copy) — stale handler list, TODO, `parallel_tool_calls` note.
- https://github.com/ggml-org/llama.cpp/blob/b12128/docs/autoparser.md — auto-parser design, specialized handlers first, workarounds.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp and https://github.com/ggml-org/llama.cpp/blob/b8702/common/chat.cpp — specialized template detection, `tool_choice` parsing, apply path, parse-failure error.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.h, https://github.com/ggml-org/llama.cpp/blob/b8702/common/chat.h, https://github.com/ggml-org/llama.cpp/blob/b12128/common/common.h — format and reasoning enums.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/parsers/qwen3-coder.cpp — Qwen3 handler: reasoning end tags, `required`, parallel calls, schema branch.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/jinja/caps.cpp — template capability detection.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat-diff-analyzer.cpp (and `b8702`) — workarounds.
- https://github.com/ggml-org/llama.cpp/tree/b12128/tools/server — `server-common.cpp`, `server-common.h`, `server-chat.cpp`, `server-task.cpp`, `server-schema.cpp`, `server.cpp`, `server-context.cpp`, `server-queue.cpp`; and https://github.com/ggml-org/llama.cpp/tree/b8702/tools/server — `server-common.cpp`, `server-task.cpp`, `server.cpp`, `server-context.cpp`, `server-queue.cpp`: request parsing, defaults, streaming chunks, slots, deferral.
- https://github.com/ggml-org/llama.cpp/blob/b12128/src/llama-context.cpp (and `b8702`) — per-sequence context. https://github.com/ggml-org/llama.cpp/blob/b12128/src/llama-arch.cpp, the `b8702` copy and https://github.com/ggml-org/llama.cpp/blob/b6153/src/llama-arch.cpp — Qwen architectures.
- https://github.com/ggml-org/llama.cpp/blob/b12128/common/arg.cpp, https://github.com/ggml-org/llama.cpp/blob/b6153/common/arg.cpp — flag definitions and defaults.
- https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/README.md and https://github.com/ggml-org/llama.cpp/blob/b8702/tools/server/README.md — flags, request options, `cache_prompt` statement, `/props`, `/slots`, metrics.
- https://github.com/ggml-org/llama.cpp/blob/b12128/docs/multi-gpu.md — split modes.
- https://api.github.com/repos/ggml-org/llama.cpp/commits?path=common/parsers/qwen3-coder.cpp&sha=b12128 and the same query for `common/chat.cpp` — dated commit list.
- Pull requests: https://github.com/ggml-org/llama.cpp/pull/26252, https://github.com/ggml-org/llama.cpp/pull/22654, https://github.com/ggml-org/llama.cpp/pull/28869, https://github.com/ggml-org/llama.cpp/pull/31380, https://github.com/ggml-org/llama.cpp/pull/31564.
- Issues: https://github.com/ggml-org/llama.cpp/issues/30369, https://github.com/ggml-org/llama.cpp/issues/27217, https://github.com/ggml-org/llama.cpp/issues/27767, https://github.com/ggml-org/llama.cpp/issues/26817, https://github.com/ggml-org/llama.cpp/issues/28368, https://github.com/ggml-org/llama.cpp/issues/31560, https://github.com/ggml-org/llama.cpp/issues/30175; the title of PR #30173 from the GitHub search API.

Model templates:
- https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/chat_template.jinja, https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/chat_template.jinja, https://huggingface.co/Qwen/Qwen3.5-122B-A10B/blob/main/chat_template.jinja, https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct/blob/main/tokenizer_config.json — official templates.
- https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF?expand[]=gguf and the same query for `unsloth/Qwen3.6-35B-A3B-GGUF`, `unsloth/Qwen3.5-122B-A10B-GGUF`, `Qwen/Qwen2.5-Coder-7B-Instruct-GGUF` — GGUF-embedded templates, architecture, context length.
- https://huggingface.co/mlx-community/Qwen3.5-122B-A10B-4bit/blob/main/chat_template.jinja — MLX conversion template.

mlx-lm (`v0.32.2`):
- https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/SERVER.md, https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py, https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/tokenizer_utils.py, https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/tool_parsers/qwen3_coder.py, https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/sample_utils.py — server behavior.
- https://pypi.org/pypi/mlx-lm/json, https://api.github.com/repos/ml-explore/mlx-lm/releases — version and dates.
- https://github.com/ml-explore/mlx-lm/issues/1007, https://github.com/ml-explore/mlx-lm/issues/852, https://github.com/ml-explore/mlx-lm/pull/845, https://github.com/ml-explore/mlx-lm/issues/2019, https://github.com/ml-explore/mlx-lm/issues/1423; titles of #1245 and #1331 from the GitHub search API — structured output, dropped tool calls, seed.

LangChain:
- https://pypi.org/pypi/langchain/json and the same endpoint for `langgraph`, `langchain-openai`, `langchain-core`, `openai`, `langchain-deepseek`, `langchain-mlx`, `langchain-litellm`, `litellm` — versions and dates.
- https://github.com/langchain-ai/langchain/blob/langchain-openai%3D%3D1.7.4/libs/partners/openai/langchain_openai/chat_models/base.py — API-scope warning, `base_url`, `stream_usage`, `use_responses_api`, `with_structured_output`, `bind_tools`.
- https://github.com/langchain-ai/langchain/blob/langchain%3D%3D1.4.9/libs/langchain_v1/langchain/agents/factory.py — structured-output strategy selection.
- https://github.com/langchain-ai/langchain/blob/master/libs/partners/deepseek/langchain_deepseek/chat_models.py — subclass pattern for `reasoning_content`.
- https://docs.langchain.com/oss/python/integrations/chat/openai — API scope, Responses routing, `stream_usage`.
- https://github.com/langchain-ai/langchain/issues/39320, https://github.com/langchain-ai/langchain/issues/35901, https://github.com/langchain-ai/langchain/issues/38764, https://github.com/langchain-ai/langchain/issues/38561, https://github.com/langchain-ai/langchain/issues/35597 — documented incompatibilities.

vLLM and others:
- https://docs.vllm.ai/en/latest/features/tool_calling.html, https://docs.vllm.ai/en/latest/features/reasoning_outputs.html, https://docs.vllm.ai/en/latest/serving/online_serving/ — tool choice, `reasoning` field, `parallel_tool_calls`.
- https://github.com/waybarrios/vllm-mlx/wiki (via search summary), https://api.github.com/repos/waybarrios/vllm-mlx, https://api.github.com/repos/cubist38/mlx-openai-server, https://api.github.com/repos/dottxt-ai/outlines — alternatives and licenses.
- https://terminalbytes.com/ollama-vs-llama-cpp-vs-mlx-mac-2026/ — MLX against llama.cpp generation speed on a 9B model (opened by the fact-checker; a blog, not a primary benchmark; no long-prompt comparison).
- https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/ — checked: contains MLX numbers only, no same-machine llama.cpp comparison.

## Verification log (2026-11-05)

Method: every row was checked against a source opened on 2026-11-05 (raw files at the named git tags, the GitHub and PyPI JSON APIs, Hugging Face raw files and API, vendor documentation pages, and Herd interface notes). Nothing was run against a live server, so every `[from source, not run]` tag in the brief still stands. `CONFIRMED` means the opened source says what the brief claims.

| # | Claim | Verdict | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- | --- |
| 1 | `b12128` published 2026-11-05 with macOS arm64 (16.7 MB), Windows CUDA and Ubuntu Vulkan assets; `b8702` published 2026-04-08 | CONFIRMED | https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b12128 (`published_at` 2026-11-05T14:03:42Z; `llama-b12128-bin-macos-arm64.tar.gz` 16,672,024 bytes); https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b8702 (2026-04-08T03:09:08Z) | Nothing |
| 2 | Recommendation A: "Pin b12128 ... the only build in scope with the Qwen3 handler" | CORRECTED | The same API response marks `b12128` `prerelease: true`. https://api.github.com/repos/ggml-org/llama.cpp/releases/latest returns stable `v0.9.0` (2026-11-04) whose notes name nightly `b12110` as its binaries; `compare/b12110...v0.9.0` is `identical`; `compare/v0.9.0...b12128` is 18 commits ahead. Byte-identical between `v0.9.0` and `b12128`: `common/chat.cpp`, `common/chat.h`, `common/parsers/qwen3-coder.cpp`, `common/jinja/caps.cpp`, `tools/server/` `server.cpp`, `server-common.cpp`, `server-common.h`, `server-context.cpp`, `server-task.cpp`, `server-chat.cpp`, `server-schema.cpp`, `server-queue.cpp`, `README.md`, `docs/multi-gpu.md`, `docs/function-calling.md`. `common/arg.cpp`, `common/common.h` and `src/llama-context.cpp` differ only in lines the brief does not cite | Method note, Builds paragraph, Option A (new first row; b12128 row reworded), recommended default A, contradiction 3, the distribution-package risk and Sources now name `v0.9.0` / `b12110`. Recommended default A changed from "pin b12128" to "pin stable `v0.9.0`" |
| 3 | Qwen3.x templates hit the specialized "Qwen3-Coder" handler at b12128 (added 2026-08-02); no such handler at b8702 | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/common/chat.cpp#L1412-L1420; b8702 `common/chat.cpp` has no `qwen` match and its specialized list is L1867-L1918; https://api.github.com/repos/ggml-org/llama.cpp/pulls/26252 (`merged_at` 2026-08-02). The nine follow-up PRs in the table (#22654 to #31380) are merged on the dates given | Nothing |
| 4 | Official templates contain the three markers "(4, 4 and 2 occurrences each)"; unsloth GGUF templates also contain them; the mlx-community 122B template equals the official one | CORRECTED (count only) | https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/chat_template.jinja and the 3.6 and 3.5 files: `<tool_call>` x5, `<function=` x5, `<parameter=` x3 in each, excluded string absent; `https://huggingface.co/api/models/unsloth/<repo>?expand[]=gguf` for the three GGUF repos (same counts; architectures `qwen35`, `qwen35moe`, `qwen35moe`; context 262,144); `cmp` of the official and mlx-community 122B templates is identical | Count changed to "5, 5 and 3 occurrences in each template". The handler conclusion is unchanged |
| 5 | Object-form `tool_choice` silently becomes `auto` on both builds; issue #30369 open; PR #31564 open (2026-11-02) | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b12128/tools/server/server-common.cpp#L1360, `server-common.h` L45-L57, `common/chat.cpp` L322-L333; b8702 `server-common.cpp` L899, `server-common.h` L33-L41; https://api.github.com/repos/ggml-org/llama.cpp/issues/30369 (open), `/issues/31564` (open PR, created 2026-11-02) | b8702 cell notes that its log line adds "Expected 'string'" |
| 6 | `parallel_tool_calls` defaults to `false` at b8702 and to the template capability at b12128 | CONFIRMED | `server-common.cpp` b12128 L1447; b8702 L1015 | Nothing |
| 7 | In the Qwen3 handler `required` means at least one call with a non-lazy grammar but unbounded content before it; a request with `response_format` and `tools` is constrained to the schema | CONFIRMED (from source, not run) | https://github.com/ggml-org/llama.cpp/blob/b12128/common/parsers/qwen3-coder.cpp L90-L96, L165-L194; issues #27217 and #27767 are closed `not_planned` | Nothing |
| 8 | `--parallel` auto = 4 slots with unified KV on both builds; `--ctx-size` is the total; `--kv-unified-per-slot` exists only at b12128; `--no-kv-unified`, `--fit`, `--alias`, `--metrics` exist at both; unbounded deferred queue; `--timeout` default 3600 against 600 | CONFIRMED | `tools/server/server.cpp` b12128 L126-L144, b8702 L93-L97; `src/llama-context.cpp` b12128 L425-L437; `tools/server/README.md` b12128 L50, L89-L91, L165, L169, L177, L220 and b8702 L51, L88-L90, L169, L177, L207; `server-queue.h` b12128 L25, b8702 L23; `server-context.cpp` b12128 L3040 | Nothing |
| 9 | Acceptance step: read the startup line `initializing, n_slots = 4, n_ctx_slot = <N>, kv_unified = 'false'` (given for a both-builds preset) | CORRECTED | `server-context.cpp` b12128 L1482-L1483 has that line; b8702 L758 prints `initializing slots, n_slots = %d` and L800 `new slot, n_ctx = %d` | The step now gives both wordings |
| 10 | "The only server-side bound is `--timeout`"; "a deferred llama-server request can wait up to 3600 s" | UNVERIFIABLE | `server-http.cpp` b12128 L217-L218 and b8702 L115-L116 pass the value to `set_read_timeout` / `set_write_timeout` (socket timeouts); the handler wait loop polls every second and stops on client disconnect (`server-context.cpp` b12128 L46, L5404). No source opened shows the timeout ending a queued request | Finding 4 bullet reworded and tagged `[unverified]`; the LangChain `timeout` row now says no server-side wait limit is established. The client-timeout and gateway-semaphore recommendations are unchanged |
| 11 | `mlx-lm` 0.32.2 is the latest release (2026-10-16), MIT, Python 3.11+; `mlx_lm.server` has no `response_format`, `tool_choice` or `parallel_tool_calls`; default `max_tokens` 512; seeded requests are not batched; reasoning is returned as `reasoning`; `qwen3_coder` parser inferred; unparseable calls are dropped while `finish_reason` stays `tool_calls` | CONFIRMED | https://pypi.org/pypi/mlx-lm/json; https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/server.py (no match for the three field names; L2013-L2016, L768-L773, L1511, L84-L101, L1670-L1671); `tokenizer_utils.py` L649-L652, L391-L395 | Nothing |
| 12 | mlx-lm issue #1007 (open since 2026-03-15) and its quotes; maintainer quote in PR #845; issue #2019 open | CONFIRMED | https://api.github.com/repos/ml-explore/mlx-lm/issues/1007, `/issues/1007/comments`, `/issues/845/comments` (member comment 2026-02-06), `/issues/2019` | Nothing |
| 13 | `langchain` 1.4.9, `langgraph` 1.2.20, `langchain-openai` 1.7.4, `langchain-core` 1.7.6, `openai` 3.46.0, `langchain-deepseek` 1.1.1, `langchain-litellm` 0.11.2, `litellm` 1.108.0, `langchain-mlx` 0.0.1 | CONFIRMED | `https://pypi.org/pypi/<package>/json` for each (versions and upload dates match) | Nothing |
| 14 | `ChatOpenAI.with_structured_output` defaults to `json_schema`; `function_calling` sends a named `tool_choice`; `"any"` is sent as `required`; `stream_usage` is off when `base_url` is set; `timeout` defaults to `None`; the API-scope warning text | CONFIRMED | https://github.com/langchain-ai/langchain/blob/langchain-openai%3D%3D1.7.4/libs/partners/openai/langchain_openai/chat_models/base.py L3886, L2793-L2811, L2589-L2590, L896-L906, L888-L890, L2936; issues #35597 (open), #39320 (collaborator comment 2026-08-07), #35901 (closed not planned), #38764 (open), #38561 | Added one sentence: subclass `ChatOpenAI`, not `BaseChatOpenAI`, whose default is `function_calling` (L2620-L2627) |
| 15 | Conditions that route `ChatOpenAI` to `/v1/responses` ("a `gpt-5*-pro` prefix or `codex`, or `reasoning`, `include`, `truncation`, `context_management` or a built-in tool") | CORRECTED | Same `base.py`: L767-L779 (five prefixes including `gpt-5.6-sol`), L2016-L2033 (also `gpt-6` with tools, `use_previous_response_id`, `output_version`), L4629-L4641 | Row lists the full set. The recommendation to pin `use_responses_api=False` is unchanged |
| 16 | `max_tokens` default "Not sent" | CORRECTED (clarified) | Same `base.py` L3853-L3856 (`ChatOpenAI` renames it to `max_completion_tokens`); read by llama-server at b8702 (`server-task.cpp` L265-L266) and b12128 (`server-schema.cpp` L48) and by `mlx_lm.server` (`server.py` L1307-L1311) | Row states the wire name and that all three servers read it |
| 17 | vLLM: `reasoning` replaced `reasoning_content`; `thinking_token_budget`; `parallel_tool_calls` defaults to true; `user` ignored; calls emitted whole and dropped when unparseable | CONFIRMED | https://docs.vllm.ai/en/latest/features/reasoning_outputs.html, https://docs.vllm.ai/en/latest/features/tool_calling.html, https://docs.vllm.ai/en/latest/serving/online_serving/ (read through a page-summarizing fetch, quotes matched) | Nothing |
| 18 | Herd interface statements; distribution package versions | CONFIRMED | Herd interface notes; distribution package listings | Nothing |
| 19 | The distribution-packaged b6153 has no `qwen35` architecture and `--jinja` is "default: disabled" | CONFIRMED | https://github.com/ggml-org/llama.cpp/blob/b6153/src/llama-arch.cpp (only `qwen3`, `qwen3moe`); https://github.com/ggml-org/llama.cpp/blob/b6153/common/arg.cpp#L2972-L2973 | Nothing |
| 20 | README statement that `cache_prompt` "can cause nondeterministic results"; user reports #26817 and #28368 closed by the stale bot | CONFIRMED | `tools/server/README.md` b12128 L597 and b8702 L486; https://api.github.com/repos/ggml-org/llama.cpp/issues/26817 and `/issues/28368` (both closed `not_planned`); #31560 and #30175 open | Nothing |
| 21 | "Secondary sources report MLX generating faster and llama.cpp processing long prompts faster, for example 107.5 against 77.8 tokens/s" | CORRECTED | https://terminalbytes.com/ollama-vs-llama-cpp-vs-mlx-mac-2026/ reports 107.5 (mlx-lm) against 77.8 (llama-bench) tokens/s for Qwen3.5 9B 4-bit on an M3 Ultra and makes no long-prompt comparison | The long-prompt half is removed; the numbers are attributed to one blog on a 9B model and stay `[unverified]` as evidence for the 122B model |
| 22 | (Omission) The two builds differ in defaults beyond `parallel_tool_calls` | CORRECTED | `tools/server/README.md` b12128 L194 ("port to listen (default: 9931)") against b8702 L191 ("default: 8080"); a supervisor that sets `--port` itself is unaffected | One sentence added to the Builds paragraph; Option A "track latest" row mentions the port |
| 23 | 4 x 16,384 context fits beside the Qwen3.8-27B Q4_K_M weights on a CUDA node | UNVERIFIABLE | Only the file size could be checked: `Qwen3.8-27B-UD-Q4_K_M.gguf` is 16,464,440,224 bytes (https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF/tree/main). KV and compute-buffer memory need a run | Nothing (already tagged) |
| 24 | The prebuilt `ubuntu-vulkan-x64` binary runs on other distributions; which Windows CUDA asset (12.4 or 13.4 build) suits a given GPU generation | UNVERIFIABLE | Asset names only (release API above); needs a run on the hardware | The CUDA question is now stated in Option A and tagged `[unverified]` |
| 25 | Expected probe results (C1 to C5) and b8702 behavior for Qwen3.x under the auto-parser | UNVERIFIABLE | Not run; b8702 does define the `qwen35` architecture the Qwen3.8-27B GGUF declares (`src/llama-arch.cpp` b8702 L42), which makes loading plausible but not shown | Nothing (already tagged) |

Totals: 25 rows; 14 confirmed, 7 corrected, 4 unverifiable. One correction (row 2) changed a recommendation.
