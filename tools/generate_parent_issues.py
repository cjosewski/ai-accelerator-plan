"""Generate execution context for the existing 43 delivery/gate issues.

The registry owns reference scheduling; the linked specifications own acceptance.
These managed summaries never replace issue checkboxes, discussion or decisions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# Component ownership, not the historical IDs in earlier schedule scenarios.
SDDS = {
    6: [5], 12: [6], 13: [7], 18: [8, 10], 20: [9],
    17: [12], 46: [12], 26: [13], 27: [14], 28: [15],
    21: [11], 34: [16],
    40: [0, 5], 41: [0, 6], 42: [0, 7, 8, 9, 10, 12],
    43: [0, 13, 14, 15], 44: [16],
}
WORKSTREAM = {
    6: "shared-platform", 12: "shared-platform", 13: "shared-platform",
    18: "shared-platform", 20: "shared-platform", 17: "fine-tuning", 46: "fine-tuning",
    21: "werd", 26: "gis", 27: "aec", 28: "ms", 34: "capstone", 44: "capstone",
}
COURSES = {1, 9, 16, 23, 30}
MINIPROJECTS = {4, 5, 10, 11, 46, 24, 25, 31}

COURSE_ITEMS = COURSES | MINIPROJECTS | {8, 22, 29, 35, 36, 37, 38, 39, 47, 48, 280, 281, 282}
COURSE_POINTER = "program requirement (course material, not reproduced here)"

# Course items carry one neutral pointer: course requirements are never paraphrased here.
# Gates and SDD-only parents are governed by their owning specification and gate section.
CRITERIA_POINTER = ("Completion criteria: the linked owning specification and recorded owner decisions; "
                    f"course requirements: {COURSE_POINTER}.")
PROGRAM_POINTER = ("Completion criteria: the linked owning specification, its gate or milestone section "
                   "and recorded owner decisions.")
NOT_APPLICABLE = [
    "Not applicable: owner correction, November 20 (D-PLAN.15).",
    "No submission is required; the 30 h allowance is released and the row is retained for identity only.",
    "No other deliverable is counted as a substitute."]
CRITERIA = {number: ([CRITERIA_POINTER] if number in COURSE_ITEMS else [PROGRAM_POINTER]) for number in (
    1, 4, 5, 6, 8, 9, 10, 11, 12, 13, 37, 35, 16, 17, 46, 18, 20, 47, 22, 280, 281, 282, 23, 24, 25, 26, 27, 28, 30, 31, 29, 36, 38, 48, 21, 34, 39, 40, 41, 42, 43, 44)}
CRITERIA[3] = NOT_APPLICABLE


def source(path: Path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def generate(root=ROOT):
    registry = json.loads((root / "project.json").read_text(encoding="utf-8-sig"))
    settings = tracker_settings.read(ROOT)
    # Issue bodies link to the tracked repository; a copy without settings uses repository-relative paths.
    BASE = tracker_settings.blob_url(settings, "") if settings else ""
    expected = {entry["issue_number"] for entry in registry["baseline"]}
    if expected != set(CRITERIA):
        raise ValueError("Parent execution summaries must exactly cover the baseline issue allowlist")
    sdd_files = {int(path.name[4:6]): path.relative_to(root).as_posix()
                 for path in (root / "docs/sdd").glob("SDD-[0-9][0-9]-*.md")}
    rows = {entry["id"]: entry for entry in registry["baseline"]}
    items = []
    for entry in registry["baseline"]:
        number, key = entry["issue_number"], entry["id"]
        links = [f"[Canonical schedule registry]({BASE}project.json)",
                 f"[Scope and capacity policy]({BASE}docs/plan/SCHEDULE.md)"]
        links += [f"[SDD-{n:02d}]({BASE}{sdd_files[n]})" for n in SDDS.get(number, [])]
        if number in COURSE_ITEMS:
            links.append(f"Course requirements: {COURSE_POINTER}")
        if number in MINIPROJECTS:
            links.append(f"[Adaptation decisions (D-PLAN.54)]({BASE}docs/plan/DECISIONS.md)")
        if number == 1:
            links.append(f"[Mini-courses 1–8 scope]({BASE}docs/progress/P1-01.md)")
        deps = [(f"[{ident} / #{rows[ident]['issue_number']}]({tracker_settings.issue_url(settings, rows[ident]['issue_number'])})"
                 if settings else f"{ident} / #{rows[ident]['issue_number']}")
                for ident in entry.get("dependencies", [])]
        lines = [f"## Execution context — {key}", "",
                 "This context is generated from the approved planning sources. The linked owning specification and recorded owner decisions govern acceptance; the issue's human checklist, evidence and discussion remain maintained here.", "",
                 f"**Reference window:** {entry['start']} → {entry['end']}."]
        if entry.get("date_semantics") == "learning_window":
            lines[-1] = f"**Flexible learning window:** {entry['start']} → {entry['end']}."
            lines.append(f"These are AI Accelerator bootcamp mini-courses, not standalone full courses. The bootcamp ends {registry['calendar_decision']['bootcamp_end']}; the window is not a hard individual deadline. Mini-projects and their acceptance remain separate.")
        if entry["kind"] == "deliverable":
            lines.append(f"**Reference allowance:** {entry['reference_hours']:g} h · **Priority:** {entry['priority']}.")
        lines += ["**Reference prerequisites:** " + (", ".join(deps) if deps else "No separate prerequisite is assigned in the reference registry.")]
        if entry.get("external_dependencies"):
            lines.append("**External prerequisites (outside this reference):** " + "; ".join(entry["external_dependencies"]) + ".")
        lines += ["", "### Completion and evidence", ""] + ["- " + item for item in CRITERIA[number]]
        if number in MINIPROJECTS | {26, 27, 28, 34}:
            lines += ["- Record any adaptation Chad adopts (D-PLAN.54) before claiming completion."]
        if number in SDDS:
            lines += ["", "### Work packages", "",
                      "Use the linked sub-issues for milestone execution and their exact pass criteria. Their engineering estimates are separate from the reference allowance above; do not sum parent allowances and child estimates as a single budget.",
                      "Core/Full/Extended scope stays explicit. Unscheduled child milestones and addenda do not inherit the parent's dates automatically. Existing completion claims require their recorded evidence."]
        lines += ["", "### Sources", ""] + ["- " + link for link in links]
        lines += ["", "Reference dates are maintained from project.json. Historical R40 dates or older issue IDs inside dated research are not the current schedule."]
        labels = ["aia:baseline", "aia:gate" if entry["kind"] == "gate" else "aia:deliverable",
                  "aia:" + WORKSTREAM.get(number, "course")]
        items.append({"key": key, "kind": "baseline", "title": f"{key} · {entry['title']}",
                      "body": "\n".join(lines) + "\n", "parent": None, "dependencies": [],
                      "engineering_hours": None, "tier": "Coordination",
                      "workstream": WORKSTREAM.get(number, "course"), "labels": labels,
                      "disposition": "existing", "existing_issue_number": number})
    source_paths = [root / "project.json", root / "tools/generate_parent_issues.py",
                    root / "docs/progress/P1-01.md"]
    catalog = {"schema_version": 1}
    if settings:
        catalog["target"] = {key: settings[key] for key in tracker_settings.TARGET_KEYS}
    return catalog | {
            "sources": [{"path": p.relative_to(root).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                        for p in source_paths], "items": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / "docs/generated/parent-issues.json"
    rendered = (json.dumps(generate(), ensure_ascii=False, indent=2) + "\n").encode()
    changed = not output.exists() or output.read_bytes() != rendered
    if args.check:
        print(json.dumps({"mode": "check", "parents": 43, "drift": changed}))
        return int(changed)
    output.write_bytes(rendered)
    print(json.dumps({"mode": "generate", "parents": 43, "changed": changed}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
