# Addendum 03 — Firm-wide AI implementation program

| Field | Treatment |
| --- | --- |
| Status | Requested project capability; proposed delivery design and estimates |
| Date | 2026-11-06 |
| Tracking | GitHub Project 3, driven and monitored by the project tracker; implementation remains unbooked |
| Purpose | A reusable consulting blueprint that takes an engineering firm from business objectives through controlled adoption, operation and measured improvement |
| Template | Template-T1: a private planning template; not reproduced here |
| Estimate | **96 h** to produce and validate the reusable implementation kit; client engagements and software implementation are separate |
| Calendar | Unscheduled; no February 11, March 4 or March 21 delivery commitment; adopted baseline is 40 h/week with continued capstone support; see [current capacity](SCHEDULE.md) |
| Accounting | Incremental to the adopted 672 h reference, baseline SDD estimates and other addenda; the four addenda total 676 h unbooked; [machine-readable estimate](ai-implementation-program-hours.json) |

## 1. Outcome and scope

The offering is an end-to-end implementation program for a firm, including business workflows, engineering workflows and their operating model. It should answer what to adopt, why, with which data and controls, who owns it, how people learn to use it, and how the firm decides whether to expand, change or stop it. A technical demonstration is one input to that decision.

The reusable kit contains editable templates, worked synthetic examples, facilitation guides, review checklists and an executive decision brief. It does not represent an already deployed enterprise service. Its production estimate excludes building the platform, new adapters, customer integrations, data remediation, live training delivery and ongoing support. Those have their own estimates and acceptance evidence.

Use the existing [SDD set](../sdd/README.md), [reality-capture addendum](ADDENDUM-01-aec-reality-capture-vision.md), [AI-assisted design addendum](ADDENDUM-02-ai-assisted-design.md) and [visualization, digital-twin and XR addendum](ADDENDUM-04-visualization-digital-twins-xr.md) as selectable technical workstreams. Visualization production, operational twins and extended reality (XR) are specialist workflows in the firm-wide discovery, with their own users, departments and service responsibilities. A client can choose approved SaaS, a hybrid arrangement, an on-premises system, or no AI for a particular workflow. Herd and the gateway are candidates where their verified capabilities fit; purchasing or building them is not a condition of using the program.

The lifecycle is informed by Microsoft's strategy, planning, readiness, adoption and operational guidance, while this kit remains vendor-neutral. Risk work uses the NIST functions Govern, Map, Measure and Manage as organizing references; they are not a certification or a substitute for client-specific obligations. [Microsoft Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/overview), [NIST AI RMF Playbook](https://airc.nist.gov/airmf-resources/playbook/).

## 2. Template intake

This addendum was informed by a private planning template (labelled Template-T1) that is not reproduced here; its private intake and reuse record stays with access-controlled working records.

## 3. Client lifecycle, deliverables and decision gates

The program covers firm-wide discovery, then validates a small initial deployment. Broader rollout is a new authorized scope after the pilot, not a promise to automate every department. Gates below are **IP-G0–G6**, distinct from course Gates 1–4 and the capstone review.

| Stage / gate | Required deliverables | Exit evidence and decision |
| --- | --- | --- |
| Mandate / IP-G0 | Sponsor charter; outcomes and exclusions; stakeholders; discovery scope; reuse/privacy record; decision and risk logs | Named sponsor, workflow owners, funding authority and permitted data; sponsor authorizes bounded discovery |
| Readiness / IP-G1 | Interviews/workflow maps; readiness assessment; data/system inventory; scored opportunity register; baseline plan; initial effort/cost range | At least one feasible candidate has an owner, available evidence and a lawful/authorized data path; sponsor selects or rejects the pilot |
| Design / IP-G2 | Options/architecture decision; impact and threat assessment; access/effect matrix; pilot specification; acceptance profile; cost cap; rollback and support plan | Business, technical, data and security reviewers sign their decisions; required controls and qualified platform prerequisites exist before access is granted |
| Bounded pilot / IP-G3 | Versioned build/configuration and workflow card; test and evaluation report; participant training; measured outcomes; incidents/overrides; recommendation | Predeclared quality, safety, reliability and usability criteria pass; unresolved critical findings block expansion; sponsor advances, remediates or stops |
| Limited expansion / IP-G4 | Additional workflow/cohort scope; change-impact review; revised cost/capacity forecast; champion/support arrangements; monitoring | Evidence persists with the new users/data; trained reviewers and support capacity exist; each new write/external action has its own authorization |
| Operational release / IP-G5 | Approved release record; operating runbooks; restore/rollback exercise; ownership and escalation; retention/offboarding; support agreement | Service owner accepts operation and support load; approved recovery objectives are exercised; sponsor authorizes the specified release |
| Optimization / IP-G6 | Benefits/cost review; incident and adoption trends; backlog; refresh/retraining/retirement decisions; handover and exit record | Evidence supports continued investment or an explicit change/retirement; successor owns assets, credentials, obligations and unresolved work |

