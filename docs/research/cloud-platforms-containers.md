# Cloud model platforms and container isolation: Amazon Bedrock, Microsoft Foundry, Docker — research brief
_Feeds: SDD-10 (MS-10 controlled egress), SDD-00 D-00.5 and D-00.9, IMPLEMENTATION-PLAN open item 5. Researched 2026-11-14. Status: first pass; primary sources opened 2026-11-14 where marked (see verification log)._

Conventions: every recommendation is `PROPOSED` (Chad decides). `[unverified]` marks a claim not confirmed against a primary source. "Secondary" marks a claim taken from a non-primary page. Nothing here is built; the gateway's cloud tier is SDD-10 MS-10 (Full, 12 h, not started). No estimate in this brief is booked.

## Why this brief exists

The plan positions the product as a hybrid of cloud and local models (D-PLAN.35) and describes the cloud tier as "the cloud models a firm already pays for". Mid-to-large engineering firms usually reach frontier models through an enterprise platform, most often Amazon Bedrock or Microsoft Foundry (formerly Azure AI Foundry), because that is where their data-processing agreements, network controls and logs already sit. The existing briefs ([gateway-governance](gateway-governance.md), [evals-sandboxing](evals-sandboxing.md)) cover the gateway's own policy, audit and sandbox, but not how those platforms' controls fit underneath it, and not Docker's newer agent-isolation products. Owner request, 2026-11-14 (D-PLAN.37).

## Bottom line

1. **Cloud data terms are set per model, not per platform.** On Bedrock, the default data-retention mode is zero retention, but Claude Fable 5, 5.1 and 5.2 require mode `aws_review`: prompts and completions are kept inside the AWS boundary for up to 30 days and may be reviewed by AWS, because the model provider requires human review as a condition of access. A routing rule that says "Bedrock is cleared for `internal`" is therefore wrong; the rule has to name the platform, the model and its retention mode.
2. **The terms can change under a firm.** At Fable 5's launch on 2026-06-09, its only Bedrock mode shared data with Anthropic and, in AWS's words, data would leave AWS's data and security boundary. AWS later replaced this with in-boundary `aws_review` and stopped content sharing with providers. The gateway should check the platform's reported setting at start-up and refuse to route if it no longer matches the cleared profile.
3. **On Foundry, who processes the data depends on the model's seller.** For Claude in Foundry, Anthropic is the seller and operator and an independent data processor for prompts and outputs, under Anthropic's terms, with two hosting options (on Azure or on Anthropic infrastructure). Azure-sold models (Azure OpenAI and other "Azure Direct Models") fall under Microsoft's own data commitments. A firm that believes "everything on Azure is under our Microsoft DPA" may be wrong for third-party models.
4. **Platform guardrails filter content; they do not classify the firm's data or identify the person.** Bedrock Guardrails and Foundry content filters screen for harm categories, jailbreaks and (Bedrock) PII patterns. They do not know that a file is a client's NDA project. Bedrock's invocation log records the IAM role that called, usually a shared application role, not the engineer. The gateway's label, per-person identity, approval and hash-chained audit stay the control point; platform guardrails and logs are an extra layer and the firm's own second record.
5. **Docker has moved into agent governance, and three of its products touch this plan.** Docker Sandboxes run each coding agent in its own microVM, with organization policies for network, filesystem and MCP access and audit logs. The MCP Gateway runs MCP servers in separate containers with central configuration and credential injection (MCP Catalog and Toolkit is labelled beta). Docker Model Runner serves local models behind an OpenAI-compatible API and overlaps Herd. None replaces the gateway's approval and audit; Sandboxes is the strongest candidate to add.
6. **The existing sandbox decision stands for Core.** The test generator and review bot already run generated code in pinned, network-less containers through Docker in a Linux or WSL2 development environment (SDD-14 C-2, SDD-15 FR-5). The earlier note that Docker Desktop licensing does not carry to a mid-to-large firm (evals-sandboxing option C1) still applies to anything deployed at a client.

## Findings

### 1. Amazon Bedrock

**Data handling (primary).** AWS runs one model deployment account per model provider per Region, and model providers have no access to those accounts, to Bedrock logs, or to customer prompts and completions ([Bedrock data protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)).

**Retention modes (primary).** The [data retention page](https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html) lists modes, `none` meaning zero retention. Some providers require Amazon to conduct human review as a condition of access, and the `aws_review` mode is then required. For Claude Fable 5, 5.1 and 5.2, prompts and completions are retained within the AWS boundary for up to 30 days and may be reviewed by AWS. AWS reviews content only for models whose provider requires it. Retention is configured through the API and CLI (`aws bedrock get-account-data-retention` reads the account setting; secondary for the command name).

