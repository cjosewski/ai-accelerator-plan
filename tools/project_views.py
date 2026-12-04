"""Audit/apply named AIA views, or explicitly initialize newly populated statuses once.

Existing Board/Table/Roadmap views are unowned and untouched. Status initialization
is a separate one-time operation, never part of the scheduled view audit.
"""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import sys

from backlog_tracker import GitHub, BacklogError, TARGET, BASELINE_NUMBERS, HISTORICAL_NUMBERS, ApplyLock, require, json_file, save_state

ROOT = Path(__file__).resolve().parents[1]
VIEWS = """query AiaViews($owner:String!,$number:Int!) { user(login:$owner) {
 login projectV2(number:$number) { id owner { ... on User { login } }
 fields(first:100) { nodes { ... on ProjectV2FieldCommon { id name } } pageInfo { hasNextPage } }
 views(first:100) { nodes { id number name layout filter
configuration { visibleFields(first:100) {
nodes { ... on ProjectV2FieldCommon { id name } } pageInfo { hasNextPage } } }
 } pageInfo { hasNextPage } } } } }"""
CREATE = """mutation AiaCreateView($project:ID!,$name:String!,$layout:ProjectV2ViewLayout!,$fields:[ID!]) {
 createProjectV2View(input:{projectId:$project,name:$name,layout:$layout,configuration:{visibleFieldIds:$fields}}) {
 projectV2View { id number name } } }"""
UPDATE = """mutation AiaUpdateView($view:ID!,$layout:ProjectV2ViewLayout!,$filter:String!,$fields:[ID!]) {
 updateProjectV2View(input:{viewId:$view,layout:$layout,filter:$filter,configuration:{visibleFieldIds:$fields}}) {
 projectV2View { id number name filter layout } } }"""
STATUS_QUERY = """query AiaInitialStatus($id:ID!,$after:String) {
 node(id:$id) { ... on ProjectV2 { id
 field(name:"Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
 items(first:100,after:$after) { nodes { id content { ... on Issue { id number repository { nameWithOwner } } }
 status:fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue { optionId name } }
 } pageInfo { hasNextPage endCursor } } } } }"""
ONE_STATUS = """query AiaFreshInitialStatus($id:ID!) { node(id:$id) { ... on ProjectV2Item {
 id project {id} content { ... on Issue { id number repository {nameWithOwner} } }
 status:fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue {optionId name} }
 } } }"""
SET_STATUS = """mutation AiaInitialStatus($project:ID!,$item:ID!,$field:ID!,$option:String!) {
 updateProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field,value:{singleSelectOptionId:$option}}) {
 projectV2Item {id} } }"""


def validate(config):
    require(config.get("schema_version") == 1 and "target" not in config,
            "View config is identity-free; the Project identity belongs in tracker-settings.json")
    names = [view.get("name") for view in config.get("views", [])]
    require(names and len(names) == len(set(names)) and all(name.startswith("AIA · ") for name in names), "Unowned/duplicate view names")
    fields = config.get("visible_fields")
    require(isinstance(fields, list) and fields and all(isinstance(name, str) and name for name in fields)
            and len(fields) == len(set(fields)), "Visible field names must be nonempty and unique")
    for view in config["views"]:
        require(view.get("layout") in {"TABLE_LAYOUT", "BOARD_LAYOUT"} and isinstance(view.get("filter"), str), "Invalid view definition")
    return config


def snapshot(api):
    user = api.gql(VIEWS, owner=TARGET["owner"], number=TARGET["number"])["user"]
    project = user["projectV2"]
    require(user["login"] == TARGET["owner"] and project["id"] == TARGET["id"] and
            project["owner"]["login"] == TARGET["owner"], "Wrong project")
    for connection in (project["fields"], project["views"]):
        require(connection["pageInfo"]["hasNextPage"] is False, "Incomplete view/field page")
    for view in project["views"]["nodes"]:
        require(view["configuration"]["visibleFields"]["pageInfo"]["hasNextPage"] is False, "Incomplete configured visible-field page")
    return project


def plan(config, project, state):
    fields = {field["name"]: field["id"] for field in project["fields"]["nodes"]}
    require(all(name in fields for name in config["visible_fields"]), "Populate Engineering hours before configuring views")
    wanted_fields = [fields[name] for name in config["visible_fields"]]
    actions = []
    for definition in config["views"]:
        matches = [view for view in project["views"]["nodes"] if view["name"] == definition["name"]]
        require(len(matches) <= 1, "Duplicate configured view name")
        previous = state.get("views", {}).get(definition["name"])
        if not matches:
            require(previous is None, "Recorded managed view was removed/renamed; review before creating a replacement")
            actions.append(dict(definition, action="create", fields=wanted_fields))
            continue
        view = matches[0]
        require(previous is not None and previous["id"] == view["id"], "An unowned view uses a managed name; review before adopting")
        # ProjectV2View.fields is the visible set in project field order. The
        # configuration connection explicitly returns the configured column
        # order, which is what create/updateProjectV2View persisted.
        visible = [field["id"] for field in view["configuration"]["visibleFields"]["nodes"]]
        if view["filter"] != definition["filter"] or view["layout"] != definition["layout"] or visible != wanted_fields:
            actions.append(dict(definition, action="update", id=view["id"], fields=wanted_fields))
    return actions


