"""Offline safety and reconciliation tests; no GitHub credentials/network used."""
from copy import deepcopy
from datetime import date, datetime, timezone
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import project_tracker as tracker

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_fixture  # noqa: E402

tracker_fixture.install()


def configuration():
    return dict(tracker.TARGET, date_fields={"start": "Start", "end": "End"},
                done_statuses=["Done"], retired_issue_numbers=[32],
                baseline=[{"id": f"P1-{index:02}", "issue_number": number,
                           "start": "2026-11-02", "end": "2026-11-06"}
                          for index, number in enumerate(sorted(tracker.AUTHORIZED_ISSUES), 1)],
                additional_scope=[{"id": "ADDENDUM-04", "title": "Unbooked XR",
                                   "hours": 168, "scheduled": False, "issue_number": None}])


class FakeGitHub:
    """Paginated mutable fixture at the GraphQL transport boundary."""
    def __init__(self, config):
        self.config = deepcopy(config)
        self.project = dict(id=config["id"], number=config["number"], url=config["url"], title="Plan",
                            owner={"__typename": "User", "login": config["owner"]})
        self.fields = [{"id": "F_start", "name": "Start", "dataType": "DATE"},
                       {"id": "F_end", "name": "End", "dataType": "DATE"},
                       {"id": "F_status", "name": "Status", "dataType": "SINGLE_SELECT"}]
        self.repositories = [{"nameWithOwner": "someone/example-repo"}, {"nameWithOwner": config["repository"]}]
        self.issues, self.items, self.calls, self.mutations = {}, [], [], []
        self.fail_operation = None
        self.repeat_cursor = False
        self.before_inspect = None
        self.after_write = None
        self.after_issues = None
        self.drop_updates = False
        self.lose_write_response = False
        for entry in config["baseline"]:
            number = entry["issue_number"]
            self.issues[number] = {"__typename": "Issue", "id": f"I_{number}", "number": number,
                                   "title": entry["id"] + ": deliverable", "state": "OPEN",
                                   "url": f"https://github.com/{config['repository']}/issues/{number}",
                                   "repository": {"nameWithOwner": config["repository"]}}
            self.items.append(self.make_item(number, entry["start"], entry["end"]))

    def date_value(self, key, value):
        if value is None:
            return None
        field = next(f for f in self.fields if f["id"] == "F_" + key)
        return {"__typename": "ProjectV2ItemFieldDateValue", "date": value, "field": deepcopy(field)}

    def make_item(self, number, start=None, end=None):
        return {"id": f"ITEM_{number}", "type": "ISSUE", "isArchived": False,
                "content": deepcopy(self.issues[number]), "start": self.date_value("start", start),
                "end": self.date_value("end", end),
                "status": {"__typename": "ProjectV2ItemFieldSingleSelectValue", "name": "Todo"}}

    def item(self, number):
        return next(item for item in self.items if item["id"] == f"ITEM_{number}")

    def __call__(self, query, **variables):
        operation = query.split("(", 1)[0].split()[-1]
        self.calls.append((operation, deepcopy(variables)))
        if operation == self.fail_operation:
            raise tracker.TrackerError("Simulated partial/auth/schema response")
        if operation == "TrackerProject":
            return {"user": {"login": self.config["owner"], "projectV2": deepcopy(self.project)}}
        connections = {"TrackerFields": ("fields", self.fields, 1),
                       "TrackerRepositories": ("repositories", self.repositories, 1),
                       "TrackerItems": ("items", self.items, 12)}
        if operation in connections:
            name, nodes, size = connections[operation]
            if name == "items":
                assert "archivedStates: [ARCHIVED, NOT_ARCHIVED]" in query
            offset = int(variables["after"] or 0)
            stop = offset + size
            more = stop < len(nodes)
            cursor = "1" if self.repeat_cursor else str(stop)
            return {"node": {"id": self.config["id"], name: {"nodes": deepcopy(nodes[offset:stop]),
                    "pageInfo": {"hasNextPage": more, "endCursor": cursor if more else None}}}}
        if operation == "TrackerIssues":
            assert variables["owner"] + "/" + variables["repo"] == tracker.TARGET["repository"]
            repository = {"nameWithOwner": self.config["repository"]}
            for key, number in variables.items():
                if key.startswith("n"):
                    repository["i" + key[1:]] = deepcopy(self.issues.get(number))
            if self.after_issues:
                self.after_issues()
                self.after_issues = None
            return {"repository": repository}
        if operation == "TrackerInspectItem":
            item = next(item for item in self.items if item["id"] == variables["id"])
            if self.before_inspect:
                self.before_inspect(item)
                self.before_inspect = None
            return {"node": dict(deepcopy(item), project={"id": self.config["id"]})}
        if operation == "TrackerAddItem":
            self.mutations.append((operation, deepcopy(variables)))
            number = next(n for n, issue in self.issues.items() if issue["id"] == variables["content"])
            item = self.make_item(number)
            self.items.append(item)
            return {"addProjectV2ItemById": {"item": deepcopy(item)}}
        if operation == "TrackerSetDate":
            self.mutations.append((operation, deepcopy(variables)))
            item = next(item for item in self.items if item["id"] == variables["item"])
            key = {"F_start": "start", "F_end": "end"}[variables["field"]]
            if not self.drop_updates:
                item[key] = self.date_value(key, variables["date"])
            if self.after_write:
                self.after_write(item)
                self.after_write = None
            if self.lose_write_response:
                raise tracker.TrackerError("Response lost after server accepted date")
            return {"updateProjectV2ItemFieldValue": {"projectV2Item": {"id": item["id"]}}}
        raise AssertionError(f"Unexpected operation {operation}")


