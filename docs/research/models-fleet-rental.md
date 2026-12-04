# Open-model landscape, local node profiles and GPU rental — research brief
_Feeds: SDD-16, SDD-10 and the separate Herd project. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions used below. Sizes are decimal GB summed from each repository's file listing through the Hugging Face API (`https://huggingface.co/api/models/<id>?blobs=true`) on 2026-11-05. "Vendor-reported" means the number comes from the model's own card. `[unverified]` marks anything not confirmed on a primary source; "search-level" means only a search-result summary was seen, not the page itself. Every recommendation is `PROPOSED` for Chad to accept or reject.

## Bottom line

1. **The open-weight frontier has left the 70B–400B class.** The models posting near-frontier agentic-coding scores in October–November 2026 are 0.5–1.6 TB on disk: Kimi K3.1 Pro (2.8T parameters, 1,561 GB), DeepSeek-V4.1-Flash-1017 (763B, 510 GB), GLM-5.3 (753B, 756 GB), Beam 1.0 (501B, 1,003 GB at BF16). The 70B–400B class is now the mid tier: GLM-5.3-Flash (320B, MIT), DeepSeek-V4-Flash-0731 (about 300B, MIT), Qwen3.5-397B-A17B and Qwen3.5-122B-A10B (Apache-2.0), Qwen3.8-Flash-Next (180B, Qwen Community License), Mistral Small 4 119B and gpt-oss-120b (Apache-2.0).
2. **About 100k USD no longer buys 4–8 H100/H200/B200.** RTX PRO 6000 Blackwell 96 GB cards list at 13,250–16,000 USD each (launch MSRP 8,565 USD); an 8-GPU RTX PRO 6000 server is quoted at 100k–150k USD; 8-GPU HGX H200 and B200 servers are quoted at 320k–550k USD `[unverified, search-level]`. The realistic 100k node is 4x RTX PRO 6000 Blackwell (384 GB VRAM), stretching to 8x (768 GB) above the budget.
3. **Recommended anchor models for the buyer's node (PROPOSED):** DeepSeek-V4-Flash-0731 (MIT; 167 GB) or GLM-5.3-Flash (MIT; 205 GB NVFP4, 328 GB FP8) as the agentic coding and reasoning model, Qwen3.8-27B (Apache-2.0; 23–31 GB quantized, vision-capable) as the high-concurrency worker, Qwen3-Embedding plus Qwen3-Reranker (Apache-2.0) for retrieval. All three chat models have documented vLLM tool-call parsers (`deepseek_v4`, `glm47`, `qwen3_coder`), each registered in vLLM v0.32.0. For the two large models, only fit by size is established on 4x RTX PRO 6000: the DeepSeek recipe verifies 8x RTX PRO 6000 and the GLM-5.3-Flash recipe lists no RTX PRO 6000 profile, so the first rented session has to prove the 4-GPU bring-up.
4. **Licenses that rule models out for a mid-to-large firm:** Mistral Medium 3.5 128B and Devstral 2 123B (no rights if company revenue exceeds 20M USD per month), MiniMax-M3 (commercial use needs written authorization when the products or services using it earn more than 20M USD a year), Codestral 22B (MNPL), Jina embeddings v5 and reranker v3.5 (CC-BY-NC-4.0).
5. **Local node picks by hardware profile (PROPOSED):** a CUDA node with two 16 GB GPUs: Qwen2.5-Coder-7B (FIM, 4.7 GB Q4_K_M) on one GPU plus Qwen3.8-27B (16.5 GB Q4_K_M across both GPUs under llama.cpp; the 23.4 GB NVFP4 build under vLLM at TP=2 is unverified on 2x 16 GB, see section 2); an optional large unified-memory Apple-silicon node: Qwen3.5-122B-A10B MLX 4-bit (69.6 GB; 55–66 tokens/s published for an M5 Max 128 GB) for long-context reasoning; an optional Vulkan node: Qwen3-Embedding-0.6B and Qwen3-Reranker-0.6B plus Qwen3.6-35B-A3B as a second model.
6. **Rental list prices on 2026-11-05:** 4x RTX PRO 6000 costs about 6.8–10 USD/h (RunPod, Hyperstack); 4x H100 about 8–19 USD/h; 8x H100 about 16–49 USD/h; 8x H200 about 29–50 USD/h; 8x B200 about 48–69 USD/h. Lambda's published on-demand list takes effect 2026-11-16 (8x H100 = 36.72 USD/h).
7. **"A few hundred dollars" holds only on a lean path:** develop the vLLM engine locally on two 16 GB GPUs, rent a 4x RTX PRO 6000 node for about 9 h of validation and about 16 h of capstone work, keep one network volume: roughly 225–305 USD. Doing all 24 h of P3-04 on a rented 4x H100 and the capstone on 8x H100 costs roughly 620–1,290 USD; 8x H200 throughout costs roughly 1,200–2,070 USD.
8. **A VM fits better than a container.** Lambda and Hyperstack rent VMs (SSH, firewall rules; Hyperstack can hibernate). RunPod pods are containers: no Docker inside, the HTTP proxy cuts connections at 100 s, external TCP ports change on reset. If the serving stack launches the vLLM Docker image, RunPod is out.
9. **Benchmark stack (PROPOSED):** GuideLLM v0.8.1 as the primary load generator against Herd's OpenAI-compatible endpoint, `vllm bench serve` as a cross-check, `llama-bench` for single-stream GGUF numbers on the local machines. Report TTFT, inter-token latency, per-stream and aggregate output tokens/s at N concurrent users, and p99 latency.
10. **The "open models trail frontier labs" claim needs rewording.** Vendor cards show the 0.5–1.6 TB open models at or near parity on several agentic-coding benchmarks; the gap that still holds is between the closed frontier and the models that fit a 100k node, and on the independent leaderboards that exist. The routing policy stands, but its justification becomes "the model the firm can afford to host trails", which contradicts the earlier assumption that hardware is not the constraint.

## Findings

### 1. The open-weight landscape in November 2026

**1.1 Large models: agentic coding with tool use and long-context reasoning**

All rows: license read from the repository's model-card metadata and LICENSE file; parameters and context from the model card.

