"""Generate schedule views from project.json, using only Python's standard library.

Since 2026-11-14 project.json holds the adopted execution schedule derived from
docs/plan/IMPLEMENTATION-PLAN.md (tools/implementation_plan.py). Work interleaves, so a
deliverable starts inside its phase but may end in a later one, and reference
dependencies are checked by start order; exact milestone prerequisites are enforced
by tools/implementation_plan.py.

Run: python tools/generate_schedule.py [--check] [--output-root DIR] [--workbook]
The 37-row workbook template owns formatting/formulas only. Every schedule value
and every formula cache is populated from the registry. No GitHub writes occur.
The populated workbook is a local, untracked export (binary files are not committed);
--workbook writes it under the ignored reports/ folder. --check covers the tracked views.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import date, timedelta
import hashlib
import html
import io
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZIP_STORED, ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(__file__).resolve().parent / "templates"
OUTPUTS = {
    "workbook": "reports/schedule/Track5_Scoping_40h.xlsx",
    "gantt": "docs/generated/schedule-gantt.html",
    "json": "docs/generated/schedule.json",
    "markdown": "docs/generated/schedule.md",
}
# Built and tested like every other view, but written only on request and never committed.
LOCAL_ONLY = {OUTPUTS["workbook"]}
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
S = "{" + NS + "}"
ET.register_namespace("x", NS)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def iso(value):
    require(isinstance(value, str), "Date must be text")
    parsed = date.fromisoformat(value)
    require(parsed.isoformat() == value, f"Noncanonical date: {value}")
    return parsed


def finite(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def validate(config):
    """Reject ambiguous references before writing any output; tracker owns remote identity guards."""
    require(config.get("baseline_source", {}).get("path") == "project.json", "project.json must own the schedule")
    require(config.get("schedule", {}).get("schema_version") == 1, "Unsupported schedule schema")
    calendar = config["calendar_decision"]
    require(finite(calendar["hours_per_week"]) and calendar["hours_per_week"] > 0, "Invalid weekly capacity")
    for field in ("adopted", "last_live_lecture", "bootcamp_end", "capstone_demo", "product_target"):
        iso(calendar[field])
    phases = config["schedule"]["phases"]
    require([p["n"] for p in phases] == list(range(1, 6)), "Expected five ordered phases")
    for previous, phase in zip([None] + phases[:-1], phases):
        require(iso(phase["start"]) <= iso(phase["end"]), "Reversed phase")
        require(isinstance(phase["name"], str) and phase["name"].strip(), "Phase name is required")
        if previous:
            require(iso(previous["end"]) + timedelta(days=1) == iso(phase["start"]), "Phase dates must be contiguous")
    require(phases[-1]["end"] == calendar["product_target"], "Product target differs from phase end")
    holiday = config["schedule"]["holiday_risk"]
    require(iso(holiday["start"]) <= iso(holiday["end"]), "Reversed holiday risk window")
    baseline = config["baseline"]
    ids = {row["id"]: row for row in baseline}
    require(len(ids) == len(baseline) == 43, "Expected 43 unique managed rows")
    require(len({row["issue_number"] for row in baseline}) == len(baseline), "Duplicate issue mapping")
    tasks = [row for row in baseline if row["kind"] == "deliverable"]
    gates = [row for row in baseline if row["kind"] == "milestone"]
    require(len(tasks) == 37 and {g["id"] for g in gates} == {f"M{i}" for i in range(6)}, "Template requires 37 deliverables and six milestones")
    require(ids["M5"]["end"] == calendar["capstone_demo"], "Demo target differs from M5")
    for row in baseline:
        require(re.fullmatch(r"(?:P[1-5]-\d{2}|M[0-5])", row["id"]) is not None, "Invalid display ID")
        require(iso(row["start"]) <= iso(row["end"]), f"Reversed dates: {row['id']}")
        semantics = row.get("date_semantics", "reference_window")
        require(semantics in ("reference_window", "learning_window"), f"Invalid date semantics: {row['id']}")
        require(semantics != "learning_window" or row["issue_number"] in {1, 9, 16, 23, 30},
                f"Learning window on a non-mini-course row: {row['id']}")
        require(isinstance(row["title"], str) and row["title"].strip(), f"Missing title: {row['id']}")
        require(row["notes"] is None or isinstance(row["notes"], str), f"Notes must be text or null: {row['id']}")
        deps = row["dependencies"]
        require(isinstance(deps, list) and len(deps) == len(set(deps)), f"Invalid dependency list: {row['id']}")
        for dependency in deps:
            require(dependency in ids and dependency != row["id"], f"Unknown/self dependency: {row['id']} -> {dependency}")
            require(ids[dependency]["start"] <= row["start"], f"Dependency starts later: {row['id']} -> {dependency}")
        if row["kind"] == "deliverable":
            require(type(row["phase"]) is int and 1 <= row["phase"] <= 5, "Invalid phase")
            phase = phases[row["phase"] - 1]
            require(phase["start"] <= row["start"] <= phase["end"], f"Deliverable starts outside its phase: {row['id']}")
            require(row["end"] <= calendar["product_target"], f"Deliverable ends after the product target: {row['id']}")
            require("schedule_owner" not in row, f"Schedule owner is no longer supported: {row['id']}")
            external = row.get("external_dependencies", [])
            require(isinstance(external, list) and len(external) == len(set(external)) and
                    all(isinstance(value, str) and value.strip() for value in external),
                    f"External dependencies must be a list of non-empty strings: {row['id']}")
            require(finite(row["reference_hours"]), f"Invalid reference hours: {row['id']}")
            require(row["priority"] in ("Must", "Should", "Cut-first"), "Invalid priority")
            require(row["category"] in ("Track-required", "Specialization"), "Invalid category")
        else:
            require(row["kind"] == "milestone" and row["start"] == row["end"], "Invalid milestone")
            require(row["milestone_kind"] in ("decision", "gate", "deliverable"), "Invalid milestone kind")
    # Reject cycles even if same-day tasks could otherwise pass the date check.
    visiting, visited = set(), set()
    def visit(ident):
        require(ident not in visiting, f"Dependency cycle: {ident}")
        if ident in visited:
            return
        visiting.add(ident)
        for dep in ids[ident]["dependencies"]:
            visit(dep)
        visiting.remove(ident)
        visited.add(ident)
    for ident in ids:
        visit(ident)
    require(len(config["additional_scope"]) == 4, "Expected four separate additional-scope records")
    for row in config["additional_scope"]:
        require(finite(row["hours"]), "Invalid additional-scope hours")
        if row["scheduled"] is False:
            require(row.get("start") is None and row.get("end") is None and row.get("booked_hours") is None,
                    "Unbooked additional scope carries no dates")
        else:
            require(row["scheduled"] is True and finite(row.get("booked_hours")) and row["booked_hours"] <= row["hours"],
                    "Booked additional scope needs booked hours within its estimate")
            require(iso(row["start"]) <= iso(row["end"]) <= iso(calendar["product_target"]), "Invalid booked dates")
    return config


def source_hash(config):
    """Semantic hash ignores line endings/indentation and includes all registry fields."""
    canonical = json.dumps(config, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def derive(config):
    validate(config)
    settings = tracker_settings.read(ROOT)
    calendar = config["calendar_decision"]
    tasks = [{"id": r["id"], "name": r["title"], "cat": r["category"], "phase": r["phase"],
              "hours": r["reference_hours"], "priority": r["priority"], "deps": ", ".join(r["dependencies"]),
              "notes": r["notes"] or "", "start": r["start"], "end": r["end"],
              "issueNumber": r["issue_number"],
              "issueUrl": tracker_settings.issue_url(settings, r["issue_number"]) if settings else None,
              "externalDeps": list(r.get("external_dependencies", [])),
              "dateSemantics": r.get("date_semantics", "reference_window")}
             for r in config["baseline"] if r["kind"] == "deliverable"]
    phases = deepcopy(config["schedule"]["phases"])
    for phase in phases:
        phase["days"] = (iso(phase["end"]) - iso(phase["start"])).days + 1
    milestones = [{"id": r["id"], "name": r["title"], "date": r["start"], "kind": r["milestone_kind"],
                   "accent": r["accent"], "issueNumber": r["issue_number"], "notes": r["notes"]}
                  for r in config["baseline"] if r["kind"] == "milestone"]
    milestones.append({"id": "L", "name": "AI Accelerator bootcamp end", "date": calendar["bootcamp_end"], "kind": "program",
                       "notes": f"Flexible mini-course learning window; not an individual deadline or acceptance gate. Last live lecture is separately recorded as {calendar['last_live_lecture']}."})
    milestones.sort(key=lambda x: (x["date"], x["id"]))
    return {"source": "project.json", "source_sha256": source_hash(config), "hoursPerWeek": calendar["hours_per_week"],
            "lastLecture": calendar["last_live_lecture"], "bootcampEnd": calendar["bootcamp_end"],
            "phases": phases, "tasks": tasks, "milestones": milestones,
            "holiday": config["schedule"]["holiday_risk"], "adopted": calendar["adopted"],
            "referenceHours": sum(t["hours"] for t in tasks),
            "additionalScope": [{"name": r.get("display_title", r["title"]), "hours": r["hours"],
                                 "status": (f"{r['booked_hours']:g} h booked {r['start']} to {r['end']}" if r["scheduled"] else "Unbooked")}
                                for r in config["additional_scope"]]}


def narratives(config, data):
    calendar = config["calendar_decision"]
    capacity = sum(p["days"] for p in data["phases"]) / 7 * data["hoursPerWeek"]
    total = data["referenceHours"]
    extra = sum(r["hours"] for r in config["additional_scope"])
    summary = (f"Execution schedule adopted {data['adopted']} from the implementation plan: {len(data['tasks'])} deliverables "
               f"({total:g} reference hours). AI Accelerator mini-courses have flexible learning windows through the bootcamp end, {data['bootcampEnd']}, not hard individual deadlines. "
               f"The separately recorded last live lecture is {data['lastLecture']}; mini-projects retain their own planning rows. "
               f"capstone demo {calendar['capstone_demo']}; product release {calendar['product_target']}. "
               "Dates do not replace SDD estimates or acceptance gates.")
    note = (f"Generated from project.json (semantic SHA-256 {data['source_sha256']}). Edit the registry and regenerate. "
            f"Gross capacity {capacity:g} h leaves {capacity-total:g} h before holiday reductions and rework; course time sits outside the 40 h/week (D-PLAN.7). "
            f"Four addenda total {extra:g} h; only the booked part shown below is scheduled. All three domains remain Must. "
            "Mini Project 3 is P2-02/#10; MP1 is P1-03/#4; the General prerequisite is P3-08/#3. "
            "The historical 652 → 782 reconciliation is not reproduced here; it is not an editable schedule.")
    return summary, note


def serial(value):
    return (iso(value) - date(1899, 12, 30)).days


def set_cell(tree, reference, value, *, formula=None):
    cell = tree.find(f".//{S}c[@r='{reference}']")
    require(cell is not None, f"Workbook template lacks {reference}")
    for child in list(cell):
        if child.tag in (S + "v", S + "is") or (formula is not None and child.tag == S + "f"):
            cell.remove(child)
    cell.attrib.pop("t", None)
    if formula is not None:
        ET.SubElement(cell, S + "f").text = formula
    if value is None:
        return
    if isinstance(value, str):
        cell.set("t", "inlineStr")
        ET.SubElement(ET.SubElement(cell, S + "is"), S + "t").text = value
    else:
        ET.SubElement(cell, S + "v").text = format(value, ".15g")


def workbook_bytes(config, data):
    """Populate the fixed reviewed workbook and its formula caches from canonical inputs."""
    with ZipFile(TEMPLATES / "schedule-workbook.xlsx") as template:
        entries = {item.filename: template.read(item.filename) for item in template.infolist()}
    summary = ET.fromstring(entries["xl/worksheets/sheet1.xml"])
    tasks = ET.fromstring(entries["xl/worksheets/sheet2.xml"])
    milestones = ET.fromstring(entries["xl/worksheets/sheet3.xml"])
    set_cell(summary, "B2", data["hoursPerWeek"])
    set_cell(summary, "B3", serial(data["lastLecture"]))
    set_cell(summary, "A4", f"Generated from project.json · SHA-256 {data['source_sha256']}. Edit registry, then regenerate.")
    summary.find(f".//{S}row[@r='4']").set("ht", "30")
    for r, task in enumerate(data["tasks"], 2):
        values = {"A": task["id"], "B": task["name"], "C": task["cat"], "D": task["phase"], "E": task["hours"],
                  "F": None, "G": task["hours"], "H": task["priority"], "I": dependency_text(task), "J": serial(task["start"]),
                  "K": serial(task["end"]), "L": task["notes"]}
        for col, value in values.items():
            set_cell(tasks, f"{col}{r}", value)
    set_cell(tasks, "E1", "Reference hours")
    set_cell(tasks, "F1", "Local scenario override")
    set_cell(tasks, "B39", "Total")
    set_cell(tasks, "E39", data["referenceHours"])
    set_cell(tasks, "G39", data["referenceHours"])
    set_cell(tasks, "B41", "How to use this generated sheet")
    set_cell(tasks, "B42", "Edit project.json and regenerate to change the adopted reference. Yellow override cells support local what-if analysis only; regeneration clears them. They do not record actual effort or approve dates.")
    set_cell(tasks, "B43", "Priority drives the cut list: preserve Must scope and required gates. Reference hours do not replace SDD estimates. Review scenario changes before adopting them in project.json.")
    sums = {col: 0 for col in "BCDEFGHI"}
    for r, phase in enumerate(data["phases"], 8):
        selected = [t for t in data["tasks"] if t["phase"] == phase["n"]]
        values = {"A": phase["n"], "I": phase["days"]}
        values.update({col: sum(t["hours"] for t in selected if t["priority"] == priority)
                       for col, priority in zip("BCD", ("Must", "Should", "Cut-first"))})
        values["E"] = sum(values[c] for c in "BCD")
        values["F"] = data["hoursPerWeek"] / 7 * phase["days"]
        values["G"] = values["F"] - values["E"]
        values["H"] = values["F"] - values["B"] - values["C"]
        values["J"] = values["E"] / phase["days"] * 7
        for col, value in values.items():
            set_cell(summary, f"{col}{r}", value)
            if col in sums:
                sums[col] += value
    set_cell(summary, "A13", "Total")
    for col, value in sums.items():
        set_cell(summary, f"{col}13", value)
    set_cell(summary, "J13", sums["E"] / sums["I"] * 7)
    for r, category in enumerate(("Track-required", "Specialization"), 17):
        hours = sum(t["hours"] for t in data["tasks"] if t["cat"] == category)
        set_cell(summary, f"A{r}", category)
        set_cell(summary, f"B{r}", hours)
        set_cell(summary, f"C{r}", hours / sums["E"] if sums["E"] else 0)
    set_cell(summary, "A19", "Total")
    set_cell(summary, "B19", sums["E"])
    set_cell(summary, "C19", 1 if sums["E"] else 0)
    description, provenance = narratives(config, data)
    set_cell(summary, "A24", description)
    set_cell(summary, "A26", f"Gross capacity {sums['F']:g} h over {sums['I']:g} days; {sums['G']:g} h margin before holidays, rework or waiting; course time sits outside the 40 h/week (D-PLAN.7).")
    set_cell(summary, "A27", "Current progress and actual effort belong to GitHub issues and accepted evidence. Reference allowances do not establish completion or remaining work.")
    set_cell(summary, "A28", "Three domains remain Must. Gate 3 requires real approval, audit, standards/evaluation integration and the seven-package freeze. Mini-project adaptations are owner decisions (D-PLAN.54).")
    for r, addition in enumerate(data["additionalScope"], 32):
        for col, key in (("A", "name"), ("B", "hours"), ("C", "status")):
            set_cell(summary, f"{col}{r}", addition[key])
    set_cell(summary, "A36", "Separate total")
    set_cell(summary, "B36", sum(r["hours"] for r in data["additionalScope"]))
    set_cell(summary, "C36", None)
    set_cell(summary, "A37", "Source: the four scope addenda in docs/plan. Their estimates are separate from reference allowances; only booked parts carry dates.")
    for r, milestone in enumerate(data["milestones"], 2):
        for col, value in zip("ABCDE", (milestone["id"], milestone["name"], serial(milestone["date"]), milestone["kind"], milestone["notes"])):
            set_cell(milestones, f"{col}{r}", value)
        if milestone["id"] == "L":
            # The generated calendar explanation needs the gate note's wrap style.
            milestones.find(f".//{S}c[@r='E{r}']").set("s", milestones.find(f".//{S}c[@r='E5']").get("s"))
            milestones.find(f".//{S}row[@r='{r}']").set("ht", "42")
    for name, tree in (("sheet1", summary), ("sheet2", tasks), ("sheet3", milestones)):
        entries[f"xl/worksheets/{name}.xml"] = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
    # Stable ZIP metadata enables clean-checkout byte drift checks without Office. Entries are
    # stored, not deflated: deflate output differs between zlib builds (the Actions runner's Python
    # and a workstation's give different bytes for the same input), which broke the byte check.
    result = io.BytesIO()
    with ZipFile(result, "w", ZIP_STORED) as out:
        for name, content in sorted(entries.items()):
            info = ZipInfo(name, date_time=(2026, 11, 7, 0, 0, 0))
            info.compress_type = ZIP_STORED
            out.writestr(info, content)
    return result.getvalue()


def dependency_text(task):
    """Registry dependencies, then any external prerequisite that lies outside this reference."""
    external = "; ".join(task["externalDeps"])
    return "; ".join(part for part in (task["deps"], external and "external: " + external) if part)


def md_cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def markdown(config, data):
    description, provenance = narratives(config, data)
    settings = tracker_settings.read(ROOT)
    lines = ["# Execution schedule — generated view", "", description, "",
             "**Edit [project.json](../../project.json), then run `python tools/generate_schedule.py`.** This view is not an independent source.",
             "", f"Semantic source SHA-256: `{data['source_sha256']}`.", "",
             "## Phase capacity", "", "| Phase | Start | End | Reference h | Gross capacity | Margin |", "| --- | --- | --- | ---: | ---: | ---: |"]
    for phase in data["phases"]:
        hours = sum(t["hours"] for t in data["tasks"] if t["phase"] == phase["n"])
        capacity = phase["days"] / 7 * data["hoursPerWeek"]
        lines.append(f"| {phase['n']} · {md_cell(phase['name'])} | {phase['start']} | {phase['end']} | {hours:g} | {capacity:.2f} | {capacity-hours:.2f} |")
    lines += ["", "## Deliverables", "", "| ID | Issue | Deliverable | Phase | Reference h | Priority | Start | End | Dependencies |",
              "| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |"]
    for task in data["tasks"]:
        link = f"[#{task['issueNumber']}]({task['issueUrl']})" if task["issueUrl"] else f"#{task['issueNumber']}"
        lines.append("| " + " | ".join(md_cell(v) for v in (task['id'], link, task['name'], task['phase'], task['hours'], task['priority'], task['start'], task['end'], dependency_text(task) or '—')) + " |")
    lines += ["", "## Gates and program marker", "", "| ID | Milestone | Date | Issue |", "| --- | --- | --- | --- |"]
    for milestone in data["milestones"]:
        issue = tracker_settings.issue_ref(settings, milestone['issueNumber']) if 'issueNumber' in milestone else '—'
        lines.append(f"| {milestone['id']} | {md_cell(milestone['name'])} | {milestone['date']} | {issue} |")
    lines += ["", "## Additional scope", "", "| Workstream | Hours | Schedule |", "| --- | ---: | --- |"]
    lines += [f"| {md_cell(a['name'])} | {a['hours']:g} | {a['status']} |" for a in data['additionalScope']]
    lines += ["", "Reference allowances are not engineering estimates or actual effort. See [capacity and gate policy](../plan/SCHEDULE.md) and [SDD ownership](../sdd/README.md).", "",
              "The adopted November 7 workbook and historical scenarios are not reproduced here. The current registry and generated views preserve full issue identity; display IDs alone do not identify work.", ""]
    return "\n".join(lines)


def outputs(config):
    data = derive(config)
    description, provenance = narratives(config, data)
    template = (TEMPLATES / "schedule-gantt.html").read_text(encoding="utf-8")
    replacements = {"SCHEDULE_JSON": json.dumps(data, indent=1, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"),
                    "HOURS_PER_WEEK": str(data["hoursPerWeek"]), "SUMMARY": html.escape(description), "SOURCE_NOTE": html.escape(provenance)}
    for key, value in replacements.items():
        template = template.replace("{{" + key + "}}", value)
    return {OUTPUTS["workbook"]: workbook_bytes(config, data), OUTPUTS["gantt"]: template.encode("utf-8"),
            OUTPUTS["json"]: (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
            OUTPUTS["markdown"]: markdown(config, data).encode("utf-8")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "project.json")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Read-only comparison; exit 1 on generated drift")
    parser.add_argument("--workbook", action="store_true", help="Also write the untracked local workbook export")
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig"))
        built = outputs(config)  # Validate and build all outputs before writing any.
        drift = []
        for relative, content in built.items():
            if relative in LOCAL_ONLY and (args.check or not args.workbook):
                continue
            destination = args.output_root / relative
            actual = destination.read_bytes() if destination.exists() else None
            if relative.endswith((".md", ".json", ".html")) and actual is not None:
                actual = actual.replace(b"\r\n", b"\n")
            if actual != content:
                drift.append(relative)
                if not args.check:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(content)
        print(json.dumps({"mode": "check" if args.check else "generate", "source": str(args.config),
                          "source_sha256": source_hash(config), "changed": drift, "deliverables": 37,
                          "reference_hours": sum(r["reference_hours"] for r in config["baseline"] if r["kind"] == "deliverable")}, indent=2))
        return 1 if args.check and drift else 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"Schedule generation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