**History of the change (primary plus secondary).** AWS's [Fable 5 launch post](https://aws.amazon.com/blogs/aws/anthropic-claude-fable-5-on-aws-mythos-class-capabilities-with-built-in-safeguards-now-available/) described a `provider_data_share` mode under which Anthropic required 30-day retention and human review, and stated that once a customer opted in, data would leave AWS's data and security boundary. The same post, as updated, says content sharing with model providers is no longer supported and that accounts already set to `provider_data_share` can keep using the models that need `aws_review`. Secondary coverage (InfoQ via several outlets, 2026-06-20) reported the original mode as the only allowed one and as a break in Bedrock's procurement pitch. Separately, Anthropic suspended Fable and Mythos access on 2026-06-12 to comply with US export controls and restored it on 2026-07-01 ([Anthropic statement](https://www.anthropic.com/news/fable-mythos-access)). For the plan, the lesson is that a cleared cloud route can lose its clearance or its availability with little notice.

**Older Claude models.** Secondary pages quoting the AWS docs say there is no data-retention change for Claude models released before Fable 5 `[unverified]` against the current AWS page.

**Guardrails.** Bedrock Guardrails evaluate inputs and outputs with content filters, denied topics, word filters and sensitive-information filters that block or mask PII (secondary: AWS training material and AWS Builder articles). A guardrail can be made mandatory with the `bedrock:GuardrailIdentifier` IAM condition, and an AWS Organizations Bedrock policy can enforce a guardrail version across accounts (secondary `[unverified]`).

