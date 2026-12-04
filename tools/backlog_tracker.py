"""Audit or explicitly populate the approved source-derived GitHub backlog.

Default operation is read-only. --apply owns keyed body blocks, new issue titles,
additive aia:* labels, parent/dependency links, membership and Engineering hours only.
It never edits dates, Status, issue state, assignees, milestones or human checklists.
Writes are checkpointed. An ambiguous write stops; the next run recovers by key.
"""
from __future__ import annotations

import argparse
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_settings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# Repository/Project identity and the repository's expected visibility come from
# tracker-settings.json. TARGET is filled in place from it (tests install a
# fixture). Every GitHub read/write compares visibility in both directions.
TARGET = tracker_settings.TARGET
VISIBILITY_KEY = "repository_visibility"
VISIBILITIES = tracker_settings.VISIBILITIES
# Mirrors project_tracker.AUTHORIZED_ISSUES (D-PLAN.55/.56). Historical numbers stay
# protected: #2 and the Herd rows left the reference, #32 is retired and #45 is a PR.
HISTORICAL_NUMBERS = {2, 7, 14, 15, 19, 32, 33, 45}
BASELINE_NUMBERS = (set(range(1, 45)) - HISTORICAL_NUMBERS) | {46, 47, 48, 280, 281, 282}
FIELD_NAME = "Engineering hours"
KEY_PATTERN = r"(?:SDD-\d{2}:MS-\d+|ADDENDUM-\d{2}(?::[A-Za-z0-9-]+)?|ENV:GAP-00\.[56]|P[1-5]-\d{2}|M[0-5])"
START_PATTERN = re.compile(r"<!-- aia-backlog:key=(" + KEY_PATTERN + r") -->")
END = "<!-- /aia-backlog -->"
CHECKLIST = """\n\n## Execution record (maintained by the owner)

- [ ] Prerequisites and open decisions reviewed
- [ ] Work and required checks completed
- [ ] Acceptance evidence linked below
- [ ] Owner acceptance and actual attended effort recorded

Evidence, decisions and actual effort:
"""


class BacklogError(Exception):
    """Incomplete, ambiguous or unsafe state; no blind write retries."""


class ApplyLock:
    """Exclusive local apply lease; stale leases require explicit inspection."""
    def __init__(self, path):
        self.path = Path(path)
        self.claim = json.dumps({"pid": os.getpid(), "claim": uuid.uuid4().hex,
                                 "created_unix": time.time(), "target": TARGET}, sort_keys=True) + "\n"

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.path.open("x", encoding="utf-8") as handle:
                handle.write(self.claim)
        except FileExistsError as exc:
            raise BacklogError(f"Another apply may be active: {self.path}. Inspect its process before explicitly removing a stale lock; never run simultaneous applies from another machine.") from exc
        return self

    def __exit__(self, *_):
        if self.path.exists() and self.path.read_text(encoding="utf-8") == self.claim:
            self.path.unlink()


