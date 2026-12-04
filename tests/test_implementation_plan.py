from copy import deepcopy
import datetime as dt
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("implementation_plan", ROOT / "tools/implementation_plan.py")
PLAN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PLAN)


class MiniCourseForecastTests(unittest.TestCase):
    def test_later_forecast_is_not_rejected_as_a_course_deadline(self):
        blocks, items, state = PLAN.build()
        blocks = deepcopy(blocks)
        next(b for b in blocks if b.get('id') == 'C10')['end'] = dt.date(2027, 2, 15)
        with patch.object(PLAN, 'build', return_value=(blocks, items, state)):
            sections = PLAN.render_all()
        self.assertIn('Feb 15, 2027', sections['facts'])
        self.assertIn('not mini-course deadlines', sections['facts'])
        self.assertIn('Feb 14, 2027', sections['facts'])
        self.assertNotIn('deadline: last live lecture', sections['milestones'])


if __name__ == '__main__':
    unittest.main()
