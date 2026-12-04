"""Read-only project monitor; --apply repairs only baseline membership/Start/End.

API references: https://docs.github.com/en/graphql/reference/projects and
https://cli.github.com/manual/gh_api. Requires stdlib Python and authenticated gh.
All preflight checks precede writes. GitHub mutations are not one transaction;
failed writes are never blindly retried, and apply attempts get fresh verification.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

# Project owner/number/url/id and repository come from
# tracker-settings.json (filled in place; tests install a fixture identity).
TARGET = tracker_settings.PROJECT
# November 28 re-baseline (D-PLAN.55/.56): 37 deliverables plus six gates. Keep the
# allowlist explicit: #32 is retired MP9 and #45 is a pull request. #2 (closed
# Herd interface record) and the Herd rows #7, #14, #15, #19 and #33 left the reference
# when Herd became an independent project; they stay protected history. #37 is reused
# for blog P2-07, #46-48 track approved work and #280-282 are the new blogs.
HISTORICAL_ISSUES = frozenset({2, 7, 14, 15, 19, 32, 33, 45})
AUTHORIZED_ISSUES = (frozenset(range(1, 45)) - HISTORICAL_ISSUES) | {46, 47, 48, 280, 281, 282}
DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "project.json"
PROJECT_QUERY = """query TrackerProject($owner: String!, $number: Int!) {
 user(login: $owner) { login projectV2(number: $number) { id number url title
 owner { __typename ... on User { login } ... on Organization { login } } } } }"""
FIELDS_QUERY = """query TrackerFields($id: ID!, $after: String) {
 node(id: $id) { ... on ProjectV2 { id fields(first: 100, after: $after) {
 nodes { ... on ProjectV2FieldCommon { id name dataType } }
 pageInfo { hasNextPage endCursor } } } } }"""
REPOSITORIES_QUERY = """query TrackerRepositories($id: ID!, $after: String) {
 node(id: $id) { ... on ProjectV2 { id repositories(first: 100, after: $after) {
 nodes { nameWithOwner } pageInfo { hasNextPage endCursor } } } } }"""
ITEM_FIELDS = """id type isArchived
 content { __typename ... on Issue { id number title url state repository { nameWithOwner } }
 ... on PullRequest { number repository { nameWithOwner } } ... on DraftIssue { title } }
 start: fieldValueByName(name: $start) { __typename ... on ProjectV2ItemFieldDateValue {
 date field { ... on ProjectV2FieldCommon { id name dataType } } } }
 end: fieldValueByName(name: $end) { __typename ... on ProjectV2ItemFieldDateValue {
 date field { ... on ProjectV2FieldCommon { id name dataType } } } }
 status: fieldValueByName(name: "Status") { __typename
 ... on ProjectV2ItemFieldSingleSelectValue { name } }"""
ITEMS_QUERY = """query TrackerItems($id: ID!, $after: String, $start: String!, $end: String!) {
 node(id: $id) { ... on ProjectV2 { id
 items(first: 100, after: $after, archivedStates: [ARCHIVED, NOT_ARCHIVED]) {
 nodes { %s } pageInfo { hasNextPage endCursor } } } } }""" % ITEM_FIELDS
INSPECT_QUERY = """query TrackerInspectItem($id: ID!, $start: String!, $end: String!) {
 node(id: $id) { ... on ProjectV2Item { project { id } %s } } }""" % ITEM_FIELDS
ADD_MUTATION = """mutation TrackerAddItem($project: ID!, $content: ID!) {
 addProjectV2ItemById(input: {projectId: $project, contentId: $content}) {
 item { id isArchived content { ... on Issue { id } } } } }"""
DATE_MUTATION = """mutation TrackerSetDate($project: ID!, $item: ID!, $field: ID!, $date: Date!) {
 updateProjectV2ItemFieldValue(input: {projectId: $project, itemId: $item,
 fieldId: $field, value: {date: $date}}) { projectV2Item { id } } }"""


class TrackerError(Exception):
    """Unsafe, incomplete or unsupported configuration/API response."""


def require(condition, message):
    if not condition:
        raise TrackerError(message)


def iso_date(value, label):
    require(isinstance(value, str), f"{label} must be an ISO YYYY-MM-DD date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise TrackerError(f"{label} must be an ISO YYYY-MM-DD date") from exc
    require(parsed.isoformat() == value, f"{label} must use YYYY-MM-DD")
    return parsed


def as_of_date(value=None):
    if value is not None:
        return iso_date(value, "--as-of")
    try:
        return datetime.now(ZoneInfo("America/New_York")).date()
    except ZoneInfoNotFoundError as exc:
        raise TrackerError("America/New_York timezone data unavailable; supply --as-of YYYY-MM-DD. "
                           "The system timezone is not substituted.") from exc


def validate_config(config):
    require(isinstance(config, dict), "Configuration must be a JSON object")
    for key, expected in TARGET.items():
        require(config.get(key) == expected, f"Configuration {key} must be {expected!r}")
    require(config.get("date_fields") == {"start": "Start", "end": "End"},
            "Only the Start and End date fields are authorized")
    done, retired = config.get("done_statuses"), config.get("retired_issue_numbers")
    require(isinstance(done, list) and done and all(isinstance(x, str) and x.strip() for x in done),
            "done_statuses must be a nonempty list of names")
    require(isinstance(retired, list) and 32 in retired and all(type(x) is int and x > 0 for x in retired),
            "retired_issue_numbers must include retired issue #32")
    baseline = config.get("baseline")
    require(isinstance(baseline, list) and baseline, "baseline must be a nonempty list")
    identifiers, numbers = set(), set()
    for entry in baseline:
        require(isinstance(entry, dict), "Each baseline entry must be an object")
        ident, number = entry.get("id"), entry.get("issue_number")
        require(isinstance(ident, str) and re.fullmatch(r"(?:P[1-5]-\d{2}|M[0-5])", ident),
                f"Invalid baseline identifier: {ident!r}")
        require(ident not in identifiers, f"Duplicate baseline identifier: {ident}")
        require(type(number) is int and number in AUTHORIZED_ISSUES and number not in retired,
                f"Baseline issue {number!r} is outside the authorized non-retired issue set")
        require(number not in numbers, f"Duplicate baseline issue #{number}")
        identifiers.add(ident)
        numbers.add(number)
        require(iso_date(entry.get("start"), f"{ident} start") <= iso_date(entry.get("end"), f"{ident} end"),
                f"{ident} start is after its end")
        semantics = entry.get("date_semantics", "reference_window")
        require(semantics in ("reference_window", "learning_window"), f"{ident} has invalid date semantics")
        require(semantics != "learning_window" or number in {1, 9, 16, 23, 30},
                f"{ident}: flexible learning windows apply only to the five mini-course rows")
    require(numbers == AUTHORIZED_ISSUES,
            "baseline must contain exactly the 43 authorized issues (#1–44 except #2/#7/#14/#15/#19/#32/#33, plus #46–48 and #280–282)")
    additional = config.get("additional_scope")
    require(isinstance(additional, list), "additional_scope must be a list")
    for entry in additional:
        require(isinstance(entry, dict), "Each additional-scope entry must be an object")
        ident, hours = entry.get("id"), entry.get("hours")
        require(isinstance(ident, str) and ident and ident not in identifiers,
                f"Invalid or duplicate additional-scope identifier: {ident!r}")
        identifiers.add(ident)
        require(isinstance(entry.get("title"), str) and entry["title"].strip(), f"{ident} needs a title")
        require(type(hours) in (int, float) and math.isfinite(hours) and hours >= 0,
                f"{ident} hours must be finite and nonnegative")
        if entry.get("scheduled") is False:
            require(entry.get("start") is None and entry.get("end") is None,
                    f"{ident} is unbooked additional scope and cannot have dates")
        else:
            # A booked part (D-PLAN.40) is informational here: the tracker never applies addendum dates to issues.
            require(entry.get("scheduled") is True and iso_date(entry.get("start"), f"{ident} start")
                    <= iso_date(entry.get("end"), f"{ident} end"), f"{ident} booked dates are invalid")
        number = entry.get("issue_number")
        require(number is None or (type(number) is int and number > 0 and number not in retired and number not in numbers),
                f"{ident} issue link conflicts with baseline/retired scope")
        if number is not None:
            numbers.add(number)
    return config


def load_config(path):
    """Read the schedule registry and attach the configured Project identity."""
    try:
        tracker_settings.require()
    except tracker_settings.SettingsError as exc:
        raise TrackerError(str(exc)) from exc
    try:
        config = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise TrackerError(f"Cannot read configuration {path}: {exc}") from exc
    require(isinstance(config, dict) and not set(TARGET) & set(config),
            "Project identity belongs in tracker-settings.json, not the schedule registry")
    return validate_config(dict(config, **TARGET))


class GhGraphQL:
    """JSON travels through stdin, never shell text or interpolated arguments."""
    def __call__(self, query, **variables):
        try:
            result = subprocess.run(
                ["gh", "api", "graphql", "--hostname", "github.com", "--method", "POST", "--input", "-"],
                input=json.dumps({"query": query, "variables": variables}, ensure_ascii=True),
                capture_output=True, text=True, encoding="utf-8", timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise TrackerError(f"GitHub CLI transport failed: {exc}") from exc
        require(result.returncode == 0,
                f"GitHub CLI failed ({result.returncode}): {result.stderr.strip()[:1000]}")
        try:
            response = json.loads(result.stdout)
        except ValueError as exc:
            raise TrackerError("GitHub CLI returned invalid JSON") from exc
        require(isinstance(response, dict), "GraphQL response is not an object")
        require(not response.get("errors"), "GraphQL errors (partial data rejected): " +
                json.dumps(response.get("errors"), ensure_ascii=True)[:1500])
        require(isinstance(response.get("data"), dict), "GraphQL response has no data object")
        return response["data"]


def connection_nodes(api, query, connection, config, **variables):
    cursor, seen, nodes = None, set(), []
    while True:
        node = api(query, id=config["id"], after=cursor, **variables).get("node")
        require(isinstance(node, dict) and node.get("id") == config["id"],
                f"Project identity missing/mismatched while reading {connection}")
        page = node.get(connection)
        require(isinstance(page, dict) and isinstance(page.get("nodes"), list), f"Invalid {connection} connection")
        require(all(isinstance(item, dict) for item in page["nodes"]), f"Incomplete/inaccessible {connection} page")
        nodes.extend(page["nodes"])
        info = page.get("pageInfo")
        require(isinstance(info, dict) and type(info.get("hasNextPage")) is bool,
                f"Missing pagination metadata for {connection}")
        if not info["hasNextPage"]:
            return nodes
        cursor = info.get("endCursor")
        require(isinstance(cursor, str) and cursor and cursor not in seen,
                f"Invalid/repeated pagination cursor for {connection}")
        seen.add(cursor)


def fetch_issues(api, config):
    entries = config["baseline"]
    declarations = ", ".join(f"$n{i}: Int!" for i in range(len(entries)))
    selections = "\n".join(f"i{i}: issue(number: $n{i}) {{ id number title url state repository {{ nameWithOwner }} }}"
                            for i in range(len(entries)))
    query = ("query TrackerIssues($owner: String!, $repo: String!, " + declarations +
             ") { repository(owner: $owner, name: $repo) { nameWithOwner " + selections + " } }")
    owner, repo = config["repository"].split("/")
    variables = {f"n{i}": entry["issue_number"] for i, entry in enumerate(entries)}
    repository = api(query, owner=owner, repo=repo, **variables).get("repository")
    require(isinstance(repository, dict) and repository.get("nameWithOwner") == config["repository"],
            "Repository lookup returned wrong/inaccessible repository")
    return {entry["issue_number"]: repository.get(f"i{i}") for i, entry in enumerate(entries)}


def fetch_snapshot(api, config):
    user = api(PROJECT_QUERY, owner=config["owner"], number=config["number"]).get("user")
    require(isinstance(user, dict) and user.get("login") == config["owner"], "Project owner lookup missing/mismatched")
    project = user.get("projectV2")
    require(isinstance(project, dict), "Authorized project missing/inaccessible")
    for key in ("id", "url", "number"):
        require(project.get(key) == config[key], f"Remote project {key} does not match configuration")
    owner = project.get("owner") or {}
    require(owner.get("__typename") == "User" and owner.get("login") == config["owner"],
            "Remote project owner does not match the authorized user")
    fields = connection_nodes(api, FIELDS_QUERY, "fields", config)
    repositories = connection_nodes(api, REPOSITORIES_QUERY, "repositories", config)
    items = connection_nodes(api, ITEMS_QUERY, "items", config, **config["date_fields"])
    ids = [item.get("id") for item in items]
    require(all(isinstance(x, str) and x for x in ids) and len(ids) == len(set(ids)),
            "Missing/duplicate project item IDs across pages")
    return {"project": project, "fields": fields, "repositories": repositories,
            "items": items, "issues": fetch_issues(api, config)}


def read_date_value(item, key, field):
    require(key in item, f"Item {item['id']} response omitted {key}")
    value = item.get(key)
    if value is None:
        return None
    require(isinstance(value, dict) and value.get("__typename") == "ProjectV2ItemFieldDateValue",
            f"Item {item['id']} has an unexpected {key} field-value type")
    metadata = value.get("field") or {}
    require(metadata.get("id") == field["id"] and metadata.get("name") == field["name"] and metadata.get("dataType") == "DATE",
            f"Item {item['id']} {key} field identity mismatch")
    result = value.get("date")
    if result is not None:
        iso_date(result, f"Item {item['id']} {key}")
    return result


def prefix_matches(title, identifier):
    return isinstance(title, str) and bool(re.match(
        r"^\s*(?:\[" + re.escape(identifier) + r"\]|" + re.escape(identifier) + r"(?=$|\s|[:–—·]))", title))


def empty_report(as_of=None, apply=False):
    return {"schema_version": 1, "mode": "apply" if apply else "check", "project": dict(TARGET),
            "as_of": as_of.isoformat() if as_of else None, "timezone": "America/New_York",
            "result": "error", "exit_code": 2, "errors": [], "warnings": [], "baseline": [],
            "additional_scope": [], "managed_backlog": [], "ignored_items": [], "linked_repositories": [],
            "planned_actions": [], "performed_actions": [], "verification": "not_requested"}


def finish_report(report):
    code = 2 if report["errors"] else (1 if report["planned_actions"] else 0)
    report.update(exit_code=code, result={0: "clean", 1: "drift", 2: "error"}[code])
    report["summary"] = {"baseline_count": len(report["baseline"]), "planned_actions": len(report["planned_actions"]),
                         "managed_backlog_count": len(report["managed_backlog"]),
                         "overdue": sum(row.get("overdue", False) for row in report["baseline"]),
                         "warnings": len(report["warnings"]), "errors": len(report["errors"])}
    return report


def backlog_identities(state):
    """Read-only classification; this never expands the 43-issue write allowlist."""
    if state is None:
        return {}
    require(isinstance(state, dict) and state.get("schema_version") == 1 and isinstance(state.get("issues"), dict),
            "Backlog identity state schema is invalid")
    expected = {key: TARGET[key] for key in ("repository", "owner", "number", "id")}
    require(state.get("target") == expected, "Backlog identity state targets a different project/repository")
    records = {}
    for key, record in state["issues"].items():
        require(isinstance(record, dict), "Backlog identity record is invalid")
        if record.get("disposition") != "create":
            continue
        number, node_id = record.get("number"), record.get("node_id")
        require(isinstance(key, str) and key and type(number) is int and number > 0 and
                number not in AUTHORIZED_ISSUES | HISTORICAL_ISSUES and number not in records and
                isinstance(node_id, str) and node_id, "Backlog identity collides with protected or duplicate issue scope")
        records[number] = {"key": key, "node_id": node_id}
    return records


def preflight(config, snapshot, as_of, apply=False, backlog_state=None):
    report = empty_report(as_of, apply)
    report["project"]["title"] = snapshot["project"].get("title")
    fields_by_name, field_ids, date_fields = defaultdict(list), set(), {}
    for field in snapshot["fields"]:
        if not all(isinstance(field.get(k), str) and field[k] for k in ("id", "name", "dataType")):
            report["errors"].append("Incomplete/unsupported project field metadata")
            continue
        if field["id"] in field_ids:
            report["errors"].append(f"Duplicate field ID across pages: {field['id']}")
        field_ids.add(field["id"])
        fields_by_name[field["name"]].append(field)
    for key, name in config["date_fields"].items():
        matches = fields_by_name[name]
        if len(matches) != 1 or matches[0]["dataType"] != "DATE":
            report["errors"].append(f"Expected exactly one DATE field named {name!r}; found {len(matches)}")
        else:
            date_fields[key] = matches[0]
    status_fields = fields_by_name["Status"]
    if len(status_fields) > 1 or (status_fields and status_fields[0]["dataType"] != "SINGLE_SELECT"):
        report["errors"].append("Status field is ambiguous or not SINGLE_SELECT")
    elif not status_fields:
        report["warnings"].append("Status field absent; completion/status consistency cannot be fully checked")
    for repository in snapshot["repositories"]:
        name = repository.get("nameWithOwner")
        if not isinstance(name, str) or "/" not in name:
            report["errors"].append("Incomplete linked repository identity")
        else:
            report["linked_repositories"].append(name)
    if config["repository"] not in report["linked_repositories"]:
        report["warnings"].append("Authorized repository is not linked in project settings; no link change attempted")
    managed, by_number = {entry["issue_number"] for entry in config["baseline"]}, defaultdict(list)
    backlog = backlog_identities(backlog_state)
    for item in snapshot["items"]:
        content = item.get("content")
        if not isinstance(content, dict) or content.get("__typename") not in ("Issue", "PullRequest", "DraftIssue"):
            report["ignored_items"].append({"item_id": item["id"], "reason": "unavailable_content"})
            report["errors"].append(f"Item {item['id']} inaccessible/unknown; membership cannot be established")
            continue
        kind, number = content.get("__typename"), content.get("number")
        repository = (content.get("repository") or {}).get("nameWithOwner")
        expected_type = {"Issue": "ISSUE", "PullRequest": "PULL_REQUEST", "DraftIssue": "DRAFT_ISSUE"}[kind]
        if item.get("type") != expected_type or type(item.get("isArchived")) is not bool:
            report["errors"].append(f"Item {item['id']} has ambiguous type/archive metadata")
            continue
        if kind != "DraftIssue" and (not isinstance(repository, str) or "/" not in repository or
                                     type(number) is not int or number <= 0):
            report["errors"].append(f"Item {item['id']} has incomplete repository/issue identity")
            continue
        if kind != "Issue":
            reason = "draft" if kind == "DraftIssue" else "non_issue"
        elif repository != config["repository"]:
            reason = "foreign_repository"
        elif number in config["retired_issue_numbers"] or number == 32:
            reason = "retired"
        elif number in backlog:
            if content.get("id") != backlog[number]["node_id"]:
                report["errors"].append(f"Backlog issue #{number} node identity differs from its recorded identity")
                continue
            report["managed_backlog"].append({"key": backlog[number]["key"], "issue_number": number,
                                               "item_id": item["id"], "archived": item["isArchived"],
                                               "audit_owner": "tools/backlog_tracker.py"})
            continue
        elif number not in managed:
            reason = "unmanaged_issue"
        else:
            by_number[number].append(item)
            continue
        report["ignored_items"].append({"item_id": item["id"], "reason": reason,
                                        "repository": repository, "issue_number": number})
    for entry in config["baseline"]:
        number, ident = entry["issue_number"], entry["id"]
        issue = snapshot["issues"].get(number)
        row = {"id": ident, "issue_number": number, "expected_start": entry["start"],
               "expected_end": entry["end"], "present": False, "overdue": False}
        report["baseline"].append(row)
        if not isinstance(issue, dict) or not issue.get("id"):
            report["errors"].append(f"{ident}: repository issue #{number} missing/inaccessible")
            continue
        if issue.get("number") != number or (issue.get("repository") or {}).get("nameWithOwner") != config["repository"]:
            report["errors"].append(f"{ident}: repository/number mismatch for issue #{number}")
            continue
        if not prefix_matches(issue.get("title"), ident):
            report["errors"].append(f"Issue #{number} title does not start with expected ID {ident}")
        state = issue.get("state")
        if state not in ("OPEN", "CLOSED"):
            report["errors"].append(f"Issue #{number} has an unknown issue state")
        row.update(title=issue.get("title"), url=issue.get("url"), issue_state=state)
        items, status = by_number[number], None
        if len(items) > 1:
            report["errors"].append(f"{ident}: duplicate project membership for issue #{number}")
            continue
        if items:
            item = items[0]
            row.update(present=True, item_id=item["id"], archived=item.get("isArchived"))
            if type(item.get("isArchived")) is not bool or item["isArchived"]:
                report["errors"].append(f"{ident}: archived/unknown archive state; do not re-add or unarchive")
                continue
            if item["content"].get("id") != issue["id"] or not prefix_matches(item["content"].get("title"), ident):
                report["errors"].append(f"{ident}: project content disagrees with repository issue")
                continue
            status_value = item.get("status")
            if status_value is not None:
                if not isinstance(status_value, dict) or status_value.get("__typename") != "ProjectV2ItemFieldSingleSelectValue":
                    report["errors"].append(f"{ident}: unexpected Status value type")
                else:
                    status = status_value.get("name")
            for key, field in date_fields.items():
                try:
                    row[key] = read_date_value(item, key, field)
                    if row[key] != entry[key]:
                        report["planned_actions"].append({"action": "set_date", "id": ident, "issue_number": number,
                            "item_id": item["id"], "field_id": field["id"], "field": field["name"],
                            "key": key, "before": row[key], "after": entry[key]})
                except TrackerError as exc:
                    report["errors"].append(str(exc))
        else:
            report["planned_actions"].append({"action": "add_item", "id": ident,
                "issue_number": number, "issue_node_id": issue["id"]})
            for key, field in date_fields.items():
                report["planned_actions"].append({"action": "set_date", "id": ident, "issue_number": number,
                    "item_id": None, "field_id": field["id"], "field": field["name"],
                    "key": key, "before": None, "after": entry[key]})
        row["status"] = status
        if (state == "CLOSED") != (status in config["done_statuses"]):
            report["warnings"].append(f"{ident} #{number}: issue state {state} disagrees with project status {status!r}; report only")
        row["date_semantics"] = entry.get("date_semantics", "reference_window")
        if state == "OPEN" and row["date_semantics"] != "learning_window" and as_of > iso_date(entry["end"], ident):
            row["overdue"] = True
            report["warnings"].append(f"{ident} #{number}: overdue against baseline end {entry['end']} (open issue)")
    report["additional_scope"] = [dict(entry, tracking="unlinked" if entry["issue_number"] is None
                                       else ("linked_partly_booked" if entry.get("scheduled") else "linked_unbooked"))
                                  for entry in config["additional_scope"]]
    if report["additional_scope"]:
        hours = sum(entry["hours"] for entry in config["additional_scope"])
        report["warnings"].append(f"Additional scope: {hours:g} h remains unbooked; this monitor never assigns its dates")
    if report["ignored_items"]:
        report["warnings"].append(f"{len(report['ignored_items'])} foreign/draft/retired/unmanaged items are report only")
    report["warnings"].append("Aligned dates establish schedule synchronization, not capacity or gate completion")
    return finish_report(report)


def apply_actions(api, config, report, snapshot):
    require(not report["errors"], "Preflight errors prohibit every mutation")
    item_ids = {row["issue_number"]: row["item_id"] for row in report["baseline"] if row.get("item_id")}
    expected_dates = {(action["issue_number"], action["key"]): action["before"]
                      for action in report["planned_actions"] if action["action"] == "set_date"}
    for action in report["planned_actions"]:
        number = action["issue_number"]
        require(number in AUTHORIZED_ISSUES and number not in config["retired_issue_numbers"], "Mutation target not authorized")
        if action["action"] == "add_item":
            # A missing item can have been added/archived, or its issue transferred,
            # since the initial snapshot. Recheck BEFORE the membership mutation.
            fresh = fetch_snapshot(api, config)
            current = preflight(config, fresh, iso_date(report["as_of"], "report as_of"))
            require(not current["errors"], "Pre-add preflight failed: " + "; ".join(current["errors"]))
            row = next(row for row in current["baseline"] if row["issue_number"] == number)
            require(not row["present"] and fresh["issues"][number]["id"] == action["issue_node_id"],
                    f"Issue #{number} membership/identity changed before add; stopped")
            item = (api(ADD_MUTATION, project=config["id"], content=action["issue_node_id"])
                    .get("addProjectV2ItemById") or {}).get("item")
            require(isinstance(item, dict) and item.get("id") and item.get("isArchived") is False and
                    (item.get("content") or {}).get("id") == action["issue_node_id"],
                    "Add response missing/mismatched; inspect outcome before retry")
            item_ids[number] = item["id"]
        else:
            require(action["action"] == "set_date" and action["field"] in ("Start", "End"), "Only Start/End updates authorized")
            item_id = item_ids[number]
            # Inspect immediately before EACH date mutation, including the second field.
            # Own acknowledged writes update the expected values; other edits stop apply.
            item = api(INSPECT_QUERY, id=item_id, **config["date_fields"]).get("node")
            require(isinstance(item, dict) and item.get("id") == item_id and
                    item.get("type") == "ISSUE" and (item.get("project") or {}).get("id") == config["id"] and
                    item.get("isArchived") is False and (item.get("content") or {}).get("__typename") == "Issue" and
                    (item.get("content") or {}).get("id") == snapshot["issues"][number]["id"],
                    f"Issue #{number} changed membership/archive/content after preflight; stopped")
            content = item["content"]
            require(content.get("number") == number and
                    (content.get("repository") or {}).get("nameWithOwner") == config["repository"] and
                    prefix_matches(content.get("title"), action["id"]),
                    f"Issue #{number} changed repository/number/title after preflight; stopped")
            for planned in report["planned_actions"]:
                if planned["action"] == "set_date" and planned["issue_number"] == number:
                    actual = read_date_value(item, planned["key"], {"id": planned["field_id"], "name": planned["field"]})
                    require(actual == expected_dates[(number, planned["key"])],
                            f"Issue #{number} {planned['field']} changed after preflight; stopped")
            updated = (api(DATE_MUTATION, project=config["id"], item=item_id, field=action["field_id"], date=action["after"])
                       .get("updateProjectV2ItemFieldValue") or {}).get("projectV2Item")
            require(isinstance(updated, dict) and updated.get("id") == item_id,
                    "Date-update response missing/mismatched; inspect before retry")
            expected_dates[(number, action["key"])] = action["after"]
        report["performed_actions"].append(dict(action, outcome="acknowledged"))


def monitor(config, api, as_of, apply=False, backlog_state=None):
    report = empty_report(as_of, apply)
    try:
        validate_config(config)
        backlog_identities(backlog_state)
        snapshot = fetch_snapshot(api, config)
        report = preflight(config, snapshot, as_of, apply, backlog_state)
        if not apply or report["errors"] or not report["planned_actions"]:
            return report
        write_error = None
        try:
            apply_actions(api, config, report, snapshot)
        except TrackerError as exc:
            write_error = str(exc)
        performed, attempted = report["performed_actions"], report["planned_actions"]
        try:
            report = preflight(config, fetch_snapshot(api, config), as_of, apply=True, backlog_state=backlog_state)
            report["verification"] = "passed" if report["exit_code"] == 0 else "failed"
        except TrackerError as exc:
            report["errors"].append(f"Fresh verification failed: {exc}")
            report["verification"] = "unavailable"
        report["performed_actions"], report["attempted_plan"] = performed, attempted
        if write_error:
            report["errors"].append("Apply stopped; no automatic retry. " + write_error)
        finish_report(report)
    except TrackerError as exc:
        report["errors"].append(str(exc))
        finish_report(report)
    return report


def markdown(report):
    def cell(value):
        return str(value if value is not None else "—").replace("|", "\\|").replace("\n", " ").replace("\r", " ")
    lines = ["# Project tracking report", "", f"Result: **{report['result']}** (exit {report['exit_code']}); "
             f"mode: {report['mode']}; as of: {report['as_of']} (America/New_York).", "", f"Project: {TARGET['url']}", "",
             "Only baseline membership and Start/End dates are managed. Statuses and issue content are never changed."]
    for name in ("errors", "warnings"):
        if report[name]:
            lines += ["", f"## {name.title()}", ""] + [f"- {cell(item)}" for item in report[name]]
    lines += ["", "## Baseline", "", "| ID | Issue | Present | Start / expected | End / expected | State / Status | Overdue |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in report["baseline"]:
        values = [row["id"], f"#{row['issue_number']}", row["present"], f"{row.get('start')} / {row['expected_start']}",
                  f"{row.get('end')} / {row['expected_end']}", f"{row.get('issue_state')} / {row.get('status')}", row["overdue"]]
        lines.append("| " + " | ".join(cell(v) for v in values) + " |")
    for title, key in (("Planned date/membership changes", "planned_actions"), ("Acknowledged changes", "performed_actions"),
                       ("Unbooked additional scope", "additional_scope"), ("Managed engineering backlog (separate audit)", "managed_backlog"),
                       ("Ignored items", "ignored_items")):
        lines += ["", f"## {title}", ""]
        lines += ["- " + cell(json.dumps(item, ensure_ascii=True, sort_keys=True)) for item in report[key]] or ["None."]
    return "\n".join(lines + ["", f"Fresh apply verification: {report['verification']}.", ""])


def main(argv=None, *, legacy=False):
    parser = argparse.ArgumentParser(description=__doc__)
    if legacy:
        parser.add_argument("project_number", nargs="?", help="Legacy argument: must equal the configured Project number")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--backlog-state", type=Path, default=DEFAULT_CONFIG.parent / "backlog-state.json",
                        help="Optional read-only identity map for separately monitored engineering backlog")
    parser.add_argument("--as-of", help="Explicit America/New_York calendar date, YYYY-MM-DD")
    parser.add_argument("--output-dir", type=Path, help="Also save report.json and summary.md")
    parser.add_argument("--apply", action="store_true", help="Add missing baseline items and repair only Start/End drift")
    args = parser.parse_args(argv)
    report = empty_report(apply=args.apply)
    try:
        if legacy and args.project_number not in (None, str(TARGET.get("number"))):
            raise TrackerError("Legacy positional project number must equal the configured Project number")
        today = as_of_date(args.as_of)
        report["as_of"] = today.isoformat()
        config = load_config(args.config)
        backlog_state = None
        if args.backlog_state.exists():
            try:
                backlog_state = json.loads(args.backlog_state.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError) as exc:
                raise TrackerError(f"Cannot read backlog identities: {exc}") from exc
        report = monitor(config, GhGraphQL(), today, args.apply, backlog_state)
    except TrackerError as exc:
        report["errors"].append(str(exc))
        finish_report(report)
    if args.output_dir:
        try:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            (args.output_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
            (args.output_dir / "summary.md").write_text(markdown(report), encoding="utf-8")
        except OSError as exc:
            report["errors"].append(f"Cannot write report files: {exc}")
            finish_report(report)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    print(markdown(report), file=sys.stderr)
    return report["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