def require(condition, message):
    if not condition:
        raise BacklogError(message)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def json_file(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise BacklogError(f"Cannot read {path}: {exc}") from exc


def expected_visibility(path=None):
    if path is None:
        try:
            value = tracker_settings.require().get(VISIBILITY_KEY)
        except tracker_settings.SettingsError as exc:
            raise BacklogError(str(exc)) from exc
        path = tracker_settings.FILENAME
    else:
        value = json_file(path).get(VISIBILITY_KEY)
    require(value in VISIBILITIES, f"{Path(path).name} must set {VISIBILITY_KEY} to one of {', '.join(VISIBILITIES)}")
    return value


def check_visibility(is_private, expected, context):
    """Fail closed unless the API reports a definite visibility equal to the configured one."""
    require(type(is_private) is bool, f"{context}: repository visibility was not reported")
    actual = "private" if is_private else "public"
    require(actual == expected, f"{context}: repository is {actual}, but the configured visibility is {expected}")


def validate_catalog(catalog):
    require(isinstance(catalog, dict) and catalog.get("schema_version") == 1, "Unsupported catalog schema")
    require(catalog.get("target") == TARGET, "Catalog target is not the configured repository and Project")
    require(isinstance(catalog.get("items"), list) and catalog["items"], "Catalog items are missing")
    items = catalog["items"]
    keys = [item.get("key") for item in items if isinstance(item, dict)]
    require(len(keys) == len(items) and all(isinstance(key, str) and re.fullmatch(KEY_PATTERN, key) for key in keys),
            "Invalid backlog key")
    require(len(keys) == len(set(keys)), "Duplicate backlog keys")
    key_set = set(keys)
    existing_numbers = set()
    for item in items:
        key = item["key"]
        require(item.get("disposition") in {"create", "existing"}, f"{key}: invalid disposition")
        require(isinstance(item.get("title"), str) and 0 < len(item["title"]) <= 256, f"{key}: invalid title")
        require(isinstance(item.get("body"), str) and item["body"].strip(), f"{key}: body missing")
        require("aia-backlog:" not in item["body"] and END not in item["body"], f"{key}: nested ownership marker")
        require(not re.search(r"(?m)^\s*[-*] \[[ xX]\]", item["body"]), f"{key}: mutable checkboxes cannot be managed")
        hours = item.get("engineering_hours")
        require(hours is None or (type(hours) in (int, float) and math.isfinite(hours) and hours >= 0), f"{key}: invalid hours")
        labels = item.get("labels", [])
        require(isinstance(labels, list) and all(isinstance(label, str) and label.startswith("aia:") and len(label) <= 50 for label in labels),
                f"{key}: only additive aia:* labels are managed")
        require(len(labels) == len(set(labels)), f"{key}: duplicate labels")
        dependencies = item.get("dependencies", [])
        require(isinstance(dependencies, list) and len(dependencies) == len(set(dependencies)) and
                all(dep in key_set and dep != key for dep in dependencies), f"{key}: invalid dependencies")
        parent = item.get("parent")
        if parent:
            require(isinstance(parent, dict) and len(parent) == 1, f"{key}: ambiguous parent")
            if "issue_number" in parent:
                require(parent["issue_number"] in BASELINE_NUMBERS, f"{key}: parent outside approved baseline")
            else:
                require(parent.get("key") in key_set and parent["key"] != key, f"{key}: parent key invalid")
        if item["disposition"] == "existing":
            number = item.get("existing_issue_number")
            require(type(number) is int and number in BASELINE_NUMBERS and number not in existing_numbers,
                    f"{key}: existing issue outside baseline or duplicated")
            existing_numbers.add(number)
            require(not parent and hours is None, f"{key}: baseline hierarchy and estimates remain unowned")
    # Dependencies and hierarchy each have to be acyclic.
    for relationship in ("dependencies", "parent"):
        active, visited = set(), set()
        by_key = {item["key"]: item for item in items}
        def visit(key):
            require(key not in active, f"Cycle in {relationship} at {key}")
            if key in visited:
                return
            active.add(key)
            item = by_key[key]
            targets = item.get("dependencies", []) if relationship == "dependencies" else [item.get("parent", {}).get("key")] if item.get("parent") else []
            for target in targets:
                if target:
                    visit(target)
            active.remove(key)
            visited.add(key)
        for key in keys:
            visit(key)
    return catalog


def load_catalog(path, parent_path=None, root=ROOT):
    catalog = json_file(path)
    if parent_path:
        parent = json_file(parent_path)
        require(parent.get("target") == catalog.get("target"), "Parent catalog target mismatch")
        catalog["items"] = catalog.get("items", []) + parent.get("items", [])
        catalog["sources"] = catalog.get("sources", []) + parent.get("sources", [])
    validate_catalog(catalog)
    root = Path(root).resolve()
    for source in catalog.get("sources", []):
        relative = source.get("path", "")
        actual = (root / relative).resolve()
        require(relative and actual.is_relative_to(root) and actual.is_file(), f"Source missing/outside repository: {relative}")
        require(hashlib.sha256(actual.read_bytes()).hexdigest() == source.get("sha256"),
                f"Source changed: {relative}; regenerate and review the catalog before tracking")
    return catalog


def empty_state():
    return {"schema_version": 1, "target": dict(TARGET), "issues": {}}


def load_state(path):
    state = json_file(path) if Path(path).exists() else empty_state()
    require(state.get("schema_version") == 1 and state.get("target") == TARGET and isinstance(state.get("issues"), dict),
            "Remote identity state has a mismatched schema/target")
    return state


def save_state(path, state):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(state, indent=2, ensure_ascii=True, sort_keys=True) + "\n", encoding="utf-8")
    # Windows readers/AV can briefly open the destination without delete sharing.
    # Retry this local atomic rename only; no remote mutation is repeated. If the
    # lock persists, retain both the old checkpoint and the complete new .tmp.
    for attempt in range(10):
        try:
            temporary.replace(path)
            return
        except PermissionError as exc:
            if attempt == 9:
                raise BacklogError(f"Checkpoint rename remained locked after 10 attempts: {path}. "
                                   f"The previous checkpoint and pending {temporary.name} are retained; "
                                   "reconcile remote state before resuming.") from exc
            time.sleep(min(0.1 * (attempt + 1), 0.5))