def view_run(api, config, state, state_path, apply=False):
    actions = plan(config, snapshot(api), state)
    performed = []
    if apply:
        for action in actions:
            # Re-read before each write so a deletion/rename cannot be silently replaced.
            fresh = plan(config, snapshot(api), state)
            current = next((candidate for candidate in fresh if candidate["name"] == action["name"]), None)
            if current is None:
                continue
            if current["action"] == "create":
                view = api.gql(CREATE, project=TARGET["id"], name=current["name"], layout=current["layout"], fields=current["fields"])["createProjectV2View"]["projectV2View"]
                state.setdefault("views", {})[current["name"]] = {"id": view["id"], "number": view["number"]}
                save_state(state_path, state)
                current["id"] = view["id"]
            api.gql(UPDATE, view=current["id"], layout=current["layout"], filter=current["filter"], fields=current["fields"])
            performed.append(current["name"])
        actions = plan(config, snapshot(api), state)
    return {"result": "clean" if not actions else "drift", "planned": actions, "performed": performed}


def initialization_candidates(identities, completed, items):
    wanted = {record["node_id"]: (key, record) for key, record in identities["issues"].items()
              if record.get("disposition") == "create" and key not in completed}
    require(all(record.get("number") not in BASELINE_NUMBERS | HISTORICAL_NUMBERS
                and not key.startswith("P") and key not in {f"M{i}" for i in range(6)}
                for key, record in wanted.values()), "Protected existing issue cannot receive new-item initialization")
    found = {}
    for item in items:
        content = item.get("content") or {}
        match = wanted.get(content.get("id"))
        if not match:
            continue
        key, record = match
        require(content.get("repository", {}).get("nameWithOwner") == TARGET["repository"] and
                content.get("number") == record["number"], "New issue identity mismatch")
        require(key not in found, "Duplicate new issue Project item")
        found[key] = item
    require(set(found) == {key for key, _ in wanted.values()}, "A new issue lacks Project membership")
    return found


def initialize_new(api, identities, receipt_path):
    require(identities.get("target") == TARGET, "Backlog identities target mismatch")
    receipt = json_file(receipt_path) if receipt_path.exists() else {"schema_version": 1, "target": TARGET, "issues": {}}
    require(receipt.get("target") == TARGET, "Initialization receipt target mismatch")
    cursor, seen, items, field = None, set(), [], None
    while True:
        project = api.gql(STATUS_QUERY, id=TARGET["id"], after=cursor)["node"]
        require(project["id"] == TARGET["id"], "Wrong project during initialization")
        field = project["field"]
        items.extend(project["items"]["nodes"])
        cursor = api.next_cursor(project["items"], seen)
        if cursor is None:
            break
    options = [option for option in field["options"] if option["name"] == "Backlog"]
    require(len(options) == 1, "Expected one existing Backlog status option")
    candidates = initialization_candidates(identities, receipt["issues"], items)
    applied = 0
    for key, item in candidates.items():
        current = api.gql(ONE_STATUS, id=item["id"])["node"]
        require(current and current["project"]["id"] == TARGET["id"] and current["content"] == item["content"], "Issue/project changed before status initialization")
        outcome = "preserved_existing_status"
        if current["status"] is None:
            api.gql(SET_STATUS, project=TARGET["id"], item=item["id"], field=field["id"], option=options[0]["id"])
            verified = api.gql(ONE_STATUS, id=item["id"])["node"]
            require(verified and verified["project"]["id"] == TARGET["id"] and
                    verified["content"] == item["content"] and
                    (verified["status"] or {}).get("optionId") == options[0]["id"],
                    "Status initialization did not verify; reconcile before resuming")
            outcome = "initialized_Backlog"
            applied += 1
        receipt["issues"][key] = {"number": item["content"]["number"], "outcome": outcome}
        save_state(receipt_path, receipt)
    return {"result": "complete", "newly_initialized": applied, "processed": len(candidates), "previously_recorded": len(receipt["issues"]) - len(candidates)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--initialize-new-status", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/project-views")
    args = parser.parse_args()
    state_path = ROOT / "project-view-state.json"
    try:
        require(not args.initialize_new_status or args.apply, "One-time initialization requires --apply")
        with ApplyLock(ROOT / "reports/backlog-apply.lock") if args.apply else nullcontext():
            api = GitHub()
            if args.initialize_new_status:
                result = initialize_new(api, json_file(ROOT / "backlog-state.json"), ROOT / "backlog-initialization.json")
            else:
                state = json_file(state_path) if state_path.exists() else {"schema_version": 1, "target": TARGET, "views": {}}
                require(state.get("target") == TARGET, "View identity state target mismatch")
                result = view_run(api, validate(json_file(ROOT / "project-views.json")), state, state_path, args.apply)
        code = int(result["result"] == "drift")
    except (BacklogError, KeyError, TypeError) as exc:
        result, code = {"result": "error", "error": str(exc)}, 2
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
