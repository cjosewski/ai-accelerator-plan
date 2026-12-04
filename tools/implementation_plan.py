#!/usr/bin/env python3
"""Compute the execution calendar in docs/plan/IMPLEMENTATION-PLAN.md.

The plan sequence, capacity assumptions and non-SDD allowances are authored
below. Milestone titles, tiers, hours and issue numbers are read from
docs/generated/backlog.json and backlog-state.json, so this file never
restates an SDD estimate. A copy without backlog-state.json omits per-milestone
issue numbers; without tracker-settings.json
issue numbers render as plain text.

    python tools/implementation_plan.py            # rewrite the generated blocks
    python tools/implementation_plan.py --check    # exit 1 if the blocks are stale

The November 14 calendar was adopted into project.json. This generator now
produces the reconciled 40-hour forecast; the adopted registry remains unchanged
until the owner adopts the revised dates there.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "plan" / "IMPLEMENTATION-PLAN.md"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

SETTINGS = tracker_settings.read(ROOT)

# ---------------------------------------------------------------- capacity
WEEK1_START = dt.date(2026, 11, 2)          # planning week 1 (reference calendar start)
FIRST_PLANNED_WEEK = 2                      # week of Nov 9
LAST_LIVE_WEEK = 15                         # last week of the reference live window
LIVE_WEEK_HOURS = 40.0                      # D-PLAN.7: course time sits outside the 40 h
POST_WEEK_HOURS = 40.0
WEEK_OVERRIDES = {
    2: (36.0, "Starts Tuesday Nov 10"),
    4: (32.0, "Thanksgiving"),
    8: (24.0, "Christmas"),
    9: (32.0, "New Year"),
}
LAST_LECTURE = dt.date(2027, 2, 11)

# ---------------------------------------------------------------- sequence
# ("block", id, stage, bucket, title, hours-or-None, [milestone keys], [issues])
# ("gate", id, title, issue)
C, F, K, E, O, R = "Core", "Selected Full", "Course and outputs", "Environment", "Retained overlap", "Reserve"
A = "Design addendum"


def ms(sdd: str, *nums: int) -> list[str]:
    return [f"SDD-{sdd}:MS-{n}" for n in nums]


SEQUENCE = [
    # Stage 1 — foundations
    ("block", "A1", 1, K, "Mini-courses, block 1 remainder (P1-01)", 8.0, [], [1]),
    ("block", "A2", 1, E, "Gateway and engine plumbing and serving/fine-tune qualification", None,
     ["ENV:GAP-00.5", "ENV:GAP-00.6"], []),
    ("block", "A3", 1, K, "Mini Project 1 (P1-03)", 26.0, [], [4]),
    ("block", "A4", 1, C, "Platform scaffold and three corpora verified (SDD-05)", None, ms("05", 1, 2, 3, 4, 5), []),
    ("gate", "G1", "Gate 1: corpora chosen and licensed", 40),
    ("block", "A5", 1, K, "Mini Project 2 (P1-04)", 22.0, [], [5]),
    ("block", "A6", 1, K, "Portfolio site: scaffold and deploy (P1-06)", 8.0, [], [8]),
    ("block", "A7", 1, C, "Fine-tune pool and consumer entries (SDD-05)", None, ms("05", 6), []),
    ("block", "A8", 1, O, "Code-task datasets (P1-05 added scope)", 10.0, [], [6]),
    # Stage 2 — core skills
    ("block", "B1", 2, K, "Mini-courses, block 2 (P2-01)", 12.0, [], [9]),
    ("block", "B2", 2, K, "Mini Project 3 (P2-02)", 20.0, [], [10]),
    ("block", "B3", 2, C, "Engineering-aware chunker (SDD-06)", None, ms("06", 0, 1, 2, 3, 4, 5), []),
    ("gate", "G2", "Gate 2: chunker parses all three domains", 41),
    ("block", "B4", 2, K, "Open-source contribution: choose the issue and open the PR (P2-06, first half)", 8.0, [], [35]),
    ("block", "B5", 2, K, "Mini Project 4 (P2-03)", 24.0, [], [11]),
    ("block", "B6", 2, C, "Repository-scale retrieval (SDD-07)", None, ms("07", 1, 2, 3, 4, 5), []),
    ("block", "B7", 2, O, "Dependency-graph retrieval (P2-05 added scope; lands before the freeze)", 6.0, [], [13]),
    # Stage 3 — specialization inside the live window
    ("block", "C1", 3, K, "Mini-courses, block 3 (P3-01)", 12.0, [], [16]),
    ("block", "C2", 3, C, "Fine-tune harness, numeric functions, export path (SDD-12)", None, ms("12", 1, 2, 3), []),
    ("block", "C3", 3, C, "Mini Project 5 (SDD-12, P3-03)", None, ms("12", 4), []),
    ("block", "C4", 3, K, "Mini-courses, block 4 (P4-01)", 8.0, [], [23]),
    ("block", "C5", 3, K, "Mini Project 6 (P4-02)", 30.0, [], [24]),
    ("block", "C6", 3, K, "Mini Project 7 (P4-03)", 24.0, [], [25]),
    ("block", "C7", 3, C, "Standards checker: engine, literal drift, design-code coefficients, noise (SDD-08)", None,
     ms("08", 1, 2, 3, 5), []),
    ("block", "C8", 3, K, "Open-source contribution: review follow-up through merge (P2-06, second half)", 8.0, [], [35]),
    ("block", "C9", 3, K, "Mini-courses, block 5 (P4-07)", 12.0, [], [30]),
    ("block", "C10", 3, K, "Mini Project 8 (P4-08)", 26.0, [], [31]),
    ("gate", "L", "Mini-course and Mini Projects 1–8 forecast completion (not a deadline)", None),
    # Stage 4 — outputs, governance, Gate 3
    ("block", "D1", 4, K, "Research-paper blog (P3-07)", 8.0, [], [22]),
    ("block", "D2", 4, K, "Persona-specific blog for engineering-firm decision-makers (P4-09)", 8.0, [], [29]),
    ("block", "D3", 4, K, "Engineering blog for a general audience (P4-10)", 8.0, [], [36]),
    ("block", "D4", 4, K, "Portfolio outputs (P4-11)", 6.0, [], [38]),
    ("block", "D5", 4, K, "Portfolio milestones (P4-12)", 10.0, [], [48]),
    ("block", "D6", 4, C, "Eval harness (SDD-09)", None, ms("09", 1, 2, 3, 4, 5, 6), []),
    ("block", "D7", 4, C, "Governance gateway (SDD-10) with the checker call sites (SDD-08 MS-4)", None,
     ms("10", 1, 2, 3, 4) + ms("08", 4) + ms("10", 5, 6), []),
    ("block", "D10", 4, C, "Need-to-know access control: compartments, one decision point, audited decisions (CR-01, D-PLAN.41)",
     18.0, [], []),
    ("block", "D8", 4, F, "Cloud model routing: controlled egress and evidence lifecycle (SDD-10)", None, ms("10", 10), []),
    ("block", "D9", 4, R, "Gate 3 reserve: integration defects and the real rehearsal", 12.0, [], []),
    ("gate", "G3", "Gate 3: real checker, gateway, harness and retrieval pass together; freeze/core tagged", 42),
    # Stage 5 — domain projects, Gate 4
    ("block", "E1", 5, C, "Domain project: Repo Q&A Assistant, GIS (SDD-13)", None, ms("13", 1, 2, 3, 4, 5), []),
    ("block", "E2", 5, C, "Domain project: PR Review Bot, AEC (SDD-14)", None, ms("14", 1, 2, 3, 4, 5), []),
    ("block", "E3", 5, C, "Domain project: Test Generator, M&S (SDD-15)", None, ms("15", 1, 2, 3, 4, 5, 6), []),
    ("block", "E4", 5, C, "Cross-project Gate 4 review (SDD-09)", None, ms("09", 13), []),
    ("block", "E5", 5, R, "Gate 4 reserve: re-runs against the frozen core", 12.0, [], []),
    ("gate", "G4", "Gate 4: three domain projects pass on one frozen core", 43),
    # Stage 6 — capstone
    ("block", "F1", 6, C, "Capstone integration and demo (SDD-16)", None, ms("16", 1, 2, 3, 4, 5), []),
    ("block", "F2", 6, R, "Demo reserve: rehearsal failures and re-recording", 16.0, [], []),
    ("gate", "G5", "Capstone demo recorded", 44),
    # Stage 7 — product
    ("block", "H1", 7, O, "Standard code benchmarks and loop efficiency (P3-06)",
     18.0, [], [47]),
    ("block", "H2", 7, F, "FIM fine-tune: dataset, trained adapter, served-file evaluation (SDD-12)", None, ms("12", 5, 6, 7), []),
    ("block", "H6", 7, F, "Werd thin client and approval page (SDD-11)", None, ms("11", 1, 2, 3, 4, 5, 6, 7), []),
    ("block", "H8", 7, A, "Native AEC design path: common controls, Blender concept, Revit building, Civil 3D site and road (Addendum 02, D-PLAN.40)",
     None, [f"ADDENDUM-02:DES-0{n}" for n in range(6)], []),
    ("block", "H7", 7, R, "Release reserve: three-domain re-runs on the changed gateway hash, product walkthrough", 16.0, [], []),
    ("gate", "G7", "Product release: gateway, three adapters, Werd, native AEC design path", None),
]

# Herd is an independent project (D-PLAN.55, superseding D-PLAN.43's "stay in this repository" clause).
# Its milestones are no longer in this backlog, so section 9 is a static external statement.
HERD_EXTERNAL = (
    "Herd is an independent project (D-PLAN.55). Its milestones, formerly SDD-01 to SDD-04 here, "
    "are specified, planned and tracked in that project, not in this plan, its backlog or the reference. "
    "This plan books no Herd work. The capstone (P5-03) depends only on Herd serving, "
    "recorded as an external dependency in `project.json`; it is not a reference row or a backlog item. "
    "SDD-10 MS-4's keyed local serving prerequisite, provided by Herd, was accepted on November 7, 2026 "
    "and is recorded as a satisfied external prerequisite, not a dependency link."
)

GATE_LABELS = {"G1": "Gate 1", "G2": "Gate 2", "L": "Mini-courses and Mini Projects 1–8 forecast complete", "G3": "Gate 3 and freeze/core",
               "G4": "Gate 4", "G5": "Capstone demo", "G7": "Product release"}

STAGES = {
    1: "Stage 1 · Foundations",
    2: "Stage 2 · Core skills",
    3: "Stage 3 · Specialization and remaining mini projects",
    4: "Stage 4 · Outputs, governance and Gate 3",
    5: "Stage 5 · Domain projects and Gate 4",
    6: "Stage 6 · Capstone",
    7: "Stage 7 · Product",
}


# ---------------------------------------------------------------- helpers
def h(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def week_start(n: int) -> dt.date:
    return WEEK1_START + dt.timedelta(weeks=n - 1)


def week_capacity(n: int) -> tuple[float, str]:
    if n in WEEK_OVERRIDES:
        return WEEK_OVERRIDES[n]
    if n <= LAST_LIVE_WEEK:
        return LIVE_WEEK_HOURS, ""
    return POST_WEEK_HOURS, ""


def fmt(d: dt.date) -> str:
    return f"{d:%b} {d.day}, {d.year}"


def short(d: dt.date) -> str:
    return f"{d:%b} {d.day}"


def load():
    backlog = json.loads((ROOT / "docs" / "generated" / "backlog.json").read_text(encoding="utf-8"))
    state_path = ROOT / "backlog-state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))["issues"] if state_path.exists() else {}
    items = {i["key"]: i for i in backlog["items"]}
    return items, state


def build():
    items, state = load()
    blocks, used = [], set()
    for row in SEQUENCE:
        if row[0] == "gate":
            blocks.append({"type": "gate", "id": row[1], "title": row[2], "issue": row[3]})
            continue
        _, bid, stage, bucket, title, hours, keys, issues = row
        rows = []
        for k in keys:
            it = items[k]
            assert k not in used, k
            used.add(k)
            rows.append({"key": k, "tier": it["tier"], "hours": it["engineering_hours"],
                         "title": re.sub(r"^\[.*?\]\s*", "", it["title"]), "issue": state[k]["number"] if state else None})
        if keys:
            assert hours is None
            hours = sum(r["hours"] for r in rows)
        blocks.append({"type": "block", "id": bid, "stage": stage, "bucket": bucket, "title": title,
                       "hours": hours, "rows": rows, "issues": issues})
    # Every Core milestone must be scheduled exactly once.
    for k, it in items.items():
        if it.get("tier") == "Core" and it["kind"] == "milestone":
            assert k in used, f"unscheduled Core milestone {k}"
    # Every reviewed prerequisite in the backlog must be scheduled earlier. External
    # prerequisites (Herd, D-PLAN.55) are text in the backlog, not dependency keys.
    seen = set()
    for b in blocks:
        for r in b.get("rows", []):
            for dep in items[r["key"]]["dependencies"]:
                assert dep in seen, f"{r['key']} is scheduled before its prerequisite {dep}"
            seen.add(r["key"])
    schedule(blocks)
    return blocks, items, state


def schedule(blocks):
    """Sequential fill at the stated weekly capacities."""
    week = FIRST_PLANNED_WEEK
    cap, _ = week_capacity(week)
    left = cap

    def position() -> tuple[int, dt.date]:
        c, _ = week_capacity(week)
        frac = (c - left) / c
        day = min(6, int(frac * 7 + 1e-9))
        return week, week_start(week) + dt.timedelta(days=day)

    for b in blocks:
        if b["type"] == "gate":
            c, _ = week_capacity(week)
            frac = (c - left) / c
            if left == c:   # nothing used yet this week: the gate fell at the end of the previous one
                b["week"], b["date"] = week - 1, week_start(week) - dt.timedelta(days=1)
            else:
                day = min(6, max(0, int(frac * 7 + 1e-9)))
                b["week"], b["date"] = week, week_start(week) + dt.timedelta(days=day)
            continue
        need = b["hours"]
        b["start_week"], b["start"] = position()
        b["alloc"] = {}
        while need > 1e-9:
            if left <= 1e-9:
                week += 1
                left, _ = week_capacity(week)
                if not b["alloc"]:
                    b["start_week"], b["start"] = position()
            take = min(need, left)
            b["alloc"][week] = b["alloc"].get(week, 0) + take
            need -= take
            left -= take
        c, _ = week_capacity(week)
        frac = (c - left) / c
        day = min(6, max(0, int(frac * 7 - 1e-9)))
        b["end_week"], b["end"] = week, week_start(week) + dt.timedelta(days=day)


# ---------------------------------------------------------------- renderers
def issue_links(nums) -> str:
    nums = [n for n in nums if n is not None]
    return ", ".join(tracker_settings.issue_ref(SETTINGS, n) for n in nums) if nums else "—"


def block_issues(b) -> list[int]:
    return b["issues"] + [r["issue"] for r in b["rows"] if r["issue"] is not None]


def render_totals(blocks) -> str:
    order = [C, F, A, K, E, O, R]
    tot = {k: 0.0 for k in order}
    for b in blocks:
        if b["type"] == "block":
            tot[b["bucket"]] += b["hours"]
    notes = {
        C: "Every Core milestone in SDD-05–16, plus need-to-know access control (CR-01, 18 h). "
           "Herd (formerly SDD-01–04) is an independent project (D-PLAN.55).",
        F: "Cloud model routing (SDD-10 MS-10), Werd (SDD-11 MS-1–7) and the FIM result (SDD-12 MS-5–7).",
        K: "Mini-courses, Mini Projects 1–4 and 6–8, portfolio, open-source contribution, three blogs, portfolio outputs and milestones. "
           "Reference allowances; Mini Project 5 is counted under Core.",
        E: "ENV:GAP-00.5 and GAP-00.6.",
        O: "Code-task datasets, dependency-graph retrieval and standard benchmarks, kept at full hours "
           "until an overlap with an SDD milestone is mapped.",
        A: "Addendum 02 DES-00 to DES-05: the native AEC design path, booked before the release by D-PLAN.40. "
           "Mechanical, analysis and integration (DES-06 to DES-10) stay unbooked.",
        R: "Four named reserves placed before Gate 3, Gate 4, the demo and the release.",
    }
    out = ["| Bucket | Hours | What it contains |", "| --- | ---: | --- |"]
    for k in order:
        out.append(f"| {k} | {h(tot[k])} | {notes[k]} |")
    out.append(f"| **Planned from November 10** | **{h(sum(tot.values()))}** | |")
    return "\n".join(out)


def render_milestones(blocks) -> str:
    ref = {"G1": "Nov 23, 2026", "G2": "Dec 15, 2026", "G3": "Jan 12, 2027", "G4": "Feb 5, 2027", "L": "Feb 11, 2027",
           "G5": "Mar 4, 2027", "G6": "—", "G7": "Mar 21, 2027"}
    out = ["| Milestone | Planned date | Previous reference | Issue |", "| --- | --- | --- | --- |"]
    for b in blocks:
        if b["type"] == "gate":
            out.append(f"| {b['title']} | {fmt(b['date'])} | {ref[b['id']]} | "
                       f"{issue_links([b['issue']] if b['issue'] else [])} |")
    return "\n".join(out)


def render_calendar(blocks) -> str:
    last = max(b["end_week"] for b in blocks if b["type"] == "block")
    out = ["| Week | Dates | Capacity h | Work (hours) | Milestone |", "| ---: | --- | ---: | --- | --- |"]
    for w in range(FIRST_PLANNED_WEEK, last + 1):
        cap, note = week_capacity(w)
        s, e = week_start(w), week_start(w) + dt.timedelta(days=6)
        work = [f"{b['id']} {b['title'].split(' (')[0].split(':')[0]} ({h(b['alloc'][w])})"
                for b in blocks if b["type"] == "block" and w in b["alloc"]]
        gates = [GATE_LABELS[b["id"]] for b in blocks if b["type"] == "gate" and b["week"] == w]
        used = sum(b["alloc"].get(w, 0) for b in blocks if b["type"] == "block")
        cap_txt = h(cap) + (f" ({note})" if note else "")
        if abs(used - cap) > 1e-6:
            cap_txt += f"; {h(used)} used"
        out.append(f"| {w} | {s:%b} {s.day} – {e:%b} {e.day} | {cap_txt} | {'; '.join(work)} | {'; '.join(gates)} |")
    return "\n".join(out)


def render_stage(blocks, stage: int) -> str:
    out = ["| Order | Work package | Tier / bucket | Hours | Planned | Issue |", "| --- | --- | --- | ---: | --- | --- |"]
    for b in blocks:
        if b["type"] == "gate":
            if _gate_in_stage(blocks, b, stage):
                out.append(f"| {b['id']} | **{b['title']}** | Milestone | | {short(b['date'])} | "
                           f"{issue_links([b['issue']] if b['issue'] else [])} |")
            continue
        if b["stage"] != stage:
            continue
        span = short(b["start"]) if b["start"] == b["end"] else f"{short(b['start'])} – {short(b['end'])}"
        if b["rows"]:
            out.append(f"| {b['id']} | **{b['title']}** | {b['bucket']} | **{h(b['hours'])}** | {span} | "
                       f"{issue_links(b['issues'])} |")
            for r in b["rows"]:
                out.append(f"| | {r['key']} — {r['title']} | {r['tier']} | {h(r['hours'])} | | {issue_links([r['issue']])} |")
        else:
            out.append(f"| {b['id']} | **{b['title']}** | {b['bucket']} | **{h(b['hours'])}** | {span} | "
                       f"{issue_links(b['issues'])} |")
    return "\n".join(out)


def _gate_in_stage(blocks, gate, stage) -> bool:
    i = blocks.index(gate)
    prev = next((x for x in reversed(blocks[:i]) if x["type"] == "block"), None)
    return prev is not None and prev["stage"] == stage


def render_stretch() -> str:
    return HERD_EXTERNAL


def render_all() -> dict[str, str]:
    blocks, items, state = build()
    live = [b for b in blocks if b["type"] == "block" and b["stage"] <= 3]
    mp8 = next(b for b in blocks if b.get("id") == "C10")
    calendar = json.loads((ROOT / "project.json").read_text(encoding="utf-8-sig"))["calendar_decision"]
    bootcamp_end = dt.date.fromisoformat(calendar["bootcamp_end"])
    sections = {
        "totals": render_totals(blocks),
        "milestones": render_milestones(blocks),
        "calendar": render_calendar(blocks),
        "stretch": render_stretch(),
    }
    for s in STAGES:
        sections[f"stage-{s}"] = render_stage(blocks, s)
    sections["facts"] = "\n".join([
        f"- Live-window work (stages 1–3): {h(sum(b['hours'] for b in live))} h against "
        f"{h(sum(week_capacity(w)[0] for w in range(FIRST_PLANNED_WEEK, LAST_LIVE_WEEK + 1)))} h of capacity "
        f"through the week of the last lecture.",
        f"- Mini Project 8 is forecast to finish {fmt(mp8['end'])}; the separately recorded last lecture is {fmt(LAST_LECTURE)}. These are planning dates, not mini-course deadlines.",
        f"- AI Accelerator mini-courses have flexible learning windows through the bootcamp end, {fmt(bootcamp_end)}; the earlier forecast blocks do not impose individual deadlines.",
        f"- Final planned work ends {fmt(max(b['end'] for b in blocks if b['type'] == 'block'))}.",
    ])
    return sections


def apply(text: str, sections: dict[str, str]) -> str:
    for name, body in sections.items():
        pat = re.compile(rf"(<!-- generated:{re.escape(name)} -->\n)(?:.*?\n)?(<!-- /generated:{re.escape(name)} -->)", re.S)
        if not pat.search(text):
            raise SystemExit(f"missing generated block: {name}")
        text = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--print", action="store_true", help="print the generated sections and exit")
    args = ap.parse_args()
    sections = render_all()
    if args.print:
        for k, v in sections.items():
            print(f"## {k}\n{v}\n")
        return 0
    old = DOC.read_text(encoding="utf-8")
    new = apply(old, sections)
    if args.check:
        if new != old:
            print("IMPLEMENTATION-PLAN.md generated blocks are stale", file=sys.stderr)
            return 1
        print("IMPLEMENTATION-PLAN.md generated blocks are current")
        return 0
    DOC.write_text(new, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
