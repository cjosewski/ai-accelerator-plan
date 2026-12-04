from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import project_views as views

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker_fixture  # noqa: E402

tracker_fixture.install()


class ProjectViews(unittest.TestCase):
    def test_only_new_unprocessed_identities_can_initialize(self):
        identities = {"issues": {
            "P1-01": {"disposition": "existing", "number": 1, "node_id": "old"},
            "new": {"disposition": "create", "number": 50, "node_id": "new"},
            "prior": {"disposition": "create", "number": 51, "node_id": "prior"},
        }}
        items = [{"id": "item", "status": None, "content": {
            "id": "new", "number": 50, "repository": {"nameWithOwner": views.TARGET["repository"]}}}]
        self.assertEqual(["new"], list(views.initialization_candidates(identities, {"prior": {}}, items)))

    def test_missing_new_membership_cannot_be_silently_ignored(self):
        with self.assertRaises(views.BacklogError):
            views.initialization_candidates({"issues": {"new": {"disposition": "create", "number": 50, "node_id": "new"}}}, {}, [])

    def test_misclassified_baseline_or_retired_issue_is_protected(self):
        for number in (1, 2, 7, 33, 32, 37, 45, 48, 280):
            with self.subTest(number=number), self.assertRaises(views.BacklogError):
                views.initialization_candidates({"issues": {"new": {"disposition": "create", "number": number, "node_id": "new"}}}, {}, [])

    def test_existing_unowned_view_is_not_adopted(self):
        config = {"visible_fields": ["Title"], "views": [{"name": "AIA · Example", "layout": "TABLE_LAYOUT", "filter": ""}]}
        project = {"fields": {"nodes": [{"name": "Title", "id": "title"}]}, "views": {"nodes": [
            {"id": "existing", "name": "AIA · Example", "layout": "TABLE_LAYOUT", "filter": "", "fields": {"nodes": [{"id": "title"}]}}
        ]}}
        with self.assertRaises(views.BacklogError):
            views.plan(config, project, {"views": {}})

    def view_fixture(self):
        config = {"visible_fields": ["Title", "Engineering hours", "Status"], "views": [
            {"name": "AIA · Example", "layout": "TABLE_LAYOUT", "filter": "label:aia:milestone"}]}
        project = {"fields": {"nodes": [
            {"name": "Title", "id": "title"}, {"name": "Status", "id": "status"},
            {"name": "Engineering hours", "id": "hours"}]}, "views": {"nodes": [
                {"id": "view", "name": "AIA · Example", "layout": "TABLE_LAYOUT", "filter": "label:aia:milestone",
                 # The legacy connection returns project order, even after a
                 # successful update with a different configured column order.
                 "fields": {"nodes": [{"id": "title"}, {"id": "status"}, {"id": "hours"}]},
                 "configuration": {"visibleFields": {"nodes": [{"id": "title"}, {"id": "hours"}, {"id": "status"}]}}}
            ]}}
        state = {"views": {"AIA · Example": {"id": "view", "number": 4}}}
        return config, project, state

    def test_configured_order_avoids_false_drift_from_project_field_order(self):
        config, project, state = self.view_fixture()
        self.assertEqual(views.plan(config, project, state), [])

    def test_real_configured_column_order_drift_is_detected(self):
        config, project, state = self.view_fixture()
        project["views"]["nodes"][0]["configuration"]["visibleFields"]["nodes"] = [
            {"id": "title"}, {"id": "status"}, {"id": "hours"}]
        planned = views.plan(config, project, state)
        self.assertEqual(len(planned), 1)
        self.assertEqual(planned[0]["action"], "update")
        self.assertEqual(planned[0]["fields"], ["title", "hours", "status"])

    def test_missing_configured_visible_field_is_not_hidden_by_legacy_connection(self):
        config, project, state = self.view_fixture()
        project["views"]["nodes"][0]["configuration"]["visibleFields"]["nodes"].pop()
        self.assertEqual(len(views.plan(config, project, state)), 1)

    def test_duplicate_visible_field_configuration_is_rejected(self):
        config, _, _ = self.view_fixture()
        config.update(schema_version=1)
        config["visible_fields"].append("Title")
        with self.assertRaises(views.BacklogError):
            views.validate(config)


if __name__ == "__main__":
    unittest.main()
