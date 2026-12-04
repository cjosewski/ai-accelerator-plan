# SDD-12 — Fine-tuning: Mini Project 5 as specified, and the FIM fine-tune

**Document home:** this planning repository (D-PLAN.58); this is the current cross-project contract or a component design pending transfer to its implementation repository. Calendar/reference metadata below records the November 7 adoption; edit [project.json](../../project.json) and regenerate [schedule views](../generated/schedule.md) for planning changes. Technical requirements and estimates remain owned here until a documented transfer.

| | |
| --- | --- |
| Status | Draft v0.4 — PROPOSED. Design complete for review; technical owner choices and implementation evidence remain open. Calendar and workbook IDs reconciled to the user’s 2026-11-07 adoption; prior design history is retained in the Appendix |
| Date | 2026-11-05 |
| Workbook deliverable(s) | **P3-02** FIM fine-tune of a code LLM on engineering code (LoRA) — 24 h reference, Must, Phase 3, target 2026-12-18 to 2026-12-21; **P3-03** Mini Project 5: engineering question/code-snippet pairs — 18 h reference, Must, Phase 3, target 2026-12-22 to 2026-12-25. Source: [current facts](../generated/schedule.md). Technical estimates in §5 remain unchanged; their workbook comparison is historical where explicitly retained |
| Gate | No separate domain gate. MS-2 numeric/eval functions must be integrated before the real Gate 3 pass and final seven-package freeze (target 2027-01-12). All required Core work, including Mini Project 5 and the harness/export path, is due by the 2027-02-11 live cutoff. The three-domain Gate 4 targets February 5, while course work finishes per the program schedule; extra domain FIM remains Full unless separately selected. |
| Repo | Fine-tune: the platform repository, folder `finetune/` with its own lockfile, not a workspace member (SDD-00 D-00.1, §3.1; PROPOSED); MS-2's functions in the platform repository's `packages/aia-evals`. Mini Project 5: its own repository (PROPOSED, D-12.4) |
| Depends on | P3-01 learning block. SDD-00 GAP-00.6 fine-tune environment before the harness run. SDD-05: Gate 1 manifests, aia_corpora.load, aia_contracts.corpus files/permits, exclusion-checked trimesh smoke source, and the required M&S pool rows before training. SDD-06: pinned tree-sitter and tree-sitter-python wheels. SDD-09: agreed numeric/bootstrap signatures (D-09.6 A), integrated before final Gate 3. Herd's OpenAI-compatible endpoint serving GGUF files, with its key. Full: SDD-10 completion path (GAP-00.9) for FR-23. Extended: a vLLM serving path for FR-28. Shared contracts and constraints: SDD-00 §5.4, §5.13, §5.16, §5.17, §5.20, §5.21, §7.1, §7.4, D-00.21, C-1, C-14, C-15, C-17, C-18, C-26, C-28 to C-30 |
| Consumed by | SDD-15: verified harness/export from MS-1 and MS-3. SDD-09: MS-2 literal_equal, aia_evals.fim and paired_cluster_bootstrap in P3-05 before real Gate 3. SDD-16: node1-tuned and its fleet entry for the Full FIM segment. SDD-10: node1-tuned completion route. SDD-00 §7.2: node1-tuned |
| Evidence | [finetuning](../research/finetuning.md), program requirement, [gpu-env-vllm](../research/gpu-env-vllm.md), [corpora-ms](../research/corpora-ms.md), [corpora-gis](../research/corpora-gis.md), [corpora-aec](../research/corpora-aec.md), [models-fleet-rental](../research/models-fleet-rental.md); [SDD-00](SDD-00-system-architecture.md) v0.3, the separate Herd project, [SDD-05](SDD-05-corpora-licensing.md), [SDD-09](SDD-09-eval-harness.md), [SDD-15](SDD-15-test-generator-ms.md), [SDD-16](SDD-16-capstone.md); exec-schedule (historical) (R40) and schedule-facts (historical); E-nn and D-PLAN.n in [DECISIONS](../plan/DECISIONS.md); plan context as plain text: the planning analysis, research-conflicts item 19, planning notes; primary sources in Appendix A |
| Cohort-only material | Mini Project 5's specification is course material and is not reproduced here; this file refers to it only as "the program requirement" (E-17; SDD-00 C-26; D-PLAN.20, D-PLAN.58) |
| Reading conventions | Briefs use `key §n` or `key BL n`; RC n identifies a conflict in SDD-00. SETTLED means an explicit owner decision; PROPOSED remains a design recommendation. `[estimate]`, `[analysis]`, `[choice]` and `[unverified]` distinguish sizing, reasoning, defaults and facts still to verify. Tiers are incremental Core, Full and Extended. Main-text workbook IDs use the revised mapping; all retained R40/R45/R50 dates, margins and needed-by dates are historical scenario references, never current commitments. The current calendar block and SCHEDULE.md control dates. Workbook allowances in the technical body retain the November 5 comparison unless explicitly labelled current; new allowances do not revise those estimates. Appendix history and older cited sources retain original IDs |

**Calendar and IDs as adopted 2026-11-07 (historical; superseded).** Capacity is **40 h/week**. Last live lecture: **2027-02-11**; course work finishes per the program schedule, with 32 h of blogs/portfolio targeted February 12–17. Phase 5 is **2027-02-18–2027-03-21**, demo **2027-03-04**; capstone work continues past the target if needed. Current reference IDs: **P3-02, P3-03**. Gates target **November 23, December 15, January 12 and February 5**. The then 39-row **782 h reference** does not replace SDD estimates or certify feasibility. All three domains and freeze/rerun rules remain. [Current schedule](../plan/SCHEDULE.md); versioned crosswalk (historical). Historical scenarios and Appendix IDs remain unchanged; technical contracts and tier estimates are unchanged. **Current:** the November 14 calendar (D-PLAN.45) and the 37-deliverable / 672 h reference (D-PLAN.55 removed the Herd rows, D-PLAN.56 added four blogs) are in the [generated schedule](../generated/schedule.md).

## 1. Summary

The adopted workbook separates **P3-02 FIM (24 h)** and **P3-03 Mini Project 5 (18 h)**; earlier workbooks merged them (E-17). This SDD owns both, while preserving their distinct technical tiers and program requirements. Mini Project 5 is a program requirement; the FIM fine-tune (HANDOFF §7) is the project's own experiment with no gate. **Core** (22.75 h; workbook 24 h): Mini Project 5 as specified; the harness P4-06 builds its SFT on, proven by a two-hour unattended run, a GGUF export and Herd serving the base model; and the numeric functions SDD-09 adopts before the stage-2 freeze. **Full** (25.25 h): the FIM fine-tune itself, a QLoRA adapter on `Qwen2.5-Coder-7B` from SDD-05's M&S pool, scored as served files on three held-out domains, numeric literals included; then deeper evaluation, a second run, `--lora` serving, governed completions and a firm-archive kit. **Extended** (27.5 h): 14B, repository-level FIM, public benchmarks, MLX and vLLM serving, C#. Biggest risk: no measurable gain, because the pool is small and pretraining already covers Python engineering code.

**Decisions Chad needs to make** (PROPOSED; detail in §4.2 and §9.1)

| ID | Question | Recommendation | Needed by |
| --- | --- | --- | --- |
| D-12.1 (D-PLAN.14 points here) | Which tier holds the FIM fine-tune result, given E-17? | A: Full for the additional domain FIM result; Core retains required Mini Project 5, the harness and numeric functions (22.75 h), due February 11. B promotes the additional 11 h if Chad chooses; C replaces Mini Project 5 only by Chad's recorded decision (D-PLAN.54). No historical margin proves fit | Before the affected implementation and live-course allocation |
| D-12.3 | What does the FIM train and test on? | Train on SDD-05's M&S pool (D-05.5 B); test on each domain's Gate 1 primary code corpus, never trained on | Gate 1 (R40: 2026-11-22) |
| D-12.2 | Which model variant (research-conflicts item 19)? | `Qwen/Qwen2.5-Coder-7B` base at a pinned revision; the 14B base is Extended (FR-25); the Instruct variant is SDD-15's | P3-02 start (R40: 2026-12-16) |
| D-12.8 | What does the Full tier's second run change? | Let the first run decide: a measured gain, then oversample numeric-literal spans; no gain, then a larger M&S pool from SDD-05 | MS-7's report; at the latest Gate 4 (R40: 2027-01-24) |
| D-12.5 | What is published? | Card, TrainingManifest and metrics; adapter and GGUF once D-00.17 sets a license; never the span dataset | Gate 4 (R40: 2027-01-24) |
| D-12.4 | Where does Mini Project 5 live, and is it public? | Its own repository, private until the course review, then public after the C-26 review | P3-02 start (R40: 2026-12-16) |
| §9.4 | One additive change to SDD-00 §5.17 (`exports[]`) | Accept, so the Full serving variants need no contract change during the core freeze | P3-05 start, stage-2 rehearsal (R40: 2026-12-23) |

Also PROPOSED: D-12.9 (Full and Extended code stays outside the core hash, §4.2). Withdrawn in v0.3 (Appendix C): D-12.6, now SDD-00 C-15's recorded exception (CR-106); D-12.7 and GAP-12.3, now SDD-00 GAP-00.9 (Full, SDD-10) with SDD-16's FIM segment; and v0.2's budget devices. Current capacity is 40 h/week; course time sits outside it (D-PLAN.7). The live cutoff is 2027-02-11. Phase 5 runs 2027-02-18 to 2027-03-21 with capstone work continuing past it if needed; March 21 is a planning target, not a support cutoff.

## 2. Goals

### 2.1 Goals