| Model (HF id) | Released | Params (total / active) | License; on-prem commercial use | Context | Weights on disk | vLLM tool calling | Fits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) | 2026-08-25 | 320B / 18B, natively multimodal | MIT; yes | 1,048,576 declared maximum ([recipe](https://recipes.vllm.ai/zai-org/GLM-5.3-Flash)) | 328 GB native FP8 (recipe: about 306 GiB); [NVFP4 205 GB](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4) (the recipe's NVFP4 variant is `RedHatAI/GLM-5.3-Flash-NVFP4`, 198 GB); BF16 about 612 GiB | `--tool-call-parser glm47 --reasoning-parser glm47 --tokenizer-mode glm5_next --enable-auto-tool-choice`; vLLM 0.29.0+; the recipe marks the nightly image as required (a build with native GLM5Next support, vLLM #62424) | By size only: 8x RTX PRO 6000 (FP8, recipe minimum 386 GB); 4x RTX PRO 6000 (NVFP4, recipe minimum 229 GB, Blackwell only). The recipe lists no RTX PRO 6000 profile `[unverified]` |
| [deepseek-ai/DeepSeek-V4-Flash-0731](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731) | 2026-07-31 | 304B by safetensors count (includes the DSpark speculative module); the recipe states 284B / 13B | MIT; yes | 1M | 167 GB (FP4 experts + FP8); [NVFP4 168 GB](https://huggingface.co/nvidia/DeepSeek-V4-Flash-NVFP4) | `--tool-call-parser deepseek_v4 --reasoning-parser deepseek_v4 --tokenizer-mode deepseek_v4 --trust-remote-code`; vLLM 0.25.0+ ([recipe](https://recipes.vllm.ai/deepseek-ai/DeepSeek-V4-Flash)) | 4x RTX PRO 6000 by size (recipe minimum 200 GB) `[unverified]`; the recipe verifies 8x RTX PRO 6000 (on the nightly image) and 8x H200, and carries a mixed report for 8x H100 (served on vLLM 0.26.0, failed at startup on 0.27.0) |
| [Qwen/Qwen3.5-397B-A17B](https://huggingface.co/Qwen/Qwen3.5-397B-A17B) | 2026-02-16 | 403B / 17B, vision-capable | Apache-2.0; yes | 262,144 native, extensible to 1,010,000 | BF16 807 GB; [GPTQ-Int4 236 GB](https://huggingface.co/Qwen/Qwen3.5-397B-A17B-GPTQ-Int4) | Qwen3 parser family (see 1.6) | 4x RTX PRO 6000 at Int4 (little KV headroom); 8x for FP8 |
| [Qwen/Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) | 2026-08-24 | 180B stored: 125B with 6B active, plus 51B n-gram embedding and 4B MTP; vision-capable | [Qwen Community License 1.0](https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/LICENSE); internal use allowed; a separate license is required if the licensee runs a Model-as-a-Service or "AI Work Assistant" business | 262,144 native, extensible to 1,000,000 | BF16 360 GB; [FP8 186 GB](https://huggingface.co/Qwen/Qwen3.8-Flash-Next-FP8); [NVFP4 133 GB](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4); GGUF Q4_K_XL 111 GB, Q3_K_XL 90 GB | Qwen3 parser family | 4x RTX PRO 6000; 2x at NVFP4 |
| [Qwen/Qwen3.5-122B-A10B](https://huggingface.co/Qwen/Qwen3.5-122B-A10B) | 2026-02-24 | 125B / 10B, vision-capable | Apache-2.0; yes | 262,144 native, extensible to 1,010,000; the card advises keeping at least 128K | BF16 250 GB; [NVFP4 84 GB](https://huggingface.co/nvidia/Qwen3.5-122B-A10B-NVFP4); GGUF Q4_K_M 76.5 GB, Q8_0 130 GB; MLX 4-bit 69.6 GB, 6-bit 100 GB | Qwen3 parser family | 1x RTX PRO 6000 (NVFP4); a 128 GB Apple-silicon or Vulkan node at 4-bit |
| [Qwen/Qwen3-Coder-Next](https://huggingface.co/Qwen/Qwen3-Coder-Next) | 2026-01-30 | 80B / 3B, text only | Apache-2.0; yes | 262,144 | BF16 159 GB; GGUF Q4_K_M 48.5 GB, Q8_0 84.8 GB; MLX 4-bit 44.9 GB, 8-bit 84.7 GB | `--enable-auto-tool-choice --tool-call-parser qwen3_coder` (model card) | A 128 GB Apple-silicon node at 8-bit; 1x RTX PRO 6000 |
| [mistralai/Mistral-Small-4-119B-2603](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | 2026-01-23 | 119B | Apache-2.0; yes | 256k | 242 GB repo; [NVFP4 71 GB](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603-NVFP4); MLX 4-bit 67.8 GB; GGUF Q8_0 127 GB | `--tool-call-parser mistral --reasoning-parser mistral` (model card) | 1x RTX PRO 6000 (NVFP4) |
| [openai/gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b) | 2025-08-04 | 117B / 5.1B | Apache-2.0; yes | not confirmed this session `[unverified]` | GGUF MXFP4 63.4 GB; the card says it fits "a single 80GB GPU" | `--tool-call-parser openai` | 1x H100 or 1x RTX PRO 6000 |
| [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) | 2026-08-05 | 27.8B dense, vision-capable | Apache-2.0; yes | 262,144 native, extensible to 1,000,000 | BF16 55.6 GB; [FP8 30.9 GB](https://huggingface.co/Qwen/Qwen3.8-27B-FP8); [NVFP4 23.4 GB](https://huggingface.co/unsloth/Qwen3.8-27B-NVFP4); [AWQ-INT4 21.0 GB](https://huggingface.co/cyankiwi/Qwen3.8-27B-AWQ-INT4); GGUF Q4_K_M 16.5 GB, Q8_0 29.0 GB; MLX 4-bit 16.1 GB | `--enable-auto-tool-choice --tool-call-parser qwen3_coder --reasoning-parser qwen3`; vLLM 0.17.0+ ([recipe](https://recipes.vllm.ai/Qwen/Qwen3.8-27B)) | Every local hardware profile |

Above the class (for context; none fits a 100k node at full quality):

| Model | Params, context | License | Weights on disk |
| --- | --- | --- | --- |
| [moonshotai/Kimi-K3.1-Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) (2026-11-02) | 2.8T / 104B; 1,048,576 | [Kimi K3.1-Pro License](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE): internal use is exempt from its Model-as-a-Service and attribution clauses | 1,561 GB (MXFP4) |
| [deepseek-ai/DeepSeek-V4.1-Flash-1017](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017) (2026-10-17) | 763B; 1M; image input | MIT | 510 GB |
| [zai-org/GLM-5.3](https://huggingface.co/zai-org/GLM-5.3) (2026-08-25) | 753B | [GLM-5.3 License](https://huggingface.co/zai-org/GLM-5.3/blob/main/LICENSE): security review only for Model-as-a-Service operators above 10B USD revenue | 756 GB |
| [reflection/Beam-1.0-501B-A23B](https://huggingface.co/reflection/Beam-1.0-501B-A23B) (2026-10-07) | 501B / 23B; 1M; text only | Apache-2.0 | 1,003 GB BF16; FP8 and NVFP4 repositories exist |
| [deepseek-ai/DeepSeek-V4-Pro-0813](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-0813) | 1.65T | MIT | 893 GB |
| [XiaomiMiMo/MiMo-V2.6-Pro-RL](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL) | 1.0T | MIT | 574 GB |
| [Qwen/Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) | 2.4T / 95B | custom "qwen3.8-max" license, not read `[unverified]` | 4,892 GB BF16 |

Excluded on license grounds for this buyer:

| Model | License text | Effect |
| --- | --- | --- |
| [mistralai/Mistral-Medium-3.5-128B](https://huggingface.co/mistralai/Mistral-Medium-3.5-128B/blob/main/LICENSE), [mistralai/Devstral-2-123B-Instruct-2512](https://huggingface.co/mistralai/Devstral-2-123B-Instruct-2512/blob/main/LICENSE) | "Modified MIT": "You are not authorized to exercise any rights under this license if the global consolidated monthly revenue of your company (or that of your employer) exceeds $20 million" | Unusable by a mid-to-large firm without a commercial license from Mistral |
| [MiniMaxAI/MiniMax-M3](https://huggingface.co/MiniMaxAI/MiniMax-M3/blob/main/LICENSE) (about 428B / 23B, 1M context) and MiniMax-M3.1-Flash | MiniMax Community License: the grant is "for non-commercial purposes"; commercial use requires a "Built with MiniMax M3" notice and "separate, prior written authorization" above 20M USD yearly revenue, otherwise a one-time notice | An authorization step for the buyer; avoid as a default |

**1.2 Small code and fill-in-the-middle models (up to about 14B)**

| Model | Params | License | Context | Formats and size | Notes |
| --- | --- | --- | --- | --- | --- |
| [Qwen/Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) | 7.6B | Apache-2.0 | 131,072 (config ships at 32,768) | safetensors 15.2 GB; [GGUF](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF) Q4_K_M 4.68 GB, Q8_0 8.1 GB; [AWQ](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-AWQ) 5.6 GB | FIM prompt documented with the special tokens `fim_prefix`, `fim_suffix`, `fim_middle` ([QwenLM/Qwen2.5-Coder README](https://github.com/QwenLM/Qwen2.5-Coder)); llama.cpp has a native "Qwen 2.5 Coder" tool-call handler |
| [Qwen/Qwen2.5-Coder-14B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct) | 14.8B | Apache-2.0 | 131,072 | safetensors 29.6 GB; GGUF Q4_K_M 8.99 GB, Q8_0 15.7 GB; AWQ 10.0 GB | Same FIM format; released 2024-11 and still the documented open FIM family |
| [JetBrains/Mellum2.1-12B-A2.5B-Thinking](https://huggingface.co/JetBrains/Mellum2.1-12B-A2.5B-Thinking), [Mellum2-12B-A2.5B-Base](https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Base) | 12B / 2.5B active | Apache-2.0 | 131,072 | safetensors 24.3 GB; a Q4_K_M GGUF repository exists | The card serves it with `--tool-call-parser hermes`; vendor-reported SWE-bench Verified 47.0. FIM token support not confirmed `[unverified]` |
| [zed-industries/zeta-2.1](https://huggingface.co/zed-industries/zeta-2.1) | 8.3B | Apache-2.0 | not stated | safetensors 16.5 GB | Next-edit prediction, suffix-prefix-middle prompt, fine-tuned from Seed-Coder-8B-Base |
| [sweepai/sweep-next-edit-v2-7B](https://huggingface.co/sweepai/sweep-next-edit-v2-7B) | 7.6B | Apache-2.0 | 32,768 | safetensors 15.2 GB | Next-edit prediction, fine-tuned from Qwen2.5-Coder-7B |
| [Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | 9.7B, vision-capable | Apache-2.0 | not read | safetensors 19.3 GB | General small model; a QLoRA base candidate (the `finetuning` brief owns that choice) |
| [mistralai/Codestral-22B-v0.1](https://huggingface.co/mistralai/Codestral-22B-v0.1) | 22B | MNPL (Mistral non-production license) | n/a | n/a | FIM-capable but excluded by its license |

**1.3 Embedding models**

| Model | Params | License | Max input | Dimensions | Formats | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) / 4B / 8B | 0.6B / 4.0B / 7.6B | Apache-2.0 | 32K | 1024 / 2560 / 4096; MRL (32–1024 user-defined on the 0.6B); instruction-aware | safetensors 1.2 / 8.1 / 15.2 GB; [official GGUF](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF) (0.6B Q8_0 0.6 GB) | The card states coverage of programming languages |
| [google/embeddinggemma-2](https://huggingface.co/google/embeddinggemma-2) (2026-09-14) | 744M | Apache-2.0 | 8K | 768; MRL 128/256/512 | safetensors 1.5 GB; [GGUF](https://huggingface.co/ggml-org/embeddinggemma-2-GGUF) (Q8_0 0.3 GB) | Multimodal: text including code, images, video and audio in one space |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | about 568M `[unverified]` | MIT | 8192 | 1024; dense, sparse and ColBERT outputs | PyTorch weights 2.3 GB | Hybrid retrieval from one model |
| [nomic-ai/nomic-embed-code](https://huggingface.co/nomic-ai/nomic-embed-code) | 7.1B | Apache-2.0 | not read | not read | safetensors 28.3 GB; a GGUF repository exists | Code-specific; built on Qwen2.5-Coder-7B-Instruct |
| [Qwen/Qwen3-VL-Embedding-2B](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B) / 8B | 2.1B / 8B | Apache-2.0 | 32K | up to 2048 / 4096; MRL | safetensors 4.3 GB (2B) | Multimodal; a candidate for retrieving drawing sheets as images |
| [jinaai/jina-embeddings-v5-omni-small](https://huggingface.co/jinaai/jina-embeddings-v5-omni-small) | 1.6B | CC-BY-NC-4.0 | n/a | n/a | n/a | Excluded: non-commercial |

**1.4 Rerankers**

| Model | Params | License | Max input | Notes |
| --- | --- | --- | --- | --- |
| [Qwen/Qwen3-Reranker-0.6B](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B) / 4B / 8B | 0.6B / 4.0B / 8B | Apache-2.0 | 32K | Instruction-aware; pairs with Qwen3-Embedding |
| [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3) | 568M | Apache-2.0 | not read | Classic cross-encoder, 2.3 GB |
| [nvidia/Nemotron-3.5-Rerank-8B-BF16](https://huggingface.co/nvidia/Nemotron-3.5-Rerank-8B-BF16) (2026-10-15) | 8.4B | OpenMDW-1.1; the card says "ready for commercial or non-commercial use" | not read | Accepts text or image documents; the card has a vLLM usage section |
| [Qwen/Qwen3-VL-Reranker-2B](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B) / 8B | 2B / 8B | Apache-2.0 | 32K | Multimodal reranking |
| [jinaai/jina-reranker-v3.5](https://huggingface.co/jinaai/jina-reranker-v3.5) | 0.6B | CC-BY-NC-4.0 | n/a | Excluded: non-commercial |

**1.5 Vision-language models that could read engineering drawings**

- The general models are already vision-capable: Qwen3.8-27B, Qwen3.8-Flash-Next, Qwen3.5-122B/397B and GLM-5.3-Flash carry the `image-text-to-text` pipeline tag; [google/gemma-4-31B-it](https://huggingface.co/google/gemma-4-31B-it) (31.3B, Apache-2.0 tag with a Gemma 4 license link, 256K context) is another. A separate vision model is no longer required to get image input.
- Document OCR specialists: [deepseek-ai/DeepSeek-OCR-2](https://huggingface.co/deepseek-ai/DeepSeek-OCR-2) (3.4B, Apache-2.0) and [zai-org/GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) (1.3B, MIT).
- Evidence on drawings is weak for every model, open or closed. [AECV-Bench (arXiv 2601.04819, 2026-01-08)](https://arxiv.org/abs/2601.04819): 120 floor plans and 192 question-answer pairs; OCR and text-centric QA reach up to 0.95 accuracy, counting doors and windows sits at 0.40–0.55; the authors recommend "tool-augmented, human-in-the-loop workflows". [Enginuity (arXiv 2606.03410, 2026-06-02)](https://arxiv.org/abs/2606.03410): GPT-5.2 Chat, Claude Opus 4.7, Gemma 4 and Qwen3-VL-32B on engineering diagrams; parts-table Recall@all 0.61–0.87 but penalized token F1 only 0.03–0.18 across models. Per-model splits were not read `[unverified]`.
- One vendor data point on CAD: the Kimi K3.1 Pro card reports BenchCAD without tools at 72.8 (K3.1 Pro), 73.0 (Claude Opus 5.5) and 41.2 (DeepSeek-V4.1-Flash-1017) ([card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro)). The largest open model and a 510 GB one are 30 points apart on that task; no node-sized model is in the table.

**1.6 Tool calling in vLLM and llama.cpp**

- vLLM: automatic tool choice needs `--enable-auto-tool-choice` and `--tool-call-parser <name>`; `tool_choice="required"` needs vLLM 0.8.3+; a `strict` field on a tool and the server flag `--tool-strict-level` add schema enforcement ([docs](https://docs.vllm.ai/en/latest/features/tool_calling.html)). Parsers listed there include `hermes` (Qwen2.5), `qwen3_xml` (Qwen3-Coder 480B and 30B), `deepseek_v3`, `deepseek_v31`, `glm45`, `glm47`, `kimi_k2`, `openai` (gpt-oss), `mistral`, `mimo`, `beam`, `muse`, `granite4`. That page tracks the main branch: `beam` and `muse` are not registered in the v0.32.0 release. The per-model recipes name parsers that the general page does not list (`deepseek_v4`, `qwen3_coder`); both are registered in v0.32.0 ([`vllm/tool_parsers/__init__.py`](https://github.com/vllm-project/vllm/blob/v0.32.0/vllm/tool_parsers/__init__.py)), so the recipe for the exact checkpoint is the source of truth.
- vLLM versions: latest stable v0.32.0 (2026-10-18), pre-release v0.33.0rc3 (2026-11-02), a release about every two weeks ([releases](https://github.com/vllm-project/vllm/releases)). New model families require recent versions (GLM-5.3-Flash 0.29.0+, DeepSeek-V4-Flash-0731 0.25.0+); some recipes also require a nightly image (GLM-5.3-Flash on any hardware; DeepSeek-V4-Flash-0731 on RTX PRO 6000) or `VLLM_USE_RUST_FRONTEND=1`.
- llama.cpp: OpenAI-style function calling works in `llama-server` "when started w/ `--jinja` flag". Native handlers exist for Llama 3.x, Functionary, Hermes 2/3, Qwen 2.5, Qwen 2.5 Coder, Mistral Nemo, Firefunction v2, Command R7B, DeepSeek R1 and GPT-OSS (Harmony); any other template falls back to a "Generic" handler that "may consume more tokens and be less efficient"; parallel tool calls are off unless the request sets `"parallel_tool_calls": true` ([function-calling.md](https://github.com/ggml-org/llama.cpp/blob/master/docs/function-calling.md)). Latest non-pre-release tag v0.9.0 (2026-11-04); rolling `bNNNNN` build tags (b12128 on 2026-11-05) are published as pre-releases ([releases](https://github.com/ggml-org/llama.cpp/releases)). Whether Qwen3.8 and GLM-5.3-Flash get a native or the generic handler was not checked `[unverified]`.
- mlx-lm: latest release v0.32.2 (2026-10-16) ([releases](https://github.com/ml-explore/mlx-lm/releases)). Tool-call parsing in `mlx_lm.server` was not checked `[unverified]`.

### 2. What fits which local hardware profile

Profiles are sizing assumptions, not specific machines: a CUDA node with two 16 GB GPUs for code completion and a worker model, an optional large unified-memory Apple-silicon node for long-context reasoning, an optional Vulkan node for embeddings or a second model.

| Hardware profile | Role | Pick (PROPOSED) | Size | Engine | Published throughput |
| --- | --- | --- | --- | --- | --- |
| CUDA node, 2x 16 GB | FIM code completion | Qwen2.5-Coder-7B-Instruct GGUF Q4_K_M (later the P3-02 fine-tune) on GPU 0 | 4.68 GB | llama.cpp CUDA (through Herd) | None found for the target card `[unverified]` |
| CUDA node, 2x 16 GB | Chat and tool-calling worker | Qwen3.8-27B: GGUF Q4_K_M split over both GPUs (default); NVFP4 with vLLM `--tensor-parallel-size 2` under WSL2 is an experiment, not a plan dependency | 16.5 GB / 23.4 GB | llama.cpp or vLLM | The vLLM recipe on 2x RTX 5090 reports 10.64–12.02 GiB of NVFP4 weights per GPU at TP=2, which would leave roughly 4–5 GiB per 16 GB card for the CUDA context, activations and KV cache together `[unverified]`. The recipe gives 32 GB as the NVFP4 minimum and 24 GB for its INT4 and MXFP4 variants (19.5–19.8 GB), and lists no 16 GB profile; a single 32 GB card (31.4 GiB usable) starts NVFP4 only with `--enforce-eager` and a 32K context ([recipe](https://recipes.vllm.ai/Qwen/Qwen3.8-27B)). RTX 5090, llama.cpp, Qwen3.5-27B distilled 6-bit: 49.1 tokens/s at 4K context ([Hardware Corner, 2026-03-11](https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/)) |
| Apple silicon, about 128 GB unified memory | Long-context reasoning | Qwen3.5-122B-A10B MLX 4-bit | 69.6 GB | MLX | M5 Max 128 GB with mlx_lm: 65.9 tokens/s generation at 4K, 60.6 at 16K, 54.9 at 32K; prompt processing 881–1,239 tokens/s (same article) |
| Apple silicon, about 128 GB unified memory | Alternative: agentic coding | Qwen3-Coder-Next MLX 8-bit | 84.7 GB | MLX | M5 Max: 79.3 tokens/s at 4K, 68.6 at 32K, 48.2 at 64K; peak memory 92.6 GB at 64K (same article) |
| Apple silicon, about 128 GB unified memory | Alternative: fast reasoning | gpt-oss-120b MXFP4 | 63–64 GB | MLX | M5 Max: 87.9 tokens/s at 4K, 64.5 at 32K (same article) |
| Vulkan GPU | Embeddings and reranking | Qwen3-Embedding-0.6B GGUF Q8_0 + Qwen3-Reranker-0.6B | 0.6 GB + about 1.2 GB | llama.cpp Vulkan | None found `[unverified]` |
| Vulkan GPU | Second model | Qwen3.6-35B-A3B GGUF Q6_K (29.3 GB) or Q8_0 (36.9 GB) | 29–37 GB | llama.cpp Vulkan | None found `[unverified]` |

Facts that bound these picks:

- GLM-5.3-Flash does not fit a 128 GB unified-memory node at 4-bit (GGUF Q4_K_XL 199.7 GB, NVFP4 204.5 GB); only 2-bit builds fit (UD-Q2_K_XL 108.7 GB), which is not a fair quality test of the model ([unsloth/GLM-5.3-Flash-GGUF](https://huggingface.co/unsloth/GLM-5.3-Flash-GGUF)).
- Qwen3.8-Flash-Next fits a 128 GB unified-memory node only at 3-bit (Q3_K_XL 89.5 GB); Q4_K_XL is 111.3 GB before any context ([unsloth/Qwen3.8-Flash-Next-GGUF](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF)).
- The "70B at 4-bit under MLX; 100B+ fits" line (HANDOFF) is correct but dated: the 120B-class MoE models with 5–10B active parameters are the ones that run fast on large unified-memory machines.
- The numbers above are for an M5 Max; throughput on other chips was not found `[unverified]`.
- How much unified memory the Vulkan backend can address on Linux depends on firmware and kernel settings; no source was found `[unverified]`.

### 3. Sizing a 4–8 GPU node at roughly 100k USD

**3.1 Purchase prices (late 2026)**

| GPU | VRAM | Price evidence | Verdict at 100k USD |
| --- | --- | --- | --- |
| RTX PRO 6000 Blackwell (Workstation 600 W, Max-Q 300 W, Server Edition 400–600 W passive) | 96 GB | Launch MSRP 8,565 USD (March 2025); NVIDIA Marketplace 16,000 USD and Newegg/B&H 15,999+ USD in October 2026 ([Thunder Compute, updated 2026-11-03](https://www.thundercompute.com/blog/nvidia-rtx-pro-6000-pricing)); NVIDIA store 13,250 USD and Server Edition up to 14,999 USD `[unverified, search-level]`; 8-GPU server 100k–150k USD (AM Compute, October 2026) `[unverified, search-level]` | 4 GPUs comfortably; 6–8 GPUs at an estimated 130k–170k `[unverified estimate]` |
| L40S | 48 GB | About 8,800 USD per card `[unverified, search-level]` | 8 GPUs plausible, but not Blackwell (no NVFP4) and half the memory per slot |
| H100 | 80 GB | New H100 PCIe about 25,000–30,000 USD (Thunder Compute page, undated) | 2–3 GPUs; not a 4–8 GPU node |
| H200 (HGX, 8-GPU) | 141 GB | Complete 8-GPU HGX H200 servers 320k–420k USD; near end of production `[unverified, search-level]` | No |
| B200 (HGX, 8-GPU) | 180 GB | Complete 8-GPU HGX B200 servers 360k–550k USD `[unverified, search-level]` | No |

No integrator quote was obtained. Replace every server price above with a dated quote before it appears in a client-facing document.

**3.2 What each configuration serves with vLLM tensor parallelism**

| Configuration | VRAM | Serves (weights on disk) | Notes |
| --- | --- | --- | --- |
| 4x RTX PRO 6000 Blackwell | 384 GB | DeepSeek-V4-Flash-0731 (167 GB); GLM-5.3-Flash NVFP4 (205 GB); Qwen3.8-Flash-Next FP8 (186 GB) or NVFP4 (133 GB); Qwen3.5-397B GPTQ-Int4 (236 GB, little KV headroom); Qwen3.5-122B BF16 (250 GB) | `--tensor-parallel-size 4`. NVFP4 needs Blackwell; RTX PRO 6000 is sm_120. The DeepSeek recipe verifies 8x RTX PRO 6000 without speculative decoding; a 4x run is not documented `[unverified]`. The GLM-5.3-Flash recipe lists no RTX PRO 6000 profile. Of the models in this row, only Qwen3.8-Flash-Next carries a recipe entry marked verified on 4x RTX PRO 6000 (recipe catalog metadata; its recipe page was not read) |
| 8x RTX PRO 6000 Blackwell | 768 GB | GLM-5.3-Flash native FP8 (about 306 GiB) with a large KV pool; DeepSeek-V4.1-Flash-1017 (510 GB) with limited context; or a multi-model layout: 4 GPUs for the reasoning model, 2 for Qwen3.8-27B replicas, 1 for embeddings and reranker, 1 spare | The layout the multi-model deliverable (P5-04) describes |
| 8x L40S | 384 GB | The 4x RTX PRO 6000 list at FP8 or Int4, without NVFP4 | TP=8 over PCIe; per-stream speed not found `[unverified]` |
| 4x H100 / 8x H100 | 320 / 640 GB | DeepSeek-V4-Flash-0731 on 8x (one report: served on vLLM 0.26.0, failed at startup on 0.27.0; the 4x TP=4 report in the recipe is for the separate DSpark preview checkpoint); GLM-5.3-Flash FP8 on 8x (recipe minimum 386 GB, so not 4x). "Hopper must use BF16 KV cache" for GLM-5.3-Flash ([recipe](https://recipes.vllm.ai/zai-org/GLM-5.3-Flash)) | Rental only at this budget |
| 8x H200 | 1,128 GB | The default recipe target for GLM-5.3-Flash and DeepSeek-V4-Flash; also DeepSeek-V4.1-Flash (510 GB) and GLM-5.3 (756 GB) | Rental only |
| 8x B200 | 1,440 GB | Everything above; not Kimi K3.x (1,561 GB) | Rental only |

**3.3 Rough concurrency**

No published multi-user vLLM throughput was found for these models on RTX PRO 6000 nodes. Two published anchors:

- KV capacity: GLM-5.3-Flash on 4x MI355X (4 x 288 GB), TP=4, FP8, 128K context: a 14.92M-token KV pool, "about 113.81x max concurrency" at full 128K contexts; the BF16 checkpoint gives 8.87M tokens ([recipe](https://recipes.vllm.ai/zai-org/GLM-5.3-Flash)). Concurrency is KV pool tokens divided by tokens held per session, so a node with a third of that free memory holds proportionally fewer sessions.
- Single-stream speed on one RTX PRO 6000: Qwen3.5-122B-A10B 4-bit 98.4 tokens/s at 4K and 91.3 at 32K; gpt-oss-120b 221.3 tokens/s at 4K ([Hardware Corner](https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/); the serving software for these rows is not stated).

A defensible statement for a buyer until measured: a 4x RTX PRO 6000 node serves one 300B-class MoE model to tens of concurrent agent sessions at 32K–128K context. The exact number is what the rented-node benchmark (section 5) produces.

### 4. Renting a 4–8 GPU node by the hour

**4.1 Providers and prices (list prices read 2026-11-05, USD)**

| Provider | Unit | H100 | H200 | B200 | RTX PRO 6000 96 GB | L40S | Type | Storage | Egress |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Lambda](https://lambda.com/pricing) (list effective 2026-11-16; current prices shown only after login) | per GPU-hour by instance size | 4.59 (8x), 4.69 (4x), 4.79 (2x), 4.89 (1x SXM) | not listed | 7.69 (8x), 7.79 (4x) | not listed | not listed | VM with SSH; only port 22 open by default, inbound rules in the console firewall ([docs](https://docs.lambda.com/public-cloud/on-demand/)) | Instance SSD included (11 TiB on 4x, 22 TiB on 8x); persistent filesystems billed per GB-month, rate not on the page | not stated |
| [RunPod](https://www.runpod.io/pricing) | per GPU-hour, community / secure | 2.69 / 3.99 (SXM); 1.99 / 2.89 (PCIe) | 3.59 / 5.29 | 5.98 / 7.99 | 1.69 / 2.49 | 0.79 / 1.09 | Container ("Runpod runs Docker for you, so you cannot spin up your own Docker instance"); billed per second ([docs](https://docs.runpod.io/pods/overview)) | Volume 0.10 per GB-month running, 0.20 idle; network volume 0.07 (0.05 above 1 TB) | none |
| [Hyperstack](https://www.hyperstack.cloud/gpu-pricing) | per GPU-hour | 2.50; 2.60 NVLink; 3.20 SXM | 3.99 SXM | 6.00 | 1.85 (SE) | L40: 1.00 | VM; per-minute billing; [hibernation](https://docs.hyperstack.cloud/docs/virtual-machines/hibernation/) pauses compute billing | about 0.07 per GB-month (computed from the hourly rate) | free |
| [CoreWeave](https://www.coreweave.com/pricing) | per 8-GPU instance-hour | 49.24 | 50.44 | 68.80 | 20.00 | 18.00 | Kubernetes-based `[unverified]` | 0.07 per GB-month | free |
| [Vast.ai](https://vast.ai/pricing) | marketplace, host-set | not read | not read | not read | median 1.69, range 1.08–2.42 (via the Thunder Compute page) | not read | Per-second billing; on-demand and interruptible ("50%+ cheaper", may be reclaimed) | not read | not read |

Hourly cost of whole nodes, computed from the per-GPU rates above. Hyperstack lists 1x, 2x, 4x and 8x RTX PRO 6000 SE flavors (`n3-RTX-PRO6000-SEx4`, `-SEx8`; CANADA-1 region; hibernation supported) ([flavors](https://docs.hyperstack.cloud/docs/hardware/flavors/)); stock on a given day is not guaranteed. The maximum GPU count per RunPod pod was not found on RunPod's pages `[unverified]`.

| Node | VRAM | USD per hour |
| --- | --- | --- |
| 4x RTX PRO 6000 | 384 GB | 6.76 (RunPod community), 7.40 (Hyperstack), 9.96 (RunPod secure) |
| 8x L40S | 384 GB | 6.32–8.72 (RunPod), 18.00 (CoreWeave) |
| 8x RTX PRO 6000 | 768 GB | 13.52–19.92 (RunPod), 14.80 (Hyperstack), 20.00 (CoreWeave) |
| 4x H100 | 320 GB | 7.96 (RunPod PCIe community) to 15.96 (RunPod SXM secure), 10.00–12.80 (Hyperstack), 18.76 (Lambda) |
| 8x H100 | 640 GB | 15.92–31.92 (RunPod), 20.00–25.60 (Hyperstack), 36.72 (Lambda), 49.24 (CoreWeave) |
| 4x H200 | 564 GB | 14.36–21.16 (RunPod), 15.96 (Hyperstack) |
| 8x H200 | 1,128 GB | 28.72–42.32 (RunPod), 31.92 (Hyperstack), 50.44 (CoreWeave) |
| 4x B200 | 720 GB | 24.00 (Hyperstack), 31.16 (Lambda) |
| 8x B200 | 1,440 GB | 48.00 (Hyperstack), 61.52 (Lambda), 68.80 (CoreWeave) |

Prices are moving up: RunPod's RTX PRO 6000 secure rate rose from 2.09 to 2.49 on 2026-10-09 (Thunder Compute page), and Lambda has announced a new list for 2026-11-16.

**4.2 Availability and quota**

- No provider page read states a new-account quota for multi-GPU instances. Lambda notes that not every instance type is available in every region. Hyperstack states that a hibernated VM cannot be restored until its flavor is back in stock, so hibernation does not reserve hardware.
- Secondary sources say hyperscalers gate new accounts behind quota requests while GPU-specialist clouds do not, and one claims occasional 1–2 week delays for multi-GPU configurations `[unverified, search-level]`.
- Whether external GPU credits or a preferred provider are available is not known; the costs in this section assume none.

**4.3 Fit with a self-managed server (SSH, a process supervisor, open ports)**

| Requirement | Lambda | Hyperstack | RunPod | CoreWeave |
| --- | --- | --- | --- | --- |
| Full VM with SSH | Yes; Ubuntu 22.04 with Lambda Stack, other images through the API | VM; SSH not stated on the pages read `[unverified]` | Container with SSH | Not read `[unverified]` |
| systemd or own supervisor | VM, so yes | VM, so yes | No Docker inside; systemd not documented `[unverified]`; the server would run as the container's foreground process and supervise `vllm serve` itself | Not read |
| Open port for the endpoint | One firewall rule per port | Not read | HTTP proxy `https://<pod>-<port>.proxy.runpod.net` with a 100-second Cloudflare limit (longer responses fail with 524); direct TCP mapping to an external port that changes on reset; no UDP ([docs](https://docs.runpod.io/pods/configuration/expose-ports)) | Not read |
| Pause without losing the disk | No stop action documented; terminate and keep a persistent filesystem | Hibernation (root disk kept and billed); B200-SXM and spot flavors cannot hibernate | Stop the pod; the volume persists at 0.20 per GB-month; network volumes move between pods | Not read |

**4.4 Time to pull a 200–400 GB model**

No published sustained download rate for Hugging Face was found. The Hub documentation recommends `HF_XET_HIGH_PERFORMANCE=1` on high-bandwidth machines, and forum reports range down to single-digit MB/s on bad routes `[unverified, search-level]`. Arithmetic:

| Model | Size | At 50 MB/s | At 125 MB/s (1 Gbit/s) | At 500 MB/s |
| --- | --- | --- | --- | --- |
| DeepSeek-V4-Flash-0731 | 167 GB | 56 min | 22 min | 6 min |
| GLM-5.3-Flash NVFP4 | 205 GB | 68 min | 27 min | 7 min |
| GLM-5.3-Flash FP8 | 328 GB | 109 min | 44 min | 11 min |

Loading weights into GPU memory comes on top; the GLM-5.3-Flash recipe sets `VLLM_ENGINE_READY_TIMEOUT_S=3600`, which signals that a long cold start is expected. At 20 USD/h, a 45-minute pull costs about 15 USD per session; a 328 GB network volume costs about 23 USD per month at 0.07 per GB-month. A persistent volume pays for itself from the second session in a month.

**4.5 Budget test**

Assumptions: metered hours include setup and idle time; storage is one 400 GB volume kept for two months (56 USD at 0.07 per GB-month); H100 rows use 10.00–18.76 USD/h for 4x and 20.00–49.24 for 8x; H200 rows use 28.72–50.44 for 8x.

| Scenario | (a) vLLM engine, P3-04 | (b) Capstone, P5-05 | Storage | Total |
| --- | --- | --- | --- | --- |
| Lean: build locally on two 16 GB GPUs; 9 h of rented validation (three 3 h sessions) and 16 h of capstone (benchmark 3 h, two rehearsals 6 h, recording 4 h, demo window 3 h), all on 4x RTX PRO 6000 | 61–90 USD | 108–159 USD | 56 USD | **225–305 USD** |
| Lean, with 8x RTX PRO 6000 for the capstone | 61–90 USD | 216–320 USD | 56 USD | **333–466 USD** |
| As worded in the workbook: all 24 h of P3-04 on a rented 4x H100; 16 h of capstone on 8x H100 | 240–450 USD | 320–788 USD | 56 USD | **616–1,294 USD** |
| 8x H200 for both (40 h) | 689–1,211 USD | 460–807 USD | 56 USD | **1,205–2,074 USD** |

Result: a rental budget of a few hundred dollars is achievable only if (1) the node is RTX PRO 6000 or L40S class, which is also the hardware the buyer can afford, and (2) the 24 hours of P3-04 are mostly local, with the rented node used for validation. On H100 or H200 nodes it is exceeded by a factor of 2 to 7. Add a 30% contingency for failed sessions and price rises on any row.

### 5. Benchmarking for "show scale with benchmark numbers"

| Tool | Version, license | What it measures | How it is driven | Fit |
| --- | --- | --- | --- | --- |
| [GuideLLM](https://github.com/vllm-project/guidellm) | v0.8.1 (2026-10-08), Apache-2.0, vllm-project | "full distributions for TTFT, ITL, and end-to-end behavior"; profiles `synchronous`, `concurrent`, `throughput`, `constant`, `poisson`, `sweep`; writes `benchmarks.json` and `benchmarks.csv`, optional HTML report | `guidellm run --backend kind=openai_http,target=http://host:8000 --profile kind=sweep --constraint kind=max_duration,seconds=30 --data kind=synthetic_text,prompt_tokens=256,output_tokens=128`; fixed concurrency with `--profile kind=concurrent,streams=16,warmup=0.1,cooldown=0.1` | Primary: it drives any OpenAI-compatible endpoint, so one tool covers Herd on MLX, llama.cpp and vLLM |
| [`vllm bench serve`](https://docs.vllm.ai/en/latest/benchmarking/cli/) | ships with vLLM | TTFT, TPOT and ITL (mean, median, P99); request throughput; output and total token throughput | `--request-rate`, `--max-concurrency`, `--num-prompts`, `--dataset-name random`, `--random-input-len`, `--random-output-len`, `--save-result`; `vllm bench throughput` runs offline | Cross-check on the node; the GLM-5.3-Flash recipe uses it (8,192 tokens in, 1,024 out, concurrency 16) |
| [llama-bench](https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md) | ships with llama.cpp | Prompt-processing and text-generation tokens/s for a GGUF, offline | `-p`, `-n`, `-pg`, `-ngl`; `-o` selects csv, json, jsonl, md or sql | Single-stream numbers on the local machines; not a server test |
| [llama.cpp server bench](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/bench/README.md) | ships with llama.cpp | Server load test | k6 built with the xk6-sse extension | Skip: GuideLLM covers it with less setup |
| [AIPerf](https://github.com/ai-dynamo/aiperf) | v0.13.0 (2026-09-24), Apache-2.0, ai-dynamo | TTFT and inter-token latency with avg, min, max, p99, p90, p50; modes: concurrency, request-rate, trace replay | `aiperf profile --model M --streaming --endpoint-type chat --url http://host:8000 --concurrency 5` | Alternative to GuideLLM. Whether it formally replaces genai-perf was not confirmed `[unverified]` |

Metrics to report (PROPOSED). Each result records model id, quantization, engine and version, launch flags, GPU model and count, and prompt and output token lengths.

1. Time to first token: p50, p95, p99 at each concurrency level.
2. Inter-token latency or TPOT: p50 and p99; per-stream output tokens/s.
3. Aggregate output tokens/s and requests/s at N = 1, 4, 8, 16, 32, 64 concurrent users, and the knee where p99 TTFT crosses a stated limit (for example 2 s).
4. End-to-end latency p50 and p99 for a fixed task shape (for example 8K tokens in, 1K out, matching an agent turn).
5. Error and timeout rate; KV-cache capacity in tokens as logged by vLLM at startup.
6. Derived: cost per million output tokens at the rental price, and the same at an amortized purchase price.

### 6. Demo practice for rented hardware

Facts that constrain the practice: billing is per second (RunPod, Vast.ai) or per minute (Hyperstack); persistent volumes survive instance deletion on Lambda, RunPod and Hyperstack; Hyperstack hibernation does not reserve the hardware; no provider page read guarantees capacity; a cold start for a large model takes minutes to tens of minutes (4.4). Practice that follows (PROPOSED):

- **Record first, go live second.** Record the full end-to-end run on the rented GPU in its own session before the P5-05 capstone demo. At the demo, run live if the instance comes up; otherwise play the recording and show the local endpoints live (the HANDOFF fallback).
- **Pre-cache.** Keep one persistent volume holding the Hugging Face cache, the Herd build, the vLLM environment or image, and the corpus indexes. Never pull a model inside a demo window.
- **Script the bring-up.** One script from a blank instance to a serving Herd: attach the volume, start Herd, load the model, send a smoke request, run the benchmark. Time it in rehearsal; that time sets the start-early margin.
- **Start early and hold.** Bring the instance up at least 90 minutes before a live slot, so a failed launch leaves time to move to a second provider or to the fallback.
- **Cost guardrails.** A prepaid balance with a cap (Hyperstack hibernates VMs at zero balance and deletes those whose flavor cannot hibernate); a hard stop timer on every session; a session log of start, stop and cost; delete volumes after the capstone.
- **Rehearse:** a cold start from the volume; the scale benchmark; one human approval and its audit record; a routing decision that keeps a tagged workload local; killing the model process to show Herd's supervision; the switch to the fallback.

### 7. The "open models trail frontier labs" claim

The planning assumption: the best open 70B–400B models trail frontier labs on autonomous multi-file coding.

| Evidence | Date | Open-weight result | Closed result | Reading |
| --- | --- | --- | --- | --- |
| [SWE-bench Verified leaderboard data](https://github.com/SWE-bench/swe-bench.github.io/blob/master/data/leaderboards.json); the 2026-02-17 entries share one harness | latest entry 2026-02-26 | MiniMax M2.5 75.8; GLM 5 72.8; Kimi K2.5 70.8; DeepSeek V3.2 70.0 | Claude 4.5 Opus (high) 76.8; Claude 4.6 Opus 75.6; GPT 5.2 72.8 | About one point apart by February 2026; no newer entries in the data file |
| [Scale SWE-Bench Pro public leaderboard](https://labs.scale.com/leaderboard/swe_bench_pro_public) | read 2026-11-05, page undated | Best open entry: qwen3-coder-480b 38.70 ± 3.55; gpt-oss-120b 16.20 | Muse Spark 1.1 61.50 ± 3.10; gpt-5.4 (xHigh) 59.10; claude-opus-4-6 51.90 | A 20+ point gap, but no 2026 open model (GLM-5.x, DeepSeek V4, Kimi K3) is on the board |
| [DeepSeek-V4-Flash-0731 card](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731), vendor-reported (167 GB model) | 2026-07-31 | Terminal Bench 2.1 82.7; NL2Repo 54.2; DeepSWE 54.4; Toolathlon-Verified 70.3 | Opus-4.8: 85.0; 69.7; 58.0; 76.2 | A node-sized model trails on every row, by 2–16 points |
| [Qwen3.8-27B card](https://huggingface.co/Qwen/Qwen3.8-27B), vendor-reported | 2026-08-05 | Terminal Bench 2.1 73.0; NL2Repo-Bench 42.3; SWE-bench Pro 61.7 | Opus 4.6 Max: 78.2; 47.6; 53.4 | A 27B model trails an older closed model on two of three rows |
| [GLM-5.3 card](https://huggingface.co/zai-org/GLM-5.3), vendor-reported (756 GB model) | 2026-08-25 | Terminal Bench 3.0 28.3; DeepSWE v1.1 66.9; FrontierSWE 78.1; SWE-Marathon 42.5 | GPT-5.6 Sol 34.6 / 72.7 / – / 42.5; Fable 5 33.7 / 69.7 / 88.2 / 33.1; Opus 4.8 21.1 / 58.0 / 66.5 / 48.8 | Mixed: ahead of Opus 4.8 on three rows, behind the newer closed models on most |
| [DeepSeek-V4.1-Flash-1017 card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017), vendor-reported (510 GB model) | 2026-10-17 | Terminal-Bench 4.0 42.3; DeepSWE v1.1 77.0; ProgramBench 29.1; NL2Repo-Bench 68.2 | Opus 5: 51.8; 74.0; 37.0; 75.3 | Ahead on one coding row, behind on three |
| [Kimi K3.1 Pro card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro), vendor-reported (1,561 GB model) | 2026-11-02 | Terminal-Bench 4.0 65.7; SWE Marathon v1.1 51.7; DeepSWE v1.1 75.5; Program Bench 31.5 | Claude Opus 5.5: 66.4; 46.3; 74.2; 65.0. GPT-6 Astra: 58.2; 42.5; 74.1; 50.0 | Parity or better on three rows, far behind on Program Bench |
| [Beam 1.0 card](https://huggingface.co/reflection/Beam-1.0-501B-A23B), vendor-reported | 2026-10-07 | SWE-bench Verified 81.6 (BF16), 80.2 (FP8), 80.7 (NVFP4); SWE Bench Pro v1 66.1 | no closed column read | Also shows quantization costing about one point |
| [UK AISI and CAISI assessment of Kimi K3](https://www.nist.gov/news-events/news/2026/07/uk-aisi-caisi-preliminary-assessment-kimi-k3s-cyber-capabilities), independent | 2026-07-23, updated 2026-08-28 | Kimi K3: ExploitBench 32% (GLM-5.2: 24%); arbitrary code execution on 0 of 41 tasks; step 17 of 32 on a network-attack range | Most capable closed models: 20 of 41 on average; step 28.5 | The only government evaluation found; cyber tasks only: "performs significantly below the most recent frontier cyber-capable models" |

What the evidence supports:

1. On vendor-reported agentic-coding benchmarks, the largest open-weight models are at or near the closed frontier as of November 2026, with specific tasks where they are far behind (Program Bench, Terminal-Bench-Science).
2. Those models are 510–1,561 GB. The models a 100k node can hold (167–330 GB) trail the closed frontier by 2–16 points on the vendors' own tables, and closed models have moved on since those tables were published.
3. Independent, same-harness evidence is stale (SWE-bench Verified, February 2026) or lacks 2026 open models (Scale SWE-Bench Pro). Reports that SWE-bench Verified is saturated and that OpenAI stopped reporting it were seen only at search level `[unverified]`.
4. Vendor tables use different harnesses (Claude Code, mini-SWE-agent, each vendor's own), and each vendor chooses which closed scores to cite. Treat cross-card comparisons as indicative.

A wording the evidence supports: "The open models a firm can host on a 100k node trail the frontier cloud models on long-horizon, multi-file coding; the open models that match them need three to ten times the memory."

## Options and trade-offs

**A. Anchor model for the scale test and capstone demo**

| Option | Solo developer on a fixed hour budget | On-prem enterprise buyer |
| --- | --- | --- |
| DeepSeek-V4-Flash-0731 (MIT, 167 GB) | Smallest pull; fits 4x RTX PRO 6000 by size (recipe minimum 200 GB against 384 GB), but the recipe's verified profile is 8x; needs `--trust-remote-code`, a custom tokenizer mode and, for DSpark on RTX PRO 6000, a nightly image (run without speculative decoding first) | MIT; 1M context; the model's origin may be a procurement question for some firms |
| GLM-5.3-Flash (MIT, 205 GB NVFP4 / 328 GB FP8) | Strongest mid-size claims; needs vLLM 0.29.0+ on the nightly image (GLM5Next-capable build) and `VLLM_USE_RUST_FRONTEND=1`; the recipe lists no RTX PRO 6000 profile; FP8 needs 8 GPUs | MIT; natively multimodal, so one model also takes drawings; same origin question |
| Qwen3.5-122B-A10B (Apache-2.0, 84 GB NVFP4) | Runs on one RTX PRO 6000 and on a 128 GB Apple-silicon node, so the same model is tested locally and on the rented node; mature recipes (released February 2026) | Apache-2.0; the oldest of the three (nine months), so the weakest on agentic coding |
| Qwen3.8-27B only (Apache-2.0, 23–31 GB) | Cheapest and simplest; a 1–2 GPU rental is enough | Understates what the node is for; right as the high-concurrency worker, not as the headline |

**B. Rented hardware**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| 4x RTX PRO 6000 Blackwell, 384 GB, about 7–10 USD/h | Keeps the whole rental inside a few hundred dollars; Blackwell, so NVFP4 works | It is the node the buyer can purchase near 100k; benchmark numbers transfer directly |
| 8x RTX PRO 6000, 768 GB, about 14–20 USD/h | Twice the cost; needed for the multi-model layout (P5-04) and for FP8 GLM-5.3-Flash | The stretch purchase |
| 8x H100 or 8x H200, about 16–50 USD/h | The default target of the vLLM recipes, so the least setup risk; breaks the budget | The numbers do not describe a machine the buyer gets for 100k |

**C. Provider type**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| VM provider (Lambda, Hyperstack) | The server runs as on a local Linux machine: systemd, Docker available, one firewall rule for the endpoint port | Closest to a bare-metal install at a firm |
| Container provider (RunPod; Vast.ai `[unverified]`) | Lowest RTX PRO 6000 rates; the server must be the container entrypoint, no Docker inside, unstable port mapping | Exercises a containerized server, which a firm running Kubernetes may want later; not in the workbook |
| Hyperscaler (AWS, Azure, GCP) | Quota request first; roughly 2x the price for the same GPU (Thunder Compute table) | None for this demo |

**D. Where the 24 hours of P3-04 run**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Local-first: implement and test the vLLM engine locally on two 16 GB GPUs under WSL2 (TP=2), rent about 9 h for 4-GPU validation | 61–90 USD; depends on the WSL2 vLLM environment working (the `gpu-env-vllm` brief) | Same deliverable |
| All 24 h on a rented node | 162–450 USD on 4 GPUs; the meter runs while reading logs and editing code | Same deliverable |

**E. Load-test tool**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| GuideLLM | One tool for all three engines; the sweep profile finds the knee without hand-tuning; JSON, CSV and HTML output feed the blogs | Maintained under vllm-project; a buyer's IT team can rerun it |
| `vllm bench serve` | Already installed with vLLM; no report output | vLLM only |
| AIPerf | Similar scope; live dashboard; trace replay | Useful if the buyer standardizes on NVIDIA software |

**F. Retrieval models on local nodes (the `retrieval-stack` brief owns the final choice)**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Qwen3-Embedding-0.6B + Qwen3-Reranker-0.6B | 1.2 GB each; official GGUF for a Vulkan machine; 32K input, so whole functions and long specification sections embed without truncation; MRL shrinks the index | Apache-2.0; the 4B and 8B versions are drop-in upgrades on the node |
| bge-m3 + bge-reranker-v2-m3 | Dense, sparse and ColBERT vectors from one model; a true cross-encoder; 8,192-token input | MIT / Apache-2.0; older (2024) and widely deployed |
| embeddinggemma-2 (+ Qwen3-VL-Reranker for images) | 744M; multimodal, so drawing sheets and code share one index; 8K input | Apache-2.0; newest (2026-09), least field history |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| Buyer reference node | 4x RTX PRO 6000 Blackwell 96 GB (384 GB), with 8x as the stated upgrade | The only 4–8 GPU datacenter-class configuration near 100k USD at late-2026 prices |
| Capstone anchor model | DeepSeek-V4-Flash-0731, conditional on the first rented validation session proving it on 4x RTX PRO 6000; GLM-5.3-Flash NVFP4 tested in the same session as the second candidate. Fallback if neither starts on 4 GPUs: rent 8x RTX PRO 6000 for the capstone (the recipe-verified DeepSeek profile; the 333–466 USD row in 4.5) | MIT, 167 GB, fits 4 GPUs by size (recipe minimum 200 GB), `deepseek_v4` parser registered in vLLM v0.32.0, shortest cold start. No recipe verifies either model on 4x RTX PRO 6000 `[unverified]` |
| Worker model on rented and local nodes | Qwen3.8-27B: NVFP4 under vLLM on the node (`nvidia/Qwen3.8-27B-NVFP4` is the recipe's RTX PRO 6000 variant); Q4_K_M under llama.cpp on a local two-GPU CUDA node | Apache-2.0, vision-capable, runs on every machine, documented `qwen3_coder` parser |
| Apple-silicon profile model (optional) | Qwen3.5-122B-A10B MLX 4-bit | Apache-2.0, 69.6 GB, 55–66 tokens/s measured at 4K–32K on an M5 Max, 262K native context |
| Local FIM model | Qwen2.5-Coder-7B-Instruct Q4_K_M, replaced by the P3-02 fine-tune when it exists | Apache-2.0, documented FIM tokens, 4.7 GB leaves the second GPU free |
| Vulkan profile (optional) | Qwen3-Embedding-0.6B + Qwen3-Reranker-0.6B, plus Qwen3.6-35B-A3B as the second model | Apache-2.0; MoE models are the fast case on that hardware; leaves memory for indexes |
| Rented node | 4x RTX PRO 6000 on a VM provider (Hyperstack first); RunPod only if the server runs as a container entrypoint | Matches the buyer's node, about 7–10 USD/h, satisfies SSH, supervisor and port needs |
| P3-04 working mode | Local-first on two 16 GB GPUs, developing against a model that fits 2x 16 GB with margin (not Qwen3.8-27B NVFP4); three rented validation sessions of about 3 h, the first of which proves the anchor model on 4 GPUs | Holds the engine rental under 100 USD |
| Planned cloud budget | 300 USD planned, 500 USD ceiling | The lean path totals 225–305 USD; the ceiling covers one failed session and a price rise |
| Benchmark tool | GuideLLM v0.8.1, cross-checked once with `vllm bench serve` | One tool across MLX, llama.cpp and vLLM endpoints |
| Demo mode | A recorded run on the rented GPU plus the local endpoints live; go live on the rented GPU only if it is up 90 minutes before the slot | Takes capacity and cold-start risk out of the day |
| Routing-policy rationale (SDD-10) | State it as "the hosted-size model trails; tagged workloads stay local regardless", and make the capability tier of each model a policy input, not a constant | The gap is closing at the top and differs per model; a hard-coded assumption dates within a quarter |
| Model catalog in the serving layer (separate Herd project) | Per model, store: license id, a commercial-on-prem flag, minimum vLLM version, tool-call parser, reasoning parser, tokenizer mode, extra flags and environment variables | Section 1 shows all of these differ per checkpoint and change with each release |

## Risks, gotchas and unknowns

- **Model churn.** The anchor candidates are two to three months old and the leaders are days old (Kimi K3.1 Pro 2026-11-02, DeepSeek-V4.1-Flash-1017 2026-10-17). By the capstone (March 2027) these picks will be superseded. Trigger: a new MIT or Apache-2.0 model under 330 GB with a published vLLM recipe. Fallback: repeat section 1 in the week before P3-04 and again before P5-05; keep model choice in Herd configuration, not in code.
- **vLLM version coupling.** New models need recent vLLM (0.25–0.29+), sometimes a nightly image, a Rust-frontend flag or a specific FlashInfer build. A vLLM-based serving path has to pin a vLLM version per model and pass arbitrary flags and environment variables through.
- **NVFP4 and FP4 experts are Blackwell-oriented.** The GLM-5.3-Flash NVFP4 variant "requires Blackwell"; the DeepSeek recipe ties the FP4 indexer cache to SM100 hardware. On H100 and L40S nodes the usable variant is larger (FP8) or unverified. Local Blackwell-generation GPUs help local testing.
- **TP=2 on 2x 16 GB is not documented.** The Qwen3.8-27B recipe covers 2x 32 GB and gives 32 GB as the NVFP4 minimum (24 GB for its INT4 and MXFP4 variants). The local-first plan for P3-04 must not depend on this model: build the engine against a smaller model first. Whether NVFP4 at TP=2 leaves a usable context on 16 GB cards has to be measured; the fallback is llama.cpp with the Q4_K_M GGUF split across both GPUs.
- **Container-only providers break a Docker-based engine.** If the serving stack launches vLLM through its Docker image, RunPod cannot host it. Decide process launch versus container launch before choosing the provider.
- **RunPod proxy timeout.** The 100-second HTTP proxy limit cuts long responses; use the direct TCP mapping and expect the external port to change after a reset.
- **Capacity.** No provider page read guarantees an on-demand 4x or 8x node at a given hour, and a hibernated Hyperstack VM needs its flavor in stock to restore. Rehearse on the same provider and keep a second provider account funded.
- **Prices are rising.** The RTX PRO 6000 purchase price is about 87% above its launch MSRP at the 15,999–16,000 USD listings (55% at the unverified 13,250 USD figure); RunPod's RTX PRO 6000 rate rose in October 2026 and Lambda's list changes on 2026-11-16 (direction not confirmed; its current prices need a login). Budgets written in November may be low by January.
- **License wording.** The Qwen Community License 1.0 requires a separate license if the licensee "conducts a Model as a Service or AI Work Assistant business", where an AI Work Assistant is "an independent AI-powered product primarily designed for AI-assisted coding or office productivity". A buyer's internal use is exempt. Whether a consultant deploying a coding-assistant platform built on Qwen3.8-Flash-Next falls under that clause is a legal question; not using that model as a default avoids it. This is not legal advice.
- **Model origin.** Every anchor candidate except Mistral Small 4, gpt-oss-120b and Beam comes from a China-based lab. Firms with government work may restrict that. Keep one alternative benchmarked (gpt-oss-120b or Mistral Small 4 119B, both Apache-2.0 and under 85 GB at 4-bit).
- **Drawing understanding is unproven.** Published benchmarks show strong OCR and weak symbol counting and spatial reasoning. A capstone claim that a model "reads drawings" needs its own small evaluation set, or should be limited to title-block and text extraction.
- **Unknowns:** Apple-silicon throughput beyond the M5 Max; usable GPU memory under Vulkan on unified-memory Linux hardware; llama.cpp tool-call handler coverage for Qwen3.8 and GLM-5.3-Flash; mlx-lm server tool calling; Lambda's prices before 2026-11-16 and its filesystem rate; Vast.ai live prices and instance type; integrator quotes for 4x and 8x RTX PRO 6000 servers; multi-GPU limits per RunPod pod; whether RunPod or Hyperstack have 4x RTX PRO 6000 capacity on a given day; whether DeepSeek-V4-Flash-0731 or GLM-5.3-Flash NVFP4 start under vLLM on 4x RTX PRO 6000.

## Things that contradict the plan's assumptions

1. **"70B–400B-class open models" is no longer where the best open models are** (HANDOFF). The leading open-weight releases are 501B–2.8T parameters and 510–1,561 GB on disk. The 70B–400B class still exists and is what a 100k node runs, but it is the mid tier.
2. **About 100k USD does not buy a 4–8 GPU node of H100, H200 or B200 class.** Eight-GPU HGX H200 and B200 servers are quoted at 320k–550k USD `[unverified, search-level]`. At 13k–16k USD per RTX PRO 6000 Blackwell card, 100k buys about 4 GPUs in a server; 8 GPUs is quoted at 100k–150k or more.
3. **The assumption that hardware is not the constraint is contradicted.** The open models that match the closed frontier on vendor benchmarks need 510–1,561 GB of GPU memory; the buyer's node has 384–768 GB. Hardware is the binding constraint on which open model the firm can run, and that is the accurate justification for the routing policy.
4. **"Best open models trail frontier labs on autonomous multi-file coding" is only partly true in November 2026.** It holds for node-sized models and on the independent boards that exist; it is not clearly true for the largest open models on vendor-reported tables (section 7). The risk and its fallback (hybrid routing) stand; the stated reason needs the rewording in section 7.
5. **A rental budget of a few hundred dollars holds only on the lean path.** The historical workbook placed P3-04's 24 h on a rented NVIDIA node, and the schedule places the capstone on a rented 4-8 GPU node; taken literally on H100-class hardware that is 616–1,294 USD, and 1,205–2,074 USD on 8x H200. The rental is also a cloud cost the hour plan does not track, so it needs its own planned cloud budget line.
6. **A separate vision-language model for drawings on the multi-model node** is partly superseded: the current general models (Qwen3.8, GLM-5.3-Flash, DeepSeek-V4.1-Flash) accept images natively. A multi-model layout is still justified by an embedder, a reranker and a small fast worker, so P5-04 keeps its purpose with a different model list.
7. **"70B at 4-bit under MLX; 100B+ fits" (HANDOFF) understates large unified-memory machines.** 120B-class MoE models run at 55–88 tokens/s on an M5 Max 128 GB. The statement is right in direction and dated in detail.

## Sources

All accessed 2026-11-05.

Repository and planning files
- Workspace `HANDOFF.md` — buyer, hardware profiles, rented-node scope.
- The original program proposal — buyer statement, the "trail frontier labs" risk, the cloud budget.
- Program schedule: P3-04, P5-04 and P5-05 hours and dates; multi-model serving and fallbacks.

Model cards, licenses and file listings (Hugging Face; metadata through `https://huggingface.co/api/models/<id>?blobs=true`)
- https://huggingface.co/zai-org/GLM-5.3-Flash and https://huggingface.co/zai-org/GLM-5.3 (with `/blob/main/LICENSE`) — parameters, licenses, benchmark table against Opus 4.8, Fable 5 and GPT-5.6 Sol.
- https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731, https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017, https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash, https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-0813 — MIT license, sizes, vLLM command, benchmark tables against Opus-4.8 and Opus 5.
- https://huggingface.co/moonshotai/Kimi-K3.1-Pro (with LICENSE) and https://huggingface.co/moonshotai/Kimi-K2.7-Code (LICENSE) — 2.8T parameters, license clauses, benchmark table including BenchCAD.
- https://huggingface.co/Qwen/Qwen3.8-27B, https://huggingface.co/Qwen/Qwen3.8-Flash-Next (with LICENSE), https://huggingface.co/Qwen/Qwen3.5-397B-A17B, https://huggingface.co/Qwen/Qwen3.5-122B-A10B, https://huggingface.co/Qwen/Qwen3.6-35B-A3B, https://huggingface.co/Qwen/Qwen3-Coder-Next, https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B — parameters, licenses, context lengths, serving flags, benchmark table against Opus 4.6 Max.
- https://huggingface.co/reflection/Beam-1.0-501B-A23B — Apache-2.0, 501B / 23B, SWE-bench scores per precision.
- https://huggingface.co/MiniMaxAI/MiniMax-M3 (with LICENSE), https://huggingface.co/mistralai/Mistral-Medium-3.5-128B (LICENSE), https://huggingface.co/mistralai/Devstral-2-123B-Instruct-2512 (LICENSE), https://huggingface.co/mistralai/Codestral-22B-v0.1 — restrictive license terms.
- https://huggingface.co/mistralai/Mistral-Small-4-119B-2603, https://huggingface.co/openai/gpt-oss-120b, https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL, https://huggingface.co/google/gemma-4-31B-it — license, size, context, serving flags.
- Quantized builds (sizes per quantization): https://huggingface.co/unsloth/Qwen3.8-27B-GGUF, https://huggingface.co/unsloth/Qwen3.8-27B-NVFP4, https://huggingface.co/cyankiwi/Qwen3.8-27B-AWQ-INT4, https://huggingface.co/Qwen/Qwen3.8-27B-FP8, https://huggingface.co/lmstudio-community/Qwen3.8-27B-MLX-4bit, https://huggingface.co/unsloth/GLM-5.3-Flash-GGUF, https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4, https://huggingface.co/nvidia/DeepSeek-V4-Flash-NVFP4, https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF, https://huggingface.co/Qwen/Qwen3.8-Flash-Next-FP8, https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4, https://huggingface.co/unsloth/Qwen3.5-122B-A10B-GGUF, https://huggingface.co/mlx-community/Qwen3.5-122B-A10B-4bit, https://huggingface.co/nvidia/Qwen3.5-122B-A10B-NVFP4, https://huggingface.co/Qwen/Qwen3.5-397B-A17B-GPTQ-Int4, https://huggingface.co/unsloth/Qwen3-Coder-Next-GGUF, https://huggingface.co/lmstudio-community/Qwen3-Coder-Next-MLX-8bit, https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF, https://huggingface.co/mlx-community/Mistral-Small-4-119B-2603-4bit, https://huggingface.co/mistralai/Mistral-Small-4-119B-2603-NVFP4, https://huggingface.co/ggml-org/gpt-oss-120b-GGUF.
- Small code models: https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct and https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct (with their `-GGUF` and `-AWQ` repositories), https://huggingface.co/JetBrains/Mellum2.1-12B-A2.5B-Thinking, https://huggingface.co/JetBrains/Mellum2-12B-A2.5B-Base, https://huggingface.co/zed-industries/zeta-2.1, https://huggingface.co/sweepai/sweep-next-edit-v2-7B, https://huggingface.co/Qwen/Qwen3.5-9B.
- Retrieval models: https://huggingface.co/Qwen/Qwen3-Embedding-0.6B (also 4B, 8B and `-GGUF`), https://huggingface.co/google/embeddinggemma-2, https://huggingface.co/ggml-org/embeddinggemma-2-GGUF, https://huggingface.co/BAAI/bge-m3, https://huggingface.co/nomic-ai/nomic-embed-code, https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B, https://huggingface.co/jinaai/jina-embeddings-v5-omni-small, https://huggingface.co/Qwen/Qwen3-Reranker-0.6B, https://huggingface.co/BAAI/bge-reranker-v2-m3, https://huggingface.co/nvidia/Nemotron-3.5-Rerank-8B-BF16, https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B, https://huggingface.co/jinaai/jina-reranker-v3.5.
- OCR: https://huggingface.co/deepseek-ai/DeepSeek-OCR-2, https://huggingface.co/zai-org/GLM-OCR.

Serving and benchmarking software
- https://docs.vllm.ai/en/latest/features/tool_calling.html — tool-calling flags and parser list.
- https://recipes.vllm.ai/zai-org/GLM-5.3-Flash, https://recipes.vllm.ai/Qwen/Qwen3.8-27B, https://recipes.vllm.ai/deepseek-ai/DeepSeek-V4-Flash (each also as `<url>.json`) — serve commands, minimum versions, hardware profiles, per-variant VRAM minimums, memory figures, KV capacity.
- https://github.com/vllm-project/vllm/blob/v0.32.0/vllm/tool_parsers/__init__.py — tool-call parser names registered in the v0.32.0 release.
- https://github.com/vllm-project/vllm/releases — v0.32.0 (2026-10-18), v0.33.0rc3 (2026-11-02).
- https://docs.vllm.ai/en/latest/benchmarking/cli/ — `vllm bench` subcommands and metrics.
- https://github.com/ggml-org/llama.cpp/blob/master/docs/function-calling.md — `--jinja`, native and generic tool-call handlers.
- https://github.com/ggml-org/llama.cpp/releases — v0.9.0 (2026-11-04).
- https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md and https://github.com/ggml-org/llama.cpp/blob/master/tools/server/bench/README.md — llama-bench options; k6 server bench.
- https://github.com/ml-explore/mlx-lm/releases — v0.32.2 (2026-10-16).
- https://github.com/vllm-project/guidellm — v0.8.1, CLI syntax, metrics, outputs.
- https://github.com/ai-dynamo/aiperf — v0.13.0, CLI syntax, metrics.
- https://github.com/QwenLM/Qwen2.5-Coder — FIM prompt format.

Rental and hardware prices
- https://lambda.com/pricing and https://docs.lambda.com/public-cloud/on-demand/ — on-demand list effective 2026-11-16, instance shapes, VM and firewall behavior.
- https://www.runpod.io/pricing, https://docs.runpod.io/pods/overview, https://docs.runpod.io/pods/configuration/expose-ports — per-GPU rates, storage rates, container limits, proxy timeout, port mapping.
- https://www.hyperstack.cloud/gpu-pricing, https://docs.hyperstack.cloud/docs/virtual-machines/hibernation/ and https://docs.hyperstack.cloud/docs/hardware/flavors/ — per-GPU rates, storage, egress, billing granularity, hibernation, GPU counts per flavor.
- https://vast.ai/pricing — billing model (live prices did not load).
- https://www.coreweave.com/pricing — 8-GPU instance rates, storage, egress.
- Search-level only, pages not opened: https://www.amcompute.com/appraisals/rtx-pro-6000, https://www.amcompute.com/gpu-server-values/h200, https://www.amcompute.com/gpu-server-values/b200 — server price ranges.
- https://www.thundercompute.com/blog/nvidia-rtx-pro-6000-pricing (updated 2026-11-03) — RTX PRO 6000 purchase and rental prices, edition differences, H100 card price.

Throughput
- https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/ (2026-03-11) — M5 Max 128 GB, RTX PRO 6000 and RTX 5090 tokens/s.

Capability gap and drawings
- https://github.com/SWE-bench/swe-bench.github.io/blob/master/data/leaderboards.json — SWE-bench Verified entries through 2026-02-26.
- https://labs.scale.com/leaderboard/swe_bench_pro_public — SWE-Bench Pro public leaderboard.
- https://www.nist.gov/news-events/news/2026/07/uk-aisi-caisi-preliminary-assessment-kimi-k3s-cyber-capabilities — UK AISI and CAISI assessment of Kimi K3.
- https://arxiv.org/abs/2601.04819 — AECV-Bench. https://arxiv.org/abs/2606.03410 — Enginuity.
- Search-level only, page not opened: https://huggingface.co/docs/hub/en/models-downloading — `HF_XET_HIGH_PERFORMANCE`.

## Verification log (2026-11-05)

Fact-check pass over the claims the recommendations rest on. Each source below was opened on 2026-11-05. Verdicts: CONFIRMED (the opened source says what the brief says), CORRECTED (the brief was changed), UNVERIFIABLE (no primary source was opened or the source does not state it). Rows not listed here were not re-checked and keep their original status and tags.

| Claim | Verdict | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- |
| DeepSeek-V4-Flash-0731 is MIT, 167 GB on disk, 304B by safetensors count; vLLM flags `--tool-call-parser deepseek_v4 --reasoning-parser deepseek_v4 --tokenizer-mode deepseek_v4 --trust-remote-code`, vLLM 0.25.0+ | CONFIRMED | `https://huggingface.co/api/models/deepseek-ai/DeepSeek-V4-Flash-0731?blobs=true` (166.9 GB, `license: mit`, 304,180,418,494 parameters); `https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731/resolve/main/LICENSE`; `https://recipes.vllm.ai/deepseek-ai/DeepSeek-V4-Flash.json` (variant `default`: `min_vllm_version` 0.25.0) | The "284B / 13B" figure lost its `[unverified, search-level]` tag: the recipe states it |
| DeepSeek-V4-Flash-0731 "fits 4x RTX PRO 6000 with KV headroom"; H100 "reports of 4x TP=4 and 8x" | CORRECTED | `https://recipes.vllm.ai/deepseek-ai/DeepSeek-V4-Flash.json` (`vram_minimum_gb` 200; `supported_hardware` lists `rtx_pro_6000_8x` only, with the nightly image as its override); recipe page section "H100 (8x80 GB)" (8x report served on 0.26.0 and failed on 0.27.0; the 4x TP4 report is "for the separate DSpark checkpoint") | Bottom line 3, table 1.1, table 3.2, option A, the anchor-model default and the unknowns list now say the 4-GPU fit is by size only and unverified; the 4x H100 report is attributed to the preview checkpoint; an 8x RTX PRO 6000 fallback is added to the anchor default |
| GLM-5.3-Flash is MIT, 320B / 18B, 328 GB FP8, NVFP4 205 GB; flags `--tool-call-parser glm47 --reasoning-parser glm47 --tokenizer-mode glm5_next`; vLLM 0.29.0+; "4x RTX PRO 6000 (NVFP4)" | CORRECTED | `https://huggingface.co/api/models/zai-org/GLM-5.3-Flash?blobs=true` (328.4 GB, `mit`); `https://huggingface.co/api/models/nvidia/GLM-5.3-Flash-NVFP4?blobs=true` (204.5 GB, `mit`); `https://recipes.vllm.ai/zai-org/GLM-5.3-Flash.json` (`min_vllm_version` 0.29.0, `nightly_required: true`, verified hardware `h100`, `b200`, `gb200`, `mi355x`, `ascend_950pr_8x`; FP8 `vram_minimum_gb` 386, NVFP4 229 with model id `RedHatAI/GLM-5.3-Flash-NVFP4`) | License, sizes and flags stand. Added: nightly image required; no RTX PRO 6000 profile in the recipe (the 4x and 8x fits are by size and tagged `[unverified]`); the recipe's NVFP4 variant is the RedHatAI build (198 GB) |
| Qwen3.8-27B is Apache-2.0, 55.6 GB BF16, NVFP4 23.4 GB, GGUF Q4_K_M 16.5 GB and Q8_0 29.0 GB; flags `--enable-auto-tool-choice --tool-call-parser qwen3_coder --reasoning-parser qwen3`; vLLM 0.17.0+ | CONFIRMED | `https://huggingface.co/api/models/Qwen/Qwen3.8-27B?blobs=true`; `.../unsloth/Qwen3.8-27B-NVFP4?blobs=true` (23.4 GB); `.../unsloth/Qwen3.8-27B-GGUF?blobs=true` (16.46 and 29.05 GB); `https://recipes.vllm.ai/Qwen/Qwen3.8-27B.json` | None |
| Qwen3.8-27B NVFP4 at TP=2 on a 2x 16 GB local node "would leave roughly 4-5 GB per card for KV cache" and is a local pick | CORRECTED | `https://recipes.vllm.ai/Qwen/Qwen3.8-27B` (2x RTX 5090 table: 10.64-12.02 GiB weights per GPU; "One card has 31.4 GiB usable ... NVFP4 fits only with CUDA graphs off") and its `.json` (NVFP4 `vram_minimum_gb` 32; INT4 and MXFP4 24; no 16 GB hardware profile) | The headroom is restated as shared by CUDA context, activations and KV cache and tagged `[unverified]`; llama.cpp Q4_K_M is the local default; vLLM TP=2 with this model is an experiment; the P3-04 default says to build the engine against a smaller model |
| vLLM parser names: `deepseek_v4`, `glm47`, `qwen3_coder` exist; the general page lists `beam` and `muse` | CORRECTED | `https://raw.githubusercontent.com/vllm-project/vllm/v0.32.0/vllm/tool_parsers/__init__.py` (registers `deepseek_v4`, `glm47`, `qwen3_coder`; no `beam` or `muse`); the same file on `main` (registers both); `https://raw.githubusercontent.com/vllm-project/vllm/v0.32.0/docs/features/tool_calling.md` (`--tool-strict-level`, `tool_choice="required"` as of 0.8.3) | Section 1.6 now says `beam` and `muse` are main-branch only and that the three recommended parsers are in the v0.32.0 release |
| Versions: vLLM v0.32.0 (2026-10-18) and v0.33.0rc3 (2026-11-02); mlx-lm v0.32.2 (2026-10-16); GuideLLM v0.8.1 (2026-10-08), Apache-2.0; AIPerf v0.13.0 (2026-09-24); llama.cpp "latest release tag v0.9.0 (2026-11-04)" | CORRECTED | `https://api.github.com/repos/<owner>/<repo>/releases` for `vllm-project/vllm`, `ml-explore/mlx-lm`, `vllm-project/guidellm`, `ai-dynamo/aiperf`, `ggml-org/llama.cpp` | All versions and dates confirmed. llama.cpp wording changed: v0.9.0 is the latest non-pre-release tag; `bNNNNN` build tags (b12128 on 2026-11-05) are pre-releases. The AIPerf license was not re-read |
| GuideLLM command syntax (`guidellm run --backend kind=openai_http,target=... --profile kind=sweep --constraint kind=max_duration,seconds=30 --data kind=synthetic_text,...`), the six profiles, `benchmarks.json` and `benchmarks.csv` outputs, optional HTML | CONFIRMED | `https://raw.githubusercontent.com/vllm-project/guidellm/v0.8.1/README.md` lines 131-135, 144-150, 176-178, 235-240 | None |
| GLM-5.3-Flash KV anchor: 14.92M-token pool, "113.81x max concurrency" at 128K on 4x MI355X; "a BF16 KV cache gives 8.87M tokens" | CORRECTED | `https://recipes.vllm.ai/zai-org/GLM-5.3-Flash` ("the BF16 checkpoint reports an 8.87M-token KV pool at the same TP and context") | "BF16 KV cache" changed to "BF16 checkpoint" |
| RunPod per-GPU rates (RTX PRO 6000 1.69 / 2.49, H100 SXM 2.69 / 3.99, H100 PCIe 1.99 / 2.89, H200 3.59 / 5.29, B200 5.98 / 7.99, L40S 0.79 / 1.09), storage rates, no egress fee | CONFIRMED | `https://www.runpod.io/pricing`; `https://docs.runpod.io/pods/overview` ("billed by the second with no fees for ingress/egress") | None |
| RunPod pods: no Docker inside, 100-second proxy limit with a 524 error, external TCP ports change on reset, no UDP | CONFIRMED | `https://docs.runpod.io/pods/overview`; `https://docs.runpod.io/pods/configuration/expose-ports` | None. The per-pod GPU maximum is not on `https://docs.runpod.io/references/gpu-types` and stays `[unverified]` |
| Hyperstack rates (RTX PRO 6000 SE 1.85, H100 2.50 / 2.60 / 3.20, H200 SXM 3.99, B200 6.00, L40 1.00), per-minute billing, free egress, storage about 0.07 per GB-month; hibernation behavior; "4x and 8x shapes not confirmed" | CORRECTED | `https://www.hyperstack.cloud/gpu-pricing` (0.000096774 USD per GB-hour); `https://docs.hyperstack.cloud/docs/virtual-machines/hibernation/`; `https://docs.hyperstack.cloud/docs/hardware/flavors/` (`n3-RTX-PRO6000-SEx1/x2/x4/x8`, CANADA-1) | Prices and hibernation confirmed. Section 4.1 now states that 4x and 8x RTX PRO 6000 flavors exist; 4.3 notes that B200-SXM and spot flavors cannot hibernate |
| Lambda list (8x H100 4.59, 4x 4.69, 2x 4.79, 1x SXM 4.89; 8x B200 7.69, 4x 7.79), effective 2026-11-16, current prices behind login; port 22 only by default; Ubuntu 22.04 default image; no stop action | CONFIRMED | `https://lambda.com/pricing` ("These prices take effect November 16, 2026, at 00:00 UTC"); `https://docs.lambda.com/public-cloud/on-demand/` | None in section 4. The risks bullet no longer says rates "rose in November": the direction of Lambda's change is not shown |
| CoreWeave 8-GPU instance rates (H100 49.24, H200 50.44, B200 68.80, RTX PRO 6000 20.00, L40S 18.00), storage 0.07, free egress | CONFIRMED | `https://www.coreweave.com/pricing` (the 20.00 rate is the "High Memory" RTX PRO 6000 Server Edition instance) | None |
| License exclusions: Mistral Medium 3.5 and Devstral 2 (20M USD monthly revenue), Qwen Community License 1.0 (Model-as-a-Service and AI Work Assistant clause, internal-use carve-out), MiniMax-M3 (20M USD yearly) | CORRECTED | `https://huggingface.co/<id>/resolve/main/LICENSE` for `mistralai/Mistral-Medium-3.5-128B`, `mistralai/Devstral-2-123B-Instruct-2512`, `Qwen/Qwen3.8-Flash-Next`, `MiniMaxAI/MiniMax-M3` | Quotations confirmed. Bottom line 4 reworded: the MiniMax threshold applies to the revenue of the products or services using the model, not to company revenue |
| RTX PRO 6000 purchase prices: launch MSRP 8,565 USD; 16,000 USD (NVIDIA Marketplace) and 15,999+ USD (Newegg, B&H); RunPod rate rose 2.09 to 2.49 on 2026-10-09; H100 PCIe 25,000-30,000 USD; "55-87% above MSRP" | CORRECTED | `https://www.thundercompute.com/blog/nvidia-rtx-pro-6000-pricing` (updated 2026-11-03; a secondary source, no vendor store page was opened) | The risks bullet now ties 87% to the confirmed listings and 55% to the unverified 13,250 USD figure |
| Server prices: 8-GPU RTX PRO 6000 at 100k-150k USD, HGX H200 320k-420k, HGX B200 360k-550k, L40S 8,800 USD per card, NVIDIA store 13,250 USD | UNVERIFIABLE | No page opened (the brief already marks these search-level) | None; tags kept. The "100k buys about 4 GPUs" conclusion rests on card prices only |
| Apple-silicon throughput: Qwen3.5-122B-A10B MLX 4-bit at 65.9 / 60.6 / 54.9 tokens/s (4K / 16K / 32K) on an M5 Max 128 GB; RTX PRO 6000 and RTX 5090 rows | CONFIRMED | `https://www.hardware-corner.net/m5-max-local-llm-benchmarks-20261233/` (2026-03-11; `mlx_lm` for the Mac rows, software for the RTX PRO 6000 rows not stated) | None |
| Qwen3.6-35B-A3B GGUF Q6_K 29.2 GB and Q8_0 37.8 GB | CORRECTED | `https://huggingface.co/api/models/unsloth/Qwen3.6-35B-A3B-GGUF?blobs=true` (UD-Q6_K 29.31 GB, Q8_0 36.90 GB) | Sizes changed to 29.3 and 36.9 GB; range to 29-37 GB |
| Other sizes and licenses used in the picks: Qwen3.5-122B-A10B (250 GB, Apache-2.0), MLX 4-bit 69.6 GB, NVFP4 84 GB; Qwen2.5-Coder-7B GGUF Q4_K_M 4.68 GB and Q8_0 8.1 GB; Qwen3-Embedding-0.6B and Qwen3-Reranker-0.6B (1.2 GB each, Apache-2.0); Kimi K3.1 Pro 1,561 GB; DeepSeek-V4.1-Flash-1017 510 GB; GLM-5.3 756 GB; Qwen3.8-Flash-Next 360 GB | CONFIRMED | `https://huggingface.co/api/models/<id>?blobs=true` for each repository | None |
| Capability-gap evidence: SWE-bench Verified entries (2026-02-17 to 2026-02-26), Scale SWE-Bench Pro board, and the vendor tables on the DeepSeek-V4-Flash-0731, Qwen3.8-27B and Kimi K3.1 Pro cards | CONFIRMED | `https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json`; `https://labs.scale.com/leaderboard/swe_bench_pro_public`; the three model cards | None. The GLM-5.3, DeepSeek-V4.1-Flash-1017 and Beam cards, the NIST page and the two arXiv papers were not re-opened |
| llama.cpp tool calling (`--jinja`, native handler list, Generic fallback, `parallel_tool_calls`); Qwen2.5-Coder FIM tokens; `vllm bench serve` metrics (TTFT, TPOT, ITL) | CONFIRMED | `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/function-calling.md` lines 4-25; `https://raw.githubusercontent.com/QwenLM/Qwen2.5-Coder/main/README.md` line 156; `https://raw.githubusercontent.com/vllm-project/vllm/v0.32.0/docs/benchmarking/cli.md` | None. The `--request-rate` and `--save-result` flags were not individually checked |
| File citations (HANDOFF) | CONFIRMED | Workspace HANDOFF.md | None |
| Arithmetic in the node-price table, the download-time table and the budget test (4.1, 4.4, 4.5) | CONFIRMED | Recomputed from the confirmed per-GPU rates | None |
| Still open and not confirmable from a source: Apple-silicon throughput beyond the M5 Max; GPU memory addressable by Vulkan on unified-memory Linux hardware; llama.cpp and mlx-lm tool-call handling for Qwen3.8 and GLM-5.3-Flash; Vast.ai live prices; Hugging Face download rates; Vulkan throughput on a unified-memory node | UNVERIFIABLE | No primary source found or opened | None; existing `[unverified]` tags kept |