def block_parts(body):
    matches = list(START_PATTERN.finditer(body))
    require(len(matches) <= 1 and body.count(END) == len(matches), "Malformed or multiple backlog ownership blocks")
    if not matches:
        require("aia-backlog:" not in body, "Unrecognized backlog ownership marker")
        return None
    match = matches[0]
    end = body.find(END, match.end())
    require(end >= match.end(), "Backlog block terminator precedes its start")
    content = body[match.end():end]
    header = re.match(r"\n<!-- aia-backlog:sha256=([0-9a-f]{64}) -->\n", content)
    require(header is not None, "Managed block has no checksum")
    text = content[header.end():]
    require(sha(text) == header.group(1), "Managed block was edited outside its source; review rather than overwrite")
    return {"key": match.group(1), "content": text, "hash": header.group(1),
            "start": match.start(), "end": end + len(END)}


def render_content(item, identities):
    content = item["body"].rstrip() + "\n"
    dependencies = item.get("dependencies", [])
    if dependencies:
        content += "\n### Tracked prerequisite work packages\n\n"
        for key in dependencies:
            number = identities.get(key, {}).get("number")
            content += (f"- [{key}](https://github.com/{TARGET['repository']}/issues/{number})\n" if number
                        else f"- `{key}` — source-mapped prerequisite; issue identity pending population.\n")
        content += "\nThese links identify prerequisites; they do not mark the prerequisite accepted or schedule this work.\n"
    return content


def managed_block(item, identities):
    text = render_content(item, identities)
    return f"<!-- aia-backlog:key={item['key']} -->\n<!-- aia-backlog:sha256={sha(text)} -->\n{text}{END}"


def merged_body(current, item, identities, allow_append=False):
    parts = block_parts(current)
    block = managed_block(item, identities)
    if parts:
        require(parts["key"] == item["key"], "Issue key does not match catalog identity")
        return current[:parts["start"]] + block + current[parts["end"]:]
    require(allow_append, "Managed issue lost its ownership block")
    return current.rstrip() + ("\n\n" if current.strip() else "") + block


ISSUE_FIELDS = """id databaseId number title body state updatedAt url
labels(first:100) { nodes { name } pageInfo { hasNextPage } }
blockedBy(first:100) { nodes { id databaseId number repository { nameWithOwner } } pageInfo { hasNextPage } }
parent { id number repository { nameWithOwner } }"""
ISSUES_QUERY = """query BacklogIssues($owner:String!,$name:String!,$after:String) {
 repository(owner:$owner,name:$name) { nameWithOwner isPrivate
 issues(first:100,after:$after,orderBy:{field:CREATED_AT,direction:ASC}) {
 nodes { %s } pageInfo { hasNextPage endCursor } } } }""" % ISSUE_FIELDS
ONE_QUERY = """query BacklogIssue($owner:String!,$name:String!,$number:Int!) {
 repository(owner:$owner,name:$name) { nameWithOwner isPrivate issue(number:$number) { %s } } }""" % ISSUE_FIELDS
PROJECT_QUERY = """query BacklogProject($owner:String!,$number:Int!) {
 user(login:$owner) { login projectV2(number:$number) { id number url
 owner { ... on User { login } } fields(first:100) { nodes {
 ... on ProjectV2FieldCommon { id name dataType } } pageInfo { hasNextPage } } } } }"""
ITEMS_QUERY = """query BacklogItems($id:ID!,$after:String) { node(id:$id) { ... on ProjectV2 { id
 items(first:100,after:$after,archivedStates:[ARCHIVED,NOT_ARCHIVED]) {
 nodes { id isArchived content { ... on Issue { id number repository { nameWithOwner } } }
 hours:fieldValueByName(name:"Engineering hours") { ... on ProjectV2ItemFieldNumberValue { number } }
 start:fieldValueByName(name:"Start") { ... on ProjectV2ItemFieldDateValue { date } }
 end:fieldValueByName(name:"End") { ... on ProjectV2ItemFieldDateValue { date } } }
 pageInfo { hasNextPage endCursor } } } } }"""
CREATE_FIELD = """mutation BacklogCreateField($project:ID!) {
 createProjectV2Field(input:{projectId:$project,dataType:NUMBER,name:"Engineering hours"}) {
 projectV2Field { ... on ProjectV2FieldCommon { id name dataType } } } }"""
ADD_ITEM = """mutation BacklogAddItem($project:ID!,$content:ID!) {
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}) { item { id } } }"""
SET_HOURS = """mutation BacklogSetHours($project:ID!,$item:ID!,$field:ID!,$hours:Float!) {
 updateProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field,value:{number:$hours}}) {
 projectV2Item { id } } }"""


