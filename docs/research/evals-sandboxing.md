# Eval harness, execution-based evaluation and sandboxing — research brief
_Feeds: SDD-09, SDD-13, SDD-14, SDD-15. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Conventions: `PROPOSED` marks a recommendation for Chad to accept or reject. `[unverified]` marks a claim not confirmed against a primary source. `GAP` marks work with no hours in the workbook. Hour figures marked "estimate" are this brief's estimates, not workbook numbers.

## Bottom line

1. **Adopt Inspect AI as the runner, build only the engineering-specific layer** (`PROPOSED`). Inspect is MIT, version 0.3.287 released 2026-10-31, Python >= 3.11 ([PyPI](https://pypi.org/project/inspect-ai/)). It already supplies what a 16 h budget cannot: an OpenAI-compatible provider (`openai-api/<name>/<model>` with `<NAME>_BASE_URL`), a Docker sandbox that defaults to `network_mode: none`, per-sample logs, response caching, retry of failed runs, standard errors with clustering, and model-graded scorers with a separate grader role ([providers](https://inspect.aisi.org.uk/providers.html), [sandboxing](https://inspect.aisi.org.uk/sandboxing.html), [metrics](https://inspect.aisi.org.uk/metrics.html)). The 16 h go to the numeric scorer, the manifest, the gate command and the sandbox image.
2. **"Numerical drift = fail" is a verdict class plus a hard gate, not a score.** Each numeric case ends as `PASS`, `NUMERIC_DRIFT`, `UNIT_ERROR`, `UNIT_MISSING`, `NO_NUMBER`, `AMBIGUOUS` or `REFUSED` (section 9), with the relative error stored. One `NUMERIC_DRIFT` in the must-pass set fails the suite whatever the mean accuracy is. None of the surveyed frameworks documents a scorer that does this; Inspect's `match(numeric=True)` strips formatting but has no documented tolerance or unit handling ([scorers](https://inspect.aisi.org.uk/scorers.html)).
3. **Default sandbox: one hardened Docker container per sample; fallback: bubblewrap** (`PROPOSED`). Bubblewrap needs only unprivileged namespaces; no isolation policy has been tested. A bare subprocess with rlimits is not a boundary: HumanEval's own executor says "This function is NOT a security sandbox" ([execution.py](https://raw.githubusercontent.com/openai/human-eval/master/human_eval/execution.py)).
4. **gVisor under WSL2 is unproven and cannot be the default.** One third-party report dated 2026-10-24 says the default `systrap` platform "panics at the first exec" on a WSL2 6.6 kernel and that `--platform=kvm` works ([dax PR #98](https://github.com/ChristopherDavenport/dax/pull/98)). A user-filed feature request says Docker Desktop for Windows "does not appear to provide a supported, documented way" to install a custom runtime such as `runsc` ([docker/desktop-feedback #364](https://github.com/docker/desktop-feedback/issues/364), open since 2026-05-09; no statement from Docker was found). gVisor was not tested for this brief.
5. **A container engine must be reachable from WSL before container sandboxes work.** Either Docker Desktop runs with WSL integration on for the distro (Docker's docs say integration is on by default for the default WSL distribution; check Settings > Resources > WSL Integration), or Docker Engine runs in the distro. Installing Docker Engine in the distro conflicts with Docker Desktop per Docker's docs ([Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/)).
6. **Code that needs Windows-native tools cannot be sandboxed inside the budget.** The plan places ArcGIS Pro, Revit, AutoCAD and SolidWorks on the Windows host, outside any Linux container. Windows Sandbox runs one instance at a time, enables networking by default and does not see host-installed software ([Windows Sandbox](https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/)). `PROPOSED`: v1 executes generated code only for Linux-runnable corpora; Windows-tool code is graded statically or against recorded fixtures and labeled "not executed".
7. **With 50 to 200 cases, only large differences are detectable.** At 80% accuracy the 95% Wilson interval is 67–89% for n=50, 71–87% for n=100 and 74–85% for n=200 (computed for this brief). Every comparison must be paired on the same cases; an exact McNemar test needs at least 6 wins with 0 losses to reach p < 0.05.
8. **Avoid an LLM judge wherever a deterministic check exists**: numbers, units, CRS codes, file and line citations, test execution. Where a judge is needed (answer faithfulness, review-comment matching), label 30–50 cases by hand first and report judge-versus-human agreement. A published code-review benchmark reports about 90% judge-human agreement with a hosted judge ([SWR-Bench](https://arxiv.org/abs/2509.01494)), so judge error can be as large as the differences being measured.
9. **Gate 4 has no pass criterion in HANDOFF.md or the workbook.** `PROPOSED`: each project passes when it beats a named naive baseline on the same frozen cases with a paired 95% interval that excludes zero, has zero `NUMERIC_DRIFT` verdicts in its must-pass set, and all three manifests record the same harness and core versions.
10. **Three budget gaps:** golden datasets (estimate 4–6 h per domain), the per-corpus sandbox image (estimate 2–4 h) and judge calibration (estimate 2–3 h per judged suite) have no workbook line. The workbook also does not make P4-04 or P4-05 depend on the eval harness P3-05, although Gate 4 needs all three evaluated on it (the workbook).

## Findings

### 1. Evaluation frameworks that run on-prem against local OpenAI-compatible endpoints

| Framework | License | Local endpoint support | Code execution / sandbox | Statistics and logs | Fit for this project |
| --- | --- | --- | --- | --- | --- |
| **Inspect AI** (UK AI Security Institute) | MIT ([repo](https://github.com/UKGovernmentBEIS/inspect_ai)); 0.3.287, 2026-10-31, Python >= 3.11 ([PyPI](https://pypi.org/project/inspect-ai/)) | `openai-api/<provider>/<model>` with `<PROVIDER>_BASE_URL` and `<PROVIDER>_API_KEY`; dedicated `vllm`, `ollama`, `llama-cpp-python`, `hf` providers ([providers](https://inspect.aisi.org.uk/providers.html)) | Built-in `docker` (Compose) and `local` (no isolation) sandboxes; extensions for `k8s`, `proxmox`, `vagrant`, `ec2`, `modal`, `daytona`, `openshell` ([sandboxing](https://inspect.aisi.org.uk/sandboxing.html)) | `accuracy`, `mean`, `stderr(cluster=...)`, `bootstrap_stderr`, `ci`, `ci_wilson`, `krippendorff_alpha`; epochs with reducers ([metrics](https://inspect.aisi.org.uk/metrics.html)); `.eval` logs with `EvalSpec` ([log reference](https://inspect.aisi.org.uk/reference/inspect_ai.log.html)) | Best fit: Python, sandbox and stats included, custom scorers and metrics are plain functions |
| **promptfoo** | MIT; "Promptfoo is now part of OpenAI" and "remains open source and MIT licensed" ([repo](https://github.com/promptfoo/promptfoo)); acquisition announced 2026-03-09 ([company post](https://www.promptfoo.dev/blog/promptfoo-joining-openai/)) | `openai:chat:<model>` with `apiBaseUrl`, `apiKeyRequired: false`; grader configured separately under `defaultTest.options.provider` ([docs](https://www.promptfoo.dev/docs/providers/openai/)) | None built in for untrusted code [unverified] | Assertion pass/fail tables; no clustered errors [unverified] | Node/TypeScript tool in a Python project; good for prompt regression tables, weak for execution evals. Ownership by a model vendor is a governance point for an on-prem buyer |
| **DeepEval** | Apache-2.0 ([repo](https://github.com/confident-ai/deepeval)) | Custom judge via `DeepEvalBaseLLM` subclass, set per metric ([guide](https://deepeval.com/guides/guides-using-custom-llms)) | None documented on the pages read | pytest-style (`deepeval test run`); Confident AI cloud login optional | Judge-metric library. Its docs warn that small local judges fail with "Evaluation LLM outputted an invalid JSON" unless output is schema-constrained |
| **Ragas** | Apache-2.0 ([repo](https://github.com/vibrantlabsai/ragas); the cited `explodinggradients/ragas` URL now redirects there) | `llm_factory(..., client=AsyncOpenAI(...))`; local base URL not documented on the README [unverified] | None documented on the page read | Collects anonymized usage data unless `RAGAS_DO_NOT_TRACK=true` | RAG metric library only; its LLM-based metrics need a judge model. Optional add-on for SDD-13, not a harness |
| **OpenAI Evals** | MIT ([repo](https://github.com/openai/evals)) | Centered on `OPENAI_API_KEY`; other models through the Completion Function Protocol | None documented on the page read | Registry data in Git LFS | README now points to running evals in the OpenAI Dashboard. Not a fit |
| **Langfuse** (evaluations) | MIT except `ee` folders; "Since January 2026 we're part of ClickHouse" ([repo](https://github.com/langfuse/langfuse)) | Any model the app calls | None | Traces, datasets, scores | Self-hosting needs Postgres, ClickHouse, Redis/Valkey, S3-compatible storage and two app containers ([self-hosting](https://langfuse.com/self-hosting)). That is an observability stack, too heavy for a 16 h harness; possible later for gateway tracing |
| **lm-evaluation-harness** | MIT ([repo](https://github.com/EleutherAI/lm-evaluation-harness)) | `local-completions`, `local-chat-completions` with `base_url=` | None documented on the page read | YAML tasks, `--use_cache` | Built for standard academic benchmarks ("Over 60 standard academic benchmarks"). Useful only to sanity-check a served model, not for app evals |
| **Plain pytest** | MIT; 9.2.0, 2026-10-27 ([PyPI](https://pypi.org/project/pytest/), [reference](https://docs.pytest.org/en/stable/reference/reference.html)) | Whatever client the tests call | None; whatever the harness builds | None; all built by hand | Zero new dependencies, and the plan already names pytest for execution evals. Everything in the Inspect row would have to be written inside the 16 h |

Inspect details that matter for the SDD:

- Pointing at Herd: `export HERD_BASE_URL=http://<host>:<port>/v1`, `export HERD_API_KEY=...`, then `--model openai-api/herd/<model-id>` (pattern from [providers](https://inspect.aisi.org.uk/providers.html)). A vLLM server serves one model per endpoint, so several models need one base URL each, bound through model roles (same page).
- The log's `EvalSpec` records `model`, `model_base_url`, `model_generate_config`, `model_args`, `model_roles`, `task_args`, `dataset` (name, location, sample count, sample ids), `sandbox`, `revision` (source revision), `packages` (package versions), `scorers`, `metrics`, `metadata` ([log reference](https://inspect.aisi.org.uk/reference/inspect_ai.log.html)). The free-form `metadata` field is where the project manifest goes.
- Caching: `--cache` stores responses keyed on model name and base URL, prompt, epoch, generate config, tools; default expiry one week; location `INSPECT_CACHE_DIR` ([caching](https://inspect.aisi.org.uk/caching.html)). The documented key does not include the model file or quantization, so a model swapped behind the same name would return stale answers (inference from the documented key, not tested).
- Failed or interrupted runs resume with `inspect eval-retry`, reusing completed samples ([eval logs](https://inspect.aisi.org.uk/eval-logs.html)).
- Datasets load from CSV, JSON/JSONL, Hugging Face or memory; a `Sample` carries `input`, `target`, `id`, `metadata`, `files`, `setup`, `sandbox` ([datasets](https://inspect.aisi.org.uk/datasets.html)).
- Risk: the package is on a 0.3.x line at patch number 287; pin the exact version.

Build versus adopt: the harness has four parts nobody ships (numeric verdicts with units, the manifest, the drift gate, per-domain datasets) and five parts Inspect ships (runner, endpoint client, sandbox lifecycle, logs and viewer, statistics). Sixteen hours covers the first four only if the last five are adopted.

### 2. Execution-based evaluation of generated code and generated tests

Reference harness designs:

| Harness | How it executes | What it teaches |
| --- | --- | --- |
| HumanEval executor | A `multiprocessing.Process` per sample, `SIGALRM` timeout, temp directory, stdout/stderr swallowed, `reliability_guard` nulls out `os.kill`, `os.system`, `shutil.rmtree`, `subprocess.Popen` and optionally sets `setrlimit`. The file warns that it "exists to execute untrusted model-generated code" and that users are "strongly encouraged to sandbox this evaluation suite" ([execution.py](https://raw.githubusercontent.com/openai/human-eval/master/human_eval/execution.py)) | Fast and simple; explicitly not a security boundary. MBPP-style executors follow the same pattern [unverified] |
| SWE-bench Docker harness | Three image layers: base, about 60 environment images, one instance image per task. Needs at least 120 GB free disk, 16 GB RAM; workers below min(0.75 x cores, 24); `cache_level` trades disk (about 100 GB at `env`, about 2,000 GB at `instance`) for speed; Windows requires WSL 2 ([Docker setup guide](https://www.swebench.com/SWE-bench/guides/docker_setup/)) | Per-repo images are what makes real-repo execution reproducible, and they dominate disk and build time |
| TestGenEval | 68,647 tests from 1,210 code/test file pairs in 11 Python repositories, built on SWE-bench; best model reached 35.2% average coverage ([arXiv 2410.00752](https://arxiv.org/abs/2410.00752)). Runs in Docker images adapted from SWE-bench with coverage and mutation dependencies installed; full image build "takes hours to a full day". Metrics: pass@1, all pass@1, coverage, coverage@pass, mutation score, mutation score@pass. Majority of the code is CC-BY-NC ([repo](https://github.com/facebookresearch/testgeneval)) | The metric set to copy. The CC-BY-NC license means the design can be imitated but the code should not be vendored into a commercial product |
| TestEval | 210 LeetCode Python programs; three tasks: overall coverage, targeted line/branch coverage, targeted path coverage; 16 models ([arXiv 2406.04531](https://arxiv.org/abs/2406.04531)) | Targeted-coverage prompting is a cheap extra task: "write a test that reaches line N" |
| ClassEval | 100 classes, 410 methods, 33.1 tests per class on average; class-level and method-level Pass@k; holistic, incremental and compositional generation. Code MIT, data CC BY-NC 4.0 ([repo](https://github.com/FudanSELab/ClassEval)) | Class-level units are closer to simulation code than single functions |

Metrics for generated tests, in the order the harness should compute them (each stage only runs on samples that passed the previous one):

| Stage | Metric | How to compute | Relative cost per sample | Judge needed |
| --- | --- | --- | --- | --- |
| 1 | Parses and collects | `python -m py_compile`, then `pytest --collect-only` in the sandbox | One container start plus import time | No |
| 2 | Passes on the reference implementation | Run the generated test file against the pinned corpus commit; all-pass and per-test pass rate | One test-file run | No |
| 3 | Flakiness | Rerun stage 2 N times (N fixed in the manifest) with random test order; any outcome change marks the test flaky and removes it | N x stage 2 | No |
| 4 | Coverage change | coverage.py line and branch coverage of the target module with and without the generated tests (coverage.py 7.17.2, Apache-2.0, Python >= 3.11, [PyPI](https://pypi.org/project/coverage/)) | About one extra run with tracing overhead | No |
| 5 | Mutation score | Mutate the target module, rerun the generated tests per mutant. mutmut 3.8.1 (BSD-3-Clause, Python >= 3.10, [PyPI](https://pypi.org/pypi/mutmut/json)) "must be run on a system with fork support" and on Windows only inside WSL; per-mutant timeout is `(duration_of_original_tests + timeout_constant) * timeout_multiplier`; `mutate_only_covered_lines` and `max_stack_depth` cut cost ([docs](https://mutmut.readthedocs.io/en/latest/)) | Number of mutants x stage 2. The most expensive stage by a wide margin (estimate); sample mutants or restrict to the target function | No |
| 6 | Assertion quality | Static: count asserts per test, flag assert-free tests, tautologies, bare `==` on floats, asserts that only check type or non-None. Mutation score is the behavioral measure of the same thing | AST walk, negligible | No (optional judge for readability only) |

Cost notes. No source gives seconds per sample for this project's corpora, and none are invented here. Cost is driven by container start, dependency import time and the corpus test runtime; measure all three on ten samples in the first hour of P4-06 and size the suite from that. For generated code (as opposed to generated tests) stages 1–3 apply unchanged with the corpus's own tests as the oracle.

A design consequence for SDD-15: an execution-accuracy eval needs a corpus whose tests run headless on Linux inside a container. A Unity, Unreal or CAD-driven corpus does not meet that without engine licensing and image work that the 30 h budget does not hold (see section 3 and the contradictions section).

### 3. Sandboxing untrusted generated code on-prem under WSL2 or Linux

Requirements for a WSL2 build node that runs sandboxed evaluations:

| Requirement | Needed for |
| --- | --- |
| WSL2 with a current kernel, a supported Linux distro and systemd as PID 1 | Every option below |
| A deliberate WSL memory setting (WSL's default is half of host memory, [wsl-config](https://learn.microsoft.com/windows/wsl/wsl-config)) | Parallel sandboxes beside an embedding model and an index |
| cgroup v2 with `cpu`, `memory`, `pids` and `io` controllers | Container resource limits |
| Read/write access to `/dev/kvm` for the user | gVisor KVM platform, microVMs |
| A container engine reachable from the distro: Docker Desktop running with WSL integration on, or Docker Engine in the distro (not both) | Container sandboxes (B1) |
| `bwrap` (bubblewrap) installed in the distro | The bubblewrap fallback |
| `nsjail`, `runsc`, `podman` or `firecracker` installed, if chosen | The corresponding option |

Options:

| Mechanism | Isolation | Works under WSL2 here | Cost to adopt | Notes |
| --- | --- | --- | --- | --- |
| Hardened Docker container (runc) | Namespaces, cgroups, default seccomp profile that "disables around 44 system calls out of 300+" ([seccomp](https://docs.docker.com/engine/security/seccomp/)); shares the WSL VM kernel | Expected yes once an engine is reachable from the distro; not run for this brief | Low | Flags: `--network none`, `--read-only`, `--tmpfs`, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--pids-limit`, `--memory`, `--cpus`, `--user <uid>`, `--init`, `--rm` ([docker run reference](https://docs.docker.com/reference/cli/docker/container/run/)). Default capability set is 14 capabilities including `NET_RAW` and `SETUID` unless dropped ([running containers](https://docs.docker.com/engine/containers/run/)) |
| Rootless Docker | Daemon and containers run as a non-root user inside a user namespace; mitigates daemon and runtime vulnerabilities ([rootless](https://docs.docker.com/engine/security/rootless/)) | Only with Docker Engine in the distro, not Docker Desktop | Medium | Needs `newuidmap`/`newgidmap` and 65,536 subordinate IDs. Resource-limit caveats under rootless were not confirmed [unverified] |
| gVisor (`runsc`) | User-space kernel between the workload and the host kernel; requires Linux 5.6+, x86_64 or ARM64 ([install](https://gvisor.dev/docs/user_guide/install/)). Default platform `systrap` needs no virtualization; the KVM platform is best on bare metal ([platforms](https://gvisor.dev/docs/architecture_guide/platforms/)) | Unknown. One report of `systrap` panicking on WSL2 kernel 6.6 with KVM platform working ([dax PR #98](https://github.com/ChristopherDavenport/dax/pull/98)); not from the gVisor maintainers. A user-filed request reports no supported way to install it into Docker Desktop for Windows ([issue #364](https://github.com/docker/desktop-feedback/issues/364)) | Medium plus a spike | gVisor's install page does not mention WSL. Treat as a hardening option for the Linux deployment target |
| MicroVM (Firecracker, Kata) | Hardware virtualization per sandbox | Possible in principle: Firecracker needs read/write on `/dev/kvm` ([getting started](https://github.com/firecracker-microvm/firecracker/blob/main/docs/getting-started.md)); WSL2 nested virtualization defaults to on in Windows 11 ([wsl-config](https://learn.microsoft.com/windows/wsl/wsl-config)) | High | Not tested. Firecracker's getting-started page describes only bare-metal hosts. An enterprise can disable nested virtualization by policy ([Intune settings](https://learn.microsoft.com/windows/wsl/intune)). Kata was not researched [unverified] |
| nsjail | Namespaces, cgroups v1/v2, rlimits, seccomp-bpf via Kafel; Apache-2.0; "This is not an official Google product" ([repo](https://github.com/google/nsjail)) | Likely; needs unprivileged user namespaces; not tested | Medium (build from source) | Strongest single-binary policy tool, but one more thing to build and learn |
| bubblewrap | Unprivileged namespaces; "not a complete, ready-made sandbox with a specific security policy"; the caller defines the policy ([repo](https://github.com/containers/bubblewrap)) | Expected to work with unprivileged user namespaces; no policy (network, filesystem, seccomp) was tested | Low | Flags: `--unshare-all`, `--ro-bind`, `--tmpfs`, `--die-with-parent`, `--new-session`, `--clearenv`, `--seccomp` ([man page source](https://raw.githubusercontent.com/containers/bubblewrap/main/bwrap.xml)). No cgroup limits of its own; pair with `prlimit`/`systemd-run` and a timeout |
| firejail | Namespaces and seccomp-bpf via an SUID binary; GPL-2.0 ([repo](https://github.com/netblue30/firejail)) | Needs installing | Low | SUID root helper adds attack surface; GPL-2.0 matters if redistributed. Not recommended |
| WebAssembly (Pyodide) | Wasm VM | Not tested | Medium | `multiprocessing`, `threading` and sockets import but do not work; `resource`, `fcntl`, `termios` removed ([Pyodide constraints](https://pyodide.org/en/stable/usage/wasm-constraints.html)). That rules out test suites that rely on processes, threads or sockets |
| Bare subprocess with rlimits and timeout | None | Yes | Lowest | "NOT a security sandbox" (HumanEval). Acceptable only for code the developer wrote |
| Hosted sandboxes (Modal, Daytona, E2B) | Vendor-run | n/a | Low | Off-prem; violates the on-prem rule as a default. Inspect exposes `modal` and `daytona` as extension sandboxes, so an optional path costs little. E2B was not researched [unverified] |

What the reference agents use:

- **OpenHands** (V1): Docker sandbox is the default and recommended provider; the Process sandbox is "unsafe, but fast" with "No container isolation"; a Remote sandbox serves managed deployments. Selected by `RUNTIME=docker|process|remote` ([sandbox overview](https://docs.openhands.dev/openhands/usage/sandboxes/overview)).
- **SWE-agent**: runs through SWE-ReX (MIT), which starts a local Docker container or a remote one (Modal, AWS Fargate; Daytona marked work in progress) and opens a shell session inside it ([architecture](https://swe-agent.com/latest/background/architecture/), [SWE-ReX](https://github.com/SWE-agent/SWE-ReX)).
- **Inspect**: `docker` (Compose; with no config it builds on `python:3.12-bookworm` and sets `network_mode: none`; a custom Compose file replaces that default, so `network_mode: none` must be restated) and `local` (the host, as the current user). `exec()` output is capped at 10 MB; `max_sandboxes` defaults to twice the processor count ([sandboxing](https://inspect.aisi.org.uk/sandboxing.html)).
- **Docker Sandboxes** (`sbx` CLI): Docker's own product for running coding agents in local isolated environments; local use is free including commercial work; the docs list "microVM isolation" as an architecture topic but the page read did not state platform support or how it behaves under WSL2 ([Docker Sandboxes](https://docs.docker.com/ai/sandboxes/)) [unverified beyond that page].

Three WSL2-specific facts that shape the threat model:

1. Linux containers on a Windows development host run on a WSL utility-VM kernel, not on the Windows kernel. A kernel-level container escape lands in a WSL VM, not directly on Windows (inference from the WSL 2 architecture; not tested).
2. WSL automounts Windows drives into the distro (the `wsl.conf` DrvFs automount setting, [wsl-config](https://learn.microsoft.com/windows/wsl/wsl-config)). A process that escapes into the Linux distro could therefore reach Windows files with the Windows user's rights (inference). The harness must never bind-mount `/mnt/c`, the home directory or the Docker socket into a sandbox.
3. Docker Desktop runs its engine in a separate `docker-desktop` distro that is isolated from other distributions ([Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/)), and Docker tells users to uninstall any Docker Engine inside a WSL distro before installing Desktop because "Running both can cause conflicts". Docker Desktop is free only for small businesses ("fewer than 250 employees AND less than $10 million in annual revenue"), personal use, education and non-commercial open source; Docker Engine's terms "aren't changing" ([Desktop license](https://docs.docker.com/subscription/desktop-license/)). The buyer in HANDOFF.md is a mid-to-large firm, so the product's documented sandbox should run on Docker Engine on Linux, not on Docker Desktop.

What "sandboxed execution" can mean when the code under test needs Windows-native tools:

| Approach | Reality |
| --- | --- |
| Linux container | Not available for the plan's Windows-native tools: ArcGIS Pro (ArcPy), Revit, AutoCAD, Civil 3D and SolidWorks are placed on the Windows host by the plan (HANDOFF.md). Each product's Linux status was not checked individually [unverified] |
| Windows Sandbox | Hyper-V isolated and disposable, but: "currently doesn't allow multiple instances to run simultaneously"; "Host-installed software isn't available in the sandbox"; networking is enabled by default and must be disabled in a `.wsb` file; mapped folders can be read-only ([overview](https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/), [configuration](https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file)). A licensed CAD/GIS tool would have to be installed and licensed on every launch. Not practical |
| Windows containers | Process or Hyper-V isolation; on Windows 10/11 process isolation "is only meant for development and testing" ([FAQ](https://learn.microsoft.com/virtualization/windowscontainers/about/faq)). Whether any of the CAD/GIS tools install and license inside a Windows container was not established [unverified]; assume not |
| Dedicated Hyper-V VM | A Windows VM with the tool installed, reverted to a checkpoint between runs, network off, low-privilege account. This is the only option here that gives a real boundary. It needs a second tool license or license borrowing, a Windows license for the VM, and setup time that no workbook line covers (`GAP`); licensing terms were not researched [unverified] |
| No execution | Grade the generated code statically (parses, imports resolve against stubs, standards checks pass) or against recorded tool outputs, and label the result "not executed" |

So the statement for the SDDs: in v1, "sandboxed execution" means "generated Python that runs on Linux executes in a network-less, resource-limited, non-root container". It does not cover code that drives Windows-native CAD/GIS tools; that code is not executed by the harness at all.

### 4. LLM-as-judge practice

What the literature establishes:

- Judges have systematic biases: "position, verbosity, and self-enhancement biases, as well as limited reasoning ability"; a strong judge reached "over 80% agreement" with humans, the same level as human-human agreement ([Zheng et al., arXiv 2306.05685](https://arxiv.org/abs/2306.05685)).
- Self-preference grows with self-recognition: "a linear correlation between self-recognition capability and the strength of self-preference bias" ([Panickssery et al., arXiv 2404.13076](https://arxiv.org/abs/2404.13076)). Consequence: the judge should not be the model under test or a fine-tune of it.
- Criteria are not fully knowable up front: "users need criteria to grade outputs, but grading outputs helps users define criteria" (criteria drift), and LLM evaluators "inherit all the problems of the LLMs they evaluate" ([Shankar et al., arXiv 2404.12272](https://arxiv.org/abs/2404.12272)). Consequence: grade a sample by hand before writing the rubric, then freeze it.
- In code review specifically: SWR-Bench reports about 90% judge-human agreement ([arXiv 2509.01494](https://arxiv.org/abs/2509.01494)); GitHub's ReviewBench reports 96.6% agreement when senior engineers re-labeled its ground truth ([GitHub Blog, 2026-10-05](https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/)); Martian's benchmark stores results per judge for three judge models and reports that the top five tools were identical across all three ([repo](https://github.com/withmartian/code-review-benchmark)). ReviewBench and Martian name hosted frontier models as judges; none of the three reports agreement for a local open-weight judge.

Practice to specify:

| Topic | Rule for the SDD |
| --- | --- |
| Calibration | Hand-label 30–50 outputs per judged suite (pass/fail plus a one-line reason). Run the judge on the same items. Report raw agreement and Cohen's kappa; Inspect ships `krippendorff_alpha` ([metrics](https://inspect.aisi.org.uk/metrics.html)). Re-run calibration whenever the judge model, quantization or prompt changes |
| Rubric | One criterion per judge call; binary or three-level verdicts, not 1–10 scales; require the judge to quote the evidence span; put the reference answer in the prompt; ask for reasoning first and the verdict last. Inspect's `model_graded_qa()` does this with `GRADE: C` / `GRADE: I`, takes the last grade in the output, and supports `partial_credit` ([model grading](https://inspect.aisi.org.uk/model-graded.html)) |
| Judge model | Different family from the model under test; the strongest model that fits the hardware not already serving the system under test. Where more than one inference node is available, host the judge on a node other than the one serving the system under test. Model choice belongs to the `models-fleet-rental` brief |
| Output format | Constrain the verdict with a JSON schema or grammar: llama.cpp's server supports `json_schema` and `grammar` sampling ([server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)); vLLM supports `response_format` with `json_schema` and `structured_outputs` (the `guided_*` fields were removed in v0.12.0) ([vLLM structured outputs](https://docs.vllm.ai/en/latest/features/structured_outputs.html)) |
| Panels | Inspect accepts a list of grader models and combines grades by majority; individual votes are kept in score metadata ([model grading](https://inspect.aisi.org.uk/model-graded.html)). Use only if single-judge agreement is poor; it multiplies judge cost |
| Cloud judge | A hosted frontier judge sends eval data off the box. Allowed only as a labeled optional path through the gateway routing policy, and only for public-corpus data (the on-prem rule) |
| When to avoid a judge | Numeric answers, units, CRS/EPSG codes, design-code clause identifiers, file path and line citations, "does the test run", "does the diff apply". All have deterministic checks. A judge on a numeric answer can pass a wrong number that reads plausibly |

### 5. Statistics for 50 to 200 cases

Source: Miller, "Adding Error Bars to Evals" ([arXiv 2411.00640](https://arxiv.org/abs/2411.00640)) and its summary ([Anthropic](https://www.anthropic.com/research/statistical-approach-to-model-evals)). Its five recommendations: report the standard error of the mean with every score (95% interval = mean plus or minus 1.96 x SEM); cluster standard errors when questions share a source, since clustered errors "can be over three times as large as naive standard errors"; reduce variance by resampling answers per question; analyze paired differences, since question scores correlate "between 0.3 and 0.7" across frontier models; and use power analysis to size the eval.

Interval widths at the set sizes in scope (95% Wilson intervals, computed for this brief with the standard formula):

| Observed accuracy | n = 50 | n = 100 | n = 200 |
| --- | --- | --- | --- |
| 50% | 36.6–63.4 | 40.4–59.6 | 43.1–56.9 |
| 70% | 56.2–80.9 | 60.4–78.1 | 63.3–75.9 |
| 80% | 67.0–88.8 | 71.1–86.7 | 73.9–85.0 |
| 90% | 78.6–95.7 | 82.6–94.5 | 85.1–93.4 |

Paired comparison on the same cases (exact two-sided McNemar, computed for this brief): the improved system needs at least 6 wins with 0 losses, 8 wins with 1 loss, 10 with 2, 12 with 3, 13 with 4 or 15 with 5 to reach p < 0.05. Cases where both systems agree carry no information.

Zero-failure claims: observing 0 failures in n cases bounds the true failure rate at 95% confidence to 5.8% for n=50, 3.0% for n=100 and 1.5% for n=200 (exact binomial, computed for this brief). "No numerical drift in 50 cases" therefore supports "under 6%", not "never".

Rules for the SDD:

- Use the Wilson interval for pass rates (Inspect: `ci_wilson`), not the normal approximation, at these sizes and near 0% or 100%.
- Compare systems with a paired test on per-case differences: exact McNemar for binary verdicts, a paired bootstrap (resampling cases) for continuous scores. Never compare two intervals by eye.
- Cluster by source unit. Cases cut from the same file, module or pull request are not independent: use `stderr(cluster="<metadata key>")` and resample clusters, not cases, in the bootstrap.
- Sampling settings: run the gate at temperature 0 with a fixed seed and record both. If the product runs at temperature above 0, use Inspect epochs (`Epochs(n, reducer)`) and report the per-case pass fraction; do not report best-of-n as accuracy.
- Determinism limits: vLLM "does not guarantee the reproducibility of the results by default", in online mode needs batch invariance, and even then is reproducible only "on the same hardware and the same vLLM version" ([vLLM reproducibility](https://docs.vllm.ai/en/latest/usage/reproducibility.html)). llama.cpp's server defaults to `seed` -1 (random) and temperature 0.8, and `cache_prompt` (default true) "can cause nondeterministic results" because logits are not guaranteed bit-identical across batch sizes ([server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)). The harness must send temperature, seed and `cache_prompt` explicitly; a server default is not a setting.
- Report per suite: n, number of clusters, pass rate with Wilson interval, verdict counts by class, the paired difference against the baseline with its interval and p-value, run-to-run agreement from one repeat run, and the manifest hash. Report a split by case category only as descriptive counts.
- Hold out. Freeze the gate set before tuning prompts on it; keep a separate development set. With 50–200 cases, tuning on the gate set invalidates the interval.

### 6. Regression gating, caching, dataset versioning and the manifest

CI on a self-hosted runner:

- GitHub's guidance: self-hosted runners "should almost never be used for public repositories", because anyone who can open a pull request can run code on the runner, and unlike hosted runners they "can be persistently compromised by untrusted code in a workflow"; the mitigation is ephemeral just-in-time runners ([secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)). Herd's visibility is decided in the separate Herd project; whether the other `aia-` repos will be public is not stated. A GPU machine registered as a runner on a public repo is the case the warning describes.
- A full suite needs a served model, so it cannot run on GitHub-hosted runners without a cloud model, which breaks the on-prem premise.
- Workable shape: the gate runs locally through one command (`make eval-gate` or equivalent) that writes a results file and manifest into the repo; hosted CI runs only the harness's own unit tests and checks that the committed results match the committed manifest and thresholds. A private mirror with a self-hosted runner on an on-premises forge is a later step.

Caching:

- Use Inspect's response cache for development loops (`--cache`), with `INSPECT_CACHE_DIR` on the Linux filesystem, not `/mnt/c`. Do not use the cache for a gate run, or clear it first, because the documented key omits the model file identity (section 1).
- Cache sandbox images by digest; record the digest in the manifest. Rebuilding an image changes dependency versions and can change numeric outputs.

Dataset versioning:

| Option | Fit |
| --- | --- |
| Plain git, JSONL files | Right for 50–200 text cases (kilobytes). Reviewable diffs. `PROPOSED` default |
| Git LFS | For binary fixtures (GeoPackage, IFC, meshes). Quotas, pricing and self-hosted Git forge support not checked [unverified] |
| DVC | Apache-2.0; supports on-premise storage over SSH ([repo](https://github.com/treeverse/dvc); the cited `iterative/dvc` URL now redirects there). Worth it only when fixtures reach gigabytes or need an off-host storage remote |
| Hugging Face `datasets` | Loads local JSON/CSV/Parquet with `load_dataset("json", data_files=...)`, pins Hub datasets with `revision=`, and runs offline with `HF_HUB_OFFLINE=1` ([loading guide](https://huggingface.co/docs/datasets/loading), docs v4.8.4). Useful as a loader; publishing eval sets to the Hub is optional and makes them public |

Corpora are pinned by commit SHA (submodule or recorded SHA plus URL); the eval set records the corpus SHA it was written against.

What the manifest must record (one JSON document per run, stored in the Inspect log `metadata` and as a sidecar file):

| Group | Fields | Source |
| --- | --- | --- |
| Run | run id, UTC time, harness git SHA and dirty flag, harness package version, Inspect version, Python version, OS/kernel | Inspect `EvalSpec.revision`, `packages` plus custom |
| Model under test | served model id, model file name and SHA-256, upstream repo and revision, parameter count, quantization (for example GGUF quant type or MLX bit width), chat template hash, LoRA adapter id and hash if any | Custom; llama.cpp `/props` returns `model_path` and `build_info` ([server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)); Herd would have to expose the rest |
| Serving | engine name and version/build, Herd version, base URL, host name, GPU model and count, context length, parallel slots | Custom |
| Sampling | temperature, top_p, top_k, max tokens, seed, stop sequences, repetition penalties, `cache_prompt`, structured-output schema hash | Inspect `model_generate_config` plus custom for engine-specific fields |
| Prompts | system prompt hash, task template hash, few-shot set hash, tool definitions hash | Custom |
| System under test | gateway version, chunker version, index build id and embedding model id and hash, retriever settings (k, hybrid weights, reranker id), standards-check rule set version | Custom |
| Data | eval set name, version/git SHA, per-file SHA-256, case ids, corpus repo URL and commit | Inspect `EvalDataset` plus custom |
| Scoring | scorer names and versions, tolerance policy version, unit registry version, judge model block (same fields as the model under test), judge prompt hash, judge-human agreement from the last calibration | Inspect `scorers` plus custom |
| Sandbox | engine and runtime (runc, runsc), image digest, network mode, CPU/memory/pids limits, timeout | Inspect `sandbox` plus custom |
| Results | verdict counts by class, pass rate and interval, baseline run id, paired difference, gate decision | Custom |

Two runs are comparable only when everything outside "Run" and "Results" is identical except the one field being tested. The gate command should refuse to compare runs whose manifests differ in more than the declared field.

### 7. Evaluating a PR review bot

Public benchmarks (none is AEC-specific):

| Benchmark | Size | Ground truth | Metrics | License / access |
| --- | --- | --- | --- | --- |
| Martian Code Review Bench (offline track) | 50 PRs from 5 projects (Sentry, Grafana, Cal.com, Discourse, Keycloak); 173 golden comments labeled with severity (Low to Critical) and category | Curated golden comments; matching by LLM judge | Precision, recall, F-beta with beta adjustable 0.5–3.0; scoring profiles Strict/Core/All | Repo: [withmartian/code-review-benchmark](https://github.com/withmartian/code-review-benchmark); MIT (LICENSE file and README) |
| Martian (online track) | Continuous sample of merged public PRs reviewed by bots | Fixes developers made after the bot commented | Per-PR precision and recall | Same repo |
| GitHub ReviewBench | 219 PRs, 187 repositories, 19 languages | Human review comments, follow-up commits, static tools and LLM findings, deduplicated and validated; 96.6% re-label agreement; LLM judge | Grounded and augmented precision, recall, F1 | Dataset, judge prompt and runner stated as public at review-bench.ai; license not found ([GitHub Blog, 2026-10-05](https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/)) [license unverified] |
| AACR-Bench | 200 PRs, 50 projects, 10 languages, 2,145 review comments | Human comments, LLM augmentation, expert cross-annotation; matching method not stated on the README | Precision, recall, line precision, noise rate | Apache-2.0; arXiv 2601.19494 ([repo](https://github.com/alibaba/aacr-bench)) |
| SWR-Bench | 1,000 manually verified PRs with project context | Structured issue list per PR | LLM judge checks issue coverage, about 90% agreement with humans; multi-review aggregation raised F1 by up to 43.67% | [arXiv 2509.01494](https://arxiv.org/abs/2509.01494); data location not checked [unverified] |
| CodeReviewer | Nine languages; tasks: change quality estimation, comment generation, code refinement | Mined review comments | Not stated on the abstract page [unverified] | [arXiv 2203.09095](https://arxiv.org/abs/2203.09095) |

A pattern reported by secondary sources and not verified here: tools that comment rarely score high precision and low recall [unverified]. The bot should report both, plus comment volume.

Methods for the AEC project (SDD-14):

| Method | What it measures | Cost | Judge needed |
| --- | --- | --- | --- |
| Seeded defects | Take clean commits from the AEC corpus and inject one known defect each: a unit mismatch, a wrong constant or load factor, a wrong design-code clause reference, a sign or axis error, a removed bounds check. Ground truth is the injected line | Low per case once a defect catalog exists; fully under Chad's control | No for detection at file and line; optional for comment wording |
| Historical replay | Take bug-fix commits from the corpus history, present the pre-fix change (or the reverted fix) as a PR, check whether the bot flags what the fix later changed | Medium: needs mining and manual verification that the fix is a real defect | Usually yes, to match a comment to the fix |
| Clean PRs | Unmodified merged changes with no known defect; every comment is a candidate false positive | Low | Human spot-check |
| Public benchmark subset | Run the Martian offline 50 as an external reference point | Medium: a judge model and five non-AEC repos | Yes |

Metrics: recall on seeded defects by category; precision as valid comments over all comments; comments per PR on clean PRs (noise); localization (right file, within N lines; N fixed in the manifest); severity-weighted recall (weights fixed in the manifest before the run; Martian's four-level scale is a ready template); for the standards-compliance sub-agent, recall on the defect classes its deterministic rules claim to cover, where a miss is a bug and not a statistic. Human usefulness: Chad rates a random 30-comment sample on a three-point scale (useful, neutral, wrong or noise) blind to which system produced it; report counts, not an average.

The eval should run against local diffs through the same code path as the GitHub integration, with the GitHub API stubbed, so that the gate does not depend on network access or post comments.

### 8. Gate 4: what a defensible pass looks like

HANDOFF.md states the gate as "three projects pass their evals on the same core". Neither HANDOFF.md nor the workbook defines "pass". All of the following is `PROPOSED`.

Conditions common to all three projects:

1. **Same core, provably.** The three run manifests show the same harness version, chunker version, gateway version and standards-check rule set version. This is what "on the same core" means in a checkable form.
2. **Frozen gate set.** Each project's gate set and its thresholds are committed before the project's tuning starts; the commit SHA is in the manifest.
3. **Baseline first.** The named baseline is run through the same harness on the same cases before the project system is evaluated, and its run id is recorded.
4. **Better than baseline with evidence.** The paired difference between system and baseline on the primary metric has a 95% interval that excludes zero (exact McNemar or paired bootstrap).
5. **No numerical drift.** Zero `NUMERIC_DRIFT` and zero `UNIT_ERROR` verdicts in the project's must-pass numeric subset.
6. **Reproducible.** A second run with the same manifest gives the same gate decision.
7. **Governed.** Every write-capable action during the eval run appears in the gateway audit log with an approval record (the Gate 3 property, re-checked under load).

Per project:

| Project | Naive baseline | Primary metric (paired against baseline) | Must-pass deterministic checks | Reported but not gating |
| --- | --- | --- | --- | --- |
| Repo Q&A (GIS), SDD-13 | Same model with fixed-size text chunks and dense-only retrieval (no engineering-aware chunker, no reranker). Secondary reference: same model with no retrieval | Answer correctness on the frozen question set | Every cited file path and line range exists at the pinned corpus commit; every CRS/EPSG code, unit and numeric value in the numeric subset matches the gold value within the case's tolerance; no write without an approval record | Retrieval recall@k, latency, judge-human agreement if a judge scores free-text answers |
| PR Review Bot (AEC), SDD-14 | Same model, single prompt over the whole diff, no sub-agents, no standards-check hook | Recall on seeded defects at a fixed comment budget per PR | All seeded defects in classes the deterministic standards rules claim to cover are flagged; comments per clean PR is not worse than baseline by more than a margin fixed in advance; every posted comment has an audit record | Precision, severity-weighted recall, localization, usefulness ratings, Martian offline subset |
| Test Generator (M&S), SDD-15 | The base model without the fine-tune, same prompt and decoding | Fraction of target modules for which the generated tests collect, pass on the reference implementation and are not flaky | Zero sandbox policy violations (no network, no writes outside the work directory); no generated test asserts float equality without a tolerance in the numeric subset | Coverage change over the baseline's tests, mutation score on a fixed mutant sample, tokens and seconds per accepted test |

Two decisions Chad needs to make about this gate:

- **Does a fine-tune that fails to beat the base model block Gate 4?** The risk table already allows a fallback dataset if the corpus is too thin. Options: (a) gate on "shipped configuration beats a weaker naive baseline (zero-shot, no repository context)", and report fine-tune versus base as a finding; (b) gate on fine-tune beating base. Recommendation: (a), because a negative fine-tuning result measured properly still demonstrates the harness, and (b) lets one training run block the capstone.
- **Minimum set size.** At any set size the exact McNemar test needs at least 6 discordant cases, all in the system's favor, or 8 wins against 1 loss (section 5); with n=50 against a strong baseline that many discordant cases may not exist. Options: 50, 100 or 200 cases per project. Recommendation: at least 100 gate cases for Repo Q&A (cheapest to write), 50–60 seeded defects plus 20 clean PRs for the review bot, and 40–60 target modules for the test generator, because execution cost per case rises in that order (estimate).

### 9. Grading numeric answers

The pipeline, each step deterministic:

1. **Elicit a parseable answer.** Preferred: constrain the final answer to JSON such as `{"value": <number>, "unit": "<string>"}` with schema-constrained decoding (section 4). Fallback: require a final line `ANSWER: <number> <unit>` and take the last match, the same last-match rule Inspect's grader uses for `GRADE:`.
2. **Extract.** Handle sign (including the Unicode minus), thousands separators, decimal comma, scientific notation, percent, fractions and ranges. If more than one candidate remains after the final-answer rule, the verdict is `AMBIGUOUS`, which counts as fail. Never pick the candidate closest to the gold value.
3. **Normalize units.** Parse the unit with Pint (0.26.2, BSD-3-Clause, Python >= 3.12, [PyPI](https://pypi.org/pypi/Pint/json)) and convert to the gold unit. Dimension mismatch gives `UNIT_ERROR`. A missing unit where the gold has one gives `UNIT_MISSING` (fail) unless the case declares the unit as implied by the question. Pint's parsing behavior on engineering unit strings was not tested for this brief [unverified]. Domain unit and tolerance policy belongs to the `standards-numerics` brief.
4. **Compare with a per-case tolerance.** Each case carries `rel_tol` and `abs_tol` (or significant figures); the default is strict. Use a gold-referenced test, `abs(pred - gold) <= max(rel_tol * abs(gold), abs_tol)`. Library defaults differ and must not be relied on: `pytest.approx` uses 1e-6 relative and 1e-12 absolute, measured against the expected value; `math.isclose` uses 1e-9 relative and 0 absolute, symmetric; `numpy.isclose` uses 1e-5 and 1e-8, measured against the second argument ([pytest reference](https://docs.pytest.org/en/stable/reference/reference.html)). Integer, count and identifier answers (EPSG codes, clause numbers) use exact match.
5. **Emit a verdict class and the error.** `PASS`, `NUMERIC_DRIFT` (parsed, right dimension, outside tolerance), `UNIT_ERROR`, `UNIT_MISSING`, `NO_NUMBER`, `AMBIGUOUS`, `REFUSED`. Store the parsed value, the converted value, the absolute and relative error and the tolerance used.

Making drift first-class:

- **Per-case verdict, not partial credit.** A numeric case scores 1 only on `PASS`. A judge never overrides a numeric verdict.
- **Hard gate.** The suite result is `FAIL` if any must-pass case is `NUMERIC_DRIFT` or `UNIT_ERROR`, independent of the pass rate. Implement as a custom metric (`drift_count`) plus a gate command with a non-zero exit code.
- **Run-to-run drift.** A second comparison against the pinned baseline run lists every case whose parsed value changed, even when both values are inside tolerance. This catches a model, quantization or prompt change that moves numbers before it moves the pass rate. The report shows the old value, the new value and the manifest field that differs.
- **Executed numerics.** When the answer is code, run it in the sandbox and compare its outputs to stored reference outputs with the same tolerance rule; do not grade the code's text.
- **Cross-engine caveat.** The design supports several engines on different hardware types, and vLLM documents reproducibility only on the same hardware and version. The gate must name one reference configuration; results from other machines are reported as drift comparisons, not gate runs.

## Options and trade-offs

### A. Harness foundation

| Option | Solo developer, 16 h | On-prem enterprise buyer |
| --- | --- | --- |
| A1. Inspect AI plus a thin project package (numeric scorer, manifest, gate CLI) | Runner, sandbox lifecycle, logs, viewer, caching, retry and statistics come with the package; cost is learning the API and pinning a fast-moving 0.3.x package | MIT, government-maintained, logs are local files; no hosted service required by the pages read |
| A2. Plain pytest plus JSONL results | No new dependency; matches the planned libraries. All of A1's included parts must be written; the 16 h would likely yield a runner and the numeric scorer, with no sandbox integration or statistics (estimate) | Smallest supply chain; least capability; results format is home-grown |
| A3. promptfoo | Fast YAML tables for prompt regressions; Node toolchain beside a Python stack; no code-execution sandbox [unverified] | MIT but now owned by a model vendor; a question in procurement |
| A4. DeepEval or Ragas as the harness | Ready-made judge metrics; the metrics depend on a judge model, which is the least reliable part on local hardware | Apache-2.0; Ragas telemetry must be disabled; judge-only metrics are hard to defend for numeric liability |

### B. Sandbox for Linux-runnable generated code

| Option | Solo developer | On-prem enterprise buyer |
| --- | --- | --- |
| B1. Hardened Docker container per sample (runc) | Works with Inspect's built-in sandbox; it needs a container engine reachable from the distro (Docker Desktop with WSL integration on, or Docker Engine in the distro) | Familiar to IT teams; shares the host kernel, so it is defense against accidents and ordinary malicious code, not kernel exploits |
| B2. B1 plus gVisor runtime | Needs Docker Engine (not Desktop) and a spike on WSL2 with unknown outcome | Stronger boundary on the Linux node; a selling point if verified there |
| B3. bubblewrap wrapper | Small install; policy and limits are hand-written; no image management | Fine as a fallback; harder to explain than a container |
| B4. MicroVM per sample | Hours of setup, untested under WSL2 | Strongest isolation of the four; realistic only on the buyer's bare-metal Linux node |

### C. Container engine on the development host

| Option | Solo developer | On-prem enterprise buyer |
| --- | --- | --- |
| C1. Docker Desktop with WSL integration enabled for the distro | Start it and confirm WSL integration for the distro (on by default for the default distro per Docker's docs); no rootless, no gVisor | Desktop licensing does not carry to a mid-to-large firm; acceptable for development only |
| C2. Docker Engine inside the Linux distro | Free; supports rootless and `runsc`; Docker says not to run it beside Docker Desktop, so Desktop would have to go | Same engine as the Linux deployment node |
| C3. Podman (rootless) in the Linux distro | No daemon; compatibility with Inspect's Compose-based sandbox and with Docker Desktop not verified [unverified] | Common in Red Hat shops [unverified] |

### D. Code that needs Windows-native tools

| Option | Solo developer | On-prem enterprise buyer |
| --- | --- | --- |
| D1. Do not execute; grade statically and against recorded fixtures; label "not executed" | Fits the budget | Clear statement of what is and is not verified |
| D2. Dedicated Hyper-V Windows VM with the tool, reverted per run | Setup time and extra licenses with no workbook hours | The production answer; a roadmap item and a consulting deliverable |
| D3. Execute on the host under a restricted account | Cheap; not a sandbox; one bad generation can damage the working machine | Not defensible |

### E. Judge strategy

| Option | Solo developer | On-prem enterprise buyer |
| --- | --- | --- |
| E1. Deterministic scorers only | No calibration work; cannot score free-text faithfulness or match review comments to defects | Most defensible; narrowest coverage |
| E2. Deterministic first, one calibrated local judge for the residue | 2–3 h calibration per judged suite (estimate); judge hosted on a second Linux host | On-prem; agreement figure published with results |
| E3. Hosted frontier judge | Least effort | Eval data leaves the box; acceptable only for public-corpus data and as an optional path |

### F. Where the gate runs

| Option | Solo developer | On-prem enterprise buyer |
| --- | --- | --- |
| F1. Local gate command; results and manifest committed; hosted CI checks consistency only | No runner to secure; depends on discipline | Reproducible from the manifest; no automation claim |
| F2. Self-hosted GPU runner on the public GitHub repos | Automatic; contradicts GitHub's guidance for public repos | Not a pattern to show a security-conscious buyer |
| F3. Self-hosted runner on a private mirror | Automatic and contained; setup hours not budgeted | Mirrors how the buyer would run it internally |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| Harness foundation | A1: Inspect AI pinned to an exact version, plus a small project eval package | The only option where 16 h buys the engineering-specific parts instead of plumbing |
| Fallback foundation | A2: pytest plus JSONL, keeping the same scorer and manifest modules | The scorer, manifest and gate code are framework-independent if written as plain functions |
| Numeric grading | Verdict classes, per-case tolerance, Pint for units, hard gate on drift, run-to-run drift report | Makes the harness's defining property a result type rather than a convention |
| Sandbox default | B1: hardened container per sample: no network, read-only root, tmpfs work directory, all capabilities dropped, `no-new-privileges`, non-root user, pids/memory/CPU limits, wall-clock timeout, no host mounts except read-only inputs | Supported by Inspect's built-in sandbox and by every engine option |
| Sandbox fallback | B3: bubblewrap with `--unshare-all`, read-only binds, tmpfs, `--die-with-parent`, `--new-session`, plus rlimits and timeout | Small install; no daemon; keeps evals running if the container engine is unavailable |
| Sandbox roadmap | B2 gVisor verified on a real Linux host (a dedicated Linux node or a rented node), then offered as the hardened profile | Unproven on WSL2; valuable on the buyer's node |
| Engine on the development host | C1 now; C2 on Linux hosts | No install work on a Windows development host; the documented product target stays Docker Engine on Linux |
| Windows-native tool code | D1 in v1; D2 named as roadmap | The only option that fits the budget without claiming a boundary that does not exist |
| Judge | E2, and only for free-text faithfulness and review-comment matching | Keeps numeric and structural claims judge-free |
| Statistics | Wilson intervals, paired exact McNemar or paired bootstrap, clustering by source file, one repeat run | Smallest set of methods that makes a 50–200 case result defensible |
| Gate execution | F1 | Avoids a GPU runner on public repos |
| Dataset versioning | JSONL in git; Git LFS only for binary fixtures; corpus pinned by commit | Sets are small; diffs stay reviewable |
| Gate 4 definition | Common conditions 1–7 plus the per-project table in section 8; fine-tune versus base reported, not gating | Relative to a baseline measured on the same cases; no invented thresholds |
| P3-05 scope (16 h, estimate) | Inspect setup and Herd wiring 2 h; numeric scorer, units, verdicts and tests 4 h; manifest and gate/drift CLI 3 h; sandbox Compose file, runner image and execution scorer 3 h; statistics report 2 h; three five-case smoke suites and docs 2 h | Everything a domain project needs to plug in |
| Deferred from P3-05 | Judge calibration tooling, mutation testing, CI wiring, gVisor, cross-machine drift reports | Each belongs to the project that first needs it |
| Cut first if P3-05 runs over | The statistics report beyond Wilson intervals, then the execution scorer (moves into P4-06) | Neither blocks Repo Q&A or the review bot |

## Risks, gotchas and unknowns

1. **WSL networking.** WSL defaults to NAT; from Linux, a server on the Windows host is reached at the host IP, not `localhost`, unless `networkingMode=mirrored` is set in `.wslconfig` ([WSL networking](https://learn.microsoft.com/windows/wsl/networking)). If an inference endpoint runs natively on Windows and the harness runs in WSL, the harness will not reach it at `localhost` until mirrored mode is on, or the endpoint listens on an address reachable from the WSL VM.
2. **WSL memory.** The WSL VM sees half of host memory by default ([wsl-config](https://learn.microsoft.com/windows/wsl/wsl-config)). Parallel sandboxes, a local embedding model and an index compete for it; set `memory=` deliberately and cap Inspect's `max_sandboxes` (default is twice the processor count).
3. **A recent Python 3 in the distro.** Inspect requires >= 3.11 and Pint >= 3.12; whether every dependency has wheels for the newest interpreter was not checked [unverified]. Use a project virtual environment with a pinned interpreter.
4. **Judge and system under test compete for VRAM.** GPU memory on a single inference node is limited. A judge on the same node forces model swaps between generation and grading. Generate first and grade later from the logs (Inspect's scoring workflow covers re-scoring logs, [scoring](https://inspect.aisi.org.uk/scoring.html)), or host the judge on a second Linux host.
5. **Local judge quality is unmeasured.** The agreement figures cited here come from benchmarks that used hosted judges. A local open-weight judge may agree with humans less; calibration decides, and the result may be that some metrics cannot be judged locally.
6. **Benchmark licenses.** TestGenEval's code is CC-BY-NC and ClassEval's data is CC BY-NC 4.0; neither should be shipped in a commercial product. Use them as design references or internal sanity checks only.
7. **Cache staleness.** Inspect's documented cache key omits model file identity; a gate run served from cache after a model swap could be wrong without any error.
8. **Evaluating through the gateway.** Gate 4's "same core" implies evals call the gateway, not the raw model. Write-capable tasks will stop at HITL approval. The gateway needs a test approver (auto-approve under an eval policy, still audited) or the gate sets must be read-only. This is an interface requirement on SDD-10.
9. **Sandbox image drift.** Unpinned base images and dependencies can change numeric results. Pin by digest and lock dependency versions inside the image.
10. **Compose default.** A custom Compose file replaces Inspect's default `network_mode: none`; forgetting to restate it gives the sandbox outbound network access.
11. **gVisor installer.** gVisor's install page (read 2026-11-05) still says the legacy auto-download of missing binaries "will be dropped at the end of September 2026". That date has passed, so assume the auto-download is gone; install from the apt repository or a complete multi-file release.
12. **Unknowns.** Not established: whether gVisor `systrap` works on the default WSL kernel; whether rootless Docker enforces cgroup limits under WSL2; whether Podman works with Inspect's sandbox; whether any target CAD/GIS tool runs in a Windows container; Git LFS quotas; ReviewBench's license; whether Docker Desktop's WSL integration is on for the distro; real seconds-per-sample for any corpus; whether Inspect or a hardened container actually runs on the development host, and whether a bubblewrap policy holds there (nothing was installed or run for this brief).

## Things that contradict the plan's assumptions

1. **Gate 4 has no definition of "pass".** HANDOFF and the workbook milestone M4 require three projects to "pass their evals", but no document read for this brief states metrics, baselines or thresholds. Section 8 proposes them; until Chad accepts something, the gate is not checkable.
2. **The workbook does not make two of the three domain projects depend on the eval harness.** P4-04 depends on P2-05 and P3-03; P4-05 depends on P3-03; only P4-06 depends on P3-05 (the workbook). Gate 4 needs all three evaluated on the harness, so P3-05 is a real dependency of P4-04 and P4-05.
3. **Evaluation is needed before the harness exists.** P2-05 (repository-scale RAG on the GIS corpus, Dec 18–21) and P3-02 (FIM fine-tune, Jan 4–9) both produce results that need measuring, but P3-05 is scheduled Jan 23–26 (the workbook). Either those two use throwaway evals and are re-baselined later, or the manifest format and numeric scorer (about 7 h of the 16 h, estimate) move ahead of P2-05.
4. **Sandboxed execution has no hours.** HANDOFF names "sandboxed execution" as the Test Generator's core contribution, but no workbook line carries it. This brief fits a minimal container sandbox into P3-05 (3 h, estimate); the per-corpus image for the M&S project is a `GAP` (2–4 h, estimate) inside P4-06's 30 h.
5. **Golden datasets and judge calibration have no hours.** P3-05's 16 h covers code. Writing and verifying 50–200 cases per domain is a `GAP` (4–6 h per domain, estimate), as is judge calibration (2–3 h per judged suite, estimate). They would come out of each 30 h domain project, which HANDOFF already describes as "consecutive, no slack".
6. **Execution-accuracy evaluation constrains the M&S corpus choice at Gate 1.** HANDOFF lists a Unity/Unreal/Godot sample, a physics/sim framework, CAD-driven FEA/CFD and a Blender/Substance pipeline as M&S corpus candidates. Execution-based evaluation in a Linux container needs a corpus whose tests run headless on Linux. A game-engine or Windows CAD corpus would turn "execution-accuracy eval" into either an engine-in-container effort with no budget or a non-executed eval. The corpus decision (SDD-05) should treat "tests run headless under pytest on Linux" as a selection criterion for the M&S corpus. Of the four listed candidates, a physics/sim framework is the one most likely to meet it (inference; no candidate repository was tested).
7. **"Sandboxed execution" does not extend to Windows-native tools.** The architecture puts ArcGIS, Revit, AutoCAD, Civil 3D, Fusion and SolidWorks in the adapters (HANDOFF) and on the Windows host. No on-prem mechanism found for this brief sandboxes generated code that drives them within the budget (section 3). Any claim of sandboxed execution in the capstone must be scoped to Linux-runnable code.
8. **A harness in WSL will not reach a Windows-native inference endpoint at `localhost` with default WSL settings** (risk 1). That deployment shape needs mirrored networking or a reachable bind address.
9. **A self-hosted CI runner conflicts with public repos.** The research questions assume suites run "in CI on a self-hosted runner"; GitHub advises against self-hosted runners on public repositories, and some program repositories may be public.
10. **Docker Desktop is not a deployable dependency for the stated buyer.** The buyer is a mid-to-large firm (HANDOFF); Docker Desktop is free only below 250 employees and $10 million revenue. The product documentation should specify Docker Engine on Linux.
11. **Adopting Inspect adds a library the plan does not list.** The plan names pytest for execution evals. Inspect would sit above pytest (pytest still runs inside the sandbox and tests the harness itself). This is an addition for Chad to accept, not a conflict with a settled decision.

## Sources

All accessed 2026-11-05.

Repository and context files
- Planning notes — architecture and Gate 4 wording.
- Planning notes — P2-05, P3-02, P3-05, P4-04/05/06 dates and dependencies, M4; sandboxing, pytest and the fine-tuning fallback.

- Wilson intervals, exact McNemar thresholds and zero-failure bounds — computed with a short Python script for this brief (standard formulas).

Evaluation frameworks
- https://pypi.org/project/inspect-ai/ and https://pypi.org/pypi/inspect-ai/json — Inspect 0.3.287, 2026-10-31, MIT, Python >= 3.11.
- https://github.com/UKGovernmentBEIS/inspect_ai — license, maintainer.
- https://inspect.aisi.org.uk/providers.html — `openai-api`, `vllm`, `ollama`, `llama-cpp-python` providers and environment variables.
- https://inspect.aisi.org.uk/sandboxing.html — sandbox types, defaults, extensions, limits.
- https://inspect.aisi.org.uk/scorers.html — built-in scorers, `match(numeric=True)`.
- https://inspect.aisi.org.uk/metrics.html — metrics, clustered standard errors, epoch reducers.
- https://inspect.aisi.org.uk/model-graded.html — grader parameters, grader role, majority panels.
- https://inspect.aisi.org.uk/caching.html — cache key, expiry, location.
- https://inspect.aisi.org.uk/eval-logs.html and https://inspect.aisi.org.uk/reference/inspect_ai.log.html — log format, `eval-retry`, `EvalSpec` fields.
- https://inspect.aisi.org.uk/datasets.html — loaders and `Sample` fields.
- https://inspect.aisi.org.uk/scoring.html — scoring workflow (re-scoring logs).
- https://github.com/UKGovernmentBEIS/inspect_evals — MIT; companion eval collection (read, not cited in the findings).
- https://github.com/promptfoo/promptfoo, https://www.promptfoo.dev/docs/providers/openai/ and https://www.promptfoo.dev/blog/promptfoo-joining-openai/ — MIT, OpenAI ownership statement (announced 2026-03-09), local endpoint configuration.
- https://github.com/confident-ai/deepeval and https://deepeval.com/guides/guides-using-custom-llms — Apache-2.0, custom judge model, JSON failure caveat.
- https://github.com/vibrantlabsai/ragas (redirect target of `explodinggradients/ragas`) — Apache-2.0, telemetry opt-out.
- https://github.com/openai/evals — MIT, dashboard pointer, Git LFS registry.
- https://github.com/langfuse/langfuse and https://langfuse.com/self-hosting — license, ClickHouse ownership, self-hosting components.
- https://github.com/EleutherAI/lm-evaluation-harness — MIT, `local-completions`, scope.
- https://docs.pytest.org/en/stable/reference/reference.html — pytest stable docs (9.2.0, released 2026-10-27 per https://pypi.org/project/pytest/; MIT), `approx` defaults and comparison with `math.isclose` and `numpy.isclose`.

Execution-based evaluation
- https://raw.githubusercontent.com/openai/human-eval/master/human_eval/execution.py — executor design and "NOT a security sandbox".
- https://www.swebench.com/SWE-bench/guides/docker_setup/ — image layers, disk and worker guidance.
- https://arxiv.org/abs/2410.00752 and https://github.com/facebookresearch/testgeneval — TestGenEval size, metrics, license, build time.
- https://arxiv.org/abs/2406.04531 — TestEval.
- https://github.com/FudanSELab/ClassEval — ClassEval size, strategies, licenses.
- https://mutmut.readthedocs.io/en/latest/ and https://pypi.org/pypi/mutmut/json — mutmut 3.8.1, fork requirement, timeout formula, license.
- https://pypi.org/pypi/coverage/json — coverage.py 7.17.2, Apache-2.0, Python >= 3.11.

Sandboxing
- https://docs.docker.com/reference/cli/docker/container/run/ and https://docs.docker.com/engine/containers/run/ — run flags, default capabilities.
- https://docs.docker.com/engine/security/seccomp/ — default seccomp profile.
- https://docs.docker.com/engine/security/rootless/ — rootless mode.
- https://docs.docker.com/desktop/features/wsl/ — Docker Desktop WSL backend and integration.
- https://docs.docker.com/subscription/desktop-license/ — Docker Desktop license thresholds.
- https://docs.docker.com/ai/sandboxes/ — Docker Sandboxes.
- https://gvisor.dev/docs/user_guide/install/ and https://gvisor.dev/docs/architecture_guide/platforms/ — requirements, platforms.
- https://github.com/ChristopherDavenport/dax/pull/98 — third-party report of `systrap` failing on WSL2 (2026-10-24).
- https://github.com/docker/desktop-feedback/issues/364 — no supported `runsc` in Docker Desktop for Windows.
- https://github.com/firecracker-microvm/firecracker/blob/main/docs/getting-started.md — KVM requirement.
- https://github.com/google/nsjail — mechanisms, license.
- https://github.com/containers/bubblewrap and https://raw.githubusercontent.com/containers/bubblewrap/main/bwrap.xml — security model, flags.
- https://github.com/netblue30/firejail — SUID design, GPL-2.0.
- https://pyodide.org/en/stable/usage/wasm-constraints.html — WebAssembly Python limits.
- https://docs.openhands.dev/openhands/usage/sandboxes/overview — OpenHands sandbox providers.
- https://swe-agent.com/latest/background/architecture/ and https://github.com/SWE-agent/SWE-ReX — SWE-agent execution model.
- https://learn.microsoft.com/windows/wsl/wsl-config — `.wslconfig` defaults (memory, `nestedVirtualization`, `networkingMode`).
- https://learn.microsoft.com/windows/wsl/networking — NAT versus mirrored mode.
- https://learn.microsoft.com/windows/wsl/intune — policy control of nested virtualization.
- https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/ and https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file — Windows Sandbox limits and configuration.
- https://learn.microsoft.com/virtualization/windowscontainers/about/faq and https://learn.microsoft.com/virtualization/windowscontainers/manage-containers/hyperv-container — Windows container isolation modes.

Judges and statistics
- https://arxiv.org/abs/2306.05685 — judge biases and agreement.
- https://arxiv.org/abs/2404.13076 — self-preference.
- https://arxiv.org/abs/2404.12272 — criteria drift.
- https://arxiv.org/abs/2411.00640 and https://www.anthropic.com/research/statistical-approach-to-model-evals — error bars, clustering, paired differences, power analysis.
- https://docs.vllm.ai/en/latest/usage/reproducibility.html — vLLM reproducibility limits.
- https://docs.vllm.ai/en/latest/features/structured_outputs.html — vLLM structured outputs.
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — `seed`, `temperature`, `cache_prompt`, `json_schema`, `/props`.

Regression gating and data
- https://docs.github.com/en/actions/reference/security/secure-use — self-hosted runner guidance.
- https://github.com/treeverse/dvc (redirect target of `iterative/dvc`) — DVC license and on-premise remotes.
- https://huggingface.co/docs/datasets/loading — local loading, `revision`, offline mode.
- https://pypi.org/pypi/Pint/json — Pint 0.26.2, BSD-3-Clause, Python >= 3.12.

PR review evaluation
- https://github.com/withmartian/code-review-benchmark — Martian Code Review Bench.
- https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/ and https://review-bench.ai — GitHub ReviewBench (post dated 2026-10-05; canonical URL, the dated `2026-01-14` slug cited in the draft only redirects here).
- https://github.com/alibaba/aacr-bench — AACR-Bench.
- https://arxiv.org/abs/2509.01494 — SWR-Bench.
- https://arxiv.org/abs/2203.09095 — CodeReviewer.

## Verification log (2026-11-05)

Method: each source below was opened on 2026-11-05 and searched for the claimed text; package facts come from the PyPI JSON API, repository licenses from the GitHub API and the LICENSE or README file, and statistics were recomputed. Claims not listed here were not re-checked and keep whatever tag the draft gave them. "No change" means the brief already matched the source.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| Inspect AI is 0.3.287, released 2026-10-31, MIT, Python >= 3.11 | CONFIRMED | https://pypi.org/pypi/inspect-ai/json (upload 2026-10-31T16:34:37); GitHub API `UKGovernmentBEIS/inspect_ai` license MIT | No change |
| Inspect reaches a local endpoint with `openai-api/<provider>/<model>` plus `<PROVIDER>_BASE_URL` and `<PROVIDER>_API_KEY`; a vLLM server serves one model | CONFIRMED | https://inspect.aisi.org.uk/providers.html ("OpenAI Compatible", "Multiple Servers") | No change |
| Inspect Docker sandbox: default image `python:3.12-bookworm`, generated Compose sets `network_mode: none`, a custom Compose file replaces it, exec output capped at 10 MB, `max_sandboxes` defaults to twice the processors, listed extension sandboxes | CONFIRMED | https://inspect.aisi.org.uk/sandboxing.html | No change |
| Inspect ships `stderr(cluster=...)`, `bootstrap_stderr`, `ci`, `ci_wilson`, `krippendorff_alpha`; `match(numeric=True)` strips formatting and documents no tolerance or units | CONFIRMED | https://inspect.aisi.org.uk/metrics.html ; https://inspect.aisi.org.uk/scorers.html (no hit for "tolerance" or "unit") | No change |
| Inspect cache key (model name and base URL, prompt, epoch, generate config, tools), one-week default expiry, `INSPECT_CACHE_DIR`; `eval-retry` keeps completed samples; `EvalSpec` fields; `model_graded_qa` takes the last `GRADE:`, supports `partial_credit`, majority panels with votes in score metadata | CONFIRMED | https://inspect.aisi.org.uk/caching.html ; https://inspect.aisi.org.uk/eval-logs.html ; https://inspect.aisi.org.uk/reference/inspect_ai.log.html ; https://inspect.aisi.org.uk/model-graded.html | No change |
| mutmut 3.8.1 (BSD-3-Clause, Python >= 3.10), needs fork support (WSL on Windows), timeout formula; Pint 0.26.2 (BSD-3-Clause, Python >= 3.12) | CONFIRMED | https://pypi.org/pypi/mutmut/json ; https://mutmut.readthedocs.io/en/latest/ ; https://pypi.org/pypi/Pint/json | No change |
| Docker Desktop is free only below 250 employees and $10 million revenue; Docker Engine terms "aren't changing"; default seccomp profile disables "around 44 system calls out of 300+"; 14 default capabilities including `NET_RAW` and `SETUID`; uninstall in-distro Docker Engine before Desktop ("Running both can cause conflicts"); rootless needs `newuidmap`/`newgidmap` and 65,536 subordinate IDs | CONFIRMED | https://docs.docker.com/subscription/desktop-license/ ; https://docs.docker.com/engine/security/seccomp/ ; https://docs.docker.com/engine/containers/run/ (14 entries counted) ; https://docs.docker.com/desktop/features/wsl/ ; https://docs.docker.com/engine/security/rootless/ | No change |
| Third-party report dated 2026-10-24: gVisor `systrap` "panics at the first exec" on WSL2 kernel 6.6, `--platform=kvm` works; gVisor requires Linux 5.6+; KVM platform best on bare metal | CONFIRMED | https://github.com/ChristopherDavenport/dax/pull/98 (comment of Oct 24, 2026) ; https://gvisor.dev/docs/user_guide/install/ ; https://gvisor.dev/docs/architecture_guide/platforms/ | No change |
| Windows Sandbox: one instance at a time, host-installed software unavailable, networking on by default, read-only mapped folders; Windows containers with process isolation on client Windows are for development and testing; WSL defaults (memory 50%, `nestedVirtualization` true, NAT) and mirrored-mode `localhost` | CONFIRMED | https://learn.microsoft.com/windows/security/application-security/application-isolation/windows-sandbox/ and its `.wsb` configuration page ; https://learn.microsoft.com/virtualization/windowscontainers/about/faq ; https://learn.microsoft.com/windows/wsl/wsl-config ; https://learn.microsoft.com/windows/wsl/networking | No change |
| llama.cpp server defaults `seed` -1, `temperature` 0.8, `cache_prompt` true with the nondeterminism warning, `/props` returns `model_path` and `build_info`; vLLM removed `guided_*` in v0.12.0; vLLM reproducible only on the same hardware and version | CONFIRMED | https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md (lines 521, 583, 597, 1006, 1013 on 2026-11-05) ; https://docs.vllm.ai/en/latest/features/structured_outputs.html ; https://docs.vllm.ai/en/latest/usage/reproducibility.html | No change |
| HumanEval executor quotes and design; SWE-bench Docker figures (120 GB, 16 GB, about 60 environment images, worker rule, cache levels); TestGenEval (68,647 tests, 1,210 pairs, 11 repos, 35.2%, CC-BY-NC, "hours to a full day"); ClassEval (100/410/33.1, MIT code, CC BY-NC 4.0 data); TestEval (210 programs, sixteen models) | CONFIRMED | https://raw.githubusercontent.com/openai/human-eval/master/human_eval/execution.py (lines 41-45, 170, 195-196, 231) ; https://www.swebench.com/SWE-bench/guides/docker_setup/ ; https://arxiv.org/abs/2410.00752 and the TestGenEval README ; ClassEval README ; https://arxiv.org/abs/2406.04531 | No change |
| PR-review benchmarks: Martian (50 PRs, 5 projects, 173 golden comments, F-beta 0.5-3.0, three judge models, top five identical); ReviewBench (219 PRs, 187 repos, 19 languages, 96.6%, post dated 2026-10-05, hosted judge); AACR-Bench (200 PRs, 2,145 comments, Apache-2.0); SWR-Bench (1000 PRs, about 90% agreement, F1 up to +43.67%) | CONFIRMED | Martian README (lines 35, 45, 91, 96) ; https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/ ("We use Claude Sonnet 5 as the LLM grader") ; AACR-Bench README and GitHub API license ; https://arxiv.org/abs/2509.01494 | No change to the figures |
| Martian Code Review Bench is MIT (draft: "not confirmed on the repo page [unverified]") | CONFIRMED | GitHub API `withmartian/code-review-benchmark` license MIT; README lines 4, 117, 209; LICENSE file present | `[unverified]` tag removed in section 7; removed from the unknowns list in risk 12 |
| promptfoo "is now part of OpenAI", remains MIT; acquisition March 2026 (draft: date from secondary sources) | CONFIRMED | promptfoo README line 23 ; https://www.promptfoo.dev/blog/promptfoo-joining-openai/ (dated March 9, 2026) | Date now cited to the company post; secondary-source tag removed |
| Langfuse MIT except `ee`, "Since January 2026 we're part of ClickHouse"; DeepEval invalid-JSON warning; Ragas `RAGAS_DO_NOT_TRACK`; OpenAI Evals MIT, dashboard pointer, Git LFS; lm-evaluation-harness "Over 60 standard academic benchmarks", `local-completions` | CONFIRMED | Langfuse README lines 70, 273 ; https://deepeval.com/guides/guides-using-custom-llms ; Ragas README line 183 ; OpenAI Evals README and LICENSE.md ; lm-evaluation-harness README lines 48, 608 | No change |
| OpenHands sandbox providers and `RUNTIME` values; SWE-ReX Modal/Fargate/Daytona (WIP); Firecracker needs read/write on `/dev/kvm`; nsjail mechanisms and "not an official Google product"; bubblewrap "not a complete, ready-made sandbox"; Pyodide limits; Docker Sandboxes free local use; Hugging Face `datasets` docs v4.8.4 | CONFIRMED | https://docs.openhands.dev/openhands/usage/sandboxes/overview ; SWE-ReX README ; Firecracker getting-started.md line 27 ; nsjail README lines 8-13, 343 ; bubblewrap README line 45 ; https://pyodide.org/en/stable/usage/wasm-constraints.html ; https://docs.docker.com/ai/sandboxes/ ; https://huggingface.co/docs/datasets/loading | No change |
| Wilson intervals, exact McNemar thresholds (6-0, 8-1, 10-2, 12-3, 13-4, 15-5) and zero-failure bounds (5.8%, 3.0%, 1.5%) | CONFIRMED | Recomputed 2026-11-05 with a Python script (Wilson z = 1.96; two-sided exact binomial; 1 - 0.05^(1/n)); every table cell matched | No change |
| Miller: clustered errors "over three times as large", correlations "between 0.3 and 0.7", five recommendations; Zheng "over 80% agreement"; Panickssery "linear correlation"; Shankar criteria drift | CONFIRMED | https://www.anthropic.com/research/statistical-approach-to-model-evals ; https://arxiv.org/abs/2306.05685 ; https://arxiv.org/abs/2404.13076 ; https://arxiv.org/abs/2404.12272 | No change |
| GitHub: self-hosted runners "should almost never be used for public repositories", "can be persistently compromised", just-in-time runners | CONFIRMED | https://docs.github.com/en/actions/reference/security/secure-use | No change |
| File citations: HANDOFF.md and planning notes | CONFIRMED | Workspace HANDOFF.md; planning notes | No change |
| pytest row: "License not checked [unverified]; 9.0.2 docs" | CORRECTED | https://pypi.org/pypi/pytest/json (9.2.0, 2026-10-27, MIT) ; https://docs.pytest.org/en/stable/changelog.html (9.2.0 is the top entry; 9.0.2 is dated 2025-12-06) | Section 1 table and Sources now say MIT, 9.2.0. The `approx` defaults quoted in section 9 were confirmed on the stable page |
| "coverage.py version not checked [unverified]" | CORRECTED | https://pypi.org/pypi/coverage/json (7.17.2, uploaded 2026-11-04, Apache-2.0, Python >= 3.11) | Section 2 stage 4 now carries the version and license; Sources entry added |
| Repository links for Ragas (`explodinggradients/ragas`) and DVC (`iterative/dvc`) | CORRECTED | GitHub API returns `full_name` `vibrantlabsai/ragas` and `treeverse/dvc` (both Apache-2.0) | Links and Sources updated to the current repositories |
| ReviewBench cited at a URL with the slug `2026-01-14` | CORRECTED | The page's canonical link is https://github.blog/ai-and-ml/github-copilot/reviewbench-an-open-benchmark-for-ai-code-review/ and its byline date is October 5, 2026 | URL replaced in sections 4 and 7 and in Sources |
| "Docker Desktop has no supported way to register `runsc`" stated as fact | CORRECTED | https://github.com/docker/desktop-feedback/issues/364 is a user-filed feature request (opened May 9, 2026, still open) whose wording is "does not appear to provide a supported, documented way"; no Docker reply | Bottom line 4 and the gVisor row now attribute the statement to the request |
| gVisor auto-download "is being dropped at the end of September 2026" | CORRECTED | https://gvisor.dev/docs/user_guide/install/ still reads "will be dropped at the end of September 2026", a date already past on 2026-11-05 | Risk 11 reworded: assume the auto-download is gone |
| Bottom line 2 lists five verdict classes | CORRECTED | Section 9 step 5 of the brief defines seven (`UNIT_MISSING` and `AMBIGUOUS` were missing) | Bottom line 2 now lists all seven |
| "HANDOFF.md lists Unity/Unreal/Godot samples, CAD-driven FEA/CFD and Blender/Substance pipelines" | CORRECTED | workspace HANDOFF.md also lists "physics/sim framework" | Contradiction 6 now lists all four candidates and notes which one can meet the headless-Linux criterion (marked as inference) |
| "With n=50 the paired test needs at least 6 net wins" | CORRECTED | Recomputed McNemar thresholds: 6 wins with 0 losses, 8 with 1; the threshold does not depend on n | Section 8 sentence reworded |
| Bubblewrap: "a sandboxed run was not attempted" | CORRECTED | Restated as a requirement | Bottom line 3 and the section 3 tables say no policy was tested |
| WSL integration state | REQUIREMENT | Docker's WSL docs say integration is on by default for the default distro | Bottom line 5 and options B1/C1 name the check |
| ReviewBench license | UNVERIFIABLE | The blog post says the dataset, rubric and judge are public but states no license; https://review-bench.ai returned no license text to a plain fetch | Tag kept in section 7 and risk 12 |
