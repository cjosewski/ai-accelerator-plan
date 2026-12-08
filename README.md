# AI Accelerator program plan

Program planning and documentation for AI Accelerator Track 5: governed agentic tooling for engineering codebases across GIS, AEC and modeling/simulation, served by Herd.

Start with the **[documentation index](docs/README.md)** and **[current handoff](HANDOFF.md)**. [Documentation ownership](docs/DOCUMENTATION.md) defines the authoritative location for each maintained subject.

## Planning and execution

- [project.json](project.json) is the editable reference schedule registry: 37 deliverables, six gates, explicit issue identities, dates, reference allowances and dependencies.
- [Generated schedule](docs/generated/schedule.md) and [Gantt](docs/generated/schedule-gantt.html) are generated views. The populated workbook is a local, untracked export (`python tools/generate_schedule.py --workbook`).
- [Schedule and capacity](docs/plan/SCHEDULE.md) distinguishes the 672 h reference from engineering estimates and the separate 676 h addenda.
- GitHub issues own current execution checklists, blockers and completion discussion. Project 3 is the live coordination view; manual Status remains user-maintained.
- [Project operations](docs/PROJECT-TRACKING.md) describes read-only monitoring and deliberate, approved membership/date synchronization.
- [Implementation backlog](docs/generated/backlog.md) derives the component/addendum milestones and separate environment packages from their owning sources. [Backlog operations](docs/BACKLOG.md) covers issue population, source blocks, relationships, estimates and focused Project views.

Current work: [P1-01 — Courses 1–8](docs/progress/P1-01.md). Herd, including the accepted P1-02 Herd interface (November 7, 2026), is the separate Herd project (D-PLAN.55); its program records are maintained outside this repository. MP1 is #4/P1-03, MP3 is #10/P2-02, and the General prerequisite is #3/P3-08.

The November 14 adopted calendar is 40 project hours/week, February 11 last lecture, April 20 demo and May 27 product release, with capstone work continuing past the target if needed. Course time sits outside the 40 h (D-PLAN.7). The [reconciled implementation forecast](docs/plan/IMPLEMENTATION-PLAN.md) applies that capacity clarification to the combined scope; it does not change the adopted registry dates. The 672 reference hours remain separate from engineering estimates and actual effort. All three domains remain Must; assessment adaptations are Chad's recorded decisions (D-PLAN.54).

## Documentation and code

Program scope, decisions, research and integration architecture live here. The [SDD index](docs/sdd/README.md) links reviewed component contracts in their owning code repositories. Components without a repository remain central until an explicit handoff.

[Acceptance summaries](docs/acceptance/README.md) link retained evidence outside Git. Historical sources and superseded plans are kept outside this repository, so they never compete with current authorities. The workspace root contains short pointers; it is not another documentation repository.

## Maintain the plan

From this repository:

```text
python tools/generate_schedule.py
python tools/generate_schedule.py --check
python tools/generate_backlog.py --check
python tools/generate_parent_issues.py --check
python tools/check_docs.py --workspace
python -m unittest discover -s tests
python tools/project_tracker.py --output-dir reports
python tools/backlog_tracker.py --output-dir reports/backlog-monitor
python tools/project_views.py --output-dir reports/project-views
```

Use WSL2 for Python work. On native Windows, supply the current program-timezone date via `--as-of YYYY-MM-DD` if timezone data is unavailable. Generated reports remain ignored.

The read-only Actions monitor is configured for daily/manual baseline, backlog and view audits using `AIA_PROJECT_TOKEN`; it publishes pass/fail only, and full reports are run locally; verify its published run before claiming hosted coverage. Authorized local tools have separate ownership: schedule apply handles baseline membership/dates, backlog apply handles source-derived issue metadata and relationships, and the view tool handles the six `AIA ·` views. Human Status and completion remain user-maintained, apart from the explicit one-time initialization of newly created blank items. This repository is private, with a screened public copy (D-PLAN.68); Project 3 stays private. Raw evidence, private source templates, course material, personal details and third-party proprietary or confidential material stay out of it; every change follows the public-content rule.