class ProjectTrackerTests(unittest.TestCase):
    def setUp(self):
        self.config = configuration()
        self.api = FakeGitHub(self.config)

    def run_monitor(self, apply=False, as_of=date(2026, 11, 6)):
        return tracker.monitor(self.config, self.api, as_of, apply)

    def test_known_backlog_is_classified_without_expanding_write_scope(self):
        number = 49
        self.api.issues[number] = {"__typename": "Issue", "id": "I_49", "number": number,
                                   "title": "SDD-05:MS-1 · Work package", "state": "OPEN",
                                   "url": "https://github.com/example-owner/example-repo/issues/49",
                                   "repository": {"nameWithOwner": tracker.TARGET["repository"]}}
        self.api.items.append(self.api.make_item(number))
        state = {"schema_version": 1, "target": {key: tracker.TARGET[key] for key in ("repository", "owner", "number", "id")},
                 "issues": {"SDD-05:MS-1": {"disposition": "create", "number": number, "node_id": "I_49"}}}
        result = tracker.monitor(self.config, self.api, date(2026, 11, 6), apply=True, backlog_state=state)
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["summary"]["managed_backlog_count"], 1)
        self.assertEqual(result["ignored_items"], [])
        self.assertNotIn(number, tracker.AUTHORIZED_ISSUES)
        self.assertEqual(self.api.mutations, [])

    def test_backlog_identity_cannot_adopt_protected_issues(self):
        state = {"schema_version": 1, "target": {key: tracker.TARGET[key] for key in ("repository", "owner", "number", "id")},
                 "issues": {"SDD-05:MS-1": {"disposition": "create", "number": 1, "node_id": "I_1"}}}
        result = tracker.monitor(self.config, self.api, date(2026, 11, 6), apply=True, backlog_state=state)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])

    def test_backlog_classification_requires_matching_remote_node(self):
        self.api.issues[49] = {"__typename": "Issue", "id": "I_49", "number": 49,
                               "title": "Work package", "state": "OPEN", "url": "https://github.com/example-owner/example-repo/issues/49",
                               "repository": {"nameWithOwner": tracker.TARGET["repository"]}}
        self.api.items.append(self.api.make_item(49))
        state = {"schema_version": 1, "target": {key: tracker.TARGET[key] for key in ("repository", "owner", "number", "id")},
                 "issues": {"SDD-05:MS-1": {"disposition": "create", "number": 49, "node_id": "I_DIFFERENT"}}}
        result = tracker.monitor(self.config, self.api, date(2026, 11, 6), apply=True, backlog_state=state)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])

    def test_clean_reads_all_connection_pages_without_writes(self):
        result = self.run_monitor()
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(len(result["baseline"]), 43)
        self.assertEqual(self.api.mutations, [])
        for name in ("TrackerFields", "TrackerRepositories", "TrackerItems"):
            calls = [variables for operation, variables in self.api.calls if operation == name]
            self.assertGreater(len(calls), 1)
            self.assertIsNone(calls[0]["after"])
            self.assertTrue(all(v["after"] for v in calls[1:]))
        self.assertIn(tracker.TARGET["repository"], result["linked_repositories"])

    def test_adopted_manifest_has_correct_prerequisite_and_mini_project_identities(self):
        config = tracker.load_config(tracker.DEFAULT_CONFIG)
        mapping = {row["id"]: row["issue_number"] for row in config["baseline"]}
        self.assertEqual(mapping["P1-03"], 4)  # Mini Project 1, not issue #3.
        self.assertEqual(mapping["P2-02"], 10)  # Mini Project 3.
        self.assertEqual(mapping["P3-08"], 3)  # General prerequisite.
        self.assertEqual({mapping[key] for key in ("P3-03", "P3-06", "P4-12")}, {46, 47, 48})
        self.assertEqual(mapping["P2-07"], 37)  # Legacy blog issue reused (D-PLAN.56).
        self.assertEqual({mapping[key] for key in ("P3-09", "P3-10", "P3-11")}, {280, 281, 282})
        self.assertTrue({2, 7, 14, 15, 19, 32, 33, 45}.isdisjoint(mapping.values()))
        self.assertEqual(len(tracker.AUTHORIZED_ISSUES), 43)

    def test_historical_issues_and_pull_request_cannot_replace_new_work(self):
        for excluded in (2, 7, 14, 15, 19, 33, 45):
            with self.subTest(issue=excluded):
                config = deepcopy(self.config)
                next(row for row in config["baseline"] if row["issue_number"] == 46)["issue_number"] = excluded
                with self.assertRaises(tracker.TrackerError):
                    tracker.validate_config(config)

    def test_default_check_reports_drift_without_mutation(self):
        self.api.item(1)["end"] = None
        result = self.run_monitor()
        self.assertEqual(result["exit_code"], 1)
        self.assertEqual([a["field"] for a in result["planned_actions"]], ["End"])
        self.assertEqual(self.api.mutations, [])

    def test_apply_changes_only_drift_and_verifies_fresh_state(self):
        self.api.item(1)["end"] = None
        status_before = deepcopy(self.api.item(1)["status"])
        result = self.run_monitor(apply=True)
        self.assertEqual((result["exit_code"], result["verification"]), (0, "passed"))
        self.assertEqual(len(self.api.mutations), 1)
        self.assertEqual(self.api.mutations[0][1]["field"], "F_end")
        self.assertEqual(self.api.item(1)["status"], status_before)
        self.assertEqual(sum(name == "TrackerProject" for name, _ in self.api.calls), 2)

    def test_foreign_same_number_does_not_satisfy_membership_or_get_dates(self):
        foreign = self.api.item(1)
        foreign["id"] = "FOREIGN_1"
        foreign["content"]["repository"]["nameWithOwner"] = "someone/example-repo"
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual([name for name, _ in self.api.mutations],
                         ["TrackerAddItem", "TrackerSetDate", "TrackerSetDate"])
        self.assertTrue(all(v.get("item") != "FOREIGN_1" for _, v in self.api.mutations))
        self.assertEqual(result["ignored_items"][0]["reason"], "foreign_repository")

    def test_all_preflight_conflicts_prevent_even_earlier_valid_writes(self):
        cases = ("archived", "duplicate", "wrong_title", "missing_issue", "wrong_repository",
                 "field_type", "unknown_field", "duplicate_field", "field_identity", "inaccessible")
        for case in cases:
            with self.subTest(case=case):
                self.setUp()
                self.api.item(1)["end"] = None
                last = self.api.item(44)
                if case == "archived":
                    last["isArchived"] = True
                elif case == "duplicate":
                    self.api.items.append(dict(deepcopy(last), id="SECOND_44"))
                elif case == "wrong_title":
                    self.api.issues[44]["title"] = "P1-440: wrong prefix"
                elif case == "missing_issue":
                    del self.api.issues[44]
                elif case == "wrong_repository":
                    self.api.issues[44]["repository"]["nameWithOwner"] = "someone/example-repo"
                elif case == "field_type":
                    self.api.fields[1]["dataType"] = "TEXT"
                elif case == "unknown_field":
                    self.api.fields[1]["name"] = "Finish"
                elif case == "duplicate_field":
                    self.api.fields.append(dict(self.api.fields[1], id="END_2"))
                elif case == "field_identity":
                    last["end"]["field"]["id"] = "OTHER_FIELD"
                else:
                    last["content"] = None
                result = self.run_monitor(apply=True)
                self.assertEqual(result["exit_code"], 2, result)
                self.assertEqual(self.api.mutations, [])

    def test_remote_identity_mismatch_blocks_every_write(self):
        for key, value in (("id", "OTHER"), ("url", "https://github.com/users/example-owner/projects/2"),
                           ("number", 2), ("owner", {"__typename": "User", "login": "other"})):
            with self.subTest(key=key):
                self.setUp()
                self.api.project[key] = value
                self.assertEqual(self.run_monitor(apply=True)["exit_code"], 2)
                self.assertEqual(self.api.mutations, [])

    def test_ambiguous_membership_cannot_be_treated_as_missing(self):
        cases = ("redacted", "empty", "no_typename", "no_repository", "wrong_type", "missing_date_alias")
        for case in cases:
            with self.subTest(case=case):
                self.setUp()
                self.api.item(1)["end"] = None
                item = self.api.item(44)
                if case == "redacted":
                    item.update(type="REDACTED", content=None)
                elif case == "empty":
                    item["content"] = {}
                elif case == "no_typename":
                    del item["content"]["__typename"]
                elif case == "no_repository":
                    del item["content"]["repository"]
                elif case == "wrong_type":
                    item["type"] = "REDACTED"
                else:
                    del item["end"]
                result = self.run_monitor(apply=True)
                self.assertEqual(result["exit_code"], 2)
                self.assertEqual(self.api.mutations, [])

    def test_connection_failure_or_repeated_cursor_cannot_be_partial_success(self):
        for operation in ("TrackerFields", "TrackerRepositories", "TrackerItems", "TrackerIssues"):
            with self.subTest(operation=operation):
                self.setUp()
                self.api.fail_operation = operation
                self.assertEqual(self.run_monitor(apply=True)["exit_code"], 2)
                self.assertEqual(self.api.mutations, [])
        self.setUp()
        self.api.repeat_cursor = True
        self.assertEqual(self.run_monitor(apply=True)["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])

    def test_retired_drafts_untracked_and_unbooked_are_not_mutation_targets(self):
        retired = deepcopy(self.api.item(1))
        retired.update(id="RETIRED", isArchived=True)
        retired["content"].update(id="I_32", number=32, title="Mini Project 9")
        self.api.items.extend([retired, {"id": "DRAFT", "type": "DRAFT_ISSUE", "isArchived": False,
                                       "content": {"__typename": "DraftIssue", "title": "Draft"}}])
        untracked = deepcopy(retired)
        untracked.update(id="UNTRACKED", isArchived=False)
        untracked["content"].update(id="I_45", number=45)
        self.api.items.append(untracked)
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual({i["reason"] for i in result["ignored_items"]}, {"retired", "draft", "unmanaged_issue"})
        self.assertEqual(result["additional_scope"][0]["tracking"], "unlinked")
        self.assertIsNone(result["additional_scope"][0]["issue_number"])
        self.assertEqual(self.api.mutations, [])

    def test_invalid_config_never_reads_or_writes(self):
        changes = [lambda c: c.update(number=1), lambda c: c["baseline"][0].update(issue_number=32),
                   lambda c: c["baseline"].pop(), lambda c: c["baseline"][1].update(id="P1-01"),
                   lambda c: c["baseline"][0].update(start="2027-01-01"),
                   lambda c: c["additional_scope"][0].update(scheduled=True),
                   lambda c: c["additional_scope"][0].update(start="2027-01-01")]
        for change in changes:
            with self.subTest(change=change):
                self.setUp()
                change(self.config)
                self.assertEqual(self.run_monitor(apply=True)["exit_code"], 2)
                self.assertEqual(self.api.calls, [])

    def test_closed_vs_status_and_overdue_are_report_only(self):
        self.api.issues[1]["state"] = "CLOSED"
        self.api.item(1)["content"]["state"] = "CLOSED"
        self.api.item(4)["status"]["name"] = "Done"
        result = self.run_monitor(apply=True, as_of=date(2026, 11, 7))
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["summary"]["overdue"], len(tracker.AUTHORIZED_ISSUES) - 1)
        self.assertEqual(sum("disagrees" in w for w in result["warnings"]), 2)
        self.assertEqual(self.api.mutations, [])

    def test_learning_window_is_not_overdue_but_date_drift_is_still_tracked(self):
        self.config["baseline"][0]["date_semantics"] = "learning_window"
        self.api.item(1)["end"] = None
        result = self.run_monitor(as_of=date(2027, 2, 15))
        rows = {row["issue_number"]: row for row in result["baseline"]}
        self.assertFalse(rows[1]["overdue"])
        self.assertTrue(rows[4]["overdue"])
        self.assertEqual(rows[1]["date_semantics"], "learning_window")
        self.assertEqual([(a["issue_number"], a["field"]) for a in result["planned_actions"]], [(1, "End")])
        self.assertEqual(self.api.mutations, [])

    def test_invalid_or_misapplied_date_semantics_refuses_before_api_calls(self):
        for number, value in [(1, None), (1, "no_deadline"), (1, []), (4, "learning_window")]:
            with self.subTest(number=number, value=value):
                self.setUp()
                next(r for r in self.config["baseline"] if r["issue_number"] == number)["date_semantics"] = value
                self.assertEqual(self.run_monitor(apply=True)["exit_code"], 2)
                self.assertEqual(self.api.calls, [])
    def test_after_preflight_changes_stop_without_writes(self):
        self.api.item(1)["end"] = None
        self.api.before_inspect = lambda item: item.update(isArchived=True)
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])
        self.assertNotEqual(result["verification"], "not_requested")

    def test_failed_write_has_no_retry_and_gets_fresh_read(self):
        self.api.item(1)["end"] = None
        self.api.lose_write_response = True
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(len(self.api.mutations), 1)
        self.assertEqual(result["verification"], "passed")
        self.assertTrue(any("no automatic retry" in e for e in result["errors"]))

    def test_manual_edit_between_two_date_writes_is_preserved(self):
        self.api.item(1).update(start=None, end=None)
        self.api.after_write = lambda item: item.update(end=self.api.date_value("end", "2026-11-12"))
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(len(self.api.mutations), 1)
        self.assertEqual(self.api.item(1)["end"]["date"], "2026-11-12")
        self.assertTrue(any("End changed after preflight" in e for e in result["errors"]))

    def test_transferred_issue_after_preflight_is_not_mutated(self):
        self.api.item(1)["end"] = None
        self.api.before_inspect = lambda item: item["content"].update(repository={"nameWithOwner": "someone/example-repo"})
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])
        self.assertTrue(any("repository/number/title" in e for e in result["errors"]))

    def test_missing_issue_transferred_before_add_is_not_added(self):
        self.api.items.remove(self.api.item(1))
        self.api.after_issues = lambda: self.api.issues[1].update(repository={"nameWithOwner": "someone/example-repo"})
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])
        self.assertTrue(any("Pre-add preflight failed" in e for e in result["errors"]))

    def test_new_archived_membership_before_add_is_not_readded(self):
        self.api.items.remove(self.api.item(1))
        self.api.after_issues = lambda: self.api.items.append(dict(self.api.make_item(1), isArchived=True))
        result = self.run_monitor(apply=True)
        self.assertEqual(result["exit_code"], 2)
        self.assertEqual(self.api.mutations, [])
        self.assertTrue(any("archived" in e for e in result["errors"]))

    def test_acknowledged_but_ineffective_write_is_not_success(self):
        self.api.item(1)["end"] = None
        self.api.drop_updates = True
        result = self.run_monitor(apply=True)
        self.assertEqual((result["exit_code"], result["verification"]), (1, "failed"))
        self.assertEqual(len(result["planned_actions"]), 1)

    def test_cli_writes_both_error_reports(self):
        with tempfile.TemporaryDirectory() as directory, patch("sys.stdout", new_callable=io.StringIO), patch("sys.stderr", new_callable=io.StringIO):
            result = tracker.main(["--config", str(Path(directory) / "missing.json"), "--as-of", "2026-11-06", "--output-dir", directory])
            self.assertEqual(result, 2)
            self.assertEqual(json.loads((Path(directory) / "report.json").read_text())["exit_code"], 2)
            self.assertIn("Cannot read configuration", (Path(directory) / "summary.md").read_text(encoding="utf-8"))

    def test_legacy_wrong_project_errors_before_transport(self):
        with patch("sys.stdout", new_callable=io.StringIO), patch("sys.stderr", new_callable=io.StringIO), patch.object(tracker, "GhGraphQL") as transport:
            self.assertEqual(tracker.main(["1", "--as-of", "2026-11-06"], legacy=True), 2)
            transport.assert_not_called()


