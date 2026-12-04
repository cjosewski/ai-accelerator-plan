"""Generate a reviewed milestone backlog from owning SDD/addendum sources.

This is a derived catalog, not a schedule or a second editable estimate ledger.
Only explicit reviewed dependency edges and addendum manifest edges are linked.
Prerequisites owned outside this backlog (the independent Herd project, D-PLAN.55)
are rendered as external text with their recorded status, never as dependency keys.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from functools import lru_cache
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "backlog-source.json"
OUTPUTS = ("docs/generated/backlog.json", "docs/generated/backlog.md")
WORKSTREAM_LABELS = {"Shared platform": "shared-platform", "Werd": "werd",
                    "Fine-tuning": "fine-tuning", "GIS": "gis", "AEC": "aec", "M&S": "ms",
                    "Capstone": "capstone", "Reality capture": "reality-capture",
                    "AI-assisted design": "assisted-design", "AI implementation": "implementation-kit",
                    "Visualization/XR": "visualization-xr", "Environment": "environment"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


@lru_cache(maxsize=None)
def settings():
    """Tracker identity, or None in a copy without tracker-settings.json."""
    return tracker_settings.read(ROOT)


def source_url(path, anchor=""):
    """Issue-body source link: the tracked repository's file view, else a repository-relative path."""
    if settings():
        return tracker_settings.blob_url(settings(), path, anchor)
    return quote(path, safe="/") + ("#" + anchor if anchor else "")


def view_url(path, anchor=""):
    """Link from docs/generated/backlog.md to a repository file."""
    return "../../" + quote(path, safe="/") + ("#" + anchor if anchor else "")


def issue_ref(number):
    return tracker_settings.issue_ref(settings(), number)