Every gate record contains the artifact versions, evidence links, approvers, decision, conditions, owner and next review. Remediation receives a bounded work allowance and retest criterion; an exhausted allowance triggers re-estimation or stop, never an automatic pass. Missing baseline or untested recovery is recorded as missing evidence.

For a selected visualization/twin/XR workflow, IP-G1 includes the relevant specialist team and asset owners; IP-G2 names the authoritative design sources, production approvals, operating owner and qualified target devices. Pilot and expansion criteria address the actual intended use: visual fidelity and reviewer effort for presentation production, source identity/freshness and operational usefulness for a twin, and task completion, accessibility, comfort and device performance for XR. Test a bounded project/cohort before extending to another discipline, office, asset or device class. An operational twin release additionally demonstrates stale/disconnected data handling and recovery under its agreed support model; a polished static view does not establish those capabilities.

## 4. Discovery and solution selection

The readiness interview covers leadership commitment, workflow consistency, data ownership/quality, identity and access, integration constraints, delivery skills, operating capacity, purchasing, training needs and staff concerns. Include how visualization is staffed: combined design/visualization roles, an internal studio or an external production partner; identify digital-delivery/BIM integration, physical-asset operations and XR/device support where applicable. Record tool/asset rights, source-model revision and export quality, rendering/interactive-delivery capacity, operational-data availability and refresh responsibility, target devices, accessibility needs and safe-use constraints. Record evidence and unknowns by area; do not conceal a blocking data, access or specialist-capacity problem inside an average readiness score.

The opportunity card records the problem, users, task volume, current time/error/rework, desired result, inputs, outputs, external effects, consequence of error, reviewer effort, affected groups and alternatives. Score value, feasibility, data readiness and adoption fit on an anchored 1–5 scale, with weights agreed before ranking. Report weighted opportunity score and risk separately. An unowned process, unavailable rights, prohibited action or untestable critical result is a hold regardless of its score.

Specialist opportunity prompts include AI-assisted storyboards or presentation variants from approved design, asset tagging/search and visual-consistency checks, BIM-linked scene assembly with reviewable provenance, twin-data quality or anomaly triage with an operator, and XR walkthrough preparation or contextual guidance with verified source content. Name the actual user and measurable task improvement; AI is optional in each pipeline. Visualization approval does not authorize design changes or prove engineering correctness. Twin opportunities require an identified physical-asset decision, data/update responsibility and operating owner; appearance alone is not the objective. XR content must distinguish an illustrative experience from an authoritative instruction or approved design.

The data inventory records owner/steward, system and source revision, access groups, classification, permissions and intended uses, quality/coverage, retention/deletion, geographical restrictions, connectors and downstream derivatives. Specialist fields cover source BIM/object identifiers and units, representation/asset lineage, permitted visual alterations, model-to-asset mappings, time-stamped operational observations and any XR spatial/device data. Use representative samples under approved access; do not copy an entire enterprise repository simply to assess readiness. Preserve document permissions through retrieval and test access revocation.

| Option | Required decision evidence |
| --- | --- |
| Existing approved tool / SaaS | Actual workflow fit; identity and permissions; data use/retention terms; audit/export; integration limits; lifecycle cost and exit path |
| Hybrid | Explicit local/cloud boundaries, permitted outbound data/actions, credential ownership, failure modes and duplicated operating responsibilities |
| On-premises | Qualified hardware/runtime, workload performance, patching and backup, administration, energy/storage, model/license terms and support capacity |
| Custom build / agent | Why simpler options fail; bounded tools/effects; testable benefit; maintenance owner; build/integration/operation estimates |
| Process change / no AI | Whether documentation, search, rules, scripting or workflow redesign solves the problem more cheaply or reliably |

