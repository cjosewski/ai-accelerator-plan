"""Offline reconciliation tests for source-owned backlog population."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import backlog_tracker as tracker

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_fixture  # noqa: E402

tracker_fixture.install()


def item(key="SDD-05:MS-1", **overrides):
    result = dict(key=key, kind="milestone", disposition="create", title=f"{key} · Implement contract",
                  body="## Scope\nImplement the specified contract.\n\n## Acceptance\nThe recorded fixture checks pass.\n",
                  parent={"issue_number": 6}, dependencies=[], engineering_hours=2.5,
                  tier="Core", workstream="Shared platform", labels=["aia:milestone", "aia:core"])
    result.update(overrides)
    return result


def catalog(*items):
    return dict(schema_version=1, target=dict(tracker.TARGET), sources=[], items=list(items or [item()]))


def issue(number, title="Existing user title", body="Owner's original text\n- [x] Finished exercise\n", **overrides):
    result = dict(id=f"I_{number}", databaseId=10000 + number, number=number, title=title, body=body,
                  state="OPEN", updatedAt="2026-11-07T12:00:00Z", url=f"https://github.com/example-owner/example-repo/issues/{number}",
                  labels=["manual-priority"], parent=None, blockedBy=[])
    result.update(overrides)
    return result


class FakeGitHub:
    def __init__(self):
        self.issues = {1: issue(1), 2: issue(2, state="CLOSED"), 6: issue(6)}
        self.items, self.fields, self.labels = [], [], []
        self.mutations, self.snapshots = [], 0
        self.next_number, self.before_inspect = 49, None
        self.fail_after = None
        self.protected = {"Status": "In Progress", "Start": "2026-11-02", "End": "2026-11-05",
                          "Assignees": ["example-owner"], "Milestone": "Phase 1"}

    def snapshot(self):
        self.snapshots += 1
        return deepcopy(dict(issues=list(self.issues.values()), items=self.items, fields=self.fields, labels=self.labels))

    def inspect_issue(self, number):
        if self.before_inspect:
            callback, self.before_inspect = self.before_inspect, None
            callback(self.issues[number])
        return deepcopy(self.issues[number])

    def mutate(self, action):
        self.mutations.append(deepcopy(action))
        name = action["action"]
        if name == "create_field":
            result = {"id": "F_hours", "name": tracker.FIELD_NAME, "dataType": "NUMBER"}
            self.fields.append(deepcopy(result))
        elif name == "create_label":
            self.labels.append(action["label"])
            result = {"name": action["label"]}
        elif name == "create_issue":
            number = self.next_number
            self.next_number += 1
            result = issue(number, action["title"], action["body"], labels=action["labels"])
            self.issues[number] = deepcopy(result)
        elif name == "update_issue":
            result = self.issues[action["number"]]
            for key in ("body", "title"):
                if key in action:
                    result[key] = action[key]
        elif name == "add_labels":
            result = self.issues[action["number"]]
            result["labels"] = sorted(set(result["labels"]) | set(action["labels"]))
        elif name == "set_parent":
            result = self.issues[action["number"]]
            result["parent"] = {"id": f"I_{action['parent']}", "number": action["parent"],
                                "repository": {"nameWithOwner": tracker.TARGET["repository"]}}
        elif name == "add_dependency":
            result = self.issues[action["number"]]
            result["blockedBy"].append({"id": action["dependency_node_id"], "databaseId": action["dependency_database_id"],
                                       "number": action["dependency_number"], "repository": {"nameWithOwner": tracker.TARGET["repository"]}})
        elif name == "add_item":
            result = {"id": f"ITEM_{action['number']}", "isArchived": False,
                      "content": {"id": action["node_id"], "number": action["number"],
                                  "repository": {"nameWithOwner": tracker.TARGET["repository"]}},
                      "hours": None, "start": None, "end": None}
            self.items.append(result)
        elif name == "set_hours":
            result = next(value for value in self.items if value["id"] == action["item_id"])
            result["hours"] = {"number": action["hours"]}
        else:
            raise AssertionError(f"Unexpected mutation: {action}")
        if self.fail_after == name:
            self.fail_after = None
            raise tracker.BacklogError("Simulated lost response after write")
        return deepcopy(result)


class BacklogTrackerTests(unittest.TestCase):
    def setUp(self):
        self.api, self.state, self.saved = FakeGitHub(), tracker.empty_state(), []

    def run_tracker(self, payload=None, apply=False):
        return tracker.monitor(payload or catalog(), self.state, self.api, apply,
                               lambda state: self.saved.append(deepcopy(state)))

    def test_read_only_never_mutates_or_saves_state(self):
        before = deepcopy(self.state)
        report = self.run_tracker()
        self.assertEqual(report["result"], "drift")
        self.assertTrue(report["planned_actions"])
        self.assertEqual(self.api.mutations, [])
        self.assertEqual(self.state, before)
        self.assertEqual(self.saved, [])

    def test_create_apply_converges_and_second_apply_has_zero_writes(self):
        protected = deepcopy(self.api.protected)
        result = self.run_tracker(apply=True)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["verification"], "passed")
        self.assertEqual(self.api.issues[49]["parent"]["number"], 6)
        self.assertEqual(self.api.items[0]["hours"], {"number": 2.5})
        self.assertEqual(self.api.protected, protected)
        count = len(self.api.mutations)
        again = self.run_tracker(apply=True)
        self.assertEqual(again["result"], "clean")
        self.assertEqual(len(self.api.mutations), count)
        self.assertNotIn("body", json.dumps(again["planned_actions"]))

    def test_existing_parent_preserves_title_checked_items_and_labels(self):
        original = deepcopy(self.api.issues[1])
        baseline = item("P1-01", kind="baseline", disposition="existing", existing_issue_number=1,
                        engineering_hours=None, parent=None, title="Different generated reference title")
        result = self.run_tracker(catalog(baseline), True)
        self.assertEqual(result["errors"], [])
        current = self.api.issues[1]
        self.assertEqual(current["title"], original["title"])
        self.assertTrue(current["body"].startswith(original["body"].rstrip()))
        self.assertIn("- [x] Finished exercise", current["body"])
        self.assertIn("manual-priority", current["labels"])
        self.assertEqual(current["state"], original["state"])
        self.assertEqual(self.api.items[0]["hours"], None)

    def test_changed_source_updates_only_owned_block(self):
        self.assertEqual(self.run_tracker(apply=True)["result"], "clean")
        self.api.issues[49]["body"] += "\nEvidence: passed with reference run abc.\n- [x] Human accepted\n"
        revised = item(body="## Scope\nUpdated reviewed source.\n")
        result = self.run_tracker(catalog(revised), True)
        self.assertEqual(result["errors"], [])
        self.assertIn("Updated reviewed source", self.api.issues[49]["body"])
        self.assertIn("- [x] Human accepted", self.api.issues[49]["body"])
        self.assertIn("reference run abc", self.api.issues[49]["body"])

    def test_managed_body_manual_edit_fails_closed(self):
        self.run_tracker(apply=True)
        self.api.issues[49]["body"] = self.api.issues[49]["body"].replace("specified contract", "changed by human")
        count = len(self.api.mutations)
        report = self.run_tracker(apply=True)
        self.assertEqual(report["result"], "error")
        self.assertIn("edited outside", " ".join(report["errors"]))
        self.assertEqual(len(self.api.mutations), count)

    def test_recomputed_foreign_checksum_still_fails_checkpoint(self):
        self.run_tracker(apply=True)
        foreign = item(body="Another writer's competing contract\n")
        self.api.issues[49]["body"] = tracker.managed_block(foreign, {}) + tracker.CHECKLIST
        count = len(self.api.mutations)
        report = self.run_tracker(apply=True)
        self.assertEqual(report["result"], "error")
        self.assertIn("checkpoint", " ".join(report["errors"]))
        self.assertEqual(len(self.api.mutations), count)

    def test_duplicate_marker_on_closed_issue_blocks_all_writes(self):
        self.run_tracker(apply=True)
        self.api.issues[80] = issue(80, body=self.api.issues[49]["body"], state="CLOSED")
        count = len(self.api.mutations)
        report = self.run_tracker(apply=True)
        self.assertEqual(report["result"], "error")
        self.assertIn("Duplicate backlog", " ".join(report["errors"]))
        self.assertEqual(len(self.api.mutations), count)

    def test_lost_create_response_recovers_marker_without_duplicate(self):
        self.api.fail_after = "create_issue"
        first = self.run_tracker(apply=True)
        self.assertEqual(first["result"], "error")
        self.assertIn(49, self.api.issues)
        readback = self.run_tracker()
        self.assertFalse(any(action["action"] == "create_issue" for action in readback["planned_actions"]))
        second = self.run_tracker(apply=True)
        self.assertEqual(second["result"], "clean", second["errors"])
        self.assertEqual(sum(action["action"] == "create_issue" for action in self.api.mutations), 1)

    def test_lost_membership_response_recovers_without_readding(self):
        self.api.fail_after = "add_item"
        self.assertEqual(self.run_tracker(apply=True)["result"], "error")
        self.assertEqual(self.run_tracker(apply=True)["result"], "clean")
        self.assertEqual(sum(action["action"] == "add_item" for action in self.api.mutations), 1)

    def test_recorded_issue_missing_marker_does_not_create_replacement(self):
        self.run_tracker(apply=True)
        self.api.issues[49]["body"] = "A human removed the managed block."
        count = len(self.api.mutations)
        result = self.run_tracker(apply=True)
        self.assertEqual(result["result"], "error")
        self.assertEqual(len(self.api.mutations), count)

    def test_parent_replacement_is_never_automatic(self):
        self.run_tracker(apply=True)
        self.api.issues[49]["parent"]["number"] = 1
        count = len(self.api.mutations)
        result = self.run_tracker(apply=True)
        self.assertEqual(result["result"], "error")
        self.assertIn("parent differs", " ".join(result["errors"]))
        self.assertEqual(len(self.api.mutations), count)

    def test_archived_membership_is_not_unarchived_or_recreated(self):
        self.run_tracker(apply=True)
        self.api.items[0]["isArchived"] = True
        count = len(self.api.mutations)
        result = self.run_tracker(apply=True)
        self.assertEqual(result["result"], "error")
        self.assertEqual(len(self.api.mutations), count)

    def test_accepted_reference_disposition_is_retired(self):
        # D-PLAN.55: the accepted Herd interface references left with the Herd components.
        accepted = item("SDD-07:MS-1", disposition="accepted_reference", accepted_issue_number=2)
        with self.assertRaises(tracker.BacklogError):
            tracker.validate_catalog(catalog(accepted))
        result = self.run_tracker(catalog(accepted), True)
        self.assertEqual(result["result"], "error")
        self.assertEqual(self.api.mutations, [])
        self.assertEqual(self.api.issues[2]["state"], "CLOSED")

    def test_removed_and_historical_issues_cannot_be_baseline_parents(self):
        for number in (2, 7, 14, 15, 19, 33, 32, 45):
            with self.subTest(number=number), self.assertRaises(tracker.BacklogError):
                tracker.validate_catalog(catalog(item(parent={"issue_number": number})))
        self.assertEqual(len(tracker.BASELINE_NUMBERS), 43)
        self.assertTrue({37, 280, 281, 282} <= tracker.BASELINE_NUMBERS)

    def test_addendum_parent_created_first_dependencies_link_after_identity(self):
        parent = item("ADDENDUM-01", kind="addendum", parent=None, engineering_hours=None)
        child = item("ADDENDUM-01:AEC-A00", parent={"key": "ADDENDUM-01"})
        dependent = item("ADDENDUM-01:AEC-A01", parent={"key": "ADDENDUM-01"}, dependencies=[child["key"]])
        result = self.run_tracker(catalog(dependent, child, parent), True)
        self.assertEqual(result["result"], "clean", result["errors"])
        parent_number = self.state["issues"][parent["key"]]["number"]
        self.assertEqual(parent_number, 49)
        child_number = self.state["issues"][child["key"]]["number"]
        dependent_number = self.state["issues"][dependent["key"]]["number"]
        self.assertIn(f"/issues/{child_number}", self.api.issues[dependent_number]["body"])
        self.assertEqual(self.api.issues[dependent_number]["parent"]["number"], parent_number)
        self.assertEqual(self.api.issues[dependent_number]["blockedBy"][0]["number"], child_number)

    def test_native_dependencies_preserve_manual_edges(self):
        first, second = item(), item("SDD-05:MS-2")
        self.assertEqual(self.run_tracker(catalog(first, second), True)["result"], "clean")
        second_number = self.state["issues"][second["key"]]["number"]
        self.api.issues[second_number]["blockedBy"].append({"id": "I_1", "databaseId": 10001, "number": 1,
                                                         "repository": {"nameWithOwner": tracker.TARGET["repository"]}})
        second["dependencies"] = [first["key"]]
        result = self.run_tracker(catalog(first, second), True)
        self.assertEqual(result["result"], "clean", result["errors"])
        self.assertEqual({entry["number"] for entry in self.api.issues[second_number]["blockedBy"]}, {1, 49})

    def test_native_dependency_cycle_with_manual_edge_blocks_writes(self):
        first, second = item(), item("SDD-05:MS-2")
        self.assertEqual(self.run_tracker(catalog(first, second), True)["result"], "clean")
        self.api.issues[49]["blockedBy"].append({"id": "I_50", "databaseId": 10050, "number": 50,
                                             "repository": {"nameWithOwner": tracker.TARGET["repository"]}})
        second["dependencies"] = [first["key"]]
        count = len(self.api.mutations)
        result = self.run_tracker(catalog(first, second), True)
        self.assertEqual(result["result"], "error")
        self.assertIn("live dependency graph", " ".join(result["errors"]))
        self.assertEqual(len(self.api.mutations), count)

    def test_lost_dependency_response_is_reconciled_without_duplicate(self):
        first, second = item(), item("SDD-05:MS-2", dependencies=["SDD-05:MS-1"])
        self.api.fail_after = "add_dependency"
        self.assertEqual(self.run_tracker(catalog(first, second), True)["result"], "error")
        result = self.run_tracker(catalog(first, second), True)
        self.assertEqual(result["result"], "clean", result["errors"])
        self.assertEqual(sum(action["action"] == "add_dependency" for action in self.api.mutations), 1)

    def test_concurrent_human_text_is_retained_on_managed_update(self):
        self.run_tracker(apply=True)
        self.api.before_inspect = lambda current: current.update(body=current["body"] + "\nNew human evidence\n")
        result = self.run_tracker(catalog(item(body="Reviewed source revision\n")), True)
        self.assertEqual(result["result"], "clean", result["errors"])
        self.assertIn("New human evidence", self.api.issues[49]["body"])

    def test_concurrent_managed_change_stops_update(self):
        self.run_tracker(apply=True)
        self.api.before_inspect = lambda current: current.update(body=tracker.managed_block(item(body="Concurrent other source\n"), {}))
        result = self.run_tracker(catalog(item(body="Reviewed source revision\n")), True)
        self.assertEqual(result["result"], "error")
        self.assertIn("changed after preflight", " ".join(result["errors"]))

    def test_mutation_allowlist_rejects_status_dates_state_and_deletion(self):
        api = tracker.GitHub()
        for action in ("set_status", "set_date", "close_issue", "delete_item"):
            with self.subTest(action=action), self.assertRaises(tracker.BacklogError):
                api.mutate({"action": action})

    def test_catalog_rejects_foreign_target_cycles_and_mutable_checklists(self):
        foreign = catalog()
        foreign["target"]["repository"] = "another/repo"
        with self.assertRaises(tracker.BacklogError):
            tracker.validate_catalog(foreign)
        with self.assertRaises(tracker.BacklogError):
            tracker.validate_catalog(catalog(item(body="- [ ] Mutable checkbox")))
        with self.assertRaises(tracker.BacklogError):
            tracker.validate_catalog(catalog(item(dependencies=["SDD-05:MS-2"]), item("SDD-05:MS-2", dependencies=["SDD-05:MS-1"])))

    def test_environment_ids_are_explicitly_allowed(self):
        tracker.validate_catalog(catalog(item("ENV:GAP-00.5"), item("ENV:GAP-00.6", dependencies=["ENV:GAP-00.5"])))
        with self.assertRaises(tracker.BacklogError):
            tracker.validate_catalog(catalog(item("ENV:GAP-00.7")))

    def test_source_drift_fails_before_api(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.md"
            source.write_text("original\n", encoding="utf-8")
            payload = catalog()
            payload["sources"] = [{"path": "source.md", "sha256": hashlib.sha256(source.read_bytes()).hexdigest()}]
            path = root / "catalog.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            tracker.load_catalog(path, root=root)
            source.write_text("changed\n", encoding="utf-8")
            with self.assertRaisesRegex(tracker.BacklogError, "Source changed"):
                tracker.load_catalog(path, root=root)

    def test_obsolete_owned_label_requires_review_not_silent_removal(self):
        self.run_tracker(apply=True)
        revised = item(labels=["aia:milestone", "aia:full"])
        count = len(self.api.mutations)
        result = self.run_tracker(catalog(revised), True)
        self.assertEqual(result["result"], "error")
        self.assertEqual(len(self.api.mutations), count)
        self.assertIn("aia:core", self.api.issues[49]["labels"])

    def test_concurrent_local_apply_lock_refuses_then_releases(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "apply.lock"
            with tracker.ApplyLock(path):
                with self.assertRaisesRegex(tracker.BacklogError, "Another apply"):
                    with tracker.ApplyLock(path):
                        self.fail("Concurrent apply acquired the lock")
                self.assertTrue(path.exists())
            self.assertFalse(path.exists())
            with tracker.ApplyLock(path):
                self.assertTrue(path.exists())

    def test_stale_lock_is_not_automatically_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "apply.lock"
            path.write_text("old unknown process claim", encoding="utf-8")
            with self.assertRaises(tracker.BacklogError):
                with tracker.ApplyLock(path):
                    pass
            self.assertEqual(path.read_text(), "old unknown process claim")

    def test_checkpoint_rename_retries_transient_windows_lock_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            path.write_text('{"old": true}\n', encoding="utf-8")
            original_replace = Path.replace
            attempts = []
            def transient_replace(source, target):
                attempts.append((source, target))
                if len(attempts) < 3:
                    raise PermissionError("Simulated Windows reader lock")
                return original_replace(source, target)
            with patch.object(Path, "replace", transient_replace), patch.object(tracker.time, "sleep") as sleep:
                tracker.save_state(path, {"new": True})
            self.assertEqual(len(attempts), 3)
            self.assertEqual(sleep.call_count, 2)
            self.assertEqual(json.loads(path.read_text()), {"new": True})
            self.assertFalse(path.with_name("state.json.tmp").exists())
            self.assertEqual(self.api.mutations, [])

    def test_checkpoint_persistent_lock_retains_old_and_pending_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            original = b'{"old": true}\n'
            path.write_bytes(original)
            with patch.object(Path, "replace", side_effect=PermissionError("Persistent lock")) as replace, \
                 patch.object(tracker.time, "sleep") as sleep:
                with self.assertRaisesRegex(tracker.BacklogError, "after 10 attempts"):
                    tracker.save_state(path, {"new": True})
            self.assertEqual(replace.call_count, 10)
            self.assertEqual(sleep.call_count, 9)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(json.loads(path.with_name("state.json.tmp").read_text()), {"new": True})

    def test_local_checkpoint_oserror_runs_fresh_remote_verification(self):
        def failed_save(_):
            raise OSError("Local disk unavailable")
        result = tracker.monitor(catalog(), self.state, self.api, True, failed_save)
        self.assertEqual(result["result"], "error")
        self.assertEqual(result["verification"], "failed")
        self.assertIn("Local disk unavailable", " ".join(result["errors"]))
        self.assertEqual(sum(action["action"] == "create_issue" for action in self.api.mutations), 1)
        self.assertFalse(any(action["action"] == "create_issue" for action in result["planned_actions"]))
        self.assertGreaterEqual(self.api.snapshots, 3)

    def test_remote_verification_failure_after_local_failure_is_explicit(self):
        snapshot = self.api.snapshot
        def fail_after_local_error():
            if self.api.snapshots >= 2:
                raise tracker.BacklogError("Readback unavailable")
            return snapshot()
        self.api.snapshot = fail_after_local_error
        result = tracker.monitor(catalog(), self.state, self.api, True,
                                 lambda _: (_ for _ in ()).throw(OSError("Local disk unavailable")))
        self.assertEqual(result["result"], "error")
        self.assertEqual(result["verification"], "unavailable")
        self.assertIn("Readback unavailable", " ".join(result["errors"]))


def remote_issue(number=1):
    return {"id": f"I_{number}", "number": number, "databaseId": 10000 + number, "title": "Title", "body": "Body",
            "state": "OPEN", "labels": {"nodes": [], "pageInfo": {"hasNextPage": False}},
            "blockedBy": {"nodes": [], "pageInfo": {"hasNextPage": False}}}


def stubbed_github(configured, is_private):
    """The real client with its transport replaced, so the visibility checks themselves run."""
    api = tracker.GitHub(visibility=configured)
    # is_private=None models an API response that omits the visibility field.
    repository = {"nameWithOwner": tracker.TARGET["repository"], "issue": remote_issue(),
                  "issues": {"nodes": [], "pageInfo": {"hasNextPage": False}}}
    if is_private is not None:
        repository["isPrivate"] = is_private
    project = {"id": tracker.TARGET["id"], "number": tracker.TARGET["number"], "owner": {"login": tracker.TARGET["owner"]},
               "fields": {"nodes": [], "pageInfo": {"hasNextPage": False}}}
    graph = {"user": {"login": tracker.TARGET["owner"], "projectV2": project}, "repository": repository,
             "node": {"id": tracker.TARGET["id"], "items": {"nodes": [], "pageInfo": {"hasNextPage": False}}}}
    api.gql = lambda query, **variables: deepcopy(graph)

    def request(method, path, payload=None, mutation=False):
        if method == "GET" and path.endswith("/labels?per_page=100&page=1"):
            return []
        if method == "GET":
            payload = {"full_name": tracker.TARGET["repository"]}
            if is_private is not None:
                payload["private"] = is_private
            return payload
        return {"number": 99}
    api.request = request
    return api


class RepositoryVisibilityTests(unittest.TestCase):
    def test_missing_tracker_settings_fail_clearly(self):
        saved = dict(tracker.tracker_settings.SETTINGS)
        try:
            for store in (tracker.tracker_settings.SETTINGS, tracker.TARGET):
                store.clear()
            with self.assertRaisesRegex(tracker.BacklogError, "tracker-settings.json"):
                tracker.GitHub()
        finally:
            tracker.tracker_settings.install(saved)

    def test_repository_visibility_reads_config(self):
        config = tracker_fixture.FIXTURE
        self.assertIn(config["repository_visibility"], tracker.VISIBILITIES)
        self.assertEqual(config["repository_visibility"], tracker.expected_visibility())
        self.assertEqual(config["repository_visibility"], tracker.GitHub().visibility)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            for value in ("public", "private"):
                path.write_text(json.dumps({"repository_visibility": value}), encoding="utf-8")
                self.assertEqual(value, tracker.expected_visibility(path))
            for value in ({}, {"repository_visibility": "internal"}, {"repository_visibility": True}):
                path.write_text(json.dumps(value), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(tracker.BacklogError, "repository_visibility"):
                    tracker.expected_visibility(path)

    def test_repository_visibility_match_and_mismatch_in_both_directions(self):
        create = {"action": "create_issue", "title": "T", "body": "B", "labels": []}
        for configured, is_private in (("public", False), ("private", True)):
            with self.subTest(configured=configured, match=True):
                api = stubbed_github(configured, is_private)
                api.snapshot()
                api.inspect_issue(1)
                api.mutate(create)
        for configured, is_private in (("public", True), ("private", False)):
            api = stubbed_github(configured, is_private)
            for name, call in (("snapshot", api.snapshot), ("inspect_issue", lambda: api.inspect_issue(1)),
                               ("create_issue", lambda: api.mutate(create))):
                with self.subTest(configured=configured, call=name), \
                        self.assertRaisesRegex(tracker.BacklogError, "configured visibility is " + configured):
                    call()
        for configured in ("public", "private"):
            api = stubbed_github(configured, None)
            for name, call in (("snapshot", api.snapshot), ("inspect_issue", lambda: api.inspect_issue(1)),
                               ("create_issue", lambda: api.mutate(create))):
                with self.subTest(configured=configured, call=name, reported=None), \
                        self.assertRaisesRegex(tracker.BacklogError, "visibility was not reported"):
                    call()
        with self.assertRaises(tracker.BacklogError):
            tracker.GitHub(visibility="internal")


if __name__ == "__main__":
    unittest.main()