def section(text, prefix):
    match = re.search(r"^## " + re.escape(prefix) + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    require(match is not None, f"Missing source section {prefix}")
    return match.group(1)


def table_cells(line):
    # In the owning tables, literal pipes are escaped. Never silently accept a
    # malformed row whose content would land in the wrong acceptance/hour field.
    return [value.strip().replace(r"\|", "|") for value in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def milestone_rows(text):
    rows = []
    for line in section(text, "5.").splitlines():
        if not re.match(r"^\|\s*MS-\d+(?:\s*\([^)]*\))?\s*\|\s*(Core|Full|Extended)\s*\|", line):
            continue
        cells = table_cells(line)
        require(len(cells) == 7, "Milestone table requires exactly seven cells: " + line[:100])
        ident = re.match(r"MS-\d+", cells[0]).group()
        try:
            hours = float(cells[4])
        except ValueError as exc:
            raise ValueError(f"Invalid estimate for {ident}: {cells[4]}") from exc
        require(hours > 0, f"Non-positive milestone estimate {ident}")
        rows.append(dict(id=ident, tier=cells[1], outcome=cells[2], tasks=cells[3],
                         hours=hours, acceptance=cells[5], evidence=cells[6], source_row=line))
    require(rows and len({row['id'] for row in rows}) == len(rows), "Empty/duplicate milestone table")
    return rows


def display_text(value):
    """Keep requirements intact while excluding obsolete calendar annotations."""
    value = re.sub(r"\s*\(R40[^)]*\)", "", value)
    # Some source rows spell out a dated rehearsal rather than use R40(...).
    # Retain any such value as explicitly historical, never as a child due date.
    value = re.sub(r"(?<![\w/])20\d{2}-\d{2}-\d{2}(?![\w/])",
                   lambda match: "[historical source date " + match[0] + "]", value)
    return value


def label_set(workstream, tier, *, addendum=False):
    result = ["aia:milestone", "aia:" + WORKSTREAM_LABELS[workstream]]
    result.append("aia:addendum" if addendum else "aia:" + tier.lower())
    return result


def title_for(key, outcome):
    title = f"[{key}] {outcome.replace('`', '')}"
    return title if len(title) <= 240 else title[:237].rstrip() + "..."


def milestone_body(item, row, component, schedule, state_note=""):
    path = component["path"]
    parent = next(value for value in schedule["baseline"] if value["issue_number"] == item["parent"]["issue_number"])
    coordination = f"{parent['id']} / #{parent['issue_number']}"
    if settings():
        coordination = f"[{coordination}]({tracker_settings.issue_url(settings(), parent['issue_number'])})"
    lines = [f"**{item['key']} · {item['tier']} · {item['engineering_hours']:g} h engineering inventory**",
             "", f"Delivery coordination: {coordination}. "
             "The estimate is the owning SDD's milestone allowance, not actual or remaining effort; "
             "do not add it to the parent's reference allowance.", "",
             f"Source: [{component['id']} §5, {row['id']}]({source_url(path, '5-work-breakdown')}). "
             f"[Current schedule registry]({source_url('project.json')}) owns dates. "
             "This child has no assigned dates. Historical source calendar references do not schedule this work."]
    if state_note:
        lines += ["", "**Existing evidence boundary:** " + state_note]
    lines += ["", "### Outcome", display_text(row["outcome"]), "", "### Scope and expected artifacts",
              display_text(row["tasks"]), "", "### Prerequisites and constraints", component["prerequisites"],
              *external_prerequisite_lines(item),
              "", f"Apply the owning {component['id']} §3.3 constraints, §4 interfaces, §5 sequencing and "
              "§8 acceptance. Requirement IDs cited below are scoped to their named SDD; proposed decisions "
              "remain unresolved until recorded by their owner.", "", "### Completion criterion",
              display_text(row["acceptance"]), "", "### Demonstration and evidence", display_text(row["evidence"]),
              "", "Record the implementation revision, commands or procedure, results, artifact identities "
              "and any accepted limitations in the execution notes. A checked task or board status alone "
              "does not establish passing acceptance."]
    if item.get("related_issue_numbers"):
        lines += ["", "Related delivery records: " + ", ".join(
            issue_ref(number) for number in item["related_issue_numbers"]) + "."]
    return "\n".join(lines) + "\n"


def external_prerequisite_lines(item):
    """Render prerequisites owned outside this backlog as text; they are never dependency keys."""
    lines = []
    for entry in item.get("external_prerequisites", []):
        lines += ["", f"External prerequisite ({entry['status']}): {entry['reference']}. Owner: {entry['owner']}. "
                  f"Evidence: {entry['evidence']} Basis: {entry['basis']} "
                  "This is not a native dependency link and needs no new issue."]
    return lines


def validate_external(external, keys):
    """External prerequisites are explicit, already satisfied and never resolvable catalog keys."""
    require(isinstance(external, dict), "External prerequisites must be a mapping")
    fields = {"reference", "owner", "status", "evidence", "basis"}
    for key, entries in external.items():
        require(key in keys, "External prerequisite owner does not exist: " + key)
        require(isinstance(entries, list) and entries, "Empty external prerequisite list: " + key)
        for entry in entries:
            require(isinstance(entry, dict) and set(entry) == fields and
                    all(isinstance(entry[name], str) and entry[name].strip() for name in fields),
                    "Invalid external prerequisite: " + key)
            require(entry["status"] == "satisfied", "Only already-satisfied external prerequisites are supported: " + key)
            require(entry["reference"] not in keys and not re.fullmatch(r"SDD-\d{2}:MS-\d+", entry["reference"]),
                    "External prerequisite must be text, not a catalog key: " + key)


def validate_catalog(catalog):
    expected_target = {key: settings()[key] for key in tracker_settings.TARGET_KEYS} if settings() else None
    require(catalog.get("schema_version") == 1 and catalog.get("target") == expected_target, "Wrong catalog target/schema")
    items = catalog["items"]
    index = {item["key"]: item for item in items}
    require(len(index) == len(items), "Duplicate backlog key")
    known_numbers = set(catalog["baseline_issue_numbers"])
    for item in items:
        require(item["disposition"] == "create", "Invalid disposition")
        require(not re.search(r"(?m)^\s*[-*]\s+\[[ xX]\]", item["body"]), "Mutable checklist in generated body")
        require(all(label.startswith("aia:") for label in item["labels"]), "Unowned label")
        require(item.get("start") is None and item.get("end") is None, "Child dates are not authorized")
        parent = item.get("parent")
        if parent:
            require(set(parent) in ({"key"}, {"issue_number"}), "Ambiguous parent")
            if "issue_number" in parent:
                require(parent["issue_number"] in known_numbers, "Parent not in canonical baseline")
            else:
                require(parent["key"] in index and index[parent["key"]]["kind"] == "addendum", "Unknown parent key")
        for dependency in item["dependencies"]:
            require(dependency in index and dependency != item["key"], "Unknown/self dependency " + dependency)
        if item.get("external_prerequisites"):
            validate_external({item["key"]: item["external_prerequisites"]}, set(index))
        if item["kind"] == "addendum":
            require(item["engineering_hours"] is None, "Parent rollup double-counts estimates")
        else:
            hours = item["engineering_hours"]
            require(type(hours) in (int, float) and math.isfinite(hours) and hours > 0,
                    "Invalid milestone estimate")
    visiting, done = set(), set()
    def visit(key):
        require(key not in visiting, "Dependency cycle at " + key)
        if key in done:
            return
        visiting.add(key)
        for dependency in index[key]["dependencies"]:
            visit(dependency)
        visiting.remove(key)
        done.add(key)
    for key in index:
        visit(key)
    require(len([item for item in items if item["disposition"] == "create"]) == catalog["summary"]["new_issue_count"],
            "Issue count does not match the catalog dispositions")
    return catalog


def build_catalog(root=ROOT):
    root = Path(root)
    sources = {}
    def read(path):
        candidate = (root / path).resolve()
        require(candidate.is_relative_to(root.resolve()), "Source outside repository")
        raw = candidate.read_bytes()
        sources[path] = {"path": path, "sha256": digest(raw)}
        return raw.decode("utf-8-sig")
    config = json.loads(read(CONFIG))
    require("target" not in config and "repository_visibility" not in config,
            "Tracker identity belongs in tracker-settings.json, not the mapping")
    schedule = json.loads(read(config["schedule"]))
    baseline = {entry["id"]: entry for entry in schedule["baseline"]}
    deliverables = [entry for entry in schedule["baseline"] if entry["kind"] == "deliverable"]
    reference_hours = sum(entry["reference_hours"] for entry in deliverables)
    external = config.get("external_prerequisites", {})
    def number(ident):
        require(ident in baseline, "Unknown delivery mapping " + ident)
        return baseline[ident]["issue_number"]
    items = []
    for component in config["components"]:
        for row in milestone_rows(read(component["path"])):
            key = component["id"] + ":" + row["id"]
            parent_id = component.get("parent_overrides", {}).get(row["id"], component["parent_deliverable"])
            item = {"key": key, "kind": "milestone", "title": title_for(key, row["outcome"]),
                    "parent": {"issue_number": number(parent_id)},
                    "dependencies": list(config.get("dependency_edges", {}).get(key, [])),
                    "engineering_hours": row["hours"], "tier": row["tier"], "workstream": component["workstream"],
                    "labels": label_set(component["workstream"], row["tier"]),
                    "disposition": "create",
                    "source": {"path": component["path"], "anchor": "5-work-breakdown", "row_id": row["id"]},
                    "source_row": row["source_row"], "acceptance": row["acceptance"], "evidence": row["evidence"],
                    "prerequisite_text": component["prerequisites"],
                    "dependency_basis": config.get("dependency_provenance", {}).get(key, "No separate package edge asserted; follow the source prerequisites."),
                    "requirement_refs": sorted(set(re.findall(r"\b(?:FR|NFR)-\d+\b", row["tasks"] + " " + row["acceptance"]))),
                    "related_issue_numbers": [number(value) for value in component.get("related_deliverables", {}).get(row["id"], [])]}
            if key in external:
                item["external_prerequisites"] = external[key]
            item["body"] = milestone_body(item, row, component, schedule, config.get("state_notes", {}).get(key, ""))
            if item["dependencies"]:
                item["body"] += "\n### Dependency mapping basis\n" + item["dependency_basis"] + "\n"
            items.append(item)
    for addon in config["addenda"]:
        data = json.loads(read(addon["path"]))
        path = "docs/plan/" + data["source_document"]
        read(path)
        key = data["id"]
        title = next(value["title"] for value in schedule["additional_scope"] if value["id"] == key)
        item = {"key": key, "kind": "addendum", "title": title_for(key, title), "parent": None,
                "dependencies": [], "engineering_hours": None, "tier": "Addendum", "workstream": addon["workstream"],
                "labels": ["aia:addendum", "aia:rollup", "aia:" + WORKSTREAM_LABELS[addon["workstream"]]],
                "disposition": "create", "source": {"path": path, "anchor": addon["milestone_anchor"], "row_id": key},
                "rollup_hours": data["total_hours"],
                "body": f"**{key} · additional unbooked scope**\n\n{title}.\n\n"
                        f"This parent coordinates {len(data['milestones'])} source milestones totaling {data['total_hours']:g} h. "
                        "Its own engineering-hours field is blank: the children carry the estimate once. "
                        f"This scope is additional to the {reference_hours:g} h reference and the baseline SDD inventory; no dates are assigned.\n\n"
                        f"Source: [owning addendum]({source_url(path)}) and [estimate manifest]({source_url(addon['path'])}).\n\n"
                        f"### Estimate boundary\n{data['estimate_basis']}\n\n"
                        "### Acceptance\nComplete the applicable child evidence and the owning addendum's integrated acceptance. "
                        "A pilot demonstrates only its qualified capabilities. Inclusion in the backlog does not certify "
                        "implementation, engineering sign-off, client deployment or capacity.\n\n"
                        f"[Acceptance contract]({source_url(path, addon['acceptance_anchor'])}). "
                        "Preserve the core freeze and three-domain revalidation rules for any shared-core change.\n"}
        items.append(item)
        for row in data["milestones"]:
            child = key + ":" + row["id"]
            dependencies = [key + ":" + value for value in row["depends_on"]]
            dependencies += config.get("dependency_edges", {}).get(child, [])
            items.append({"key": child, "kind": "milestone", "title": title_for(child, row["deliverable"]),
                          "parent": {"key": key}, "dependencies": list(dict.fromkeys(dependencies)),
                          "engineering_hours": row["hours"], "tier": "Addendum", "stage": row["stage"],
                          "workstream": addon["workstream"], "labels": label_set(addon["workstream"], "Addendum", addendum=True),
                          "disposition": "create", "source": {"path": addon["path"], "anchor": "", "row_id": row["id"]},
                          "prerequisite_text": row["prerequisites"], "acceptance": row["deliverable"],
                          "estimate_basis": data["estimate_basis"],
                          "body": f"**{child} · {row['stage']} · {row['hours']:g} h additional engineering inventory**\n\n"
                                  f"[Owning milestone row]({source_url(path, addon['milestone_anchor'])}) · "
                                  f"[Estimate manifest]({source_url(addon['path'])}). This work is unbooked; dates stay blank. "
                                  f"The estimate is not remaining effort or part of the {reference_hours:g} h reference.\n\n"
                                  f"### Deliverable and completion evidence\n{row['deliverable']}\n\n"
                                  f"### Prerequisites\n{row['prerequisites']}\n\n"
                                  f"### Estimate boundary\n{data['estimate_basis']}\n\n"
                                  f"### Acceptance and handoff\nApply the [owning acceptance contract]({source_url(path, addon['acceptance_anchor'])}) "
                                  "to this milestone's named output. Record fixture/tool versions, tests and failure cases, "
                                  "artifact hashes and limitations. Freeze applicable acceptance profiles before tuning; "
                                  "retain human review and the planned shared-core revalidation. Later-stage capabilities "
                                  "are not claimed by completing an earlier pilot.\n"})
    components = [item for item in items if item["key"].startswith("SDD-")]
    component_hours = sum(item["engineering_hours"] for item in components)
    environment = config["environment"]
    text = read(environment["path"])
    environment_checks = {
        "GAP-00.5": ("Gateway and engine plumbing and mode preflight", "SDD-00 §7.1 and §7.4; accepted Herd endpoint and host process controls.",
                     "Record the gateway-to-engine networking path, container integration and a keyed smoke response. "
                     "Version gpu-modes.yaml and show mode-specific preflight refusing failed reachability, container, filesystem "
                     "and VRAM/ownership conditions. Use the accepted process-lifecycle controls; do not infer qualification from a test count."),
        "GAP-00.6": ("Serving and fine-tune environment qualification", "SDD-00 §7.1; GAP-00.5 plumbing/preflight; Herd smoke protocol and SDD-12 probe requirements.",
                     "Record isolated serving/training environments, dependency pins, GPU availability and the required smoke/probe results. "
                     "Run the multi-GPU serving smoke and record its failure class; "
                     "retain the fine-tune preparation evidence before its consumer starts.")}
    for row_id in environment["keys"]:
        line = next((line for line in text.splitlines() if line.startswith("| " + row_id + " |")), None)
        require(line is not None, "Missing environment ledger row")
        cells = table_cells(line)
        require(len(cells) == 7, "Environment ledger format changed")
        title, prerequisites, acceptance = environment_checks[row_id]
        key = "ENV:" + row_id
        items.append({"key": key, "kind": "milestone", "title": title_for(key, title),
                      "parent": {"issue_number": number(environment["parent_deliverable"])},
                      "dependencies": ["ENV:GAP-00.5"] if row_id == "GAP-00.6" else [],
                      "engineering_hours": float(cells[3]), "tier": cells[2], "workstream": "Environment",
                      "labels": label_set("Environment", cells[2]), "disposition": "create",
                      "source": {"path": environment["path"], "anchor": "9-architecture-work-ledger", "row_id": row_id},
                      "source_row": line, "prerequisite_text": prerequisites, "acceptance": acceptance,
                      "body": f"**{key} · Core · {float(cells[3]):g} h environment inventory**\n\n"
                              f"Source: [{row_id} ledger]({source_url(environment['path'], '9-architecture-work-ledger')}) and "
                              f"[environment recipe]({source_url(environment['path'], '7-environments-and-topologies')}). "
                              f"Coordinated under P1-01/#1, but outside its 20 h course allowance and outside the {component_hours:g} h component totals. "
                              "The two environment packages total 11.5 h. No dates are assigned.\n\n"
                              f"### Scope and expected outputs\n{cells[1]}\n\n### Prerequisites\n{prerequisites}\n\n"
                              f"### Completion evidence\n{acceptance}\n\n"
                              "Reconcile any existing work with retained evidence before marking this issue complete. "
                              "Herd interface acceptance alone does not establish these environment checks. "
                              "The architecture ledger's old calendar dates are historical; current dates require a planning decision.\n"})
    for key in config.get("dependency_edges", {}):
        require(key in {item["key"] for item in items}, "Dependency owner does not exist: " + key)
    validate_external(external, {item["key"] for item in items})
    addenda = [item for item in items if item["key"].startswith("ADDENDUM-") and item["kind"] == "milestone"]
    env = [item for item in items if item["key"].startswith("ENV:")]
    tiers = {tier: sum(item["engineering_hours"] for item in components if item["tier"] == tier)
             for tier in ("Core", "Full", "Extended")}
    require(len(components) == 134 and len(addenda) == 43 and len(env) == 2, "Source inventory changed; review counts")
    require(tiers == {"Core": 425.75, "Full": 451.75, "Extended": 374.25}, "Component estimate totals changed; review ledger")
    require(sum(item["engineering_hours"] for item in addenda) == 676, "Addendum totals changed; review ledger")
    require(sum(item["engineering_hours"] for item in env) == 11.5, "Environment totals changed; review ledger")
    new_leaves = [item for item in items if item["disposition"] == "create" and item["kind"] == "milestone"]
    new_rollups = [item for item in items if item["disposition"] == "create" and item["kind"] == "addendum"]
    require(len(new_rollups) == 4 and len(new_leaves) == 179,
            "Disposition/parent counts changed; review scope")
    catalog = {"schema_version": 1}
    if settings():
        catalog["target"] = {key: settings()[key] for key in tracker_settings.TARGET_KEYS}
    catalog |= {
               "baseline_issue_numbers": sorted(entry["issue_number"] for entry in schedule["baseline"]),
               "sources": sorted(sources.values(), key=lambda source: source["path"]),
               "summary": {"component_milestones": len(components), "component_hours": component_hours, "component_tier_hours": tiers,
                           "addendum_milestones": 43, "addendum_hours": 676, "environment_milestones": 2,
                           "environment_hours": 11.5, "new_leaf_issues": len(new_leaves), "new_rollup_issues": len(new_rollups),
                           "new_issue_count": len(new_leaves) + len(new_rollups),
                           "reference_deliverables": len(deliverables), "reference_hours": reference_hours},
               "policy": config["policy"], "items": items}
    catalog["source_sha256"] = digest(canonical_json(catalog["sources"]).encode("utf-8"))
    return validate_catalog(catalog)


def render_markdown(catalog):
    summary = catalog["summary"]
    lines = ["# Generated implementation backlog", "", "Generated from owning SDD/addendum ledgers and `backlog-source.json`. "
             "Do not edit this view. Regenerate with `python tools/generate_backlog.py`.", "",
             f"Source-set SHA-256: `{catalog['source_sha256']}`.", "",
             f"The inventory contains {summary['component_milestones']} component milestones ({summary['component_hours']:g} h), "
             f"{summary['addendum_milestones']} addendum milestones ({summary['addendum_hours']:g} h) and two "
             f"environment packages ({summary['environment_hours']:g} h). The {summary['new_leaf_issues']} leaves and "
             f"{summary['new_rollup_issues']} addendum parents require {summary['new_issue_count']} new issues. "
             "Herd components are an independent project (D-PLAN.55); a satisfied Herd prerequisite appears only as external text.", "",
             f"These are engineering estimates, not remaining effort. Keep the {summary['reference_hours']:g} h reference, component tiers, "
             "environment work and unbooked addenda separate; parent rollups carry no additional hours. "
             "Child dates remain blank until planned. Execution status belongs to GitHub issues.", "",
             "| Key | Tier / stage | Hours | Parent | Disposition | Source outcome |", "| --- | --- | ---: | --- | --- | --- |"]
    for item in catalog["items"]:
        parent = item.get("parent") or {}
        parent_text = "#" + str(parent["issue_number"]) if "issue_number" in parent else parent.get("key", "—")
        hours = "—" if item["engineering_hours"] is None else f"{item['engineering_hours']:g}"
        label = item["title"].split("] ", 1)[-1].replace("|", r"\|")
        source = view_url(item["source"]["path"], item["source"]["anchor"])
        lines.append(f"| `{item['key']}` | {item.get('stage', item['tier'])} | {hours} | {parent_text} | "
                     f"{item['disposition']} | [{label}]({source}) |")
    lines += ["", "Dependency links are deliberately limited to explicit addendum manifest edges and reviewed source mappings. "
              "Each issue retains its broader prerequisite text and source acceptance; an absent graph edge is not permission "
              "to bypass those constraints. Shared SDD-00 work already owned by components is not counted twice.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    catalog = build_catalog(args.root)
    content = (json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", render_markdown(catalog))
    changed = []
    for name, text in zip(OUTPUTS, content):
        path = args.root / name
        expected = text.encode("utf-8")
        if not path.exists() or path.read_bytes() != expected:
            changed.append(name)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
    print(json.dumps({"mode": "check" if args.check else "generate", "changed": changed,
                      "source_sha256": catalog["source_sha256"], "summary": catalog["summary"]}, indent=2))
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