The decision record compares a common workload and cost horizon, states uncertainties and records why alternatives were rejected. Date vendor evidence and verify it for the engagement. Do not inherit Template-T1 product availability, prices, hosting assurances or model-quality claims.

## 5. Architecture, engineering and governance workstream

Each workflow/agent card specifies its owner, users, triggers, inputs, allowed tools/actions, identity, data boundary, outputs, human decisions, failure behavior, evaluation set, version/dependencies, operational metrics and retirement path. The initial worked kit example has one read-only knowledge workflow and one draft/report workflow requiring approval for a bounded local write; examples use synthetic or independently permitted material.

The architecture pack includes current/target context and data-flow diagrams, system boundaries, identity/service-account lifecycle, least-privilege roles, secrets handling, approved model/tool inventory, access and egress controls, retention, audit evidence, incident response, backup/recovery and supplier exit. Read access, execution, document writes, external messages, procurement and production deployment are separate authorities. A broad enterprise AI policy does not grant all those actions to an agent.

The engineering playbook covers requirements, design, implementation, documentation, debugging, automated tests, code review and deployment. Use separate development/staging/production environments, protected review paths, pinned model/prompt/configuration versions and risk-appropriate regression sets. Model review can suggest defects; acceptance relies on executable checks, independent reference evidence and accountable human review. Model, corpus, tool, permission and workflow changes each receive impact review before release.

The impact assessment identifies affected people, error consequences, inappropriate use, accessibility, representation/coverage gaps, disclosure needs, data/IP restrictions and a route to challenge or correct outputs. The client assigns specialist review where necessary; the kit makes no legal, professional-engineering or regulatory compliance determination. NIST describes AI RMF as voluntary lifecycle risk guidance. [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework).

| Existing design / addendum | Use in a client program; evidence boundary |
| --- | --- |
| [SDD-00](../sdd/SDD-00-system-architecture.md) and the separate Herd project | Architecture, supported deployment, hardening, identity and serving candidates; qualify actual implemented tiers and environment before offering them |
| [SDD-05](../sdd/SDD-05-corpora-licensing.md)–[07](../sdd/SDD-07-retrieval-core.md) | Source rights/provenance, ingestion and retrieval; client corpus/connectors/access remediation are additional work |
| [SDD-08](../sdd/SDD-08-standards-check.md)–[10](../sdd/SDD-10-governance-gateway.md) | Checks, evaluation, approval and audit; domain acceptance and risk ownership remain client-specific |
| [SDD-11](../sdd/SDD-11-werd-client.md), [SDD-12](../sdd/SDD-12-finetuning.md) | Optional user experience and training capability; evaluate need and prerequisites before selecting |
| [SDD-13](../sdd/SDD-13-repo-qa-gis.md)–[16](../sdd/SDD-16-capstone.md) | Domain examples and integration evidence; capstone performance is not a client service-level commitment |
| [Addendum 01](ADDENDUM-01-aec-reality-capture-vision.md) | Reality-capture/vision opportunity cards; preserve separate geometry/visual evidence and operator-run versus governed-job boundaries |
| [Addendum 02](ADDENDUM-02-ai-assisted-design.md) | AI-assisted design opportunity cards; preserve design-review, engineering-authority and execution boundaries defined there |
| [Addendum 04](ADDENDUM-04-visualization-digital-twins-xr.md) | Specialist visualization, operational-twin and XR opportunity cards; qualify production pipelines, asset/data ownership, device support and intended-use evidence separately from authoritative design |

This program adds no shared-core API, runtime capability or claim of production readiness. SDD-00's freeze and evidence rules still apply to implementation changes; client gates cannot waive course gates or the required regression reruns.

## 6. People, decision rights and adoption

Roles may be combined in a small firm, but an accountable owner must be named for each decision. **A** owns the decision; **R** produces/operates it; **C** must be consulted; **I** receives the result. Business and data/security approvals required at IP-G2 remain explicit even when one role is accountable for the gate.