- **G-1 (Core)** Mini Project 5 meets the program requirement (E-17).
- **G-2 (Core)** P4-06 starts from a harness proven end to end on the training host: dataset adapter, a QLoRA trainer whose checkpoints survive a multi-hour unattended run, merge, GGUF export, Herd serving and a TrainingManifest (SDD-00 §5.17), so the SFT-specific remainder stays at GAP-00.23's 2.5 h.
- **G-3 (Core)** `aia-evals` holds one numeric equality (`literal_equal`), the FIM scorer and the clustered bootstrap before the stage-2 freeze, so no later milestone here changes a core package (SDD-09 D-09.6 A; SDD-00 D-00.21).
- **G-4 (Full)** A measured answer: does the served tuned GGUF complete engineering code better than the served base GGUF, numeric literals in particular, on repositories it never saw? The answer may be "no" and is reported either way.
- **G-5 (Full)** One tuned model served by Herd and reachable through the gateway, traceable to its base revision, data and configuration; the file evaluated is the file served (SDD-16 FR-24 shows it).
- **G-6 (Full)** A firm can see how its own archive would be fine-tuned: a recipe, model and dataset cards, the license policy and a measured result ([PROGRAM](../plan/PROGRAM.md#purpose-and-scope)).
- **G-7 (Extended)** The result is tested beyond one 7B model, one engine, one context format and one language.

### 2.2 Non-goals in every tier

| Not built here in any tier | Where it goes instead |
| --- | --- |
| The test-generation SFT adapter on `Qwen2.5-Coder-7B-Instruct` and pair mining | SDD-15 (P4-06), on this harness (GAP-00.23) |
| Adapting Mini Project 5 | Only by Chad's recorded decision (D-PLAN.54) |
| Publishing a span dataset, or committing code text in eval cases | Never (D-12.5): pointers and seeds only |
| Training on copyleft, unlicensed or excluded sources | Never: SDD-05 families P and O only (SDD-00 C-18) |
| Training on the rented node | Never: it is for scale tests and the capstone demo (HANDOFF §5; ground rule 7) |
| GIS training rows | Not planned: the permissive GIS code is about 2.4 MB (corpora-gis Contradicts 6); GIS stays a held-out test domain |
| Two-GPU DDP, hyperparameter search beyond D-12.8, experiment dashboards (Trackio, MLflow) | No named goal: a single-card run finishes overnight, and trainer logs plus the manifest suffice (finetuning Finding 9, recommended defaults) |
| Per-request adapter selection through the gateway | Roadmap: `ModelClient.complete` carries no adapter field (SDD-00 §5.20); one adapter per endpoint entry meanwhile (FR-22) |
| CodeBLEU, RepoBench | No named goal: a stale package, and no repository-level training before FR-26 (finetuning §4) |

### 2.3 Failure conditions

P3-02 has failed, even if every task ran, if any of these holds:

1. Mini Project 5 does not meet the program requirement.
2. A training sample comes from a source that `permits(entry, "finetune")` refuses or from a test repository, or a test sample's file or context also appears in training.
3. Base and tuned are scored on different spans, files, endpoints or decoding settings; a result is reported without its span count, file count and clustered interval; or a null result is hidden.
4. The tuned file that was evaluated is not the file served (SHA-256 differs), or no TrainingManifest ties it to its base, data and configuration.
5. Third-party code text leaves the box in a published artifact.
6. A training or evaluation job opens a non-loopback connection at run time (SDD-00 C-14).
7. A milestone after MS-2 changes one of the seven core packages between the final all-package `freeze/core` tag and the last Gate 4 confirmation run (D-00.21).
8. The firm-archive recipe admits a source outside families P and O, or one that skipped the exclusion check.

## 3. Requirements

FR-1 to FR-3 are Mini Project 5; the rest are the fine-tune. FR-1 to FR-18 keep their v0.2 numbers, because SDD-09 and SDD-15 cite them; FR-19 to FR-29 are new. Every row is tested whatever its tier.

### 3.1 Functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| FR-1 | Mini Project 5 follows the program requirement | Meets the program requirement; evidence: the operative checklist | Core | E-17; program requirement |
| FR-2 | Mini Project 5 meets the program requirement's success criteria | The metrics file shows each required value against its threshold; every row passes | Core | Same; program requirement |
| FR-3 | Mini Project 5 ships the deliverables the program requirement lists | `git ls-files` lists each; a fresh clone runs end to end with the README's commands | Core | Same; SDD-00 C-28 |
| FR-4 | Sources enter only through `aia_corpora.load` and `aia_contracts.corpus.files()` and `permits()` (SDD-05 FR-7): `permits(entry, "finetune")` for training and validation sources, `permits(entry, "index")` for test sources. The data builder adds one check: no source is in two splits, and no test source is a training or validation source | Tests: a fixture entry that `permits()` refuses and a test source listed in the pool are each refused with a named error; the build log lists every admitted source with its SPDX id | Core | SDD-05 FR-7, FR-17; SDD-00 C-18, §5.17 |
| FR-5 | Split by repository (D-12.3): test = each domain's Gate 1 primary code corpus; validation = pymunk, the smallest pool repository by `.py` lines (corpora-ms §2) [choice]; train = the other pool entries. Exact deduplication (SHA-256 of normalized file text) runs across splits; a hash of left context, middle and right context of every test sample is checked against the training index (MHRC-Bench practice) | `dataset.json` records each source's split; `leakage.json` shows 0 exact-file hits and 0 context-hash hits in test | Full | finetuning §2 |
| FR-6 | File filters with the StarCoder2 values (over 100k lines; mean line length > 100 or maximum > 1,000 characters; < 25 % alphabetic; auto-generated markers in the first 5 lines; encoded-data runs > 1,024 characters) and a gitleaks secret scan; flagged files are dropped, never redacted | `dataset.json` counts dropped files per reason; a fixture with a planted fake key is dropped | Full | finetuning §2 |
| FR-7 | Span sampler on the pinned `tree-sitter-python` grammar: one middle per sample, drawn from statements, blocks, function bodies, call arguments and expressions, plus about 10 % random character spans; files that fail to parse use random spans; spans holding a numeric literal carry `has_numeric`. At most k spans per file, k = min(8, ceil(target / files)) [choice], non-overlapping within a file; no source above 25 % of a split's samples [choice]. Records go through FR-19's windowing | A fixture test covers each span kind, the parse-failure fallback, the numeric tag and both caps; `dataset.json` reports samples per source and a samples-per-file histogram | Full | finetuning §1, §2 |
| FR-8 | Probe before any long run: load the base in NF4, check the FIM prompt and the stop tokens on 5 hand-made spans, run 50–200 steps on the smoke dataset, record peak memory and tokens per second; derive the sample count of a full run (what the pool yields, capped so one epoch takes ≤ 10 h of GPU time) and `save_steps` (about 30 minutes of GPU time); a 20-step run stopped at step 10 and resumed finishes at step 20 | `probe.json` holds `peak_mem_gib`, `tokens_per_s`, `n_samples`, `save_steps` and the arithmetic; the resume test passes | Core | finetuning §3 |
| FR-9 | QLoRA run: base at a pinned revision; NF4, double quantization, bf16 compute; LoRA r = 16, alpha = 32, dropout 0.05, `target_modules="all-linear"`; learning rate 2e-4, cosine, 3 % warm-up, set explicitly (TRL's default is 2e-5); `max_length` = 2,048, FR-19's window (TRL's default is 1,024 with `keep_start`, which cuts the completion); one epoch; per-device batch 1–2 with accumulation to an effective 16 [choice]; completion-only loss; no added tokens, no `modules_to_save`; seed recorded; `save_strategy="steps"`, `save_steps` from FR-8, `save_total_limit=2`, validation loss at each save; resume through `resume_from_checkpoint` | The run directory holds the adapter, `trainer_state.json` and a config whose hash equals the TrainingManifest's `trainer.config_sha256`; a CPU test builds the trainer's tokenized dataset from 20 fixture records and finds 20 rows, each ending in the last completion token and `<\|endoftext\|>` | Core | finetuning defaults and verification log; TRL v1.17.1 `sft_config.py` |
| FR-10 | Base and tuned are scored as served files: the two Q4_K_M GGUFs, one at a time, through Herd's OpenAI-compatible endpoint on one GPU, by one runner calling `/v1/completions` with the file-level FIM string and identical settings (one request at a time; `cache_prompt: false`; temperature 0; fixed seed; `max_tokens` 272, the middle cap plus end-of-sequence and margin [choice]; stop strings for the seven Qwen stop tokens). Metrics: EM, ES, numeric-literal accuracy (NLA) and the verdict counts of §4.3, per domain and pooled, each with span and file counts and a paired bootstrap 95 % interval of tuned minus base clustered by file (2,000 resamples [choice]); ≥ 300 test spans per domain, ≥ 100 of them `has_numeric` | `eval_report.md` and `eval_report.json` fill every cell and name each served file's SHA-256; the runs carry one settings hash; a test asserts `max_tokens` exceeds the longest reference middle in tokens; a script re-derives the pooled figures from the per-span results | Full | finetuning §1, §4, §6 |
| FR-11 | `aia_evals.fim` (standard library, `tree-sitter`, `tree-sitter-python`, behind the `aia-evals[fim]` extra) extracts literals, assigns the span verdict and computes EM, ES and NLA as §4.3 defines, normalizing Python literal syntax to decimal text and comparing values only through `literal_equal` at `{rel: "0", abs: "0"}`. This SDD also writes `aia_evals.numeric.literal_equal` and `aia_evals.stats.paired_cluster_bootstrap` under SDD-09's signatures; all three merge before the stage-2 rehearsal | `1e3` equals `1000.0`; `0x10` equals `16`; `-9.81` differs from `9.81`; `span_verdict(…, "1000.0", "1e3", …)` is `PASS`; `9.80` against `9.81` with identical code is `NUMERIC_DRIFT`; a prediction that breaks the parse; a span with no literal; `σ = 9.81  # µm` before the span (byte offsets); verdict and NLA agree on 20 fixtures; SDD-09 FR-3's boundary tests pass for `literal_equal`; the bootstrap reproduces from its seed | Core | finetuning §4; SDD-09 FR-3, FR-4, FR-12, D-09.6 A |
| FR-12 | Regression check on HumanEval-Infilling single-line (1,033 tasks, MIT): EM and ES for both served files from the FR-10 runner; nothing is executed; the dataset enters through a `benchmark` entry (SDD-00 §5.4, CR-101) | The report shows both scores and the paired interval; the lower bound of tuned minus base EM is above −2 points [choice] | Full | finetuning §4; SDD-00 C-11 |
| FR-13 | Export: merge an adapter into the bf16 base on CPU in the `train` environment, with the tokenizer files copied unchanged from the base revision; convert with `convert_hf_to_gguf.py` in a separate `convert` environment built from the pinned tag's requirements file (C-4); quantize to Q4_K_M with the pinned build's `llama-quantize` (C-6). `export --base` converts the base alone; `export --run` merges and converts a run. Core proves both on the base and on the smoke adapter | Two GGUF files with SHA-256 sums; the smoke run's TrainingManifest `export` block holds its file's hash | Core | finetuning §6; llama.cpp `requirements/` |
| FR-14 | Herd serves an exported file through its OpenAI-compatible endpoint with no Herd code change, as a named model configuration: `fim-base` and `fim-smoke` in Core, `fim-tuned` and `fim-lora` in Full. Smoke: `POST /tokenize` maps the FIM strings to ids 151659 to 151661; `/v1/completions` returns a middle for a fixed prompt; 20 spans run twice give `gen_tokens_per_s` and the share of identical outputs | Smoke log with each item; `smoke.json` with `gen_tokens_per_s` and `repeat_identical` | Core | finetuning §6; SDD-00 §7.2; the separate Herd project |
| FR-15 | Every run, the smoke run included, writes a TrainingManifest (SDD-00 §5.17): an `ft_` id, base repository and revision, train-split sources only in `data[]`, `dataset_sha256`, `trainer.config_sha256` and seed, the adapter hash, and `export` (with `exports[]`, §9.4) once files are built | Each manifest validates against `aia_contracts`; its config hash equals the run's; the pipeline refuses a run whose `data[]` would name a source of its test split, and a base whose license is not on `config/model-licenses.yaml` | Core | SDD-00 §5.17, C-17 |
| FR-16 | The harness serves P4-06: a `DatasetAdapter` yields prompt-completion records, `{"prompt": str, "completion": str}` for FIM or the conversational form `{"prompt": [messages], "completion": [assistant message]}` for SFT, which TRL trains with completion-only loss and no chat-template patch; trainer, export and manifest code do not depend on the objective | A test feeds a 10-record conversational fixture through the adapter and the collator and asserts that only completion tokens carry loss | Core | finetuning §8; TRL SFT docs; G-2 |
| FR-17 | Training runs in GPU mode `train` and evaluation in mode `generate` (§4.3); each refuses to start when `scripts/preflight.py` fails for its mode (SDD-00 §7.1, per-mode checks, CR-105) | Starting training while a host engine process holds a GPU exits with the preflight message | Core | SDD-00 §5.21, §7.1, §7.4 |
| FR-18 | MinHash near-duplicate removal across splits (5-gram shingles, Jaccard ≥ 0.7) and middle-span perplexity in process at NF4 (§4.3) for base and adapter | `leakage.json` adds near-duplicate counts per split pair; the report gives both perplexities with the span count, labeled "adapter in process, not the served file" | Full | finetuning §2, §4 |
| FR-19 | One windowing function for every dataset: each sample is windowed to 2,048 tokens (head of the prefix and tail of the suffix trimmed; middle ≤ 256 tokens [choice]) and written as `prompt` = `<\|fim_prefix\|>` prefix `<\|fim_suffix\|>` suffix `<\|fim_middle\|>`, `completion` = middle + `<\|endoftext\|>`. The smoke dataset: random character spans from trimesh (SDD-05's `ms.backup`, MIT, `finetune` allowed) through FR-4's intake; never evaluated or published | A test tokenizes every record: ≤ 2,048 tokens and a non-empty completion; the smoke `dataset.json` names one source and `kind: smoke` | Core | finetuning §1, §2 |
| FR-20 | For the tuned model: a model card from a template (base and revision, adapter license, admitted SPDX ids and how they were established, source manifest, filters, split method, base-versus-tuned results with counts and intervals, the small-data statement, intended use, limits, the client note to use `/v1/completions` and not `/infill`, the [program operating constraints](../plan/PROGRAM.md#operating-constraints) exclusion statement); `fleet-entry.yaml` for `node1-tuned` (§4.4); and MS-6's 10 validation spans completed by the adapter in process and by the served file, compared (recorded, not gated) | The card has every listed heading; the entry validates against the `aia_contracts` ModelEndpoint schema (loading it is SDD-10's acceptance); the agreement count is in `smoke.json` | Full | finetuning §6, §7; SDD-00 §5.13 |
| FR-21 | A second run (D-12.8) with the same base, trainer and test spans, changing one thing: numeric-literal spans oversampled to about twice their natural share [choice], or a larger M&S pool from SDD-05; scored as FR-10 | The second TrainingManifest validates; the report compares base, first and second run on identical spans with paired intervals; the card names the served run and why | Full | finetuning §2; R-12.8 |
| FR-22 | Served variants: a Q8_0 build of the tuned model scored beside Q4_K_M; the adapter converted by `convert_lora_to_gguf.py` at the pinned tag and served with `--lora` over the base GGUF as configuration `fim-lora`, its file outside Herd's models directory (C-8) | The report adds a Q8_0 column; `fim-lora` agrees with the merged file on at least 8 of the 10 comparison spans [choice], with EM and ES on 100 test spans reported; every file's SHA-256 is in `exports[]` | Full | finetuning §6, option F |
| FR-23 | Governed FIM: once SDD-00 GAP-00.9 lands, `node1-tuned` is registered in the development `fleet.yaml` (task `completion`, capability `fim`); a reference client, `aia-finetune complete --via gateway`, sends the file-level FIM string to the facade's `/v1/completions` with a `service` key; the card's client section gives the stop tokens | One completion through the gateway yields `route.decided` with task `completion` and `model.called` naming `node1-tuned`; before GAP-00.9 the client exits with the gateway's `route.refused` (SDD-00 §5.20) | Full | SDD-00 §5.20, GAP-00.9; SDD-16 FR-24 |
| FR-24 | Buyer kit: a dataset card for the span dataset (sources, licenses, filters, sampling, splits, limits; no data); a firm-archive recipe (configuration profile for owner-licensed sources in SDD-05's family O, runbook, report template) dry-run on Chad's own family-O source. Processing a real firm archive waits for SDD-05 FR-28's private buyer root and explicit owner permission; the Full milestone delivers and tests the recipe without requiring that Extended capability; publication under D-12.5 once D-00.17 allows | `DATASET_CARD.md` and `RECIPE.md` have every listed heading; the dry run's report exists; the recipe refuses a copyleft fixture; a published repository carries the card and a THIRD_PARTY_NOTICES file with every upstream NOTICE text (corpora-ms §7) | Full | finetuning §7; SDD-05 D-05.1 (family O); planning notes |
| FR-25 | 14B: `Qwen/Qwen2.5-Coder-14B` (Apache-2.0, 14.7 B) at a pinned revision, its own probe, QLoRA at batch 1 and the window the probe allows (1,024 to 2,048 tokens), exported and scored as FR-10 against its own base | Both 14B files scored on FR-10's spans; the report sets the 7B and 14B gains side by side with intervals | Extended | finetuning §1, §3 |
| FR-26 | Repository-level FIM: samples in the `<\|repo_name\|>` and `<\|file_sep\|>` layout with cross-file context from the same repository, at 4,096 tokens if the probe allows; evaluation through llama.cpp's `/infill` with `input_extra`, which builds that layout for Qwen2.5-Coder (Appendix A) | File-level and repository-level runs compared on identical held-out spans that have cross-file context | Extended | finetuning §1, §2, §6 |
| FR-27 | SAFIM (Python subset; code MIT, data CC-BY-4.0) and HumanEval-Infilling pass@1, executed only through `run_sandboxed()` after P3-05, each through a `benchmark` entry with `uses_allowed: [excerpt]` | Pass@1 for both served files with intervals; every execution record names its image digest | Extended | finetuning §4; SDD-00 C-11 |
| FR-28 | More engines: the merged tuned model converted with `mlx_lm.convert -q` and served by an MLX server on an optional Apple-silicon node; the PEFT adapter served by vLLM with `--enable-lora` over the base on the training host (whether the bf16 base and a LoRA fit in one GPU's memory is `[unverified]`) | Per engine, agreement with the Q4_K_M file on 50 spans and EM and ES on the same spans | Extended | finetuning §6; gpu-env-vllm §3, §4 |
| FR-29 | More data: the D-12.8 option the Full run did not take; and a C# span sampler on `tree-sitter-c-sharp` (pinned by SDD-06), trained on permissive C# rows from SDD-05 and tested on a held-out C# repository, because the AEC and Unity tools HANDOFF §3 names are scripted in C# (Dynamo, DynamoRevit and the Revit API samples, corpora-aec §1c; Unity projects, corpora-ms §4) | Each run as FR-21; C# results reported apart from Python | Extended | corpora-aec §1b, §1c; corpora-ms §4; HANDOFF §3 |

### 3.2 Non-functional

| ID | Requirement | Acceptance criterion | Scope | Source |
| --- | --- | --- | --- | --- |
| NFR-1 | Offline at run time: `HF_HUB_OFFLINE=1` after the one-time downloads, `report_to="none"`, no tracking service; a `sys.addaudithook` counter in the training and evaluation processes records every `socket.connect` to a non-loopback address [choice; it sees Python sockets only] | Run logs show `egress_attempts: 0` for every training and evaluation run | Core | SDD-00 C-14 |
| NFR-2 | Reproducible data: rebuilding from the manifests and the sampler seed gives the same `dataset_sha256`, for the smoke and the pool datasets | Two builds, one hash | Core | SDD-00 §5.17 |
| NFR-3 | GPU work runs unattended within a night: the smoke run 2 h (Core); one epoch ≤ 10 h and the generation for both files ≤ 3 h [estimate], checked against FR-14's measured `gen_tokens_per_s` (Full) | Timestamps in the run logs | Core | finetuning §3 |
| NFR-4 | Hosted CI needs no GPU: tests that need a GPU, model weights or the network carry the `gpu` or `net` marker | CI green on a hosted runner | Core | SDD-00 C-20, C-21 |
| NFR-5 | Hours are tracked per milestone; a Core milestone 25 % over its estimate is raised at the weekly review | Hours table in `docs/gates/P3-02/` | Core | SDD-00 C-30, R-00.5 |
| NFR-6 | After MS-2 merges, nothing here changes the seven core packages; Full and Extended code lives in `finetune/` (D-12.9) | `aia-evals core-hash --against-tag freeze/core` (SDD-09 FR-10) passes on every merge of this SDD after the freeze tag | Core | SDD-00 D-00.21 |

### 3.3 Constraints

- **C-1 Platform.** Training, conversion, quantization and the evaluation runner run in a Linux or WSL2 environment on the training host; Herd serves the resulting files through its OpenAI-compatible endpoint. Data lives under `$AIA_DATA_DIR` on ext4, never under a mounted host path (SDD-00 §7.1).
- **C-2 Python.** 3.12 from uv. `finetune/` has its own `pyproject.toml` and `uv.lock` and is not a workspace member (SDD-00 §3.1, D-00.2 rule 1); the Mini Project 5 repository has its own lockfile.
- **C-3 GPU stack.** NVIDIA driver from the R580 branch or newer; `torch==2.14.0` from the `cu130` index, whose x86_64 wheels carry kernels for the target GPU architecture (gpu-env-vllm §1, verified); bitsandbytes 0.50.2, whose Linux wheels for CUDA 12.8 and 13.0 to 13.2 cover the same architecture (finetuning §3, verified). No flash-attn: no prebuilt wheel exists for torch 2.14 with CUDA 13 (gpu-env-vllm §6); attention uses PyTorch's built-in SDPA.
- **C-4 Libraries** (PyPI, 2026-11-05). `train` environment: transformers 5.22.1 and trl 1.17.1 (both require Python ≥ 3.11), peft 0.21.2, accelerate 1.15.0 (finetuning §3); datasketch 2.0.0, MIT, Python ≥ 3.9 (Full). `convert` environment: built from `requirements/requirements-convert_hf_to_gguf.txt` at the pinned llama.cpp tag, which on `master` today pins `torch==2.11.0` from the CPU index and, through `requirements-convert_legacy_llama.txt`, `transformers==4.57.6` (Appendix A; the pins at the tag `[unverified]`); conversion never runs in the `train` environment. Mini Project 5: its own lockfile; stack per the program requirement, versions recorded at MS-4. Extended: mlx-lm 0.32.2 on an optional Apple-silicon node (finetuning §3); vLLM at the platform's vLLM pin in its own environment, because vLLM 0.33.0 caps transformers below 5.21.0 (gpu-env-vllm §6).
- **C-5 Base model.** `Qwen/Qwen2.5-Coder-7B`, Apache-2.0, 7,615,616,512 parameters, untied output head, vocabulary 152,064. The FIM tokens are ids 151659 to 151664 with `special: false`, so decoding never strips them; in-process generation stops on token ids (finetuning §1, verified). Extended: `Qwen/Qwen2.5-Coder-14B`, Apache-2.0, 14.7 B parameters (finetuning §1).
- **C-6 llama.cpp.** Conversion and quantization use the pinned llama.cpp release tag (SDD-00 §7.1): `convert_hf_to_gguf.py` and, in Full, `convert_lora_to_gguf.py` from the source tree at that tag, and `llama-quantize` from that release's Linux x64 asset pinned by SHA-256 at MS-3, or else `llama-quantize` from another platform asset of the same release (which asset carries it is `[unverified]`, §9.3).
- **C-7 Licenses.** Training sources as SDD-00 C-18 and SDD-05's matrix admit them for fine-tuning (MIT, BSD, Apache-2.0, Zlib, CC0-1.0, and family O for owned code; never CC BY 4.0, copyleft or unlicensed code); the base model on the SDD-00 C-17 allow-list; the `finetune/` and `convert` environments under C-15's recorded exception for torch and the NVIDIA CUDA wheels (CR-106).
- **C-8 Herd's models directory.** Adapters, adapter GGUFs, bf16 intermediates and staging files stay outside the directory Herd loads models from, so that none of them is offered as a loadable model (finetuning risks). Only served Q4_K_M and Q8_0 files are copied in; `fim-lora` passes the adapter by absolute path.
- **C-9 Hours.** Honest estimates per tier (§5); the workbook's 24 h is a reference column. GPU time is not human time.

## 4. Design

### 4.1 Overview

Two independent builds. **Mini Project 5** is built in its own repository, per the program requirement; it shares no code with the platform. **The fine-tune** lives in the platform repository's `finetune/`. Core builds the harness that every objective shares (source intake through SDD-05's functions, one windowing function, a QLoRA trainer with checkpoints and resume, merge and GGUF export, the TrainingManifest, the dataset-adapter seam P4-06's SFT plugs into) and proves it on a smoke dataset from one pool repository: a probe, a two-hour unattended run, a merged GGUF and the base GGUF served by Herd. Core also lands in `aia-evals`, before the stage-2 freeze, the three numeric functions SDD-09 adopts. Full runs the FIM fine-tune itself: filters, deduplication and a Tree-sitter span sampler over SDD-05's M&S pool, one QLoRA run on one GPU, export, and an evaluation that scores base and tuned as Herd serves them, so G-4's claim is about the artifact a client calls; then a second run, deeper evaluation, served variants, governed completions and the buyer kit. Extended widens the model size, context format, benchmarks, engines and language. Everything after MS-2 lives in `finetune/`, outside the core hash (D-12.9).

```mermaid
flowchart LR
  man[SDD-05 manifests pool and primaries] --> gate[Intake permits and split check]
  gate --> smoke[Smoke dataset one repository]
  gate --> filt[Filters dedup secret scan Full]
  filt --> span[Span sampler Full]
  smoke --> win[Windowing]
  span --> win
  base[Qwen2.5-Coder-7B base] --> train[QLoRA trainer on one GPU]
  win --> train
  train --> ad[Adapter and TrainingManifest]
  ad --> exp[Merge convert quantize]
  base --> exp
  exp --> herd[Herd serving endpoint]
  herd --> ev[Served-file evaluation Full]
  ev --> rec[Report card fleet entry Full]
  rec --> gw[Gateway completion path Full]
```

### 4.2 Design decisions

#### D-12.1 Which tier holds the FIM fine-tune's result (E-17)

**Question.** P3-02 is the FIM fine-tune on engineering code, Must, 24 h. Mini Project 5 is a program requirement, which a FIM fine-tune cannot replace. P4-06 needs the harness, not FIM weights (finetuning, Contradicts 1). In v0.2 this decision split 24 h; under the tiering rule it asks which tier the FIM result belongs to.

| Option | Core | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- | --- |
| A. The FIM result in Full | MS-1 to MS-4: Mini Project 5, the harness proven by the smoke run and the export path, the numeric functions: 22.75 h | Core is 1.25 h below this workbook line, but that does not establish schedule slack. MS-5 to MS-7 (11 h) are this SDD's first Full work; their placement at every weekly-hours level requires the regenerated dependency-aware schedule, source-pool and serving prerequisites, and the core-freeze rule (§5) | The FIM result arrives when hours allow; the harness and a served base FIM model exist from P3-02 |
| B. The FIM result in Core | A plus MS-5 to MS-7: 33.75 h | Keeps the workbook's named FIM result and adds 11 h to default Core; it needs explicit capacity before the required cutoff if promoted, with no inherited R40 margin | A measured result before the domain projects |
| C. Waiver: FIM replaces Mini Project 5 | MS-1 to MS-3 and MS-5 to MS-7: 21.75 h | Departs from the program requirement; fails review if refused late | As B |

**Recommendation (PROPOSED): A.** Core retains the required Mini Project 5 fine-tune plus the reusable harness, numeric functions and export path (22.75 h), due by 2027-02-11; MS-2 is needed earlier for the real Gate 3 integration by 2027-01-12. The additional domain FIM experiment remains Full (11 h for MS-5 to MS-7) unless Chad promotes it. The workbook's named FIM deliverable is therefore broader than this Core-only lower bound; a schedule claiming the FIM result must include those Full rows explicitly. B remains the response to a program requirement, and C needs Chad's recorded decision (D-PLAN.54). Old R40 margins do not establish feasibility at 40 h/week.

The workbook's fallback dataset note does not reach this decision; "too thin" maps to R-12.8 and D-12.8.

#### D-12.2 Model variant (research-conflicts item 19)

**Question.** models-fleet-rental §2 serves `Qwen2.5-Coder-7B-Instruct` as the local FIM model; finetuning (bottom line) trains FIM on the base `Qwen2.5-Coder-7B` and keeps the Instruct variant for test generation. SDD-00 gives the choice to this SDD; SDD-16 C-4 serves the variant named here as `node1-tuned`.

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| Base 7B | FIM tokens native; 4-bit base about 6 GB, so a single GPU with at least 16 GB VRAM trains it at batch 1–2 (finetuning §3); llama.cpp detects its FIM tokens | Apache-2.0; single-GPU-sized |
| Instruct 7B | A published GGUF exists, but an adapter trained on one does not transfer to the other (finetuning §5), so a served Instruct baseline is not the model the adapter changes | Same license |
| Base 14B | A few points better as a base (HumanEval-FIM 87.7 against 86.2), about twice the time, batch 1 at the memory edge (finetuning §1, §3) | Better baseline; the buyer's node serves it easily |
| Seed-Coder-8B-Base (MIT) | Suffix-first format whose tokens llama.cpp's FIM detection does not list | Clean license, less tooling |

**Recommendation (PROPOSED): base 7B**, revision pinned in the training config; the 14B base is the Extended comparison (FR-25). The baseline is that base converted by FR-13's commands, so the served files differ only by the adapter; `Qwen2.5-Coder-7B-Instruct` is SDD-15's SFT base. Reason: G-4's comparison means something only against the exact weights the adapter modifies. Default: base 7B.

#### D-12.3 Training pool and test repositories

**Question.** One corpus per domain cannot give a repository-level split (finetuning, Contradicts 2). SDD-05 owns the pool (D-05.5, GAP-05.2); this decision fixes which repositories train and which test.

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| a. Train on SDD-05's M&S pool (D-05.5 B: trimesh, pint, build123d, Mesa, CadQuery, pymunk, PyDy); test on the three Gate 1 primaries | No pool work beyond GAP-05.2; about 1,000 training `.py` files, so a small-data run (R-12.8) | "Many repositories in, evaluated on code it never saw": in-domain on scikit-fem, out-of-domain on AEC and GIS |
| b. a plus AEC pool rows (ezdxf, COMPAS, specklepy, handcalcs, Pynite, section-properties; structuralcodes stays out because it implements Blueprints' formulas) | SDD-05 D-05.5 C, about +2 h [estimate] of rows; ezdxf alone has 1,078 `.py` files (corpora-aec §1a) | More data; the AEC result is no longer out-of-domain |
| c. Pools for all three domains | GIS permissive code is about 2.4 MB (corpora-gis Contradicts 6) | Broadest; its GIS share is thin |
| d. File-level split inside the Gate 1 corpora | No pool | Measures in-repository adaptation, not generalization, and leaks easily (finetuning §2) |

**Recommendation (PROPOSED): a.** It costs nothing beyond SDD-05's gap, keeps SDD-05 the single owner of the pool, and still answers for three domains. With today's proposed Gate 1 corpora the test repositories are scikit-fem (M&S, BSD-3-Clause), Blueprints (AEC, MIT) and gems-tools-pro with geopandas (GIS); the rule follows SDD-05's final choice, and narrows to one primary if the plan narrows to one vertical (SDD-05 D-05.6). The report states that AEC and GIS measure transfer from M&S code and that one test repository per domain (two for GIS) bounds every generalization claim. Option b is a D-12.8 choice and FR-29's material. Default: a.

#### D-12.4 Mini Project 5's repository and visibility

| Option | Solo developer | Program reviewer |
| --- | --- | --- |
| Own repository [choice] | One more repository | Self-contained repository |
| One `aia-mini-projects` repository, a folder per project | One repository for all mini projects, a folder per project | History and evaluation instructions are shared; one project is harder to review alone |
| A folder in the platform repository | No new repository | Puts coursework into the product repository |

**Recommendation (PROPOSED): own repository, private until the course review, then public** after its README is checked against SDD-00 C-26, unless MASTER_PLAN sets one convention for every mini project, which then wins. Reason: coursework is reviewed per project and stays outside the product's license and dependency rules (§4.6); private-first follows D-00.17's default. Default: the same.

#### D-12.5 What is published

| Option | Solo developer | On-prem buyer |
| --- | --- | --- |
| a. Card, TrainingManifest and metrics public; adapter and GGUF local until D-00.17 sets a license | Nothing to retract; the portfolio shows method and numbers | Shows provenance discipline |
| b. Also the adapter and merged GGUF on Hugging Face (FR-24) | A downloadable artifact; whether weights trained on code carry obligations is unsettled even for permissive data (finetuning §7; corpora-ms §7) | Usable by others |
| c. Nothing public | No exposure | No portfolio artifact |

**Recommendation (PROPOSED): a**, moving to b once Chad answers D-00.17. The span dataset and the text of eval cases are never published, because they redistribute code (finetuning §7); the repository commits pointers (source, commit, path, byte range) and the sampler seed, from which cases rebuild. Reason: a license can be relaxed later, not taken back (SDD-00 D-00.17 default). Default: a.

#### D-12.6 and D-12.7 — withdrawn in v0.3

D-12.6 (a license exception for `finetune/` and `convert`) is now SDD-00 C-15's recorded exception for torch's compound license and the NVIDIA CUDA wheels in non-default local environments (CR-106); Chad approves it with C-15. D-12.7 (who pays for the gateway's completion path) is now SDD-00 GAP-00.9 (Full, SDD-10, 6 h with the facade), needed by P5-03 start (R40: 2027-01-30) if the capstone shows FIM, which SDD-16 FR-24 plans in Full. This SDD's part is FR-23.

#### D-12.8 What the Full tier's second run changes

**Question.** One run on about 4,000–8,000 samples may show no gain (R-12.3, R-12.8). Which single change does the second run test, so its effect can be attributed?

| Option | Solo developer: 40 h/week | On-prem buyer |
| --- | --- | --- |
| a. Numeric-literal spans oversampled to about twice their natural share [choice] | 2.5 h, no new data; the ratio is untested (no published work oversamples numeric spans: finetuning §2) | Targets "the wrong number" directly |
| b. A larger M&S pool: sfepy (BSD-3-Clause), pyvista (MIT) and pyNastran (BSD-3-Clause) rows from SDD-05 (corpora-ms §2, §3) | 2.5 h here plus about 2 h of rows in SDD-05 [estimate] | Tests whether data size is the limit, the question a firm asks before it sends its archive |
| c. AEC rows (D-12.3 b) | As b; the AEC result becomes in-domain | More domains in one adapter |
| d. A learning-rate or rank ablation | 2.5 h; one point of a search with no named goal (§2.2) | Little |

**Recommendation (PROPOSED): let MS-7 decide.** If the pooled ES interval's lower bound is above zero, run a, because the numeric question is the specialization's; otherwise run b, because R-12.8 names small data as the likely cause. The other of a and b is Extended (FR-29). Default: this rule.

#### D-12.9 Where Full and Extended code lives

| Option | Effect |
| --- | --- |
| A. Everything after MS-2 in `finetune/`, outside `core_tree_sha256`; MS-2 merges all of this SDD's `aia-evals` code before the stage-2 rehearsal | Full and Extended can land during Phase 4 without re-running gate suites (D-00.21); perplexity and benchmark scoring stay out of the gate path |
| B. Perplexity, benchmark scoring and served-variant checks in `aia-evals` | One evaluation package, but any change during the freeze forces re-runs (GAP-00.24) or waits for the last Gate 4 run |

**Recommendation (PROPOSED): A**, mirroring SDD-09 D-09.15. Default: A.

### 4.3 Data model and definitions owned here

Shared shapes are SDD-00's: CorpusManifest (§5.4), EvalCase, EvalResult, EvalManifest and the verdict classes (§5.16), TrainingManifest (§5.17), ModelEndpoint (§5.13), GpuMode (§5.21). This SDD owns only the records below.

**FIM sample** (JSONL, `$AIA_DATA_DIR/finetune/datasets/<dataset_id>/{train,val,test}.jsonl`; a smoke dataset writes `smoke.jsonl`): `sample_id` (`fs_` plus 16 hex characters of the SHA-256 of source, path and byte range), `split`, `domain` (`gis`, `aec`, `ms`), `source` (`{corpus_id, source_id, commit, rel_path}`), `span` (`{kind, start_byte, end_byte}`; `kind` is `statement`, `block`, `function_body`, `call_args`, `expression` or `random`), `has_numeric` (bool), `prompt`, `completion`.

**Dataset manifest** (`dataset.json` beside the splits): `dataset_id`; `kind` (`smoke` or `fim`); `sampler` (`{version, seed, config_sha256, grammar_version, k_per_file, source_cap, numeric_oversample}`); `sources[]` (`{corpus_id, source_id, commit, spdx, split, files_in, files_kept, dropped: {reason: count}, samples, samples_per_file: {n: files}}`); `leakage` (`{test_samples_checked, exact_file_hits, context_hash_hits, near_dup_pairs}`, the last from FR-18); `dataset_sha256` (SHA-256 of `train.jsonl` then `val.jsonl`, or of `smoke.jsonl`); `test_sha256` (of `test.jsonl`, copied into the eval report). The TrainingManifest's `data[]` lists the train-split sources only, so no test source appears there (SDD-00 §5.17); the validation source is named in `dataset.json`.

**Evaluation records.** One EvalCase per test span: `case_id` = `sample_id`; `cluster` = the span's file; suites `ms.fim.test`, `aec.fim.test`, `gis.fim.test` (and `general.fim.humaneval` for FR-12); `scorer: fim`; `tolerance: {rel: "0", abs: "0"}`; `must_pass: false`, because no FIM case gates anything; `corpus_ref` = the test source at its pinned commit. Committed cases are pointers (SDD-00 §5.16, CR-104): `input: {rel_path, start_byte, end_byte, window: {prefix_start_byte, suffix_end_byte}}` and `target: {sha256}`; the local rebuild adds `input.prompt` and `target.text`, and `cases_sha256` is computed over the rebuilt JSONL. EvalResult `metrics` carry `exact_match`, `edit_similarity`, `nla` and the literal lists as text (SDD-00 §5.1). Each run writes an EvalManifest with `system.profile: offline` and `model.backend: direct_engine` (CR-98), `audit` omitted; a gate refuses it, which is intended.

**Metric definitions** (in `aia_evals.fim`, FR-11):

- *Exact match (EM):* the predicted middle equals the reference after trailing whitespace is removed.
- *Edit similarity (ES):* 1 − Levenshtein distance / the longer length, over characters; 1 when both are empty.
- *Numeric literals of a middle:* re-parse prefix + middle + suffix (UTF-8 bytes) with `tree-sitter-python`; take the `integer` and `float` nodes whose byte range lies inside the middle, folding a leading unary minus into the literal. Normalization to decimal text: remove `_`; `0x`, `0o` and `0b` through `int(text, 0)`; imaginary literals stay as normalized text and compare as text. A prediction that breaks the parse is still scanned; error nodes do not stop extraction.
- *Value equality:* two normalized literals are equal when `literal_equal(a, b, {rel: "0", abs: "0"})` holds (SDD-09 FR-3). An integer and a float of equal value count as equal [choice]; EM still records the textual difference.
- *Numeric spans:* test spans whose reference middle holds at least one literal.
- *NLA:* over numeric spans, the share whose predicted literals equal the reference's in number, order and value.
- *Placeholder-equal:* the two middles are identical once every literal token is replaced by one placeholder.
- *Span verdict* (SDD-00 §5.16 classes): `PASS` when EM holds, or when the middles are placeholder-equal and every literal pair is equal in value; `NUMERIC_DRIFT` when they are placeholder-equal and at least one literal pair differs in value (the code is right and a number is wrong); `FAIL` otherwise. For placeholder-equal spans, `NUMERIC_DRIFT` holds exactly when NLA is 0.
- *Paired interval:* tuned minus base per span, resampled by file (the cluster) with replacement, 2,000 resamples [choice], 2.5th and 97.5th percentiles, through `paired_cluster_bootstrap` with rows `{cluster, a, b}` as decimal text.
- *Middle-span perplexity* (Full, FR-18): exp of the mean token negative log-likelihood of the reference completion, `<|endoftext|>` included, under teacher forcing in process at NF4; it describes the adapter, not the quantized file.

**Exports** (SDD-00 §5.17; reconciliation in Appendix E): `exports[]` entries `{kind, quantization, sha256}` with `kind` one of `merged_gguf`, `lora_gguf`, `mlx`; for an MLX directory, `sha256` is taken over its sorted per-file hashes [choice]. `export` stays the single file a ModelEndpoint serves.

**GPU modes** (SDD-00 §5.21 lets this SDD refine `train` and `generate`):

| Mode | Training/serving GPU | Other local compute | `endpoints_active` |
| --- | --- | --- | --- |
| `train` | `wsl2`: QLoRA (7B; FR-25's 14B at batch 1), then in-process validation completions | `wsl2`: program-required training or perplexity at NF4 where capacity allows (SDD-00 §7.4) | none; chat pauses or routes to an optional second inference node |
| `generate` | `host_engine`: one of `fim-base`, `fim-smoke`, `fim-tuned`, `fim-lora` served by Herd under the evaluation settings; afterwards the chosen file as `node1-tuned` | `wsl2`: the evaluation runner (HTTP, CPU) and perplexity at NF4 | `node1-tuned` once registered |

The preflight reads free memory from `nvidia-smi` before a mode starts (SDD-00 §7.1). A `train` night is never scheduled while a Phase 4 gate suite needs the GPU in mode `eval` (§5).

### 4.4 Interfaces

**Consumes.** SDD-00 §5.4 CorpusManifest entries (`role` `finetune_pool`, `backup`, `primary`; `benchmark` for FR-12 and FR-27), fetched by `aia-corpora fetch` into `$AIA_DATA_DIR/corpora/<corpus_id>/<source_id>/`; `aia_corpora.load(manifest_dir, corpus_id)`, `aia_contracts.corpus.files(entry, data_dir)` and `permits(entry, use)` (SDD-05 §4.4), the only include, exclude and use checks; §5.16 EvalCase, EvalResult, EvalManifest and verdicts; §5.17 TrainingManifest; §5.13 ModelEndpoint; §5.20 `ModelClient.complete` behind the facade's `POST /v1/completions` (GAP-00.9, Full); §5.21 GpuMode and `scripts/preflight.py`; §5.1 conventions (`ft_` ids, evidence numbers as text). SDD-09's signatures for `literal_equal` and `paired_cluster_bootstrap` (SDD-09 §4.4). From SDD-06, the pinned `tree-sitter` and `tree-sitter-python` wheels (D-00.2 rule 6), not the chunker's parse, which is private to its handler. From the separate Herd project, an OpenAI-compatible endpoint that serves a GGUF file, and the key that endpoint requires; the runner reads it into `AIA_NODE1_ENGINE_KEY`. Extended: a vLLM serving path.

**Produces.**

| Interface | Signature or form | Tier | Consumer |
| --- | --- | --- | --- |
| CLI `aia-finetune probe` | `--config <yaml>`; writes `probe.json` | Core | This SDD; SDD-15 |
| CLI `aia-finetune data build` | `--objective smoke\|fim --config <yaml>`; writes the splits, `dataset.json`, `leakage.json`, `pointers.jsonl`; exits non-zero naming any refused source. SDD-15 adds `sft_pairs` and `data mine-pairs` | Core (`smoke`), Full (`fim`) | This SDD; SDD-15 |
| CLI `aia-finetune train` | `--config <yaml> [--resume]`; writes the adapter, checkpoints and the `ft_` TrainingManifest | Core | SDD-15 |
| CLI `aia-finetune export` | `--base \| --run <train_run_id>`, `--quant Q4_K_M\|Q8_0`, `[--lora]`; writes the files and their SHA-256 and fills `export` and `exports[]` | Core; `Q8_0` and `--lora` Full | SDD-15, SDD-16 |
| CLI `aia-finetune eval`, `aia-finetune report` | `eval --gguf-sha256 <hash> --suite <suite id> --endpoint <url> --key-file <path>` writes EvalResult JSONL, the `offline` EvalManifest and the settings hash; `report --base <dir> --tuned <dir> [--more <dir>]...` writes `eval_report.{json,md}` | Full | This SDD; SDD-09 |
| CLI `aia-finetune complete` | `--via gateway --key-env <VAR> --prefix-file <path> --suffix-file <path>`; prints the middle | Full | SDD-16 |
| Python `aia_finetune.data.DatasetAdapter` | `Protocol` with `records(self, split: str) -> Iterator[dict]`; each dict is `{"prompt": str, "completion": str}` or `{"prompt": list[Message], "completion": list[Message]}` | Core | SDD-15 |
| Python `aia_evals.fim` | `literals(source: bytes, start_byte: int, end_byte: int) -> list[str]`; `span_verdict(prefix: str, pred: str, ref: str, suffix: str) -> Literal["PASS", "NUMERIC_DRIFT", "FAIL"]`; `nla(prefix: str, pred: str, ref: str, suffix: str) -> int \| None`; `edit_similarity(a: str, b: str) -> str`. String arguments are encoded to UTF-8 internally; offsets are byte offsets | Core | SDD-09 (owns the package) |
| Python `aia_evals.numeric.literal_equal`, `aia_evals.stats.paired_cluster_bootstrap` | `literal_equal(a: str, b: str, tolerance: Tolerance) -> bool`; `paired_cluster_bootstrap(rows, resamples, seed) -> {diff, lo, hi}` with rows `{cluster, a, b}`, decimal text throughout (SDD-09 §4.4) | Core | SDD-09 |
| Files | `MODEL_CARD.md` and `fleet-entry.yaml`, a ModelEndpoint for `node1-tuned` (example below); `DATASET_CARD.md`; `RECIPE.md` | Full | SDD-10, SDD-16, a firm's IT |

Example entry (values illustrative): `{"endpoint_id":"node1-tuned","node":"node1","base_url":"http://127.0.0.1:<port>/v1","via":"mirrored","engine":"llama.cpp","engine_build":"<pinned tag>","location":"local","max_label":"restricted","managed_by":"herd","auth":{"kind":"bearer","secret_ref":"env:AIA_NODE1_ENGINE_KEY"},"models":[{"model_id":"qwen2.5-coder-7b-fim-eng-q4_k_m","base_model":"Qwen/Qwen2.5-Coder-7B","adapter_sha256":"sha256:91c4…","license":"Apache-2.0","tasks":["completion"],"capabilities":["fim"],"context_length":4096,"quantization":"Q4_K_M","file_sha256":"sha256:7e02…","readiness":{"path":"/health","expect":"http_2xx"}}],"max_concurrency":2,"priority":10}`

### 4.5 Failure handling

| Failure | Detected by | Response |
| --- | --- | --- |
| torch or bitsandbytes lacks a kernel for the target GPU architecture | The probe's load step | Stop; record `torch.cuda.get_arch_list()` and the bitsandbytes build; no CPU fallback for training (§9.3) |
| Out of memory | The probe | Batch 1; then re-window to 1,536 tokens and set `max_length` to match; then middle ≤ 192 tokens; record each step. `max_length` never drops below the window. FR-25's 14B: batch 1, then 1,024 tokens, else FR-25 is reported as not run |
| The pool yields fewer samples than a 10 h epoch allows | `dataset.json` | Train one epoch on what the pool yields; the report names it a small-data run (R-12.8) |
| A source fails `permits()`, or a test source appears in train or validation | The data builder | Exit non-zero naming the source; fix SDD-05's manifest or drop the source; never an override in code |
| Records exceed the window or lose their completion | Length assertions; the trainer-tokenization test (FR-9) | Fix the windowing; never rely on TRL's truncation, which cuts the completion and drops samples without an error (finetuning §2) |
| An unattended run is interrupted (sleep, an update restart, an environment shutdown) | No epoch end in `trainer_state.json` | `aia-finetune train --resume` from the last checkpoint; a resume is not a second run; record the interruption. MS-3's two-hour run is where this shows first |
| Loss diverges or goes NaN | Trainer logs and validation loss | Restart once at learning rate 1e-4 (about 1.5 h, recorded against the milestone); a second failure is reported, the FIM result is recorded as not obtained, and the base file stays the served FIM model |
| Pinned-memory errors in data loading (seen under WSL2) | Stack trace | `dataloader_pin_memory=False` (gpu-env-vllm §1); whether it is needed is `[unverified]` |
| Conversion fails | The `convert` log | Confirm the tokenizer files are the base revision's; rebuild `convert` exactly from the pinned tag's requirements; never convert in the `train` environment |
| `llama-quantize` is missing from the pinned Linux asset | MS-3 | `llama-quantize` from another platform asset of the same release, against a staging folder outside Herd's model store |
| The served model tokenizes the FIM strings as text | `/tokenize` in the FR-14 smoke | The runner sends token ids from the training tokenizer instead of the string; verify `/v1/completions` accepts them (§9.3) |
| Served outputs differ between two identical runs | FR-14's repeat of 20 spans | Record `repeat_identical` and report it beside the intervals; base and tuned run under the same preset, so the comparison stays paired |
| A merge or quantization defect is suspected | FR-20's comparison disagrees on more than 5 of 10 spans [choice] | Re-merge and re-convert before the overnight evaluation; if it persists, evaluate anyway and report it |
| `convert_lora_to_gguf.py` rejects the adapter | FR-22 | It exits on any tensor that is not a LoRA pair (finetuning §6); the trainer adds no tokens and no `modules_to_save`, so a rejection is a defect to fix; meanwhile serve merged files only |
| The tuned model is not better | The lower bound of the pooled ES interval is at or below zero | Report the null result; serve the base GGUF as `node1-tuned` and say so in the card; the harness stands for P4-06; D-12.8 picks option b |
| MS-2 is not merged before the stage-2 rehearsal | SDD-09's MS-1 start (R40: 2026-12-23) | SDD-09 writes `literal_equal` and the bootstrap under the same signatures; `aia_evals.fim` lands after the last Gate 4 confirmation run (D-00.21), and Full's evaluation waits for it |
| The gateway has no completion path yet | FR-23's client | `ModelClient.complete` answers `route.refused` until GAP-00.9 lands (SDD-00 §5.20); `node1-tuned` is used offline only and labeled ungoverned (SDD-00 C-29) |
| A client calls `/infill` | – | On Qwen2.5-Coder, llama.cpp builds the repository-level pattern because the model has `FIM_REPO` and `FIM_FILE_SEP` tokens (Appendix A), a format trained only by FR-26; until then the card tells clients to use `/v1/completions` with the file-level string |
| An adapter `.gguf` appears in Herd's model list | Herd's list | C-8 prevents it; delete the file from the models directory |
| A benchmark execution fails inside the sandbox | FR-27 | Report it as not executed; never run generated code outside `run_sandboxed()` (SDD-00 C-11) |
| Mini Project 5 misses a threshold | Its post-training report | Iterate within the program requirement's rules and log each iteration |

### 4.6 Governance and security

- **On-prem.** Training and evaluation run on the training host; Extended's MLX run is on an optional Apple-silicon node and its vLLM run on the training host, so nothing trains or evaluates off the box (§2.2). Weights are fetched once at a pinned revision and wheels from the lockfiles; after that `HF_HUB_OFFLINE=1`, no telemetry and no tracking service, with NFR-1's egress counter (SDD-00 C-14).
- **Model access.** Training, the probe, perplexity and the in-process spot checks load weights in process; the offline evaluation calls the local engine on loopback with the engine key before `node1-tuned` is registered. SDD-00 C-1 names both exemptions (CR-102). Nothing a person uses goes around the gateway: governed FIM is FR-23, after GAP-00.9.
- **Audit and approval.** P3-02's jobs are offline, not governed runs, and write nothing a person must approve. Their record is the TrainingManifest, the dataset manifest, the eval report and the smoke log in `docs/gates/P3-02/`. Once registered, each governed call to `node1-tuned` is routed and audited like any model call (SDD-00 §3.5) as a `local` endpoint.
- **Licensing.** Base models Apache-2.0 (SDD-00 C-17); training sources permissive or owned only, through `permits()` (SDD-00 C-18; SDD-05); the `finetune/` and `convert` environments under C-15's recorded exception (CR-106), never redistributed; a published adapter ships the upstream notices, NOTICE files of Apache-2.0 sources included (Mesa and build123d ship one; corpora-ms §7); the cards state the data policy and the exclusion check against a private exclusion list kept outside the repository. Files with secrets are dropped before training (FR-6). The firm-archive recipe (FR-24) admits a family-O source only with the owner's written consent recorded in its license evidence and the exclusion check passed (SDD-05 D-05.1).
- **Mini Project 5** is coursework. SDD-00's product rules (license allow-list, no hosted services at run time) govern the product repositories, not it [PROPOSED reading]; its README reproduces nothing from the cohort-only specification beyond what the deliverable needs (SDD-00 C-26).

### 4.7 Technology choices

| Dependency | Version floor (verified) | License | Why this one |
| --- | --- | --- | --- |
| torch | 2.14.0, `cu130` wheel (gpu-env-vllm §1) | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT (PyPI); CUDA wheels under NVIDIA terms `[unverified]` (C-15 exception) | Kernels for the target GPU architecture; the version vLLM 0.33.0 pins, so one CUDA line on the machine |
| transformers, accelerate | 5.22.1, 1.15.0 (finetuning §3) | Apache-2.0 `[unverified here]` | TRL's base; the output head stays unquantized (finetuning verification log) |
| trl, peft | 1.17.1, 0.21.2 (finetuning §3) | Apache-2.0 (finetuning §3) | Prompt-completion formats with completion-only loss; QLoRA and merge with the fewest layers |
| bitsandbytes | 0.50.2 (finetuning §3) | `[unverified]` | NF4 with Linux wheels for the target GPU architecture |
| `convert` environment | The pinned tag's `requirements-convert_hf_to_gguf.txt` (torch 2.11.0 CPU, transformers 4.57.6 on `master`) | As listed there; checked under C-15 | The converter's own tested pins |
| tree-sitter, tree-sitter-python; tree-sitter-c-sharp (Extended) | The wheels SDD-06 pins | As SDD-06 records | The grammar the chunker uses; spans and literals |
| gitleaks | Current release, run as a tool | MIT (finetuning §2) | Secret scan; not imported |
| llama.cpp | The pinned release tag (SDD-00 §7.1) | MIT (gpu-env-vllm §5) | Conversion (`convert_hf_to_gguf.py`, `convert_lora_to_gguf.py`), quantization and serving under Herd |
| The FR-1 libraries (Mini Project 5) | Recorded at MS-4 | Recorded at MS-4 `[unverified]` | Program requirement |
| datasketch (Full) | 2.0.0 (PyPI) | MIT (PyPI) | MinHash LSH for FR-18 |
| mlx-lm (Extended) | 0.32.2 (finetuning §3) | `[unverified]` | `mlx_lm.convert` for FR-28; an MLX server serves its output directory |
| vLLM (Extended) | The platform's vLLM pin (0.33.0 today; gpu-env-vllm §2) | Apache-2.0 (gpu-env-vllm §2) | Multi-LoRA serving over one base for FR-28 |

Not chosen: Unsloth (pins trl ≤ 1.15.0 and transformers ≤ 5.17.0, and its guide for the newest GPU architecture asks for an xformers source build: gpu-env-vllm §6); Axolotl and LLaMA-Factory (more layers for one run); Trackio and MLflow, and two-GPU DDP (no named goal, §2.2); flash-attn (no wheel, C-3).

### 4.8 Repository shape

- The platform repository's `finetune/`: own `pyproject.toml` and `uv.lock`; package `aia_finetune` with `data/` (intake and split check, windowing, smoke spans, filters, deduplication, sampler, dataset adapters), `train/`, `evaluate/` (endpoint runner, perplexity, report, the gateway client), `export/`; `configs/fim-qwen2.5-coder-7b.yaml` (base repository and revision, hyperparameters, sampler seed and caps, split rules, eval preset) and one config per Full or Extended run; `templates/` (`MODEL_CARD.md`, `DATASET_CARD.md`, the recipe's report); `recipes/firm-archive/` (Full); `scripts/make_convert_env.sh` (builds `$AIA_DATA_DIR/venvs/convert` from the llama.cpp tree at the pinned tag); `tests/` with CPU tests and `gpu`-marked tests. It depends on `aia-contracts`, `aia-corpora` and `aia-evals[fim]` by path; SDD-15 adds `aia-sandbox`.
- The platform repository's `packages/aia-evals/src/aia_evals/`: `fim.py`, and the `literal_equal` and bootstrap functions in `numeric.py` and `stats.py`, written in MS-2; SDD-09 owns the package. No module after MS-2 goes into a core package (NFR-6).
- Nothing under `$AIA_DATA_DIR` is committed. Evidence goes to `docs/gates/P3-02/`; cards and pointer files go to `finetune/cards/<train_run_id>/`.
- Base, tuned and variant files come from the same commands at the same llama.cpp tag. Only served Q4_K_M and Q8_0 files are copied into Herd's model store; bf16 intermediates and adapter GGUFs stay under `$AIA_DATA_DIR`.
- The Mini Project 5 repository: the deliverables the program requirement lists; not a platform member.

## 5. Work breakdown

Hours are honest estimates [estimate]; task hours inside each row sum to the row's total. GPU runs are unattended and cost no human hours. Core alone meets the program requirement (Mini Project 5) and what Gate 4 needs from this SDD (the harness for P4-06's SFT; the numeric functions SDD-09's scorers adopt). Rows follow D-12.1 A; under B, MS-5 to MS-7 are Core.

| MS | Tier | Outcome | Main tasks | Planned h | Completion criterion | Demoable result |
| --- | --- | --- | --- | --- | --- | --- |
| MS-1 | Core | Harness and probe | `finetune/` package, config schema, CLI 0.75; `DatasetAdapter` with both record forms and the masking test 0.5; TrainingManifest model with `exports[]` and its tests 0.5; intake through `load`, `files()`, `permits()` with the split check and refusal tests 0.5; FR-19's windowing and the smoke dataset 0.75; trainer: QLoRA config, explicit learning rate, `max_length` equal to the window, checkpoints, resume, manifest writer, egress counter 1.0; base download, FIM prompt and stop check on 5 spans 0.5; probe with its arithmetic, 20-step resume test 0.75 | 5.25 | `uv run aia-finetune probe --config configs/fim-qwen2.5-coder-7b.yaml` writes `probe.json`; `pytest -m "not gpu and not net"` is green; the resume test passes; the smoke TrainingManifest validates | The base model fills a hand-made engineering span |
| MS-2 | Core | Numeric functions in `aia-evals`, before the freeze | `literal_equal` with SDD-09 FR-3's boundary tests 0.5; `aia_evals.fim` with the FR-11 tests 1.5; `paired_cluster_bootstrap` with its seed test 0.75 | 2.75 | The tests pass in hosted CI; merged before the P3-05 rehearsal (R40: 2026-12-23) | `span_verdict` returns `NUMERIC_DRIFT` for `9.80` against `9.81` |
| MS-3 | Core | Export path and the served base | Preflight for mode `train`, host power and update settings checked, the two-hour smoke run with 30-minute checkpoints 0.25; merge on CPU with the base tokenizer files 0.5; `convert` environment from the pinned tag 0.5; convert and quantize the base and the smoke merge to Q4_K_M, SHA-256 0.5; model configurations `fim-base` and `fim-smoke` on one GPU, mode `generate`, the FR-14 smoke 1.0 | 2.75 | `export --base` and `export --run` exit 0; two GGUF files with sums; the smoke log shows ids 151659 to 151661 and a non-empty middle; `smoke.json` holds `gen_tokens_per_s`; the two-hour run's log shows its checkpoints | Herd serving the base FIM model on the training host |
| MS-4 | Core | Mini Project 5 as specified | Implementation per the program requirement 9.5; tests 0.5; README, clean-clone check and submission 2 | 12 | Per the program requirement; a fresh clone runs | Per the program requirement |
| MS-5 | Full | FIM dataset | Pool and test source configuration 0.25; StarCoder2 filters and gitleaks 1.0; exact deduplication across splits and the context hash 0.75; syntax-aware sampler with the numeric tag and caps 2.0; length assertions and the trainer-tokenization test on the real records 0.5; repository split, dataset manifest, pointer file, two-build hash check 0.75 | 5.25 | `aia-finetune data build --objective fim` exits 0; `leakage.json` shows 0 hits; two builds give one `dataset_sha256` | Sample counts per source, per file and per span kind |
| MS-6 | Full | Trained adapter and tuned file | Preflight, host power and update settings, launch at the end of a working day 0.5; first 30 minutes watched 0.5; next morning, loss and validation-loss curves and 10 validation completions in process 0.5; TrainingManifest finalized 0.25; tuned merge, conversion and quantization 0.5 | 2.25 | The adapter and its `ft_` manifest validate; `trainer_state.json` shows one epoch; the tuned file's SHA-256 is in `export` | Loss curve and adapter hash |
| MS-7 | Full | Served-file evaluation and record | Endpoint runner with the eval preset, settings hash, `max_tokens` check, EvalCase and EvalResult output, the `offline` EvalManifest 1.25; FR-20's 10-span comparison 0.25; report per domain and pooled with intervals, re-derivation script 0.75; overnight runs of both files, spot review 0.5; model card and fleet entry 0.75 | 3.5 | `eval_report.md` fills every cell with span and file counts and intervals; `MODEL_CARD.md` has every FR-20 heading; `fleet-entry.yaml` validates | EM, ES, NLA and verdict counts by domain, base against tuned |
| MS-8 | Full | Evaluation depth | MinHash across splits 1.0; middle-span perplexity at NF4 1.0; HumanEval-Infilling single-line with its `benchmark` entry 1.25; the Q8_0 build scored beside Q4_K_M 0.75 | 4.0 | `leakage.json` has near-duplicate counts; the report adds perplexity, HumanEval-Infilling EM and ES with intervals, and a Q8_0 column | "Tuning did not break general completion", with numbers |
| MS-9 | Full | Second run (D-12.8) | Configuration of the chosen change 0.25; launch and watch 0.75; export 0.5; evaluation 0.5; report and card update 0.5 | 2.5 | A second TrainingManifest; the report compares base, first and second run on identical spans | Whether oversampling or more data moved NLA |
| MS-10 | Full | Served variants and governed FIM | `--lora`: conversion at the pinned tag, preset `fim-lora`, agreement and 100-span scores 1.5; governed FIM after GAP-00.9: the fleet entry and a `completion` route rule into SDD-10's development files, the `complete` client, audit check, the card's client section 1.5 | 3.0 | `fim-lora` smoke log; an audit timeline with `route.decided` (task `completion`) and `model.called` for `node1-tuned` | A FIM completion through the gateway with its audit record |
| MS-11 | Full | Buyer kit and publication | `DATASET_CARD.md` 0.75; firm-archive recipe: profile, runbook, report template, copyleft refusal test, dry run on a family-O source 3.0; publication under D-12.5 once D-00.17 allows 1.0 | 4.75 | Both documents have every FR-24 heading; the dry run's report exists; the refusal test passes; the published repository (if any) carries the card and notices | "Fine-tuning on your archive", walked through for a firm |
| MS-12 | Extended | Larger base and longer context | 14B probe, run, export and scoring 3.5; repository-level samples, a 4,096-token run, `/infill` scoring 6.0 | 9.5 | FR-25 and FR-26 rows in the report with intervals | The 7B and 14B gains side by side |
| MS-13 | Extended | Public benchmarks, executed | SAFIM Python subset through `run_sandboxed()` 4.0; HumanEval-Infilling pass@1 1.5 | 5.5 | Pass@1 for both files with image digests | Executed scores comparable to published ones |
| MS-14 | Extended | More engines | MLX conversion, served on an optional Apple-silicon node, 50-span agreement 2.0; vLLM multi-LoRA over the base, 50-span agreement 2.0 | 4.0 | FR-28's agreement table | One tuned model on three engines |
| MS-15 | Extended | More data | The D-12.8 option not taken 2.5; C# sampler, C# rows with SDD-05 and SDD-06, run and scoring 6.0 | 8.5 | FR-29's rows in the report | Completions in C# automation code |

**Totals:** workbook 24 h · Core 22.75 h · Full 25.25 h · Extended 27.5 h

**Basis.** The finetuning brief priced its FIM scope at 22 h, sized to fit 24 h "only with the cuts listed in Finding 9". The same scope here (MS-1, MS-3, MS-5 to MS-9 and MS-2's `aia_evals.fim`) is about 27 h [analysis], because nothing is compressed and the harness seam, the source intake, the smoke run and the base export are priced as their own tasks. Mini Project 5 moves from v0.2's 10 h (the workbook's mini-project budget) to 12 h, per the program requirement. Under D-12.1 B, Core is 33.75 h and Full 14.25 h; under C, Core is 21.75 h and Mini Project 5 is not built.

**If time runs short.** Defer Extended first, then Full; Core is never deferred.

1. Extended, in this order, with what each loses: MS-15's C# work (Python only; the .NET code the AEC and Unity adapters meet stays unmeasured); MS-13 (no executed or public-benchmark comparison; FR-12's static check stands); MS-14 (the tuned model on llama.cpp only); MS-12's repository-level format (file-level only; `/infill` stays unsupported) and its 14B run (one model size); MS-15's second D-12.8 option.
2. Full, first what the planned Phase 5 demo does not require: MS-11's publication (nothing public beyond metrics), recipe (the harness README is the only guide for a firm) and dataset card; MS-9 (one run); MS-8 (the report says near-duplicates were not removed and no regression check ran; no perplexity or Q8_0 column); MS-10's `--lora` (merged files only); MS-10's governed FIM (FIM offline only, labeled ungoverned: SDD-00 C-29); last, MS-5 to MS-7, the FIM result itself (SDD-16's FIM segment then shows the base file, labeled untuned).
3. Core: Mini Project 5 and MS-1 to MS-3 have no substitute; if MS-2 misses the stage-2 rehearsal, §4.5's row applies.

**Sequencing notes.**

- Historical R40 placed P3-02 on 2026-12-16 to 12-20 at 26 h. The current Phase 3 is 2026-12-16 to 2027-01-12. This SDD keeps its 22.75 h Core estimate; its functions must reach SDD-09 before the final integrated Gate 3 run, and the required Mini Project 5 work finishes by 2027-02-11. Neither the old placement nor the workbook allowance proves that the expanded shared-core workload fits.
- Order inside Core: MS-1, then MS-2, integrated with SDD-09 before the real Gate 3 run and final seven-package freeze by 2027-01-12; the earlier schema rehearsal does not freeze unfinished code. MS-3 follows, including the two-hour unattended run. MS-4 can use spare local compute or CPU beside this work and needs its course specification rather than the fine-tune environment; its required review and evidence remain due by 2027-02-11.
- Before P3-02 start (R40: 2026-12-16): GAP-00.6's fine-tune environment (3 h, the environment workstream); trimesh fetched at Gate 1 (R40: 2026-11-22); the grammar wheels of P2-04 (R40: 2026-11-29 to 12-05); the platform repository with `aia-contracts` and `aia-evals` (P1-05, R40: 2026-11-19 to 11-21).
- P4-06 (R40: 2027-01-17) needs MS-1 and MS-3, not FIM weights (finetuning Contradicts 1); in v0.2 these were MS-1, the manifest path of MS-3 and the export path of MS-5, the numbers SDD-15 cites (§9.4 coordination). MS-3's two-hour run retires the first-long-run risk before P4-06's SFT.
- MS-5 to MS-7 (11 h plus two overnight GPU runs) are this SDD's first Full work and touch no core package. Their nights need the GPU in modes `train` and `generate`, while Phase 4's gate runs need it in `eval` (SDD-00 §7.4), so they run before P4-04 (R40: 2026-12-31) or after the last Gate 4 confirmation run, not between. They need the pool rows (GAP-05.2), which P4-06's SFT also needs by 2027-01-17. MS-8 to MS-11 follow MS-7; MS-10's governed half waits for GAP-00.9.
- Tiers against horizons: required Core course work, including Mini Project 5, finishes by the live cutoff 2027-02-11; Gate 3 prerequisites finish by 2027-01-12. Normal capacity is 40 h/week of project time; course time is planned separately (D-PLAN.7). The aggregate expanded Core does not fit the workbook merely by moving dates. Phase 5 starts 2027-02-18 and includes capstone work toward an approximately 2027-03-04 demo plus product work; 2027-03-21 is a planning target; capstone work may continue past it. MS-5 to MS-7 remain the first Full priority, subject to explicit capacity and GPU-night allocation; MS-10 also waits for GAP-00.9. No feature alters the frozen core without the required evidence reruns.
- Actual hours per milestone go to the tracking table of `SCHEDULE.md` (the planning analysis, plan context).

## 6. Test and evaluation plan

| Level | What | Where | Tier and milestone |
| --- | --- | --- | --- |
| Unit, CPU | `permits()` refusals and the split check (FR-4); windowing, the EOS token and the trainer-tokenization test (FR-9, FR-19); the conversational masking test (FR-16); TrainingManifest round trip and the test-source refusal (FR-15) | Hosted CI | Core, MS-1 |
| Unit, CPU | `literal_equal` boundary cases, the `aia_evals.fim` cases, the bootstrap seed test (FR-11) | Hosted CI | Core, MS-2 |
| Unit, CPU | Filters, exact deduplication, the context hash, sampler fixtures (each span kind, parse-failure fallback, numeric tag, caps) (FR-5 to FR-7); the runner's settings hash and `max_tokens` check (FR-10); MinHash fixtures (FR-18); the recipe's copyleft refusal (FR-24) | Hosted CI | Full, MS-5, MS-7, MS-8, MS-11 |
| Integration, `gpu` | Probe; the 20-step resume test; the two-hour smoke run; export of the base and the smoke adapter; the FR-14 smoke | Training host | Core, MS-1, MS-3 |
| System | Pool data build, training, export, Herd smoke, served-file evaluation of base and tuned; Q8_0 and `--lora`; the governed completion | Training host | Full, MS-5 to MS-10 |
| Mini Project 5 | Its own tests, per the program requirement | Its repository's hosted CI and the training host | Core, MS-4 |

**Thresholds against the baseline** (the base GGUF, served the same way, on identical spans and settings):

- *Claim "tuned is better"* only when the lower bound of the file-clustered paired 95 % interval of pooled ES (tuned minus base) is above zero [choice].
- *Numeric claim* only when the same holds for NLA over numeric spans; `NUMERIC_DRIFT` counts are reported for both files.
- *Per domain:* reported with span and file counts; no claim for a domain below 300 spans or 30 files [choice]. The report states that one test repository per domain (two for GIS) bounds the generalization claim, and whether the run is below the brief's 20,000-sample target.
- *Every further file* (FR-21, FR-22, FR-25, FR-28) is compared with the base and with the first tuned file under the same rules.
- *No regression* (FR-12): the lower bound of tuned minus base HumanEval-Infilling EM is above −2 points.
- *Mini Project 5:* the operative checklist (FR-2).

The procedure passes or fails; the result may be null (G-4). **Completion evidence** in `docs/gates/P3-02/` (no gate; SDD-00 C-30). Core: `probe.json`, the smoke `dataset.json`, the smoke TrainingManifest, `smoke.json` and the smoke log, both GGUF SHA-256 sums, the MS-2 CI run and merge date, Mini Project 5's evidence per the program requirement, actual hours. Full, as each lands: `dataset.json`, `leakage.json`, the TrainingManifests, `eval_report.{json,md}`, `MODEL_CARD.md`, `fleet-entry.yaml`, `DATASET_CARD.md`, `RECIPE.md` with the dry run's report, the governed completion's audit timeline.

**Failure modes most likely to bite**

1. Silent truncation that removes completions. Pinned by `max_length` equal to the window and the trainer-tokenization test over fixtures and real records (FR-9, FR-19).
2. Leakage between pool and test through vendored copies or shared upstream files. Pinned by exact deduplication and the context hash on every test sample (FR-5), and MinHash in Full (FR-18); until MS-8 lands, the report says near-duplicates were not removed.
3. Base and tuned decoded under different settings or files. Pinned by one runner for every file, the settings hash in each run and the served file's SHA-256 in the report.
4. FIM strings tokenized as text by the server, or FIM tokens in the output. Pinned by the `/tokenize` smoke check (FR-14) and a test that no scored middle contains `<|fim_`.
5. A lost unattended run. Pinned by checkpoints every 30 minutes of GPU time, the resume test (FR-8, FR-9) and MS-3's two-hour run before any overnight run.

## 7. Risks

| ID | Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- | --- |
| R-12.1 | P3-02's scope may shift between Core and Full | Medium | Hours move between Core and Full | A scope review | Keep D-12.1's tiers explicit | D-12.1 B or C |
| R-12.2 | A precondition is missing at P3-02 start (environment, trimesh, grammar wheels, platform repository), or the program requirement is not yet available when P3-02 starts (D-PLAN.24) | Medium | Core slips; SDD-09 waits for MS-2 | Any of them missing at P3-01 start (R40: 2026-12-14) | GAP-00.6 in the environment workstream; trimesh at Gate 1; the program requirement is available in time | MS-4 first; SDD-09 writes MS-2's functions itself (§4.5) |
| R-12.3 | No measurable gain: Python engineering code is well represented in pretraining (finetuning §2), and the pool is small | Medium to high [estimate] | G-4 answers "no" | Validation loss barely moves; spot checks match the base | NLA and `NUMERIC_DRIFT` show where tuning matters; held-out repositories; D-12.8 | Report the null result; serve the base GGUF; the harness still feeds P4-06 |
| R-12.4 | Throughput or memory on a single GPU with 16 GB VRAM in the training environment is worse than the unmeasured estimates; the 14B sits at the edge (finetuning §3) | Medium | Fewer samples or a longer run; FR-25 may not run | The probe | Probe first; batch 1; re-window to 1,536 | Train on fewer samples, stated in the report; FR-25 reported as not run |
| R-12.5 | bitsandbytes or torch kernels misbehave on the target GPU architecture with CUDA 13.0 | Low to medium | Training blocked | The probe's load step | The environment session checks a 4-bit matmul before P3-02 (GAP-00.6) | torch 2.14.0 from the `cu132` index with the CUDA 13.2 bitsandbytes wheel (gpu-env-vllm §1; finetuning §3) |
| R-12.6 | The merge, conversion, quantization or `--lora` path changes behavior; the merge procedure is `[unverified]` (finetuning §6) | Medium | A served file underperforms the adapter, and the result understates the tuning | FR-20's comparison; FR-22's agreement | Tokenizer files from the base revision; the pinned converter environment | Re-merge; else report it and evaluate the adapter through `--lora` (FR-22) or in process |
| R-12.7 | Pretraining contamination: pool and test repositories are public and popular | High | Both models' scores inflated | High base EM on test repositories | Base and tuned on identical spans, so the difference stays meaningful | Say so in the card |
| R-12.8 | The pool is too thin: six training repositories and about 1,000 `.py` files yield about 4,000–8,000 samples under the caps [estimate], below the brief's trigger of about 10 repositories per domain or 5,000 samples | High | A weak or null result | `dataset.json` counts | Per-file and per-source caps keep the count honest; the report names the run small-data | D-12.8 b, a larger pool; else report as is |
| R-12.9 | The tuned model cannot reach the gateway because GAP-00.9 (Full, SDD-10) is not ready for the intended Phase 5 segment | Dependent on the integrated schedule | FIM shows only through direct engine calls | The completion path is absent at the capstone readiness review | FR-23 runs when GAP-00.9 lands; the local Core demo does not depend on it | The offline evaluation, labeled ungoverned (SDD-00 C-29) |
| R-12.11 | Host sleep, a forced OS update restart or an environment shutdown kills an unattended run | Medium | A lost night | A missing epoch end in the morning | Checkpoints every 30 minutes of GPU time; host power and update settings checked before launch; MS-3's two-hour run first | Resume from the last checkpoint |
| R-12.12 | MS-2 misses the stage-2 rehearsal (R40: 2026-12-23), so `aia-evals` would change during the freeze or SDD-09 starts without its functions | Low to medium | Gate 4 suites re-run (GAP-00.24), or SDD-09 writes the functions | MS-2 not merged by P3-02's R40 end, 2026-12-20 | MS-2 second in Core order; small and CPU-only | SDD-09 writes `literal_equal` and the bootstrap; `aia_evals.fim` waits for the last Gate 4 run (§4.5) |
| R-12.13 | The additional Full FIM experiment lacks capacity before the intended capstone segment | Unresolved until dependency-aware scheduling | No tuned FIM model for that segment | Full MS-5 to MS-7 and their GPU nights are not placed after live course obligations | Keep required Mini Project 5 and Core harness work due February 11; explicitly fund the additional FIM result rather than count it as Core | SDD-16 shows the base file under its own model_id, labeled untuned |

R-12.10 is active again: Phase 3 (2026-12-17 to 2027-01-12) overlaps the holiday band, unlike the old R40 placement. Reduced build availability can delay the fine-tune prerequisites and shared-core integration. Account for actual availability and course time per the program schedule; the Gate 3 target does not authorize skipping its evidence.

## 8. Acceptance checklist

**Core** (P3-02 is done when every item holds):

- [ ] Mini Project 5 meets the program requirement's success criteria. Evidence: the metrics file.
- [ ] The Mini Project 5 repository holds the deliverables the program requirement lists and runs from a fresh clone; it was submitted for course review. Evidence: the clean-clone log, the submission date in `DECISIONS.md`.
- [ ] Every smoke source passed `permits(entry, "finetune")` with its SPDX id; the refusal and split-check tests pass. Evidence: build log, test output.
- [ ] No record exceeds 2,048 tokens or lacks a completion, and the trainer keeps every record whole. Evidence: test output.
- [ ] The probe is recorded, the resume test passes and the two-hour smoke run finished unattended with its checkpoints. Evidence: `probe.json`, test output, run log.
- [ ] The smoke TrainingManifest validates against `aia_contracts`, its config hash matches the run and the base revision is pinned. Evidence: validation output.
- [ ] The base and smoke GGUF files come from the pinned build; Herd serves each; the smoke checks pass; `export --base` and `export --run` exit 0. Evidence: SHA-256 sums, smoke log, `smoke.json`.
- [ ] `literal_equal`, `aia_evals.fim` and `paired_cluster_bootstrap` pass in hosted CI and merged before the stage-2 rehearsal; `aia-evals` holds one numeric-equality function. Evidence: the CI run, the merge date, `git grep` output.
- [ ] The probe and the smoke run recorded zero non-loopback connection attempts. Evidence: run logs with `HF_HUB_OFFLINE=1` and `egress_attempts: 0`.
- [ ] Actual hours are recorded per milestone; no `TODO`, `skip` or stub was added (SDD-00 C-30). Evidence: hours table, grep output.

**Full** (each item when its milestone lands):

- [ ] The repository split is recorded; the leakage report shows 0 exact-file and 0 context-hash hits, and near-duplicate counts after MS-8. Evidence: `dataset.json`, `leakage.json`.
- [ ] Each training run's TrainingManifest validates, `data[]` holds train sources only, and `trainer_state.json` shows one epoch. Evidence: validation output.
- [ ] The eval report gives EM, ES, NLA and verdict counts per domain and pooled, each with span and file counts and a clustered paired interval, from one settings hash and the served files' SHA-256. Evidence: `eval_report.md`.
- [ ] The model card has every FR-20 heading; the fleet entry validates; nothing is published beyond D-12.5's choice; no code text is committed. Evidence: the card, the pointer files, `git grep` output.
- [ ] One governed completion shows `route.decided` and `model.called` for `node1-tuned`. Evidence: the audit timeline.
- [ ] `DATASET_CARD.md` and `RECIPE.md` have every FR-24 heading; the dry run's report exists; the copyleft refusal test passes. Evidence: the files, test output.
- [ ] Training and every evaluation run recorded zero non-loopback connection attempts. Evidence: run logs.

**Extended:** each FR's acceptance criterion, with its evidence under `docs/gates/P3-02/extended/`.

## 9. Open decisions and questions

### 9.1 Decisions for Chad

| ID | Question | Options | Recommendation | Needed by | Default if no answer |
| --- | --- | --- | --- | --- | --- |
| D-12.1 | Which tier holds the FIM result (E-17; D-PLAN.14) | A Full, first after Core (Core 22.75 h); B Core (33.75 h); C waiver, FIM replaces Mini Project 5 (21.75 h) | A; B if Chad promotes the FIM result | P3-02 start (R40: 2026-12-16) | A |
| D-12.2 | Model variant (research-conflicts item 19) | Base 7B; Instruct 7B; base 14B; Seed-Coder-8B-Base | Base 7B, pinned; base 14B as Extended FR-25; SDD-16 serves the same variant | P3-02 start (R40: 2026-12-16) | Base 7B |
| D-12.3 | Training pool and test repositories | a M&S pool (SDD-05 D-05.5 B), three primaries held out; b plus AEC rows (+2 h in SDD-05); c three pools; d file split | a | Gate 1 (R40: 2026-11-22) | a |
| D-12.4 | Mini Project 5's repository and visibility | Own; shared mini-project repository; platform folder. Private first, or public from creation | Own, private until reviewed, then public after the C-26 review | P3-02 start (R40: 2026-12-16) | Own, private until reviewed |
| D-12.5 | What is published | a card, manifest, metrics; b plus weights; c nothing | a, then b after D-00.17 | Gate 4 (R40: 2027-01-24) | a |
| D-12.8 | What the second run changes | a numeric-span oversampling; b a larger M&S pool; c AEC rows; d an ablation | By MS-7's result: a gain, then a; none, then b; the other goes to Extended | MS-7's report; at the latest Gate 4 (R40: 2027-01-24) | The rule |
| D-12.9 | Where Full and Extended code lives | A `finetune/`, outside the core hash; B `aia-evals` | A | P3-02 start (R40: 2026-12-16) | A |
| For `DECISIONS.md` | Read P4-06's dependency on P3-02 as the harness (MS-1 and MS-3), not the weights | As written; harness only | Harness only (finetuning, Contradicts 1) | P4-06 start (R40: 2027-01-17) | Harness only |

### 9.3 To verify at build time

| Item | Where it matters | When |
| --- | --- | --- |
| A 4-bit NF4 matmul on the target GPU with torch 2.14.0+cu130 and bitsandbytes 0.50.2 in the training environment | C-3, R-12.5 | Environment session (GAP-00.6) |
| Peak memory and tokens per second for 7B QLoRA at 2,048 tokens on one card; whether batch 2 fits | FR-8, R-12.4 | MS-1 |
| Whether a WSL2 pinned-memory limit (if training under WSL2) affects the data loader over a multi-hour run | §4.5, R-12.11 | MS-3 |
| That the preflight's `nvidia-smi` free-memory reading matches what the training process sees in the training environment | §4.3 | MS-1 |
| The base model takes the raw FIM string with no chat template (finetuning §1 `[unverified]`) | FR-19 | MS-1 prompt check |
| TRL 1.17.1 trains the conversational prompt-completion form with completion-only loss on the Qwen2.5 Instruct template, with no `{% generation %}` patch | FR-16 | MS-1 masking test |
| The merge procedure for a QLoRA adapter into the bf16 base (finetuning §6 `[unverified]`) | FR-13, R-12.6 | MS-3 |
| The `convert` pins at the pinned tag (torch 2.11.0 CPU and transformers 4.57.6 on `master` today); the converter reads the base tokenizer files and a config saved by transformers 5.22.1 | C-4, FR-13 | MS-3 |
| Which asset of the pinned release carries `llama-quantize` (the Linux x64 asset or another platform asset) and its SHA-256 | C-6 | MS-3 |
| `POST /tokenize` maps `<\|fim_prefix\|>`, `<\|fim_suffix\|>`, `<\|fim_middle\|>` to ids 151659 to 151661 on the served file; `/v1/completions` accepts token-id prompts if it does not; stop strings end generation at the Qwen stop tokens | FR-10, FR-14 | MS-3 |
| Repeatability of greedy output under the evaluation settings (one request at a time, `cache_prompt: false`, fixed seed) | FR-10, §4.5 | MS-3 |
| `tree-sitter-python` node names for integer, float and imaginary literals at the pinned version | §4.3 | MS-2 |
| The license metadata of transformers, accelerate, bitsandbytes and the `nvidia-*-cu13` wheels against SDD-00 C-15 | §4.7 | MS-1, license report |
| The host's sleep and update-restart settings hold through an unattended run | R-12.11 | MS-3 |
| Versions of the FR-1 libraries | FR-1 | MS-4 |
| The pool's sample yield under the caps (estimate 4,000–8,000); gitleaks' directory-scan command and exit codes | R-12.8, FR-6, FR-7 | MS-5 |
| datasketch 2.0.0's MinHash LSH interface | FR-18 | MS-8 |
| `convert_lora_to_gguf.py` at the pinned tag on this QLoRA adapter, and `--lora` over a Q4_K_M base in llama.cpp | FR-22, R-12.6 | MS-10 |
| Which IDE client sends a raw FIM prompt to `/v1/completions` through the facade; Continue's default branch has had no commit since 2026-07-21 | FR-23; SDD-16 | MS-10 |
| 14B QLoRA memory at batch 1 and 1,024–2,048 tokens on one card | FR-25, R-12.4 | MS-12 |
| SAFIM's per-subset data license and a Python runner for it inside `run_sandboxed()` | FR-27 | MS-13 |
| `mlx_lm.convert` on a merged Qwen2 model and an MLX server loading the directory; whether the bf16 7B base and a LoRA fit on one GPU under vLLM, and vLLM LoRA over a quantized base if not (finetuning §6 `[unverified]`) | FR-28 | MS-14 |
| `tree-sitter-c-sharp` node names for numeric literals at SDD-06's pin | FR-29 | MS-15 |

### 9.4 Proposed changes to SDD-00

Reconciled in SDD-00 v0.4 Appendix E; the requests below are disposition history. They remain PROPOSED for Chad, and future changes use the shared-contract owner rather than redefining contracts here.


All nine v0.2 requests were accepted as CR-98 to CR-106 (SDD-00 Appendix D) and are applied there: the `offline` profile and `model.backend`, the `fim` scorer, `ModelClient.complete` with `/v1/completions` (GAP-00.9, Full), role `benchmark` and domain `general`, the C-1 exemption, GAP-00.23 at 2.5 h, pointer cases, per-mode preflight checks and the C-15 exception. One new request:

1. **Proposed change to SDD-00 §5.17 (TrainingManifest).** Add optional `exports[]`: `{kind, quantization, sha256}` with `kind` one of `merged_gguf`, `lora_gguf`, `mlx` (for a directory, the SHA-256 over its sorted per-file hashes [choice]), listing every artifact built from a run; `export` stays the file a ModelEndpoint serves. Additive, inside freeze stage 2. Why: FR-22 builds a Q8_0 file and a `--lora` adapter file, and FR-28 an MLX directory, from one run, and `export` holds one file; landing the field before the stage-2 freeze (R40: 2026-12-23) means no contract change during it (D-00.21). Cost: inside MS-1.

The dataset/model-card source table consumes `aia-corpora card --format json` when SDD-05 MS-8 lands; until then it derives the same fields from the checked manifests. M&S pool rows are Core, AEC additions Full and GIS additions Extended (SDD-05 D-05.5); choosing D-12.3 cannot silently make a later-tier source a Core prerequisite.

**Coordination with other SDDs** (not SDD-00 changes):

- **SDD-05:** the pool rows (GAP-05.2) by Full MS-5 or P4-06 start (R40: 2027-01-17), whichever comes first; trimesh fetched at Gate 1; under D-12.8 b, rows for sfepy, pyvista and pyNastran (about 2 h [estimate]); under FR-29, permissive C# rows; FR-24's recipe applies family O to a firm's own code with the owner's written consent, which SDD-05's matrix states today for Chad's own work only; HumanEval-Infilling reuses the benchmark entry SDD-05 MS-7 owns; this SDD owns SAFIM's later benchmark entry through `aia-corpora`, with source-license evidence and no training permission.
- **SDD-09:** MS-2 writes `literal_equal`, `aia_evals.fim` and `paired_cluster_bootstrap` under SDD-09's signatures before its rehearsal (D-09.6 A). They stay Core under every option of D-12.1, so SDD-09 FR-3, FR-4 and FR-12 need no change.
- **SDD-15:** the harness is MS-1 and MS-3 (v0.2: MS-1, MS-3's manifest path, MS-5's export path); `export --base` serves its Instruct baseline; FR-16 is unchanged; GAP-00.23 stays 2.5 h.
- **SDD-16:** `node1-tuned` exists only after Full MS-7; until then its FIM segment uses the base file under its own `model_id`, labeled untuned; the IDE client is SDD-16's choice.
- **SDD-10:** the development `fleet.yaml` entry for `node1-tuned` and a `completion` route rule once GAP-00.9 lands (FR-23).
- **Herd:** model configurations `fim-base`, `fim-smoke`, `fim-tuned` and `fim-lora` served under the evaluation settings.
- **SDD-06:** the pinned `tree-sitter-python` wheel (Core) and `tree-sitter-c-sharp` (Extended).
- **vLLM serving path:** FR-28's LoRA run, with `--max-lora-rank` at least 16 (gpu-env-vllm §3).

### 9.5 Gaps against the workbook

None: every piece of work this SDD needs and its milestones do not build has an owner. Pointers, counted by their owners and not here:

| Item | Tier | Hours | Owner | Needed by (R40) |
| --- | --- | --- | --- | --- |
| GAP-05.2, the M&S pool rows and generated-entry contract | Core | 4.25, included in SDD-05 MS-6 | SDD-05 | P3-02 start, 2026-12-16; reused by Full MS-5 and P4-06 |
| GAP-00.6, the fine-tune environment | Core | 3 of its 8 | The environment workstream, with this SDD | P3-02 start, 2026-12-16 |
| GAP-00.9, with v0.2's GAP-12.3: the gateway's completion path | Full | 6 | SDD-10 | P5-03 start, 2027-01-30, if the capstone shows FIM |
| GAP-00.23, the SFT-specific remainder | Core | 2.5 | SDD-15 | P4-06 start, 2027-01-17 |

GAP-12.1 and GAP-12.2 were withdrawn in v0.2; GAP-12.3 moved into SDD-00 GAP-00.9 in v0.3.

## 10. Handoff to implementation

**Preconditions.** For Core: P3-01 is done, or at least the program requirement for Mini Project 5 is available. The `train` environment exists per C-2 to C-4 and passes a 4-bit matmul (GAP-00.6). The platform repository exists with `aia-contracts` and an `aia-evals` skeleton (P1-05). SDD-05's manifests, `aia_corpora.load` and `aia_contracts.corpus` exist, and trimesh is fetched under `$AIA_DATA_DIR/corpora`. The pinned `tree-sitter-python` wheel is chosen (SDD-06). Herd serves GGUF files through its OpenAI-compatible endpoint. `scripts/preflight.py` and `config/gpu-modes.yaml` exist (GAP-00.5). The Mini Project 5 repository is created (D-12.4). D-12.1 to D-12.4 are answered or their defaults accepted. The base model and the Mini Project 5 dataset have been downloaded once. For Full: the pool rows and the Gate 1 primaries are fetched; GAP-00.9 for FR-23; D-00.17 for publication.

**First session.**

1. Read this SDD; SDD-00 §5.4, §5.16, §5.17, §5.21, §7.1, D-00.21 and rules C-1, C-14, C-15, C-17, C-18, C-26 and C-30; SDD-05 FR-7 and §4.4; SDD-09 FR-3, FR-4, FR-12 and §4.4; Herd's interface (the separate Herd project); finetuning §2 to §6 and its risks.
2. Run `git -C <platform repository> status --short --branch`, then `scripts/preflight.py` for mode `train` and the GAP-00.6 4-bit matmul check; report any failure before planning (R-12.5).
3. Enter plan mode, produce an implementation plan for MS-1 only that carries §3.3 verbatim, and stop for Chad's approval (workspace convention: plan-mode approval before multi-file changes).

**Conventions to record** in the `finetune/` section of the platform repository's `CLAUDE.md`: `finetune/` is not a workspace member (`uv sync --project finetune`); conversion runs only in the `convert` environment; GPU tests carry `gpu`; sources enter only through `aia_contracts.corpus.permits()` and `files()`, and test repositories are never train or validation sources; window and assert, and set `max_length` equal to the window; checkpoint every 30 minutes of GPU time and resume, never restart; no added tokens, no trained embeddings; the learning rate is always set explicitly; adapters, adapter GGUFs and intermediates stay outside Herd's models directory; base and tuned are scored as served files by one runner on the same spans through `/v1/completions`, never `/infill`, until FR-26; numeric equality only through `literal_equal`; no module after MS-2 goes into a core package; the smoke dataset is never evaluated or published; null results are reported; no code text is committed, only pointers and seeds. In the Mini Project 5 repository's `CLAUDE.md`: meet the program requirement.

**Definition of done.** Core: MS-1 to MS-4 meet their completion criteria; the §8 Core checklist is complete with its evidence; Mini Project 5 is submitted for course review, with the date recorded (its approval is recorded separately in `DECISIONS.md` and does not hold P3-02 open); actual hours are recorded (SDD-00 C-30). P4-06's dependency is met by MS-1 and MS-3. Each Full or Extended milestone is done when its completion criterion and its §8 items hold; a deferred one is listed in `DECISIONS.md` with what it loses (§5).

## Appendix

**Historical ID note:** Revision history, old source descriptions and change-request records below retain their original workbook IDs and scenario dates. Use the [crosswalk](../generated/schedule.md) for current assignments; the current calendar block above takes precedence.


### A. Sources

| Source | Supports |
| --- | --- |
| [finetuning](../research/finetuning.md): bottom line, §1 to §9, options, recommended defaults, risks, contradictions, verification log | Base models and FIM format, the 14B facts, training stack, memory, data pipeline, splits, evaluation and benchmarks (HumanEval-Infilling, SAFIM, CrossCodeEval), export, `convert_lora_to_gguf.py` and `--lora`, MLX and vLLM LoRA serving, licensing, model and dataset cards, the Finding 9 split behind §5's basis |
| Course requirements | Mini Project 5's specification |
| [gpu-env-vllm](../research/gpu-env-vllm.md): §1 to §4, §6, options G and H, risks | torch `cu130` and the target GPU architecture, bitsandbytes, flash-attn, WSL2 pinned memory, separate environments, vLLM's LoRA flags and one base per process |
| [corpora-ms](../research/corpora-ms.md): §2 to §4, §7, §8, choice 3 | The M&S pool, its file counts and licenses, sfepy, pyvista and pyNastran for D-12.8 b, permissive C# sources, scikit-fem as test repository, NOTICE files |
| [corpora-gis](../research/corpora-gis.md): bottom line, §1, contradiction 6 | The GIS primaries; the thin GIS permissive set |
| [corpora-aec](../research/corpora-aec.md): §1a to §1c, §3 | Blueprints (MIT) as AEC primary; the AEC repositories of D-12.3 option b; the permissive C# repositories behind FR-29 (Dynamo, DynamoRevit, the Revit API samples, speckle-sharp-connectors) |
| [models-fleet-rental](../research/models-fleet-rental.md): §1.2, §2, recommended defaults | The Instruct pick that D-12.2 resolves; the local FIM role |
| [SDD-00](SDD-00-system-architecture.md) v0.3 | §3.1, §5.1, §5.4, §5.13, §5.16, §5.17, §5.20, §5.21, §6, §7, §9 (GAP-00.6, GAP-00.9, GAP-00.23); D-00.1, D-00.2, D-00.17, D-00.21; C-1, C-11, C-14, C-15, C-17, C-18, C-26, C-28 to C-30; Appendix D, CR-98 to CR-106 |
| The separate Herd project, [SDD-05](SDD-05-corpora-licensing.md), [SDD-09](SDD-09-eval-harness.md), [SDD-15](SDD-15-test-generator-ms.md), [SDD-16](SDD-16-capstone.md) | Herd's OpenAI-compatible endpoint, its key and its models directory; the pool, `files()`, `permits()`, `load` and family O; `literal_equal`, `paired_cluster_bootstrap`, D-09.6 and D-09.15; the harness numbers P4-06 cites; FR-24 and MS-7's FIM segment |
| exec-schedule (historical), schedule-facts (historical) | R40's dates and margins, R45, R50, R40-L, R40-P, the unbudgeted placement at P3-02, the holiday band |
| [DECISIONS](../plan/DECISIONS.md) | E-17, E-18, E-23, E-25; D-PLAN.7, D-PLAN.14, D-PLAN.20, D-PLAN.21, D-PLAN.23, D-PLAN.24 |
| Plan context, cited as plain text | the planning analysis (direction, calendar, horizons); research-conflicts item 19 |
| https://raw.githubusercontent.com/huggingface/trl/v1.17.1/trl/trainer/sft_config.py (opened 2026-11-05 for v0.2) | `max_length` default 1,024; `truncation_mode` default `keep_start` |
| https://raw.githubusercontent.com/ggml-org/llama.cpp/master/requirements/requirements-convert_hf_to_gguf.txt and `requirements-convert_legacy_llama.txt` (opened 2026-11-05 for v0.2) | `torch==2.11.0` from the CPU index; `transformers==4.57.6` |
| https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md (opened 2026-11-05 for v0.2) | `/infill` uses the repository-level pattern when the model has `FIM_REPO` and `FIM_FILE_SEP` tokens |
| https://pypi.org/pypi/torch/2.14.0/json (opened 2026-11-05 for v0.2) | torch's `license_expression` |
| https://pypi.org/pypi/datasketch/json (opened 2026-11-05 for v0.2) | 2.0.0, MIT, Python ≥ 3.9 |

### B. Glossary

- **FIM (fill-in-the-middle):** the model writes a missing span from the code before it (prefix) and after it (suffix).
- **Pool:** CorpusManifest entries with `role: finetune_pool` (SDD-05 D-05.5), permissive, used only for training and validation.
- **Test repository:** a repository never trained on, on which base and tuned are compared.
- **Smoke dataset:** random spans from one pool repository, used to prove the harness (probe, two-hour run, export); never evaluated or published.
- **NLA:** numeric-literal accuracy (§4.3).
- **Harness:** the objective-independent part of `finetune/`: intake, windowing, dataset adapter, trainer, export, manifest.
- **Served-file evaluation:** base and tuned scored as the GGUF files Herd serves, through one runner and one set of serving settings.
- **Firm-archive recipe:** the configuration profile, runbook and report template for fine-tuning on a firm's own repositories (FR-24).


### C. Change log

| Version | Date | Change |
| --- | --- | --- |
| v0.1 | 2026-11-05 | First draft. All decisions PROPOSED or OPEN |
| v0.2 | 2026-11-05 | After reviews A (builder, conformance, discipline) and B (technical soundness). Option B re-scoped to what 14 h bought, with a reconciliation against the finetuning brief's 22 h (about 1.25 h of compression stated); option C relabeled discretionary; option A re-priced. Pool aligned with SDD-05 D-05.5 B, three primaries held out; GAP-12.1 and GAP-12.2 withdrawn; GAP-12.3 and D-12.7 (gateway completion path) and D-12.6 (C-15 exception) added; D-12.4 covers visibility. FR-4 called the corpus functions; FR-11 built on `literal_equal` and byte offsets; FR-10 scored the served GGUFs with a file-clustered bootstrap, replacing parity and the Q8_0 build; FR-9 set `max_length` and checkpoints with resume; FR-7 capped spans; torch's license corrected; nine SDD-00 proposals; milestones reordered (export was MS-5) |
| v0.3 | 2026-11-05 | Direction and calendar (ground rules 6 and 12). Every requirement and milestone tiered; §5 rebuilt with honest estimates (Core 22.75 h, Full 25.25 h, Extended 27.5 h against the workbook's 24 h), a deferral order and R40 sequencing; every needed-by is an R40 event. D-12.1 re-framed as the tier of the FIM result, recommendation A (Full, first after Core). Core holds Mini Project 5 (re-estimated from 10 to 12 h), the harness proven by a smoke dataset, a two-hour unattended run and an export path on the base and the smoke adapter, and MS-2's `literal_equal`, `aia_evals.fim` and `paired_cluster_bootstrap`, which SDD-09 adopts before the stage-2 freeze (D-09.6 A). Promoted with honest hours: the FIM run and served-file evaluation, MinHash, perplexity, HumanEval-Infilling, Q8_0 and `--lora` serving, a second run (new D-12.8), governed completions after GAP-00.9, the dataset card, a firm-archive recipe and publication (Full); 14B, repository-level FIM, SAFIM and executed HumanEval-Infilling, MLX and vLLM multi-LoRA, C# (Extended). Adopted SDD-00 v0.3: CR-98 to CR-106 accepted, so v0.2's nine requests are closed; `aia_contracts.corpus` provides `files()` and `permits()` and `aia_corpora.load` the manifests; C-1 and C-15 carry this SDD's exemption and exception; `ModelClient.complete` arrives with GAP-00.9 (Full). **Withdrawn**, because they existed only to fit the 24 h budget or now live in SDD-00: D-12.6 (now C-15, CR-106); D-12.7 and GAP-12.3 (now GAP-00.9 and SDD-16 FR-24); option C's funding from P1-03, the stated 1.25 h compression and its reconciliation table, NFR-5's overrun trigger, the cut line and the "stretch" label. New: D-12.8, D-12.9, FR-19 to FR-29, NFR-6, R-12.12 and R-12.13; R-12.10 folded into R-12.2; one SDD-00 request (TrainingManifest `exports[]`). Milestones renumbered: P4-06's harness is MS-1 and MS-3 |
| v0.4 | 2026-11-05 | Completion integration: TrainingManifest exports reconciled in SDD-00 v0.4; corpus pool tiers, benchmark-entry ownership and source-card producer aligned with SDD-05. The Full firm-archive recipe is tested on own work; actual firm data waits for the private-root capability and owner permission. Early precondition check moved to P3-01. Tier totals unchanged; training, licensing and served-model results remain unverified until implementation. |
| v0.4 | 2026-11-05 | Removed unsupported R45/R50 scope-fit promises. Current milestones require a regenerated dependency-aware schedule and the shared core-freeze constraints before a course-horizon placement is claimed. Estimates unchanged. |
