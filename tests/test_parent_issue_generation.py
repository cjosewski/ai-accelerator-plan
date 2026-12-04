import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("generate_parent_issues", ROOT / "tools/generate_parent_issues.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

COURSE_POINTER = "program requirement (course material, not reproduced here)"
POINTER = ("Completion criteria: the linked owning specification and recorded owner decisions; "
           "course requirements: " + COURSE_POINTER + ".")
PROGRAM_POINTER = ("Completion criteria: the linked owning specification, its gate or milestone section "
                   "and recorded owner decisions.")


class ParentIssues(unittest.TestCase):
    def test_every_baseline_is_existing_and_has_no_rollup_estimate(self):
        items = MODULE.generate()["items"]
        self.assertEqual(43, len(items))
        self.assertEqual(43, len({item["existing_issue_number"] for item in items}))
        self.assertTrue({2, 7, 14, 15, 19, 33}.isdisjoint(item["existing_issue_number"] for item in items))
        self.assertFalse(any("aia:herd" in item["labels"] for item in items))
        for item in items:
            self.assertEqual("existing", item["disposition"])
            self.assertIsNone(item["engineering_hours"])
            self.assertNotIn("- [ ]", item["body"])

    def test_criteria_are_neutral_pointers(self):
        self.assertEqual(POINTER, MODULE.CRITERIA_POINTER)
        self.assertEqual(PROGRAM_POINTER, MODULE.PROGRAM_POINTER)
        self.assertEqual(set(range(1, 49)) - {2, 7, 14, 15, 19, 32, 33, 45} | {280, 281, 282}, set(MODULE.CRITERIA))
        course = MODULE.COURSES | MODULE.MINIPROJECTS | {8, 22, 29, 35, 36, 37, 38, 39, 47, 48, 280, 281, 282}
        self.assertEqual(course, MODULE.COURSE_ITEMS)
        for number, value in MODULE.CRITERIA.items():
            with self.subTest(number=number):
                if number == 3:
                    self.assertTrue(value[0].startswith("Not applicable:"))
                else:
                    self.assertEqual([POINTER] if number in course else [PROGRAM_POINTER], value)
        for item in MODULE.generate()["items"]:
            number = item["existing_issue_number"]
            with self.subTest(key=item["key"]):
                if number == 3:
                    self.assertIn("### Completion and evidence\n\n- Not applicable:", item["body"])
                    self.assertIn("the 30 h allowance is released", item["body"])
                elif number in course:
                    self.assertIn("### Completion and evidence\n\n- " + POINTER + "\n", item["body"])
                    self.assertIn("Course requirements: " + COURSE_POINTER, item["body"])
                else:
                    self.assertIn("### Completion and evidence\n\n- " + PROGRAM_POINTER + "\n", item["body"])
                    self.assertNotIn("course material", item["body"])

    def test_external_prerequisites_and_allowances_stay_explicit(self):
        items = {item["existing_issue_number"]: item for item in MODULE.generate()["items"]}
        self.assertIn("External prerequisites (outside this reference):** Herd serving", items[34]["body"])
        self.assertNotIn("#19", items[34]["body"])
        for number in (22, 29, 36, 37, 280, 281, 282):
            self.assertIn("**Reference allowance:** 8 h", items[number]["body"])

    def test_mini_course_parents_describe_flexible_bootcamp_windows(self):
        items = {item["existing_issue_number"]: item for item in MODULE.generate()["items"]}
        for number in (1, 9, 16, 23, 30):
            with self.subTest(number=number):
                self.assertIn("**Flexible learning window:**", items[number]["body"])
                self.assertIn("2027-02-14", items[number]["body"])
                self.assertIn("not a hard individual deadline", items[number]["body"])
        self.assertIn("**Reference window:**", items[4]["body"])


if __name__ == "__main__":
    unittest.main()