| Decision / work | Sponsor | Program lead | Workflow owner / SME | Technical lead | Data/security owner | Change lead | Service owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Charter, funding, scope and stop decision | A | R | C | C | C | C | I |
| Workflow baseline and business acceptance | I | C | A/R | C | C | C | I |
| Architecture and implementation plan | I | C | C | A/R | C | I | C |
| Data access, security controls and risk disposition | I | R | C | R | A | I | C |
| Training, communications and adoption support | I | C | C | C | C | A/R | C |
| Pilot evaluation and expansion recommendation | A | R | R | R | C | C | C |
| Release readiness, recovery and ongoing operation | I | C | C | R | C | C | A/R |
| Value review, renewal or retirement | A | R | R | C | C | C | R |

Name procurement/finance, privacy/legal and professional reviewers as additional consulted or required approvers where the engagement needs them. Record each role's weekly capacity and decision turnaround before dates are offered. The consultant cannot supply a client's sponsor, data rights, engineering sign-off or production service owner by default.

Apply the RACI to the firm's actual organization. In a small firm, one qualified person may hold several roles or a specialist partner may supply production capacity; record each responsibility and its time allocation separately. A larger firm may have a dedicated visualization lead/studio, digital-delivery/BIM integration team and XR team. Include them in discovery and budgeting rather than assigning their work implicitly to a general AI engineer. Combining roles does not remove a required independent review or transfer engineering authority.

| Specialist role | Binding into the RACI and decision boundary |
| --- | --- |
| Visualization lead / studio | Workflow owner for production quality, visual language, asset provenance and presentation acceptance; technical lead coordinates the pipeline. Design-significance claims go to the responsible designer/engineer |
| Digital-delivery / BIM integration lead | Technical responsibility for model versions, identifiers, units, export/mapping integrity and change propagation; source owners retain authority over the design records |
| Physical-asset owner and twin service owner | Asset owner owns the operational purpose and acceptance of its use; the named service owner owns feed health/freshness, integration support, access, incident response and recovery. A visualization studio does not inherit these duties by publishing a scene |
| XR lead and device operations | XR lead owns the experience's workflow acceptance, accessibility and safe-use review; service/device operations owns supported devices, deployment, updates, access and support. Name who handles a failed device or unsuitable experience |
| Responsible designer / discipline engineer | Retains authoritative design and engineering decisions, review/sign-off and constraints. Visual or AI output becomes a proposed design change only through that existing approval process |

Populate these as named owners, responsible specialists or required consultees on relevant workflow cards; mark genuinely inapplicable roles explicitly. The program sponsor still owns funding/expansion decisions, and the release gate still requires a service owner.

Training has three editable tracks: all-user literacy and approved-use boundaries; workflow-user/champion practice including verification and escalation; administrator/builder operation including access, evaluation, release and recovery. Tailor their existing role/exercise fields for studio provenance and visual-versus-design distinctions, BIM/source-change review, twin stale-data/alert escalation, and XR accessibility, comfort and device operation where selected. Each has a task-based exercise and assessment. Attendance alone does not confer production access. Provide accessible materials, clear job-impact communications, feedback channels, office hours, a versioned example library and an owner for retiring unsafe/outdated examples.

Adoption reviews examine non-use and workarounds as product/workflow evidence, not employee failure. Keep metrics aggregated where possible, disclose their purpose and access, and avoid publishing individual prompt content or productivity rankings as a default.

## 7. Measurement, economics and ongoing operation

Every metric has an owner, definition, numerator/denominator, baseline period, source, sampling method, uncertainty, target, review cadence and action threshold. Establish targets before the measured pilot; retain failures, abandoned tasks, review time and corrections. Compare similar tasks/cohorts and report learning or selection effects. A missing baseline produces an unquantified result, not a claimed saving.

| Metric | Calculation / evidence | Decision use |
| --- | --- | --- |
| Adoption and competence | Active eligible users / eligible users; practical assessment passes / assessed users; successful workflow completion / attempts | Diagnose access, training and workflow fit; do not equate logins with value |
| End-to-end effort | Baseline task effort versus AI-assisted effort including preparation, review, correction and reruns | Report net capacity change with sample size and task mix |
| Quality and rework | Accepted results / evaluated results; material defect and correction rates against a defined rubric | Compare with baseline; expansion requires the agreed quality floor |
| Safety/control operation | Unauthorized effect attempts and outcomes; approval coverage; access/egress test results; incidents and near misses | Contain violations; low incident counts do not establish safety by themselves |
| Reliability and support | Success/failure, latency, availability window, review-queue age, support demand, recovery exercise results | Establish sustainable service and reviewer capacity |
| Cost and benefit | Inference/licenses, infrastructure, integration, review/rework, training, support and exit costs; realized versus forecast benefits | Show TCO, cost per accepted task and downside/base/upside sensitivities |

