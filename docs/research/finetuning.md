# FIM fine-tuning and SFT for test generation on 16 GB-class GPUs — research brief
_Feeds: SDD-12, SDD-15. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions: `PROPOSED` marks a recommendation for Chad to accept or reject. `[unverified]` marks a claim not confirmed against a primary source today. `[estimate]` marks arithmetic done in this brief from sourced inputs; it must be measured before an SDD relies on it. `GAP` marks work with no workbook budget.

## Bottom line

- **Base model (PROPOSED): `Qwen/Qwen2.5-Coder-7B` (the base, not Instruct).** Apache-2.0, 7.61 B parameters, FIM tokens in the tokenizer ([model card](https://huggingface.co/Qwen/Qwen2.5-Coder-7B), [tokenizer_config.json](https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/tokenizer_config.json)). `Qwen2.5-Coder-14B` (Apache-2.0, 14.7 B, [card](https://huggingface.co/Qwen/Qwen2.5-Coder-14B)) is the stretch option. Rejected on license: Codestral (MNPL, non-production only, covers fine-tunes), CodeGemma (Gemma terms), StarCoder2 (BigCode OpenRAIL-M), DeepSeek-Coder (use-restriction license that binds derivatives), Qwen2.5-Coder-3B (`qwen-research`).
- **FIM prompt for the Qwen coder family:** `<|fim_prefix|>{prefix}<|fim_suffix|>{suffix}<|fim_middle|>{middle}<|endoftext|>` ([Qwen coder README](https://github.com/QwenLM/Qwen3-Coder), token IDs 151659 to 151664 in the [Qwen2.5-Coder report, Table 2](https://arxiv.org/html/2409.12186v3)). llama.cpp detects exactly these token strings for its `/infill` endpoint ([llama-vocab.cpp](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp)).
- **Training stack (PROPOSED):** TRL 1.17.1 `SFTTrainer` + PEFT 0.21.2 + bitsandbytes 0.50.2 on Transformers 5.22.1, with a prompt-completion dataset so loss falls on the middle span only (TRL's default for that format, [TRL SFT docs](https://huggingface.co/docs/trl/sft_trainer)). bitsandbytes ships Linux wheels with `sm120` targets for CUDA 12.8 and 13.0 to 13.2 ([bitsandbytes install](https://huggingface.co/docs/bitsandbytes/main/en/installation)). Unsloth multi-GPU is still not an official feature ([Unsloth docs](https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth)).
- **Memory:** a 7B base at 4-bit is about 6 GB and a 14B about 12 GB ([LLaMA-Factory hardware table](https://github.com/hiyouga/LLaMA-Factory)). 7B QLoRA at 2,048 tokens fits one 16 GB card; plan batch 1 to 2 with gradient accumulation and treat batch 4 as unproven until the probe `[estimate]`; 14B fits only at batch 1 and about 1,024 to 2,048 tokens `[estimate]`. Train on one GPU first; use the second for evaluation or a parallel run. Two-GPU DDP (`accelerate launch`) is an optional speed-up, not a requirement ([TRL distributed](https://huggingface.co/docs/trl/distributing_training)).
- **Data size with measurable gain:** a published LoRA run (r=16, one epoch, 2,048-token inputs, one syntax-node target per file, 44,964 training files from 417 repos) lifted Qwen2.5-Coder-7B exact match from about 0 to 27 to 39 % on a domain it had not seen ([MHRC-Bench](https://arxiv.org/html/2601.03708)); per-repository LoRA on about 97 examples per repo lifted exact match 46.8 to 64.0 on in-repo assertion completion, on the smaller Qwen2.5-Coder-1.5B ([Code2LoRA](https://arxiv.org/html/2606.06492)). Target 20k to 50k deduplicated samples; a gain is plausible from a few thousand if evaluation is in-domain.
- **One corpus per domain is not enough for a repository-level split.** A leak-free FIM evaluation needs train, validation and test repositories that are disjoint, which means a "fine-tune pool" of additional permissive repos per domain. This is a `GAP` against P1-06 (see Contradictions).
- **Evaluation v1 (PROPOSED):** base versus tuned on held-out repos with exact match, edit similarity, perplexity on the middle span and a custom numeric-literal accuracy; one public executable regression check (HumanEval-Infilling single-line, 1,033 tasks, MIT, [dataset card](https://huggingface.co/datasets/loubnabnl/humaneval_infilling)). Defer SAFIM, CrossCodeEval, RepoBench and CodeBLEU.
- **Serving through Herd means GGUF for now.** Merge the adapter, convert with `convert_hf_to_gguf.py`, quantize with `llama-quantize` ([llama.cpp quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)), and serve the file through Herd's OpenAI-compatible endpoint. An MLX target needs a fused or converted model. vLLM LoRA serving (`--enable-lora --lora-modules name=path`, [vLLM LoRA docs](https://docs.vllm.ai/en/latest/features/lora.html)) waits for P3-04.
- **Test generation needs its own adapter.** The FIM adapter is trained on a base model with completion loss; the Test Generator's SFT on mined test pairs is instruction-shaped. What P3-02 hands to P4-06 is the pipeline (data tooling, trainer config, export path, manifest), not the weights. PROPOSED: a separate LoRA on `Qwen2.5-Coder-7B-Instruct`, pairs mined with pytest plus per-test coverage contexts and kept only if the test passes.
- **24 h is feasible only with the cuts listed in Finding 9** and only if the Linux or WSL2 CUDA environment and the corpora are ready before 2027-01-04. Mini Project 5's specification is unknown at the time of writing and may not be a FIM task at all.

## Findings

### 1. FIM formats and base models

**Formats and licenses (checked today):**

| Model | Sizes relevant here | License | FIM prompt layout | Source |
| --- | --- | --- | --- | --- |
| Qwen2.5-Coder (base) | 7B (7.61 B), 14B (14.7 B); also 0.5, 1.5, 3, 32 | 7B and 14B: Apache-2.0. 3B: `qwen-research` | `<\|fim_prefix\|>` prefix `<\|fim_suffix\|>` suffix `<\|fim_middle\|>`; repo tokens `<\|repo_name\|>`, `<\|file_sep\|>`; pad `<\|fim_pad\|>` | [7B card](https://huggingface.co/Qwen/Qwen2.5-Coder-7B), [14B card](https://huggingface.co/Qwen/Qwen2.5-Coder-14B), [3B card](https://huggingface.co/Qwen/Qwen2.5-Coder-3B), [report](https://arxiv.org/html/2409.12186v3) |
| Qwen3-Coder | Next (80 B total, 3 B active, MoE), Next-Base, 480B-A35B, 30B-A3B (instruct only) | Next-Base: Apache-2.0 | Same three tokens; README says FIM is supported in every version | [Qwen3-Coder README](https://github.com/QwenLM/Qwen3-Coder), [Next-Base card](https://huggingface.co/Qwen/Qwen3-Coder-Next-Base) |
| StarCoder2 | 3B, 7B, 15B | BigCode OpenRAIL-M v1 | `<fim_prefix>` prefix `<fim_suffix>` suffix `<fim_middle>`; repo format `<repo_name>`, `<file_sep>` | [7B card](https://huggingface.co/bigcode/starcoder2-7b), [paper](https://arxiv.org/html/2402.19173v1) |
| CodeGemma | 2b, 7b (pretrained), 7b-it | Gemma terms (gated) | `<\|fim_prefix\|>`, `<\|fim_suffix\|>`, `<\|fim_middle\|>`, `<\|file_separator\|>`; no extra whitespace around tokens | [7b card](https://huggingface.co/google/codegemma-7b) |
| DeepSeek-Coder (v1) | 1.3B, 5.7B, 6.7B, 33B base | DeepSeek Model License (commercial use allowed; use-based restrictions must be carried by derivatives) | `<｜fim▁begin｜>` prefix `<｜fim▁hole｜>` suffix `<｜fim▁end｜>` | [repo](https://github.com/deepseek-ai/DeepSeek-Coder), [LICENSE-MODEL](https://raw.githubusercontent.com/deepseek-ai/DeepSeek-Coder/main/LICENSE-MODEL) |
| Codestral 22B v0.1 | 22 B | MNPL-0.1: "testing, research, Personal, or evaluation purposes in Non-Production Environments"; Derivatives include "any customized or fine-tuned version" | Built by `mistral_common` `FIMRequest(prompt=prefix, suffix=suffix)` | [card](https://huggingface.co/mistralai/Codestral-22B-v0.1), [MNPL text](https://mistral.ai/static/licenses/MNPL-0.1.md) |
| Devstral Small 2 | 24 B instruct | Apache-2.0 | None documented; an agentic model, FIM not mentioned | [card](https://huggingface.co/mistralai/Devstral-Small-2-24B-Instruct-2512) |
| Seed-Coder-8B-Base | 8 B, 32,768 context | MIT | Suffix first: `<[fim-suffix]>` suffix `<[fim-prefix]>` prefix `<[fim-middle]>` | [card](https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Base) |
| Mellum-4b-base (JetBrains) | 4 B, 8,192 context | Apache-2.0 | Suffix first: `<filename>` ... `<fim_suffix>` suffix `<fim_prefix>` prefix `<fim_middle>` | [card](https://huggingface.co/JetBrains/Mellum-4b-base) |
| Mellum2-12B-A2.5B-Base | 12 B total MoE, about 2.5 B active, 131,072 context | Apache-2.0 | Not stated on the card | [card](https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Base) |

Facts that drive the choice:

- The Qwen2.5-Coder FIM and repo tokens are ordinary added tokens with `special: false` in the tokenizer (IDs 151659 to 151664), and the tokenizer's `model_max_length` is 32,768 even though the card states a 131,072 context ([tokenizer_config.json](https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/tokenizer_config.json)). Consequence: `skip_special_tokens=True` does not strip them from decoded output; stop generation on the token IDs instead. The Qwen README lists the stop set as `[151659, 151661, 151662, 151663, 151664, 151643, 151645]` ([README](https://github.com/QwenLM/Qwen3-Coder)).
- Qwen2.5-Coder was pretrained file-level at up to 8,192 tokens and repo-level at 32,768 tokens; the published base-model FIM numbers are HumanEval-FIM average 86.2 (7B) and 87.7 (14B), CrossCodeEval EM/ES 49.3/83.1 (7B) and 55.4/86.1 (14B) ([report](https://arxiv.org/html/2409.12186v3)). The 14B gain over 7B is a few points; the training cost roughly doubles.
- `github.com/QwenLM/Qwen2.5-Coder` now serves the Qwen3-Coder README (fetched today). The Qwen2.5-Coder model cards say only that the base model can be used for "fill in the middle tasks" and do not print the prompt. The format above is taken from the current README and the report's token table; that base models take the raw FIM string with no chat template is standard practice but `[unverified]` on a Qwen2.5-Coder page.
- Newer than the Qwen2.5 line: Qwen3-Coder-Next-Base is 80 B total parameters (too large for training on 16 GB-class cards); Qwen3-Coder-30B-A3B has no base checkpoint in the README table. Mellum2 (card dated around 2026-06-01) fits by size but its FIM tokens are not documented on the card, and QLoRA on its MoE layers is untested here `[unverified]`.
- Devstral 2 (123 B) is reported under a "modified MIT" license by a secondary guide only ([verdent.ai](https://www.verdent.ai/guides/model/devstral-2)) `[unverified]`; it is out of range for this hardware in any case. Later Codestral versions were not checked `[unverified]`. IBM Granite code models were not evaluated in this brief.

**Fit for QLoRA on this hardware:** every dense model up to 14 B in the table loads in 4-bit on one 16 GB card (Finding 3). Permissive and FIM-native at 7 B to 14 B narrows to Qwen2.5-Coder-7B/14B (Apache-2.0) and Seed-Coder-8B-Base (MIT).

### 2. The FIM data pipeline

**Span selection.** Three published practices:

| Practice | What it masks | Evidence |
| --- | --- | --- |
| Random character span | Arbitrary span; StarCoder2 applied FIM to 50 % of candidate repos and 50 % of chunks | [StarCoder2 paper](https://arxiv.org/html/2402.19173v1) |
| AST-FIM | 50:50 mix of (a) one AST node sampled with probability proportional to its byte size, keywords and punctuation excluded, and (b) a random span snapped to a run of sibling nodes. Training mix 70 % FIM / 30 % left-to-right; inside FIM 90 % AST / 10 % random | [AST-FIM paper](https://arxiv.org/html/2506.00204v1) |
| One syntax node per file | Tree-sitter node chosen at random; 40 % of targets span 2 to 5 lines; whitespace-only, comment-only and debug-message targets excluded | [MHRC-Bench](https://arxiv.org/html/2601.03708) |

AST-FIM beat random-span FIM by about 5 points pass@1 on SAFIM at 1 B scale (28.2 to 33.5 on algorithmic blocks) but was slightly worse than random-span on the HumanEval random-span task, which is why the authors keep 10 % random spans ([AST-FIM paper](https://arxiv.org/html/2506.00204v1)). Files that fail to parse fall back to random spans in that work. SynthCoder adds further span types: rest of line from a random position or after a syntax-significant token, to the end of a parenthesized fragment, and the first block after a full-line comment ([SynthCoder](https://arxiv.org/html/2508.15495)).

For engineering code the span types worth sampling deliberately are: function bodies, blocks, single statements, expressions, call arguments (the parenthesized fragment case), and spans that contain at least one numeric literal (Tree-sitter node types for integers and floats). The last class is the training-side counterpart of the numeric-literal metric in Finding 4. No published work was found that oversamples numeric-literal spans; treat the oversampling ratio as an experiment, not a known good value.

**Prefix and suffix windows.** MHRC-Bench used a 2,048-token input budget and, when over budget, trimmed the head of the left context and the tail of the right context ([MHRC-Bench](https://arxiv.org/html/2601.03708)). TRL truncates to `max_length` (default 1,024) with `truncation_mode="keep_start"` (`"keep_end"` still exists but is deprecated for removal in v2.0.0), which cuts from the right: it cuts the tail of the middle span together with its EOS, and it drops without an error any sample left with no completion tokens ([sft_config.py](https://github.com/huggingface/trl/blob/v1.17.1/trl/trainer/sft_config.py), [sft_trainer.py](https://github.com/huggingface/trl/blob/v1.17.1/trl/trainer/sft_trainer.py)). Window every sample in the data pipeline so prefix + suffix + middle + sentinels fit under `max_length`; do not rely on trainer truncation.

**Deduplication.** The Stack v2 applies exact deduplication, then near-deduplication with MinHash and LSH using 5-grams and a Jaccard threshold of 0.7; about 40 % of permissively licensed files were (near-)duplicates ([StarCoder2 paper](https://arxiv.org/html/2402.19173v1), [The Stack v2 card](https://huggingface.co/datasets/bigcode/the-stack-v2)). MHRC-Bench adds a leakage check: SHA-1 of left context, target and right context; any test example whose hash appears in the training index is removed ([MHRC-Bench](https://arxiv.org/html/2601.03708)). Deduplicate across splits, not only inside them.

**Quality filters (StarCoder2 values).** Drop files with more than 100k lines, average line length above 100 characters or maximum above 1,000, less than 25 % alphabetic characters, auto-generated markers in the first 5 lines, or encoded-data runs longer than 1,024 characters or over 50 % of the file ([StarCoder2 paper](https://arxiv.org/html/2402.19173v1)). Engineering repos carry large data tables and generated bindings, so these filters matter here.

**Secrets and PII.** The Stack v2 card warns the data "may contain" emails, IP addresses and API or SSH keys; StarCoder2 redacted names, emails, keys, passwords, IP addresses and usernames with StarPII before training ([card](https://huggingface.co/datasets/bigcode/the-stack-v2), [paper](https://arxiv.org/html/2402.19173v1)). Local scanners: gitleaks (MIT, pushed 2026-10-28), detect-secrets (Apache-2.0, pushed 2026-04-02), trufflehog (AGPL-3.0; run as a tool, do not vendor) (licenses and dates from the GitHub API, 2026-11-05).

**License filtering.** The Stack v2 classifies files as `permissive` or `no_license`, using GH Archive repo licenses where available and ScanCode file-level detection for the other 96.93 % of repos, with "permissive" defined by the Blue Oak Council list and ScanCode's Permissive and Public Domain categories; copyleft and commercial licenses are excluded ([card](https://huggingface.co/datasets/bigcode/the-stack-v2), [paper](https://arxiv.org/html/2402.19173v1)). It records `repo_name`, `revision_id`, `license_type` and `detected_licenses` per file; these are the provenance fields a manifest needs.

**Repository-level splits.** Methods2Test splits by repository so "all instances from one repository fall into a single set" ([methods2test](https://github.com/microsoft/methods2test)); MHRC-Bench keeps train, validation and test repositories disjoint and restricts test files to 2022 onward ([MHRC-Bench](https://arxiv.org/html/2601.03708)). With one repository per domain a repository-level split is impossible; the only split available is by file or directory inside the repo, which measures in-repo adaptation, not generalization.

**Dataset size at which LoRA shows a gain.**

| Study | Base | Training data | LoRA | Result |
| --- | --- | --- | --- | --- |
| [MHRC-Bench](https://arxiv.org/html/2601.03708) (hardware description languages) | Qwen2.5-Coder-7B base | 44,964 files, 417 repos, one target per file, 2,048 tokens, 1 epoch | r=16, alpha=32, dropout 0.05, all attention and feed-forward linears, lr 2e-4 cosine, 3 % warm-up | Full-context EM 0.0 to 0.2 before; 26.6 to 39.0 after, by language. 14B after: 31.3 to 41.9 |
| [Code2LoRA](https://arxiv.org/html/2606.06492) (Python assertion completion) | Qwen2.5-Coder-1.5B, frozen | 39,612 tasks over 409 repos, about 96.9 per repo | r=16, 3 epochs, TRL, one H100 | In-repo EM 46.8 base, 64.0 per-repo LoRA, 50.4 single shared LoRA |
| [SynthCoder](https://arxiv.org/html/2508.15495) | Qwen2.5-Coder-7B | about 1 M FIM samples; full fine-tune then LoRA r=32 DPO; 4 x H800 | Not comparable to this budget | aiXcoder FIM EM 50.8 to 56.1 |

Reading: a LoRA gain is measurable with tens of thousands of single-target samples when the target domain is under-represented in pretraining, and with about 100 examples per repository when evaluation is in-repo. The MHRC baseline is near zero partly because its prompt uses a custom `<TARGET>` marker rather than the model's native FIM tokens (the paper's prompt replaces the target lines with a literal `<TARGET>` token and is instruction-style; checked 2026-11-05), so the size of that gain overstates what a native-format baseline would show. Python-heavy engineering code is well represented in pretraining; expect a smaller lift than the hardware-language result `[unverified]`.

### 3. Training on 16 GB-class GPUs

**Versions current on 2026-11-05 (GitHub releases API unless linked):** Transformers 5.22.1 (2026-10-30), TRL 1.17.1 (2026-10-30), PEFT 0.21.2 (2026-10-01), bitsandbytes 0.50.2 (2026-08-27), Accelerate 1.15.0 (2026-09-09), Unsloth v0.1.915-beta (2026-11-04; GitHub tag, the PyPI package `unsloth` is 2026.11.2), LLaMA-Factory v0.9.5 (2026-05-30), Axolotl v0.21.1 (2026-10-27), mlx-lm 0.32.2 (2026-10-16), Trackio 0.45.0 (2026-11-02), MLflow 3.18.0 (2026-11-04).

**GPU support.** bitsandbytes Linux x86-64 wheels built against CUDA 12.8 and 13.0 to 13.2 cover current GPU generations; NF4 needs compute capability 6.0+; requirements are Python >= 3.10 and PyTorch >= 2.4 ([install guide](https://huggingface.co/docs/bitsandbytes/main/en/installation)). The stack's Python floor is 3.11, not 3.10: TRL 1.17.1 and Transformers 5.22.1 both declare `requires_python >= 3.11` ([trl on PyPI](https://pypi.org/project/trl/), [transformers on PyPI](https://pypi.org/project/transformers/)). The Linux or WSL2 CUDA/PyTorch setup itself is the `gpu-env-vllm` brief's subject.

**QLoRA configuration (documented).** `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)`, then `LoraConfig(target_modules="all-linear", ...)` for QLoRA-style coverage ([PEFT quantization guide](https://huggingface.co/docs/peft/developer_guides/quantization)). `SFTTrainer` takes `quantization_config` and `peft_config` directly; `gradient_checkpointing` defaults to True and `bf16` to True in `SFTConfig`; the docs suggest a learning rate near 1e-4 for adapters ([TRL SFT docs](https://huggingface.co/docs/trl/sft_trainer)).

**Memory arithmetic.**

| Item | Qwen2.5-Coder-7B | Qwen2.5-Coder-14B | Basis |
| --- | --- | --- | --- |
| Parameters, total / non-embedding | 7.61 B / 6.53 B | 14.7 B / 13.1 B | Model cards |
| Non-embedding weights at 4 bits | about 3.3 GB | about 6.6 GB | `[estimate]` 0.5 byte per parameter |
| Embedding + untied output head in bf16 | about 2.2 GB | about 3.1 GB | `[estimate]`; `tie_word_embeddings: false`, vocab 152,064 ([config.json](https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/config.json)); the head stays unquantized by default, because Transformers keeps the output-embedding module out of bitsandbytes conversion ([`get_keys_to_not_convert`](https://github.com/huggingface/transformers/blob/v5.22.1/src/transformers/quantizers/base.py)) |
| Base model resident | about 5.5 GB; published estimate 6 GB | about 9.7 GB; published estimate 12 GB | [LLaMA-Factory table](https://github.com/hiyouga/LLaMA-Factory): QLoRA 4-bit row, 7B 6GB, 14B 12GB |
| LoRA r=16 on all linear layers | about 40 M parameters, under 1 GB with AdamW state | larger, still about 1 GB | `[estimate]` from layer shapes in config.json |
| Logits per sequence (vocab 152,064, float32) | about 1.25 GB at 2,048 tokens; 2.5 GB at 4,096 | same | `[estimate]`; this term, not the weights, limits batch size. The figure is one float32 copy (Transformers upcasts logits to float32 for the loss, [loss_utils.py](https://github.com/huggingface/transformers/blob/v5.22.1/src/transformers/loss/loss_utils.py)); the bf16 original, the cross-entropy intermediate and their gradients come on top, so the peak per sequence is a multiple of it |
| Headroom on a 16 GB card | about 8 GB: batch 1 to 2 at 2,048 tokens; batch 4 unproven | about 3 to 5 GB: batch 1 at 1,024 to 2,048 tokens | `[estimate]`; measure with a 50-step probe |

One GPU may also drive displays and have less free VRAM; check `nvidia-smi` before sizing batches.

**One GPU versus two.**

- `accelerate launch train.py` runs one model copy per GPU and averages gradients; effective batch = per-device batch x devices x accumulation steps ([TRL distributed](https://huggingface.co/docs/trl/distributing_training)). The docs warn that one copy per GPU "can lead to high memory usage" on low-memory GPUs. For the 7B model each card holds its own 4-bit copy comfortably; for 14B each card is near its limit.
- `device_map="balanced"` splits one model across both cards when it does not fit on one ([Unsloth docs](https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth)); this buys memory headroom (longer sequences on 14B), not speed.
- Two independent single-GPU runs (for example two learning rates, or train on one card and evaluate on the other) need no distributed setup at all.

**Tools.**

| Tool | Version, license | Multi-GPU | FIM-shaped data | Local tracking | Notes |
| --- | --- | --- | --- | --- | --- |
| PEFT + TRL `SFTTrainer` | TRL 1.17.1, PEFT 0.21.2 (Apache-2.0) | Accelerate DDP, DeepSpeed | Native prompt-completion format with completion-only loss | `report_to`; `SFTConfig` defaults to `"none"` and carries Trackio fields | Fewest layers; matches "HF Transformers/PEFT" in HANDOFF.md §5 ([docs](https://huggingface.co/docs/trl/sft_trainer)) |
| Unsloth | v0.1.915-beta | Not official yet: works "through libraries like Accelerate and DeepSpeed", and the page says "Stay tuned for our official announcement!"; DDP via `accelerate launch` or `torchrun` in the meantime | Uses TRL underneath | Same as TRL | Vendor claims up to 2x faster and up to 70 % less VRAM (quoted in [TRL docs](https://huggingface.co/docs/trl/sft_trainer)); single-GPU is its proven path ([docs](https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth)) |
| Axolotl | v0.21.1, Apache-2.0 | FSDP2, DeepSpeed, multi-node | Config-driven; completion-type dataset support not confirmed on the README `[unverified]` | Not listed on the README | Requires Python >= 3.12 and PyTorch >= 2.13.0 ([README](https://github.com/axolotl-ai-cloud/axolotl)) |
| LLaMA-Factory | v0.9.5 (2026-05-30), Apache-2.0 | Yes; README cites FSDP+QLoRA for a 70B on 2 x 24 GB | Pre-training stage for raw text | LlamaBoard, TensorBoard, W&B, MLflow, SwanLab | Web UI; last tagged release is five months old ([README](https://github.com/hiyouga/LLaMA-Factory)) |

**Sequence length.** Published LoRA FIM work used 2,048 tokens ([MHRC-Bench](https://arxiv.org/html/2601.03708)); full fine-tunes used 8,192 ([SynthCoder](https://arxiv.org/html/2508.15495)). 2,048 fits the 7B budget above; the repo-level format (`<|repo_name|>`, `<|file_sep|>` cross-file context) needs longer windows and is a deferral candidate.

**Wall-clock for 20k to 50k samples.** No primary-source throughput figure for QLoRA on a current 16 GB-class card was found. The only numbers located are secondary blog claims for an RTX 4090 with no stated methodology (50,000 samples on a 7B in about 2 to 4 hours, [introl.com](https://introl.com/blog/fine-tuning-infrastructure-lora-qlora-peft-scale-guide-2025)) `[unverified]`. Plan from a measurement instead: tokens per epoch = samples x mean length, so 30k samples at 1,500 tokens is 45 M tokens; run 200 steps, read tokens per second from the trainer's `num_tokens` metric ([TRL logged metrics](https://huggingface.co/docs/trl/sft_trainer)), and divide. Working assumption for scheduling: one epoch of 30k samples is an overnight unattended run on one card `[unverified]`.

**Fully local experiment tracking.**

| Option | Local behavior | Source |
| --- | --- | --- |
| Trackio 0.45.0 (MIT) | Local-first; SQLite under `~/.cache/huggingface/trackio`; `trackio show` dashboard; no account; W&B-style API. README says it is "in pre-release" and may ship breaking changes | [trackio README](https://github.com/gradio-app/trackio) |
| MLflow 3.18.0 | Local file or SQLite store and local UI; supported by LLaMA-Factory | Version from GitHub API; local-store behavior `[unverified]` today |
| TensorBoard | Event files on disk | `[unverified]` today; long-standing |

Trainer logs plus a JSON run manifest are sufficient for the 24 h scope; a dashboard is optional.

### 4. Evaluating FIM

| Metric or benchmark | What it measures | Execution | Status and license | Fit for a 24 h budget |
| --- | --- | --- | --- | --- |
| Exact match (EM), edit similarity (ES) | String agreement of the generated middle with the reference | No | Used by CrossCodeEval, RepoBench, MHRC-Bench | Core. Cheap, deterministic, works on any held-out repo |
| Perplexity on the middle span | Model's probability of the true middle given prefix and suffix | No | Real-FIM-Eval uses character-level perplexity because running tests from arbitrary repos is impractical ([AST-FIM paper](https://arxiv.org/html/2506.00204v1)) | Core. Needs no generation; compare base and tuned on the same held-out set |
| CodeBLEU | n-gram + AST + data-flow match | No | `codebleu` 0.7.0 on PyPI, last release 2024-05-30, beta, needs per-language tree-sitter packages ([PyPI](https://pypi.org/project/codebleu/)) | Defer. Stale package, likely tree-sitter version friction |
| HumanEval-Infilling | Functional correctness of infilled HumanEval solutions | Yes, runs untrusted code | 1,033 single-line, 5,815 multi-line, 1,640 random-span, 164 random-span-light tasks; MIT; repo archived 2026-05-29 ([dataset card](https://huggingface.co/datasets/loubnabnl/humaneval_infilling), [repo](https://github.com/openai/human-eval-infilling)) | One subset as a regression check that tuning did not break general FIM |
| SAFIM | Syntax-aware FIM: algorithmic block, control-flow expression, API call; 17,720 examples | Yes, ExecEval in Docker | Code MIT, data CC-BY-4.0 (HF API), dataset last modified 2024-11 ([repo](https://github.com/gonglinyuan/safim), [paper](https://arxiv.org/abs/2403.04814)) | Defer. Docker service plus a model wrapper is several hours |
| CrossCodeEval | Cross-file completion; Python, Java, TypeScript, C# | No (EM/ES as reported by Qwen) | Code Apache-2.0; raw data on request ([repo](https://github.com/amazon-science/cceval), [abstract](https://arxiv.org/abs/2310.11248)) | Defer; relevant only if repo-level context is trained |
| RepoBench v1.1 | Repo-level next-line completion; Python, Java; EM, ES, CodeBLEU | No | CC-BY-4.0; last news item 2024-02 ([repo](https://github.com/Leolty/repobench)) | Defer |
| Held-out engineering repos | EM, ES, perplexity on spans from repos the model never trained on, sampled by the same span sampler | No | Built here | Core. This is the claim the project needs: base versus tuned on engineering code |
| Numeric-literal accuracy (custom) | Among held-out spans that contain a numeric literal: are the literals in the prediction equal in value to the reference | No | Built here | Core. Ties the fine-tune to the "numerical drift = fail" rule |

Notes for the SDD author:

- Numeric-literal accuracy has no published definition; it must be specified. The facts that constrain it: literals are identifiable as Tree-sitter leaf nodes; equality should be by parsed value so `1e3` and `1000.0` agree; the tolerance policy belongs to the eval harness (SDD-09), which is scheduled after P3-02 (P3-05, 2027-01-23 to 01-26), so v1 must be a standalone function that the harness later imports.
- Report every metric for base and tuned on identical inputs, with the sample count. Code2LoRA notes that about 12.8 test tasks per repository made per-repo numbers noisy ([Code2LoRA](https://arxiv.org/html/2606.06492)); a few hundred held-out spans per domain is the minimum for a stable comparison `[estimate]`.
- Executing generated code is a sandbox question; see the `evals-sandboxing` brief. human-eval-infilling ships with its execution call commented out and tells users to run it only inside a "robust security sandbox" ([repo](https://github.com/openai/human-eval-infilling)).

### 5. SFT for test generation

**The Methods2Test approach** (Java, 780,944 pairs from 9,410 repos, MIT, archived 2026-06-11): mark test classes, map each to its focal class, then map test case to focal method by (1) name match after stripping `Test`, else (2) the unique focal-class method invoked in the test. Five focal-context levels from method only (FM) up to method + class name + constructor signatures + public method signatures + public fields (FM_FC_MS_FF). Split by repository ([methods2test](https://github.com/microsoft/methods2test)). A mirror card reports about 90.72 % of sampled links were correct ([HF mirror](https://huggingface.co/datasets/jitx/Methods2Test_java_unit_test_code/raw/main/README.md)).

**Adapting it to Python with pytest.** Three mapping methods are available:

| Method | How | Trade-off |
| --- | --- | --- |
| Static heuristics | `test_x.py` to `x.py`, `test_foo` to `foo`, else unique-call intersection from the AST | No execution needed; noisy on fixtures, parametrized tests and tests that call several functions |
| Static via language server | UniTSyn locates focal functions with LSP (pylsp for Python) rather than per-language heuristics; 1,218,311 Python pairs from 43,848 projects, not execution-filtered ([UniTSyn paper](https://arxiv.org/abs/2402.03396), [UniTSyncer repo, Apache-2.0](https://github.com/SecurityLab-UCD/UniTSyncer)) | Reusable tool; pairs are unverified by execution |
| Dynamic via coverage contexts | Run the suite with `pytest --cov --cov-context=test`; coverage.py then stores, per line, the pytest test IDs that executed it (`test_file.py::test_name\|run`) ([pytest-cov contexts](https://github.com/pytest-dev/pytest-cov/blob/master/docs/contexts.rst), [coverage.py contexts](https://coverage.readthedocs.io/en/latest/contexts.html)) | Mapping and execution filter in one pass; needs each repo's environment to install and its suite to run |

**Available datasets.** UniTSyn (above; dataset location and license not stated in the repo README `[unverified]`). TestGenEval: 68,647 tests from 1,210 code and test file pairs across 11 Python repositories, built from SWE-bench, scored by coverage and mutation score, with Docker images ([paper](https://arxiv.org/html/2410.00752v2)); it is a benchmark, not a training set, and its license was not confirmed `[unverified]`. Methods2Test is Java only. Its Python counterpart, pyMethods2Test (2025), maps pytest and unittest tests to focal methods by heuristics: over 2 million mappings from over 88K GitHub projects, hosted on Zenodo; the abstract mentions no execution filtering, and the dataset's license was not confirmed `[unverified]` ([abstract](https://arxiv.org/abs/2502.05143)). No ready, permissively licensed, execution-filtered Python focal-to-pytest training set was confirmed; the pairs for the M&S corpus will have to be mined.

**Filtering by execution.** Keep a pair only if the test passes in a clean environment against the focal code at the same commit. This removes stale tests and environment-dependent tests and gives the execution-accuracy evaluation its ground truth. For numerical code, also record whether the test asserts on a numeric value (`pytest.approx`, `numpy.testing`), since those are the pairs where drift is observable. The cost is environment setup per repository, which is the main time risk for P4-06.

**Prompt format and base versus instruct.** TRL accepts both shapes: prompt-completion (`{"prompt", "completion"}`) for a base model, and conversational (`{"messages": [...]}`) with `assistant_only_loss=True` for an instruct model; for Qwen bases the docs say to set `eos_token="<|im_end|>"` when training with the chat template ([TRL SFT docs](https://huggingface.co/docs/trl/sft_trainer)). An instruct model already follows "write a pytest test for this function"; a base model must learn the task framing from the pairs alone. Evidence that small-data LoRA on a frozen coder model moves test-related completion: Code2LoRA's assertion-completion numbers in Finding 2.

**Reuse the FIM adapter or train a separate one.**

- A LoRA adapter is tied to the exact base weights it was trained on. A FIM adapter trained on `Qwen2.5-Coder-7B` (base) does not transfer to `Qwen2.5-Coder-7B-Instruct`.
- Continuing the FIM adapter on test pairs is possible (TRL: load a `PeftModel` with `is_trainable=True` and pass it without `peft_config`, [docs](https://huggingface.co/docs/trl/sft_trainer)) but mixes two objectives in one artifact and makes either result hard to attribute.
- Test generation can be framed as infilling: focal module as extra context, test file as prefix and suffix, test function body as the middle. That reuses the FIM model and format, but it is not SFT on mined test pairs, and it generates bodies, not whole tests.
- Both vLLM and llama.cpp serve several adapters over one base and select per request (Finding 6), so two adapters cost little at serving time as long as they share a base.

### 6. Serving through Herd

**Interface assumed here.** Herd serves models through an OpenAI-compatible endpoint. This brief assumes it can serve a GGUF on llama.cpp and an MLX-format model directory on Apple Silicon, and that a vLLM engine arrives no earlier than P3-04 (2027-01-17 to 01-22, after P3-02). Engine flags and model discovery belong to the separate Herd project.

**llama.cpp.**

- Merged path: merge the adapter into full-precision base weights, then `convert_hf_to_gguf.py --outtype {f32,f16,bf16,q8_0,tq1_0,tq2_0,auto}` (default `auto`) and `llama-quantize in.gguf out.gguf Q4_K_M` ([convert script](https://github.com/ggml-org/llama.cpp/blob/master/convert_hf_to_gguf.py), [quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)).
- Adapter path: `convert_lora_to_gguf.py <peft_dir> --base <dir with config.json and tokenizer.json> | --base-model-id <hub id> --outtype {f32,f16,bf16,q8_0,auto}` (default `f32`); reads `adapter_config.json` and `adapter_model.safetensors`. It exits on any adapter tensor that is not a `lora_A`/`lora_B` pair, and names `embed_tokens` or `lm_head` weights (new tokens added during fine-tuning) as the usual cause ([script](https://github.com/ggml-org/llama.cpp/blob/master/convert_lora_to_gguf.py)). Consequence: do not add tokens and do not use `modules_to_save` on embeddings; the Qwen FIM tokens already exist.
- Server flags: `--lora FNAME`, `--lora-scaled FNAME:SCALE`, `--lora-init-without-apply`; endpoints `GET/POST /lora-adapters`; per-request `lora: [{id, scale}]`; requests with different LoRA settings are not batched together ([server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)).
- FIM endpoint: `POST /infill` with `input_prefix`, `input_suffix`, optional `input_extra` (`[{filename, text}]`) and `prompt`; it assembles `<FIM_PRE>prefix<FIM_SUF>suffix<FIM_MID>` and uses the repo-level pattern when the model has `FIM_REPO` and `FIM_FILE_SEP` tokens; `--spm-infill` switches to suffix-first order ([server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)). The OpenAI-compatible `/v1/completions` also accepts a hand-built FIM string.

**vLLM.**

- `vllm serve <base> --enable-lora --lora-modules name=path [name=path ...]` (or JSON with `base_model_name`); select the adapter with the request's `model` field; `--max-lora-rank` must be at least the largest adapter rank; runtime loading via `POST /v1/load_lora_adapter` requires `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True` and the docs warn of "security risks" ([vLLM LoRA docs](https://docs.vllm.ai/en/latest/features/lora.html), page dated 2026-10-21). Whether LoRA works over a quantized base is not addressed on that page `[unverified]`.
- The completions handler notes "`suffix` is only supported by models that implement FIM rendering" ([serving.py](https://github.com/vllm-project/vllm/blob/main/vllm/entrypoints/openai/completion/serving.py)). The portable approach is to build the FIM string client-side and send it as `prompt`.
- Sizing: 7,615,616,512 bf16 parameters are about 15.2 GB of weights ([HF API](https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-7B)), which does not leave room for a KV cache on one 16 GB card; an unquantized 7B under vLLM needs a larger card or a quantized build. See the `gpu-env-vllm` brief.
- vLLM stable `0.33.0` is on PyPI (uploaded 2026-11-02) and tagged `v0.33.0` on GitHub, although GitHub's `releases/latest` still redirects to `v0.33.0rc3`; pin `vllm==0.33.0` or a later stable release in the SDD ([PyPI](https://pypi.org/project/vllm/), [releases](https://github.com/vllm-project/vllm/releases)).

**MLX.**

- `mlx_lm.fuse --model <base> --adapter-path <dir> --save-path <out> [--dequantize] [--export-gguf --gguf-path]` fuses adapters trained by `mlx_lm.lora`; GGUF export "is limited to Mistral, Mixtral, and Llama style models in fp16 precision" ([LORA.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md), [fuse.py](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/fuse.py)).
- The docs do not say PEFT adapters trained in PyTorch load directly. The safe route for a PyTorch-trained adapter is: merge in PyTorch, then `mlx_lm.convert --hf-path <merged> --mlx-path <out> -q [--q-bits N]` ([convert.py](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/convert.py)). The output is a directory with `config.json`, the usual MLX model layout.
- `mlx_lm.server` exposes `/v1/completions` (raw `prompt`) and `/v1/chat/completions`, has a `--adapter-path` flag and a per-request `adapters` field, and is "not recommended for production" ([server.py](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/server.py), [SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md)).

**Merging a QLoRA adapter.** The adapter was trained against 4-bit weights but should be merged into the full-precision base (load the base in bf16 on CPU, which needs about 15 GB of free host RAM, apply the adapter, `merge_and_unload`, save safetensors). PEFT's guide documents merge limits for other quantization backends but does not state the bitsandbytes procedure on the page fetched `[unverified]`. Compare tuned-adapter outputs against merged-GGUF outputs on a fixed prompt set as an acceptance check.

**Reproducibility manifest (fields the sources imply).** Base model ID and revision hash; adapter hash; library versions (Transformers, TRL, PEFT, bitsandbytes, PyTorch, CUDA); LoRA and trainer config; seed (`SFTConfig.seed` defaults to 42); dataset manifest with, per source repo, URL, commit SHA or SWHID, SPDX license and detection method (The Stack v2 publishes `repo_name`, `revision_id`, `license_type`, `detected_licenses`; StarCoder2 released SWHIDs, [paper abstract](https://arxiv.org/abs/2402.19173)); span-sampler version and seed; split assignment by repo; evaluation set hash and results for base and tuned; export commands with llama.cpp commit and quantization type; hashes of the GGUF and MLX outputs.

### 7. Licensing and provenance

**State of the law (dated).**

- Doe v. GitHub, No. 24-7700 (9th Cir.), decided 2026-09-16: the court affirmed dismissal of the DMCA §1202(b) claims because Copilot's output was newly generated code that never carried the plaintiffs' copyright management information, and it "declined to consider" the training-stage theory ([Gibson Dunn alert, 2026-09-18](https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/)). The ruling does not decide whether training on open-source code is infringement or fair use, and it does not address license-breach claims. Status of the remaining district-court claims was not confirmed `[unverified]`.
- No court ruling was found that decides whether a model or adapter trained on GPL, LGPL or AGPL code is a derivative work that must carry the copyleft license. The FSF has said it is still working out its position and hopes to issue guidance (reported by [LWN, 2025-10](https://lwn.net/Articles/1040888)); Software Freedom Conservancy's 2023 Copyright Office comments reject the simple fair-use position (search summary of the [SFC filing](https://f.sfconservancy.org/Conservancy/website/raw/branch/sustainer-payment/conservancy/static/docs/2023-10-30_Software-Freedom-Conservancy-Copyright-Office-Generative-AI-Comments-Docket-2023-6.pdf), not opened) `[unverified]`.
- Industry practice: The Stack v2 and StarCoder2 exclude copyleft and commercial licenses and train on permissive and unlicensed code ([paper](https://arxiv.org/html/2402.19173v1)); Mellum's cards describe permissively licensed training code ([card](https://huggingface.co/JetBrains/Mellum-4b-base)).

**Risk by artifact.** Publishing a dataset of code spans redistributes the code itself, so every source license's conditions (attribution, license text, copyleft) apply directly; this is the clear-cut risk. Publishing adapter weights is the unsettled case. Keeping everything local and publishing only metrics carries the least exposure but gives the portfolio no artifact. This is a summary of the sources above, not legal advice.

**Domain-specific point.** QGIS and its plugin ecosystem are GPL-licensed, and much GIS tooling is GPL or LGPL `[unverified here; the corpora-gis brief owns the per-repo facts]`. A permissive-only training policy may remove the most natural GIS code from the fine-tune set while leaving it usable for RAG (retrieval does not create a redistributed model artifact). The fine-tune pool and the RAG corpus can therefore differ.

**Base-model license flows into the adapter.** Apache-2.0 bases (Qwen2.5-Coder-7B/14B) place no use restriction on the adapter. MNPL binds fine-tuned Derivatives to non-production use ([MNPL](https://mistral.ai/static/licenses/MNPL-0.1.md)). The DeepSeek license requires derivatives to carry "at minimum" the same use-based restrictions ([LICENSE-MODEL](https://raw.githubusercontent.com/deepseek-ai/DeepSeek-Coder/main/LICENSE-MODEL)).

**What the cards should state.** Hugging Face model card metadata: `license`, `base_model`, `base_model_relation` (`adapter`, `merge`, `quantized`, `finetune`), `datasets`, `library_name`, `pipeline_tag`, evaluation results; custom licenses use `license: other` with `license_name` and `license_link` ([model card docs](https://huggingface.co/docs/hub/model-cards)). Content to include: base model and revision; adapter license; the training-data policy (which SPDX licenses were admitted, how they were detected); the source manifest (repo, commit, license) or a link to it; filters applied (dedup, secrets, generated code); the split method; base-versus-tuned results with sample counts; intended use (completion in engineering code) and limits (not validated for design decisions; numeric output must pass the standards check); and a statement that the training data was checked against a private exclusion list kept outside the repository. A dataset card, if a dataset is published at all, needs the per-file license and attribution fields.

### 8. Mini Project 5: what must be confirmed

What is known: the workbook titles P3-02 "FIM fine-tune on engineering code (Mini Project 5 adapted)", with a fallback dataset if the corpora are too thin (planning workbook). The Mini Project 5 specification is not public; under D-PLAN.54 the owner decides any adaptation.

**How the design stays valid under the fallback dataset.** Keep four seams: (a) a dataset adapter interface that yields `{"prompt", "completion"}` or `{"messages"}` records, so a fallback dataset replaces the engineering FIM sampler without touching training; (b) the trainer config, memory settings and tracking are data-independent; (c) the evaluation runner takes any held-out set plus pluggable metrics, so the engineering held-out set and numeric-literal metric still run against the fallback-data model as a "does it transfer" check; (d) the export and manifest path is identical. Under the fallback the engineering slant moves to evaluation and to the Test Generator's pairs, which matches the planned fallback.

### 9. Honest feasibility

A useful result, defined as: one 7B QLoRA FIM adapter, a base-versus-tuned comparison on held-out engineering repos with four metrics, a merged GGUF served by Herd, and a manifest and model card, fits 24 hours of human effort only if these preconditions hold on 2027-01-04:

- A Linux or WSL2 environment with CUDA, PyTorch and bitsandbytes working on the target GPU (HANDOFF.md §10 step 3; `gpu-env-vllm` brief).
- The source repositories are chosen and license-checked (Gate 1), including a fine-tune pool large enough for a repository-level split.
- The chunker's Tree-sitter Python path exists (P2-04) so the span sampler reuses it rather than building parsing from scratch.
- The Mini Project 5 specification is confirmed.

Indicative split of the 24 h `[estimate]`:

| Work | Hours |
| --- | --- |
| Base-model smoke test, FIM prompt check, 50-step memory and throughput probe | 2 |
| Data pipeline: repo manifest, filters, dedup, secret scan, span sampler, repo-level split, dataset manifest | 7 |
| Trainer config, launch, monitoring of unattended runs (two runs maximum) | 3 |
| Evaluation: EM, ES, middle-span perplexity, numeric-literal accuracy, base versus tuned, one HumanEval-Infilling subset | 6 |
| Merge, GGUF convert and quantize, Herd smoke test, adapter-versus-GGUF parity check | 3 |
| Model card, run manifest, Mini Project 5 write-up | 3 |

GPU time is not human time: training and evaluation generation run unattended, ideally overnight, inside the six calendar days (2027-01-04 to 01-09).

Cut to fit, in this order: (1) 14B model; (2) two-GPU DDP; (3) repo-level cross-file context format; (4) SAFIM, CrossCodeEval, RepoBench; (5) CodeBLEU; (6) MLX and vLLM exports (GGUF only); (7) hyperparameter search beyond one retry; (8) adapter-only GGUF path; (9) experiment dashboard; (10) publishing a dataset. If still over: reduce to a single domain's repos and report in-repo (held-out files) results, stated as such.

Not cuttable without losing the point: the held-out base-versus-tuned comparison, the license and provenance manifest, and one served artifact.

## Options and trade-offs

**A. Base model**

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| Qwen2.5-Coder-7B base (Apache-2.0) | Fits one card with headroom; fastest iteration; format supported by llama.cpp `/infill` | Permissive license; small enough for a local completion model |
| Qwen2.5-Coder-14B base (Apache-2.0) | Batch 1, shorter windows, about twice the time; a few points better as a base | Better baseline quality; still modest hardware |
| Seed-Coder-8B-Base (MIT) | Suffix-first format needs `--spm-infill` and its own token strings, which llama.cpp's FIM token detection does not list ([llama-vocab.cpp](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp)); less tooling precedent | MIT is as clean as Apache-2.0; different vendor |
| Mellum2-12B-A2.5B-Base (Apache-2.0) | FIM format undocumented on the card; MoE QLoRA unproven | Newest, efficient at inference; unproven for this use |

**B. Span selection**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Random character spans | An hour to build; no parser dependency | Weaker match to how engineers edit |
| Syntax-aware via Tree-sitter with 10 % random spans | Reuses the chunker; several hours; best published results | Completions align with statements, arguments and blocks |
| Syntax-aware plus oversampled numeric-literal spans | Small addition; unproven ratio | Directly targets the "wrong number" risk |

**C. Trainer**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| TRL `SFTTrainer` + PEFT | Least indirection; native prompt-completion loss masking; plain Python config | Standard, auditable stack |
| Unsloth | Faster single-GPU by vendor claim; beta versioning; multi-GPU manual | Extra dependency to vet |
| LLaMA-Factory or Axolotl | Config-driven, less code; more to learn; Axolotl needs Python 3.12 and PyTorch 2.13 | Reproducible YAML; larger dependency surface |

**D. GPU topology**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| One GPU trains, the other evaluates or runs a second config | No distributed setup; uses both cards | Mirrors a single-node pilot |
| DDP on two GPUs | About half the wall-clock if it works first time; DDP + bitsandbytes debugging risk | Shows scaling path to a multi-GPU node |
| One model split across both (`device_map`) | Enables 14B at longer windows; no speed-up | Not relevant |

**E. Evaluation scope**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Held-out engineering repos: EM, ES, perplexity, numeric-literal accuracy | About 6 h; no sandbox needed | Answers "is it better on our kind of code" |
| Add one public executable benchmark subset | 1 to 2 h plus sandboxing | Guards against regressions |
| Full public suite (SAFIM, CrossCodeEval, RepoBench) | 8 h or more; does not fit | Comparable to published numbers |

**F. Served artifact**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Merged, quantized GGUF | Servable as a GGUF through Herd's endpoint; one file | Simple to deploy; one model per fine-tune |
| Adapter GGUF with `--lora` | Small file; needs matching base GGUF; per-request selection | Many adapters over one base, lower storage |
| vLLM `--lora-modules` | Blocked until P3-04 | The multi-user serving path on a vLLM server |
| MLX converted model | Extra conversion; Mac only | Not a buyer platform |

**G. Test-generation adapter**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Separate LoRA on the Instruct model | Clean attribution; chat format works with existing agents; second training run | Task-specific adapters selectable per request |
| Continue the FIM adapter on pairs | One artifact; confounded results; base model lacks instruction following | Harder to explain and audit |
| Frame test generation as infilling | Reuses FIM model; generates bodies only; not SFT on mined test pairs | In-editor test completion |

**H. Licensing policy for training data**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Permissive-only (MIT, BSD, Apache-2.0 and similar), publish adapter and manifest, no dataset | Smaller pool, may exclude GPL GIS code; clean story | Matches what a cautious legal team will accept |
| Permissive for published artifacts; copyleft code used only for local experiments and RAG | Two pools to track | Demonstrates the policy split a firm would use with its own code |
| All open-source licenses, publish adapter | Largest pool; unsettled legal position on a public portfolio | Raises a question in every sales conversation |

**I. Experiment tracking**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Trainer logs + JSON manifest | Zero setup | Auditable files |
| Trackio (local SQLite) | One flag; pre-release churn | Local-first, no account |
| MLflow local | More setup; mature | Common in enterprises |

## Recommended defaults

All `PROPOSED`.

- **Base:** `Qwen/Qwen2.5-Coder-7B`, pinned to a revision hash. Reason: Apache-2.0, native FIM tokens, fits one 16 GB card with headroom, llama.cpp recognizes its tokens.
- **Format:** file-level PSM, `<|fim_prefix|>…<|fim_suffix|>…<|fim_middle|>` as `prompt`, middle + `<|endoftext|>` as `completion`. Reason: matches the model's pretraining and TRL's completion-only loss.
- **Spans:** Tree-sitter syntax-aware (statements, blocks, function bodies, call arguments, expressions) with about 10 % random spans and a numeric-literal class tracked separately. Reason: best published results; reuses the chunker.
- **Windows:** 2,048 tokens total, pre-windowed in the data pipeline. Reason: fits memory; TRL truncation would cut the target.
- **Data:** 20k to 50k samples after dedup (MinHash 5-gram, Jaccard 0.7) and secret scan, split by repository. Reason: the size at which published LoRA runs show clear gains.
- **Trainer:** TRL `SFTTrainer` + PEFT LoRA r=16, alpha=32, dropout 0.05, `target_modules="all-linear"`, NF4 double-quant, bf16 compute, lr about 1e-4 to 2e-4 cosine, one epoch. Reason: the MHRC-Bench recipe on the same model family.
- **GPUs:** train on one card, evaluate on the other; DDP only if the first run is too slow. Reason: removes a class of setup failures from a 24 h budget.
- **Evaluation:** EM, ES, middle-span perplexity, numeric-literal accuracy on held-out repos, plus HumanEval-Infilling single-line as a regression check; base and tuned on identical inputs. Reason: answers the project's question without a sandbox build-out.
- **Serving:** merged GGUF at Q4_K_M (and one higher-precision build for parity checks) served through Herd. Reason: the simplest path that does not depend on P3-04.
- **Test generator:** separate LoRA on `Qwen2.5-Coder-7B-Instruct`, conversational format with assistant-only loss, pairs mined by coverage contexts and kept only when the test passes. Reason: clean attribution and a model that already follows instructions.
- **Licensing:** permissive-only training pool; publish adapter, model card and source manifest; do not publish the span dataset. Reason: avoids redistributing code and the unsettled copyleft question.
- **Tracking:** trainer logs plus a JSON manifest; add Trackio only if comparing more than two runs. Reason: nothing to maintain.
- **Repo placement:** one small repo for the training pipeline (name with the `aia-` prefix) that both SDD-12 and SDD-15 import, rather than embedding it in `aia-test-generator`. Reason: P4-06 reuses the pipeline, and the doc set lists SDD-12's repo as an open decision.

## Risks, gotchas and unknowns

- **Mini Project 5 specification is unknown.** Trigger: the Mini Project 5 specification turns out to fix a dataset, model or platform. Fallback: the four seams in Finding 8.
- **Corpora too thin for a repository-level split.** Trigger: fewer than about 10 permissive repos per domain or under 5k deduplicated samples after filters `[estimate]`. Fallback: in-repo split with results labeled as such, or the fallback dataset.
- **Throughput is unmeasured.** No primary figure for QLoRA on a current 16 GB-class card. Mitigation: 50 to 200-step probe before committing to dataset size and epoch count.
- **Memory figures are estimates.** The 14B row in particular. Mitigation: probe; fall back to 7B.
- **Truncation eats the target.** TRL `keep_start` truncation cuts the completion's tail (and its EOS) when a sample exceeds `max_length`, and drops samples left with no completion tokens, so the dataset shrinks without an error. Mitigation: window in the data pipeline and assert lengths.
- **End-of-sequence handling.** TRL 1.17.1 appends `tokenizer.eos_token` to a prompt-completion `completion` that does not already end with it (`add_eos` in [sft_trainer.py](https://github.com/huggingface/trl/blob/v1.17.1/trl/trainer/sft_trainer.py)); for `Qwen2.5-Coder-7B` that token is `<|endoftext|>`. Writing `<|endoftext|>` into the completion explicitly is safe (it is not appended twice); still check one tokenized batch.
- **FIM tokens are not "special".** Decoding with `skip_special_tokens=True` leaves them in the text; stop on token IDs.
- **Adapter-to-GGUF conversion rejects embedding or head weights.** Do not add tokens or train embeddings.
- **An adapter GGUF stored beside models may be listed as a loadable model** by a server that discovers every `.gguf` file. Store adapters outside the models directory.
- **An MLX target needs a converted merged model**; this brief does not assume adapter loading on MLX.
- **Gateway pass-through.** FIM needs raw completion (`/v1/completions` or `/infill`), not chat. The gateway (SDD-10) must proxy a completion route or FIM clients bypass governance.
- **Quantization parity.** A Q4_K_M merged model can behave differently from the bf16 base plus adapter used in evaluation. Mitigation: run the evaluation set once through the served GGUF.
- **Unmaintained references.** `microsoft/methods2test` (archived 2026-06-11) and `openai/human-eval-infilling` (archived 2026-05-29) are read-only; `codebleu` last released 2024-05-30.
- **Qwen repo redirect.** The Qwen2.5-Coder GitHub URL now shows the Qwen3-Coder README; pin documentation references to the Hugging Face cards and the technical report.
- **Test-pair mining cost.** Execution filtering requires each M&S repo's test suite to install and run in a sandbox; this, not training, is the main time risk inside P4-06's 30 h.
- **Could not find out:** vLLM LoRA over a quantized base; Mellum2's FIM tokens; UniTSyn's dataset location and license; pyMethods2Test's dataset license; TestGenEval's license; current district-court status of Doe v. GitHub; MLflow and TensorBoard details were not re-opened today.

## Things that contradict the plan's assumptions

1. **"P3-02 feeds the Test Generator" holds for the pipeline, not the weights.** A FIM adapter is trained on a base model with a completion objective; the Test Generator's SFT on mined test pairs is a different objective and, under the recommended option, a different base (Instruct). The dependency P4-06 → P3-02 in the workbook is real only as reuse of data tooling, trainer config, export and manifest. SDD-15 must budget its own training run and pair mining inside its 30 h.
2. **Gate 1's "one corpus per domain" does not supply a fine-tune dataset.** A leak-free FIM evaluation needs disjoint train and test repositories, and published gains used hundreds of repos (417 in MHRC-Bench). `GAP`: a fine-tune pool of additional permissive repos per domain is not in P1-06's 12 h; selecting and license-checking it is about 4 h `[estimate]`, either added to P1-06 or taken from P3-02's 24 h (which then needs a further cut from the list in Finding 9).
3. **A permissive-only policy and the GIS corpus may conflict.** If the chosen GIS corpus is GPL (a QGIS plugin is one of the named candidates), it can serve RAG but should not enter a published adapter's training set under the conservative policy. The fine-tune pool and the Gate 1 corpora are then different sets.
4. **"Servable through Herd's engines (llama.cpp, MLX, later vLLM)" is narrower in January than it reads.** At P3-02 (2027-01-04 to 01-09) no vLLM engine is assumed (P3-04 is 01-17 to 01-22). The simplest path is a merged GGUF on llama.cpp; MLX needs a converted merged model; vLLM LoRA serving is a P3-04 acceptance item, not a P3-02 one.
5. **The eval harness arrives after the fine-tune.** P3-05 runs 2027-01-23 to 01-26; P3-02 needs the numeric-literal metric two weeks earlier. The metric must be built standalone in P3-02 and adopted by the harness, or P3-02's evaluation waits.
6. **"QLoRA fine-tunes of 7B to 14B models" is half-supported.** 7B is comfortable on one 16 GB card. 14B is at the edge (published estimate 12 GB for the 4-bit base alone, before activations and logits) and no measurement exists for this hardware; plan on 7B and treat 14B as a stretch.
7. **24 h holds only with preconditions and cuts.** It excludes environment setup, corpus selection, any public benchmark beyond one HumanEval-Infilling subset, MLX and vLLM exports, DDP and hyperparameter search. If any precondition in Finding 9 is unmet on 2027-01-04, the budget is short by that precondition's hours.
8. **Mini Project 5 may not be a FIM project.** If the Mini Project 5 specification fixes the model or dataset, "FIM fine-tune on engineering code" becomes additional work on top of the mini project rather than an adaptation of it.
9. **Two-GPU training is not a given.** Unsloth's multi-GPU support is still unofficial; DDP through Accelerate works with TRL but duplicates the model per card. The second GPU's most reliable use during P3-02 is evaluation or a parallel run.

## Sources

All accessed 2026-11-05.

Repository and local files
- workspace `HANDOFF.md` — settled decisions, hardware, schedule.
- Planning notes — hours, dates, dependencies, workbook notes on P3-01, P3-02, P4-06.
- The original proposal — QLoRA fine-tunes of 7B–14B models; thin-corpora fallback.
- Herd interface notes — an OpenAI-compatible endpoint serving GGUF models (and MLX-format models on Apple Silicon).

Models and licenses
- https://huggingface.co/Qwen/Qwen2.5-Coder-7B — license, parameters, context, FIM mention.
- https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/tokenizer_config.json and `/config.json` — FIM token IDs, `special: false`, `model_max_length`, layer shapes.
- https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-7B — parameter count 7,615,616,512 (BF16).
- https://huggingface.co/Qwen/Qwen2.5-Coder-14B — license, 14.7 B parameters, sizes in the family.
- https://huggingface.co/Qwen/Qwen2.5-Coder-3B — `qwen-research` license.
- https://arxiv.org/html/2409.12186v3 — Qwen2.5-Coder report: token table, training stages, base FIM results.
- https://github.com/QwenLM/Qwen3-Coder (also served at github.com/QwenLM/Qwen2.5-Coder) — FIM prompt, stop token IDs, model list.
- https://huggingface.co/Qwen/Qwen3-Coder-Next-Base — 80 B / 3 B active, Apache-2.0.
- https://huggingface.co/bigcode/starcoder2-7b — OpenRAIL-M, FIM objective, 16,384 context.
- https://huggingface.co/google/codegemma-7b — Gemma terms, FIM tokens, whitespace rule.
- https://github.com/deepseek-ai/DeepSeek-Coder and https://raw.githubusercontent.com/deepseek-ai/DeepSeek-Coder/main/LICENSE-MODEL — FIM tokens, sizes, license terms.
- https://huggingface.co/mistralai/Codestral-22B-v0.1 and https://mistral.ai/static/licenses/MNPL-0.1.md — FIM via `mistral_common`, non-production license covering fine-tunes.
- https://huggingface.co/mistralai/Devstral-Small-2-24B-Instruct-2512 — Apache-2.0, agentic, no FIM.
- https://www.verdent.ai/guides/model/devstral-2 — secondary source for Devstral 2 license (unverified).
- https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Base — MIT, suffix-first FIM.
- https://huggingface.co/JetBrains/Mellum-4b-base and https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Base — Apache-2.0, formats, architecture.

Data pipeline and evidence
- https://arxiv.org/html/2402.19173v1 and https://arxiv.org/abs/2402.19173 — StarCoder2 / The Stack v2: FIM construction, dedup, filters, PII, license selection, SWHIDs.
- https://huggingface.co/datasets/bigcode/the-stack-v2 — license detection, provenance fields, PII warning, terms.
- https://arxiv.org/html/2506.00204v1 — AST-FIM span selection, mix ratios, results, Real-FIM-Eval.
- https://arxiv.org/html/2601.03708 — MHRC-Bench: LoRA recipe, data size, before/after EM and ES, split and leakage check.
- https://arxiv.org/html/2606.06492 — Code2LoRA: per-repo LoRA lift, data per repo.
- https://arxiv.org/html/2508.15495 — SynthCoder: span strategies, scale, results.
- GitHub API (`api.github.com/repos/...`) — licenses and last-push dates for gitleaks, detect-secrets, trufflehog; latest release tags for Transformers, TRL, PEFT, bitsandbytes, Accelerate, Unsloth, LLaMA-Factory, Axolotl, mlx-lm, Trackio, MLflow, vLLM.

Training
- https://huggingface.co/docs/trl/sft_trainer — TRL 1.17.1: dataset formats, completion-only loss, `SFTConfig` defaults, PEFT and quantization arguments, EOS note for Qwen.
- https://huggingface.co/docs/trl/distributing_training — `accelerate launch`, effective batch size, memory warning.
- https://huggingface.co/docs/peft/developer_guides/quantization — PEFT 0.21: bitsandbytes 4-bit config, `all-linear`, merge caveats.
- https://huggingface.co/docs/bitsandbytes/main/en/installation — CUDA versions, GPU targets, requirements.
- https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth — multi-GPU status.
- https://github.com/axolotl-ai-cloud/axolotl — features, requirements, license.
- https://github.com/hiyouga/LLaMA-Factory — hardware table, trackers, license.
- https://github.com/gradio-app/trackio — local-first storage, pre-release status.
- https://introl.com/blog/fine-tuning-infrastructure-lora-qlora-peft-scale-guide-2025 — secondary wall-clock claim (unverified).

Evaluation
- https://github.com/openai/human-eval-infilling and https://huggingface.co/datasets/loubnabnl/humaneval_infilling — task counts, MIT, archived, sandbox warning.
- https://github.com/gonglinyuan/safim, https://arxiv.org/abs/2403.04814, https://huggingface.co/api/datasets/gonglinyuan/safim — tasks, ExecEval, licenses.
- https://github.com/amazon-science/cceval and https://arxiv.org/abs/2310.11248 — CrossCodeEval scope and license.
- https://github.com/Leolty/repobench — RepoBench settings, metrics, license.
- https://pypi.org/project/codebleu/ — version, date, caveats.

Test generation
- https://github.com/microsoft/methods2test — mapping heuristics, focal context levels, split, archived status.
- https://huggingface.co/datasets/jitx/Methods2Test_java_unit_test_code/raw/main/README.md — link-accuracy figure (via search summary).
- https://arxiv.org/abs/2402.03396 and https://github.com/SecurityLab-UCD/UniTSyncer — UniTSyn sizes, LSP method, tool license.
- https://arxiv.org/html/2410.00752v2 — TestGenEval size and metrics (via search summary).
- https://arxiv.org/abs/2502.05143 — pyMethods2Test: Python test-to-focal-method mappings (added by the fact-check).
- https://github.com/pytest-dev/pytest-cov/blob/master/docs/contexts.rst and https://coverage.readthedocs.io/en/latest/contexts.html — per-test coverage contexts.

Serving
- https://docs.vllm.ai/en/latest/features/lora.html — LoRA flags, runtime loading, request selection.
- https://github.com/vllm-project/vllm/blob/main/vllm/entrypoints/openai/completion/serving.py and `protocol.py` — `suffix` field and FIM note.
- https://github.com/ggml-org/llama.cpp/blob/master/convert_lora_to_gguf.py — arguments, inputs, embedding and head limits.
- https://github.com/ggml-org/llama.cpp/blob/master/convert_hf_to_gguf.py — `--outtype` choices.
- https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md — `llama-quantize` usage.
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — `--lora` flags, `/lora-adapters`, `/infill`, `--spm-infill`.
- https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp and `gguf-py/gguf/constants.py` — FIM token detection strings and GGUF keys.
- https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md, `SERVER.md`, `fuse.py`, `convert.py`, `server.py` — fuse and convert flags, GGUF export limit, server endpoints and adapter options.

Licensing
- https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/ — Doe v. GitHub, 9th Cir., 2026-09-16.
- https://lwn.net/Articles/1040888 — FSF position in progress (via search summary).
- https://huggingface.co/docs/hub/model-cards — model card metadata fields.


## Verification log (2026-11-05)

Fact-check pass. Each row was checked against a source opened on 2026-11-05; file paths under `raw.githubusercontent.com` and the Hugging Face `raw/` and `api/` endpoints were fetched and read directly. Claims not listed here were not re-checked and keep whatever tag they carried.

| Claim | Verdict | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- |
| `Qwen/Qwen2.5-Coder-7B` is Apache-2.0, 7,615,616,512 parameters; FIM and repo tokens are IDs 151659 to 151664 with `special: false`; `model_max_length` 32,768; `tie_word_embeddings: false`, vocab 152,064. 14B and 7B-Instruct are Apache-2.0; 3B is `qwen-research` | CONFIRMED | https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-7B ; https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/tokenizer_config.json ; https://huggingface.co/Qwen/Qwen2.5-Coder-7B/raw/main/config.json ; https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-14B ; https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-3B | None |
| FIM prompt `<\|fim_prefix\|>…<\|fim_suffix\|>…<\|fim_middle\|>` and stop IDs `[151659, 151661, 151662, 151663, 151664, 151643, 151645]`; `github.com/QwenLM/Qwen2.5-Coder` redirects (HTTP 301) to the Qwen3-Coder repo; report Table 2 IDs; HumanEval-FIM 86.2 / 87.7 and CrossCodeEval 49.3/83.1 and 55.4/86.1 | CONFIRMED | https://raw.githubusercontent.com/QwenLM/Qwen3-Coder/main/README.md (lines 146-193) ; https://arxiv.org/html/2409.12186v3 (Tables 2, 7, 8) | None. The report prints the FIM layouts only as figures, so the brief's existing `[unverified]` on "raw FIM string, no chat template, on a Qwen2.5-Coder page" stands |
| Versions: Transformers 5.22.1, TRL 1.17.1, PEFT 0.21.2, bitsandbytes 0.50.2, Accelerate 1.15.0, mlx-lm 0.32.2, Trackio 0.45.0, MLflow 3.18.0, LLaMA-Factory v0.9.5 (2026-05-30), Axolotl v0.21.1, Unsloth v0.1.915-beta | CONFIRMED, with two additions | https://pypi.org/pypi/trl/json and the same endpoint for the other packages ; https://github.com/hiyouga/LLaMA-Factory/releases.atom ; https://github.com/axolotl-ai-cloud/axolotl/releases.atom ; https://github.com/unslothai/unsloth/releases.atom | Added that Unsloth's PyPI version is 2026.11.2 (the cited string is the GitHub tag), and that TRL 1.17.1 and Transformers 5.22.1 require Python >= 3.11, so the stack floor is 3.11, not the 3.10 quoted for bitsandbytes |
| vLLM's latest release is `v0.33.0rc3`; "pin a stable tag" | CORRECTED | https://pypi.org/pypi/vllm/json (0.33.0, uploaded 2026-11-02) ; https://github.com/vllm-project/vllm/releases.atom (tag `v0.33.0`) | Finding 6 now names stable `0.33.0` as the pin and notes that `releases/latest` still redirects to rc3 |
| bitsandbytes Linux x86-64 wheels for CUDA 12.8 and 13.0 to 13.2 cover current GPU generations; NF4 needs compute capability 6.0+; Python >= 3.10, PyTorch >= 2.4 | CONFIRMED | https://raw.githubusercontent.com/bitsandbytes-foundation/bitsandbytes/main/docs/source/installation.mdx (lines 29-30, 44, 56-57) | None |
| TRL: prompt-completion datasets get completion-only loss by default; `max_length` default 1,024; `gradient_checkpointing` and `bf16` default True; `quantization_config` and `peft_config` are trainer arguments; 1e-4 suggested for adapters; `eos_token="<\|im_end\|>"` note for Qwen | CONFIRMED | https://raw.githubusercontent.com/huggingface/trl/v1.17.1/docs/source/sft_trainer.md (lines 182-193, 246, 282) ; https://raw.githubusercontent.com/huggingface/trl/v1.17.1/trl/trainer/sft_config.py (lines 68-73, 132-134) ; https://raw.githubusercontent.com/huggingface/trl/v1.17.1/trl/trainer/sft_trainer.py (lines 615-648) | None. Note for the SDD: `SFTConfig.learning_rate` defaults to 2e-5, so the recommended 1e-4 to 2e-4 must be set explicitly |
| TRL truncation is `keep_start` only and "removes the completion" | CORRECTED | `trl/trainer/sft_config.py` lines 329-333 (v1.17.1) ; `trl/trainer/sft_trainer.py` lines 1484-1512 | Finding 2 and the risk bullet now say: `keep_end` is deprecated, not absent; truncation cuts the completion's tail and EOS; samples left fully masked are dropped without an error. The recommendation (pre-window and assert lengths) is unchanged and better supported |
| Whether TRL appends EOS to a prompt-completion `completion` (`[unverified]` in the draft) | CORRECTED (resolved) | `trl/trainer/sft_trainer.py` lines 1334-1351 (v1.17.1) ; tokenizer_config.json (`eos_token` is `<\|endoftext\|>`) | Risk bullet rewritten: TRL appends `tokenizer.eos_token` when the completion does not already end with it; `[unverified]` removed |
| Memory: head "assumed" unquantized; logits 1.25 GB per 2,048-token sequence; headroom for batch 2 to 4 on the 7B | CORRECTED | https://raw.githubusercontent.com/huggingface/transformers/v5.22.1/src/transformers/quantizers/base.py (lines 39-63) ; https://raw.githubusercontent.com/huggingface/transformers/v5.22.1/src/transformers/loss/loss_utils.py (line 61) ; LoRA count recomputed from config.json: 1,441,792 per layer x 28 layers = 40.4 M | Head-unquantized assumption confirmed and its `[unverified]` removed. The 1.25 GB figure is one float32 copy only, so the batch guidance was lowered to "plan batch 1 to 2, batch 4 unproven" in the bottom line and the memory table. Still `[estimate]`: nothing here was measured on hardware |
| LLaMA-Factory table: QLoRA 4-bit 7B 6 GB, 14B 12 GB; FSDP+QLoRA 70B on 2 x 24 GB; trackers list | CONFIRMED | https://raw.githubusercontent.com/hiyouga/LLaMA-Factory/main/README.md (lines 111, 232, 504-515; the table is marked "estimated") | None |
| Unsloth multi-GPU is not official; quoted as "official multi-GPU support ... soon" | CORRECTED (quotation only) | https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth | The quoted string was not on the page; replaced with the page's wording. Substance (not official, DDP via `accelerate launch` or `torchrun`, `device_map="balanced"`) confirmed |
| MHRC-Bench: 44,964 train files, 417 repos, r=16, alpha=32, dropout 0.05, lr 2e-4 cosine, 3 % warm-up, one epoch, 2,048 tokens; 7B EM 0.0 to 0.2 before, 26.6 to 39.0 after; 14B 31.3 to 41.9; `<TARGET>` prompt; SHA-1 leakage check | CONFIRMED | https://arxiv.org/html/2601.03708 (Table 2 column sums, Table 5, Appendix A.1, A.4.2, Figure 7) | "My reading" replaced by a checked statement. The 44,964 and 417 figures are sums of Table 2's train columns, not numbers printed in the text |
| Code2LoRA: 39,612 tasks, 409 repos, about 96.9 per repo, r=16, 3 epochs, TRL, one H100; in-repo EM 46.8 base, 64.0 per-repo LoRA, 50.4 shared LoRA; 12.8 test tasks per repo | CONFIRMED | https://arxiv.org/html/2606.06492 (first 100,000 characters read) | Bottom line now states the result is on Qwen2.5-Coder-1.5B |
| AST-FIM: 50:50 node and aligned-span masking, 70/30 FIM to L2R, 90/10 AST to random, SAFIM algorithmic 28.2 to 33.5 at 1B, parse failures fall back to random spans, Real-FIM-Eval uses character-level perplexity | CONFIRMED | https://arxiv.org/html/2506.00204v1 (Table 1, Section 7) | None |
| llama.cpp: FIM token strings detected for Qwen; `--lora`, `--lora-scaled FNAME:SCALE`, `--lora-init-without-apply`, `/lora-adapters`, per-request `lora`, `/infill`, `--spm-infill`; `llama-quantize … Q4_K_M` | CONFIRMED | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-vocab.cpp (lines 3106-3212) ; https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md (lines 95-96, 175, 247, 613, 902-927, 1300-1335) ; https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/quantize/README.md (lines 45-48) | Option A's Seed-Coder cell now records that `<[fim-prefix]>` is not among the detected strings |
| `convert_hf_to_gguf.py --outtype {f32,f16,bf16,q8_0,auto}`; `convert_lora_to_gguf.py` exits on `embed_tokens` / `lm_head` | CORRECTED | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_hf_to_gguf.py (line 60) ; https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_lora_to_gguf.py (lines 290, 310-315, 476-486) | Added `tq1_0`, `tq2_0` and the `auto` default; the adapter converter's default is `f32`; the exit is on any non-LoRA tensor, with embeddings named as the usual cause. Recommendation (no new tokens, no `modules_to_save` on embeddings) unchanged |
| Herd interface statements; the open point on adapter listing | CONFIRMED; the open point CORRECTED | Herd interface notes | Risk bullet now advises storing adapters outside the models directory |
| vLLM: `--enable-lora --lora-modules name=path`, JSON form with `base_model_name`, `--max-lora-rank`, `/v1/load_lora_adapter` behind `VLLM_ALLOW_RUNTIME_LORA_UPDATING`, security warning; `suffix` note in the completions handler | CONFIRMED | https://raw.githubusercontent.com/vllm-project/vllm/main/docs/features/lora.md (lines 55-60, 110-129, 234-246, 454-468) ; https://raw.githubusercontent.com/vllm-project/vllm/main/vllm/entrypoints/openai/completion/serving.py (line 125) | None. LoRA over a quantized base is still not addressed on that page, so its `[unverified]` stands. The page date "2026-10-21" was not checked |
| mlx-lm: `fuse` flags, GGUF export limit, `convert` flags, server endpoints, `--adapter-path`, per-request `adapters`, "not recommended for production" | CONFIRMED | https://raw.githubusercontent.com/ml-explore/mlx-lm/main/mlx_lm/LORA.md (line 134) ; `mlx_lm/fuse.py` lines 22-60 ; `mlx_lm/convert.py` lines 194-252 ; `mlx_lm/server.py` lines 1254-1256, 1316, 1883, 1918 | None |
| Licenses: Seed-Coder-8B-Base MIT with suffix-first FIM; StarCoder2 `bigcode-openrail-m`; CodeGemma `gemma` (gated); Codestral `mnpl`, fine-tunes are Derivatives, non-production use only; DeepSeek "at minimum" clause; Mellum and Mellum2 Apache-2.0; Qwen3-Coder-Next-Base Apache-2.0, 79.7 B parameters | CONFIRMED | https://huggingface.co/api/models/ByteDance-Seed/Seed-Coder-8B-Base and its `raw/main/README.md` (lines 2, 45, 109) ; https://huggingface.co/api/models/bigcode/starcoder2-7b ; https://huggingface.co/api/models/google/codegemma-7b ; https://huggingface.co/api/models/mistralai/Codestral-22B-v0.1 ; https://mistral.ai/static/licenses/MNPL-0.1.md (use limit and the "Derivative" definition) ; https://raw.githubusercontent.com/deepseek-ai/DeepSeek-Coder/main/LICENSE-MODEL (line 15) ; https://huggingface.co/api/models/Qwen/Qwen3-Coder-Next-Base | None |
| HumanEval-Infilling: 1,033 / 5,815 / 1,640 / 164 tasks, MIT, repo archived 2026-05-29, sandbox warning; Methods2Test: 780,944 pairs, 9,410 repos, repository-level split, archived 2026-06-11 | CONFIRMED | https://huggingface.co/datasets/loubnabnl/humaneval_infilling/raw/main/README.md (lines 8-9, 52) ; https://github.com/openai/human-eval-infilling (archive banner; README lines 22-25) ; https://raw.githubusercontent.com/microsoft/methods2test/main/README.md (lines 29-33, 103, 110-116) ; https://github.com/microsoft/methods2test (archive banner) | None |
| "Methods2Test is Java only … no ready Python focal-to-pytest training set was found" | CORRECTED | https://arxiv.org/abs/2502.05143 (pyMethods2Test, submitted 2025-02-07) | Finding 5 now lists pyMethods2Test (over 2 million mappings, over 88K projects, Zenodo). Its license and any execution filtering are not established, so the recommendation to mine and execution-filter pairs stands |
| pytest-cov `--cov-context=test` records `test_id\|phase` contexts | CONFIRMED | https://raw.githubusercontent.com/pytest-dev/pytest-cov/master/docs/contexts.rst | None |
| Axolotl needs Python >= 3.12 and PyTorch >= 2.13.0, Apache-2.0; Trackio is MIT, local-first, SQLite under `~/.cache/huggingface/trackio`, "in pre-release"; `report_to` defaults to `"none"`, `seed` to 42, and Trackio fields exist | CONFIRMED | https://raw.githubusercontent.com/axolotl-ai-cloud/axolotl/main/README.md (lines 114-115, 256) ; https://raw.githubusercontent.com/gradio-app/trackio/main/README.md (lines 26-27, 403) ; https://raw.githubusercontent.com/huggingface/transformers/v5.22.1/src/transformers/training_args.py (lines 1037-1038, 1056-1071, 1271) | None. These defaults live on Transformers `TrainingArguments`, which `SFTConfig` inherits |
| Doe v. GitHub, No. 24-7700 (9th Cir.), decided 2026-09-16: dismissal of the §1202(b) claims affirmed; training-stage theory not considered | CONFIRMED against the cited alert only | https://www.gibsondunn.com/ninth-circuit-clarifies-limits-of-dmca-liability-for-ai-generated-code/ (alert dated 2026-09-18) | None. The opinion itself was not opened; the district-court status stays `[unverified]` |
| Model card metadata: `base_model_relation` values, `license_name`, `license_link` | CONFIRMED | https://raw.githubusercontent.com/huggingface/hub-docs/main/docs/hub/model-cards.md (lines 156, 211-212) | None |
| PEFT guide: NF4 double-quant bf16 config and `target_modules="all-linear"`; no bitsandbytes merge procedure on the page | CONFIRMED | https://raw.githubusercontent.com/huggingface/peft/v0.21.2/docs/source/developer_guides/quantization.md (lines 35-47, 140-143) | None. The merge-into-full-precision procedure remains `[unverified]`; the adapter-versus-GGUF parity check in Finding 6 is the control |
| Wall-clock: "one epoch of 30k samples is an overnight run on one card"; RTX 4090 blog figures | UNVERIFIABLE | No primary throughput source for QLoRA on a current 16 GB-class card was found | None; already tagged. The 24 h split in Finding 9 depends on it, so the 50 to 200-step probe is the first task |
| Mini Project 5 specification | UNVERIFIABLE | Specification not publicly available | None; already a risk with a trigger |
| Not re-checked in this pass: SynthCoder figures, StarCoder2 and The Stack v2 filter and dedup values, SAFIM, CrossCodeEval, RepoBench, CodeBLEU, UniTSyn and TestGenEval figures, secret-scanner licenses and push dates, Mellum2 card date, Devstral details, FSF and SFC positions | UNVERIFIABLE (not opened) | — | None. Of these, only the dedup values (MinHash 5-gram, Jaccard 0.7) feed a recommended default, and they are a starting point to tune |
