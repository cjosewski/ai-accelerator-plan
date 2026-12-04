"""Contract tests for source-derived backlog coverage and ownership."""
from __future__ import annotations

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("generate_backlog", ROOT / "tools/generate_backlog.py")
generator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generator)


class BacklogGenerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = generator.build_catalog()
        cls.items = {item["key"]: item for item in cls.catalog["items"]}

    def test_complete_nonoverlapping_estimate_inventory(self):
        summary = self.catalog["summary"]
        self.assertEqual(summary["component_milestones"], 134)
        self.assertEqual(summary["addendum_milestones"], 43)
        self.assertEqual(summary["environment_milestones"], 2)
        self.assertEqual(summary["component_tier_hours"], {"Core": 425.75, "Full": 451.75, "Extended": 374.25})
        self.assertEqual(summary["addendum_hours"], 676)
        self.assertEqual(summary["environment_hours"], 11.5)
        self.assertEqual(summary["new_issue_count"], 183)
        self.assertEqual(len(self.items), 183)
        self.assertFalse(any(key.startswith("SDD-00:") for key in self.items))
        for item in self.items.values():
            if item["kind"] == "addendum":
                self.assertIsNone(item["engineering_hours"])

    def test_environment_context_uses_current_component_inventory(self):
        total = sum(item["engineering_hours"] for key, item in self.items.items()
                    if key.startswith("SDD-"))
        self.assertEqual(self.catalog["summary"]["component_hours"], total)
        for key in ("ENV:GAP-00.5", "ENV:GAP-00.6"):
            self.assertIn(f"outside the {total:g} h component totals", self.items[key]["body"])
            self.assertIn("outside its 20 h course allowance", self.items[key]["body"])
        self.assertEqual(self.catalog["summary"]["reference_hours"], 672)
        self.assertEqual(self.catalog["summary"]["reference_deliverables"], 37)

    def test_herd_is_independent_and_its_prerequisite_is_external_text(self):
        herd = ("SDD-01:", "SDD-02:", "SDD-03:", "SDD-04:")
        self.assertFalse(any(key.startswith(herd) for key in self.items))
        self.assertFalse(any(item["disposition"] != "create" for item in self.items.values()))
        self.assertFalse(any("aia:herd" in item["labels"] for item in self.items.values()))
        self.assertFalse(any(dep.startswith(herd) for item in self.items.values() for dep in item["dependencies"]))
        self.assertFalse(any(item.get("parent", {}) and item["parent"].get("issue_number") in {2, 7, 14, 15, 19, 33}
                             for item in self.items.values()))
        route = self.items["SDD-10:MS-4"]
        self.assertEqual(route["dependencies"], [])
        [external] = route["external_prerequisites"]
        self.assertEqual(external["status"], "satisfied")
        self.assertIn("keyed local serving path", external["reference"])
        self.assertIn("External prerequisite (satisfied): Herd keyed local serving path", route["body"])
        self.assertIn("not a native dependency link", route["body"])
        self.assertNotIn("782 h", generator.render_markdown(self.catalog))

    def test_external_prerequisite_must_be_satisfied_text(self):
        for field, value in (("status", "pending"), ("reference", "SDD-07:MS-1"), ("reference", "SDD-99:MS-2"), ("basis", "")):
            with self.subTest(field=field, value=value):
                data = deepcopy(self.catalog)
                item = next(item for item in data["items"] if item["key"] == "SDD-10:MS-4")
                item["external_prerequisites"][0][field] = value
                with self.assertRaises(ValueError):
                    generator.validate_catalog(data)
        data = deepcopy(self.catalog)
        data["items"][0]["disposition"] = "accepted_reference"
        with self.assertRaisesRegex(ValueError, "Invalid disposition"):
            generator.validate_catalog(data)

    def test_current_parent_identities_not_historical_issue_number_order(self):
        expected = {"SDD-12:MS-4": 46, "SDD-12:MS-2": 17, "SDD-07:MS-1": 13,
                    "SDD-08:MS-1": 18, "ENV:GAP-00.5": 1, "SDD-16:MS-1": 34,
                    "SDD-11:MS-1": 21, "SDD-15:MS-1": 28}
        for key, number in expected.items():
            self.assertEqual(self.items[key]["parent"], {"issue_number": number}, key)

    def test_escaped_table_cells_and_sdd03_deliverable_suffix(self):
        text = "## 5. Work breakdown\n| MS-1 (P5-05) | Core | Command | a \\| b | 1.25 | Pass | Log |\n## 6. Merge\n"
        rows = generator.milestone_rows(text)
        self.assertEqual(rows[0]["id"], "MS-1")
        self.assertEqual(rows[0]["tasks"], "a | b")
        self.assertEqual(rows[0]["hours"], 1.25)
        with self.assertRaisesRegex(ValueError, "exactly seven"):
            generator.milestone_rows(text.replace("a \\| b", "a | b"))

    def test_graph_rejects_unknown_dependency_and_cycles(self):
        data = deepcopy(self.catalog)
        data["items"][0]["dependencies"] = ["SDD-99:MS-1"]
        with self.assertRaisesRegex(ValueError, "Unknown/self dependency"):
            generator.validate_catalog(data)
        data = deepcopy(self.catalog)
        first, second = data["items"][:2]
        first["dependencies"] = [second["key"]]
        second["dependencies"] = [first["key"]]
        with self.assertRaisesRegex(ValueError, "cycle"):
            generator.validate_catalog(data)

    def test_dates_mutable_checklists_and_unowned_labels_rejected(self):
        for field, value, message in (("start", "2027-03-01", "dates"),
                                      ("body", "- [ ] Generated checkbox", "Mutable checklist"),
                                      ("labels", ["manual-label"], "Unowned label")):
            with self.subTest(field=field):
                data = deepcopy(self.catalog)
                data["items"][0][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    generator.validate_catalog(data)
        for item in self.items.values():
            self.assertNotIn("(R40:", item["body"])
        self.assertEqual(generator.display_text("Merged before rehearsal (R40: 2026-12-23)"),
                         "Merged before rehearsal")

    def test_source_hashes_and_content_changes_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for entry in self.catalog["sources"]:
                destination = root / entry["path"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / entry["path"], destination)
            before = generator.build_catalog(root)
            self.assertEqual(before, self.catalog)
            path = root / self.items["SDD-06:MS-0"]["source"]["path"]
            content = path.read_text(encoding="utf-8")
            path.write_text(content.replace("Probe, scaffolding and contract models",
                                            "Reviewed probe, scaffolding and contract models", 1), encoding="utf-8")
            after = generator.build_catalog(root)
            self.assertNotEqual(before["source_sha256"], after["source_sha256"])
            self.assertNotEqual(before["items"], after["items"])
            self.assertEqual(before["summary"], after["summary"])

    def test_addendum_edges_and_estimates_match_source_manifests(self):
        config = json.loads((ROOT / "backlog-source.json").read_text(encoding="utf-8"))
        for entry in config["addenda"]:
            source = json.loads((ROOT / entry["path"]).read_text(encoding="utf-8-sig"))
            for row in source["milestones"]:
                item = self.items[source["id"] + ":" + row["id"]]
                self.assertEqual(item["engineering_hours"], row["hours"])
                self.assertEqual(item["parent"], {"key": source["id"]})
                for dependency in row["depends_on"]:
                    self.assertIn(source["id"] + ":" + dependency, item["dependencies"])
                self.assertIn(row["prerequisites"], item["body"])


    def test_catalog_without_tracker_settings_is_identity_free(self):
        generator.settings.cache_clear()
        try:
            with patch.object(generator.tracker_settings, "read", return_value=None):
                catalog = generator.build_catalog(ROOT)
                markdown = generator.render_markdown(catalog)
        finally:
            generator.settings.cache_clear()
        self.assertNotIn("target", catalog)
        text = json.dumps(catalog) + markdown
        self.assertNotIn("github.com/", text)
        self.assertIn("Delivery coordination: P", text)


if __name__ == "__main__":
    unittest.main()