class TransportAndClockTests(unittest.TestCase):
    def test_json_stdin_and_partial_errors(self):
        result = subprocess.CompletedProcess([], 0, json.dumps({"data": {"ok": True}}), "")
        with patch.object(tracker.subprocess, "run", return_value=result) as run:
            value = 'quoted " value; $(not_a_command)\nline'
            self.assertEqual(tracker.GhGraphQL()("query Example($s:String!){x}", s=value), {"ok": True})
            args, kwargs = run.call_args
            self.assertEqual(args[0][-2:], ["--input", "-"])
            self.assertNotIn(value, args[0])
            self.assertFalse(kwargs.get("shell", False))
            self.assertEqual(json.loads(kwargs["input"])["variables"]["s"], value)
        for payload in ({"data": {"ok": True}, "errors": [{"message": "denied"}]}, {"data": None}, []):
            with patch.object(tracker.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, json.dumps(payload), "")):
                with self.assertRaises(tracker.TrackerError):
                    tracker.GhGraphQL()("query Example{x}")

    def test_missing_timezone_requires_explicit_date(self):
        with patch.object(tracker, "ZoneInfo", side_effect=tracker.ZoneInfoNotFoundError("missing")):
            with self.assertRaisesRegex(tracker.TrackerError, "--as-of"):
                tracker.as_of_date()
            self.assertEqual(tracker.as_of_date("2026-11-06"), date(2026, 11, 6))
        with self.assertRaises(tracker.TrackerError):
            tracker.as_of_date("20261106")

    def test_clock_asks_for_new_york_not_system_local_date(self):
        with patch.object(tracker, "ZoneInfo", return_value=timezone.utc) as zone, patch.object(tracker, "datetime") as clock:
            clock.now.return_value = datetime(2026, 11, 6, 23, 30, tzinfo=timezone.utc)
            self.assertEqual(tracker.as_of_date(), date(2026, 11, 6))
            zone.assert_called_once_with("America/New_York")
            clock.now.assert_called_once_with(timezone.utc)


if __name__ == "__main__":
    unittest.main()