def normalize_issue(issue):
    require(isinstance(issue, dict) and issue.get("id") and type(issue.get("number")) is int and
            type(issue.get("databaseId")) is int, "Issue identity is incomplete")
    labels = issue.get("labels") or {}
    require(labels.get("pageInfo", {}).get("hasNextPage") is False, "Issue has more labels than the complete page supports")
    issue = dict(issue)
    issue["labels"] = [label["name"] for label in labels.get("nodes", [])]
    blockers = issue.get("blockedBy") or {}
    require(blockers.get("pageInfo", {}).get("hasNextPage") is False, "Issue dependency page is incomplete")
    issue["blockedBy"] = blockers.get("nodes", [])
    require(isinstance(issue["blockedBy"], list) and all(isinstance(blocker, dict) and blocker.get("id") and
            type(blocker.get("databaseId")) is int for blocker in issue["blockedBy"]), "Incomplete dependency identity")
    return issue


class GitHub:
    """Only explicit writes call mutate; JSON is passed via stdin, never a shell."""
    def __init__(self, delay=1.1, visibility=None):
        require(math.isfinite(delay) and delay >= 1, "At least one finite second between mutations is required")
        self.visibility = expected_visibility() if visibility is None else visibility
        require(self.visibility in VISIBILITIES, "Configured repository visibility is invalid")
        self.delay, self.last_write = delay, 0.0

    def request(self, method, path, payload=None, mutation=False):
        if mutation:
            time.sleep(max(0, self.delay - (time.monotonic() - self.last_write)))
        command = ["gh", "api", path, "--hostname", "github.com", "--method", method]
        if payload is not None:
            command += ["--input", "-"]
        try:
            result = subprocess.run(command, input=json.dumps(payload, ensure_ascii=True) if payload is not None else None,
                                    capture_output=True, text=True, encoding="utf-8", timeout=90, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise BacklogError("API transport failed. Stop and rerun read-only to reconcile any uncertain write: " + str(exc)) from exc
        finally:
            if mutation:
                self.last_write = time.monotonic()
        require(result.returncode == 0, f"GitHub {method} failed ({result.returncode}); no automatic retry: {result.stderr.strip()[:800]}")
        try:
            value = json.loads(result.stdout) if result.stdout.strip() else {}
        except ValueError as exc:
            raise BacklogError("Invalid API response; reconcile before retry") from exc
        if path == "graphql":
            require(isinstance(value, dict) and not value.get("errors") and isinstance(value.get("data"), dict),
                    "GraphQL incomplete/error response: " + json.dumps(value.get("errors", []))[:800])
            return value["data"]
        return value

    def gql(self, query, **variables):
        return self.request("POST", "graphql", {"query": query, "variables": variables}, query.lstrip().startswith("mutation"))

    @staticmethod
    def next_cursor(page, seen):
        info = page.get("pageInfo", {})
        require(type(info.get("hasNextPage")) is bool, "Missing pagination metadata")
        if not info["hasNextPage"]:
            return None
        cursor = info.get("endCursor")
        require(isinstance(cursor, str) and cursor and cursor not in seen, "Invalid/repeated API cursor")
        seen.add(cursor)
        return cursor

    def snapshot(self):
        user = self.gql(PROJECT_QUERY, owner=TARGET["owner"], number=TARGET["number"]).get("user") or {}
        project = user.get("projectV2") or {}
        require(user.get("login") == TARGET["owner"] and project.get("id") == TARGET["id"] and
                project.get("number") == TARGET["number"] and project.get("owner", {}).get("login") == TARGET["owner"],
                "Project identity mismatch")
        require(project.get("fields", {}).get("pageInfo", {}).get("hasNextPage") is False, "Project field page incomplete")
        issues, cursor, seen = [], None, set()
        owner, name = TARGET["repository"].split("/")
        while True:
            repository = self.gql(ISSUES_QUERY, owner=owner, name=name, after=cursor).get("repository") or {}
            require(repository.get("nameWithOwner") == TARGET["repository"], "Target repository identity mismatch")
            check_visibility(repository.get("isPrivate"), self.visibility, "Target repository")
            page = repository.get("issues") or {}
            require(isinstance(page.get("nodes"), list), "Incomplete issue page")
            issues.extend(normalize_issue(issue) for issue in page["nodes"])
            cursor = self.next_cursor(page, seen)
            if cursor is None:
                break
        items, cursor, seen = [], None, set()
        while True:
            node = self.gql(ITEMS_QUERY, id=TARGET["id"], after=cursor).get("node") or {}
            require(node.get("id") == TARGET["id"], "Project item identity mismatch")
            page = node.get("items") or {}
            require(isinstance(page.get("nodes"), list), "Incomplete item page")
            items.extend(page["nodes"])
            cursor = self.next_cursor(page, seen)
            if cursor is None:
                break
        labels, page_number = [], 1
        while True:
            page = self.request("GET", f"repos/{TARGET['repository']}/labels?per_page=100&page={page_number}")
            require(isinstance(page, list), "Incomplete repository labels")
            labels.extend(label["name"] for label in page)
            if len(page) < 100:
                break
            page_number += 1
        return {"issues": issues, "items": items, "fields": project["fields"]["nodes"], "labels": labels}

    def inspect_issue(self, number):
        owner, name = TARGET["repository"].split("/")
        repository = self.gql(ONE_QUERY, owner=owner, name=name, number=number).get("repository") or {}
        require(repository.get("nameWithOwner") == TARGET["repository"], "Pre-write repository identity changed")
        check_visibility(repository.get("isPrivate"), self.visibility, "Pre-write repository check")
        return normalize_issue(repository.get("issue"))

    def mutate(self, action):
        name = action["action"]
        path = f"repos/{TARGET['repository']}"
        if name == "create_label":
            return self.request("POST", path + "/labels", {"name": action["label"], "color": "537895",
                                 "description": "Source-derived AIA backlog classification"}, True)
        if name == "create_field":
            return self.gql(CREATE_FIELD, project=TARGET["id"])["createProjectV2Field"]["projectV2Field"]
        if name == "create_issue":
            repository = self.request("GET", path)
            require(repository.get("full_name") == TARGET["repository"], "Repository changed identity before issue creation")
            check_visibility(repository.get("private"), self.visibility, "Pre-create repository check")
            return self.request("POST", path + "/issues", {"title": action["title"], "body": action["body"], "labels": action["labels"]}, True)
        if name == "update_issue":
            payload = {key: action[key] for key in ("body", "title") if key in action}
            require(payload, "Empty issue update")
            return self.request("PATCH", path + f"/issues/{action['number']}", payload, True)
        if name == "add_labels":
            return self.request("POST", path + f"/issues/{action['number']}/labels", {"labels": action["labels"]}, True)
        if name == "set_parent":
            return self.request("POST", path + f"/issues/{action['parent']}/sub_issues", {"sub_issue_id": action["database_id"]}, True)
        if name == "add_dependency":
            return self.request("POST", path + f"/issues/{action['number']}/dependencies/blocked_by",
                                {"issue_id": action["dependency_database_id"]}, True)
        if name == "add_item":
            return self.gql(ADD_ITEM, project=TARGET["id"], content=action["node_id"])["addProjectV2ItemById"]["item"]
        if name == "set_hours":
            return self.gql(SET_HOURS, project=TARGET["id"], item=action["item_id"], field=action["field_id"],
                            hours=float(action["hours"]))["updateProjectV2ItemFieldValue"]["projectV2Item"]
        raise BacklogError(f"Mutation not allowlisted: {name}")


def identity(issue):
    return {"number": issue["number"], "node_id": issue["id"], "database_id": issue["databaseId"]}


def resolve(catalog, state, snapshot):
    numbers, markers, identities = {}, {}, {}
    for issue in snapshot["issues"]:
        require(issue["number"] not in numbers, "Duplicate issue number in API snapshot")
        numbers[issue["number"]] = issue
        if "aia-backlog:" in issue["body"]:
            parts = block_parts(issue["body"])
            require(parts is not None and parts["key"] not in markers, "Duplicate backlog key on remote issues")
            markers[parts["key"]] = issue
    for item in catalog["items"]:
        key = item["key"]
        disposition = item["disposition"]
        number = item.get("existing_issue_number")
        issue = numbers.get(number) if number else markers.get(key)
        if number:
            require(issue is not None, f"{key}: existing issue #{number} is inaccessible")
            if key in markers:
                require(markers[key]["number"] == number, f"{key}: marker points at a different issue")
        recorded = state["issues"].get(key)
        if recorded:
            require(issue is not None, f"{key}: recorded issue lost its marker or was deleted/transferred")
            require(all(recorded.get(name) == value for name, value in identity(issue).items()), f"{key}: remote identity changed")
        if issue:
            if disposition == "create":
                require(issue["number"] not in BASELINE_NUMBERS | HISTORICAL_NUMBERS, f"{key}: generated issue collides with protected history")
            identities[key] = dict(identity(issue), issue=issue)
    return numbers, identities


def parent_number(item, identities):
    parent = item.get("parent")
    if not parent:
        return None
    return parent.get("issue_number") or identities.get(parent.get("key"), {}).get("number")


def validate_live_dependencies(catalog, identities, issues):
    """Reject a cycle formed by planned edges plus existing local/manual edges."""
    graph = {}
    for issue in issues:
        graph[f"N:{issue['number']}"] = {f"N:{dependency['number']}" for dependency in issue.get("blockedBy", [])
                                        if dependency.get("repository", {}).get("nameWithOwner") == TARGET["repository"]}
    def node(key):
        number = identities.get(key, {}).get("number")
        return f"N:{number}" if number else f"K:{key}"
    for item in catalog["items"]:
        graph.setdefault(node(item["key"]), set()).update(node(key) for key in item.get("dependencies", []))
    visited, active = set(), set()
    def visit(key):
        require(key not in active, f"Planned dependencies conflict with the live dependency graph at {key}")
        if key in visited:
            return
        active.add(key)
        for target in graph.get(key, set()):
            visit(target)
        active.remove(key)
        visited.add(key)
    for key in graph:
        visit(key)


def plan(catalog, state, snapshot):
    numbers, identities = resolve(catalog, state, snapshot)
    validate_live_dependencies(catalog, identities, snapshot["issues"])
    actions, warnings, errors = [], [], []
    field_matches = [field for field in snapshot["fields"] if field.get("name") == FIELD_NAME]
    require(len(field_matches) <= 1, "Duplicate Engineering hours fields")
    field = field_matches[0] if field_matches else None
    require(field is None or field.get("dataType") == "NUMBER", "Engineering hours field is not numeric")
    if field is None:
        actions.append({"action": "create_field"})
    wanted_labels = sorted({label for item in catalog["items"] for label in item.get("labels", [])})
    for label in wanted_labels:
        if label not in snapshot["labels"]:
            actions.append({"action": "create_label", "label": label})
    project_items = {}
    for project_item in snapshot["items"]:
        content = project_item.get("content") or {}
        if content.get("repository", {}).get("nameWithOwner") == TARGET["repository"]:
            number = content.get("number")
            require(number not in project_items, f"Duplicate Project membership for #{number}")
            project_items[number] = project_item
    for item in catalog["items"]:
        key, disposition = item["key"], item["disposition"]
        found = identities.get(key)
        if not found:
            actions.append({"action": "create_issue", "key": key, "title": item["title"]})
            continue
        issue, number = found["issue"], found["number"]
        parts = block_parts(issue["body"])
        if parts:
            require(parts["key"] == key, f"{key}: unexpected managed block")
            prior_hash = state["issues"].get(key, {}).get("managed_sha256")
            desired_hash = sha(render_content(item, identities))
            require(prior_hash is None or parts["hash"] in {prior_hash, desired_hash},
                    f"{key}: managed checksum differs from both the checkpoint and reviewed source")
        else:
            require(disposition == "existing" and key not in state["issues"], f"{key}: managed block was removed")
        desired_body = merged_body(issue["body"], item, identities, allow_append=disposition == "existing")
        changes = {"body": desired_body} if desired_body != issue["body"] else {}
        if disposition == "create" and issue["title"] != item["title"]:
            prior = state["issues"].get(key, {}).get("title")
            require(prior == issue["title"], f"{key}: title changed outside its source; owner review required")
            changes["title"] = item["title"]
        if changes:
            actions.append(dict(action="update_issue", key=key, number=number, **changes))
        missing_labels = sorted(set(item.get("labels", [])) - set(issue["labels"]))
        if missing_labels:
            actions.append({"action": "add_labels", "key": key, "number": number, "labels": missing_labels})
        previous_labels = set(state["issues"].get(key, {}).get("owned_labels", []))
        obsolete = (previous_labels - set(item.get("labels", []))) & set(issue["labels"])
        if obsolete:
            errors.append(f"{key}: formerly managed labels need explicit review/removal: {sorted(obsolete)}")
        expected_parent = parent_number(item, identities)
        actual_parent = issue.get("parent")
        if item.get("parent"):
            if actual_parent:
                require(actual_parent.get("number") == expected_parent and actual_parent.get("repository", {}).get("nameWithOwner") == TARGET["repository"],
                        f"{key}: existing parent differs; parent replacement is not automatic")
            elif expected_parent:
                require(expected_parent in numbers, f"{key}: target parent is inaccessible")
                actions.append({"action": "set_parent", "key": key, "number": number,
                                "parent": expected_parent, "database_id": found["database_id"]})
        actual_dependencies = {dependency["id"] for dependency in issue.get("blockedBy", [])}
        for dependency_key in item.get("dependencies", []):
            dependency = identities.get(dependency_key)
            if dependency and dependency["node_id"] not in actual_dependencies:
                actions.append({"action": "add_dependency", "key": key, "number": number,
                                "dependency_key": dependency_key, "dependency_number": dependency["number"],
                                "dependency_node_id": dependency["node_id"], "dependency_database_id": dependency["database_id"]})
        obsolete_dependencies = set(state["issues"].get(key, {}).get("owned_dependencies", [])) - set(item.get("dependencies", []))
        if any(identities.get(dependency, {}).get("node_id") in actual_dependencies for dependency in obsolete_dependencies):
            errors.append(f"{key}: formerly managed native dependencies need explicit review/removal")
        project_item = project_items.get(number)
        if not project_item:
            actions.append({"action": "add_item", "key": key, "number": number, "node_id": found["node_id"]})
        else:
            require(project_item.get("isArchived") is False, f"{key}: item was archived; do not silently unarchive/re-add")
            require(project_item.get("content", {}).get("id") == found["node_id"], f"{key}: Project content identity mismatch")
            hours = item.get("engineering_hours")
            actual_hours = (project_item.get("hours") or {}).get("number")
            if hours is not None and actual_hours != hours:
                actions.append({"action": "set_hours", "key": key, "number": number,
                                "item_id": project_item["id"], "field_id": field["id"] if field else None, "hours": hours})
            if disposition == "create" and (project_item.get("start") or project_item.get("end")):
                warnings.append(f"{key}: manual dates exist; this tool preserves them and does not establish scheduling approval")
    for key in sorted(set(state["issues"]) - {item["key"] for item in catalog["items"]}):
        warnings.append(f"{key}: retained historical identity no longer appears in the catalog; no deletion performed")
    return {"actions": actions, "warnings": warnings, "errors": errors, "identities": identities}


def record_state(state, item, issue):
    parts = block_parts(issue["body"])
    record = dict(identity(issue), title=issue["title"], disposition=item["disposition"],
                  owned_labels=item.get("labels", []), owned_dependencies=item.get("dependencies", []),
                  managed_sha256=parts["hash"] if parts else None)
    state["issues"][item["key"]] = record


def apply_catalog(catalog, state, api, save, report):
    by_key = {item["key"]: item for item in catalog["items"]}
    # First create identities; then resolve dependency links, hierarchy and fields.
    # A fresh complete preflight precedes each pass. Single-issue edits get an
    # immediate reread, preserving any concurrent human text outside our block.
    for pass_number in range(4):
        snapshot = api.snapshot()
        pending = plan(catalog, state, snapshot)
        require(not pending["errors"], "; ".join(pending["errors"]))
        identities = pending["identities"]
        if not pending["actions"]:
            for item in catalog["items"]:
                if item["key"] in identities:
                    record_state(state, item, identities[item["key"]]["issue"])
            save(state)
            return
        actions = pending["actions"]
        # Create addendum parents before ordinary work packages.
        actions.sort(key=lambda action: (0 if action["action"] in {"create_field", "create_label"} else
                                         1 if action["action"] == "create_issue" and by_key[action["key"]]["kind"] == "addendum" else
                                         2 if action["action"] == "create_issue" else 3))
        for action in actions:
            item = by_key.get(action.get("key"))
            current = None
            if action["action"] == "create_issue":
                action = dict(action, body=managed_block(item, identities) + CHECKLIST, labels=item.get("labels", []))
            elif action["action"] in {"update_issue", "add_labels", "set_parent", "add_dependency"}:
                current = api.inspect_issue(action["number"])
                require(identity(current) == {name: identities[item["key"]][name] for name in ("number", "node_id", "database_id")},
                        "Issue changed identity immediately before write")
                if action["action"] == "update_issue":
                    # Never replace the whole issue from an old snapshot.
                    current_parts = block_parts(current["body"])
                    previous_parts = block_parts(identities[item["key"]]["issue"]["body"])
                    require((current_parts or {}).get("hash") == (previous_parts or {}).get("hash"),
                            f"{item['key']}: managed content changed after preflight")
                    if "title" in action:
                        require(current["title"] == identities[item["key"]]["issue"]["title"], "Title changed after preflight")
                    action = dict(action, body=merged_body(current["body"], item, identities, item["disposition"] == "existing"))
                elif action["action"] == "set_parent":
                    require(current.get("parent") is None, "Parent changed before write; rerun audit")
                elif action["action"] == "add_dependency":
                    if any(blocker["id"] == action["dependency_node_id"] for blocker in current.get("blockedBy", [])):
                        continue
                    dependency = api.inspect_issue(action["dependency_number"])
                    require(dependency["id"] == action["dependency_node_id"] and dependency["databaseId"] == action["dependency_database_id"],
                            "Dependency changed identity before write")
            if action["action"] == "set_hours" and action["field_id"] is None:
                continue  # The next pass sees the newly created field identity.
            result = api.mutate(action)
            report["performed_actions"].append({key: value for key, value in action.items() if key not in {"body", "title"}})
            if item and action["action"] in {"create_issue", "update_issue"}:
                # REST responses are converted using a fresh GraphQL read; this
                # verifies acknowledged writes and their immutable identities.
                number = result.get("number")
                require(type(number) is int, "Issue write response omitted its number; reconcile before retry")
                fresh = api.inspect_issue(number)
                parts = block_parts(fresh["body"])
                require(parts and parts["key"] == item["key"], "Written issue key did not survive readback")
                identities[item["key"]] = dict(identity(fresh), issue=fresh)
                record_state(state, item, fresh)
                save(state)
            elif item and current:
                fresh = api.inspect_issue(action["number"])
                identities[item["key"]] = dict(identity(fresh), issue=fresh)
                record_state(state, item, fresh)
                save(state)
    raise BacklogError("Population did not converge after four passes; inspect the remaining drift")


def monitor(catalog, state, api, apply=False, save=lambda state: None):
    report = {"schema_version": 1, "target": dict(TARGET), "mode": "apply" if apply else "read-only",
              "errors": [], "warnings": [], "planned_actions": [], "performed_actions": [], "verification": "not_requested"}
    try:
        validate_catalog(catalog)
        pending = plan(catalog, state, api.snapshot())
        report.update(errors=pending["errors"], warnings=pending["warnings"], planned_actions=pending["actions"])
        if apply and not report["errors"]:
            try:
                apply_catalog(catalog, state, api, save, report)
            except (BacklogError, OSError, ValueError) as exc:
                report["errors"].append("Apply stopped; rerun read-only to reconcile before resuming. " + str(exc))
            try:
                final = plan(catalog, state, api.snapshot())
                report["planned_actions"], report["warnings"] = final["actions"], final["warnings"]
                report["errors"].extend(final["errors"])
                report["verification"] = "passed" if not report["errors"] and not final["actions"] else "failed"
            except (BacklogError, OSError, ValueError) as exc:
                report["errors"].append("Fresh remote verification failed after apply stopped: " + str(exc))
                report["verification"] = "unavailable"
    except (BacklogError, OSError, ValueError) as exc:
        report["errors"].append(str(exc))
    report["exit_code"] = 2 if report["errors"] else 1 if report["planned_actions"] else 0
    report["result"] = {0: "clean", 1: "drift", 2: "error"}[report["exit_code"]]
    report["summary"] = {"catalog_items": len(catalog.get("items", [])),
                         "planned_actions": len(report["planned_actions"]), "performed_actions": len(report["performed_actions"])}
    # Do not put large body content into operational reports; keys and action
    # types identify drift, while the catalog remains the reviewable payload.
    report["planned_actions"] = [{key: value for key, value in action.items() if key not in {"body", "title"}}
                                 for action in report["planned_actions"]]
    return report


def markdown(report):
    lines = ["# Backlog tracking report", "", f"Result: **{report['result']}**; mode: {report['mode']}.", "",
             "Status, dates, issue state, human checklists, assignees and milestones remain unowned.", "",
             "| Measure | Count |", "| --- | ---: |"]
    lines += [f"| {key.replace('_', ' ')} | {value} |" for key, value in report["summary"].items()]
    for heading in ("errors", "warnings", "planned_actions", "performed_actions"):
        lines += ["", "## " + heading.replace("_", " ").title(), ""]
        lines += ["- " + (item if isinstance(item, str) else json.dumps(item, sort_keys=True)) for item in report[heading]] or ["None."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=ROOT / "docs/generated/backlog.json")
    parser.add_argument("--parent-catalog", type=Path, default=ROOT / "docs/generated/parent-issues.json")
    parser.add_argument("--state", type=Path, default=ROOT / "backlog-state.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/backlog-monitor")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--write-delay", type=float, default=1.1)
    args = parser.parse_args(argv)
    try:
        with ApplyLock(ROOT / "reports/backlog-apply.lock") if args.apply else nullcontext():
            catalog = load_catalog(args.catalog, args.parent_catalog)
            state = load_state(args.state)
            report = monitor(catalog, state, GitHub(args.write_delay), args.apply, lambda value: save_state(args.state, value))
    except (BacklogError, OSError, ValueError) as exc:
        report = {"schema_version": 1, "target": dict(TARGET), "mode": "apply" if args.apply else "read-only",
                  "result": "error", "exit_code": 2, "summary": {}, "errors": [str(exc)], "warnings": [],
                  "planned_actions": [], "performed_actions": [], "verification": "not_requested"}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    (args.output_dir / "summary.md").write_text(markdown(report), encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("result", "exit_code", "summary", "errors")}, indent=2))
    return report["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
