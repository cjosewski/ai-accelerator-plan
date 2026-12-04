# GitHub Project population — November 7, 2026

The approved milestone backlog is populated in Project 3. Start with the Delivery plan view; use [backlog operations](BACKLOG.md) to maintain it from the owning sources.

## Verified result

| Result | Verified count |
| --- | ---: |
| New issues | 219: 215 milestone leaves and four addendum parents |
| Existing delivery/gate issues enriched | 45 |
| Native child-to-parent relationships | 215 |
| Native prerequisite relationships | 74 |
| New focused views | 7; three original views preserved |
| Project items after population | 266 |

All 47 original issue identities, titles, states, assignees, milestones, human body content and original labels were preserved. All 45 baseline Start/End dates and manual Status values were unchanged. Five accepted Herd interface milestones still refer to closed issue #2. Retired MP9/#32 and legacy blog/#37 were preserved.

The one-time Status check processed all 219 new identities and preserved their existing values; it performed zero Status writes. New milestone and addendum dates remain blank. The four addendum parents are reality capture/vision #49, AI-assisted design #50, AI implementation kit #51, and visualization/twins/XR #52. Their identities are recorded in [project.json](../project.json).

## Views

| View | Purpose |
| --- | --- |
| Delivery plan | The 39 reference deliverables and six gates |
| Current work | Items marked In Progress or This phase |
| Herd (view deleted November 28, D-PLAN.55) | Herd implementation and qualification |
| Shared platform | Shared components and governance |
| Domain projects | GIS, AEC and modeling/simulation |
| Addenda | The four additional workstreams |
| All milestones | Milestone leaves, estimates and parent relationships |

## Estimate boundaries

The 215 new leaves carry **2362.75 h of source estimates**: 1707 h component inventory minus 31.75 h accepted Herd interface references, plus 676 h addenda and 11.5 h separate environment preparation. Parent numeric estimates are blank to prevent duplicate totals. This inventory is not remaining effort or a capacity-validated forecast; some open milestones contain previously completed slices.

The **782 h reference calendar remains unchanged**. The addenda remain additional and unbooked; environment preparation remains outside P1-01's course allowance. Population does not approve unresolved course adaptations or technical choices, certify gates, or schedule new milestones. The baseline monitor still reports P1-01 overdue against its existing November 5 reference end; that requires an execution/planning decision, not an automatic date change.

## Evidence and maintenance

- Independent live verification passed **2,560 checks**, with zero failures or backlog warnings. Read-only schedule, backlog and view audits found zero managed drift.
- **88 tests passed**, all three generator checks passed, and workspace documentation links passed.
- The published source and identity revision passed hosted documentation validation on November 7; run records are not kept in this repository.
- The hosted monitor verified baseline membership/dates, backlog metadata/relationships and configured views. The daily workflow remains read-only.
- backlog-state.json, project-view-state.json and backlog-initialization.json preserve reviewed identities and receipts. GitHub issues continue to own live execution state.

Raw before/after snapshots and the detailed verification report remain in ignored `reports/backlog-population/`. The original-view comparison covers captured identity, name, number, layout and filter; original visible-field settings were not captured. The operation addressed only the seven newly owned views. Read [PROJECT-TRACKING.md](PROJECT-TRACKING.md) and [BACKLOG.md](BACKLOG.md) for ongoing ownership and recovery rules.