The financial workbook separates one-time cost, recurring cost, internal opportunity cost and cash expenditure. Capacity released is not automatically cash saved; count a cash saving or additional revenue only when an owner verifies its realization and avoids double counting. Show assumptions, confidence and break-even sensitivity to task volume, adoption, review/rework, unit cost and quality. ROI is calculated only from an agreed benefit/cost definition over the same period; unknown benefits remain unknown. No vendor price or financial return is promised here.

The operating pack assigns monitoring/alert ownership, severity levels, escalation contacts, containment authority, service hours, cost limits, access review, retention/deletion, restore/rollback, supplier/model updates and retirement. Logs record permitted inputs or hashes, versions, actors, tool actions, approvals and outcomes with appropriate redaction; they do not claim hidden chain-of-thought access. Exercise an unauthorized-action incident, an unavailable dependency and a bad release in a tabletop or qualified staging environment. Recovery objectives and response times are agreed client criteria, not assumed 24/7 support.

For selected specialist services, extend those fields to source-model/asset revisions and licensed-content dependencies, rendering or interactive-delivery capacity, twin-feed freshness and identity mapping, operator review queues, device compatibility/updates and XR support incidents. Define how stale, missing or misaligned information is exposed to users and how an affected view/session is withdrawn. Twin monitoring does not authorize physical-system control; control actions require separately designed and approved authority. Retire derived presentations and experiences when their source or permitted use is no longer valid, with an owner for the update or withdrawal.

Handover requires a client operator to complete a representative task, access revocation and a recovery exercise using the pack. Record asset/configuration ownership, license obligations, credential transfer/rotation, outstanding risks, support/warranty boundaries, renewal costs and exit/deletion responsibilities. If a successor cannot operate the service, handover is incomplete.

A tabletop suffices for the reusable kit's rehearsal, not a real IP-G5 operational release. Client release requires an observed, scoped staging restore/rollback against the agreed recovery objectives. Where SaaS prevents backend testing, require qualified supplier recovery evidence plus tested client-controlled recovery/export/exit steps, and record remaining limits for the service owner's decision. Discussion alone cannot establish that restoration works; missing applicable recovery evidence holds the release gate.

## 8. Reusable-kit production estimate and acceptance

The **96 h** estimate covers authoring, synthetic examples, consistency review, one consolidated reviewer feedback cycle and one bounded dry-run revision. It is unmeasured planning effort, not time already spent. Each row includes its stated review/rework allowance; those allowances total **16 h within 96 h**, not another charge. Additional source material, new product research, live client delivery or additional revision cycles require re-estimation.

Visualization/twin/XR discovery, ownership and readiness fields are integrated into the existing K02–K05 templates and reviewed in K06. The kit still contains two worked synthetic workflows and three training outlines; no third specialist worked example, tool-specific curriculum or production pipeline is added to the 96 h. Specialist research, content production, device trials and client implementation are separately scoped under Addendum 04 or the engagement.

| ID / stage | Deliverable | Hours | Included review/rework | Depends on |
| --- | --- | ---: | ---: | --- |
| IP-K01 / Foundation | Private intake/reuse record, sanitized Template-T1 crosswalk, program charter, scope and executive brief/deck outline | 12 | 2 | Authorized template access; source review completed for this addendum |
| IP-K02 / Discovery | Interview/readiness guide, workflow/data inventory, anchored scoring cards and two synthetic opportunity examples | 16 | 2 | K01 |
| IP-K03 / Design | Options/TCO decision templates, architecture/control and impact-assessment pack, RACI and workflow/agent cards | 18 | 3 | K02; existing SDD/addendum boundaries |
| IP-K04 / Delivery | Pilot specification, acceptance profile, SDLC/release checklist, risk/incident/rollback and support/handover templates | 20 | 3 | K03 |
| IP-K05 / Adoption | Three training outlines and practical exercises, champion/communications plan, metric dictionary, benefits/scenario workbook and review scorecard | 18 | 3 | K02 and K04 |
| IP-K06 / Validation | Synthetic end-to-end walkthrough, arithmetic/traceability review, consolidated feedback revision and versioned release of kit | 12 | 3 | K01–K05 |
| **Total** | **Reusable implementation kit only** | **96** | **16** | **Unscheduled** |

