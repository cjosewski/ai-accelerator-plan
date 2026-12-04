# PR review bot and test generator: APIs, prior art and loop design — research brief
_Feeds: SDD-14, SDD-15. Researched 2026-11-05. Status: fact-checked 2026-11-05 (see verification log)._

Related briefs, not repeated here: `evals-sandboxing.md` (sandbox choice, statistics, section 7 on review-bot evaluation), `finetuning.md` (section 5, SFT for test generation), `gateway-governance.md` (`interrupt()`, approval hashing, audit schema). Everything marked `PROPOSED` is a recommendation for Chad, not a decision. Hour figures marked `[estimate]` are this brief's own estimates.

## Bottom line

1. **GitHub write path: one `POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews` per run**, with `event: "COMMENT"`, a pinned `commit_id`, and `comments[]` anchored by `line`/`side` (`position` is "closing down"). The docs show `X-GitHub-Api-Version: 2026-03-10`. One request is one notification and sits far inside the secondary limit of 80 content-creating requests per minute and 500 per hour ([reviews API](https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28), [review comments API](https://docs.github.com/en/rest/pulls/comments?apiVersion=2026-03-10), [rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)).
2. **Check runs need a GitHub App; a token cannot create them.** "To create a check run, you must use a GitHub App", at most 50 annotations per request, 65,535 characters for `output.summary` ([checks API](https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28)). A fine-grained PAT with Pull requests: write can post reviews and with Commit statuses: write can set a status ([PAT permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)). `PROPOSED` v1: PAT + review + commit status; GitHub App documented as the enterprise path.
3. **Provider abstraction with two v1 adapters: GitHub (HANDOFF) and Gitea (on-prem; HANDOFF).** Gitea v28.3.0 exposes `POST /repos/{owner}/{repo}/pulls/{index}/reviews` with comments anchored by `old_position`/`new_position`, an event enum `APPROVED|PENDING|COMMENT|REQUEST_CHANGES|REQUEST_REVIEW`, commit statuses, and no checks API ([Gitea swagger v28.3.0](https://raw.githubusercontent.com/go-gitea/gitea/v28.3.0/templates/swagger/v1-swagger.generated.json)). GitLab self-managed and GHES 3.22 are mapped in this brief but not built.
4. **Every reviewer surveyed converges on the same pipeline: parallel finders, a verification pass, de-duplication and ranking, then post; none approves or blocks by default.** Claude Code Review: "A review never approves or blocks the pull request" ([docs](https://code.claude.com/docs/en/code-review)). Copilot: "By default, Copilot's reviews do not count toward required approvals" ([docs](https://docs.github.com/en/copilot/concepts/agents/code-review)). No page opened describes a human approval step *before* comments are posted; that gate is this project's differentiator.
5. **Noise is the documented failure mode.** In 31,073 CodeRabbit review/feedback pairs from 239 repositories, 36.4% were accepted and 56.3% rejected, mainly for false positives, redundancy or scope ([arXiv 2607.03316](https://arxiv.org/abs/2607.03316)). An industrial study of a PR-Agent-based tool found 73.8% of comments resolved but mean PR closure time rising from 5 h 52 min to 8 h 20 min ([arXiv 2412.18531](https://arxiv.org/abs/2412.18531)). The design needs a comment budget, a verification pass and a comments-per-clean-PR metric.
6. **PR-Agent is MIT (donated by Qodo; v0.49.0, 2026-10-25), has a Gitea provider and accepts OpenAI-compatible local endpoints**, but its own docs call local open-source models "not suitable for production-level code analysis tasks" ([LICENSE](https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/LICENSE), [repo](https://github.com/The-PR-Agent/pr-agent), [model docs](https://docs.pr-agent.ai/usage-guide/changing_a_model/)). It is a legal reference and a baseline candidate; the project's design still builds the bot on LangGraph sub-agents.
7. **Deterministic tools (`PROPOSED`): ruff 0.17.3 (MIT), bandit 1.9.4 (Apache-2.0), gitleaks 8.30.1 (MIT), Opengrep 1.33.1 (LGPL-2.1) with rules written for this project; all emit SARIF 2.1.0.** Do not ship Semgrep-maintained rules ("Vendors cannot use Semgrep-maintained rules in competing products or SaaS offerings", [Semgrep licensing](https://docs.semgrep.dev/licensing)). Exclude CodeQL: its CLI terms bar automated analysis of non-open-source code without a paid GitHub Advanced Security license ([CodeQL CLI license](https://raw.githubusercontent.com/github/codeql-cli-binaries/main/LICENSE.md)).
8. **Test-generation acceptance filters come from Meta's TestGen-LLM: builds, passes, passes on five of five runs, raises coverage** (75% built, 57% passed reliably, 25% raised coverage; [arXiv 2402.09171](https://arxiv.org/abs/2402.09171)). Add a mutant-kill filter (Meta's ACH, [arXiv 2501.12862](https://arxiv.org/abs/2501.12862)) and a tolerance check for numerical code. `qodo-cover` (cover-agent) is AGPL-3.0 and unmaintained since 2025-06-15 ([repo](https://github.com/qodo-ai/qodo-cover)); CoverUp (Apache-2.0) and Pynguin 0.48.0 (MIT) are the usable open references.
9. **Only pytest on Linux-runnable Python simulation code fits 30 h (`PROPOSED`).** Unity's manual license activation "doesn't support Unity Pro assigned seats, Unity Personal, or floating license subscriptions" ([Unity 6.6 manual](https://docs.unity.com/en-us/engine/current/manual/get-started/install-and-upgrade/licenses-and-activation/manual-license-activation/manual-activation-cmd-win)), so a CI container needs a Hub-generated license file plus account credentials, a serial, or a license server ([GameCI activation](https://game.ci/docs/github/activation/)), and an editor per container; Unreal's container images are development images governed by the Unreal Engine EULA ([Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-containers-in-unreal-engine)); Godot runs headless under MIT, but a 2026-10-26 forum report lists eight cases on Godot 4.7.2 where a headless run exits 0 despite a failure (for example a scene whose script does not parse), and a 2026-10-29 reply in the same thread reports GUT printing "All tests passed!" with exit 0 on Godot 4.5 and 4.6 while two of its scripts failed to load ([Godot forum](https://forum.godotengine.org/t/things-that-exit-0-in-godot-4-headless-even-though-they-failed-measured-reproducible/145990)).
10. **"Passes its evals" (`PROPOSED`): each project beats a named naive baseline on a frozen, paired set and has zero gate bypasses.** Smallest credible sets: 50–60 seeded defects plus 20 clean PRs for the bot; 40–60 held-out target modules for the generator, run as a 2 x 2 ablation (base or tuned model, one-shot or loop). Building those sets (6–8 h and 3–4 h `[estimate]`) has no workbook line.

## Findings

### 1. Version-control integration for the review bot

**GitHub App versus fine-grained token versus Actions.**

| Property | GitHub App | Fine-grained PAT | GitHub Actions workflow |
| --- | --- | --- | --- |
| Identity | Acts as the app; stays installed if the installer leaves; consumes no seat | Tied to a user; "automation could break if the user no longer has access" | Runs on repository events in a runner |
| Credentials | Installation token from `POST /app/installations/{id}/access_tokens` with a JWT; "will expire after 1 hour"; can be narrowed to repositories and permissions | Long-lived secret | `GITHUB_TOKEN`; on PRs from forks it "doesn't have write access to Check API nor Review API" (reviewdog README) |
| Webhooks | "built-in, centralized webhooks" | Per-repository webhook, configured by hand | Not needed; the event starts the job |
| Check runs | Yes | No | Through the REST API with the job's `GITHUB_TOKEN` `[unverified]`; annotations emitted by workflow logging commands are limited to 10 warning and 10 error per step (a reviewdog maintainer comment on [issue #411](https://github.com/reviewdog/reviewdog/issues/411#issuecomment-570893427), not GitHub documentation) |
| Primary rate limit | 5,000/h, scaling to 12,500; 15,000 on Enterprise Cloud | 5,000/h | 1,000/h per repository |
| Where the model runs | Wherever the app's server runs (the on-prem gateway) | Anywhere | In the runner; needs a self-hosted runner to stay on-prem |

Sources: [deciding when to build a GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), [checks API](https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28), [rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api), [reviewdog](https://github.com/reviewdog/reviewdog).

**Webhook events.** `pull_request` has 22 actions; the ones a reviewer needs are `opened`, `synchronize` (new commits), `reopened` and `ready_for_review`. Others in scope: `pull_request_review` (`submitted`, `edited`, `dismissed`), `pull_request_review_comment` (`created`, `edited`, `deleted`), `pull_request_review_thread` (`resolved`, `unresolved`), `issue_comment` (`created`, for an `@bot review` command) and `check_run` (`requested_action`, `rerequested`). All four pull-request events need read access to Pull requests. Deliveries carry `X-GitHub-Event`, `X-GitHub-Delivery` (a GUID, usable as an idempotency key) and `X-Hub-Signature-256` (HMAC-SHA256 of the body); payloads are capped at 25 MB ([webhook events](https://docs.github.com/en/webhooks/webhook-events-and-payloads)).

**REST calls** (GitHub.com; GHES documents the same paths under `http(s)://HOSTNAME/api/v3`, [GHES REST docs](https://docs.github.com/en/enterprise-server@3.22/rest/pulls/reviews)).

| Purpose | Call | Notes |
| --- | --- | --- |
| Post a review with inline comments | `POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews` | Body: `commit_id`, `body`, `event` (`APPROVE`, `REQUEST_CHANGES`, `COMMENT`), `comments[]` with `path`, `body`, `line`, `side`, `start_line`, `start_side`. Omitting `event` leaves the review `PENDING`. "This endpoint triggers notifications." 422 means validation failed "or the endpoint has been spammed" |
| Submit or delete a pending review | `POST .../reviews/{review_id}/events`; `DELETE .../reviews/{review_id}` | Submitted reviews cannot be deleted; they can be dismissed (`PUT .../dismissals`) |
| Single inline comment or reply | `POST /repos/{owner}/{repo}/pulls/{pull_number}/comments` | `commit_id`, `path` and `line` required; `subject_type` is `line` or `file`; `in_reply_to` for replies; multi-line needs `start_line` and `start_side`; "The position parameter is closing down" |
| Check run | `POST /repos/{owner}/{repo}/check-runs` | GitHub App only; 50 annotations per request, more by repeated update calls (appended); `annotation_level` is `notice`, `warning` or `failure`; `message` and `raw_details` up to 64 KB; at most three `actions`, which raise `check_run.requested_action` |
| Commit status | `POST /repos/{owner}/{repo}/statuses/{sha}` | Works with a PAT (Commit statuses: write) |

Sources: [reviews](https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28), [review comments](https://docs.github.com/en/rest/pulls/comments?apiVersion=2026-03-10), [checks](https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28), [PAT permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens).

**Suggestions.** A suggested change is a review comment whose body holds a `suggestion` fenced block; applying one or a batch "creates a single commit on the compare branch", with the suggestion's author as co-author ([incorporating feedback](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request), [reviewing proposed changes](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)). The exact fence rules were not shown in full on the pages opened `[unverified]`. Consequence: a suggestion becomes a commit only when a person clicks; the bot itself never pushes.

**Constraint that shapes the output stage.** Inline comments attach only to lines inside the diff. reviewdog's `github-pr-review` reporter cannot post comments outside the diff and falls back to check annotations ([reviewdog](https://github.com/reviewdog/reviewdog)). The bot must validate every `(path, line, side)` against the parsed diff before the approval gate and move unanchorable findings into the review body.

**Rate limits.** Primary limits are in the first table. Secondary limits: 100 concurrent requests, 900 points per minute per REST endpoint (reads 1 point, writes 5), 80 content-generating requests per minute and 500 per hour ([rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)). Posting N findings as N separate comment calls spends N content-creating requests and N notifications; one review call spends one.

**Self-hosted systems.**

| System (current release) | Review write | Inline anchor | Suggestions | Status surface | Webhook and signature |
| --- | --- | --- | --- | --- | --- |
| GitHub Enterprise Server 3.22 (2026-09-08; 3.19 to 3.22 supported) | Same as GitHub.com under `/api/v3` | `line` / `side` | As GitHub.com | Check runs (App) or commit status | As GitHub.com `[unverified for 3.22 specifically]` |
| GitLab self-managed | `POST /projects/:id/merge_requests/:merge_request_iid/discussions`, one call per thread | `position[base_sha]`, `[head_sha]`, `[start_sha]` (from `GET .../versions`), `position_type=text`, `new_path`, `old_path`, `new_line` or `old_line` | `suggestion:-0+0` fenced block; up to 100 lines above and below | Not opened | `X-Gitlab-Event: Merge Request Hook`; `object_attributes.action` in `open`, `update`, `reopen`, …; `oldrev` present only when code changed; a signing token gives HMAC-SHA256 in `webhook-signature`, the legacy secret travels in `X-Gitlab-Token`; a webhook is disabled after 4 consecutive failures and permanently after 40 |
| Gitea v28.3.0 (2026-11-01) | `POST /repos/{owner}/{repo}/pulls/{index}/reviews` (`body`, `commit_id`, `event`, `comments[]`); submit a pending one with `POST .../reviews/{id}` | `path`, `old_position`, `new_position` ("if comment to new file line or 0") | Not supported by the service according to reviewdog's suggestion table (`gitea-pr-review`: "The reporter service itself doesn't support the code suggestion feature"); not checked against Gitea itself `[unverified]` | `POST /repos/{owner}/{repo}/statuses/{sha}` (`pending`, `success`, `error`, `failure`, `warning`, `skipped`); no check-run path in the spec | Events `pull_request`, `pull_request_sync`, `pull_request_comment`, `pull_request_review_*`; `X-Gitea-Signature` (hex HMAC-SHA256) plus GitHub-compatible `X-GitHub-Event` and `X-Hub-Signature-256` |
| Forgejo v17.0.1 | Same review paths as Gitea, plus `.../reviews/{id}/comments/{comment}`; base `/api/v1`; spec at `/swagger.v1.json` | Assumed as Gitea `[unverified]` | `[unverified]` | `.../statuses/{sha}` | Not opened `[unverified]` |

Sources: [GHES releases](https://docs.github.com/en/enterprise-server@latest/admin/all-releases), [GitLab discussions API](https://docs.gitlab.com/api/discussions/), [GitLab suggestions](https://docs.gitlab.com/user/project/merge_requests/reviews/suggestions/), [GitLab webhook events](https://docs.gitlab.com/user/project/integrations/webhook_events/), [GitLab webhooks](https://docs.gitlab.com/user/project/integrations/webhooks/), [Gitea swagger v28.3.0](https://raw.githubusercontent.com/go-gitea/gitea/v28.3.0/templates/swagger/v1-swagger.generated.json), [Gitea webhooks](https://docs.gitea.com/usage/webhooks), [Forgejo API usage](https://forgejo.org/docs/latest/user/api-usage/), [Forgejo swagger template](https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/templates/swagger/v1_json.tmpl).

A self-hosted forge's version is to be confirmed at setup.

**Provider abstraction (`PROPOSED`).** Six operations cover all four systems:

| Operation | GitHub / GHES | Gitea / Forgejo | GitLab |
| --- | --- | --- | --- |
| `verify_and_parse(headers, body) -> ReviewTrigger` | `X-Hub-Signature-256`, `X-GitHub-Event` | `X-Gitea-Signature`, `X-Gitea-Event-Type` | `webhook-signature`, `X-Gitlab-Event` |
| `get_change(ref) -> ChangeSet` (base SHA, head SHA, files, unified diff) | pulls and files endpoints | `GET .../pulls/{index}.{diffType}`, `.../pulls/{index}/files` | `GET .../versions` plus changes |
| `get_file(path, sha)` | contents API or a local clone | same | same |
| `post_review(head_sha, summary, comments[]) -> ids` | one reviews call | one reviews call | one discussion per comment |
| `set_status(sha, state, context, url)` | commit status (or a check run with an App) | commit status | commit status |
| `capabilities()` | suggestions, multi-line, checks | none of those confirmed; suggestions reported as unsupported (reviewdog table), so a `suggestion` must degrade to a plain code block in the comment body | suggestions, multi-line |

The internal comment model stores `(path, side, line, start_line?)` in new-file or old-file line numbers; each adapter converts (GitHub `line`/`side`; Gitea `new_position`/`old_position`; GitLab `new_line`/`old_line` plus three SHAs). Client library: plain `httpx` against the handful of endpoints above keeps the adapters symmetrical and easy to record. Alternatives: `githubkit` 0.17.0 (MIT), `PyGithub` 2.10.0 (LGPL-3.0), `python-gitlab` 8.6.0 ([PyPI githubkit](https://pypi.org/pypi/githubkit/json), [PyGithub repo](https://github.com/PyGithub/PyGithub), [python-gitlab repo](https://github.com/python-gitlab/python-gitlab)).

**Local development and test strategy (`PROPOSED`).**

- A sandbox repository per provider (for example `aia-pr-review-sandbox` on GitHub and a new repository on a self-hosted Git forge) holding fixture pull requests: one branch per seeded-defect case and a set of clean PRs. The same fixtures are the eval set (Finding 8).
- Recorded webhook deliveries stored as body plus headers, with signatures recomputed in the test from a test secret; contract tests feed them to `verify_and_parse`.
- Recorded HTTP for provider calls with `vcrpy` 9.4.2 (MIT, [repo](https://github.com/kevin1024/vcrpy)); an in-memory `FakeProvider` for graph tests so no LangGraph test touches the network.
- A dry-run mode that renders the approved review to a file instead of calling `post_review`; it doubles as the demo fallback.
- Trigger in v1: a CLI or gateway API call `review <pr-url>`; the webhook handler ships but is exercised by fixtures. GitHub.com cannot reach a machine behind NAT without a relay such as `smee-client` 4.4.3 (ISC, [repo](https://github.com/probot/smee-client)), which depends on a hosted third party; a self-hosted Gitea can deliver webhooks directly, which is the on-prem demonstration.

### 2. Prior art (state in November 2026)

| Tool | License / delivery | Architecture as documented | Write behavior | Self-hosted or local models |
| --- | --- | --- | --- | --- |
| PR-Agent v0.49.0 (2026-10-25) | MIT; "Qodo has donated PR-Agent to the open-source community"; now `The-PR-Agent/pr-agent`, "in the process of being donated to an open-source foundation" | Separate tools (`/describe`, `/review`, `/improve`, `/ask`), each a prompt over the compressed diff rather than a multi-agent graph `[characterization, unverified today]`; a PR compression strategy for large diffs; `/improve` self-reflection: a second call scores each suggestion 0 to 10, drops zeros, filters below `suggestions_score_threshold` | Posts comments and suggestions | Providers: GitHub, GitLab, Bitbucket, Azure DevOps, Gitea. Ollama and OpenAI-compatible `api_base`; docs warn that local open models are "not suitable for production-level code analysis tasks" and that Ollama's default 2,048-token context is too small |
| Claude Code Review (managed) | Team and Enterprise plans; GitHub including GHES; runs on Anthropic infrastructure | Four stages: Find (several agents in parallel), Verify ("filters out false positives"), Rank (de-duplicate, order by severity), Post | Inline comments, a summary and a check run that "doesn't conclude as a failure"; "never approves or blocks"; read-only repository access, "doesn't push commits"; reads `REVIEW.md` from the base branch, "never from the pull request's own changes" | Not on-prem: "Reviews don't run in self-hosted environments" |
| `anthropics/claude-code-action` v1 | MIT action; needs an API key or cloud credentials | Claude Code in a CI runner; triggers limited to users with write access; strips HTML comments and invisible characters from input | Commits to a new branch and links to the PR creation page: "the user must click the link and create the PR themselves" | Own runners; hosted model |
| Copilot code review | GitHub product; priced in AI credits (about $0.25 Lite, $1.50 Balanced, $10 Max per review) | Agentic "full project context gathering" on Actions runners; MCP servers | Reviews do not count toward required approvals by default; an approving review can be enabled in settings (the review type posted by default is not stated on the page `[unverified]`); fixes are handed to the cloud agent, which opens a new PR; reads instructions from the PR head branch | GHES availability not stated on the page `[unverified]` |
| CodeRabbit | Commercial; self-hosted for Enterprise "with 500 or more user seats" | Repository cloned into a sandbox; "50+ static analyzers, linters and SAST tools" (Ruff, Semgrep, OpenGrep, ast-grep, TruffleHog, Betterleaks, Clang-Tidy, …); agentic exploration; separate Review and Verification agents; a learnings memory | Posts review comments; fixes and generated tests are triggered by a PR comment or a checkbox | Self-hosted container for GHES, GitLab self-managed, Azure DevOps, Bitbucket Data Center; bring-your-own model |
| Greptile | Commercial | "builds a graph of your entire repository"; learns from reactions and replies | PR comments with suggested fixes; "Fix with your Agent" hands the fix to a coding agent | Docker Compose, Kubernetes, air-gapped; GHES, GitLab self-managed, Bitbucket Data Center, Gitea; custom LLMs |
| Graphite Agent (formerly Diamond) | Commercial; Graphite agreed to be acquired by Cursor on 2025-12-19 `[unverified, press only]` | "Focuses on real bugs"; whole-codebase context; learns from feedback; an acceptance-rate dashboard | Comments with fix suggestions; approval behavior not stated | GitHub and GHES appear in the docs sidebar; nothing on-prem stated |
| Sourcery v1.46.0 | Commercial service; MIT client repository | Reviews on open and on push; review rules; skips drafts and oversized diffs | PR summary, reviewer's guide, inline comments with one-click apply, a status check that can gate merges (not on GitLab) | GHES and self-hosted GitLab quickstarts; a "Bring your own LLM" page exists (not opened) |
| reviewdog v0.21.2 (2026-09-18) | MIT | Not an LLM reviewer: turns linter output (errorformat, rdjson, checkstyle, SARIF 2.1.0, diff) into review comments; filter modes `added`, `diff_context`, `file`, `nofilter` | Reporters for GitHub checks and reviews, GitLab MR discussions, Gitea PR review, Gerrit, Bitbucket; suggestions on `github-pr-review` and `gitlab-mr-discussion` | Fully self-hosted |
| Kodus (`kodus-ai`) | AGPL-3.0 plus an enterprise license for `ee/` code | Not opened | Not opened | Self-hosted release `selfhosted-2.2.9` (2026-11-03) |

Sources: [PR-Agent repo](https://github.com/The-PR-Agent/pr-agent), [PR-Agent LICENSE](https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/LICENSE), [self-reflection](https://docs.pr-agent.ai/core-abilities/self_reflection/), [changing a model](https://docs.pr-agent.ai/usage-guide/changing_a_model/), [Gitea install](https://docs.pr-agent.ai/installation/gitea/), [Claude Code Review](https://code.claude.com/docs/en/code-review), [claude-code-action security](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md), [Copilot code review](https://docs.github.com/en/copilot/concepts/agents/code-review), [CodeRabbit architecture](https://docs.coderabbit.ai/overview/architecture), [CodeRabbit tools](https://docs.coderabbit.ai/tools/list), [CodeRabbit self-hosted](https://docs.coderabbit.ai/self-hosted/github), [Greptile](https://www.greptile.com/docs/introduction), [Graphite AI reviews](https://graphite.com/docs/ai-reviews), [Fortune on the acquisition](https://www.fortune.com/2025/12/19/cursor-ai-coding-startup-graphite-competition-heats-up), [Sourcery](https://docs.sourcery.ai/Code-Review/), [reviewdog](https://github.com/reviewdog/reviewdog), [Kodus license](https://github.com/kodustech/kodus-ai/blob/main/license.md). Releases and licenses not otherwise linked were read from the GitHub REST API (`repos/{owner}/{repo}` and `.../releases/latest`) on 2026-11-05.

**Known failure modes, with evidence.**

| Failure mode | Evidence | Design response |
| --- | --- | --- |
| Most comments are not acted on | CodeRabbit in the wild: 36.4% accepted, 7.3% discussed, 56.3% rejected, mainly for invalid suggestions (false positives, redundant, out of scope) and misalignment with developer intent ([arXiv 2607.03316](https://arxiv.org/abs/2607.03316)) | Verification pass; per-PR comment budget; severity floor; measure comments on clean PRs |
| Review slows delivery | PR-Agent-based tool, about 238 practitioners: 73.8% of comments resolved, but mean closure time went from 5 h 52 min to 8 h 20 min; "faulty reviews, unnecessary corrections, and irrelevant comments" ([arXiv 2412.18531](https://arxiv.org/abs/2412.18531)) | Batch approval on one screen; record time-to-approve in the audit trail |
| A single pass misses issues | SWR-Bench (1,000 verified PRs): multi-review aggregation raised F1 by up to 43.67%; tools are "more adept at detecting functional errors" ([arXiv 2509.01494](https://arxiv.org/abs/2509.01494)) | Several specialist passes plus aggregation is supported by data, not only by the design choice |
| Prompt injection through PR content | "External contributors may include hidden instructions through HTML comments, invisible characters, hidden attributes"; "new bypass techniques may emerge" ([claude-code-action security](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md)) | Treat the diff, PR text and repository files as data; read the bot's own rules from the base branch; give reviewers no write tools |
| Vendors say it themselves | "Copilot is not guaranteed to spot all problems"; "A review with no findings doesn't mean your code is error-free or secure" | The posted summary states what was and was not checked |
| Local models are weaker reviewers | PR-Agent docs (statement dated January 2025): most open-source models "face challenges with these complex tasks" | Let deterministic tools carry precision; use the model to explain, rank and verify; route non-sensitive work by policy |

**How write actions are treated.** Posting comments is automatic in every tool above. Changing code is always started by a person: a suggestion someone applies, a "fix" button, a comment command, or a new branch the person turns into a PR. No tool pushes to the PR branch unprompted, and none blocks a merge by default (Sourcery's status check can be configured to gate). Holding the comments themselves for human approval, as HANDOFF.md and the gateway require, is stricter than all of them.

### 3. LangGraph shapes for the bot

Library facts used here ([Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api), [nodes](https://docs.langchain.com/oss/python/langgraph/graph-api-nodes), [fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance); version, `interrupt()` and checkpointer details are in `gateway-governance.md`):

- A node with several outgoing edges fans out; "destinations on those edges run in parallel in the next super-step".
- A state key written by more than one branch needs a reducer such as `Annotated[list, operator.add]`; without one an update overwrites.
- `Send` runs "the same node once per item" when the number of branches is only known at run time.
- Checkpoints are written "at super-step boundaries, not mid-function"; after an interrupt or retry "the affected node runs again from the start of its function".
- `RetryPolicy` defaults: 3 attempts, 0.5 s initial interval, factor 2.0, jitter on. An `error_handler` runs after retries are exhausted and can return a `Command`. Node timeouts apply to async nodes only (`langgraph>=1.2`).
- Not stated on the pages opened: whether writes from parallel siblings that succeeded are kept when one branch fails `[unverified]`.
- The current multi-agent docs do not mention `langgraph-supervisor` (`gateway-governance.md:78`).

| Shape | How it maps | For | Against |
| --- | --- | --- | --- |
| Sequential | A chain: style, security, logic, standards | Simplest; one model call at a time suits a single local model | Slowest wall clock; later reviewers see earlier findings unless state is hidden from them |
| Static fan-out and fan-in | `context -> {style, security, logic, standards} -> aggregate` | The four reviewers are fixed, so no router is needed; each branch is audited on its own; matches the Find, Verify, Rank, Post pattern in Finding 2 | Needs reducers; parallel calls only help if the model server accepts concurrent requests |
| Supervisor | An LLM router chooses the next specialist with `Command(goto=...)` | Flexible when the set of specialists is open-ended | An extra model call per hop; a reviewer can be skipped, so coverage is non-deterministic and harder to audit and evaluate |
| Dynamic fan-out with `Send` | One reviewer instance per file or hunk | Keeps each prompt inside a small local context window | More calls; cross-file defects need a separate pass |

**Reference shape (`PROPOSED`):**

```
ingest -> build_context -> [style | security | logic | standards] -> aggregate -> verify -> budget
       -> approval (interrupt) -> post -> finalize
```

- `ingest`: provider `get_change`, pin `head_sha`, parse the diff, refuse oversized changes with a stated reason.
- `build_context`: run the deterministic tools once (Finding 4) and normalize their output to findings; call the shared retrieval core for surrounding code; call the standards-check hook (SDD-08).
- Reviewers: each receives the diff, its slice of context and the tool findings in its lane, and returns structured findings only. The standards reviewer wraps the hook's deterministic results and uses the model to explain them; the model must not be the only source of a units or design-code finding.
- `aggregate`: drop findings that do not anchor to a diff line, merge duplicates by `(path, line range, category)` and near-identical text, keep the provenance of every merged finding.
- `verify`: one model call per surviving model-origin finding ("is this supported by the code shown; cite the lines"), the pattern behind Claude Code Review's Verify stage and PR-Agent's self-reflection. Deterministic findings skip it.
- `budget`: a severity floor and a cap on comments per PR; overflow goes into the summary.
- `approval`: `interrupt()` with the whole batch. The human approves, edits or rejects each comment and the summary. The approval is bound to a hash of the exact payload to be sent (`gateway-governance.md`, bottom line 7).
- `post`: a separate node after the approval node, because a resumed node re-runs from its first line. It checks that `head_sha` is still the PR head (otherwise it marks the review stale and stops), calls `post_review` once, stores the returned ids, and is idempotent on `(pr, head_sha, payload_hash)`.

**State schema (a sketch for the SDD author, not a design).**

```python
class Finding(TypedDict):
    id: str
    source: Literal["style", "security", "logic", "standards", "tool"]
    tool: str | None          # "ruff", "bandit", "opengrep", "gitleaks", "standards-hook"
    rule_id: str | None       # "E501", "B602", ...
    path: str
    side: Literal["LEFT", "RIGHT"]
    line: int
    start_line: int | None
    severity: Literal["blocker", "major", "minor", "nit"]
    category: str
    message: str
    suggestion: str | None
    evidence: list[str]
    confidence: float

class ReviewState(TypedDict):
    run_id: str
    provider: str; repo: str; pr: int
    base_sha: str; head_sha: str; diff_sha256: str
    files: list[ChangedFile]
    context: dict                                      # tool output, retrieved chunks, standards hits
    findings: Annotated[list[Finding], operator.add]   # written by the parallel reviewers
    dropped: Annotated[list[Dropped], operator.add]    # finding id, stage, reason
    proposed: ReviewPayload | None
    payload_sha256: str | None
    decision: ApprovalDecision | None                  # per-comment approve / edit / reject, approver, time
    posted: PostedReview | None
    errors: Annotated[list[str], operator.add]
```

**Where the human gate sits.**

| Option | Mechanism | Trade-off |
| --- | --- | --- |
| Batch approval in the gateway | One `interrupt()` listing every comment; a decision per comment | One screen per PR; identical for every provider; needs the approvals API from SDD-10 and a surface (Werd is Cut-first, so a CLI or minimal web page must exist) |
| Provider-native pending review | Create the review without `event` so it stays `PENDING` ("only visible to you"); the human edits and submits it in the GitHub or Gitea UI | No approval UI to build. But creating the pending review is already a provider write before approval, it is visible only to the token's own account (so it needs the reviewer's personal token, not a bot identity), and edits happen outside the audit trail |
| Per-comment interrupts | One interrupt per finding | Finest control; too many prompts, which is the noise failure mode in another form |

**What to audit per sub-agent** (one event each, hash-chained by the gateway): run id and node name; model id, endpoint and the routing decision; prompt template version and SHA-256 of the rendered prompt; SHA-256 of the inputs (diff, context slice); for deterministic tools the tool name, version, rule-set hash and exit status; the raw structured output; token counts and latency; every finding dropped at `aggregate`, `verify` or `budget`, with the reason; the proposed payload hash; approver identity, per-comment decisions and edits; the provider's response ids and HTTP status. Bodies go to the retention-controlled payload table and hashes into the chain (`gateway-governance.md`, bottom line 5).

### 4. Deterministic tools to pair with the LLM reviewers

| Tool (version, date) | License | Scope | SARIF | Fit |
| --- | --- | --- | --- | --- |
| ruff 0.17.3 (2026-10-27) | MIT | Python lint and format | `--output-format sarif` (also `rdjson`, `gitlab`, `github`) | Style lane for Python corpora |
| bandit 1.9.4 (2026-02-25) | Apache-2.0 | Python security patterns | `sarif` formatter behind the `bandit[sarif]` extra (`sarif-om`, `jschema-to-python`) | Security lane for Python |
| Semgrep CE 1.183.0 (2026-10-29) | Engine LGPL-2.1; Semgrep-maintained rules under Semgrep Rules License v1.0 | Multi-language pattern rules | Yes | Engine usable; the maintained rules are "available only for internal business use" and "Vendors cannot use Semgrep-maintained rules in competing products or SaaS offerings" |
| Opengrep 1.33.1 (2026-10-29) | LGPL-2.1 | Fork of Semgrep v1.100.0, backed by Aikido, Amplify, Endor Labs, Kodem and Orca Security, "created when Semgrep moved critical features behind a commercial licence"; existing rules "work unchanged"; intrafile taint; Windows binary | Yes, with a `matchBasedId/v1` fingerprint | Pattern engine for custom rules (units, banned APIs, design-code references) |
| CodeQL CLI 2.27.4 (2026-11-02) | Queries MIT; CLI under GitHub CodeQL Terms | Deep dataflow analysis | Yes | Excluded: database generation "for or during automated analysis, CI, or CD" is allowed only for open-source codebases hosted on GitHub.com unless covered by a paid GitHub Advanced Security license |
| gitleaks 8.30.1 (2026-03-21) | MIT | Secrets (`gitleaks git`, `gitleaks dir`) | `--report-format sarif` | Secrets lane |
| TruffleHog 3.99.8 (2026-11-02) | AGPL-3.0 | Secrets, with credential verification `[unverified today]` | Not checked | Avoid bundling (AGPL) |
| detect-secrets 1.5.0 (2024-05-06) | Apache-2.0 | Secrets with a baseline file | Not checked | Stale release; fallback only |

Sources: [ruff configuration doc at tag 0.17.3](https://raw.githubusercontent.com/astral-sh/ruff/0.17.3/docs/configuration.md), [bandit setup.cfg at 1.9.4](https://raw.githubusercontent.com/PyCQA/bandit/1.9.4/setup.cfg), [Semgrep licensing](https://docs.semgrep.dev/licensing), [Semgrep announcement of 2024-12-13](https://semgrep.dev/blog/2024/important-updates-to-semgrep-oss/), [Opengrep](https://github.com/opengrep/opengrep), [CodeQL CLI license](https://raw.githubusercontent.com/github/codeql-cli-binaries/main/LICENSE.md), [gitleaks README at v8.30.1](https://raw.githubusercontent.com/gitleaks/gitleaks/v8.30.1/README.md), GitHub REST API metadata for versions and SPDX ids.

**Semgrep history in one line.** On 2024-12-13 Semgrep renamed Semgrep OSS to Community Edition, moved its maintained rules to the Semgrep Rules License v1.0 (limited to "internal, non-competing, and non-SaaS contexts") and moved some JSON and SARIF fields and the remaining experimental features into the logged-in commercial engine ([announcement](https://semgrep.dev/blog/2024/important-updates-to-semgrep-oss/)). Opengrep is the response. A buyer running the maintained rules internally is within the license; a consultant shipping them inside a delivered product is the case the license restricts. Rules written for this project avoid the question.

**SARIF as the aggregation format.** GitHub code scanning accepts only SARIF 2.1.0, at most 10 MB gzip-compressed, 20 runs per file and 25,000 results per run (the top 5,000 kept), and uses `partialFingerprints` to recognize the same result across runs ([GitHub SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)). reviewdog also accepts SARIF 2.1.0 and its documentation notes that paths must resolve to files in the workspace ([reviewdog](https://github.com/reviewdog/reviewdog)). `PROPOSED`: each tool writes SARIF into the run's work directory; one normalizer turns `runs[].results[]` into `Finding` records (rule id, level, path, region, fingerprint) and filters to changed lines; the raw SARIF files are stored as audit payloads. `microsoft/sarif-tools` 3.0.5 (MIT) exists for merging and diffing; `sarif-om` on PyPI dates from 2019.

**Why pair at all.** An industrial study at Tencent found 328 of 433 static-analysis alarms were false positives and that hybrid LLM plus static-analysis techniques "eliminate 94-98% of false positives with high recall" at $0.0011 to $0.12 per alarm ([arXiv 2601.18844](https://arxiv.org/abs/2601.18844)). That supports the division of labor proposed here: tools find, the model triages and explains. CodeRabbit runs 50+ analyzers before its agents for the same reason.

**Coverage against the AEC corpus.** ruff and bandit cover Python only. `corpora-aec.md` proposes a pure-Python primary corpus (Blueprints, MIT; backup structuralcodes, Apache-2.0), which this tool set covers fully. If the Gate 1 decision adds C# add-ins, AutoLISP or Dynamo graphs, those get no linter from this set; Opengrep rules and the standards-check hook would be the only deterministic coverage there.

### 5. Test-generation prior art

| Work | What it is | License / status | What to take |
| --- | --- | --- | --- |
| TestGen-LLM (Meta, 2024) | Extends existing test classes; candidates pass filters in order: builds; passes on first execution; "a test that does not pass on every one of five executions is deemed flaky"; "Any test that does not improve coverage is also discarded". Default temperature zero. 75% built, 57% passed reliably, 25% raised coverage; 11.5% of classes improved; 73% of recommendations accepted by engineers | Paper only | The filter chain, and the principle that only filtered candidates reach a human, each documenting its own coverage gain |
| ACH (Meta, 2025) | Mutation-guided: generate a few targeted faults the current tests miss, then tests that kill them. 10,795 Kotlin classes, 9,095 mutants, 571 tests; equivalent-mutant detector precision 0.79 and recall 0.47, rising to 0.95 and 0.96 with pre-processing; 73% of tests accepted | Paper only | A mutant-kill filter is what separates a test that executes code from one that checks it |
| qodo-cover (cover-agent) 0.3.10 (2025-05-21) | Open implementation of the TestGen-LLM idea: test runner, coverage parser (Cobertura XML), prompt builder, AI caller, `--max-iterations` | AGPL-3.0; "This repository is no longer maintained" (2025-06-15) | Reference for structure only; do not vendor |
| CoverUp | Python and pytest; measures coverage with SlipCover, prompts for uncovered code, re-prompts on failure, reruns new tests to detect flakiness, keeps tests that pass alone and raise coverage, isolation through `pytest-cleanslate`; recommends running in Docker | Apache-2.0 | Closest open design to SDD-15's loop; its model back ends listed are OpenAI, Anthropic and Bedrock, so the caller would need adapting |
| ChatUniTest | Java and Maven generate, validate, repair framework that also re-implements other papers' strategies as phase types (TestPilot, CoverUp, HITS, MuTAP, TELPA, …) | No license file detected in the repository | A reading list of loop variants; Java only |
| Pynguin 0.48.0 (2026-10-15) | Search-based generator for Python that emits pytest | MIT (LGPL until 0.29.0); requires Python 3.10, support for 3.11 to 3.15 "experimental"; recommends an isolated container | A non-LLM baseline for coverage; weak on numerical libraries (not verified here) |
| Hypothesis ghostwriter (Hypothesis 6.170.14) | `hypothesis write` scaffolds property tests: `--roundtrip`, `--equivalent`, `--idempotent`, `--binary-op`; `ufunc()` checks NumPy broadcasting and dtype casting; output is "a starting point", and where no property is found it only checks "no error on valid input" | MPL-2.0; ghostwriter output is CC0 | A deterministic scaffold the model can fill in; a second non-LLM baseline |
| mutmut 3.8.1 / cosmic-ray 8.7.0 | Mutation testing for Python | BSD-3-Clause / MIT | mutmut "must be run on a system with fork support" (WSL is fine), supports `mutate_only_covered_lines`, a `type_check_command` filter and `mutmut export-cicd-stats`; it mutates code inside functions only |

Sources: [arXiv 2402.09171](https://arxiv.org/abs/2402.09171) and [its HTML body](https://arxiv.org/html/2402.09171), [arXiv 2501.12862](https://arxiv.org/abs/2501.12862), [qodo-cover](https://github.com/qodo-ai/qodo-cover), [CoverUp](https://github.com/plasma-umass/coverup), [ChatUniTest](https://github.com/ZJU-ACES-ISE/ChatUniTest), [Pynguin](https://github.com/se2p/pynguin), [Hypothesis ghostwriter](https://hypothesis.readthedocs.io/en/latest/reference/integrations.html), [mutmut](https://github.com/boxed/mutmut).

**The oracle problem in numerical and simulation code.** A systematic review of 62 studies names the difficulty of determining correct expected outputs as an inherent obstacle in testing scientific software ([Kanewala and Bieman, arXiv 1804.01954](https://arxiv.org/abs/1804.01954)). Three oracles are available to a generator:

| Oracle | Assertion form | Strength | Weakness |
| --- | --- | --- | --- |
| Regression (run the reference code, record the value) | `pytest.approx` or `numpy.testing.assert_allclose` on recorded values | Always available; cheap | Locks in whatever the code does today, bugs included; values may differ across BLAS builds and CPU architectures |
| Property | Hypothesis `@given` over input ranges: output shape and finiteness, bounds, monotonicity | Explores inputs; shrinks failures | Needs a property; default checks are weak |
| Metamorphic | Relate two runs: halving the time step moves the result toward a reference at the method's order; conserved quantities stay within tolerance; translating, rotating or permuting inputs transforms outputs accordingly; scaling units scales results; zero forcing gives a steady state | Checks physics without a known answer, which fits physical behaviour as the M&S ground truth | Relations are per-model knowledge; the list here is general domain practice, not taken from one source |

**Tolerance-aware assertions.** `pytest.approx` defaults to a relative tolerance of 1e-6 and an absolute tolerance of 1e-12; with both given, "the numbers will be considered equal if either tolerance is met"; NaN is unequal to everything unless `nan_ok=True`; ordering comparisons raise `TypeError` ([pytest reference](https://docs.pytest.org/en/stable/reference/reference.html)). `numpy.testing.assert_allclose(actual, desired, rtol=1e-07, atol=0, equal_nan=True)` compares against `atol + rtol * abs(desired)` and does not broadcast, except that a scalar is compared against every element of an array unless `strict=True` ([NumPy 2.5 manual](https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html)). Two failure directions matter: a bare `==` on floats is flaky, and a tolerance loose enough to pass anything checks nothing. The first is caught statically; the second only by the mutant-kill filter.

**Flaky-test detection and seed control.** pytest's own list of causes: uncontrolled system state, order dependence, and "Overly strict assertions can cause problems with floating point comparison as well as timing issues"; it points to `pytest-rerunfailures`, `pytest-flakefinder` and `pytest-randomly` ([pytest flaky tests](https://docs.pytest.org/en/stable/explanation/flaky.html)). Current releases: pytest 9.2.0 (MIT), pytest-randomly 5.0.0 (MIT), pytest-rerunfailures 16.7 (MPL-2.0), pytest-timeout 2.4.0 (MIT), pytest-cov 7.1.0 (MIT), coverage.py 7.17.2 (Apache-2.0) (PyPI JSON and GitHub API, 2026-11-05). Hypothesis's built-in `ci` profile, active when `CI` is set, uses `derandomize=True`, `deadline=None`, `database=None`, `print_blob=True`; `--hypothesis-seed` or `@seed` fixes a seed ([Hypothesis API reference](https://hypothesis.readthedocs.io/en/latest/reference/api.html)). For generated tests: reject unseeded `random` or `numpy.random` calls statically, require an explicit `default_rng(<int>)`, run each candidate five times (TestGen-LLM's threshold) with at least two different test orders, and treat any disagreement as flaky.

### 6. Test frameworks and headless execution by ecosystem

| Ecosystem | Framework (version) | Headless command | Licensing and container cost | Feasible in 30 h? |
| --- | --- | --- | --- | --- |
| Python simulation code | pytest 9.2.0 | `pytest` in a Linux container | MIT; small image; coverage, mutation and property tooling all exist | Yes |
| Godot 4.7.2 (MIT) | GUT 9.7.1 (MIT; 9.6.1 was published the same week, and the forum thread reports that 9.7.1 does not compile on Godot 4.4 to 4.6); gdUnit4 6.2.3 (MIT) | `godot --headless -s addons/gut/gut_cmdln.gd -gdir=... -gexit -gjunit_xml_file=...` (assembled from the Godot and GUT docs, not a quoted example; GUT exits 1 if any test fails); `addons/gdUnit4/runtest.sh -a <dir>` (exit 0, 100 on failures, 101 on warnings; HTML and JUnit reports) | No license step. But: plain headless Godot 4.7.2 exits 0 in eight reported failure cases (for example a scene whose script does not parse); GUT printed "All tests passed!" with exit 0 on Godot 4.5 and 4.6 while two scripts failed to load (reply of 2026-10-29, a version-mismatch case); gdUnit4 6.2.2 needs Godot 4.5+; on 4.4.1 "both frameworks' CLIs hang"; a gdUnit4 maintainer comment says running tests with `--headless` is not supported `[unverified, search summary]`; no GDScript mutation or coverage tooling found | Only as a stretch demo; not for the eval |
| Unity | Unity Test Framework (the page cited is for 1.4; `@latest` now resolves to 1.9, where the flags were not re-checked `[unverified]`) | `Unity -runTests -batchmode -projectPath <p> -testResults <xml> -testPlatform EditMode` (NUnit XML) | An editor per container (GameCI's `game-ci/docker` images, MIT tooling, v3.2.2) plus license activation: manual activation does not support Personal, Pro assigned seats or floating licenses (Unity 6.6 manual); GameCI's flow stores a Hub-generated `.ulf` file plus account email and password (Personal), or a serial plus email and password (Plus or Pro), or uses a license server | No |
| Unreal 5.8 | Automation system | `-ExecCmds="Automation RunTest <filter>;Quit"` with `-ReportExportPath=<dir>` (JSON plus HTML); `-unattended -nullrhi` are community-documented `[unverified]` | Official Linux `dev` and `dev-slim` images exist; development images are governed by the Unreal Engine EULA; an editor build per iteration | No |
| C++ | GoogleTest 1.18.0 (BSD-3-Clause), Catch2 3.16.1 (BSL-1.0), doctest 2.5.3 (MIT) | Build, then run the test binary | Free; each repair iteration costs a compile and link; a per-corpus build system must work in the container | Possible for a small CMake library; risky in 30 h |
| C# / .NET | xUnit v3 4.0.2 (Apache-2.0), NUnit 5.0.0 (MIT) | `dotnet test` | Free; .NET SDK image; open M&S code in plain .NET (outside Unity) is uncommon | Possible; weak corpus fit |

Sources: [Godot command-line tutorial](https://raw.githubusercontent.com/godotengine/godot-docs/stable/tutorials/editor/command_line_tutorial.rst), [GUT command line](https://gut.readthedocs.io/en/latest/Command-Line.html), [gdUnit4 command line](https://godot-gdunit-labs.github.io/gdUnit4/latest/advanced_testing/cmd/), [Godot forum report of 2026-10-26](https://forum.godotengine.org/t/things-that-exit-0-in-godot-4-headless-even-though-they-failed-measured-reproducible/145990), [gdUnit4 PR #252](https://github.com/MikeSchulze/gdUnit4/pull/252), [Unity Test Framework CLI](https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/reference-command-line.html), [Unity 6.6 manual activation](https://docs.unity.com/en-us/engine/current/manual/get-started/install-and-upgrade/licenses-and-activation/manual-license-activation/manual-activation-cmd-win), [GameCI activation](https://game.ci/docs/github/activation/), [Unreal: run automation tests](https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine), [Unreal containers](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-containers-in-unreal-engine), GitHub REST API metadata for framework versions and licenses.

**Recommendation (`PROPOSED`): pytest over a Python physics or simulation corpus that installs and runs in a Linux container** (`corpora-ms.md` proposes scikit-fem, BSD-3-Clause, with trimesh as backup; both run plain `pytest` on `numpy`/`scipy`). It is the only row where every stage of the loop (collect, run, coverage, mutation, property testing, seeding) has maintained, permissively licensed tooling, where each repair iteration costs seconds instead of an engine start, and where the pair-mining and evaluation references in `finetuning.md` (pytest, coverage contexts, TestGenEval) already apply. The same conclusion was reached from the sandbox side in `evals-sandboxing.md:386`. Godot can appear as a recorded stretch demo because it needs no license; Unity and Unreal stay on the roadmap as adapters that reuse the loop with a different runner.

### 7. The Test Generator loop

**Stages (`PROPOSED`).**

| # | Stage | What it does | Fails to |
| --- | --- | --- | --- |
| 1 | Select target | Pick a module or function from the held-out set; collect focal code, signatures, docstrings, existing tests, uncovered lines | — |
| 2 | Generate | Prompt the model for one test file; temperature 0 for the primary run (TestGen-LLM's default) | Repair |
| 3 | Static validation | `ast.parse`; `ruff check` for undefined names and unused imports; import allowlist; deny network, subprocess and file writes outside `tmp_path`; at least one assertion per test; no bare `==` or `!=` between floats or arrays; no unseeded RNG; `pytest --collect-only` | Repair, with the diagnostics |
| 4 | Sandboxed run | Container without network, read-only source, time and memory limits, `pytest-timeout`; run on the reference code | Repair, with a truncated traceback |
| 5 | Repair | At most two attempts per candidate; each attempt gets the failing output; a candidate still failing is dropped and counted | Drop |
| 6 | Acceptance filters | F1 passes on the reference code. F2 passes five of five runs in at least two orders. F3 adds line or branch coverage over the existing suite, measured per test. F4 kills at least one mutant from a fixed sample that the existing suite does not kill. F5 numeric hygiene holds (tolerances present and taken from the corpus policy, not invented per test) | Drop, with the filter name |
| 7 | Propose | Accepted tests become a branch or patch; committing or opening a PR is a write and goes through the gateway approval | — |

A test that fails on the reference code is treated as a wrong test, as in TestGen-LLM ("discards any test case that does not pass on first execution"). For simulation code a failing metamorphic test may instead have found a real defect; log those as "candidate defect" for a human rather than repairing the assertion until it passes.

**Metrics.** Per-stage survival (the TestGen-LLM funnel: collected, passed, passed reliably, raised coverage, killed a mutant); accepted tests per target; coverage change; mutation score on the fixed sample; repair attempts used; flake rate; tokens and seconds per accepted test; sandbox policy violations (must be zero). `evals-sandboxing.md:65-66` covers mutation cost and assertion-quality checks.

**Where the fine-tuned model fits.** `finetuning.md` proposes a separate LoRA on `Qwen2.5-Coder-7B-Instruct`, trained on execution-filtered pairs. In the loop that adapter is the stage 2 generator (and the stage 5 repairer, to keep the arm clean). The loop itself is model-agnostic: it takes an OpenAI-compatible endpoint served by Herd.

**Fair comparison (ablation).** Four arms on the same held-out targets:

| Arm | Model | Loop |
| --- | --- | --- |
| A | Base Instruct model | One shot, no repair |
| B | Fine-tuned adapter | One shot, no repair |
| C | Base Instruct model | Full loop |
| D | Fine-tuned adapter | Full loop |

Rules that keep it fair: identical prompt template, context budget, decoding settings, repair budget, sandbox image and filters in every arm; the same quantization and serving engine for both models; held-out targets are disjoint from the training pairs at file level at minimum and at repository level if a second repository exists (`finetuning.md:72`); outcomes are paired per target and compared with an exact McNemar test (`evals-sandboxing.md`, bottom line 7); report tokens and wall time next to quality, because a loop buys quality with compute. B against A isolates the fine-tune; C against A isolates the loop; D against C shows whether the fine-tune still matters once the loop exists. An optional fifth arm (a larger local model, or a cloud model through the routing policy) gives a ceiling but is not needed for the gate.

**Expectation to design for.** With a 7B model and a few thousand pairs, D may not beat C by a detectable margin on 40 to 60 targets (the exact paired test needs at least 6 wins with no losses, or 8 wins against 1 loss). The gate must therefore rest on the loop's acceptance metrics against arm A, with the fine-tune result reported whichever way it falls.

### 8. What "passes its evals" could mean

Gate 4 has no pass criterion in HANDOFF.md or the workbook (`evals-sandboxing.md`, bottom line 9). The table below specializes that brief's proposal (`evals-sandboxing.md:263-269`) with the facts found here.

| | PR Review Bot (SDD-14) | Test Generator (SDD-15) |
| --- | --- | --- |
| Baseline | Same model, one prompt over the whole diff, no sub-agents, no tools, no standards hook | Arm A: base model, one shot |
| Primary metric | Recall on seeded defects at a fixed comment budget per PR, paired per defect | Fraction of held-out targets with at least one accepted test (F1 to F3), paired per target |
| Must-pass (zero tolerance) | Every seeded defect in a class the deterministic rules claim to cover (units, design-code reference, secrets, the chosen security patterns) is flagged. No review is posted without a matching approval record (payload hash equal). Every posted comment anchors to a valid diff line (no 422). Every sub-agent step has an audit event | Zero sandbox policy violations. Zero accepted tests with an untoleranced float comparison or an unseeded RNG. No test commit or PR without an approval record |
| Noise guard | Comments on clean PRs: median at most 1 and not worse than the baseline by a margin fixed in advance | Flake rate of accepted tests on a later re-run is zero |
| Reported, not gated | Precision by lane, share of findings removed by `verify`, time to approve, tokens per PR | Coverage change, mutation score on the sample, the four-arm ablation, tokens and seconds per accepted test |
| Smallest credible set | 50 to 60 seeded defects across about 20 to 25 fixture PRs, plus 20 clean PRs. Suggested mix: style 8, security 12, logic 15, standards 15 to 20 | 40 to 60 target modules or functions, held out from training; mutant sample fixed in advance (for example 5 per target) |
| Cost to build `[estimate]` | 6 to 8 h: seed defects into real corpus commits, label line and class, record fixtures | 3 to 4 h: choose targets, confirm each runs in the sandbox, freeze the mutant sample |

Why these sizes: a paired exact McNemar test needs at least 6 wins with no losses (or 8 wins against 1 loss) at any n, and at n = 50 the 95% Wilson interval around 80% accuracy is 67 to 89% (`evals-sandboxing.md`, bottom line 7), so 50 is the floor at which "beats the baseline" can mean anything; the must-pass rules are deterministic and do not depend on sample size. Seeded defects are preferred over mined review comments because a seeded defect has a known line and class, which removes the LLM judge from the primary metric (SWR-Bench's judge agrees with humans about 90% of the time, [arXiv 2509.01494](https://arxiv.org/abs/2509.01494)).

## Options and trade-offs

**A. GitHub authentication**

| Option | Solo developer, fixed hours | On-prem enterprise buyer |
| --- | --- | --- |
| Fine-grained PAT | Minutes to set up; reviews and commit statuses work; no check runs | Tied to a person; acceptable for a pilot only |
| GitHub App | JWT plus installation tokens (1 h expiry), registration and webhook plumbing: 3 to 4 h `[estimate]` | The expected form on GHES; check runs, scoped permissions, central webhooks |
| Actions workflow | Little code, but the bot then runs inside CI, outside the gateway | Needs self-hosted runners; the approval gate and audit trail are bypassed unless the job only calls the gateway |

**B. Trigger**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| CLI or API call `review <pr-url>` | Nothing to host; deterministic for evals | Fine for a demo; not how a team works |
| Webhook to the gateway | Needs a reachable endpoint (LAN for Gitea; a relay for GitHub.com) and signature checks | The production form |
| Polling open PRs | No inbound network; spends rate limit; slower | Works behind strict firewalls |

**C. Providers built in v1**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| GitHub only | Cheapest; meets the plan's wording | The demo depends on GitHub.com, a hosted service |
| GitHub plus Gitea | About 3 h more `[estimate]` | Shows the same bot against a self-hosted forge; proves the abstraction |
| GitHub plus Gitea plus GitLab | GitLab's position model and per-thread calls add 4 to 5 h `[estimate]` | GitLab self-managed is common in enterprises; valuable but not in budget |

**D. Graph shape**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Sequential | Fewest moving parts | Slow on large PRs |
| Static fan-out and fan-in | Small step up; one reducer; each lane testable alone | Every lane always runs; auditable coverage |
| Supervisor | More prompts to tune; non-deterministic evals | Harder to explain to an auditor |

**E. Human gate surface**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Batch approval in the gateway | Reuses SDD-10; needs a minimal surface if Werd is cut | One audit trail; identical on every forge |
| Provider-native pending review | No UI work | Edits happen outside the audit trail; needs personal tokens |
| No pre-post gate, comment-only (industry default) | Least work | Contradicts HANDOFF.md and Gate 3; listed for completeness only |

**F. What gets posted**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| One review with inline comments plus a commit status | One call; works with a PAT and on Gitea | Familiar; comments are resolvable threads |
| Check run with annotations | Needs a GitHub App; 50 annotations per request | Cleaner PR timeline; can gate merges |
| Single summary comment | Trivial | Low value; no line context |

**G. Pattern engine and rules**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Opengrep with project-written rules | A handful of rules for the AEC corpus (units, banned calls) | LGPL engine, no rule-license question |
| Semgrep CE with Semgrep-maintained rules | Large rule set for free | Internal use is allowed; a vendor bundling the rules is restricted |
| No pattern engine (ruff, bandit, gitleaks only) | Least work | Python-only deterministic coverage |

**H. Build or reuse the reviewer**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Build on LangGraph (the project's choice) | Fits the plan; all 30 h go here | Governed by the gateway end to end |
| Wrap PR-Agent (MIT) behind the gateway | Fast, but it is not a LangGraph sub-agent design and it posts by itself; the gate would have to intercept its provider calls | Mature provider support |
| Use PR-Agent or reviewdog only as references and baselines | PR-Agent `/review` on the same fixtures is a second baseline; reviewdog shows the SARIF-to-comment mapping | — |

**I. Test ecosystem** — see the table in Finding 6.

**J. Generator inside the loop**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| Fine-tuned 7B adapter | Needs pair mining and a training run inside 30 h | Demonstrates tuning on the firm's own code |
| Base Instruct model in the loop | No training; the loop does the work | Simplest to operate |
| Larger local model, or cloud through the routing policy | No training; better first drafts | Larger models need the bigger node; cloud only for non-sensitive code |

**K. Acceptance filters**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| TestGen-LLM three (passes, 5 of 5, coverage) | Cheap; well precedented | Tests may assert little |
| Plus mutant-kill on a fixed sample | The most expensive stage; sample to bound it | Evidence that tests check behavior |
| Plus property or metamorphic tests | Per-model relations take domain time | The strongest story for numerical liability |

**L. Mutation tool**

| Option | Solo developer | Buyer |
| --- | --- | --- |
| mutmut 3.8.1 | One command; runs under WSL or Linux; function-level mutants only | BSD-3-Clause |
| cosmic-ray 8.7.0 | More configuration, session database | MIT |
| A dozen hand-written AST operators for numerics (sign, operator, constant, comparison, off-by-one) | 2 to 3 h `[estimate]`; exact control over the fixed sample | No dependency; easy to explain |

## Recommended defaults

All `PROPOSED`.

| Choice | Recommendation | Reason |
| --- | --- | --- |
| GitHub auth | Fine-grained PAT (Pull requests: write, Contents: read, Commit statuses: write) on a sandbox repository; GitHub App written up as the enterprise path | Check runs are the only thing lost, and they are not required |
| Trigger | CLI or gateway API call in v1; webhook handler present and tested from recorded deliveries | Deterministic evals; no hosted relay at runtime |
| Providers | GitHub and Gitea adapters behind the six-operation interface; GitLab and GHES documented | The plan names GitHub; the buyer runs a self-hosted forge |
| Posting form | One review call with inline comments and a summary, `event: "COMMENT"`, plus a commit status | One notification, one content-creating request, portable to Gitea |
| Bot may approve or request changes | Never in v1 | Matches every surveyed tool's default and keeps the merge decision with people |
| Graph | Static fan-out to four reviewers, then aggregate, verify, budget, approval, post | Fixed lanes need no supervisor; each lane is auditable and separately testable |
| Human gate | One batch `interrupt()` with per-comment approve, edit or reject; write in a separate idempotent node; approval bound to the payload hash | Follows the gateway design; one screen per PR limits approval fatigue |
| Deterministic tools | ruff, bandit, gitleaks, Opengrep with project rules; SARIF 2.1.0 as the interchange format | Permissive licenses; no rule-license exposure; one normalizer |
| Excluded tools | CodeQL, Semgrep-maintained rule packs, TruffleHog | License terms (GHAS requirement, vendor restriction, AGPL) |
| Second baseline for the bot | PR-Agent `/review` on the same fixtures, same model endpoint, if it takes under 2 h to wire | MIT, has a Gitea provider and OpenAI-compatible endpoints |
| Test ecosystem | pytest on a Linux-runnable Python simulation corpus | The only ecosystem with the whole toolchain and second-scale iterations |
| Loop | Generate, static validation, sandboxed run, at most two repairs, filters F1 to F5 | TestGen-LLM's chain plus mutant-kill and numeric hygiene |
| Mutation | A fixed sample per target; mutmut if it runs cleanly on the corpus in the first hour, otherwise hand-written numeric operators | Bounds the most expensive stage |
| Oracles | Regression assertions with corpus-level tolerances by default; two or three metamorphic relations hand-written for the corpus as few-shot examples | Tolerances are policy, not model output; metamorphic examples carry the "physics is the ground truth" claim |
| Ablation | Four arms (base or tuned, one-shot or loop), paired, temperature 0 | Separates the effect of the fine-tune from the effect of the loop |
| Gate 4 criteria | The table in Finding 8 | Deterministic must-pass rules plus a paired comparison against a naive baseline |

## Risks, gotchas and unknowns

- **Review quality on local models.** PR-Agent's maintainers do not recommend local open models for review, and the largest field study shows a 56.3% rejection rate even for a commercial tool on hosted models. Trigger: recall on logic defects at or below the single-prompt baseline in the first eval run. Fallback: weight the gate on deterministic lanes and report the logic lane as a result; route the logic lane by policy to a larger model on the Mac or the rented node.
- **Parallel reviewers on one model server.** Four branches only run concurrently if the serving engine accepts concurrent requests. Herd's handling of parallel slots was not checked for this brief `[unverified]`. The graph should take a `max_concurrency` setting and work at 1.
- **Context windows.** PR-Agent's docs note Ollama's default 2,048-token context; a diff plus retrieved context plus tool findings must be budgeted per lane, and oversized PRs refused or split with `Send`.
- **Stale approvals.** If commits land between proposal and approval, line anchors and `commit_id` are stale. The post node must re-check the head SHA and refuse.
- **Duplicate posts.** Webhook redelivery or a resumed graph can post twice. Key idempotency on `(pr, head_sha, payload_hash)` and on the delivery GUID.
- **Diff anchoring.** A comment on a line outside the diff is rejected (422) and, in one review call, may reject the whole review `[unverified: the reviews page documents 422 only as "Validation failed, or the endpoint has been spammed"; confirm on the sandbox repository]`. Validate before the gate.
- **Prompt injection.** PR text and code are untrusted. Instructions for the bot must come from the base branch or the gateway, as Claude Code Review does; Copilot reads them from the head branch.
- **Gitea differences.** Position fields differ from GitHub's; multi-line comments and the exact behavior of `new_position` on context lines were not confirmed, and suggestions are reported as unsupported by the service (reviewdog's suggestion table, not Gitea's own docs). A self-hosted forge's version is to be confirmed at setup.
- **Seeded-defect realism.** Hand-seeded defects are easier than real ones. Mitigation: derive some from real fix commits in the corpus history (revert the fix); label which are synthetic.
- **Regression oracles across machines.** Values recorded on one machine may differ in the last bits on another OS or hardware platform. Generated tolerances must come from the corpus policy and be tried on a second platform before the capstone demo.
- **Mutation cost.** Mutants times test runtime; unbounded on a slow simulation suite. Fix the sample and a per-mutant timeout before the first run.
- **Environment setup dominates.** `finetuning.md:366` and CoverUp both point at the same cost: getting the corpus's own tests to install and run in a clean container. Measure it in the first two hours of P4-06.
- **Gate 4 float.** Two days (the workbook) for three consecutive 30 h projects.
- **Could not find out:** GHES 3.22 webhook parity; Copilot code review on GHES; Gitea and Forgejo suggestion support; whether LangGraph keeps sibling writes when one parallel node fails; gdUnit4's current position on `--headless`; Unreal's official headless flags; current Unity terms for Personal licenses in CI beyond the manual-activation note; pricing for CodeRabbit, Greptile and Graphite; which fields Semgrep moved out of CE output; ChatUniTest's license; Pynguin's behavior on NumPy-heavy code.

## Things that contradict the plan's assumptions

1. **"GitHub API" (HANDOFF.md) and "on-prem first" (the on-prem rule) pull in different directions.** A bot that only talks to GitHub.com depends on a hosted service at runtime. The buyer's equivalents are GHES, GitLab self-managed or Gitea. A second adapter (Gitea, about 3 h `[estimate]`) is needed for the demo to match the product's premise; it is not in the workbook line for P4-05.
2. **The 30 h for P4-05 cannot also build the standards-check hook.** The standards-compliance sub-agent is the project's stated core contribution (HANDOFF.md) and depends on a component with no budget (discrepancy E-07). A workable split of P4-05 `[estimate]`: providers and fixtures 6 h, graph and four lanes 8 h, tools and SARIF 3 h, aggregate and verify 3 h, gate and audit wiring 3 h, eval set and runs 5 h, write-up 2 h. That leaves nothing for the hook itself.
3. **P4-05 has no declared dependency on retrieval (P2-05) or on the eval harness (P3-05)** (the workbook). Every serious reviewer in Finding 2 uses repository context, and Gate 4 needs the bot evaluated on the harness. Both are real dependencies.
4. **The Test Generator's candidate corpora in HANDOFF.md (Unity, Unreal, Godot samples) do not support an execution-accuracy eval inside 30 h.** Unity needs an editor per container and a license step that stores account credentials or a serial (manual activation covers neither Personal nor Pro assigned seats), Unreal needs EULA-governed development images and an editor per run, and headless Godot can exit 0 on failures. This repeats `evals-sandboxing.md:386` with the licensing and tooling evidence; it bears on the Gate 1 corpus decision.
5. **P4-06 is not declared as depending on the gateway (P3-03)** (the workbook), yet committing generated tests or opening a PR is a write that must pass the approval gate. Already recorded from the gateway side (`gateway-governance.md:374`, contradiction 4 in that brief).
6. **P4-06's 30 h must hold a training run and pair mining as well as the loop** (`finetuning.md:371`). A workable split `[estimate]`: corpus environment and sandbox image 4 h, pair mining and the SFT run 7 h, loop and filters 8 h, coverage and mutation sample 3 h, ablation and eval 5 h, gateway write path 2 h, write-up 1 h. There is no slack; the fine-tune is the first thing to cut (arms A and C still give a valid gate).
7. **Eval-set construction has no hours.** 6 to 8 h for the bot's fixtures and 3 to 4 h for the generator's targets `[estimate]` sit inside the two 30 h budgets in the splits above. `evals-sandboxing.md` bottom line 10 flags the same gap at 4 to 6 h per domain, and `corpora-aec.md` at 6 to 8 h for roughly 30 labeled PR cases. That brief's 30 cases and this brief's 50 to 60 seeded defects across 20 to 25 fixture PRs are the same order of work, but the two numbers need reconciling in SDD-14.
8. **Two tools commonly assumed to be available are not, for license reasons:** CodeQL (no automated analysis of private code without GitHub Advanced Security) and Semgrep's maintained rule packs (no vendor use in competing products). Neither is named in HANDOFF.md, but both are the default answer to "add a security scanner".
9. **cover-agent is not a reusable base.** It is AGPL-3.0 and unmaintained since 2025-06-15. PR-Agent, by contrast, is MIT as of the LICENSE file read today (press coverage of the donation said Apache-2.0; the file says MIT).
10. **The bot's sub-agents are review lanes (style, security, logic and standards), as HANDOFF.md implies, not a coding agent's plan-code-test loop.**

## Sources

All accessed 2026-11-05.

Repository and planning files
- Planning notes — project mapping, Phase 4.
- Planning notes — dependencies, float, sub-agent wording, discrepancies E-07 and E-15.
- `docs/research/evals-sandboxing.md`, `finetuning.md`, `gateway-governance.md`, `corpora-aec.md`, `corpora-ms.md` — cross-referenced findings and proposed corpora.
- GitHub REST API via `gh api repos/{owner}/{repo}` and `.../releases/latest`; PyPI JSON API — versions, SPDX licenses, archive status and release dates for every tool named.

GitHub
- https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28 — create, submit, dismiss reviews; API version header.
- https://docs.github.com/en/rest/pulls/comments?apiVersion=2026-03-10 — review comments; `position` closing down.
- https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28 — check runs are App-only; annotation limits.
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api — primary and secondary limits.
- https://docs.github.com/en/webhooks/webhook-events-and-payloads — events, actions, headers, 25 MB cap.
- https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app — App, PAT, Actions guidance.
- https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app — one-hour tokens, scoping.
- https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens — PAT permissions per endpoint.
- https://docs.github.com/en/enterprise-server@latest/admin/all-releases — GHES 3.19 to 3.22.
- https://docs.github.com/en/enterprise-server@3.22/rest/pulls/reviews — GHES path form.
- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request and .../reviewing-proposed-changes-in-a-pull-request — suggestions, pending reviews.
- https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning — SARIF 2.1.0 limits.
- https://docs.github.com/en/copilot/concepts/agents/code-review — Copilot code review.

Other forges
- https://raw.githubusercontent.com/go-gitea/gitea/v28.3.0/templates/swagger/v1-swagger.generated.json — Gitea review, status and hook schemas.
- https://docs.gitea.com/usage/webhooks and https://docs.gitea.com/api/next/ — Gitea events, headers, versions.
- https://forgejo.org/docs/latest/user/api-usage/ and https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/templates/swagger/v1_json.tmpl — Forgejo API.
- https://docs.gitlab.com/api/discussions/, https://docs.gitlab.com/user/project/merge_requests/reviews/suggestions/, https://docs.gitlab.com/user/project/integrations/webhook_events/, https://docs.gitlab.com/user/project/integrations/webhooks/ — GitLab threads, suggestions, events, signing.

Review tools and studies
- https://github.com/The-PR-Agent/pr-agent, https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/LICENSE, https://docs.pr-agent.ai/core-abilities/self_reflection/, https://docs.pr-agent.ai/usage-guide/changing_a_model/, https://docs.pr-agent.ai/installation/gitea/ — PR-Agent.
- https://futurumgroup.com/insights/qodo-hands-pr-agent-to-the-community-will-open-governance-accelerate-ai-code-review/ — press account of the donation (license stated there differs from the LICENSE file).
- https://code.claude.com/docs/en/code-review — Claude Code Review.
- https://github.com/anthropics/claude-code-action/blob/main/docs/security.md — action security model.
- https://docs.coderabbit.ai/overview/architecture, https://docs.coderabbit.ai/tools/list, https://docs.coderabbit.ai/self-hosted/github — CodeRabbit.
- https://www.greptile.com/docs/introduction — Greptile.
- https://graphite.com/docs/ai-reviews, https://www.fortune.com/2025/12/19/cursor-ai-coding-startup-graphite-competition-heats-up — Graphite.
- https://docs.sourcery.ai/Code-Review/ — Sourcery.
- https://github.com/reviewdog/reviewdog — reviewdog.
- https://github.com/kodustech/kodus-ai/blob/main/license.md — Kodus license.
- https://arxiv.org/abs/2607.03316, https://arxiv.org/abs/2412.18531, https://arxiv.org/abs/2509.01494, https://arxiv.org/abs/2601.18844 — field and benchmark studies.

LangGraph
- https://docs.langchain.com/oss/python/langgraph/graph-api, .../graph-api-nodes, .../fault-tolerance, .../use-graph-api — fan-out, reducers, `Send`, retries, timeouts.

Deterministic tools
- https://raw.githubusercontent.com/astral-sh/ruff/0.17.3/docs/configuration.md — ruff output formats.
- https://raw.githubusercontent.com/PyCQA/bandit/1.9.4/setup.cfg — bandit SARIF formatter and extra.
- https://docs.semgrep.dev/licensing, https://semgrep.dev/blog/2024/important-updates-to-semgrep-oss/ — Semgrep licenses.
- https://github.com/opengrep/opengrep — Opengrep.
- https://raw.githubusercontent.com/github/codeql-cli-binaries/main/LICENSE.md — CodeQL terms.
- https://raw.githubusercontent.com/gitleaks/gitleaks/v8.30.1/README.md — gitleaks formats.

Test generation and testing
- https://arxiv.org/abs/2402.09171, https://arxiv.org/html/2402.09171 — TestGen-LLM.
- https://arxiv.org/abs/2501.12862 — ACH.
- https://github.com/qodo-ai/qodo-cover — cover-agent status and license.
- https://github.com/plasma-umass/coverup — CoverUp.
- https://github.com/ZJU-ACES-ISE/ChatUniTest — ChatUniTest.
- https://github.com/se2p/pynguin — Pynguin.
- https://hypothesis.readthedocs.io/en/latest/reference/integrations.html, https://hypothesis.readthedocs.io/en/latest/reference/api.html, https://raw.githubusercontent.com/HypothesisWorks/hypothesis/master/LICENSE.txt — ghostwriter, settings, license.
- https://github.com/boxed/mutmut — mutmut.
- https://arxiv.org/abs/1804.01954 — testing scientific software review.
- https://docs.pytest.org/en/stable/reference/reference.html, https://docs.pytest.org/en/stable/explanation/flaky.html — `pytest.approx`, flaky tests.
- https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html — `assert_allclose`.

Engines and frameworks
- https://raw.githubusercontent.com/godotengine/godot-docs/stable/tutorials/editor/command_line_tutorial.rst — `--headless`.
- https://gut.readthedocs.io/en/latest/Command-Line.html, https://raw.githubusercontent.com/bitwes/Gut/main/addons/gut/LICENSE.md — GUT.
- https://godot-gdunit-labs.github.io/gdUnit4/latest/advanced_testing/cmd/, https://github.com/MikeSchulze/gdUnit4/pull/252 — gdUnit4.
- https://forum.godotengine.org/t/things-that-exit-0-in-godot-4-headless-even-though-they-failed-measured-reproducible/145990 — headless exit-code report.
- https://docs.unity3d.com/Packages/com.unity.test-framework@1.4/manual/reference-command-line.html, https://docs.unity.com/en-us/engine/current/manual/get-started/install-and-upgrade/licenses-and-activation/manual-license-activation/manual-activation-cmd-win, https://game.ci/docs/github/activation/ — Unity tests and licensing.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine, https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-containers-in-unreal-engine — Unreal automation and containers.
- https://raw.githubusercontent.com/xunit/xunit/main/LICENSE — xUnit license.

## Verification log (2026-11-05)

Every row was checked against a source opened on 2026-11-05. "GitHub API" means `gh api repos/{owner}/{repo}` and `.../releases/latest`. Rows marked UNVERIFIABLE are tagged `[unverified]` in the text. Not re-checked at all (descriptive prior-art rows that no recommendation rests on): the Greptile, Graphite, Sourcery and Kodus rows, CodeRabbit's architecture and analyzer list, the Semgrep announcement of 2024-12-13, the GHES 3.22 REST page, the Forgejo API details, the Unreal automation flags and the Unity Test Framework command line.

| Claim | Verdict | Evidence | What changed in the brief |
| --- | --- | --- | --- |
| One `POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews` call; `event` is `APPROVE`, `REQUEST_CHANGES` or `COMMENT`; blank leaves it `PENDING`; "This endpoint triggers notifications"; 422 text; delete and dismiss paths | CONFIRMED | https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28 | Nothing |
| `position` is "closing down"; single-comment endpoint requires `body`, `commit_id`, `path`; `subject_type` is `line` or `file`; multi-line needs `start_line` and `start_side` | CONFIRMED | https://docs.github.com/en/rest/pulls/comments?apiVersion=2026-03-10 | Nothing |
| Docs show `X-GitHub-Api-Version: 2026-03-10` | CONFIRMED | https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28 | Nothing |
| Check runs need a GitHub App; 50 annotations per request; 65,535 characters for `output.summary`; `notice`, `warning`, `failure`; 64 KB `message` and `raw_details`; three actions | CONFIRMED | https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28 | Nothing |
| A fine-grained PAT can post reviews (Pull requests: write) and commit statuses (Commit statuses: write) and has no check-run endpoint | CONFIRMED | https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens | Nothing |
| Primary limits 5,000/h, scaling to 12,500, 15,000 on Enterprise Cloud, 1,000/h for `GITHUB_TOKEN`; secondary limits 100 concurrent, 900 points per minute, 80 content-generating requests per minute and 500 per hour | CONFIRMED | https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api | Nothing |
| `pull_request` has 22 actions; review, review-comment and review-thread actions; delivery headers; 25 MB payload cap | CONFIRMED | https://docs.github.com/en/webhooks/webhook-events-and-payloads | Nothing |
| GitHub App versus PAT quotations; installation token "will expire after 1 hour" and can be narrowed | CONFIRMED | https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app ; https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app | Nothing |
| Actions workflow: check runs "Yes, but 10 warning and 10 error annotations per step" | CORRECTED | https://github.com/reviewdog/reviewdog/issues/411#issuecomment-570893427 (the only source; it describes annotations made by logging commands and links to a dead community post) | Finding 1 table cell rewritten: the limit applies to logging-command annotations and comes from a reviewdog comment, not GitHub docs; check-run creation with `GITHUB_TOKEN` tagged `[unverified]` |
| Gitea v28.3.0 (2026-11-01); review endpoint; `old_position` / `new_position`; event enum; commit statuses; no check-run path | CONFIRMED | GitHub API `go-gitea/gitea/releases/latest`; https://raw.githubusercontent.com/go-gitea/gitea/v28.3.0/templates/swagger/v1-swagger.generated.json (`CreatePullReviewOptions`, `CreatePullReviewComment`, path list) | Nothing |
| Gitea commit status states are `pending`, `success`, `error`, `failure` | CORRECTED | Same swagger file, `CreateStatusOption.state` enum | Added `warning` and `skipped` |
| Gitea suggestions: "No evidence found" | CORRECTED | https://raw.githubusercontent.com/reviewdog/reviewdog/master/README.md (Code Suggestions Support Table: `gitea-pr-review` NO, "The reporter service itself doesn't support the code suggestion feature") | Finding 1 forge table, the `capabilities()` row and the Gitea risk now say suggestions are reported as unsupported and must degrade to a plain code block; still tagged `[unverified]` against Gitea itself |
| Gitea webhook events and headers (`X-Gitea-Signature` hex HMAC-SHA256, `X-Gitea-Event-Type`, GitHub-compatible headers) | CONFIRMED | https://docs.gitea.com/usage/webhooks | Nothing |
| Forgejo v17.0.1 is the current release | CONFIRMED | https://codeberg.org/api/v1/repos/forgejo/forgejo/releases (v17.0.1, 2026-10-26) | Nothing |
| GHES 3.22 released 2026-09-08; 3.19 to 3.22 supported | CONFIRMED | https://docs.github.com/en/enterprise-server@latest/admin/all-releases | Nothing |
| GitLab: discussions endpoint and `position[...]` fields with SHAs from `GET .../versions`; `suggestion:-0+0` and the 100-line limit; `webhook-signature` HMAC-SHA256 and `X-Gitlab-Token`; disabled after 4 failures, permanently after 40 | CONFIRMED | https://docs.gitlab.com/api/discussions/ ; https://docs.gitlab.com/user/project/merge_requests/reviews/suggestions/ ; https://docs.gitlab.com/user/project/integrations/webhooks/ | Nothing |
| PR-Agent is MIT, lives at `The-PR-Agent/pr-agent`, v0.49.0 on 2026-10-25, donation wording, Gitea provider, OpenAI-compatible `api_base`, Ollama 2,048-token default, "not suitable for production-level code analysis tasks" | CONFIRMED | https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/LICENSE ; GitHub API ; https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/README.md (lines 122, 222, 234) ; https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/docs/docs/usage-guide/changing_a_model.md (lines 178, 187) | Nothing |
| PR-Agent docs: most open-source models "struggle with these complex tasks" | CORRECTED | Same `changing_a_model.md`, line 185: "face challenges with these complex tasks" | Quotation fixed in the failure-mode table |
| PR-Agent self-reflection scores 0 to 10, drops zeros, `suggestions_score_threshold` | CONFIRMED | https://raw.githubusercontent.com/The-PR-Agent/pr-agent/main/docs/docs/core-abilities/self_reflection.md (lines 36 to 38, 64) | Nothing |
| Press coverage of the donation said Apache-2.0 | CONFIRMED | https://futurumgroup.com/insights/qodo-hands-pr-agent-to-the-community-will-open-governance-accelerate-ai-code-review/ ("The project will revert to the Apache 2.0 license") | Nothing |
| Claude Code Review: four stages, "never approves or blocks", check run "doesn't conclude as a failure", read-only, `REVIEW.md` from the base branch, Team and Enterprise, GHES, "Reviews don't run in self-hosted environments" | CONFIRMED | https://code.claude.com/docs/en/code-review | Nothing |
| `claude-code-action`: MIT, v1, write-access trigger, sanitizing, "The user must click the link and create the PR themselves", hidden-instruction warning | CONFIRMED | GitHub API ; https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/security.md (lines 5, 70 to 78) | Nothing |
| Copilot: reviews "do not count toward required approvals" by default; approvals can be enabled; $0.25 / $1.50 / $10 per review; instructions read from the head branch; "not guaranteed to spot all problems" | CONFIRMED | https://docs.github.com/en/copilot/concepts/agents/code-review | Nothing |
| Copilot posts a "Comment review by default" | UNVERIFIABLE | Same page: the default review type is not stated | Prior-art row reworded and tagged `[unverified]` |
| CodeRabbit field study: 31,073 pairs, 239 repositories, 36.4% accepted, 7.3% discussed, 56.3% rejected | CONFIRMED | https://arxiv.org/abs/2607.03316 | Nothing |
| Industrial PR-Agent study: 73.8% resolved; closure time 5 h 52 min to 8 h 20 min; about 238 practitioners | CONFIRMED | https://arxiv.org/abs/2412.18531 | Nothing |
| SWR-Bench: 1,000 PRs, F1 up to 43.67% better with aggregation, about 90% judge agreement | CONFIRMED | https://arxiv.org/abs/2509.01494 | Nothing |
| Tencent study: 328 of 433 alarms false positives; 94-98% removed; $0.0011 to $0.12 per alarm | CONFIRMED | https://arxiv.org/abs/2601.18844 | Nothing |
| CodeRabbit self-hosting needs "500 or more user seats"; platforms; bring your own model | CONFIRMED | https://docs.coderabbit.ai/self-hosted/github | Nothing |
| Versions and licenses: ruff 0.17.3 MIT, bandit 1.9.4 Apache-2.0, gitleaks 8.30.1 MIT, Opengrep 1.33.1 LGPL-2.1, Semgrep 1.183.0 LGPL-2.1, CodeQL CLI 2.27.4, TruffleHog 3.99.8 AGPL-3.0, reviewdog 0.21.2 MIT, vcrpy 9.4.2 MIT, smee-client 4.4.3 ISC, githubkit 0.17.0 MIT, PyGithub 2.10.0 LGPL-3.0, python-gitlab 8.6.0, sarif-tools 3.0.5 MIT, Sourcery 1.46.0, Kodus `selfhosted-2.2.9` | CONFIRMED | GitHub API and https://pypi.org/pypi/{name}/json for each | Nothing |
| Semgrep: engine LGPL 2.1; rules under Semgrep Rules License v.1.0, "available only for internal business use", "Vendors cannot use Semgrep-maintained rules in competing products or SaaS offerings" | CONFIRMED | https://docs.semgrep.dev/licensing | Nothing |
| CodeQL CLI terms bar automated analysis and non-open-source codebases without a paid GitHub Advanced Security license | CONFIRMED | https://raw.githubusercontent.com/github/codeql-cli-binaries/main/LICENSE.md (lines 40 to 66) | Nothing |
| Opengrep: fork of Semgrep v1.100.0, named backers, "created when Semgrep moved critical features behind a commercial licence", rules "work unchanged", intrafile taint, Windows binary, `matchBasedId/v1` | CONFIRMED | https://raw.githubusercontent.com/opengrep/opengrep/main/README.md (lines 12 to 34, 77, 194, 313) | Nothing |
| SARIF: 2.1.0 only, 10 MB gzip, 20 runs, 25,000 results with the top 5,000 kept, `partialFingerprints`; bandit `sarif` extra; ruff `sarif` output | CONFIRMED | https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning ; https://raw.githubusercontent.com/PyCQA/bandit/1.9.4/setup.cfg (lines 42 to 44, 60) ; https://raw.githubusercontent.com/astral-sh/ruff/0.17.3/docs/configuration.md | Nothing |
| reviewdog: fork `GITHUB_TOKEN` "doesn't have write access to Check API nor Review API"; no comments outside the diff, check-annotation fallback; suggestions on `github-pr-review` and `gitlab-mr-discussion`; SARIF 2.1.0 input | CONFIRMED | https://raw.githubusercontent.com/reviewdog/reviewdog/master/README.md | Nothing |
| TestGen-LLM: 75% built, 57% passed reliably, 25% raised coverage, 11.5% of classes, 73% accepted; five-run flakiness rule; coverage filter; first-execution filter; default temperature zero | CONFIRMED | https://arxiv.org/abs/2402.09171 ; https://arxiv.org/html/2402.09171 | Nothing |
| ACH: 10,795 classes, 9,095 mutants, 571 tests, 0.79 / 0.47 rising to 0.95 / 0.96, 73% accepted | CONFIRMED | https://arxiv.org/abs/2501.12862 | Nothing |
| qodo-cover: AGPL-3.0, 0.3.10 (2025-05-21), "This repository is no longer maintained" dated 2025-06-15, Cobertura, `--max-iterations` | CONFIRMED | GitHub API ; https://raw.githubusercontent.com/qodo-ai/qodo-cover/main/README.md (lines 37 to 38, 66, 104) | Nothing |
| CoverUp: Apache-2.0, SlipCover, flaky re-runs, `pytest-cleanslate`, Docker, OpenAI / Anthropic / Bedrock back ends | CONFIRMED | GitHub API ; https://raw.githubusercontent.com/plasma-umass/coverup/main/README.md (lines 24 to 91) | Nothing |
| Pynguin 0.48.0, MIT (LGPL until 0.29.0), Python 3.10 with 3.11 to 3.15 experimental, container advice | CONFIRMED | PyPI JSON ; https://raw.githubusercontent.com/se2p/pynguin/main/README.md (lines 56, 68, 170 to 171) | Nothing |
| mutmut 3.8.1 BSD-3-Clause (fork support, `mutate_only_covered_lines`, `type_check_command`, `export-cicd-stats`, functions only); cosmic-ray 8.7.0 MIT | CONFIRMED | PyPI JSON (the GitHub release tag is 3.8.0; PyPI has 3.8.1) ; https://raw.githubusercontent.com/boxed/mutmut/main/README.rst (lines 28, 35, 165, 192, 632) | Nothing |
| Hypothesis 6.170.14 MPL-2.0; ghostwriter flags, `ufunc()`, CC0 output, "starting point"; `ci` profile settings; seeding | CONFIRMED | PyPI JSON ; https://hypothesis.readthedocs.io/en/latest/reference/integrations.html ; https://hypothesis.readthedocs.io/en/latest/reference/api.html | Nothing |
| Scientific-software testing review covers 62 studies | CONFIRMED | https://arxiv.org/abs/1804.01954 (abstract) | Nothing |
| `pytest.approx` defaults 1e-6 and 1e-12, either-tolerance rule, NaN, `TypeError` on ordering; pytest 9.2.0 and plugin versions | CONFIRMED | https://docs.pytest.org/en/stable/reference/reference.html ; PyPI JSON | Nothing |
| `assert_allclose(..., rtol=1e-07, atol=0, equal_nan=True)` "does not broadcast" | CORRECTED | https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html (a scalar is compared as if broadcast unless `strict=True`) | Added the scalar exception |
| LangGraph: parallel fan-out, reducers, `Send`, checkpoints at super-step boundaries, node re-runs from the start, `RetryPolicy` defaults, `error_handler`, async-only timeouts, `langgraph>=1.2` | CONFIRMED | https://docs.langchain.com/oss/python/langgraph/graph-api.md (lines 105, 279, 341, 397) ; https://docs.langchain.com/oss/python/langgraph/fault-tolerance.md (lines 23, 152, 159) | Nothing |
| Whether sibling writes survive when one parallel branch fails | UNVERIFIABLE | The fault-tolerance page does not say | Already tagged; unchanged |
| A 2026-10-26 report lists cases where GUT prints "All tests passed!" with exit 0 | CORRECTED | https://forum.godotengine.org/t/things-that-exit-0-in-godot-4-headless-even-though-they-failed-measured-reproducible/145990 (the first post lists eight plain-Godot cases on 4.7.2 and names no test framework; the GUT case is in a 2026-10-29 reply and concerns Godot 4.5 and 4.6) | Bottom line 9, the Finding 6 Godot row and contradiction 4 reworded. The conclusion (Godot is not suitable for the eval) still holds on the plain-Godot cases |
| GUT 9.6.1 is the current GUT | CORRECTED | GitHub API `bitwes/Gut/releases` (v9.7.1 published 2026-07-10, v9.6.1 on 2026-07-09); `addons/gut/plugin.cfg` at tag v9.7.1 | Finding 6 row now names 9.7.1 |
| GUT is MIT; exits 0 or 1; `-gdir`, `-gexit`, `-gjunit_xml_file` | CONFIRMED | https://raw.githubusercontent.com/bitwes/Gut/main/addons/gut/LICENSE.md ; https://raw.githubusercontent.com/bitwes/Gut/main/documentation/docs/Command-Line.md (lines 19, 58, 76, 101) | Nothing |
| gdUnit4 6.2.3 MIT; `runtest -a`; exit codes 0, 100, 101; HTML and JUnit reports | CONFIRMED | GitHub API (repository now `godot-gdunit-labs/gdUnit4`) ; https://godot-gdunit-labs.github.io/gdUnit4/latest/advanced_testing/cmd/ | Nothing |
| A gdUnit4 maintainer says `--headless` is not supported | UNVERIFIABLE | The gdUnit4 command-line page does not mention headless mode | Already tagged; unchanged |
| Unity manual activation "works only with plans other than Unity Personal" (Unity 6.2 manual) | CORRECTED | https://docs.unity.com/en-us/engine/current/manual/get-started/install-and-upgrade/licenses-and-activation/manual-license-activation/manual-activation-cmd-win (Unity 6.6, marked current: "It doesn't support Unity Pro assigned seats, Unity Personal, or floating license subscriptions") | Bottom line 9, the Finding 6 Unity row, contradiction 4 and both source lists now cite the 6.6 page and its wording |
| GameCI activation: `.ulf` plus email and password, or a Pro serial, or a license server | CORRECTED | https://game.ci/docs/github/activation/ (Personal: Hub-generated `.ulf` plus email and password; Plus or Pro: serial plus email and password; license server) | Unity row reworded. A Personal license can be used in CI through this flow, so the reason for "No" is the editor-per-container cost and the credential-bearing license step, not impossibility |
| Unity Test Framework 1.4 is the framework version | CORRECTED | http://docs.unity3d.com/Packages/com.unity.test-framework@latest/ (resolves to 1.9) | Row notes that the cited page is for 1.4 and that the flags were not re-checked at 1.9 `[unverified]` |
| Unreal 5.8 ships official Linux `dev` and `dev-slim` images governed by the EULA | CONFIRMED | https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-containers-in-unreal-engine | Nothing |
| Godot 4.7.2 MIT; GoogleTest 1.18.0, Catch2 3.16.1, doctest 2.5.3, xUnit v3 4.0.2 (Apache-2.0), NUnit 5.0.0 (MIT); `game-ci/docker` v3.2.2 MIT | CONFIRMED | GitHub API ; https://api.nuget.org/v3-flatcontainer/xunit.v3/index.json ; https://raw.githubusercontent.com/xunit/xunit/main/LICENSE | Nothing |
| HANDOFF.md citations; planning notes | CONFIRMED | Workspace HANDOFF.md; planning notes | Nothing |
| Sibling briefs: `evals-sandboxing.md:65-66`, `:263-269`, `:386`, bottom lines 7, 9, 10; `finetuning.md:72`, `:381`, `:386`; `gateway-governance.md:78`, bottom lines 5 and 7; `corpora-aec.md` and `corpora-ms.md` corpus proposals | CONFIRMED | `docs/research/evals-sandboxing.md:14,16,17,65,66,263,386`; `finetuning.md:16,72,366,371`; `gateway-governance.md:12,14,78`; `corpora-aec.md:10,11,19`; `corpora-ms.md:9,10` | Nothing. These files are being fact-checked in parallel, so line numbers can drift; SDD authors should cite them by section |
| `gateway-governance.md:372` records the missing P4-06 dependency on the gateway | CORRECTED | `docs/research/gateway-governance.md:374` (contradiction 4); line 372 is a different item | Citation fixed in contradiction 5 |
| "a paired exact test needs at least 6 net wins"; "Wilson intervals at 80% are 67 to 89%" | CORRECTED | Exact two-sided McNemar computed here: 6-0 gives p = 0.031, 7-1 gives 0.070, 8-1 gives 0.039; `evals-sandboxing.md:14` states a 95% Wilson interval at 80% accuracy for n = 50 | Finding 7 and Finding 8 now say "6 wins with no losses, or 8 wins against 1 loss" and name the interval correctly |
| One out-of-diff comment may reject the whole review call | UNVERIFIABLE | https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28 documents 422 only as "Validation failed, or the endpoint has been spammed" | Risk tagged `[unverified]` with an instruction to confirm on the sandbox repository |
