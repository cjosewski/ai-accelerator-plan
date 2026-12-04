# Repository-scale retrieval stack for code and engineering files — research brief
_Feeds: SDD-07, SDD-13. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions: every external fact carries its source inline. `[unverified]` marks a claim no primary source confirmed. `[estimate]` marks arithmetic from stated assumptions, not a measurement. All recommendations are `PROPOSED` for Chad to accept or reject.

## Bottom line

1. **Embedder (PROPOSED default): `Qwen/Qwen3-Embedding-0.6B`** — Apache-2.0, 1024 dims with Matryoshka truncation down to 32, 32K-token context, MTEB(Code, v1) 75.41 ([model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [paper Table 3](https://arxiv.org/html/2506.05176v3)). It runs in process (sentence-transformers), under vLLM, under TEI, and as an official GGUF (Q8_0 639 MB, F16 1.2 GB) under `llama-server --embedding --pooling last` ([GGUF card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF)). Small fallback: `Alibaba-NLP/gte-modernbert-base` (Apache-2.0, 149M, 768 dims, 8192 tokens) ([card](https://huggingface.co/Alibaba-NLP/gte-modernbert-base)).
2. **License traps:** `jinaai/jina-code-embeddings-0.5b/1.5b` and `jinaai/jina-reranker-v3` are CC-BY-NC-4.0 ([card](https://huggingface.co/jinaai/jina-code-embeddings-1.5b), [card](https://huggingface.co/jinaai/jina-reranker-v3)); EmbeddingGemma is under Gemma terms, gated, 2048-token context, no float16 ([card](https://huggingface.co/google/embeddinggemma-300m)); `mlx-embeddings` is GPL-3.0 ([repo](https://github.com/Blaizzy/mlx-embeddings)). None of these suit a commercial consulting deliverable without a separate license review.
3. **Reranker (PROPOSED default): `Qwen/Qwen3-Reranker-0.6B`** (Apache-2.0, 32K context, sentence-transformers `CrossEncoder` support) with `Alibaba-NLP/gte-reranker-modernbert-base` (Apache-2.0, 149M) as the CPU-friendly fallback. Do not use `BAAI/bge-reranker-v2-m3` for code: it scores 41.38 on MTEB-Code against 73.42 for Qwen3-Reranker-0.6B and 81.20 for the 4B ([Qwen3-Reranker card](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B)).
4. **The reranker's benefit on code is not a given.** In Qwen's own table the 0.6B reranker (73.42) scores below its first-stage retriever Qwen3-Embedding-0.6B alone (75.41); only the 4B reranker (81.20) clearly improves ([paper Table 4](https://arxiv.org/html/2506.05176v3); the [reranker card](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B) carries the same rows and states that all reranker scores use the top-100 candidates from Qwen3-Embedding-0.6B). The plan uses a cross-encoder, so keep the stage, make it switchable, and require a rerank-on versus rerank-off ablation on the golden set.
5. **Store (PROPOSED default): LanceDB 0.41.0** — Apache-2.0, embedded (no server), Lance columnar files, native BM25 full-text index, hybrid search with RRF (K = 60) built in, SQL metadata filters, automatic table versioning ([repo](https://github.com/lancedb/lancedb), [FTS docs](https://docs.lancedb.com/search/full-text-search), [reranking docs](https://docs.lancedb.com/reranking), [PyPI](https://pypi.org/pypi/lancedb/json)). **Fallback and enterprise path: Qdrant 1.20.0** (Apache-2.0, server; prefetch + RRF/DBSF fusion, weighted RRF since 1.17, multivector rescoring) ([docs](https://qdrant.tech/documentation/search/hybrid-queries/), [release](https://api.github.com/repos/qdrant/qdrant/releases/latest)). Postgres + pgvector 0.8.7 + pg_textsearch 1.5.1 (PostgreSQL license, PG 17/18) is the "fits the firm's existing database estate" option ([pg_textsearch](https://github.com/timescale/pg_textsearch)).
6. **Hybrid specifics:** fuse dense and BM25 with reciprocal-rank fusion; write an identifier-aware lexical field yourself (whole identifier plus camelCase/snake_case sub-tokens, no stemming, no stop words) because no surveyed store ships a code tokenizer. Late interaction (LateOn-Code, Apache-2.0, 149M, MTEB Code v1 74.12) does not beat the 0.6B single-vector default (75.42 in the same table) and adds multi-vector storage ([card](https://huggingface.co/lightonai/LateOn-Code)); defer it.
7. **Agentic versus embedding retrieval: the 2025–2026 evidence says use both.** SWE-QA v2 (720 questions, 15 Python repos) ranks direct prompting < chunk RAG < agents for large models, but for its one 30B-class model agents only match or trail chunk RAG ([paper Table 3](https://arxiv.org/html/2509.14635v2)); SWE-Explore finds agentic explorers "a clear tier above classical retrieval" ([paper](https://arxiv.org/abs/2606.07297)); Cursor reports that adding semantic search to a grep-equipped agent raises answer accuracy 12.5% on average (6.5–23.5% by model) and that "the combination of these two leads to the best outcomes" ([Cursor, 2025-11-06](https://cursor.com/blog/semsearch)).
8. **Scope split (PROPOSED):** P2-05 (16 h) builds the index pipeline, hybrid search + RRF, the switchable reranker, a file-level import graph with one-hop expansion, an index manifest, and a 25-question seed golden set with retrieval metrics. P4-04 (30 h) adds the agentic loop (index search exposed as one tool beside grep/read/symbol/graph tools), cited answers, the 50–100 question golden set with answer-correctness and citation-precision scoring, and the gateway integration.
9. **Do not depend on Herd for embeddings or rerankers in P2-05.** Embedding and rerank serving is not assumed from the separate Herd project. For P2-05 the embedder and reranker run in process under WSL2; the OpenAI-compatible `/v1/embeddings` route and the `/v1/rerank` route of llama-server and vLLM are the later integration point (the rerank route is not an OpenAI route: llama.cpp documents it as Jina-style, vLLM as its Cohere Rerank API).
10. **Evaluation tooling (PROPOSED):** a custom pytest harness for retrieval metrics (ID-based, no LLM) plus a local-model LLM judge for answers, sharing code with the SDD-09 eval harness. Ragas' latest PyPI release is 0.4.3 from 2026-01-13 ([PyPI](https://pypi.org/pypi/ragas/json)); DeepEval is at 4.3.3 from 2026-11-04 ([PyPI](https://pypi.org/pypi/deepeval/json)). Use either only for borrowed metric definitions, not as the harness.

## Findings

### 1. Embedding models for code and mixed technical text

**Comparability warning.** Three different "code" aggregates circulate and must not be mixed: MTEB(Code, v1) average; the CoIR leaderboard mean over 10 datasets ([CoIR repo](https://github.com/CoIR-team/coir)); and a "COIR Average (20)" over sub-tasks used on Alibaba's cards. Example: `gte-modernbert-base` is 79.31 on "COIR Average (20)" ([card](https://huggingface.co/Alibaba-NLP/gte-modernbert-base)) but 71.66 on MTEB Code v1 ([LateOn-Code card](https://huggingface.co/lightonai/LateOn-Code)). All scores are self-reported by model vendors.

**One consistent table** (MTEB Code v1 average, as reported on the [LateOn-Code card](https://huggingface.co/lightonai/LateOn-Code)): BM25 44.41 · granite-embedding-english-r2 57.22 · CodeRankEmbed 60.47 · LateOn-Code-edge (17M, multi-vector) 66.64 · embeddinggemma-300m 68.76 · GTE-ModernBERT 71.66 · LateOn-Code (149M, multi-vector) 74.12 · Qwen3-Embedding-0.6B 75.42 · C2LLM-0.5B 75.46.

**Candidates**

| Model | License | Params | Dims | Context | Published code result | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `Qwen/Qwen3-Embedding-0.6B` | Apache-2.0 | 0.6B | 1024, MRL to 32 | 32K | MTEB-Code 75.41 ([paper](https://arxiv.org/html/2506.05176v3)) | Instruction-aware; omitting the query instruction costs about 1–5% ([card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)). Needs transformers ≥ 4.51.0 |
| `Qwen/Qwen3-Embedding-4B` | Apache-2.0 | 4B | 2560 | 32K | MTEB-Code 80.06 ([paper](https://arxiv.org/html/2506.05176v3)) | About 8 GB in fp16 [estimate: params × 2 bytes] |
| `Qwen/Qwen3-Embedding-8B` | Apache-2.0 | 8B | 4096 | 32K | MTEB-Code 80.68 ([paper](https://arxiv.org/html/2506.05176v3)) | About 16 GB in fp16 [estimate]; does not fit beside anything on a 16 GB GPU |
| `Alibaba-NLP/gte-modernbert-base` | Apache-2.0 | 149M | 768 | 8192 | MTEB Code v1 71.66 ([LateOn card](https://huggingface.co/lightonai/LateOn-Code)) | Encoder (CLS pooling), no instruction needed, TEI-supported ([card](https://huggingface.co/Alibaba-NLP/gte-modernbert-base)) |
| `nomic-ai/CodeRankEmbed` | MIT | 137M | not stated on card | 8192 | CoIR 60.1, CSN MRR 77.9 ([card](https://huggingface.co/nomic-ai/CodeRankEmbed)) | Needs `trust_remote_code=True` and the query prefix "Represent this query for searching relevant code" |
| `nomic-ai/nomic-embed-code` | Apache-2.0 | 7B | not stated on card | not stated on card | CodeSearchNet: Python 81.7, Java 80.5, Go 93.8 ([card](https://huggingface.co/nomic-ai/nomic-embed-code)) | About 14 GB fp16 [estimate]; too large beside a chat model |
| `jinaai/jina-code-embeddings-0.5b` / `-1.5b` | **CC-BY-NC-4.0** | 494M / 1.54B | 1536 (1.5b), MRL to 128 | 32K | MTEB Code avg 78.72 / 78.94; same table: Qwen3-Embedding-0.6B 74.69, voyage-code-3 79.84 ([paper](https://arxiv.org/html/2508.21290v2)) | Best small-model numbers found, but non-commercial ([card](https://huggingface.co/jinaai/jina-code-embeddings-1.5b)) |
| `google/embeddinggemma-300m` | Gemma terms, gated | 0.3B | 768, MRL 512/256/128 | 2048 | MTEB Code v1 68.76 ([card](https://huggingface.co/google/embeddinggemma-300m)) | "activations do not support `float16`"; short context |
| `ibm-granite/granite-embedding-english-r2` | Apache-2.0 | 149M | 768 | 8192 | CoIR 55.3 (card also shows 54.8) ([card](https://huggingface.co/ibm-granite/granite-embedding-english-r2)) | Weak on code |
| `BAAI/bge-m3` | MIT | not stated on card | 1024 | 8192 | BGE-M3 (dense) MTEB-Code 58.22 ([Qwen paper Table 9](https://arxiv.org/html/2506.05176v3)) | Dense + learned sparse + multi-vector in one model ([card](https://huggingface.co/BAAI/bge-m3)); weak on code |
| `lightonai/LateOn-Code` | Apache-2.0 | 149M | 128 per token | 2048 doc / 256 query | MTEB Code v1 74.12 ([card](https://huggingface.co/lightonai/LateOn-Code)) | Late interaction; see Q4 |

Also released in 2026 but with no code-retrieval numbers found: Microsoft `harrier-oss-v1` (270M/0.6B/27B, MIT per the 27B card), NVIDIA Nemotron-3-Embed-8B, Perplexity pplx-embed-v1 [unverified: seen only in search-result summaries; cards not opened]. Salesforce SFR-Embedding-Code topped the CoIR leaderboard in February 2025 ([CoIR repo news](https://github.com/CoIR-team/coir)); its license was not checked [unverified].

**Serving options**

| Server | Version checked | What it gives | Facts and caveats |
| --- | --- | --- | --- |
| sentence-transformers (in process) | 6.2.0, 2026-10-21, Apache-2.0, Python ≥ 3.10 ([PyPI](https://pypi.org/project/sentence-transformers/)) | `SentenceTransformer`, `CrossEncoder`, `SparseEncoder`, `MultiVectorEncoder` | Recommended stack is PyTorch 2.2+ and transformers v5.0+ (same page). Simplest path for P2-05; shares the CUDA PyTorch build the project already needs |
| llama.cpp `llama-server` | README on master ([source](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)) | `--embedding` / `--embeddings`, `--pooling {none,mean,cls,last,rank}`, `/v1/embeddings`; `--rerank` / `--reranking`, `/v1/rerank` | `--embedding` "restrict[s] to only support embedding use case", so chat and embeddings need separate server processes. Encoder rerankers must fit the prompt within `--ubatch-size`; causal-decoder rerankers do not have that limit. Router flags exist (`--models-dir`, `--models-preset`, `--models-max` default 4) |
| vLLM | 0.33.0, 2026-11-02 ([PyPI](https://pypi.org/pypi/vllm/json)). GitHub's "latest release" pointer resolves to the pre-release tag v0.33.0rc3; pin the PyPI version, not that tag | `--runner pooling`, `--convert embed` or `classify`; `/v1/embeddings`, `/rerank`, `/v1/rerank`, `/v2/rerank`, `/score`, `/pooling` ([docs](https://docs.vllm.ai/en/latest/models/pooling_models.html)) | Model-card snippets are stale: cards say `task="embed"` for vllm ≥ 0.8.5, the current docs page uses `--runner`/`--convert` and notes removals in v0.21. Qwen3-Reranker needs `--hf_overrides '{"architectures": ["Qwen3ForSequenceClassification"],"classifier_from_token": ["no", "yes"],"is_original_qwen3_reranker": true}'` per the upstream example `qwen3_reranker_offline.py` ([source](https://github.com/vllm-project/vllm/blob/main/examples/pooling/score/qwen3_reranker_offline.py)), which also notes that a pre-converted sequence-classification checkpoint needs only `runner="pooling"` |
| HF Text Embeddings Inference (TEI) | v1.9.4, 2026-09-15, Apache-2.0 ([API](https://api.github.com/repos/huggingface/text-embeddings-inference/releases/latest), [repo](https://github.com/huggingface/text-embeddings-inference)) | `/embed`, `/rerank`, `/embed_sparse`, `/v1/embeddings` | Architectures listed include Qwen3, Qwen2, ModernBERT, Gemma3, Mistral, JinaBERT. The Docker tag for the newest consumer GPU generation is marked experimental. Rerankers listed are encoder classifiers (XLM-RoBERTa, ModernBERT, GTE); Qwen3 rerankers are not listed |
| Infinity | v3.0.0, 2026-10-26 ([API](https://api.github.com/repos/michaelfeil/infinity/releases/latest)) | `/v1/embeddings`, `/rerank` | v3 is under the "Infinity Restricted MIT License 1.0"; only the v2 Python packages remain MIT ([README](https://raw.githubusercontent.com/michaelfeil/infinity/main/README.md)). Terms not reviewed; treat as a license risk |
| MLX (`mlx-embeddings`) | version not shown ([repo](https://github.com/Blaizzy/mlx-embeddings)) | Python library; Qwen3 embedding, ModernBERT, BERT, XLM-RoBERTa | **GPL-3.0**; no server; no general reranker support. On the Mac, the GGUF under llama-server is the cleaner path |

**What fits beside a chat model on one 16 GB GPU (a two-GPU node is assumed).** Weights: Qwen3-Embedding-0.6B is 1.2 GB at F16 or 639 MB at Q8_0 ([GGUF card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF)); a 0.6B reranker is about the same [estimate]; a 149M ModernBERT model is about 0.3 GB at fp16 [estimate]. Embedder + reranker at 0.6B therefore take roughly 2.5 GB of weights plus batch activations, leaving about 12 GB for a chat model [estimate]. The 4B embedder or 4B reranker (about 8 GB fp16 each [estimate]) fits only on the second GPU. If vLLM runs tensor-parallel across both GPUs, the embedder and reranker must share with it (lower `--gpu-memory-utilization`; left unset it resolves to 0.92, or 1.0 with the extensible KV cache, so vLLM claims nearly the whole GPU: [docs](https://docs.vllm.ai/en/latest/cli/serve/)), move to CPU, or move to another inference node. Indexing is a batch job that can run while no chat model is loaded; only query embedding and reranking contend at query time.

### 2. Rerankers (cross-encoders)

| Model | License | Params | Context | Published code result | Serving |
| --- | --- | --- | --- | --- | --- |
| `Qwen/Qwen3-Reranker-0.6B` | Apache-2.0 | 0.6B | 32K | MTEB-Code 73.42 ([card](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B)); CoIR 65.18 ([jina-reranker-v3 card](https://huggingface.co/jinaai/jina-reranker-v3)) | Causal LM scored on yes/no logits; sentence-transformers `CrossEncoder`; vLLM with `hf_overrides`; transformers ≥ 4.51.0 |
| `Qwen/Qwen3-Reranker-4B` | Apache-2.0 | 4B | 32K | MTEB-Code 81.20; CoIR 73.91 (same sources) | About 8 GB fp16 [estimate]; needs a GPU of its own |
| `Alibaba-NLP/gte-reranker-modernbert-base` | Apache-2.0 | 149M | 8192 | "COIR Average (20)" 79.99 versus 79.31 for its sibling embedder ([card](https://huggingface.co/Alibaba-NLP/gte-reranker-modernbert-base)) | Standard sequence classifier: transformers ≥ 4.48.0, `CrossEncoder`, TEI `/rerank` |
| `mixedbread-ai/mxbai-rerank-base-v2` / `-large-v2` | Apache-2.0 | 0.5B / 1.5B | not stated | Card "Code Search" 31.73 / 32.05, latency 0.67 s / 0.89 s per query on an A100 ([card](https://huggingface.co/mixedbread-ai/mxbai-rerank-base-v2)); CoIR 65.71 / 70.87 ([jina card](https://huggingface.co/jinaai/jina-reranker-v3)) | Qwen2-based causal LM; `CrossEncoder` or `mxbai-rerank` |
| `BAAI/bge-reranker-v2-m3` | Apache-2.0 | 0.6B | example truncates at 512 | MTEB-Code 41.38 ([Qwen card](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B)); CoIR 36.28 ([jina card](https://huggingface.co/jinaai/jina-reranker-v3)) | FlagEmbedding, `CrossEncoder`, llama.cpp example model ([card](https://huggingface.co/BAAI/bge-reranker-v2-m3)). **Poor on code in two independent vendor tables** |
| `jinaai/jina-reranker-v3` | **CC-BY-NC-4.0** | 0.6B | 131K, listwise, 64 docs per pass | CoIR 70.64 ([card](https://huggingface.co/jinaai/jina-reranker-v3)) | Non-commercial; on-prem use needs a commercial agreement |

Two findings that matter for design:

- **Small rerankers add little or nothing on code in vendor tables.** Qwen: retriever alone 75.41, + 0.6B reranker 73.42, + 4B reranker 81.20 ([paper Table 4](https://arxiv.org/html/2506.05176v3)). Alibaba: embedder 79.31, reranker 79.99 on the same aggregate ([card](https://huggingface.co/Alibaba-NLP/gte-reranker-modernbert-base)). These are code-to-code and text-to-code benchmark tasks; natural-language questions about a repository may behave differently, which is why the golden-set ablation is the deciding evidence.
- **Latency: no trustworthy published number for the target hardware.** The only vendor figure found is mxbai's 0.67 s per query on an A100, candidate count not stated on the card. Secondary blog figures (for example about 90 ms for 100 × 512-token pairs with bge-reranker-v2-m3 on an H100) could not be traced to a method [unverified]. Planning assumptions for 50 candidates × about 512 tokens (25,600 tokens per query), all [estimate], to be replaced by a measurement in P2-05:

| Reranker | 16 GB-class GPU (fp16, batched) | Desktop CPU |
| --- | --- | --- |
| 149M ModernBERT cross-encoder | 0.05–0.2 s | 2–8 s |
| 0.6B decoder reranker | 0.2–0.8 s | 15–60 s |
| 4B decoder reranker | 1–4 s (one secondary benchmark reports "over a second per query" for 100 docs on GPU: [aimultiple](https://aimultiple.com/rerankers), [unverified]) | not practical |

Consequence: on CPU, only the 149M class is usable interactively; with a GPU slot the 0.6B class is fine; the 4B class is a quality option for batch or evaluation runs. Truncating candidates to 256–512 tokens and reranking 30 instead of 50 are the cheap latency levers.

### 3. Vector and lexical stores for a single on-prem node

Versions and licenses from the GitHub API and PyPI on 2026-11-05 ([lancedb](https://pypi.org/pypi/lancedb/json), [qdrant](https://api.github.com/repos/qdrant/qdrant/releases/latest), [pgvector tags](https://api.github.com/repos/pgvector/pgvector/tags), [pg_textsearch](https://api.github.com/repos/timescale/pg_textsearch/releases/latest), [paradedb](https://api.github.com/repos/paradedb/paradedb), [sqlite-vec](https://api.github.com/repos/asg017/sqlite-vec/releases/latest), [faiss](https://api.github.com/repos/facebookresearch/faiss/releases/latest), [bm25s](https://pypi.org/pypi/bm25s/json), [tantivy-py](https://pypi.org/pypi/tantivy/json), [chroma](https://api.github.com/repos/chroma-core/chroma/releases/latest), [milvus-lite](https://api.github.com/repos/milvus-io/milvus-lite/releases/latest)).

| Store | Version / license | Hybrid | Metadata filter | Persistence / ops | WSL2 behavior | Enterprise story |
| --- | --- | --- | --- | --- | --- | --- |
| **LanceDB** | 0.41.0 (2026-10-29), Apache-2.0 | Native BM25 FTS + vector, `query_type="hybrid"`, default `RRFReranker` (K = 60); `CrossEncoderReranker` and custom `Reranker` subclass ([hybrid](https://docs.lancedb.com/search/hybrid-search), [reranking](https://docs.lancedb.com/reranking)) | SQL predicates ([repo](https://github.com/lancedb/lancedb)) | Embedded, "runs in your application's process"; Lance files on disk; automatic versioning. New rows stay outside the FTS index until `optimize()` ([FTS docs](https://docs.lancedb.com/search/full-text-search)) | Pure pip install; keep the index on the Linux filesystem (see below) | No server, no auth of its own: access control is the filesystem and the gateway. Easy to explain ("files in a folder you back up"), weak on multi-user |
| **Qdrant** | 1.20.0 (2026-10-22), Apache-2.0 | `prefetch` + fusion: RRF (k configurable since 1.16, weighted since 1.17), DBSF (1.11), formula rescoring (1.14), multivector rescoring ([docs](https://qdrant.tech/documentation/search/hybrid-queries/)). BM25 either on a full-text index (recommended by the docs) or as sparse vectors with the IDF modifier ([docs](https://qdrant.tech/documentation/search/text-search/sparse-vector-search/)) | JSON payload filters with `must`/`should`/`must_not` ([repo](https://github.com/qdrant/qdrant)) | Server (Docker `qdrant/qdrant`; the default run is an insecure deployment without authentication, per the README). Python client local mode exists but is "useful for development, prototyping and testing" ([client README](https://github.com/qdrant/qdrant-client)) | Needs Docker in WSL2 or the Linux binary | A real service with API-key authentication (admin, read-only and per-collection granular keys), TLS and audit logging ([security docs](https://qdrant.tech/documentation/security/)); snapshots and clustering not opened [unverified]; closest to what an IT department expects |
| **Postgres + pgvector + pg_textsearch** | pgvector v0.8.7; pg_textsearch v1.5.1 (2026-10-02), PostgreSQL license, PG 17 and 18 ([repo](https://github.com/timescale/pg_textsearch)) | BM25 via `ORDER BY content <@> 'terms'`; fusion written in SQL (RRF as a CTE) — not shown in the extension README [unverified pattern] | Full SQL | One database service, standard backup tooling. Tokenization is a Postgres text-search configuration (`simple`, `english`, …) | apt packages in WSL2; pg_textsearch ships Linux amd64/arm64 binaries | Strongest "we already run Postgres" story. Caveat: BM25 statistics include rows hidden by row-level security (same README) |
| ParadeDB `pg_search` | v0.26.5 (2026-11-04), **AGPL-3.0** | BM25 inside Postgres | SQL | As above | As above | AGPL is a redistribution concern for a consulting deliverable |
| **sqlite-vec + FTS5** | v0.1.9 (2026-03-31), Apache-2.0/MIT | Two virtual tables, fusion in SQL or Python | Metadata, auxiliary and partition-key columns ([repo](https://github.com/asg017/sqlite-vec)) | Single file | Trivial | "pre-v1, so expect breaking changes!"; last release seven months old |
| **FAISS + bm25s / tantivy** | faiss v1.15.1 (MIT); bm25s 0.3.16 (MIT); tantivy-py 0.27.0 (MIT) | You write fusion | None in FAISS or bm25s; bm25s documents no incremental add ([repo](https://github.com/xhluca/bm25s)) | Files you manage yourself; most glue code | `faiss-gpu-cu12` on PyPI is at 1.14.1.post1, behind faiss-cpu 1.15.1 ([PyPI](https://pypi.org/pypi/faiss-gpu-cu12/json)) | Library kit, not a product; hardest to hand over |
| **Chroma** | 1.5.9 (2026-05-05), Apache-2.0 | Docs list "Dense, sparse, and hybrid search" but do not say whether BM25-ranked hybrid works in the local open-source build ([docs](https://docs.trychroma.com/docs/overview/introduction)) [unverified]; local document filters are `$contains` / `$regex` ([docs](https://docs.trychroma.com/docs/querying-collections/full-text-search)) | Metadata `where` filters | Embedded or server | pip install | Unclear local hybrid; last release six months old |
| **Milvus Lite** | v3.2.2 (2026-10-13), Apache-2.0 | BM25 via schema functions + sparse inverted index; `RRFRanker` / `WeightedRanker` ([repo](https://github.com/milvus-io/milvus-lite)) | Scalar filters | One process per data dir; "No authentication, users, roles, RBAC, or TLS"; BM25 IDF is segment-local; "designed for local development and small-scale workloads" | Linux supported | Upgrade path is Milvus Standalone, a heavier system than this project needs |

**WSL2 note that applies to every store.** Microsoft's guidance: "For the fastest performance speed, store your files in the WSL file system if you are working in a Linux command line" and not under `/mnt/c/...` ([Microsoft Learn](https://learn.microsoft.com/en-us/windows/wsl/filesystems)). Python runs in WSL2, so an indexer that walks a Windows-mounted path and writes its index there crosses the filesystem boundary on every file operation. Put the index directory, and preferably a clone of the corpus, under the WSL home directory.

### 4. Hybrid retrieval specifics for code

- **Identifier tokenization for BM25.** No surveyed store ships a code-aware tokenizer. LanceDB's FTS options are `base_tokenizer` (`simple`, `icu`, `ngram`, …), `stem`, `remove_stop_words`, `ascii_folding`, `lower_case` (all default true) and `max_token_length` (default 40) ([docs](https://docs.lancedb.com/search/full-text-search)); Qdrant's BM25 defaults to a `word` tokenizer with English stemming and stop words ([docs](https://qdrant.tech/documentation/search/text-search/sparse-vector-search/)); bm25s accepts a custom splitter function or regex on its `Tokenizer` class ([repo](https://github.com/xhluca/bm25s)). The portable approach is to compute a second text field per chunk and index that: for each identifier emit the whole identifier plus its sub-tokens split on `_`, `.`, digit boundaries and case changes (with the `HTTPSConnection` → `https`, `connection` acronym rule), lowercase, with stemming and stop-word removal **off** (`for`, `in`, `is`, `not` are code) and `max_token_length` raised so long identifiers survive. Apply the same function to queries. Zhang et al. report that specialized tokenization improves BM25 on CodeSearchNet ([NLP4Prog 2021](https://aclanthology.org/2021.nlp4prog-1.10)); whether their method is exactly sub-token splitting was not checked [unverified]. For GIS material, treat EPSG codes (`EPSG:4326`), field names, layer names and unit strings as atomic tokens as well as split ones.
- **Fusion.** Reciprocal-rank fusion scores each document as the sum over retrievers of 1 / (k + rank). It needs no score calibration, which matters because BM25 scores are corpus-relative ([LanceDB FTS docs](https://docs.lancedb.com/search/full-text-search)) and change on every re-index. Defaults differ by product: LanceDB `RRFReranker` K = 60 ([docs](https://docs.lancedb.com/reranking)); Qdrant's `k` defaults to 2 ([docs](https://qdrant.tech/documentation/search/hybrid-queries/)). Pin k explicitly in the manifest. Weighted variants exist in both (LanceDB `MRRReranker` with `weight_vector`/`weight_fts`; Qdrant weighted RRF since 1.17; LanceDB's score-blending `LinearCombinationReranker` is deprecated). Weighted or score-based fusion (Qdrant DBSF) is only worth tuning once a golden set exists to tune against.
- **Query rewriting.** No benchmark evidence specific to repository Q&A was found in this pass [unverified]. The low-cost, low-risk form for code is deterministic: extract identifier-like tokens, paths and quoted strings from the question and add them to the lexical query. LLM rewriting (multi-query, hypothetical-answer embedding) adds one model call per question and belongs in the agentic loop, where the agent already reformulates searches between steps.
- **Late interaction.** `lightonai/LateOn-Code` (Apache-2.0, 149M, 128 dims per token, 2048-token documents, PyLate or sentence-transformers ≥ 6.0.0 `MultiVectorEncoder`) reports MTEB Code v1 74.12, against 75.42 for single-vector Qwen3-Embedding-0.6B in the same table ([card](https://huggingface.co/lightonai/LateOn-Code)). Storage is one 128-dim vector per token: a 400-token chunk costs about 205 KB at float32 against 4 KB for one 1024-dim vector [estimate], before PLAID-style compression. Qdrant supports multivector rescoring as a second stage ([docs](https://qdrant.tech/documentation/search/hybrid-queries/)). LanceDB's `rerank_multivector()` is not late interaction: it fuses result sets from several vector queries ([docs](https://docs.lancedb.com/reranking)); LanceDB's handling of per-token vectors was not checked [unverified]. Verdict: no quality gain over the default at higher storage and one more dependency; not worth it in v1. If revisited, use it as a rerank stage in place of the cross-encoder, not as the first stage.

### 5. Retrieval beyond chunks

**Structural options**

| Approach | How | Precision | Cost / dependency | Fit for this project |
| --- | --- | --- | --- | --- |
| Import / dependency graph (file level) | Parse import statements with Tree-sitter (already a chunker dependency) or Python `ast`; resolve module → file | High for Python; unresolved for dynamic imports | Hours, no new dependency | P2-05. One-hop expansion: when a chunk is retrieved, also offer its file's importers and imports |
| Tree-sitter tags (definitions and references by name) | `tags.scm` queries with `@definition.function`, `@definition.class`, `@reference.call`, … expected at `queries/tags.scm` in each grammar's repo ([Tree-sitter docs](https://tree-sitter.github.io/tree-sitter/4-code-navigation.html)) | Name-based, no type resolution: over-links common names | Cheap; works for any language with a tags query | P4-04: symbol table, "who calls X" tool, repo map |
| Repo map | Aider's design: files and "the critical lines of code for each definition", ranked by a graph ranking algorithm over "a graph where each source file is a node and edges connect files which have dependencies"; `--map-tokens` "defaults to 1k tokens" ([aider docs](https://aider.chat/docs/repomap.html)) | Orientation, not evidence | Built from the tags table | P4-04: a compact map in the agent's system prompt |
| SCIP index | Compiler-grade definitions/references in a protobuf index; indexers for Python (`scip-python`, a Pyright fork: `npm install -g @sourcegraph/scip-python`, `scip-python index . --project-name=…`, needs Python ≥ 3.10, Node ≥ 16, a pip-visible environment), TypeScript/JavaScript, Java/Scala/Kotlin, Rust, C/C++, C#, Ruby, Dart, PHP ([scip](https://github.com/sourcegraph/scip), [scip-python](https://github.com/sourcegraph/scip-python)). Apache-2.0; repository now served from `scip-code/scip` | Precise, cross-file, type-aware | Node toolchain; a resolvable Python environment for the corpus (ArcPy is not pip-installable in WSL2, so ArcPy symbols would stay unresolved [reasoned, not tested]) | Roadmap. Only if name-based call edges prove too noisy |
| LSP at query time | Language servers answer find-symbol / find-references on demand; Serena packages this as MCP tools (find symbol, symbol overview, find referencing symbols) over LSP for "over 40" languages; app is GPL-3.0-or-later, its `solidlsp` library MIT ([repo](https://github.com/oraios/serena)) | Precise | A running language server per language; GPL for the app | Roadmap / optional tool behind the gateway |

For GIS corpora the valuable edges are cross-artifact: a script that names a layer, table, field or CRS that is defined in a GeoPackage schema, a QGIS project file or an FME workspace. Those edges come from the engineering-aware chunker's metadata (SDD-06), matched by identifier, not from any code-intelligence tool.

**Agentic search versus embedding retrieval: 2025–2026 evidence**

| Source | Setting | Finding |
| --- | --- | --- |
| SWE-QA v2, 2026-04 (Findings of ACL 2026) ([paper](https://arxiv.org/html/2509.14635v2)) | 720 QA pairs over 15 Python repos; judge scores 5 dimensions; RAG baselines use voyage-code-3, top-10, function chunks or 500-line sliding windows | Direct prompting weakest, RAG better, agent frameworks best. GPT-5.1 direct 61.41 versus GPT-5.1 + OpenHands 70.79; Qwen3-Coder-480B + OpenHands 68.57. The 30B model breaks the pattern: Qwen3-Coder-30B direct 50.80, function-chunk RAG 63.40, sliding-window RAG 64.86, SWE-agent 57.44, OpenHands 65.88; the paper says smaller models "benefit less from agent frameworks, with agent-based methods performing on par with or worse than RAG". Hardest: architecture exploration (61.84) and data/control-flow (65.05) |
| SWE-Explore, 2026-06 ([paper](https://arxiv.org/abs/2606.07297)) | 848 issues, 10 languages, 203 repos; explorers return ranked code regions under a line budget | Agentic explorers form "a clear tier above classical retrieval"; file-level localization is already strong, line-level coverage separates the best |
| CORE-Bench, 2026-06 (EMNLP 2026) ([paper](https://arxiv.org/abs/2606.11864)) | 180K+ queries across code understanding, issue-to-edit localization, broader context | Embedding models show a "sharp drop from traditional code search to code retrieval in agentic coding settings"; supervised fine-tuning recovers much of it |
| Cursor, 2025-11-06 ([blog](https://cursor.com/blog/semsearch)) | Offline "Cursor Context Bench" plus an online A/B test; agent with grep versus agent with grep + semantic search | +12.5% answer accuracy on average (6.5–23.5% by model); code retention +0.3% overall, +2.6% on codebases of 1,000+ files; "the combination of these two leads to the best outcomes". Uses a custom-trained embedding model; vendor-reported |
| GrepRAG, 2026-01 ([paper](https://arxiv.org/abs/2601.23254)) | Repository-level code completion; the LLM writes ripgrep commands | Naive GrepRAG performs "comparable to sophisticated graph-based baselines"; GrepRAG, which adds identifier-weighted re-ranking and structure-aware deduplication, gains 7.04–15.58% relative exact match over the best baseline on CrossCodeEval (abstract; full paper not opened) |
| CodeRAG-Bench, 2024-06 ([site](https://code-rag-bench.github.io/)) | Retrieval-augmented code generation across 8 tasks | Gold context helps a lot; current retrievers often fail to fetch useful context on repository-level tasks |
| Claude Code team statements | Product decision to drop a local vector index for agentic search | Reported only through secondary write-ups [unverified: no primary transcript found] |

Reading of the evidence: (1) an agent that can search iteratively beats one-shot chunk retrieval on repository questions; (2) giving that agent an index-backed search tool in addition to grep still helps, most on larger codebases; (3) the agent advantage is shown on frontier or very large models; for the one 30B-class model in SWE-QA, chunk RAG (63.40–64.86) matches OpenHands (65.88) and beats SWE-agent (57.44), so on local 16 GB-class models a cheap, deterministic hybrid retrieval pass is the baseline the agent has to beat, and step budgets must be capped; (4) architecture and data-flow questions are the hardest category, which is where graph tools should pay off.

**Proposed split**

| | P2-05 (16 h, Dec 18–21) | P4-04 (30 h, Feb 7–13) |
| --- | --- | --- |
| Index | Chunk records from the chunker (SDD-06) → LanceDB table; manifest; content-hash incremental re-index | Re-index of the final GIS corpus and the private stress codebase |
| Retrieve | Dense + BM25 over the identifier-aware field, RRF, metadata filter (language, path glob, chunk kind) | Same core, called as the `hybrid_search` tool |
| Rerank | Switchable cross-encoder stage | Model chosen by ablation |
| Structure | File-level import graph, one-hop expansion flag | Symbol table from Tree-sitter tags, `graph_neighbors` and `find_symbol` tools, repo map |
| Agentic | None beyond a scripted two-step "search, then expand" | LangGraph ReAct loop with `hybrid_search`, `grep`, `read_file(range)`, `find_symbol`, `graph_neighbors`; step cap; every call audited through the gateway |
| Answers | Out of scope (retrieval only) | Cited answers (file + line range), refusal when evidence is missing |
| Eval | 25-question seed set; recall@k, MRR, nDCG@10; rerank on/off ablation | 50–100 questions; answer correctness (judge), citation precision; ablations: dense-only / BM25-only / hybrid / + rerank / + graph / agentic |
| Cut first | Import-graph expansion, then the reranker ablation | Repo map, then `find_symbol`; SCIP, LSP, query rewriting and late interaction stay on the roadmap |

P2-05 hour sketch [estimate]: indexer + manifest 4 h; hybrid search + fusion + filters 3 h; reranker stage 2 h; import graph 2 h; seed golden set + metric harness 4 h; CLI and notes 1 h.

### 6. Evaluation

**Public benchmarks**

| Benchmark | What it measures | Use here |
| --- | --- | --- |
| CoIR (ACL 2025; 10 datasets, 8 tasks, 7 domains, about 2M docs; Apache-2.0; `pip install coir-eval`; integrated into MTEB) ([repo](https://github.com/CoIR-team/coir)) | Embedding-model code retrieval | Sanity-check an embedder choice; not a repository benchmark. `coir-eval` on PyPI is 0.7.0 from 2024-07 ([PyPI](https://pypi.org/pypi/coir-eval/json)); run through `mteb` 2.27.0 instead (requires Python ≥ 3.11) ([PyPI](https://pypi.org/pypi/mteb/json)) |
| MTEB(Code, v1) | The aggregate most 2025–2026 model cards quote | Same |
| CodeSearchNet | Docstring-to-function retrieval in six languages | Background only |
| SWE-QA ([paper](https://arxiv.org/html/2509.14635v2), [data](https://github.com/peng-weihan/SWE-QA-Bench)) | Repository-level Q&A, 720 pairs, 15 Python repos, 4 × 3 question taxonomy (What / Why / Where / How) | The template for the golden set's taxonomy and judge rubric; optional external check of the Repo Q&A pipeline on one of its repos |
| CoReQA ([paper](https://arxiv.org/abs/2501.03447)) | Q&A built from GitHub issues and comments, 176 repos, four languages, LLM-as-judge on five aspects (abstract) | Precedent for the issues-based construction method |
| SWE-Explore, CORE-Bench (above) | Exploration and retrieval inside agentic coding | Background for the agentic design |
| RepoProbe, 2026-08 ([abstract](https://arxiv.org/abs/2608.04783)) | Architecture-aware comprehension from GitHub Discussions | Argues issue-derived benchmarks let models "bypass genuine understanding via pattern matching on error logs" (abstract) |

**Metrics** (definitions the harness should implement; the retrieval ones need no LLM)

- Recall@k: fraction of a question's gold evidence items found in the top k. Report at k = 5, 10, 20 and at two granularities: file-level, and span-level (retrieved chunk overlaps a gold line range).
- MRR: mean of 1 / rank of the first gold item. nDCG@10: rank-discounted gain with graded relevance (2 = primary evidence, 1 = supporting).
- Answer correctness: LLM judge against a reference answer. SWE-QA scores correctness, completeness, relevance, clarity and coherence, each on a 20-point scale (100 total), judged five times per dimension with majority voting, with a human evaluation that agreed closely with the judge ([paper](https://arxiv.org/html/2509.14635v2)). For this project add a hard rule that a wrong number, unit, CRS code or identifier fails the item (ties to SDD-09).
- Citation precision: fraction of cited file/line spans that actually support the claim they are attached to. Citation recall: fraction of gold evidence the answer cites. Plus abstention accuracy on deliberately unanswerable questions.

**Golden set of 50–100 questions over the GIS corpus (PROPOSED method)**

1. Record schema: `id`, `question`, `category` (SWE-QA's What/Why/Where/How × sub-intent, plus GIS-specific tags: CRS, units, schema/field, tool parameters, data flow), `reference_answer`, `evidence` (list of `{path, start_line, end_line, grade}`), `corpus_commit`, `answerable` flag, `source` (hand-written, issue-derived, synthetic), `must_match` (exact numbers, EPSG codes or identifiers the answer must contain).
2. Sources, in order of trust: hand-written by Chad while reading the corpus (the only source that covers GIS semantics); issue-derived (below); LLM-drafted from a sampled chunk, then rewritten so the question does not quote the chunk.
3. Pin everything to one corpus commit; evidence line numbers are valid only at that commit. Store the set in the repo as JSONL and version it.
4. Include 10–15% unanswerable or out-of-corpus questions and 10–20% multi-file questions; the SWE-QA results say architecture and data-flow questions are where systems fail.
5. Hold out 20–30% as a test split that is never used for tuning fusion weights, k, or prompts.
6. Effort: 5–8 minutes per verified question gives 4–7 h for 50 and 8–13 h for 100 [estimate]. This is not inside P2-05's 16 h (see contradictions).

**Issue-derived Q&A pairs with LLM-as-judge validation.** SWE-QA and CoReQA are the published versions of it. SWE-QA's pipeline: crawl issues (77,100 from 12 repos), keep long ones (41,955), have an LLM extract questions (127,415), build a taxonomy, instantiate questions against Tree-sitter-parsed repository subgraphs, draft answers with RAG + a strong LLM, then expert validation ([paper](https://arxiv.org/html/2509.14635v2)). Scaled down for one GIS repo: (a) pull closed issues and merged PRs that link to each other; (b) the PR diff gives file and line evidence for free; (c) an LLM turns the issue into a self-contained question and a reference answer grounded in the diff and the touched files; (d) an LLM judge rejects pairs that are unanswerable from the repository at the pinned commit, that depend on the reporter's environment, or whose answer is not supported by the evidence; (e) Chad reviews every surviving pair, because at 50–100 items full human review is affordable. Risks: a single GIS plugin or toolbox may have too few substantive issues; issue-derived questions skew to bugs and error messages; the evidence must be re-based from the fix commit to the pinned corpus commit. The judge should run on a local model through the same OpenAI-compatible endpoint to keep the on-prem premise, with a stronger cloud judge as an explicitly labeled optional path behind the routing policy.

**Tools**

| Tool | Version / license | Fit |
| --- | --- | --- |
| Ragas | 0.4.3, released 2026-01-13, Apache ([PyPI](https://pypi.org/pypi/ragas/json)); the GitHub API reports the old repo path as moved | Has non-LLM `IDBasedContextPrecision` (inputs `retrieved_context_ids`, `reference_context_ids`) alongside LLM-based context precision/recall and faithfulness ([docs](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/)). No release in almost ten months: a maintenance risk |
| DeepEval | 4.3.3, released 2026-11-04, Apache-2.0 ([PyPI](https://pypi.org/pypi/deepeval/json)) | Answer relevancy, faithfulness, contextual precision/recall/relevancy, G-Eval custom criteria, `deepeval test run` pytest integration; local models via `deepeval set-ollama` or a `DeepEvalBaseLLM` subclass; docs warn custom models may not reliably produce valid JSON; results go to Confident AI only after `deepeval login` ([docs](https://deepeval.com/docs/metrics-introduction)). Telemetry is on by default (PostHog); `DEEPEVAL_TELEMETRY_OPT_OUT=1` disables it ([docs](https://deepeval.com/docs/data-privacy)), which the on-prem premise requires |
| `mteb` | 2.27.0, Apache-2.0 ([PyPI](https://pypi.org/pypi/mteb/json)) | Run CoIR tasks against a candidate embedder |
| Custom harness (pytest) | — | Recall@k, MRR and nDCG over ID and line-span matches are a few dozen lines; the judge is one prompt and a JSON schema; results are written next to the index manifest. Shares its runner and report format with SDD-09 |

### 7. Index operations

**Incremental re-indexing keyed by content hash (PROPOSED design facts)**

- File identity: `sha256` of file bytes. Chunk identity: hash of (relative path, chunk text, chunker version). Embedding cache key: hash of (chunk text as sent to the model, model id, model revision, document prefix/instruction, output dims, normalization).
- Change detection: compare the manifest's per-file hashes to the working tree (or `git diff --name-status <manifest commit>..HEAD`); delete chunks of removed and changed files; re-chunk changed and added files; embed only cache misses; then rebuild or optimize the lexical index. In LanceDB Embedded, new rows are searched by scan until `optimize()` folds them into the FTS index ([docs](https://docs.lancedb.com/search/full-text-search)).
- Full rebuild triggers: chunker version or config, embedding model or revision, query/document instruction, output dims, lexical tokenizer version. "Changing tokenization requires rebuilding the index" (same docs).
- BM25 statistics move with every corpus change, so raw lexical scores are not comparable across index versions; rank fusion is unaffected.
- LanceDB's automatic table versioning ([repo](https://github.com/lancedb/lancedb)) gives a version number to record per index build.

**Manifest: minimum fields for a reproducible index**

| Group | Fields |
| --- | --- |
| Identity | manifest schema version, index id, build timestamp, retrieval-core git commit |
| Corpus | repo URL, commit SHA, dirty flag, include/exclude globs, file count, total bytes, license identifier (from SDD-05) |
| Chunker | package version and git SHA, config hash, Tree-sitter runtime and grammar-pack versions (currently `tree-sitter` 0.26.0, `tree-sitter-language-pack` 1.23.1 on PyPI: [1](https://pypi.org/pypi/tree-sitter/json), [2](https://pypi.org/pypi/tree-sitter-language-pack/json)) |
| Embedding | model id, **Hugging Face revision SHA**, dims after truncation, max sequence length, pooling, normalization, query instruction text, document prefix, dtype/quantization, serving backend and its version (sentence-transformers, transformers, torch, CUDA) |
| Lexical | tokenizer function version, BM25 k1 and b, FTS index options |
| Fusion / rerank | fusion method and k, candidate counts per stage, reranker model id + revision + max length + instruction |
| Store | product and version, table name, table version |
| Per file | path, sha256, size, language, chunk ids |
| Per chunk | id, path, start/end line, start/end byte, kind, symbol, content hash, token count |
| Run stats | chunk and token totals, embedding wall time, failures and skipped files with reasons |
| Eval | golden-set version and the metric snapshot taken on this index |

**Size and time for 1,000–5,000 files** — all [estimate]; no GIS corpus is chosen yet (Gate 1), so these are ranges from stated assumptions, to be replaced by a measurement on the first full index.

| Quantity | Assumption | 1,000 files | 5,000 files |
| --- | --- | --- | --- |
| Chunks | 6–10 chunks per file (function- or section-level) | 6,000–10,000 | 30,000–50,000 |
| Tokens to embed | about 400 tokens per chunk | 2.4–4 M | 12–20 M |
| Dense vectors | 1024 dims × float32 = 4,096 bytes per chunk | 25–41 MB | 123–205 MB |
| Dense vectors at 512 dims (MRL) | half | 12–20 MB | 61–102 MB |
| Text + metadata + FTS index | 1–3× raw chunk text | tens of MB | 100–300 MB |
| Embedding wall time, 0.6B model on one GPU with 16 GB VRAM (sizing assumption) | 5,000–20,000 tokens/s (assumed; no measured figure found) | 2–13 min | 10–67 min |
| Embedding wall time on CPU | 10–30× slower than GPU (assumed) | hours | not practical for full builds |
| Query-time vector search | Exhaustive scan of ≤ 50,000 × 1024 floats | milliseconds | milliseconds to tens of ms |

At this scale an approximate-nearest-neighbor index is unnecessary; exhaustive search is exact and removes one tuning surface (LanceDB without a vector index runs an exhaustive scan, "Exact kNN (100% recall)": [docs](https://docs.lancedb.com/search/vector-search)). Binary and generated files (GeoPackage contents, rasters, large XML exports) must be excluded or summarized by the chunker, or the chunk count assumptions fail by orders of magnitude.

## Options and trade-offs

### A. Embedding model

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| Qwen3-Embedding-0.6B (Apache-2.0) | One model for code and prose; runs in sentence-transformers today and as GGUF/vLLM/TEI later; needs a query instruction | Permissive license; 1.2 GB; scales up to the 4B/8B siblings on a real node without changing code |
| gte-modernbert-base (Apache-2.0, 149M) | Fastest to index, no instruction handling, TEI-ready; about 4 points lower on MTEB Code v1 | Runs acceptably on CPU-only boxes |
| jina-code-embeddings-0.5b (CC-BY-NC) | Best published small-model code scores | Non-commercial license blocks delivery without a paid agreement |
| Qwen3-Embedding-4B (Apache-2.0) | About 5 points higher on MTEB-Code; about 8 GB, slower indexing, crowds a shared GPU | The model a larger server would actually run |

### B. Reranker

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Qwen3-Reranker-0.6B | Same family and tooling as the embedder; GPU needed for interactive use; code gain unproven at this size | Apache-2.0; upgrade to 4B on a node |
| gte-reranker-modernbert-base | Standard classifier, simplest serving (TEI, `CrossEncoder`), usable on CPU; small published gain | Apache-2.0; cheapest to run |
| Qwen3-Reranker-4B | Best published code reranking; 1–4 s per query on a single 16 GB-VRAM GPU [estimate] | The right production choice on datacenter GPUs |
| No reranker | Zero latency and code | Drops the planned rerank stage; acceptable only as the ablation baseline |

### C. Store

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| LanceDB (embedded) | pip install, no service, hybrid + RRF + reranker hooks built in, versioned tables | No server-side auth or multi-user; the gateway must own access control |
| Qdrant (server) | Docker in WSL2; richer fusion (weighted RRF, DBSF, multivector); one more service to run and secure | Recognizable service with snapshots and API keys; Apache-2.0 |
| Postgres + pgvector + pg_textsearch | More SQL to write (fusion CTE); one database for index, audit log and app state | Best fit where IT already runs and backs up Postgres |
| FAISS + bm25s | Most glue code: no filters, no incremental lexical updates | Not a product; hard to hand over |

### D. Fusion

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| RRF, fixed k | No tuning, stable across re-indexes | Explainable in one sentence |
| Weighted RRF | One weight to tune on the golden set | Per-corpus tuning becomes a deployment step |
| Score fusion (linear, DBSF) | Needs score normalization and re-tuning after each re-index | Fragile |

### E. Structure and agentic retrieval

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Chunks only | Fits 16 h easily; weakest on architecture and data-flow questions | Hard to differentiate from generic RAG |
| Chunks + import graph + Tree-sitter symbol table | No new toolchain; approximate edges | Works on any language the chunker parses, including the firm's odd formats |
| SCIP / LSP precision | Node or language-server toolchains per language; environment resolution per corpus | Precise answers on mainstream languages; nothing for GIS file formats |
| Agentic loop with index search as one tool | The 30 h project; cost is tokens and latency per question, and local-model tool-calling reliability | Every search step is an auditable action through the gateway, which is the product's premise |

### F. Evaluation tooling

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| Custom pytest harness | Small, shared with SDD-09, no dependency churn | Fully on-prem and inspectable |
| DeepEval | Ready-made judge metrics and pytest runner; active releases; judge reliability on local models is a known weak point | Optional hosted dashboard must stay off and the default telemetry must be opted out |
| Ragas | Familiar metric names; stale release cadence | Same |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| Embedder | Qwen3-Embedding-0.6B at 1024 dims, in process via sentence-transformers 6.x for P2-05; pin the HF revision | Apache-2.0, at the top of the permissive small models on code in the tables found (C2LLM-0.5B, also Apache-2.0, is 0.04 higher in the LateOn-Code table but needs `trust_remote_code=True` and its [card](https://huggingface.co/codefuse-ai/C2LLM-0.5B) names no GGUF, vLLM or TEI path), every serving path available later |
| Embedder fallback | gte-modernbert-base | Encoder, CPU-tolerant, no instruction handling |
| Reranker | Qwen3-Reranker-0.6B behind a switch; gte-reranker-modernbert-base when no GPU slot is free | Apache-2.0 and strong on code relative to bge-reranker-v2-m3; switch because the gain at this size is unproven |
| Reranker decision rule | Keep the stage on by default only if it improves nDCG@10 or answer correctness on the golden set | The vendor tables disagree with the assumption that reranking always helps |
| Store | LanceDB embedded, behind a small `IndexStore` interface | Least operations work inside 16 h; interface keeps Qdrant or Postgres as a later adapter |
| Store fallback / enterprise path | Qdrant server; name Postgres + pgvector + pg_textsearch as the option for Postgres shops | Both permissively licensed; avoid AGPL ParadeDB |
| Lexical field | Project-owned identifier-aware tokenizer writing a second text column; stemming and stop words off | Portable across stores; no store ships one |
| Fusion | RRF with k = 60 pinned in config; 50 candidates per retriever, rerank top 50, return top 8–10 | No calibration; revisit weights only with golden-set evidence |
| Query rewriting | Deterministic identifier/path extraction only in P2-05 | LLM rewriting belongs to the agent loop |
| Late interaction | Not in v1 | No quality gain over the default; storage and dependency cost |
| Structure in P2-05 | File-level import graph, one-hop expansion flag | Cheap, uses the chunker's parser |
| Structure in P4-04 | Tree-sitter tags symbol table + repo map; SCIP/LSP on the roadmap | Works for every parsed language; no extra toolchain |
| Agentic retrieval | P4-04: LangGraph loop with `hybrid_search`, `grep`, `read_file`, `find_symbol`, `graph_neighbors`, capped steps. Keep the scripted hybrid retrieve-then-expand path as a first-class mode and choose the default mode by golden-set score on the local model | Agent + index beats either alone on large models (Cursor, SWE-QA); SWE-QA's 30B-class model shows no agent gain over chunk RAG, so the default on local models has to be measured |
| Serving in P2-05 | In-process models under WSL2; do not depend on Herd for embeddings yet | Embedding and rerank serving is not assumed from Herd in P2-05 |
| Eval harness | Custom pytest harness; retrieval metrics by ID/line span; local-model judge for answers | Small, on-prem, shared with SDD-09 |
| Golden set | 25 seed questions in P2-05, grown to 50–100 in P4-04; issue-derived items fully human-reviewed | Fits the hour budgets; mirrors SWE-QA's method |
| Index location | Under the WSL2 home directory, not a Windows-mounted path | Microsoft's cross-filesystem performance guidance |

## Risks, gotchas and unknowns

- **Reranker gain may be zero or negative on this corpus.** Trigger: rerank-on does not beat rerank-off on the seed set. Fallback: keep the stage as a switchable, measured component, default it to the 149M model or to off, and report the ablation honestly.
- **Local-model agentic search may be unreliable.** The agent gains in the literature come from frontier or 480B-class models; SWE-QA's 30B-class model gains nothing from agents over chunk RAG (65.88 best agent versus 64.86 best RAG). Trigger: the P4-04 agent on the local model scores below one-shot hybrid retrieval. Fallback: scripted retrieve-then-expand pipeline as the default path; agent mode routed to a larger inference node or, where policy allows, to a cloud model.
- **GPU contention.** A vLLM chat model that fills the local GPU leaves no room for a 0.6B embedder plus reranker unless memory is reserved. The flag is `--gpu-memory-utilization`; left unset it resolves to 0.92 (1.0 with the extensible KV cache), so it must be lowered explicitly ([docs](https://docs.vllm.ai/en/latest/cli/serve/)). How much headroom a 0.6B embedder plus reranker need in practice is unmeasured.
- **Stale model-card instructions.** Qwen cards show `task="embed"` for vLLM; current vLLM docs use `--runner pooling` / `--convert`. sentence-transformers 6.x recommends transformers v5+, while cards cite 4.51/4.48 minimums. Expect an hour of version alignment.
- **Qwen3 embedding instruction handling.** Queries need an instruction; documents do not. An index built with one instruction and queried with another silently loses recall; the manifest must store the instruction text.
- **LanceDB FTS details.** `max_token_length` defaults to 40 and stemming, stop-word removal and ASCII folding default on; all are wrong for code and must be set explicitly. Rows added after index creation are scanned, not indexed, until `optimize()`.
- **Cross-filesystem I/O under WSL2** if the corpus or index stays on a Windows-mounted path.
- **Corpus unknowns.** The GIS corpus is not chosen (Gate 1). File counts, binary-file share, and issue volume for issue-derived questions are unknown; an ArcPy toolbox cannot be type-resolved in WSL2 because ArcPy is a Windows-side dependency [reasoned].
- **Benchmark numbers are vendor-reported** and use inconsistent aggregates; a model that leads a table may not lead on GIS scripts and project files. Only the golden set settles it.
- **Licenses not opened in this pass:** SFR-Embedding-Code, CodeRankLLM, Harrier 270M/0.6B, Nemotron-3-Embed, bge-reranker-v2-gemma, Infinity v3's restricted license text. Also not opened: Qdrant snapshots and clustering, Chroma's local hybrid capability.
- **Latency and throughput figures in this brief are estimates.** No measured reranker latency or embedding throughput for the target GPU was found.
- **Ragas maintenance.** Last PyPI release 2026-01-13; avoid a hard dependency.

## Things that contradict the plan's assumptions

1. **"Models are served by Herd nodes" does not hold yet for embeddings and rerankers.** This plan does not assume embedding or rerank serving from Herd. llama-server's `--embedding` flag restricts an instance to embeddings, so serving chat, embeddings and a reranker from llama-server takes separate instances or its router mode (`--models-preset`, untested [unverified]). P2-05 (December) and P4-04 (February) therefore need in-process models or hand-launched servers, and the capstone's "embedding model on a Herd node" story may need another route (for example a dedicated inference node running one embedding server).
2. **The planned cross-encoder reranker is not shown to help on code at sizes that fit the sizing assumption.** Qwen's own numbers put the 0.6B reranker below its retriever on MTEB-Code (73.42 versus 75.41), and the most commonly used open reranker, bge-reranker-v2-m3, scores 41.38. The SDD should treat reranking as a measured, switchable stage, not as an assumed quality gain.
3. **P2-05's 16 h cannot also carry the golden set and "agentic RAG".** P2-05's scope lists dependency-graph retrieval and agentic RAG. An index pipeline, hybrid search, reranker and a metric harness already fill 16 h [estimate]; a 50–100 question golden set with file/line evidence is a further 4–13 h [estimate] with no line in the workbook. `GAP`: about 8 h for golden-set authoring, proposed to be absorbed as 4 h inside P2-05 (25 seed questions) and the remainder inside P4-04 or P3-05, or added explicitly. The agentic loop is proposed for P4-04; P2-05 delivers only the import-graph part of "dependency-graph retrieval".
4. **Several of the best-scoring small code models are non-commercial** (jina-code-embeddings, jina-reranker-v3: CC-BY-NC-4.0). A plan that says "use the best open code embedder" must read "best permissively licensed", because the capstone is a commercial product.
5. **`mlx-embeddings` is GPL-3.0**, which matters if a macOS embedding path were to be bundled with or driven by Herd. The GGUF build under llama.cpp avoids the question.
6. **Workspace location versus runtime.** Python runs in WSL2; Microsoft advises against working across the Windows and WSL filesystems for performance. Indexing should use a WSL-side clone and index directory.

Not a contradiction, but a correction of emphasis: P2-05's last day (Dec 21) falls inside the holiday risk band, already recorded as discrepancy E-04 (planning notes).

## Sources

All accessed 2026-11-05.

- https://huggingface.co/Qwen/Qwen3-Embedding-0.6B — license, dims, context, MRL, instruction use, library minimums, vLLM/TEI support
- https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF — GGUF sizes, llama.cpp commands
- https://github.com/QwenLM/Qwen3-Embedding — model spec table, reranker table
- https://arxiv.org/html/2506.05176v3 — MTEB-Code scores for Qwen3 embedders and rerankers, BGE-M3 dense score
- https://huggingface.co/Qwen/Qwen3-Reranker-0.6B — license, usage, MTEB-Code comparison including bge-reranker-v2-m3
- https://huggingface.co/jinaai/jina-code-embeddings-1.5b — CC-BY-NC-4.0 license, dims, tasks
- https://arxiv.org/html/2508.21290v2 — jina-code-embeddings benchmark averages and comparison rows
- https://huggingface.co/jinaai/jina-reranker-v3 — license, CoIR comparison table of rerankers
- https://huggingface.co/nomic-ai/CodeRankEmbed — license, size, CoIR/CSN numbers, query prefix
- https://huggingface.co/nomic-ai/nomic-embed-code — license, size, CodeSearchNet numbers
- https://huggingface.co/Alibaba-NLP/gte-modernbert-base — license, dims, context, COIR sub-task scores
- https://huggingface.co/Alibaba-NLP/gte-reranker-modernbert-base — license, context, COIR average, serving
- https://huggingface.co/mixedbread-ai/mxbai-rerank-base-v2 — license, benchmark and A100 latency
- https://huggingface.co/BAAI/bge-reranker-v2-m3 — license, base model, usage
- https://huggingface.co/BAAI/bge-m3 — license, dims, context, three retrieval modes
- https://huggingface.co/google/embeddinggemma-300m — Gemma terms, context, MTEB Code, float16 note
- https://huggingface.co/ibm-granite/granite-embedding-english-r2 — license, CoIR
- https://huggingface.co/lightonai/LateOn-Code — late-interaction model facts and the MTEB Code v1 comparison table
- https://pypi.org/project/sentence-transformers/ — version 6.2.0, date, license, encoder classes
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — embedding and rerank flags and endpoints, router flags
- https://docs.vllm.ai/en/latest/models/pooling_models.html — pooling runner flags and endpoints
- https://github.com/vllm-project/vllm/blob/main/examples/pooling/score/qwen3_reranker_offline.py — Qwen3-Reranker `hf_overrides` (upstream example)
- https://docs.vllm.ai/en/latest/cli/serve/ — `--gpu-memory-utilization` and its default
- https://pypi.org/pypi/vllm/json — vLLM 0.33.0 release
- https://github.com/huggingface/text-embeddings-inference — architectures, GPU image tags, endpoints
- https://raw.githubusercontent.com/michaelfeil/infinity/main/README.md — Infinity v3 restricted license note
- https://github.com/Blaizzy/mlx-embeddings — GPL-3.0, supported architectures
- https://api.github.com/repos/OWNER/REPO/releases/latest and https://api.github.com/repos/OWNER/REPO for lancedb/lancedb, qdrant/qdrant, asg017/sqlite-vec, chroma-core/chroma, milvus-io/milvus-lite, facebookresearch/faiss, huggingface/text-embeddings-inference, michaelfeil/infinity, vllm-project/vllm, paradedb/paradedb, timescale/pg_textsearch — release versions, dates, SPDX licenses
- https://api.github.com/repos/pgvector/pgvector/tags — pgvector v0.8.7
- https://pypi.org/pypi/PACKAGE/json for lancedb, qdrant-client, ragas, deepeval, mteb, coir-eval, bm25s, tantivy, faiss-gpu-cu12, tree-sitter, tree-sitter-language-pack — package versions and dates
- https://github.com/lancedb/lancedb — license, embedded mode, versioning
- https://docs.lancedb.com/search/full-text-search — FTS options, BM25, `optimize()` behavior
- https://docs.lancedb.com/search/hybrid-search — hybrid API, RRF default
- https://docs.lancedb.com/reranking — reranker classes, RRF K = 60, custom reranker interface
- https://qdrant.tech/documentation/search/hybrid-queries/ — prefetch, fusion methods, version history
- https://qdrant.tech/documentation/search/text-search/sparse-vector-search/ — BM25 options and defaults
- https://github.com/qdrant/qdrant — license, Docker run, payload filtering
- https://github.com/qdrant/qdrant-client — local mode purpose
- https://github.com/timescale/pg_textsearch — BM25 for Postgres, license, PG versions, limitations
- https://github.com/asg017/sqlite-vec — pre-v1 status, metadata columns
- https://github.com/xhluca/bm25s — tokenizer, persistence, missing filtering/incremental features
- https://github.com/milvus-io/milvus-lite — capabilities and limitations
- https://docs.trychroma.com/docs/overview/introduction and https://docs.trychroma.com/docs/querying-collections/full-text-search — Chroma features (local hybrid unconfirmed)
- https://learn.microsoft.com/en-us/windows/wsl/filesystems — cross-filesystem performance guidance
- https://aclanthology.org/2021.nlp4prog-1.10 — BM25 baselines and code tokenization (abstract-level)
- https://tree-sitter.github.io/tree-sitter/4-code-navigation.html — tags queries
- https://aider.chat/docs/repomap.html — repo map design and default budget
- https://github.com/sourcegraph/scip and https://github.com/sourcegraph/scip-python — SCIP indexers, requirements
- https://github.com/oraios/serena — LSP-based symbol tools, license split
- https://arxiv.org/html/2509.14635v2 and https://arxiv.org/abs/2509.14635 — SWE-QA construction, metrics, results
- https://arxiv.org/abs/2606.07297 — SWE-Explore
- https://arxiv.org/abs/2606.11864 — CORE-Bench
- https://cursor.com/blog/semsearch — semantic search added to a grep-based agent
- https://arxiv.org/abs/2601.23254 — GrepRAG (abstract)
- https://arxiv.org/abs/2501.03447 — CoReQA (abstract)
- https://arxiv.org/abs/2608.04783 — RepoProbe (abstract)
- https://code-rag-bench.github.io/ — CodeRAG-Bench findings
- https://github.com/CoIR-team/coir — CoIR composition, license, tooling
- https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/ — Ragas ID-based and LLM-based context precision
- https://deepeval.com/docs/metrics-introduction — DeepEval metrics, local models, pytest
- Planning notes — Herd boundary, WSL2 environment
- Herd's interface documentation (separate Herd project), reviewed 2026-11-05
- Planning notes — P2-05 and P4-04 hours, dates and dependencies

## Verification log (2026-11-05)

Method: each source below was opened on 2026-11-05 (raw model-card READMEs, repository LICENSE files, PyPI JSON, GitHub release pages, documentation pages, arXiv HTML and abstract pages, and local files). The GitHub REST API was rate-limited during this pass, so release tags and dates were read from `github.com/<owner>/<repo>/releases/latest` redirects and release pages instead. `CONFIRMED (was [unverified])` means the brief had tagged the claim and a primary source now supports it. Rows marked UNVERIFIABLE were not confirmed from a source opened in this pass and must not be relied on.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| Qwen3-Embedding-0.6B: Apache-2.0, 1024 dims, MRL 32–1024, 32K context, instruction worth 1–5%, transformers ≥ 4.51.0; MTEB-Code 75.41 (4B 80.06, 8B 80.68) | CONFIRMED | https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/README.md (front matter, lines 35–36, 54, 58); https://arxiv.org/html/2506.05176v3 Table 3 | None |
| Official GGUF sizes (Q8_0 639 MB, F16 1.2 GB) and `llama-server --embedding --pooling last` | CONFIRMED | https://huggingface.co/api/models/Qwen/Qwen3-Embedding-0.6B-GGUF/tree/main (639,150,592 and 1,197,629,632 bytes); GGUF card usage section | None |
| Reranker-versus-retriever comparison (retriever 75.41, 0.6B reranker 73.42, 4B 81.20, bge-reranker-v2-m3 41.38) cited to "paper Table 9" | CORRECTED | https://arxiv.org/html/2506.05176v3 Table 4 holds the reranking results; Table 9 is the per-task MTEB(Code, v1) table for embedders. Same rows: https://huggingface.co/Qwen/Qwen3-Reranker-0.6B/raw/main/README.md lines 267–279 | Citation changed to Table 4 in Bottom line 4 and §2; added that reranker scores use the top-100 candidates from Qwen3-Embedding-0.6B. The numbers were right |
| License traps: jina-code-embeddings-0.5b/1.5b and jina-reranker-v3 are CC-BY-NC-4.0; `mlx-embeddings` is GPL-3.0; EmbeddingGemma is gated under Gemma terms, 2048-token context, no float16 | CONFIRMED | Card front matter (`license: cc-by-nc-4.0`) for all three Jina models; https://raw.githubusercontent.com/Blaizzy/mlx-embeddings/main/LICENSE; https://huggingface.co/google/embeddinggemma-300m (`gated: manual`, `license:gemma`, "Maximum input context length of 2048 tokens", float16 note) | None |
| Qwen3-Embedding-0.6B is the "best permissive small model on code in the tables found" | CORRECTED | https://huggingface.co/lightonai/LateOn-Code/raw/main/README.md lines 443–444: C2LLM-0.5B 75.46 versus Qwen3-Embedding-0.6B 75.42; https://huggingface.co/codefuse-ai/C2LLM-0.5B/raw/main/README.md (`license: apache-2.0`, `trust_remote_code=True`) | Reason reworded in Recommended defaults. Recommendation unchanged: the 0.04 gap is noise and C2LLM needs remote code |
| LanceDB 0.41.0 (2026-10-29), Apache-2.0; hybrid search defaults to RRF with K = 60; `MRRReranker(weight_vector, weight_fts)`; `LinearCombinationReranker` deprecated | CONFIRMED | https://pypi.org/pypi/lancedb/json; https://github.com/lancedb/lancedb/releases/tag/v0.41.0; LICENSE on main; https://docs.lancedb.com/reranking; https://docs.lancedb.com/search/hybrid-search | None |
| LanceDB FTS defaults (`simple` tokenizer, `max_token_length` 40, lower-casing, stemming, stop-word removal and ASCII folding on); unindexed rows are scanned until `optimize()`; changing tokenization needs a rebuild | CONFIRMED | https://docs.lancedb.com/search/full-text-search ("Default index parameters", "Keeping the index up to date") | None |
| LanceDB's RRF/MRR rerankers "support multivector inputs" (offered in §4 as a late-interaction path) | CORRECTED | https://docs.lancedb.com/reranking, "Multi-vector reranking": `rerank_multivector()` combines result sets from several vector queries | §4 reworded: this is not late interaction; LanceDB's handling of per-token vectors is tagged [unverified] |
| At this scale exhaustive search is exact and no ANN index is needed (LanceDB behavior without an index) | CONFIRMED (was [unverified]) | https://docs.lancedb.com/search/vector-search: no index means exhaustive brute-force search, "Exact kNN (100% recall)" | [unverified] tag replaced by the citation |
| Qdrant 1.20.0 (2026-10-22), Apache-2.0; RRF `k` defaults to 2, configurable since 1.16, weighted since 1.17, DBSF 1.11, formula 1.14, multivector rescoring; docs recommend BM25 on a full-text index; sparse BM25 defaults to the `word` tokenizer with English stemming and stop words; default Docker run is unauthenticated; client local mode is for "development, prototyping and testing" | CONFIRMED | https://github.com/qdrant/qdrant/releases/tag/v1.20.0; LICENSE on master; https://qdrant.tech/documentation/search/hybrid-queries/; https://qdrant.tech/documentation/search/text-search/sparse-vector-search/; qdrant README line 52; qdrant-client README line 74 | The brief's `concepts/hybrid-queries/` URL now redirects; links updated to `search/hybrid-queries/` |
| Qdrant "API keys" as the enterprise story | CONFIRMED (was [unverified]) | https://qdrant.tech/documentation/security/: admin, read-only and granular per-collection API keys, TLS, audit logging | Store-table cell now cites the security docs; the tag is narrowed to snapshots and clustering |
| pgvector v0.8.7; pg_textsearch v1.5.1 (2026-10-02), PostgreSQL license, PG 17 and 18, Linux amd64/arm64, BM25 statistics include RLS-hidden rows; ParadeDB v0.26.5 (2026-11-04), AGPL-3.0 | CONFIRMED | https://github.com/pgvector/pgvector/tags; https://github.com/timescale/pg_textsearch/releases/tag/v1.5.1, its LICENSE and README (lines 18–30, 491–493); https://github.com/paradedb/paradedb/releases/tag/v0.26.5 and LICENSE | None |
| Other store versions: sqlite-vec v0.1.9 (2026-03-31, Apache/MIT, "pre-v1"); faiss v1.15.1; faiss-gpu-cu12 1.14.1.post1; bm25s 0.3.16; tantivy 0.27.0; Chroma 1.5.9 (2026-05-05); Milvus Lite v3.2.2 (2026-10-13) | CONFIRMED | GitHub release pages for each tag; https://pypi.org/pypi/faiss-gpu-cu12/json, .../bm25s/json, .../tantivy/json; sqlite-vec README line 11, LICENSE-APACHE and LICENSE-MIT | None |
| Milvus Lite quotation "No authentication, users, RBAC, or TLS" | CORRECTED | https://raw.githubusercontent.com/milvus-io/milvus-lite/main/README.md line 338: "No authentication, users, roles, RBAC, or TLS" | Quotation fixed |
| sentence-transformers 6.2.0 (2026-10-21), Apache-2.0, Python ≥ 3.10; recommends PyTorch 2.2+ and transformers v5.0+; ships `CrossEncoder`, `SparseEncoder`, `MultiVectorEncoder`; Qwen3-Reranker loads as `CrossEncoder` | CONFIRMED | https://pypi.org/pypi/sentence-transformers/json; https://pypi.org/project/sentence-transformers/; Qwen3-Reranker card lines 64–66 | None |
| llama-server flags: `--embedding`/`--embeddings` ("restrict to only support embedding use case"), `--pooling {none,mean,cls,last,rank}`, `--rerank`/`--reranking`, `/v1/embeddings`, `/v1/rerank`, encoder rerankers bounded by `--ubatch-size`, router flags with `--models-max` default 4 | CONFIRMED | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md lines 176, 213–214, 230–232, 789–791, 845–846 | None |
| `/v1/rerank` described as an "OpenAI-compatible" route | CORRECTED | llama.cpp server README line 778 ("Similar to https://jina.ai/reranker/"); https://docs.vllm.ai/en/latest/models/pooling_models/ ("Cohere Rerank API (/rerank, /v1/rerank, /v2/rerank)") | Bottom line 9 reworded |
| vLLM "latest GitHub release tag v0.33.0rc3, 2026-11-02" given as the version | CORRECTED | https://pypi.org/pypi/vllm/json: stable 0.33.0 uploaded 2026-11-02; https://github.com/vllm-project/vllm/releases/tag/v0.33.0 exists; `releases/latest` redirects to the rc tag | Serving table now names 0.33.0 from PyPI and warns against pinning the rc tag |
| vLLM pooling: `--runner pooling`, `--convert <type>`, endpoints `/v1/embeddings`, `/rerank`, `/v1/rerank`, `/v2/rerank`, `/score`, `/pooling`; removals in v0.21 | CONFIRMED | https://docs.vllm.ai/en/latest/models/pooling_models/ | None |
| Qwen3-Reranker under vLLM needs `hf_overrides` (`Qwen3ForSequenceClassification`, `classifier_from_token`, `is_original_qwen3_reranker`) | CONFIRMED (was [unverified for upstream]) | https://github.com/vllm-project/vllm/blob/main/examples/pooling/score/qwen3_reranker_offline.py lines 49–63 | Citation moved from the Ascend tutorial to the upstream example; tag removed |
| vLLM GPU memory flag and default (GPU contention risk) | CONFIRMED (was [unverified]) | https://docs.vllm.ai/en/latest/cli/serve/: `--gpu-memory-utilization`; "If unspecified, 1.0 with the extensible KV cache ... and 0.92 otherwise" | Flag name and default written into §1 and the GPU-contention risk; tags removed |
| TEI v1.9.4 (2026-09-15), Apache-2.0; supports Qwen3, Qwen2, ModernBERT, Gemma3, Mistral, JinaBERT; the image tag for the newest consumer GPU generation is experimental; listed rerankers are XLM-RoBERTa, GTE and ModernBERT classifiers | CONFIRMED | https://github.com/huggingface/text-embeddings-inference/releases/tag/v1.9.4; README lines 70–71, 103–112, 367 | None |
| Infinity v3.0.0 (2026-10-26) is under the "Infinity Restricted MIT License 1.0"; Python packages stay MIT | CONFIRMED | https://github.com/michaelfeil/infinity/releases/tag/v3.0.0; README "Licensing" section | None |
| Embeddings and reranking are not assumed from Herd in P2-05 | CONFIRMED | Herd's interface documentation (separate Herd project), reviewed 2026-11-05 | None |
| "Serving chat + embeddings + reranker means three processes" stated as the only route | CORRECTED | llama.cpp server README "Model presets" section (preset keys are command-line arguments; router flags at lines 230–232) | Contradiction 1 now names router mode as an untested alternative that Herd does not use. The conclusion (P2-05 and P4-04 use in-process or hand-launched models) is unchanged |
| Cursor: +12.5% answer accuracy on average (6.5–23.5%), code retention +0.3% and +2.6% on codebases of 1,000+ files, custom embedding model, "the combination of these two leads to the best outcomes", published 2025-11-06 | CONFIRMED | https://cursor.com/blog/semsearch (`datePublished` 2025-11-06) | None |
| SWE-QA v2 facts: 720 pairs, 15 Python repos, 77,100 / 41,955 / 127,415 pipeline counts, voyage-code-3, top-10, 500-line sliding windows, 61.41 / 70.79 / 50.80 / 68.57, architecture exploration 61.84, data/control-flow 65.05, ACL 2026 Findings, v2 dated 2026-04-26 | CONFIRMED | https://arxiv.org/html/2509.14635v2 (Tables 3 and 4, Appendix); https://arxiv.org/abs/2509.14635 | None |
| Reading of SWE-QA for local models: "the one small local model ... (30B, direct) is far behind" | CORRECTED | https://arxiv.org/html/2509.14635v2 Table 3: Qwen3-Coder-30B direct 50.80, function-chunk RAG 63.40, sliding-window RAG 64.86, SWE-agent 57.44, OpenHands 65.88; text: smaller models "benefit less from agent frameworks, with agent-based methods performing on par with or worse than RAG" | Bottom line 7, the evidence table row, reading (3), the local-model risk and the "Agentic retrieval" recommendation now state this. The recommendation gains a condition: keep the scripted hybrid path as a first-class mode and choose the default by golden-set score |
| SWE-QA judge scores "correctness, completeness, relevance, clarity and reasoning, each 1–20" | CORRECTED | https://arxiv.org/html/2509.14635v2 §4 and Appendix B.2: fifth dimension is coherence; each on a 20-point scale, 100 total; five evaluations per dimension with majority voting | Metrics bullet reworded |
| SWE-Explore quotation "a clear performance tier above classical retrieval"; 848 issues, 10 languages, 203 repos | CORRECTED | https://arxiv.org/abs/2606.07297 abstract: "agentic explorers form a clear tier above classical retrieval"; the figures are correct | Quotation fixed in Bottom line 7 and the evidence table |
| CORE-Bench: 180K+ queries, "sharp drop from traditional code search to code retrieval in agentic coding settings", fine-tuning recovers much of it, EMNLP 2026 | CONFIRMED | https://arxiv.org/abs/2606.11864 (abstract and comments field) | None |
| GrepRAG: "a naive grep-based retriever outperforms graph-based methods"; gain "with BM25 identifier-weighted re-ranking" | CORRECTED | https://arxiv.org/abs/2601.23254 abstract: Naive GrepRAG is "comparable to sophisticated graph-based baselines"; GrepRAG adds identifier-weighted re-ranking and structure-aware deduplication for the 7.04–15.58% relative EM gain | Evidence-table row reworded; [unverified] replaced by "abstract; full paper not opened" |
| CoReQA (176 repos, four languages, LLM-as-judge) and RepoProbe (GitHub Discussions; issue-derived sets reward error-log matching) | CONFIRMED (were [unverified]) | https://arxiv.org/abs/2501.03447; https://arxiv.org/abs/2608.04783 | Tags removed; RepoProbe link changed from alphaxiv to arXiv; both added to Sources |
| Ragas 0.4.3 (2026-01-13); DeepEval 4.3.3 (2026-11-04), Apache-2.0; Ragas `IDBasedContextPrecision` with `retrieved_context_ids` / `reference_context_ids` | CONFIRMED | https://pypi.org/pypi/ragas/json; https://pypi.org/pypi/deepeval/json; https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/ | None |
| DeepEval "default telemetry behavior not confirmed" | CORRECTED | https://deepeval.com/docs/data-privacy: "By default, deepeval uses PostHog to track only very basic telemetry data"; opt out with `DEEPEVAL_TELEMETRY_OPT_OUT=1` | Tools table and Options F now state that telemetry is on by default and must be opted out. The custom-harness recommendation is unchanged |
| `mteb` 2.27.0, `coir-eval` 0.7.0 (2024-07), `tree-sitter` 0.26.0, `tree-sitter-language-pack` 1.23.1 | CONFIRMED | PyPI JSON for each package | Added that `mteb` 2.27.0 requires Python ≥ 3.11 |
| Model-card facts used in tables: gte-modernbert-base and gte-reranker-modernbert-base (Apache-2.0, 149M, 8192, "Average(20)" 79.31 / 79.99, TEI); LateOn-Code MTEB Code v1 table and model facts; jina-code-embeddings paper averages (78.72 / 78.94 / 74.69 / 79.84); jina-reranker-v3 CoIR table; mxbai-rerank-v2 "Code Search" and A100 latency | CONFIRMED | Raw READMEs of the five cards; https://arxiv.org/html/2508.21290v2 | None |
| Microsoft WSL filesystem guidance; aider repo-map quotations; Tree-sitter tags captures; scip-python requirements; SCIP repository moved to `scip-code/scip`; Serena license split | CONFIRMED | https://learn.microsoft.com/en-us/windows/wsl/filesystems; https://aider.chat/docs/repomap.html; https://tree-sitter.github.io/tree-sitter/4-code-navigation.html; scip-python README lines 9–27; `github.com/sourcegraph/scip` 301 redirect; https://raw.githubusercontent.com/oraios/serena/main/LICENSE | None |
| Schedule citations: P2-05 16 h Dec 18–21, P4-04 30 h Feb 7–13 depending on P2-05 and P3-03, P5-04 Cut-first, E-04 | CONFIRMED | Planning notes | None |
| Reranker latency ranges, embedding throughput, index sizes and build times for the target GPU | UNVERIFIABLE | No measured figure exists for this hardware; the brief already tags them [estimate] | None. Treat as planning placeholders; P2-05 must measure them |
| Chroma local hybrid capability; Harrier, Nemotron-3-Embed and pplx-embed releases; SFR-Embedding-Code license; Zhang et al. 2021 tokenization method; the aimultiple reranker benchmark; Claude Code team statements; "Ragas repo path moved" | UNVERIFIABLE | Not opened in this pass | Existing [unverified] tags kept. None of these carries a recommendation |
| Published scores and sizes for CodeRankEmbed, nomic-embed-code, granite-embedding-english-r2 and bge-m3 as quoted from their own cards | UNVERIFIABLE | Only the license front matter of these cards was re-read (MIT, Apache-2.0, Apache-2.0, MIT: confirmed) | None. These are rejected candidates |
| llama-server router presets can carry `embedding` / `reranking` per model; LanceDB storage of per-token vectors; Qdrant snapshots and clustering | UNVERIFIABLE | Docs sections not opened or behavior not tested | Tagged [unverified] where they appear |
| ArcPy symbols stay unresolved under scip-python in WSL2 | UNVERIFIABLE | Reasoned, not tested (already marked so in the brief) | None |