**Audit (primary plus secondary).** Model invocation logging is off by default; when enabled it collects request and response data, the IAM role and metadata to CloudWatch Logs or S3, and the customer owns that data ([AWS security reference architecture, generative AI inference](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/gen-ai-model-inference.html)). CloudTrail records the API call as metadata without bodies (secondary). The logged identity is the assumed role and session name, typically a shared application role, not the natural person (secondary, a security vendor's analysis).

**Network.** PrivateLink gives private connectivity from a VPC to the Bedrock endpoint without public IPs (AWS reference architecture, primary). From a firm's office, private access needs Direct Connect or VPN to that VPC (secondary).

### 2. Microsoft Foundry (formerly Azure AI Foundry)

**Claude in Foundry (primary).** Anthropic is the seller and operator of Claude models in Foundry and acts as an independent data processor for prompts and outputs; Claude in Foundry uses Anthropic safety systems supported by Microsoft; automatic safeguards can flag content for Anthropic Trust & Safety review on an exceptions-only basis ([Foundry: Claude data privacy](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/claude-models/data-privacy)). Two hosting options exist, hosted on Azure and hosted on Anthropic infrastructure; data handling depends on the choice, and some API features are available only on the Anthropic-hosted option ([hosting comparison](https://learn.microsoft.com/en-my/Azure/foundry/foundry-models/concepts/claude-models-hosting-comparison)). Microsoft processes the API deployment infrastructure, endpoint and certain billing data under its DPA (Microsoft Q&A answers, secondary).

**Azure-sold models (primary, translated page).** For models sold by Azure, including Azure OpenAI, Microsoft's documentation states prompts, completions, embeddings and training data are not available to other customers, are not provided to OpenAI or other model providers, are not used by those providers to improve their models, and are not used to train generative foundation models without the customer's permission. Read on the Japanese rendering of the [Azure OpenAI data privacy page](https://learn.microsoft.com/ja-jp/azure/foundry/responsible-ai/openai/data-privacy); confirm against the English page before quoting.

**Content safety (primary).** When content filtering is enabled, Azure AI Content Safety screens prompts and outputs for harmful-content categories in real time; data sent to Content Safety stays in the chosen Region and is not used to train its models ([Content Safety data privacy](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/content-safety/data-privacy)). The filters check harm categories and jailbreak attempts, not the firm's data classification (secondary, a security vendor's analysis).

**Identity, network, logs (secondary).** Entra ID governs who may call an endpoint, private endpoints set the network path, and diagnostic settings decide what is logged about each call. Per-model data-retention exceptions for Fable-class models on Foundry: secondary sources say Mythos-class retention applies on every platform, including Foundry, regardless of zero-retention agreements `[unverified]`.

### 3. Docker

**Docker Sandboxes (primary).** Each agent runs in a dedicated microVM; agents can build and run containers inside it without access to the host Docker daemon ([Docker blog, 2026-01-30](https://www.docker.com/blog/docker-sandboxes-run-claude-code-and-other-coding-agents/)). Sandbox governance (`sbx policy`) controls what sandboxes can reach and audits their activity; organization policies cover network, filesystem and MCP; audit logs are available; some sub-features are marked experimental ([Docker AI overview](https://docs.docker.com/ai-overview/)). Sandboxes include an MCP gateway: servers are registered once on the host and exposed to agents inside sandboxes ([Sandboxes MCP gateway](https://docs.docker.com/ai/sandboxes/mcp-gateway/)). In January 2026 Docker listed Linux support as upcoming; current support on Windows with WSL2 is `[unverified]`.

**MCP Gateway and Toolkit (primary plus secondary).** The Toolkit manages MCP connections and is labelled beta (Docker AI overview). The gateway runs MCP servers in separate containers, manages configuration in one place and injects credentials (SD Times, secondary). A profile decides which catalog servers a client sees (secondary).

**Model Runner (primary plus secondary).** Serves LLMs locally with an OpenAI-compatible API through `docker model` (Docker AI overview), and Docker documents an Anthropic-compatible endpoint for Claude Code ([Docker blog, 2026-03-13](https://www.docker.com/blog/run-claude-code-with-docker/)). One trade review calls it suitable for prototyping rather than production (SD Times, secondary).

**Hardened Images.** Listed under supply-chain security in Docker's docs; a secondary page says agents in sandboxes can be locked to Hardened Images package sources `[unverified]`.

## How this maps onto the plan

| Plan element | Today | What this brief adds (`PROPOSED`) |
| --- | --- | --- |
| Registry entry (gateway-governance §5) | `location: local` or `cloud`, `max_label` | A **terms profile** per cloud entry: platform, account or project, Region, model ID, data processor, retention mode, human review, training use, network path (PrivateLink, private endpoint or public), platform guardrail ID. `max_label` is derived from the profile by a written rule, not typed by hand |
| Egress (SDD-10 FR-27, TB-3) | Secret scan before any off-box call | Add a start-up and periodic **terms check** where the platform exposes one (Bedrock's data-retention setting); a mismatch marks the entry `down` and routing fails closed with an audit event |
| Labels (D-00.9) | Only `public` may reach cloud | Candidate rule for open item 5: `internal` may reach a zero-retention, private-network, no-human-review entry the firm has cleared; `restricted` and `controlled` never reach cloud; any entry with retention or human review (for example Fable 5.x on Bedrock) is `public`-only unless Chad decides otherwise |
| Audit (SDD-10 FR-28) | Gateway hash chain | Record the platform's request ID in `model.called` so the firm can join the gateway record (who, which approval) to the platform's invocation log (what the platform saw) |
| Platform guardrails | Not mentioned | Optional second layer the firm configures; a guardrail block returns as a refusal and is audited. Never relied on for data classification |
| Sandbox (SDD-14, SDD-15) | runc containers by digest, no network | Unchanged for Core. Evaluate Docker Sandboxes as the isolation layer when the product governs third-party coding agents on engineers' workstations (the MCP facade, SDD-10 Full) |
| MCP facade (SDD-10 Full) | Gateway offers governed tools | Docker's MCP Gateway can host third-party MCP servers behind it; the approval decision stays in the gateway |
| Local serving (Herd) | Herd plus llama.cpp, MLX, vLLM | Model Runner is a competing product, not a dependency |

## Options and trade-offs

### A. How the gateway calls Bedrock and Foundry

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| A1. One cloud adapter per platform's native API (Bedrock Converse or InvokeModel; Foundry's model endpoints) | More code; each SDK is a new dependency | Uses the firm's own IAM or Entra credentials, Regions and private endpoints; easiest to pass a security review |
| A2. Anthropic's or OpenAI's API directly | Least code | Bypasses the platform agreements the firm already holds; weakest story for this buyer |
| A3. An OpenAI-compatible endpoint where the platform offers one | Reuses the existing `ModelClient` transport | Depends on per-platform compatibility, which is `[unverified]` for both platforms and the Claude models in particular |

### B. Isolation for third-party coding agents on a workstation

| Option | Solo developer | Enterprise buyer |
| --- | --- | --- |
| B1. Current runc container per run | Built into the plan already | Shares the host kernel; adequate for the plan's own generated code |
| B2. Docker Sandboxes microVM per agent | Windows/WSL2 support unverified; product is new | Stronger boundary with org policy and audit; Docker Desktop licensing applies |
| B3. No isolation, approvals only | Nothing to build | Not defensible once agents can execute commands |

## Recommended defaults (`PROPOSED`)

1. Keep the gateway as the single control point; treat platform guardrails and logs as defence in depth.
2. Add the terms profile and terms check to SDD-10 MS-10's scope review before Gate 3; estimate them then.
3. Prefer option A1 for a firm's existing Bedrock or Foundry account; choose the first platform to build against after asking target firms which they use (open item).
4. Use the candidate label rule above as the starting proposal for open item 5.
5. Keep the Core sandbox as designed; track Docker Sandboxes as a Full or later option and re-check its Windows support before any commitment.
6. Do not adopt Docker Model Runner; Herd remains the local serving manager.

## Risks, gotchas and unknowns

- **Terms drift.** Retention, review and availability of the newest models changed twice within a month of Fable 5's launch. Any document that says "your data never leaves the boundary" must name the model and the date.
- **The newest model and the strictest data class may be incompatible.** A firm with a zero-retention requirement cannot use a model that requires retention; the gateway should make that visible, not route around it.
- **Shared-role identity.** Without the gateway, a firm's Bedrock log cannot say which engineer sent which prompt.
- **Docker Desktop licensing** for client deployments (evals-sandboxing C1); Docker Engine is the client-side alternative but does not include Sandboxes `[unverified]`.
- **Google Vertex AI** is the third major platform and is not researched here.

## Things that contradict the plan's assumptions

- The plan treats "cloud" as one location with one label ceiling. In practice each platform-and-model pair has its own terms, and they can change.
- IMPLEMENTATION-PLAN open item 5 asks which data classes may reach which cloud services "under what agreement terms (for example no retention, no training)". On Bedrock the retention mode is a per-model technical setting the gateway can read, not only a contract term.

## Sources

- AWS, Amazon Bedrock data protection — https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html
- AWS, Amazon Bedrock data retention — https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html
- AWS News Blog, Anthropic Claude Fable 5 on AWS — https://aws.amazon.com/blogs/aws/anthropic-claude-fable-5-on-aws-mythos-class-capabilities-with-built-in-safeguards-now-available/
- AWS Prescriptive Guidance, generative AI model inference — https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/gen-ai-model-inference.html
- Anthropic, Fable and Mythos access statement — https://www.anthropic.com/news/fable-mythos-access
- Microsoft Learn, Claude models in Foundry: data privacy — https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/claude-models/data-privacy
- Microsoft Learn, Claude hosting comparison — https://learn.microsoft.com/en-my/Azure/foundry/foundry-models/concepts/claude-models-hosting-comparison
- Microsoft Learn, Azure OpenAI data privacy (Japanese rendering) — https://learn.microsoft.com/ja-jp/azure/foundry/responsible-ai/openai/data-privacy
- Microsoft Learn, Azure AI Content Safety data privacy — https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/content-safety/data-privacy
- Docker Docs, AI overview — https://docs.docker.com/ai-overview/
- Docker Docs, Sandboxes MCP gateway — https://docs.docker.com/ai/sandboxes/mcp-gateway/
- Docker Blog, Docker Sandboxes (2026-01-30) — https://www.docker.com/blog/docker-sandboxes-run-claude-code-and-other-coding-agents/
- Docker Blog, Run Claude Code with Docker (2026-03-13) — https://www.docker.com/blog/run-claude-code-with-docker/
- Secondary: SD Times, "Docker isn't just about containers anymore" — https://sdtimes.com/ai/docker-isnt-just-about-containers-anymore/
- Secondary: DeepInspect, Bedrock security and Foundry DLP analyses — https://www.deepinspect.ai/blog/aws-bedrock-security, https://www.deepinspect.ai/blog/azure-ai-foundry-dlp
- Secondary: Stackmaven summary of InfoQ's 2026-06-20 report — https://stackmaven.io/news/bedrock-fable-5-data-share-requirement/

## Verification log (2026-11-14)

| Claim | Verdict | Evidence |
| --- | --- | --- |
| Model providers have no access to Bedrock deployment accounts, logs, prompts or completions | CONFIRMED | Bedrock data protection page, opened 2026-11-14 |
| Fable 5, 5.1, 5.2 require `aws_review`; up to 30 days in the AWS boundary; possible AWS review | CONFIRMED (search extract of the AWS page) | Bedrock data retention page; full-page read not completed |
| Launch-time `provider_data_share` left the AWS boundary; later replaced | CONFIRMED (AWS blog extract) | AWS News Blog launch post as updated |
| Earlier Claude models unchanged | UNVERIFIED | Secondary pages quoting AWS |
| Claude in Foundry: Anthropic independent processor; two hosting options | CONFIRMED | Microsoft Learn Claude data privacy and hosting comparison |
| Azure-sold model data commitments | CONFIRMED in translation | Japanese rendering of the Azure OpenAI data privacy page |
| Content Safety stays in Region, no training | CONFIRMED | Microsoft Learn Content Safety data privacy |
| Docker Sandboxes microVM per agent; org policies; audit logs; MCP Toolkit beta | CONFIRMED | Docker blog 2026-01-30; Docker AI overview |
| Sandboxes on Windows/WSL2 | UNVERIFIED | Not stated on the overview page |
| Guardrail enforcement by IAM condition and Organizations policy | UNVERIFIED | Secondary only |
