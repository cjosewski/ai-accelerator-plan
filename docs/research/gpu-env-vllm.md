# WSL2, CUDA, PyTorch and vLLM on a single-GPU development host; vLLM behind Herd — research brief
_Feeds: SDD-12, MASTER_PLAN (environment setup); the Herd-side items feed the separate Herd project. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions used below: `[unverified]` = not confirmed in a primary source opened on 2026-11-05; `[estimate]` = arithmetic or judgment by the researcher, not a published number; `PROPOSED` = a recommendation for Chad to accept or reject. GitHub release pages show day and month only; the year 2026 is taken from PyPI and Docker Hub timestamps on the same artifacts.

## Bottom line

- **Version stack to pin today:** vLLM **0.33.0** (released 2 Nov 2026) hard-pins `torch==2.14.0`, needs Python 3.11–3.14, and its release wheels and Docker images are **CUDA 13.0 only** (the cu129 wheels and images stopped with this release) ([vLLM releases](https://github.com/vllm-project/vllm/releases), [PyPI metadata](https://pypi.org/pypi/vllm/json)). PyTorch 2.15.0 (28 Oct 2026) is the newest stable, but neither vLLM 0.33.0 nor Unsloth (`torch<2.15.0`) accepts it yet ([PyTorch 2.15.0 notes](https://github.com/pytorch/pytorch/releases/tag/v2.15.0), [Unsloth PyPI](https://pypi.org/pypi/unsloth/json)).
- **"CUDA 12.8+" in HANDOFF.md §5 is a floor, not the target.** The practical target is CUDA 13.0 user-space libraries (shipped inside the pip wheels) on a Windows driver from the R580 branch or newer; CUDA 13 wheels need driver 580+ ([PyTorch 2.15.0 notes](https://github.com/pytorch/pytorch/releases/tag/v2.15.0)). Only the Windows driver is installed; no Linux NVIDIA driver goes inside WSL ([NVIDIA CUDA on WSL guide v13.5](https://docs.nvidia.com/cuda/wsl-user-guide/index.html)).
- **WSL2 has one vLLM-specific switch, `VLLM_WSL2_ENABLE_PIN_MEMORY=1`, and at 0.33.0 it is optional, not required.** vLLM turns pinned memory off on WSL2 by default; mid-2026 builds (0.20.x to 0.23) then failed with `RuntimeError: UVA is not available` until the variable was set ([vLLM issue #43381](https://github.com/vllm-project/vllm/issues/43381), [PR #41496](https://github.com/vllm-project/vllm/pull/41496)). The 0.33.0 source instead uses an explicit-copy buffer (`NonUvaBuffer`) when pinned memory is off ([buffer_utils.py at v0.33.0](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/v1/worker/gpu/buffer_utils.py), lines 44-61 and 83; [PR #60215](https://github.com/vllm-project/vllm/pull/60215)). Start without the variable; set it only if the UVA error appears or a feature that needs pinned memory is used (the `envs.py` comment names CPU offloading). Not run on this hardware `[unverified]`.
- **Tensor parallelism across the two 16 GB cards is a supported vLLM feature (`--tensor-parallel-size 2`), but no report was found of it working on WSL2 with consumer Blackwell cards.** It is the one real unknown of the Phase 1 smoke test. Fallbacks: `--disable-custom-all-reduce`, `NCCL_P2P_DISABLE=1`, or one model per GPU ([parallelism docs](https://docs.vllm.ai/en/stable/serving/parallelism_scaling/), [troubleshooting](https://docs.vllm.ai/en/stable/usage/troubleshooting/)).
- **What fits on 2 x 16 GB** `[estimate]`: about 29 GB usable at vLLM's default `--gpu-memory-utilization 0.92`. BF16: up to ~8B parameters. 8-bit (FP8/INT8): up to ~20B. 4-bit (AWQ/GPTQ/W4A16): up to ~32B with a short context. 70B does not fit in any format vLLM serves well.
- **GGUF and bitsandbytes are now out-of-tree plugins in vLLM** (`vllm-gguf-plugin`, `vllm-bnb-plugin`); GGUF support is described as "highly experimental and under-optimized" ([GGUF page](https://docs.vllm.ai/en/stable/features/quantization/gguf/), [bnb page](https://docs.vllm.ai/en/stable/features/quantization/bnb/)). Herd's vLLM engine should serve Hugging Face safetensors repos (AWQ, GPTQ, llm-compressor, FP8), not Herd's existing GGUF library.
- **vLLM serves one base model per process**; multiple models on one port is "not currently supported" and the docs say to run one server per model behind a routing layer ([vLLM FAQ](https://docs.vllm.ai/en/stable/usage/faq/)). LoRA adapters on that one base model are the exception.
- **`--api-key` is not a security boundary.** It covers only `/v1`, `/v2`, `/inference` and `/cohere`; `/health`, `/metrics`, `/tokenize`, `/invocations`, `/rerank`, `/score`, `/pooling` and `/classify` stay open ([vLLM security page](https://docs.vllm.ai/en/stable/usage/security/)). vLLM must bind to loopback and be reached only through an authenticating layer; the gateway treats it as an internal endpoint.
- **vLLM does not run on native Windows** ([install docs](https://docs.vllm.ai/en/stable/getting_started/installation/gpu.html)). On a Windows development host vLLM runs inside WSL2 (or on a Linux node), so whatever supervises it runs on Linux; this is consistent with P3-04 depending on P2-06 (headless daemon). How Herd arranges it belongs to the separate Herd project.
- **llama.cpp on Linux + NVIDIA:** llama.cpp now publishes prebuilt Linux CUDA binaries (`ubuntu-cuda-12.8-x64`, `ubuntu-cuda-13.4-x64`) ([llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)); the remaining Linux + NVIDIA work is on the Herd side (Findings 5).

## Findings

### 1. Current consumer NVIDIA GPUs under WSL2 as of November 2026

**Driver.** Install only the Windows NVIDIA driver. NVIDIA's guide: "This is the only driver you need to install. Do not install any Linux display driver in WSL"; the Windows driver is stubbed into WSL as `libcuda.so`, and installing `cuda-drivers` or `nvidia-open` inside WSL overwrites it ([NVIDIA CUDA on WSL guide v13.5, last updated 2 Nov 2026](https://docs.nvidia.com/cuda/wsl-user-guide/index.html)).

| Requirement | Minimum Windows driver | Source |
| --- | --- | --- |
| Current consumer GPUs supported at all | Covered by the CUDA rows below | – |
| CUDA 12.8 GA | >= 570.65 | [CUDA Toolkit release notes](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html) |
| CUDA 12.9 GA | >= 576.02 | same |
| Any CUDA 13.x | >= 580 (R580 branch for 13.0, R595 for 13.2, R615 for 13.4) | same; [PyTorch 2.15.0 notes](https://github.com/pytorch/pytorch/releases/tag/v2.15.0) |

The newest NVIDIA consumer driver number on 2026-11-05 was not confirmed `[unverified]`; WSL2 reports in 2026 show 595.x drivers in use ([issue #43381](https://github.com/vllm-project/vllm/issues/43381), [issue #37714](https://github.com/vllm-project/vllm/issues/37714)). Install the current driver from the NVIDIA app and record the number.

**Windows and WSL.** Windows 11 (or Windows 10 21H2+), WSL kernel 5.10.43.3 or higher, kept current with `wsl --update` ([Microsoft Learn: Enable NVIDIA CUDA on WSL](https://learn.microsoft.com/windows/ai/directml/gpu-cuda-in-wsl)). The WSL2 VM gets 50% of host RAM by default and swap equal to 25% of RAM; both are set in `%UserProfile%\.wslconfig`. `localhostForwarding` defaults to `true`, so a server bound in WSL is reachable from Windows at `localhost:<port>` ([Microsoft Learn: WSL config](https://learn.microsoft.com/windows/wsl/wsl-config)).

**CUDA toolkit inside WSL.** Not needed for PyTorch or vLLM wheels, which bundle the CUDA runtime as pip packages (torch 2.14.0 depends on `cuda-toolkit[...]==13.0.3`, `nvidia-cudnn-cu13==9.24.0.43`, `nvidia-nccl-cu13==2.30.7`) ([torch 2.14.0 PyPI metadata](https://pypi.org/pypi/torch/2.14.0/json)). It is needed for anything compiled locally: a llama.cpp CUDA build, an xformers or flash-attn source build, or vLLM kernels that JIT-compile (one WSL2 Blackwell user needed `gcc python3-dev cuda-toolkit ninja-build`, [issue #37714](https://github.com/vllm-project/vllm/issues/37714)). If installed, use the `cuda-toolkit` meta package; the old WSL-Ubuntu repository is deprecated and does not carry CUDA 13.4+ ([NVIDIA WSL guide](https://docs.nvidia.com/cuda/wsl-user-guide/index.html)).

**PyTorch releases and index URLs.**

| PyTorch | Released | CUDA builds | Notes |
| --- | --- | --- | --- |
| 2.7.0 | Apr 2025 | adds cu128 | First release supporting compute capability 12.0; `pip install torch==2.7.0 --index-url https://download.pytorch.org/whl/cu128` ([PyTorch 2.7 blog](https://pytorch.org/blog/pytorch-2-7/)) |
| 2.14.0 / 2.14.1 | 2 Sep / 30 Sep 2026 | cu126, cu130, cu132 (index URLs `https://download.pytorch.org/whl/cu126`, `.../cu130`, `.../cu132`); **no cu128 or cu129 build** (the cu128 index stops at torch 2.11.0, the cu129 index at 2.13.0); the default PyPI wheel is CUDA 13.0 | Build list read from the wheel indexes themselves ([cu126](https://download.pytorch.org/whl/cu126/torch/), [cu128](https://download.pytorch.org/whl/cu128/torch/), [cu130](https://download.pytorch.org/whl/cu130/torch/), [cu132](https://download.pytorch.org/whl/cu132/torch/)) and [torch 2.14.0 PyPI metadata](https://pypi.org/pypi/torch/2.14.0/json). **2.14.0 is the version vLLM 0.33.0 pins.** |
| 2.15.0 | 28 Oct 2026 | cu132 (default), cu134; cu126 and cu130 no longer built | Minimum Python 3.11. "CUDA 13 wheels need NVIDIA driver 580 or newer and a GPU of Turing (`sm_75`) or newer" ([PyTorch 2.15.0 notes](https://github.com/pytorch/pytorch/releases/tag/v2.15.0)). There is no cu128 wheel for 2.15 (the notes name cu132 and cu134 as the only builds, and the cu128 index stops at 2.11.0). |

The cu130 and cu132 x86_64 wheels of 2.14.0 are built for compute capabilities 7.5, 8.0, 8.6, 9.0, 10.0 and 12.0, so they cover compute capability 12.0; the cu126 wheel stops at 9.0 and does not ([`TORCH_CUDA_ARCH_LIST_TABLE` in build_env_setup.py at v2.14.0](https://raw.githubusercontent.com/pytorch/pytorch/v2.14.0/.ci/manywheel/build_env_setup.py)). On compute-capability-12.0 hardware torch 2.14 therefore means a CUDA 13 wheel; no CUDA 12.x build of it covers that capability. The smoke test still checks the installed wheel with `torch.cuda.get_arch_list()`.

**Known WSL2 limitations that affect this project** ([NVIDIA WSL guide](https://docs.nvidia.com/cuda/wsl-user-guide/index.html)):

- Pinned system memory is limited; "some deep learning training workloads ... can exceed this limit". This is the root of the vLLM pin-memory issue below and a risk for fine-tuning data loaders (SDD-12).
- "With the NVIDIA Container Toolkit for Docker, only `--gpus all` is supported", and on multi-GPU systems "it is not possible to filter for specific GPU devices" by index. Per-GPU pinning under WSL2 must therefore be done with `CUDA_VISIBLE_DEVICES` inside the process or container, not with `--gpus device=N`. That `CUDA_VISIBLE_DEVICES` filtering works under WSL2 is expected but `[unverified]`; the smoke test checks it.
- `nvidia-smi` under WSL does not report GPU utilization or active compute processes, and unified (managed) memory is not fully supported. A hardware doctor that shells out to `nvidia-smi` gets memory totals and usage but not per-process data.
- `nvidia-smi` lives at `/usr/lib/wsl/lib/nvidia-smi`.

### 2. vLLM today

**Version and pins** ([PyPI metadata](https://pypi.org/pypi/vllm/json), [releases](https://github.com/vllm-project/vllm/releases)):

| Item | Value |
| --- | --- |
| Current stable | 0.33.0, 2 Nov 2026 (PyPI upload and GitHub release). The GitHub release titled v0.33.0 is attached to the git tag `v0.33.0rc3`, which is what the API's `releases/latest` returns; a `v0.33.0` tag also exists. Pin by the PyPI version, not by the GitHub "latest" tag. Cadence is about one minor release every two weeks (0.31.0 on 5 Oct, 0.32.0 on 18 Oct), so expect roughly 0.38–0.40 by P3-04 in January `[estimate]` |
| License | Apache-2.0 ([LICENSE](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/LICENSE)) |
| Python | `>=3.11,<3.15` (3.10 dropped in 0.32.0) |
| torch | `==2.14.0` (torchvision 0.29.0, torchaudio 2.11.0, Triton 3.8.0) |
| transformers | `>=5.16.1,<5.21.0` |
| CUDA | Release wheels and images "are CUDA 13.0 only"; "The CUDA 12.9 wheels and the `-cu129` / `-cu129-ubuntu2404` images are no longer published" |
| OS | Linux only. "vLLM does not support Windows natively"; WSL is the documented route ([install docs](https://docs.vllm.ai/en/stable/getting_started/installation/gpu.html)) |
| GPU | Compute capability 7.5+; "NVIDIA Blackwell GPUs (B200, GB200) require a minimum of CUDA 12.8" (same page) |

The stable install page still says binaries are "compiled with CUDA 12.9 ... by default" and shows a `cu129` pip index. That contradicts the 0.33.0 release notes and the cu13 dependencies in the PyPI metadata. Treat the docs page as stale and pass the backend explicitly.

**Install paths under WSL2.**

| Path | Command | Notes |
| --- | --- | --- |
| uv wheels (documented default) | `uv venv --python 3.12 --seed`, then `uv pip install vllm --torch-backend=auto`, then `vllm download-kernels` | `--torch-backend=auto` picks the PyTorch index from the installed driver; a specific backend is `--torch-backend=cu130`. `vllm download-kernels` "installs precompiled kernels that vLLM otherwise downloads and compiles at startup" and saves "several minutes on Hopper and newer GPUs" ([quickstart](https://docs.vllm.ai/en/stable/getting_started/quickstart/)) |
| Official Docker image | `docker run --runtime nvidia --gpus all -v ~/.cache/huggingface:/root/.cache/huggingface -p 8000:8000 --ipc=host vllm/vllm-openai:v0.33.0 --model <id>` | Ubuntu 24.04 with CUDA 13; `--ipc=host` or `--shm-size` is required because PyTorch shares memory between processes, "especially for tensor parallel inference" ([Docker docs](https://docs.vllm.ai/en/stable/deployment/docker/)). the amd64 image is 9.7 GB compressed under both `v0.33.0` and `v0.33.0-x86_64` (the 10.9 GB Docker Hub shows for `v0.33.0` is its arm64 variant) ([Docker Hub tags](https://hub.docker.com/v2/repositories/vllm/vllm-openai/tags?page_size=10&name=v0.33.0)). Needs Docker Desktop with the WSL2 backend ([Docker docs](https://docs.docker.com/desktop/features/gpu/)) or Docker Engine in WSL plus NVIDIA Container Toolkit 1.20.1 ([install guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)) |

**Known problems on current consumer GPUs or under WSL2.**

| Problem | Status | Source |
| --- | --- | --- |
| `RuntimeError: UVA is not available` at engine start on WSL2 (seen on 0.20.x source builds and the `v0.22.0` image; the `v0.21.0` image was fine) | In mid-2026 builds, fixed by PR #41496 (merged 16 Jun 2026) **only when `VLLM_WSL2_ENABLE_PIN_MEMORY=1` was set**; pin memory on WSL2 is opt-in. The variable exists in 0.33.0 `envs.py`, default `False`. **At 0.33.0 the default path no longer raises:** `UvaBufferPool` picks `NonUvaBuffer` ("Explicit-copy fallback for platforms without pinned memory") when pinned memory is off, and PR #60215 (in 0.32.0) reports the same decode speed as with the variable set. Code that constructs `UvaBuffer` directly still raises, so the variable stays the first thing to try if the error appears | [issue #43381](https://github.com/vllm-project/vllm/issues/43381), [PR #41496](https://github.com/vllm-project/vllm/pull/41496), [envs.py at v0.33.0](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/envs.py), [buffer_utils.py at v0.33.0](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/v1/worker/gpu/buffer_utils.py), [cuda.py at v0.33.0](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/platforms/cuda.py) (lines 304-323), [PR #60215](https://github.com/vllm-project/vllm/pull/60215) |
| RTX 5090 laptop GPU on WSL2 (vLLM 0.21.0 to 0.22.1, driver 610.47, torch 2.11.0+cu130): EngineCore starts but never completes its handshake; "Engine core initialization failed" with an empty failed-process list, at `--tensor-parallel-size 1` | Closed 4 Oct 2026 after a stale-bot warning; no maintainer reply; one "me too" on 2 Oct 2026. Same period as the UVA failure above. Whether 0.33.0 is affected is unknown `[unverified]` | [issue #44732](https://github.com/vllm-project/vllm/issues/44732) |
| WSL2 host-to-device copies | 0.32.0 notes list "non-blocking H2D copies on WSL2", so maintainers are exercising WSL2 | [releases](https://github.com/vllm-project/vllm/releases) |
| SM120 Blackwell + CUDA 13 pip install under WSL2 (vLLM 0.17.1, March 2026): missing `libcudart.so.12`, JIT kernel builds needing gcc/python3-dev/cuda-toolkit/ninja, a generic "Engine core initialization failed" hiding the real error | Closed "not planned" (stale), no maintainer reply. The `libcudart.so.12` mismatch should be gone now that wheels are CUDA 13 only `[unverified]`; the JIT prerequisites may still apply | [issue #37714](https://github.com/vllm-project/vllm/issues/37714) |
| Tensor parallel > 1 on RTX 50-series failed with NCCL 2.25.1 / 2.26.2 (2025) | Reported fix was NCCL >= 2.26.5. torch 2.14.0 pins `nvidia-nccl-cu13==2.30.7`, so it should not recur `[unverified on this hardware]`. The forum answer came from a bot, not a maintainer; in that thread `NCCL_P2P_DISABLE=1` did not help, so it is not a fix for an NCCL-version problem | [vLLM forum, Sep 2025](https://discuss.vllm.ai/t/vllm-does-not-work-with-2x-5090-in-tp-2/1630), [torch 2.14.0 metadata](https://pypi.org/pypi/torch/2.14.0/json) |
| Hang at worker init on Blackwell PCIe systems unless custom all-reduce is disabled | Workaround `--disable-custom-all-reduce` ("Disable the custom all-reduce kernel and fall back to NCCL") plus `NCCL_P2P_DISABLE=1`. Reported on an 8-GPU server, not a desktop | [vLLM forum](https://discuss.vllm.ai/t/vllm-hangs-during-worker-initialization-on-blackwell-pcie-gpus-unless-disable-custom-all-reduce-is-used/2540), [serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html) |
| "peer access is not supported between these two devices" on PCIe machines without NVLink | "likely caused by a driver bug"; try `NCCL_CUMEM_HOST_ENABLE=0` or a newer driver | [troubleshooting](https://docs.vllm.ai/en/stable/usage/troubleshooting/) |

**Does tensor parallelism across two 16 GB GPUs work?** In vLLM generally, yes: "if the model is too large for a single GPU but fits on a single node with multiple GPUs, use tensor parallelism"; a single node uses Python `multiprocessing`, not Ray ([parallelism docs](https://docs.vllm.ai/en/stable/serving/parallelism_scaling/)). Each TP worker reads the whole model, so load time rises with TP size ([conserving memory](https://docs.vllm.ai/en/stable/configuration/conserving_memory/)). No primary-source report was found, positive or negative, for TP=2 on WSL2 with two consumer Blackwell cards. vLLM ships a sanity script for exactly this question, run as `NCCL_DEBUG=TRACE torchrun --nproc-per-node=2 test.py` ([troubleshooting](https://docs.vllm.ai/en/stable/usage/troubleshooting/)).

| Format | Bytes/param | Note | Fits on one 16 GB GPU |
| --- | --- | --- | --- |
| BF16 (unquantized) | 2.0 | A 7.6B model is 15.3 GB of weights | ~3–4B |
| FP8 / INT8 W8A8 | ~1.0 | – | ~10–12B |
| 4-bit AWQ / GPTQ / INT4 W4A16 | ~0.55–0.65 | – | ~14B (the planned 7B–14B class) |
| GGUF Q4_K_M via plugin | ~0.6 | Same arithmetic, but not recommended in vLLM | – |

Check: Qwen/Qwen2.5-7B-Instruct is 7,615,616,512 BF16 parameters, 15.26 GB of repository storage, Apache-2.0, not gated ([HF API](https://huggingface.co/api/models/Qwen/Qwen2.5-7B-Instruct)). It cannot be served at BF16 on one 16 GB GPU with a usable context, so the single-GPU smoke test uses a smaller model. Model selection itself belongs to the `models-fleet-rental` brief.

**Quantization formats in vLLM 0.33.0** ([quantization index](https://docs.vllm.ai/en/stable/features/quantization/)). The docs' hardware table stops at Hopper and has no column for newer consumer GPUs, so every "usable here" cell is `[unverified]` until the smoke test.

| Format | Status in vLLM | Usable on current consumer GPUs |
| --- | --- | --- |
| AWQ (AutoAWQ) | In tree, listed as supported; table: Turing through Hopper | Expected yes |
| GPTQ (GPTQModel) | In tree; table: Volta through Hopper | Expected yes |
| llm-compressor INT4 W4A16, INT8 W8A8 | In tree; the docs' recommended starting point ("To get started with quantization, see LLM Compressor") | Expected yes |
| llm-compressor FP8 W8A8 | In tree; table lists Ada and Hopper | Expected yes; a WSL2 user with a current consumer GPU served `Qwen/Qwen3.5-27B-FP8` ([issue #37714](https://github.com/vllm-project/vllm/issues/37714)) |
| NVFP4 | Newest-architecture kernels mentioned in 0.33.0 notes | Unknown on consumer cards |
| bitsandbytes | **Out-of-tree plugin**: `uv pip install vllm-bnb-plugin`; pre-quantized 4-bit repos are auto-detected, in-flight quantization uses `--quantization bitsandbytes`. Only 4-bit is shown; nothing is said about tensor parallel ([bnb page](https://docs.vllm.ai/en/stable/features/quantization/bnb/)) | Assume single-GPU until tested |
| GGUF | **Out-of-tree plugin** `vllm-gguf-plugin`; "highly experimental and under-optimized"; "might be incompatible with other features"; tokenizer conversion is "time-consuming and unstable", so pass `--tokenizer <base repo>`; an example shows `--tensor-parallel-size 2` ([GGUF page](https://docs.vllm.ai/en/stable/features/quantization/gguf/)) | Not recommended |

### 3. vLLM as a supervised engine

**Serve command.** `vllm serve <model-id-or-local-path> [flags]`; default listen address `http://localhost:8000` ([quickstart](https://docs.vllm.ai/en/stable/getting_started/quickstart/)). All flags can also come from a YAML file via `--config` ([serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html)).

Flags a manager needs (from the [serve CLI reference](https://docs.vllm.ai/en/stable/cli/serve.html) unless noted):

| Purpose | Flag | Default / behavior |
| --- | --- | --- |
| Bind address | `--host`, `--port`, `--uds` | Port 8000. `--uds` (Unix domain socket) makes host and port ignored |
| API key | `--api-key` or env `VLLM_API_KEY` | Unset. Several keys may be given for rotation ([quickstart](https://docs.vllm.ai/en/stable/getting_started/quickstart/)). Scope is limited; see "Security scope" below |
| Name clients use | `--served-model-name` | Defaults to the model argument; accepts several names |
| VRAM budget | `--gpu-memory-utilization` | **0.92**, "fraction of GPU memory the model executor may use (per instance)" |
| Explicit KV cache | `--kv-cache-memory-bytes` | Per GPU; overrides `--gpu-memory-utilization` |
| Context length | `--max-model-len` | Derived from the model config if unset |
| Concurrency | `--max-num-seqs`, `--max-num-batched-tokens` | Sequences and tokens per iteration |
| Multi-GPU | `--tensor-parallel-size` (`-tp`), `--pipeline-parallel-size` (`-pp`) | 1 and 1 |
| NCCL fallback | `--disable-custom-all-reduce` | False |
| Precision | `--dtype` | `auto`; choices `auto, bfloat16, float, float16, float32, half` |
| Quantization | `--quantization` (`-q`) | Unset; otherwise read from the model's `quantization_config` |
| KV cache dtype | `--kv-cache-dtype` | `auto` |
| LoRA | `--enable-lora`, `--lora-modules name=path` (or JSON with `base_model_name`), `--max-loras` (1), `--max-lora-rank` (16), `--max-cpu-loras` | Adapters appear in `/v1/models` and are selected with the request's `model` field ([LoRA docs](https://docs.vllm.ai/en/stable/features/lora/)) |
| Chat template | `--chat-template <file or string>` | Needed only when the tokenizer config has none; without one, chat requests fail ([online serving](https://docs.vllm.ai/en/stable/serving/online_serving/)) |
| Tool calling | `--enable-auto-tool-choice`, `--tool-call-parser <name>`, `--tool-parser-plugin`, `--exclude-tools-when-tool-choice-none` | Off. The parser is per model family: `hermes` (Hermes, Qwen2.5), `qwen3_xml` (Qwen3-Coder), `llama3_json`, `llama4_pythonic`, `mistral`, `deepseek_v3`, `deepseek_v31`, `openai` (gpt-oss), `kimi_k2`, `granite4`, `glm47` and others. Named and `required` tool choice work on any model through structured outputs ([tool calling](https://docs.vllm.ai/en/stable/features/tool_calling/)) |
| Reasoning output | `--reasoning-parser` | Empty |
| Model source | `--download-dir`, `--revision`, `--trust-remote-code` | HF cache; none; False |
| Sampling defaults | `--generation-config vllm` | By default the server applies the repo's `generation_config.json`; this turns that off ([quickstart](https://docs.vllm.ai/en/stable/getting_started/quickstart/)) |
| Pooling models | `--runner {auto,generate,pooling,draft}`, `--convert {auto,embed,classify,none}`, `--pooler-config` | `auto`. There is no `--task` flag on the 0.33.0 page |
| Eager mode | `--enforce-eager` | False; disables CUDA graphs and `torch.compile` (debugging, lower VRAM) |
| CPU offload | `--cpu-offload-gb` | 0 |
| Logging | `--log-level`, `--logging-config`, `--enable-log-requests`, `--uvicorn-log-level` (`info`) | `--log-config-file` is deprecated |
| Shutdown | `--shutdown-timeout` | 0: abort immediately; > 0: wait that many seconds |
| Sleep | `--enable-sleep-mode` | False; CUDA and HIP only |
| Reverse proxy | `--root-path`, `--allowed-origins`, `--ssl-keyfile` | Cross-origin access is off by default |
| Seed | `--seed` | 0 |

Flags to treat as gone or renamed: `--swap-space` was removed ([metrics design doc](https://docs.vllm.ai/en/stable/design/metrics/)); `--task` and `--disable-frontend-multiprocessing` are not on the 0.33.0 CLI page. vLLM ships a minor release about every two weeks, so an engine that builds flag lists should read `vllm serve --help` or pin a tested version.

**Endpoints** ([online serving](https://docs.vllm.ai/en/stable/serving/online_serving/)):

| Group | Paths |
| --- | --- |
| Generation | `/v1/chat/completions`, `/v1/completions`, `/v1/responses` (plus retrieve and cancel), `/v1/messages` and `/v1/messages/count_tokens` (Anthropic Messages API) |
| Embeddings | `/v1/embeddings` (OpenAI), `/v2/embed` (Cohere) |
| Rerank and score | `/rerank`, `/v1/rerank`, `/v2/rerank` (Jina and Cohere compatible); `/score`, `/v1/score`; `/classify`; `/pooling` |
| Health and info | `/health`, `/ping`, `/version`, `/v1/models`, `/load` (server load), `/metrics` (Prometheus) |
| Tokenizer | `/tokenize`, `/detokenize`; `/tokenizer_info` only with `--enable-tokenizer-info-endpoint` ([security](https://docs.vllm.ai/en/stable/usage/security/)) |
| LoRA at runtime | `/v1/load_lora_adapter`, `/v1/unload_lora_adapter`; require `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True`; the docs warn against use outside "an isolated, fully trusted environment" ([LoRA docs](https://docs.vllm.ai/en/stable/features/lora/)) |
| Operational control (present on any generate server; **no API key and no dev mode needed**) | `/pause` ("causes denial of service"), `/resume`, `/is_paused`, `/update_weights` and others ([security](https://docs.vllm.ai/en/stable/usage/security/)) |
| Dev mode only (`VLLM_SERVER_DEV_MODE=1`) | `/sleep`, `/wake_up`, `/is_sleeping`, `/server_info`, `/collective_rpc`, cache resets. "Never set `VLLM_SERVER_DEV_MODE=1` in production environments" ([security](https://docs.vllm.ai/en/stable/usage/security/)) |

Prometheus metric names useful to a manager UI: `vllm:num_requests_running`, `vllm:kv_cache_usage_perc`, `vllm:prompt_tokens_total`, `vllm:generation_tokens_total`, `vllm:request_success_total`, `vllm:time_to_first_token_seconds`, `vllm:e2e_request_latency_seconds`, `vllm:request_queue_time_seconds` ([metrics design doc](https://docs.vllm.ai/en/stable/design/metrics/)).

**Security scope of the API key.** Protection applies "only for endpoints under the `/v1`, `/v2`, `/inference`, and `/cohere` path prefixes". Not protected: `/health`, `/metrics`, `/tokenize`, `/version`, `/invocations` ("particularly concerning": unauthenticated inference), `/pooling`, `/classify`, `/score`, `/rerank`, `/pause`, `/abort_requests`. The docs say "Do not rely exclusively on `--api-key`" and call a reverse proxy "the most effective approach" ([security](https://docs.vllm.ai/en/stable/usage/security/)).

**Readiness signal.** In 0.33.0 the listening socket is created first (`setup_server`), the engine is built next, and the HTTP app starts serving only after the engine context yields ([entry.py at v0.33.0](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/entrypoints/launchers/api_server/entry.py)). So a TCP connect can succeed before the model is ready, but an HTTP `GET /health` returns 200 only after the model is loaded. The official Kubernetes example uses `/health` for both liveness and readiness, and the log lines `INFO:     Application startup complete.` and `INFO:     Uvicorn running on http://0.0.0.0:8000` mark readiness ([Kubernetes docs](https://docs.vllm.ai/en/stable/deployment/k8s/)). The researcher noted that third-party pages disagree on whether `/health` implies "model loaded"; the llm-d page cited for that (`https://llm-d.ai/docs/usage/readiness-probes`) returned 404 on 2026-11-05 `[unverified]`. `GET /v1/models` returning the served name is the unambiguous second check. A supervisor that waits for an HTTP 2xx on `/health` therefore gets a correct readiness signal.

**Startup time.** No official number. Components: model download on first run; weight load (each TP worker reads the whole model); kernel download or compile unless `vllm download-kernels` was run; CUDA-graph capture. vLLM's own engine-ready timeout is `VLLM_ENGINE_READY_TIMEOUT_S`, default 600 s ([envs.py](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/envs.py)); the Kubernetes example waits 60 s before the first probe. Expect roughly 1–3 minutes warm for a 7B–14B model from NVMe `[estimate]`; measure it in the smoke test.

**Graceful shutdown.** A SIGTERM during startup raises `KeyboardInterrupt("terminated")`; once uvicorn runs it owns the signal handlers; on exit the engine is shut down with `shutdown(timeout=shutdown_timeout)` ([entry.py](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/entrypoints/launchers/api_server/entry.py)). With the default `--shutdown-timeout 0` in-flight requests are aborted immediately; with a positive value vLLM keeps serving running requests for that window ([serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html); the serve CLI says only "0 = abort, >0 = wait"; the fuller description comes from [llm-d graceful shutdown](https://llm-d.ai/docs/dev/operations/graceful-shutdown), a third-party page whose text could not be read during fact-checking `[unverified]`). Two supervisor details: launch vLLM directly, not through a shell wrapper that swallows SIGTERM (general process-supervision practice; attributed to the same llm-d page `[unverified]`); and a supervisor's stop grace before a force-kill has to cover the drain window `[analysis]`.

**Log format.** vLLM configures Python logging itself. Controls: `VLLM_LOGGING_LEVEL` (INFO), `VLLM_CONFIGURE_LOGGING` (1), `VLLM_LOGGING_CONFIG_PATH` (a logging config file), `VLLM_LOGGING_PREFIX`, `VLLM_LOGGING_COLOR` (`auto`; set `0` when capturing to a file), plus `--log-level` and `--logging-config` ([env vars](https://docs.vllm.ai/en/stable/configuration/env_vars/), [serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html)). Uvicorn lifecycle lines use the `INFO:     ...` form shown above. A JSON formatter is available as `--logging-config.formatter json` ([serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html), LoggingConfig section). The default line layout of vLLM's own logger was not confirmed `[unverified]`. Real errors can be buried: the parent prints "Engine core initialization failed" while the cause is in the EngineCore subprocess output ([issue #37714](https://github.com/vllm-project/vllm/issues/37714)), so the supervisor must capture and show the full combined stream.

**Model download and cache.** vLLM loads from the Hugging Face Hub by default; the cache follows `HF_HOME`; `--download-dir` overrides it per server; `hf download <repo>` pre-fetches, and `hf cache list` / `hf cache rm` manage the cache; `VLLM_USE_MODELSCOPE=True` switches hub ([supported models: loading a model](https://docs.vllm.ai/en/stable/models/supported_models/)). vLLM's own cache is `VLLM_CACHE_ROOT`, default `~/.cache/vllm` ([env vars](https://docs.vllm.ai/en/stable/configuration/env_vars/)). `VLLM_MODEL_REDIRECT_PATH` maps repo IDs to local folders ([envs.py](https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/envs.py)). A vLLM model is a Hub repo ID or a directory of safetensors plus config and tokenizer, not a single file, so Herd's file-based GGUF model discovery does not carry over.

**Offline mode.** No official vLLM page on air-gapped use was found. Community guidance: download the full repo to a local directory, pass that path to `vllm serve`, and set `HF_HUB_OFFLINE=1`; a cached repo ID also resolves with that variable set ([vLLM forum](https://discuss.vllm.ai/t/setting-up-vllm-in-an-airgapped-environment/916), secondary source). Separately, vLLM sends usage statistics to `https://stats.vllm.ai` unless `VLLM_NO_USAGE_STATS=1` or `DO_NOT_TRACK=1` is set ([env vars](https://docs.vllm.ai/en/stable/configuration/env_vars/)). For an on-prem product (the on-prem rule) the engine should set the no-stats variable always and the offline variable once the model is on disk.

**VRAM pre-allocation.** vLLM budgets `--gpu-memory-utilization` (0.92) of each visible GPU at start: weights first, the remainder as KV cache, regardless of load. "By default, we optimize model inference using CUDA graphs which take up extra memory in the GPU"; reduce with `--max-model-len`, `--max-num-seqs`, quantization or `--enforce-eager` ([conserving memory](https://docs.vllm.ai/en/stable/configuration/conserving_memory/)). The fraction is "per instance", so two vLLM processes on one GPU must use fractions that sum below 1 (for example 0.60 + 0.30) or `--kv-cache-memory-bytes` ([serve CLI](https://docs.vllm.ai/en/stable/cli/serve.html)). Device selection must be done with `CUDA_VISIBLE_DEVICES`, not in-process calls (conserving-memory page). Sleep mode (`--enable-sleep-mode`) can release "up to 90%+ of GPU memory" (level 1 moves weights to CPU RAM, level 2 discards them), but its endpoints exist only under `VLLM_SERVER_DEV_MODE=1` ([sleep mode](https://docs.vllm.ai/en/stable/features/sleep_mode/)).

### 4. Several models on one node

**One base model per process.** The FAQ on serving multiple models on one port: "that is not currently supported"; run one server per model and put a routing layer in front ([vLLM FAQ](https://docs.vllm.ai/en/stable/usage/faq/)). Within one process, several LoRA adapters of the same base model are addressable by name ([LoRA docs](https://docs.vllm.ai/en/stable/features/lora/)); that covers "base coder plus the fine-tuned FIM adapter" (SDD-12 output) without a second process.

**Routing options.**

**The standard pattern** is one `vllm serve` per model, each with its own port, `CUDA_VISIBLE_DEVICES` set to its GPUs, `--tensor-parallel-size` equal to the number of GPUs it owns, and a router that maps the request's `model` field to a backend. On an 8-GPU node, a fleet of a code model, a reasoning model, an embedding model and a vision-language model is four processes. Small pooling models can share one GPU if their memory fractions sum below 1.

| Option | What it is | Gives | Costs |
| --- | --- | --- | --- |
| LiteLLM proxy | Self-hosted OpenAI-compatible gateway; MIT, with a separately licensed `enterprise/` directory ([LICENSE](https://raw.githubusercontent.com/BerriAI/litellm/main/LICENSE)). vLLM backends are `model: hosted_vllm/<name>` plus `api_base` in `config.yaml`; started with `litellm --config config.yaml`; passes `/embeddings` and `/rerank` through ([LiteLLM vLLM provider](https://docs.litellm.ai/docs/providers/vllm)) | Virtual keys, budgets, rate limits, fallbacks, load balancing, logging integrations, admin UI on :4000 ([LiteLLM proxy docs](https://docs.litellm.ai/docs/simple_proxy)) | A second policy and audit plane beside the governance gateway; the documented deployment connects a Postgres database; SSO and audit logs are listed under Enterprise; another Python service to supervise |
| vLLM production-stack router | Apache-2.0 router plus Helm chart and Grafana dashboard from the vLLM project ([repo](https://github.com/vllm-project/production-stack)). Runs without Kubernetes: `vllm-router --port 8000 --service-discovery static --static-backends "http://localhost:9001,..." --static-models ... --routing-logic roundrobin`; a dynamic config file is re-read every 10 s ([router README](https://github.com/vllm-project/production-stack/blob/main/src/vllm_router/README.md)) | Routing to backends that run different models, model aliases, per-backend stats (QPS, TTFT), `roundrobin` or `session` routing | Installed from source (`pip install -e .`; the README names no PyPI package, and the PyPI project called `vllm-router` describes itself as a Rust-based load balancer, so its relation to this Python router is `[unverified]`); built for Kubernetes first; prefix-aware routing still "WIP"; the repo's GitHub releases are Helm chart versions (latest `vllm-stack-0.1.13`, 29 Sep 2026), not router packages |
| Reverse proxy (nginx, Caddy) | Generic HTTP proxy | TLS and path allowlisting (what the vLLM security page recommends) | Cannot route on the JSON `model` field without scripting; one path or port per model exposes topology to clients |
| Small router in Herd's OpenAI-compatible API (separate Herd project) | It would read `model`, look up the owning server and forward | One process, one config, no new dependency; fleet view and router share state; engine-agnostic (the same router fronts llama.cpp and MLX servers) | Herd must supervise several servers per node (the larger part of P5-04); streaming pass-through and error mapping to write and test |

**Embedding and reranker models** are served by vLLM as pooling models, one model per process: embeddings on `/v1/embeddings`, cross-encoder rerankers on `/rerank`, `/v1/rerank`, `/v2/rerank` and `/score`; `--runner auto` normally detects the type ([pooling models](https://docs.vllm.ai/en/stable/models/pooling_models/)). Rerank request body: `{"model": ..., "query": ..., "documents": [...], "top_n": N}`. Some rerankers need overrides, for example `vllm serve Qwen/Qwen3-Reranker-0.6B --hf_overrides '{"architectures": ["Qwen3ForSequenceClassification"],"classifier_from_token": ["no", "yes"],"is_original_qwen3_reranker": true}'`; BERT, XLM-RoBERTa (the bge-reranker family), ModernBERT, Qwen3 and Jina rerankers are supported ([scoring docs](https://docs.vllm.ai/en/stable/models/pooling_models/scoring/)). `/rerank`, `/score` and `/pooling` are outside the API key's scope (see "Security scope" above).

### 5. llama.cpp on Linux + NVIDIA

**llama.cpp CUDA on Linux.** Build: install the CUDA Toolkit, then `cmake -B build -DGGML_CUDA=ON && cmake --build build --config Release`; GPUs are selected at run time with `CUDA_VISIBLE_DEVICES`; if `nvcc` cannot detect the GPU, set `-DCMAKE_CUDA_ARCHITECTURES` by hand ([llama.cpp build docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md)). **Prebuilt Linux CUDA binaries now exist**: build b12128 (5 Nov 2026) carries `llama-b12128-bin-ubuntu-cuda-12.8-x64.tar.gz` and `llama-b12128-bin-ubuntu-cuda-13.4-x64.tar.gz` plus matching `cudart-...` runtime archives; the Windows assets are `win-cuda-12.4-x64` and `win-cuda-13.4-x64` ([llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases)). The page labels a tag `v0.9.0` (4 Nov) as "Latest" alongside the `bNNNN` builds; how the two numbering schemes relate was not determined `[unverified]`. llama.cpp is MIT ([LICENSE](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/LICENSE)). The Windows CUDA 12.4 asset predates Blackwell's CUDA 12.8 floor, so a Windows deployment should take the `cuda-13.4` asset `[inference from asset names]`.

**How it differs from a Vulkan build.**

| Aspect | Vulkan build (Linux, AMD) | CUDA build (Linux or WSL2, NVIDIA) |
| --- | --- | --- |
| Build flag | `-DGGML_VULKAN=ON`; needs the Vulkan SDK or `libvulkan-dev glslc spirv-headers` | `-DGGML_CUDA=ON`; needs the CUDA Toolkit (nvcc), or use the prebuilt tarball |
| Runtime dependency | A Vulkan driver (Mesa RADV on AMD) | NVIDIA driver (the Windows driver under WSL2) plus CUDA runtime libraries (`cudart` archive) |
| Device names from `llama-server --list-devices` | `Vulkan0: <GPU name>` | `CUDA0: ...` |
| GPU selection | Vulkan device index | `CUDA_VISIBLE_DEVICES` |
| Memory model | Unified memory on an APU (GTT/TTM limits) | Dedicated VRAM per GPU; `GGML_CUDA_ENABLE_UNIFIED_MEMORY=1` allows spill to system RAM on Linux |
| Multi-user throughput | `llama-server --parallel N` slots | Same server and flags; faster kernels, still not vLLM-class batching |

**Herd on Linux + NVIDIA** is the separate Herd project's work. This plan relies only on Herd exposing an OpenAI-compatible endpoint whichever engine runs behind it. A vLLM-backed endpoint needs a GPU list, tensor-parallel size, memory fraction, served name, quantization, tool parser and environment variables.

### 6. The fine-tuning stack on the same machine

| Package | Current version | State on current consumer GPUs / CUDA 13 | Source |
| --- | --- | --- | --- |
| PEFT | 0.21.2 (uploaded 1 Oct 2026); `torch>=1.13.0`, Python >= 3.10 | Pure Python; follows torch | [PyPI](https://pypi.org/pypi/peft/json) |
| TRL | 1.17.1; `torch>=2.6.0`, `transformers>=4.56.2`, `accelerate>=1.11.0`, `datasets>=4.7.0`, Python >= 3.11; PEFT is an optional extra (`peft>=0.17.0`) | Pure Python; follows torch | [PyPI](https://pypi.org/pypi/trl/json) |
| bitsandbytes | 0.50.2 (27 Aug 2026); `torch>=2.4,<3`; classifiers list CUDA 11.8, 12 and 13; 0.50.0 "Added CUDA 13.2 build wheels" and says its new 4-bit kernels work across current NVIDIA generations | Prebuilt wheels; no source build. A binary matching CUDA 13.0 specifically (what torch 2.14.0 uses) was not confirmed `[unverified]` | [PyPI](https://pypi.org/pypi/bitsandbytes/json), [releases](https://github.com/bitsandbytes-foundation/bitsandbytes/releases) |
| flash-attn | Stable 2.8.3.post2 (13 Oct 2026): the visible prebuilt wheels are cu12 for torch 2.4/2.5 only. FA4 is at 4.0.0 beta 38 (4 Nov 2026), with newer-architecture work in beta 35 | **No prebuilt wheel for torch 2.14 + cu13 was seen**; a source build needs the CUDA Toolkit in WSL. It is avoidable: PyTorch's built-in `scaled_dot_product_attention` covers training, and vLLM uses FlashInfer (`flashinfer-python==0.7.2.post1` is a vLLM dependency) | [flash-attention releases](https://github.com/Dao-AILab/flash-attention/releases), [vLLM PyPI metadata](https://pypi.org/pypi/vllm/json) |
| Unsloth | 2026.11.2; Apache-2.0 (its Studio UI is AGPL-3.0); pins `torch>=2.4.0,<2.15.0`, `trl>=0.18.2,<=1.15.0`, `transformers<=5.17.0`, `peft>=0.18.0`, `bitsandbytes>=0.45.5`; has `cu130-torch2140` extras | Supports WSL. Its newest-GPU guide still says cu128 and suggests building xformers from source with `TORCH_CUDA_ARCH_LIST="12.0"`, raising the WSL memory limit to at least 16 GB if that build fails | [PyPI](https://pypi.org/pypi/unsloth/json), [Unsloth newest-GPU guide](https://unsloth.ai/docs/basics/training-llms-with-blackwell-rtx-50-series-and-unsloth) |

**Does Unsloth support two GPUs?** Not as a first-class feature. Its docs: "Unsloth currently supports multi-GPU setups through libraries like Accelerate and DeepSpeed", run with `accelerate launch train.py` or `torchrun --nproc_per_node N_GPUS train.py`; the setup "can be complex and requires manual setup"; "we'll be announcing official multi-GPU support for Unsloth soon". Splitting one large model over both cards is shown with `device_map="balanced"` ([Unsloth multi-GPU docs](https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth)). The PyPI description claims "Multi GPU setups" without qualification; the docs page is the more specific source.

**Environment conflict.** vLLM 0.33.0 requires `transformers>=5.16.1,<5.21.0` and exactly torch 2.14.0; Unsloth caps `transformers<=5.17.0` and `trl<=1.15.0` while TRL's latest is 1.17.1. The ranges overlap today (torch 2.14.0, transformers 5.16.1–5.17.0), but both projects release about every two weeks. Serving and training need separate virtual environments.

### 7. Smoke-test recipe for the Phase 1 evening

Pin for the session: vLLM 0.33.0, torch 2.14.0+cu130, Python 3.12. Commands marked (PS) run in Windows PowerShell; the rest run in the WSL shell.

| # | Command | Expected | If not |
| --- | --- | --- | --- |
| 1 | (PS) Update the NVIDIA driver from the NVIDIA app; `wsl --update`; `wsl --version` | Driver from branch 580 or newer; WSL kernel >= 5.10.43.3 | Driver < 580: CUDA 13 wheels fail with "The NVIDIA driver on your system is too old" |
| 2 | (PS) Create `%UserProfile%\.wslconfig` with `[wsl2]`, `memory=` about two-thirds of host RAM, `swap=` as needed; then `wsl --shutdown` | – | Defaults are half of host RAM and a quarter of it as swap ([WSL config](https://learn.microsoft.com/windows/wsl/wsl-config)) |
| 3 | (PS) `wsl --list --online`, then `wsl --install -d <a current Ubuntu LTS name from that list>` | A Linux shell opens | The vLLM image is built on Ubuntu 24.04 |
| 4 | `nvidia-smi` | One row per GPU with its expected memory size | Use `/usr/lib/wsl/lib/nvidia-smi`; if still empty, fix the driver or run `wsl --update`. Do not `apt install` any NVIDIA driver |
| 5 | `sudo apt update && sudo apt install -y build-essential python3-dev ninja-build git curl` | Installs | Prerequisites for any JIT kernel build ([issue #37714](https://github.com/vllm-project/vllm/issues/37714)) |
| 6 | `curl -LsSf https://astral.sh/uv/install.sh \| sh`, then open a new shell ([uv docs](https://docs.astral.sh/uv/getting-started/installation/)) | `uv --version` prints | – |
| 7 | `uv venv <venv-dir> --python 3.12 --seed && source <venv-dir>/bin/activate` | Prompt shows the venv | Keep the venv and the HF cache on the Linux filesystem, not a Windows-mounted path |
| 8 | `uv pip install vllm==0.33.0 --torch-backend=cu130 && vllm download-kernels` | Resolves `torch==2.14.0`; several GB of downloads | If the resolver picks another torch build, run `uv self update` and retry ([install docs](https://docs.vllm.ai/en/stable/getting_started/installation/gpu.html)) |
| 9 | `python -c "import torch;print(torch.__version__,torch.version.cuda,torch.cuda.device_count(),torch.cuda.get_device_capability(0),torch.cuda.get_arch_list())"` | `2.14.0+cu130 13.0 1 <capability>` with that capability in the arch list | `False`, or a "not compatible" warning: wrong wheel; stop and switch to the Docker path |
| 10 | `export VLLM_NO_USAGE_STATS=1` | – | If step 11 or 12 fails with `RuntimeError: UVA is not available` ([issue #43381](https://github.com/vllm-project/vllm/issues/43381)), also `export VLLM_WSL2_ENABLE_PIN_MEMORY=1`, rerun, and record that the variable was needed |
| 11 | `CUDA_VISIBLE_DEVICES=0 vllm serve Qwen/Qwen2.5-1.5B-Instruct --host 127.0.0.1 --port 8000 --max-model-len 4096` | Log ends `INFO:     Application startup complete.`; in a second shell `curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/health` prints `200`; `nvidia-smi` shows memory used on GPU 0 only | If both GPUs fill, `CUDA_VISIBLE_DEVICES` is not filtering under WSL2: record it, because it changes the multi-model design |
| 12 | Stop with Ctrl+C. `vllm serve Qwen/Qwen2.5-7B-Instruct --host 127.0.0.1 --port 8000 --tensor-parallel-size 2 --max-model-len 8192 --served-model-name smoke --api-key local-test` | A 15 GB download, then startup complete; `nvidia-smi` shows roughly 14–15 GB used on **each** GPU | Hang at worker init: add `--disable-custom-all-reduce`; then `NCCL_P2P_DISABLE=1`; then run the `torchrun --nproc-per-node=2` sanity script from the [troubleshooting page](https://docs.vllm.ai/en/stable/usage/troubleshooting/). Out of memory on the display GPU: add `--gpu-memory-utilization 0.85` |
| 13 | `curl -s localhost:8000/v1/chat/completions -H "Authorization: Bearer local-test" -H "Content-Type: application/json" -d '{"model":"smoke","messages":[{"role":"user","content":"Reply with the word ready."}],"max_tokens":8}'` | JSON with `choices[0].message.content` | 401: check the key header; 404 on the model: check `--served-model-name` |
| 14 | (PS) `curl.exe http://localhost:8000/v1/models -H "Authorization: Bearer local-test"` | JSON listing `smoke` | Confirms Windows-to-WSL reachability for Windows-side tools |
| 15 | Record the driver version, `wsl --version`, `uv pip freeze`, seconds from launch to "startup complete", and tokens per second | Saved as the environment baseline | – |

**Fallback if the wheels fail (Docker image).** Install Docker Desktop with the WSL2 backend, or Docker Engine inside Ubuntu plus the NVIDIA Container Toolkit (`sudo apt-get install -y nvidia-container-toolkit`, `sudo nvidia-ctk runtime configure --runtime=docker`, restart Docker) ([toolkit install guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)). Then:

```bash
docker run --rm --gpus all --ipc=host -p 8000:8000 \
  -v <hf-cache-dir>:/root/.cache/huggingface \
  -e VLLM_NO_USAGE_STATS=1 \
  vllm/vllm-openai:v0.33.0 \
  --model Qwen/Qwen2.5-7B-Instruct --tensor-parallel-size 2 \
  --max-model-len 8192 --served-model-name smoke --api-key local-test
```

Under WSL2 only `--gpus all` works; restrict a container to one card with `-e CUDA_VISIBLE_DEVICES=0`. Add `-e VLLM_WSL2_ENABLE_PIN_MEMORY=1` only if the UVA error appears. The image pull is about 10 GB.

**How long it will take** `[estimate]`. Happy path: 2.5–3.5 hours, most of it downloads (driver, the WSL distribution, several GB of wheels, model weights) and one WSL restart. With one real problem (a startup hang, or a JIT kernel build asking for the CUDA Toolkit): 5–8 hours across two sittings. "An evening" (HANDOFF.md §5) holds only for the happy path. The fine-tuning environment (a second venv with Unsloth or PEFT/TRL, plus a short QLoRA dry run) is a separate 2–3 hours and is not part of this recipe.

## Options and trade-offs

All recommendations in this section and the next are `PROPOSED`.

### A. How vLLM is installed and launched on the development host

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| uv venv with pinned wheels | Fastest loop; vLLM is an ordinary child process, which any process supervisor handles (spawn, log capture, SIGTERM); exposed to resolver and JIT-build surprises | Needs Python and a venv on the node; easy to pin and audit with `uv pip freeze` |
| Official Docker image | Most reproducible; avoids wheel problems; but a supervisor would manage `docker run` (container lifecycle, log streaming and signals differ), and WSL2 allows only `--gpus all` | The form most IT teams expect; the image is the unit that gets scanned and approved |
| Both: venv first, image as fallback and as the rented-node form | One extra path to keep working | Covers both buyer preferences |

### B. Where vLLM's supervisor runs on a Windows host (the separate Herd project decides)

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| A Linux supervisor inside WSL2 (P2-06's headless daemon) | Ordinary process control; depends on P2-06 being done, as the workbook already states | Identical to the product's real deployment (Linux node) |
| A Windows-side supervisor spawns `wsl.exe -d <distro> -- vllm serve ...` | No daemon needed, but stop signals, exit codes and log streams pass through `wsl.exe` `[unverified how cleanly]`; Windows-only code | No value: buyers run Linux nodes |
| vLLM treated as an external endpoint (health and metrics only; lifecycle by a script or Docker Desktop) | Cheapest; gives a monitoring view without supervision | Weakest claim: "manages" becomes "monitors" |

### C. Model format the vLLM engine targets

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| HF safetensors repos: pre-quantized AWQ / GPTQ / llm-compressor W4A16 on 16 GB cards, FP8 or BF16 on datacenter cards | In-tree, mainstream vLLM path; needs a new model discovery and catalog (repo ID or directory, not a `.gguf` file) | The formats 70B–400B-class deployments actually use; calibrated quantization is defensible |
| bitsandbytes via `vllm-bnb-plugin` | Convenient for a QLoRA base, but out-of-tree, 4-bit only, tensor parallel unconfirmed | Not a production serving format |
| GGUF via `vllm-gguf-plugin` | Reuses an existing GGUF library, but "highly experimental and under-optimized" | Would undercut the reason to buy vLLM (throughput) |

### D. Routing layer for several models (P5-04)

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Small `model`-field router in Herd's OpenAI-compatible API | No new dependency; shares state with the fleet manager; scope is controllable; must be written and tested inside the 24 h | One port, one audit point in front of every engine; no second policy system beside the gateway |
| LiteLLM proxy | Works in an afternoon from a YAML file; then a Postgres-backed Python service to run, secure and explain | Rich features, but keys, budgets and logs overlap the governance gateway; some audit and SSO features are Enterprise-licensed |
| vLLM production-stack router | Static mode exists; installed from source; Kubernetes-first | Fits buyers who already run Kubernetes; a roadmap item, not v1 |
| Reverse proxy | Trivial for TLS and path allowlisting; cannot route by model name | Useful in addition to a router, not instead of one |

### E. GPU selection mechanism

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| `CUDA_VISIBLE_DEVICES` per process (and `-e CUDA_VISIBLE_DEVICES` per container) | Works for venv and Docker, for vLLM and llama.cpp; the only option under WSL2 | Standard practice on bare Linux |
| Docker `--gpus device=N` | Not available under WSL2 ("only `--gpus all` is supported") | Fine on bare Linux; would mean two code paths |

### F. Interim Linux + NVIDIA engine (before P3-04)

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Prebuilt llama.cpp `ubuntu-cuda-12.8-x64` or `-13.4-x64` tarball | Minutes, no toolkit install | Acceptable for single-user or small-team serving of GGUF models |
| Build llama.cpp from source with `-DGGML_CUDA=ON` | Needs the CUDA Toolkit in WSL (a multi-GB install) and build time; allows tuning | No visible benefit over the prebuilt binary |
| Use a Vulkan build on NVIDIA | No new build, but Vulkan on NVIDIA under WSL2 is unconfirmed `[unverified]` and slower than CUDA is the usual expectation `[unverified]` | Not credible on NVIDIA datacenter hardware |

### G. Python environment layout in WSL2

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Two venvs: `serve` (vLLM pins) and `train` (Unsloth or PEFT/TRL pins) | About 10 GB of duplicated wheels; upgrades of one never break the other | Mirrors a real split between serving nodes and training jobs |
| One shared venv | Works today inside a narrow overlap (torch 2.14.0, transformers 5.16.1–5.17.0); the next vLLM or Unsloth release can break it mid-phase | No benefit |

### H. Fine-tuning GPU layout (SDD-12)

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Single-GPU QLoRA (Unsloth or PEFT/TRL) on one 16 GB card; the second card serves or evaluates at the same time | Simplest; matches Unsloth's supported path; 7B–14B at 4-bit fits `[estimate]` | Shows the method; scale comes from the buyer's larger cards |
| DDP over both cards via `accelerate launch` | Roughly halves wall-clock at best; manual setup; WSL2 pinned-memory limits are a risk | Closer to multi-GPU training practice |
| One model split over both cards with `device_map="balanced"` | Allows a larger base model (about 20–30B at 4-bit `[estimate]`), slower per step | Rarely needed for a FIM adapter |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | One-line reason |
| --- | --- | --- |
| A. Install path | uv venv with `vllm==<pinned>` and `--torch-backend=cu130`; keep the Docker image as the tested fallback and for the rented node | A plain child process is the simplest to supervise; the image covers wheel failures |
| Version policy | Pin one vLLM version per phase (0.33.0 now; re-pin when P3-04 starts) and record `uv pip freeze` | A two-week release cadence with dropped CUDA builds makes "latest" a moving target |
| B. Supervisor on a Windows host | A Linux supervisor inside WSL2; how Herd arranges it belongs to the separate Herd project | vLLM cannot run on Windows |
| C. Model format | HF safetensors only: W4A16 (AWQ or llm-compressor) locally, FP8/BF16 on the rented node; no GGUF or bitsandbytes in the vLLM engine v1 | In-tree and optimized; the plugins are extra risk for no demo value |
| Engine defaults | Always set `--host 127.0.0.1`, `--served-model-name`, `--api-key`, `--generation-config vllm`, `VLLM_NO_USAGE_STATS=1`. Do not set `VLLM_WSL2_ENABLE_PIN_MEMORY` by default; the engine config carries per-server environment variables, and this one is added only if the smoke test shows it is needed | Loopback plus Herd in front closes the unauthenticated endpoints; the 0.33.0 source shows WSL2 starting without the pin-memory flag (to be confirmed by the smoke test) |
| Readiness and stop | Poll `GET /health` for 2xx, then confirm the served name in `/v1/models`; stop with SIGTERM and a grace period that covers vLLM's shutdown | A vLLM TP process tree needs time to exit |
| D. Router | A small `model`-field router in Herd's OpenAI-compatible API (the separate Herd project builds it); LiteLLM documented as an optional alternative | Keeps one audit point and no second policy plane beside the gateway |
| E. GPU pinning | `CUDA_VISIBLE_DEVICES` everywhere | The only mechanism that works under WSL2, Docker and bare Linux alike |
| Embeddings and rerankers | On the rented node: one vLLM pooling process each, sharing one GPU with small memory fractions. On a two-GPU local host: do not spend a 16 GB card on them; serve them from another inference node or in process (the `retrieval-stack` brief owns this) | vLLM pre-allocation makes co-location on 2 x 16 GB expensive |
| F. Interim Linux + NVIDIA | Prebuilt llama.cpp CUDA tarball | Minutes of work, and it unblocks Linux + NVIDIA testing before vLLM lands |
| G. Environments | Two venvs (`serve`, `train`), both Python 3.12, both torch 2.14.0+cu130 | Pins overlap only by accident |
| H. Fine-tuning | Single-GPU QLoRA; second card for evaluation or serving; DDP only if a run exceeds a working session | Supported path, fewest WSL2 hazards |
| Phase 1 smoke test | Run the 15-step recipe; treat TP=2 success, `CUDA_VISIBLE_DEVICES` filtering, startup seconds and whether `VLLM_WSL2_ENABLE_PIN_MEMORY` was needed as recorded outputs | They are the facts the vLLM engine work depends on that no source could confirm |

## Risks, gotchas and unknowns

- **Version drift between now and January.** vLLM will be several minor versions on, and it dropped a CUDA build line in a single release. Flag names move (`--task` and `--swap-space` are gone; `--log-config-file` is deprecated). The engine must be tested against one pinned version, and the docs page for that version re-read when P3-04 starts.
- **Documentation is internally inconsistent.** The stable install page says CUDA 12.9 default; the release notes and package metadata say CUDA 13.0 only. Trust the package metadata.
- **TP=2 under WSL2 on two 16 GB consumer GPUs is unconfirmed.** Trigger: step 12 hangs or errors after the documented workarounds. Fallback: one model per GPU locally (two 14B-class 4-bit models, which also exercises the multi-model design), with tensor-parallel work done only on the rented node. This raises the rented-node hours for P3-04.
- **WSL2 memory.** Pinned memory is limited; the VM gets half of host RAM by default; vLLM reads the whole model at load. Loading a large model can pressure a default-sized VM `[estimate]`. Set `.wslconfig` before the smoke test.
- **The Windows desktop shares the GPU.** Whatever the compositor and Windows-native CAD/GIS tools hold on the GPU is not available to vLLM's 0.92 fraction; a desktop CAD or GIS session on the same GPU as vLLM can cause out-of-memory at start or spill into shared system memory `[unverified]`. A per-machine default below 0.92 is likely needed.
- **`nvidia-smi` under WSL2 lacks utilization and per-process queries.** A hardware doctor written against bare-Linux `nvidia-smi` output will show gaps under WSL2.
- **API key scope.** Anyone who can reach vLLM's port can call `/invocations`, `/rerank`, `/score`, `/pooling` and `/tokenize` without a key, and can stop generation with `/pause`. A vLLM bound to `0.0.0.0` behind Herd is an audit-trail bypass for the governance gateway.
- **Usage telemetry.** vLLM reports usage stats to `stats.vllm.ai` by default; an on-prem product must disable it explicitly.
- **Errors are buried in a subprocess log.** "Engine core initialization failed" is not the cause; a supervisor's log view must keep the whole stream.
- **flash-attn has no visible prebuilt wheel for torch 2.14 + cu13.** Any fine-tuning recipe that imports it forces a CUDA Toolkit install and a source build in WSL. Prefer recipes that do not need it.
- **Stop grace.** A supervisor whose stop grace is shorter than vLLM's shutdown force-kills a vLLM TP process tree routinely, leaving GPU memory held until the workers die `[unverified]`.
- **Unknowns not resolved:** the current NVIDIA consumer driver number; whether vLLM 0.33.0 starts on WSL2 on current consumer GPUs without `VLLM_WSL2_ENABLE_PIN_MEMORY` (the source says it does), and whether the mid-2026 consumer-GPU WSL2 startup hang (issue #44732) still occurs; vLLM's default log line format; how `--shutdown-timeout` drains in detail (only a third-party description was found, and it could not be re-read); whether `vllm-bnb-plugin` works with tensor parallel; whether AWQ/GPTQ/FP8 kernels run on current consumer GPUs (the docs table stops at Hopper); how llama.cpp's `v0.9.0` tag relates to the `bNNNN` builds; rented-node pricing and whether a provider image already carries vLLM 0.33 (owned by `models-fleet-rental`).

## Things that contradict the plan's assumptions

1. **"vLLM under WSL2 may need the Docker image or a matching-CUDA build" (HANDOFF.md §5) is out of date in a helpful direction, and "CUDA 12.8+" understates the target.** vLLM now ships CUDA 13.0 wheels and images only, PyTorch 2.14.0's default wheel is CUDA 13.0, and current consumer GPUs are covered. The current requirement is driver 580+ and torch 2.14.0+cu130. CUDA 12.8 remains the floor for the hardware, but a cu128 environment can no longer be built for the current stack: PyTorch publishes no cu128 wheel after torch 2.11.0, and torch 2.14's only CUDA 12 build (cu126) does not cover compute capability 12.0.
2. **vLLM cannot run natively on Windows.** On a Windows development host the vLLM engine, with tensor parallelism across the host's two GPUs, runs inside WSL2 under a Linux supervisor; the workbook dependency P3-04 → P2-06 (headless daemon) already implies this. How Herd arranges it belongs to the separate Herd project.
3. **The historical workbook placed P3-04's engine work on a rented NVIDIA node; the agreed risk direction is to develop and test vLLM locally on a two-GPU host and rent only for scale tests and the demo.** The two statements differ on where the 24 h are spent. Local development is feasible per this research (subject to the TP=2 smoke-test result), and is cheaper. Recorded as a discrepancy for the owner, not resolved here.
4. **"An evening" for the environment (HANDOFF.md §5) covers only the happy path of the serving smoke test** (2.5–3.5 h `[estimate]`). A realistic allowance including one problem and the separate fine-tuning environment is 6–10 h `[estimate]`. The workbook has no deliverable line for environment setup. `GAP`: about 6 h unbudgeted in Phase 1 (4 h serving environment, 2 h fine-tuning environment), or absorb it into P1-02 and P3-02 explicitly.
5. **vLLM is not a drop-in engine.** It needs its own configuration shape (§3) and a model catalog of safetensors repos rather than GGUF files. Whether that fits P3-04's 24 h is for the separate Herd project to judge; the risk is that P3-04 is under-budgeted.
6. **The plan's "Linux + NVIDIA build is not working yet" is not an upstream gap.** llama.cpp publishes prebuilt Linux CUDA binaries (Findings 5); the remaining work is on the Herd side and belongs to the separate Herd project.
7. **Multi-model serving (P5-04) cannot lean on vLLM for the multi-model part.** vLLM serves one base model per process and states that multiple models per server are not supported, so all of "several models pinned to GPUs on one node" (process fleet, GPU assignment, port allocation, routing) is serving-layer work in the separate Herd project. The 24 h budget should be read with that in mind.
8. **A GGUF model library does not transfer to vLLM.** GGUF in vLLM is an out-of-tree, "highly experimental" plugin. The vLLM engine needs its own models (safetensors repos), which roughly doubles the model storage on any machine that runs both engines.

## Sources

All accessed 2026-11-05.

- https://github.com/vllm-project/vllm/releases — vLLM 0.33.0, 0.32.0, 0.31.0 dates and highlights (torch 2.14.0, CUDA 13.0 only, Python 3.10 dropped, WSL2 H2D copies)
- https://pypi.org/pypi/vllm/json — vLLM 0.33.0 `requires_python` and dependency pins
- https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/LICENSE — vLLM license (Apache-2.0)
- https://docs.vllm.ai/en/stable/getting_started/installation/gpu.html — requirements, uv and pip install commands, Windows/WSL statement, newest-GPU note, image tags
- https://docs.vllm.ai/en/stable/getting_started/quickstart/ — install sequence, `vllm download-kernels`, default address, API key, generation config
- https://docs.vllm.ai/en/stable/cli/serve.html — serve flags and defaults
- https://docs.vllm.ai/en/stable/serving/online_serving/ — endpoint list, chat template requirement
- https://docs.vllm.ai/en/stable/usage/security/ — API key scope, unprotected endpoints, dev-mode warning
- https://docs.vllm.ai/en/stable/usage/faq/ — one model per server
- https://docs.vllm.ai/en/stable/usage/troubleshooting/ — NCCL and CUDA debugging, sanity script, known issues
- https://docs.vllm.ai/en/stable/serving/parallelism_scaling/ — tensor and pipeline parallelism, executor backends
- https://docs.vllm.ai/en/stable/configuration/conserving_memory/ — memory reduction options, CUDA graphs, `CUDA_VISIBLE_DEVICES`
- https://docs.vllm.ai/en/stable/configuration/env_vars/ — vLLM environment variables and defaults
- https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/envs.py — `VLLM_WSL2_ENABLE_PIN_MEMORY`, `VLLM_ENGINE_READY_TIMEOUT_S`, `VLLM_MODEL_REDIRECT_PATH`, NCCL variables
- https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/entrypoints/launchers/api_server/entry.py — socket bind order, readiness, SIGTERM and shutdown
- https://docs.vllm.ai/en/stable/deployment/docker/ — Docker run command, `--ipc=host`, image base
- https://hub.docker.com/v2/repositories/vllm/vllm-openai/tags?page_size=10&name=v0.33.0 — image tags, dates and sizes
- https://docs.vllm.ai/en/stable/deployment/k8s/ — `/health` probes and readiness log lines
- https://docs.vllm.ai/en/stable/features/quantization/ — supported formats and hardware table
- https://docs.vllm.ai/en/stable/features/quantization/gguf/ — GGUF plugin status and limits
- https://docs.vllm.ai/en/stable/features/quantization/bnb/ — bitsandbytes plugin
- https://docs.vllm.ai/en/stable/features/lora/ — LoRA serving and runtime loading
- https://docs.vllm.ai/en/stable/features/tool_calling/ — tool-calling flags and parser names
- https://docs.vllm.ai/en/stable/features/sleep_mode/ — sleep levels and endpoints
- https://docs.vllm.ai/en/stable/design/metrics/ — Prometheus metric names, removed `--swap-space`
- https://docs.vllm.ai/en/stable/models/pooling_models/ and https://docs.vllm.ai/en/stable/models/pooling_models/scoring/ — embedding and reranker serving, request bodies
- https://docs.vllm.ai/en/stable/models/supported_models/ — model loading, HF cache, `hf` CLI, ModelScope
- https://github.com/vllm-project/vllm/issues/43381 — WSL2 "UVA is not available" and the `VLLM_WSL2_ENABLE_PIN_MEMORY=1` fix
- https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/v1/worker/gpu/buffer_utils.py, https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/platforms/cuda.py and https://github.com/vllm-project/vllm/pull/60215 — `NonUvaBuffer` and the WSL2 pin-memory gate at 0.33.0 (added by the fact-check)
- https://github.com/vllm-project/vllm/issues/44732 — RTX 5090 + WSL2 startup hang on 0.21 to 0.22, closed without a fix reference (added by the fact-check)
- https://github.com/vllm-project/vllm/pull/41496 — pinned memory on WSL2 made opt-in
- https://github.com/vllm-project/vllm/issues/37714 — compute-capability-12.0 GPU + CUDA 13 under WSL2 install failures and workarounds
- https://discuss.vllm.ai/t/vllm-does-not-work-with-2x-5090-in-tp-2/1630 — 2025 NCCL problem with TP on RTX 50-series (bot-authored answer)
- https://discuss.vllm.ai/t/vllm-hangs-during-worker-initialization-on-blackwell-pcie-gpus-unless-disable-custom-all-reduce-is-used/2540 — custom all-reduce workaround (thread opened during the fact-check: 8 x RTX PRO 6000 Blackwell, two NUMA nodes, vLLM 0.17.0)
- https://discuss.vllm.ai/t/setting-up-vllm-in-an-airgapped-environment/916 — offline guidance (thread opened during the fact-check; the answers are from a bot and the original poster)
- https://llm-d.ai/docs/usage/readiness-probes and https://llm-d.ai/docs/dev/operations/graceful-shutdown — third-party descriptions of `/health` and `--shutdown-timeout` (search-result summaries; on 2026-11-05 the first URL returned 404 and the second returned no readable text)
- https://github.com/vllm-project/production-stack and https://github.com/vllm-project/production-stack/blob/main/src/vllm_router/README.md — router features, static mode, license
- https://docs.litellm.ai/docs/simple_proxy and https://docs.litellm.ai/docs/providers/vllm — LiteLLM proxy features and vLLM backend config
- https://raw.githubusercontent.com/BerriAI/litellm/main/LICENSE — LiteLLM license (MIT plus separately licensed `enterprise/`)
- https://docs.nvidia.com/cuda/wsl-user-guide/index.html — CUDA on WSL setup, limitations, driver rule (v13.5, updated 2 Nov 2026)
- https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html — minimum driver versions per CUDA release, driver branches
- https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html — NVIDIA Container Toolkit 1.20.1 install and configure
- https://docs.docker.com/desktop/features/gpu/ — Docker Desktop GPU support on the WSL2 backend
- https://learn.microsoft.com/windows/ai/directml/gpu-cuda-in-wsl — Windows and WSL kernel requirements for CUDA
- https://learn.microsoft.com/windows/wsl/wsl-config — `.wslconfig` defaults (memory, swap, localhostForwarding)
- https://github.com/pytorch/pytorch/releases and https://github.com/pytorch/pytorch/releases/tag/v2.15.0 — PyTorch release dates; 2.15.0 CUDA builds, driver 580 requirement, Python floor
- https://download.pytorch.org/whl/cu126/torch/, https://download.pytorch.org/whl/cu128/torch/, https://download.pytorch.org/whl/cu129/torch/, https://download.pytorch.org/whl/cu130/torch/, https://download.pytorch.org/whl/cu132/torch/, https://download.pytorch.org/whl/cu134/torch/ — which torch versions exist per CUDA build (replaces the partly decoded previous-versions page)
- https://raw.githubusercontent.com/pytorch/pytorch/v2.14.0/.ci/manywheel/build_env_setup.py — compute capabilities each 2.14.0 wheel is built for (compute capability 12.0 in the CUDA 13 wheels)
- https://pypi.org/pypi/torch/2.14.0/json — torch 2.14.0 CUDA 13 dependencies and NCCL pin
- https://pytorch.org/blog/pytorch-2-7/ — first compute-capability-12.0 support and cu128 wheels
- https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md — CUDA and Vulkan build instructions
- https://github.com/ggml-org/llama.cpp/releases — prebuilt asset names, including Linux CUDA
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/LICENSE — llama.cpp license (MIT)
- https://pypi.org/pypi/peft/json, https://pypi.org/pypi/trl/json, https://pypi.org/pypi/bitsandbytes/json, https://pypi.org/pypi/unsloth/json — versions and pins
- https://github.com/bitsandbytes-foundation/bitsandbytes/releases — CUDA 13 wheels, newer-architecture kernels
- https://github.com/Dao-AILab/flash-attention/releases — flash-attn stable and FA4 beta status, wheel variants
- https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth — Unsloth multi-GPU status
- https://unsloth.ai/docs/basics/training-llms-with-blackwell-rtx-50-series-and-unsloth — Unsloth newest-GPU install notes
- https://huggingface.co/api/models/Qwen/Qwen2.5-7B-Instruct — smoke-test model size, license, gating
- https://docs.astral.sh/uv/getting-started/installation/ — uv installer command
- Herd's documented behavior (separate Herd project), reviewed 2026-11-05
- Workspace HANDOFF.md, the original proposal and planning notes — plan statements compared against

## Verification log (2026-11-05)

Every source below was opened on 2026-11-05 by the fact-checker (PyPI and Docker Hub JSON, the GitHub API, raw source files at the `v0.33.0` and `v2.14.0` tags, the vLLM stable docs pages, vendor docs, and Herd's documented behavior). Verdicts: CONFIRMED = the opened source says what the brief says; CORRECTED = the brief was wrong or stale and was edited; UNVERIFIABLE = the source could not be opened or read.

| Claim | Verdict | Evidence (URL or path:line) | What changed in the brief |
| --- | --- | --- | --- |
| vLLM 0.33.0 is the current stable (2 Nov 2026), Apache-2.0, Python `>=3.11,<3.15`, `torch==2.14.0`, `transformers>=5.16.1,<5.21.0`, `flashinfer-python==0.7.2.post1`; 0.31.0 on 5 Oct and 0.32.0 on 18 Oct | CONFIRMED | https://pypi.org/pypi/vllm/json ; https://api.github.com/repos/vllm-project/vllm/releases ; https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/LICENSE | Added a note that the GitHub release titled v0.33.0 sits on the git tag `v0.33.0rc3` (what `releases/latest` returns); pin by PyPI version |
| 0.33.0 release wheels and images are CUDA 13.0 only; cu129 wheels and images dropped; Python 3.10 dropped in 0.32.0; "non-blocking H2D copies on WSL2" in 0.32.0 | CONFIRMED | v0.33.0 and v0.32.0 release bodies via https://api.github.com/repos/vllm-project/vllm/releases | None |
| "WSL2 needs `VLLM_WSL2_ENABLE_PIN_MEMORY=1`; without it recent vLLM builds fail with `RuntimeError: UVA is not available`" | CORRECTED | https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/v1/worker/gpu/buffer_utils.py (lines 32-35, 44-61, 83) ; https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/platforms/cuda.py (lines 304-323) ; https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/envs.py (lines 318, 2176-2182) ; https://github.com/vllm-project/vllm/pull/60215 ; https://github.com/vllm-project/vllm/issues/43381 (comments of 17 Jun 2026) | True for mid-2026 builds, stale for 0.33.0, which uses `NonUvaBuffer` when pinned memory is off. Bottom line, known-problems row, smoke-test step 10, Docker command, the "Engine defaults" recommendation, the smoke-test recommendation and the unknowns list now treat the variable as opt-in. **Changes a recommendation.** Not run on the hardware |
| Known WSL2 / current-GPU problems list is complete | CORRECTED | https://github.com/vllm-project/vllm/issues/44732 | Added a row: RTX 5090 + WSL2 startup hang on 0.21 to 0.22, closed stale with no fix reference; status at 0.33.0 unknown |
| PyTorch 2.14.x CUDA builds are "cu126, cu128, cu130, cu132" | CORRECTED | https://download.pytorch.org/whl/cu128/torch/ (newest is 2.11.0) ; https://download.pytorch.org/whl/cu129/torch/ (newest is 2.13.0) ; https://download.pytorch.org/whl/cu126/torch/ , `.../cu130/torch/` , `.../cu132/torch/` (2.14.0 and 2.14.1 present) | Table row now reads cu126, cu130, cu132 with no cu128 or cu129 build; "contradiction 1" now says a cu128 environment cannot be built for the current stack. The cu130 recommendation is unchanged (it is now the only option, not the preferred one) |
| cu130 wheels of torch 2.14 cover compute capability 12.0 (was `[unverified]`) | CONFIRMED | https://raw.githubusercontent.com/pytorch/pytorch/v2.14.0/.ci/manywheel/build_env_setup.py (lines 72-89: CUDA 13.0 x86_64 = {75, 80, 86, 90, 100, 120}; CUDA 12.6 x86_64 stops at 90) | `[unverified]` tag removed; paragraph rewritten with the build table; item removed from the unknowns list |
| PyTorch 2.15.0 released 28 Oct 2026; cu132 default plus cu134; cu126 and cu130 dropped; CUDA 13 wheels need driver 580+; minimum Python 3.11; 2.14.0 on 2 Sep and 2.14.1 on 30 Sep | CONFIRMED | https://api.github.com/repos/pytorch/pytorch/releases (v2.15.0 body) ; https://pypi.org/pypi/torch/json | "Whether cu128 still exists for 2.15 is `[unverified]`" replaced by a definite no |
| torch 2.14.0 depends on `cuda-toolkit[...]==13.0.3`, `nvidia-cudnn-cu13==9.24.0.43`, `nvidia-nccl-cu13==2.30.7` | CONFIRMED | https://pypi.org/pypi/torch/2.14.0/json | None |
| `--api-key` covers only `/v1`, `/v2`, `/inference`, `/cohere`; `/health`, `/metrics`, `/tokenize`, `/invocations`, `/rerank`, `/score`, `/pooling`, `/classify` are open; reverse proxy is "the most effective approach" | CONFIRMED | https://docs.vllm.ai/en/stable/usage/security/ ("API Key Authentication Limitations") | None |
| `/pause` and `/resume` exist only in dev mode (`VLLM_SERVER_DEV_MODE=1`); `/tokenizer_info` is always present | CORRECTED | https://docs.vllm.ai/en/stable/usage/security/ ("Operational control endpoints", "Tokenizer information endpoint") | `/pause`, `/resume`, `/is_paused`, `/update_weights` moved to a new "no API key and no dev mode needed" row; `/tokenizer_info` marked as flag-gated; the API-key risk bullet now names `/pause`. Strengthens the loopback-bind recommendation; does not change it |
| `--gpu-memory-utilization` defaults to 0.92 and is per instance; `--shutdown-timeout` 0 = abort; `--uds`; `--runner {auto,draft,generate,pooling}`; `--convert`; no `--task`, `--swap-space` or `--disable-frontend-multiprocessing` on the page; `--enable-sleep-mode`; `--disable-custom-all-reduce`; `--generation-config vllm`; `--max-loras` 1; `--max-lora-rank` 16; `--seed` 0 | CONFIRMED | https://docs.vllm.ai/en/stable/cli/serve.html ; https://docs.vllm.ai/en/stable/design/metrics/ (`--swap-space` removed) | None |
| JSON logging option "not confirmed" (was `[unverified]`) | CONFIRMED (exists) | https://docs.vllm.ai/en/stable/cli/serve.html (LoggingConfig: `--logging-config.formatter json`) | Log-format paragraph and unknowns list updated; the default line layout stays `[unverified]` |
| One model per server; multiple models on one port "not currently supported" | CONFIRMED | https://docs.vllm.ai/en/stable/usage/faq/ | None |
| GGUF and bitsandbytes are out-of-tree plugins (`vllm-gguf-plugin`, `vllm-bnb-plugin`); GGUF "highly experimental and under-optimized" | CONFIRMED | https://docs.vllm.ai/en/stable/features/quantization/gguf/ ; https://docs.vllm.ai/en/stable/features/quantization/bnb/ | None |
| vLLM does not support Windows natively; compute capability 7.5+; `--torch-backend=cu130`; the stable install page still says "compiled with CUDA 12.9 ... by default" | CONFIRMED | https://docs.vllm.ai/en/stable/getting_started/installation/gpu.html | None |
| Readiness: socket bound first, engine built, HTTP served after; SIGTERM handler; `shutdown(timeout=shutdown_timeout)`; Kubernetes example probes `/health` with a 60 s initial delay; `VLLM_ENGINE_READY_TIMEOUT_S` = 600 | CONFIRMED | https://raw.githubusercontent.com/vllm-project/vllm/v0.33.0/vllm/entrypoints/launchers/api_server/entry.py (lines 112, 164-201) ; https://docs.vllm.ai/en/stable/deployment/k8s/ ; envs.py lines 26, 813-815 | None |
| llm-d pages on `/health` readiness and on `--shutdown-timeout` draining | UNVERIFIABLE | https://llm-d.ai/docs/usage/readiness-probes returned 404; https://llm-d.ai/docs/dev/operations/graceful-shutdown returned a page with no readable text | Both statements tagged `[unverified]`; sources list annotated. The recommendations do not depend on them (readiness rests on entry.py; the grace-period advice rests on vLLM's own shutdown behavior) |
| NVIDIA WSL guide v13.5 (updated 2 Nov 2026): only the Windows driver; "only `--gpus all` is supported"; no per-index GPU filtering; `nvidia-smi` lacks utilization and process queries; WSL-Ubuntu repo deprecated | CONFIRMED | https://docs.nvidia.com/cuda/wsl-user-guide/index.html | None |
| Minimum drivers: CUDA 12.8 GA >= 570.65 (Windows), 12.9 GA >= 576.02, 13.x >= 580 (R580 / R595 / R615 for 13.0 / 13.2 / 13.4) | CONFIRMED | https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/index.html (driver branch table and Tables 3-4) | None |
| WSL2 VM defaults: 50% of host RAM, swap 25%, `localhostForwarding` true; kernel 5.10.43.3+ | CONFIRMED | https://learn.microsoft.com/windows/wsl/wsl-config ; https://learn.microsoft.com/windows/ai/directml/gpu-cuda-in-wsl | None |
| llama.cpp publishes prebuilt Linux CUDA binaries (`ubuntu-cuda-12.8-x64`, `ubuntu-cuda-13.4-x64`) in build b12128 (5 Nov 2026); `v0.9.0` (4 Nov) is "Latest"; MIT | CONFIRMED | https://api.github.com/repos/ggml-org/llama.cpp/releases (b12128 assets) ; `releases/latest` | None |
| Herd interface claims | CONFIRMED | Herd's documented behavior | None |
| Unsloth 2026.11.2 pins `torch>=2.4.0,<2.15.0`, `trl<=1.15.0`, `transformers<=5.17.0`, has `cu130-torch2140` extras; PEFT 0.21.2; TRL 1.17.1; bitsandbytes 0.50.2 with CUDA 11.8 / 12 / 13 classifiers | CONFIRMED | https://pypi.org/pypi/unsloth/json ; https://pypi.org/pypi/peft/json ; https://pypi.org/pypi/trl/json ; https://pypi.org/pypi/bitsandbytes/json | None |
| Unsloth multi-GPU is via Accelerate / DeepSpeed with manual setup; `device_map="balanced"`; Blackwell guide still says cu128 and an xformers source build | CONFIRMED | https://unsloth.ai/docs/basics/multi-gpu-training-with-unsloth ; https://unsloth.ai/docs/basics/training-llms-with-blackwell-rtx-50-series-and-unsloth | None |
| LiteLLM: MIT with a separately licensed `enterprise/` directory; `hosted_vllm/` route; admin UI on :4000; Postgres in the documented deployment; SSO and audit logs under Enterprise | CONFIRMED | https://raw.githubusercontent.com/BerriAI/litellm/main/LICENSE ; https://docs.litellm.ai/docs/providers/vllm ; https://docs.litellm.ai/docs/simple_proxy ; https://docs.litellm.ai/docs/enterprise | None |
| production-stack router: Apache-2.0, static service discovery, `roundrobin` / `session`, 10 s dynamic-config reload, prefix-aware routing "WIP", `pip install -e .` | CONFIRMED | https://api.github.com/repos/vllm-project/production-stack ; https://raw.githubusercontent.com/vllm-project/production-stack/main/src/vllm_router/README.md | None |
| "The [production-stack] repo's releases section is empty" | CORRECTED | https://api.github.com/repos/vllm-project/production-stack/releases (`vllm-stack-0.1.13`, 29 Sep 2026) ; https://pypi.org/pypi/vllm-router/json | Now says the releases are Helm chart versions; notes a PyPI project named `vllm-router` whose relation to this router is `[unverified]`. Recommendation D unchanged |
| Docker image sizes: "`v0.33.0` is 10.9 GB, `v0.33.0-x86_64` 9.7 GB" | CORRECTED | https://hub.docker.com/v2/repositories/vllm/vllm-openai/tags?page_size=25&name=v0.33.0 (amd64 = 9.74 GB under both tags; 10.9 GB is the arm64 variant) | Wording fixed; "about 10 GB pull" stands |
| Qwen/Qwen2.5-7B-Instruct: 7,615,616,512 BF16 parameters, 15.26 GB, Apache-2.0, not gated; Qwen2.5-1.5B-Instruct exists, Apache-2.0 | CONFIRMED | https://huggingface.co/api/models/Qwen/Qwen2.5-7B-Instruct ; https://huggingface.co/api/models/Qwen/Qwen2.5-1.5B-Instruct | None |
| Forum threads the researcher had not opened: NCCL fix for TP on RTX 50-series; `--disable-custom-all-reduce` workaround on an 8-GPU server; `HF_HUB_OFFLINE=1` offline guidance | CONFIRMED | https://discuss.vllm.ai/t/1630.json ; https://discuss.vllm.ai/t/2540.json ; https://discuss.vllm.ai/t/916.json | Sources list updated ("opened during the fact-check"); added that `NCCL_P2P_DISABLE=1` did not help in thread 1630 |
| Tool-parser names, Prometheus metric names, sleep mode ("up to 90%+", dev-mode endpoints), runtime LoRA loading and its warning, pooling endpoints, NCCL troubleshooting script, "each process will read the whole model" under TP, NVIDIA Container Toolkit 1.20.1 | CONFIRMED | https://docs.vllm.ai/en/stable/features/tool_calling/ ; `.../design/metrics/` ; `.../features/sleep_mode/` ; `.../features/lora/` ; `.../models/pooling_models/` ; `.../usage/troubleshooting/` ; `.../configuration/conserving_memory/` ; https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html | None |
| Historical workbook references: P3-04 on a rented node, depends on P2-06; P5-04 Cut-first, 24 h | CONFIRMED | Planning notes | None |

**Not checked in this pass (left as the researcher wrote them, including their existing tags):** the newest NVIDIA consumer driver number; the PyTorch 2.7 blog; flash-attn release details and the absence of a torch 2.14 + cu13 wheel; the bitsandbytes CUDA 13.0 binary; Unsloth Studio's AGPL-3.0 license; Docker Desktop GPU docs; the `hf download` / `hf cache` commands; the scoring-docs reranker override example; the inference that the Windows `win-cuda-12.4` llama.cpp asset is unsuitable for current consumer GPUs; all `[estimate]` figures (what fits on one 16 GB GPU, startup time, session length).

**Still unknown after fact-checking (no source can settle these; the smoke test must):** whether `--tensor-parallel-size 2` works under WSL2 on two 16 GB consumer GPUs (a search of vLLM issues found no report either way); whether `CUDA_VISIBLE_DEVICES` filters GPUs under WSL2; whether vLLM 0.33.0 starts under WSL2 on current consumer GPUs without `VLLM_WSL2_ENABLE_PIN_MEMORY`.