Kit acceptance requires two synthetic workflow cards, one completed decision pack from mandate through handover, all gate/RACI/metric fields populated or explicitly not applicable, and no unexplained blanks. One worked scenario must be held or stopped because its evidence fails. Reconcile the financial example from task observations to totals, demonstrate how adverse rework/cost assumptions change the recommendation, and complete the incident/rollback tabletop with recorded decisions. A reviewer must be able to follow the pack without Template-T1. Source-boundary review and local link/estimate checks must pass; unresolved production tests remain visibly unexecuted.

These are documentation and rehearsal deliverables. They do not establish that a real client adopted AI, that the software is implemented, that a service was recovered, or that an ROI target was achieved. Preserve the existing Core/gate scope. The adopted 40 h/week calendar compares 672 reference hours with 800 gross hours (782 h before D-PLAN.55/.56); [SCHEDULE.md](SCHEDULE.md) records the unresolved fit against the larger SDD scope. Its 799.25/833.25 h Core-only diagnostics omit named Full capabilities and the separate 676 h addenda. This reusable kit remains 96 h unbooked; client engagement effort below stays separate. Neither calendar adoption nor this addendum creates spare capacity or a delivery date.

## 9. Illustrative client engagement effort — separate from product build

For estimation practice only, assume one small client unit, one existing qualified platform, up to two bounded workflows, available data owners, an existing identity system and one pilot cohort of up to ten users. The ranges below are attended **person-hours**, not elapsed weeks, prices or commitments. Provider hours cover discovery, configuration/integration of existing capabilities, validation and enablement; client hours cover workshops, decisions, data/access work, review, training and operational acceptance. Include one bounded remediation/retest cycle within each range and document its allocation in the statement of work.

| Engagement work | Provider h | Client-team h | Principal roles |
| --- | ---: | ---: | --- |
| Mandate, readiness and workflow/data discovery | 24–40 | 20–36 | Program lead; sponsor; workflow/data owners |
| Architecture, controls, procurement and pilot specification | 24–40 | 16–28 | Technical lead; security/data; procurement; workflow owner |
| Bounded pilot configuration/integration and evaluation | 60–100 | 32–60 | Technical lead; testers/SMEs; pilot users; security |
| Enablement, limited rollout and operational handover | 32–48 | 28–44 | Change lead; champions; service owner; pilot users |
| Initial value/operations review and next-scope decision | 16–24 | 12–20 | Program lead; sponsor; finance; service/workflow owners |
| **Illustrative total** | **156–252** | **108–188** | **264–440 person-hours across both parties** |

These hours are not added to the solo product-build ledger or the 96 h kit estimate. Custom software, new connectors, major data cleanup, new hardware, procurement/legal waiting, production support beyond the agreed review, broad departmental rollout and specialist design/reality-capture processing are excluded and separately scoped. Visualization asset/presentation production, BIM-to-interactive pipelines, operational-twin feeds/commissioning, XR content and device trials/support are also separate work; these client ranges do not estimate that specialist delivery. Provider/client assignments prevent the same meeting or task from being charged twice to one role; simultaneous attendees still consume separate person-hours. Rates, travel and pass-through charges belong in an engagement-specific commercial agreement.

## 10. Decisions and handoff

Before scheduling kit production, confirm the initial buyer/workflow emphasis, reviewer availability and destination/ownership of the private intake record. Before offering a client engagement, agree the pilot boundary, staffing and decision turnaround, data permissions, technology readiness, measurable acceptance thresholds, support responsibilities and commercial scope. Revisit the source crosswalk if the user supplies a revised Template-T1; do not silently substitute its claims for validated evidence.

Implementation starts with IP-K01 and keeps approved generic templates separate from private client working records. No production access, source copying, external communications or deployment is authorized by this document. Gate and source-review decisions are recorded by the responsible people during the engagement; this addendum does not mark them approved.
