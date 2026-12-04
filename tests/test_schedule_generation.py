from copy import deepcopy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("generate_schedule", ROOT / "tools/generate_schedule.py")
schedule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(schedule)
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
# Reviewed workbook template, re-pinned 2026-11-28 for 37 deliverable rows and 95 formulas.
TEMPLATE_SHA256 = "8d24da436441387a1326ebca46d51b05d1c91eb4505add27e2f965a2149b2dfb"


def workbook(raw):
    with ZipFile(io.BytesIO(raw)) as archive:
        strings = [''.join(e.itertext()) for e in ET.fromstring(archive.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in archive.namelist() else []
        result = {}
        for n, name in enumerate(("Summary", "Deliverables", "Milestones"), 1):
            cells = {}
            for cell in ET.fromstring(archive.read(f"xl/worksheets/sheet{n}.xml")).findall('.//s:c', NS):
                value = cell.find('s:v', NS)
                text = value.text if value is not None else None
                if cell.get('t') == 'inlineStr':
                    text = ''.join(cell.find('s:is', NS).itertext())
                elif cell.get('t') == 's':
                    text = strings[int(text)]
                elif text is not None and cell.get('t') not in ('e', 'str'):
                    text = float(text)
                formula = cell.find('s:f', NS)
                cells[cell.get('r')] = {"value": text, "formula": formula.text if formula is not None else None, "type": cell.get('t')}
            result[name] = cells
        return result


class ScheduleGenerationTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "project.json").read_text(encoding="utf-8-sig"))

    def test_export_dates_identity_hours_and_dependencies_round_trip(self):
        built = schedule.outputs(self.config)
        wb = workbook(built[schedule.OUTPUTS['workbook']])
        data = json.loads(built[schedule.OUTPUTS['json']])
        gantt = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', built[schedule.OUTPUTS['gantt']].decode(), re.S)[1])
        self.assertEqual(data, gantt)
        source_rows = [r for r in self.config['baseline'] if r['kind'] == 'deliverable']
        for n, (source, view) in enumerate(zip(source_rows, data['tasks']), 2):
            for field, key, col in [('id', 'id', 'A'), ('title', 'name', 'B'), ('category', 'cat', 'C'),
                                    ('phase', 'phase', 'D'), ('reference_hours', 'hours', 'E'), ('priority', 'priority', 'H')]:
                self.assertEqual(source[field], view[key])
                self.assertEqual(source[field], wb['Deliverables'][f'{col}{n}']['value'])
            self.assertEqual(source['issue_number'], view['issueNumber'])
            self.assertEqual(', '.join(source['dependencies']), view['deps'])
            self.assertEqual(source.get('external_dependencies', []), view['externalDeps'])
            self.assertEqual(schedule.dependency_text(view), wb['Deliverables'][f'I{n}']['value'])
            for field, col in [('start', 'J'), ('end', 'K')]:
                self.assertEqual(source[field], view[field])
                self.assertEqual(schedule.serial(source[field]), wb['Deliverables'][f'{col}{n}']['value'])
        for n, milestone in enumerate(data['milestones'], 2):
            self.assertEqual(milestone['id'], wb['Milestones'][f'A{n}']['value'])
            self.assertEqual(milestone['name'], wb['Milestones'][f'B{n}']['value'])
            self.assertEqual(schedule.serial(milestone['date']), wb['Milestones'][f'C{n}']['value'])
            self.assertEqual(milestone['notes'], wb['Milestones'][f'E{n}']['value'])
            if milestone['id'] == 'L':
                self.assertEqual(milestone['date'], self.config['calendar_decision']['bootcamp_end'])
            else:
                source = next(r for r in self.config['baseline'] if r['id'] == milestone['id'])
                self.assertEqual((source['start'], source['issue_number']), (milestone['date'], milestone['issueNumber']))

    def test_mini_course_windows_and_bootcamp_marker_do_not_create_deadlines(self):
        built = schedule.outputs(self.config)
        data = json.loads(built[schedule.OUTPUTS['json']])
        self.assertEqual(data['bootcampEnd'], '2027-02-14')
        self.assertEqual(data['lastLecture'], '2027-02-11')
        windows = [t for t in data['tasks'] if t['dateSemantics'] == 'learning_window']
        self.assertEqual({t['issueNumber'] for t in windows}, {1, 9, 16, 23, 30})
        self.assertTrue(all(t['end'] == data['bootcampEnd'] for t in windows))
        text = built[schedule.OUTPUTS['markdown']].decode()
        self.assertIn('not hard individual deadlines', text)
        self.assertNotIn('Course units and Mini Projects 1–8 by', text)
        marker = next(m for m in data['milestones'] if m['id'] == 'L')
        self.assertEqual(marker['name'], 'AI Accelerator bootcamp end')
        self.assertIn('not an individual deadline', marker['notes'])

    def test_invalid_learning_window_semantics_are_rejected(self):
        for index, semantics in [(0, None), (0, 'no_deadline'), (1, 'learning_window')]:
            with self.subTest(index=index, semantics=semantics):
                config = deepcopy(self.config)
                config['baseline'][index]['date_semantics'] = semantics
                with self.assertRaises(ValueError):
                    schedule.validate(config)

    def test_registry_change_reaches_all_views_and_formula_caches(self):
        row = self.config['baseline'][0]
        old_total = sum(r['reference_hours'] for r in self.config['baseline'] if r['kind'] == 'deliverable')
        row['reference_hours'] += 2.5
        row['title'] = 'Revised course scope'
        built = schedule.outputs(self.config)
        wb = workbook(built[schedule.OUTPUTS['workbook']])
        self.assertEqual(wb['Deliverables']['B2']['value'], row['title'])
        self.assertEqual(wb['Deliverables']['G2']['value'], row['reference_hours'])
        self.assertEqual(wb['Summary']['E13']['value'], old_total + 2.5)
        self.assertEqual(wb['Deliverables']['G39']['value'], old_total + 2.5)
        self.assertIn(row['title'], built[schedule.OUTPUTS['markdown']].decode())
        self.assertEqual(json.loads(built[schedule.OUTPUTS['json']])['referenceHours'], old_total + 2.5)

    def test_workbook_formulas_have_numeric_caches_and_preserve_reviewed_formulas(self):
        # Re-pinned November 28, 2026 (D-PLAN.55/.56) for 37 deliverable rows. The earlier
        # 39-row workbook is no longer compared.
        template_bytes = (ROOT / 'tools/templates/schedule-workbook.xlsx').read_bytes()
        self.assertEqual(hashlib.sha256(template_bytes).hexdigest(), TEMPLATE_SHA256)
        template = workbook(template_bytes)
        wb = workbook(schedule.outputs(self.config)[schedule.OUTPUTS['workbook']])
        formulas = {}
        for name, cells in wb.items():
            for address, cell in cells.items():
                self.assertNotEqual(cell['type'], 'e')
                if cell['formula'] is not None:
                    formulas[(name, address)] = cell['formula']
                    self.assertEqual(cell['formula'], template[name][address]['formula'])
                    self.assertIsInstance(cell['value'], (int, float), (name, address))
        self.assertEqual(len(formulas), 95)
        rows = {('Deliverables', f'G{r}'): f'IF(F{r}="",E{r},F{r})' for r in range(2, 39)}
        rows.update({('Deliverables', 'E39'): 'SUM(E2:E38)', ('Deliverables', 'G39'): 'SUM(G2:G38)'})
        self.assertEqual({key: value for key, value in formulas.items() if key[0] == 'Deliverables'}, rows)
        self.assertEqual(formulas[('Summary', 'B8')],
                         'SUMIFS(Deliverables!$G$2:$G$38,Deliverables!$D$2:$D$38,A8,Deliverables!$H$2:$H$38,"Must")')
        self.assertEqual(formulas[('Summary', 'B17')], 'SUMIFS(Deliverables!$G$2:$G$38,Deliverables!$C$2:$C$38,A17)')
        self.assertEqual(formulas[('Summary', 'B19')], 'SUM(B17:B18)')
        self.assertNotIn(('Summary', 'B20'), formulas)
        self.assertTrue(all('$40' not in formula for formula in formulas.values()))
        self.assertEqual([wb['Summary'][f'A{r}']['value'] for r in (17, 18, 19)],
                         ['Track-required', 'Specialization', 'Total'])

    def test_additional_scope_is_not_absorbed_into_reference_total(self):
        self.config['additional_scope'][0]['hours'] += 10
        data = schedule.derive(self.config)
        self.assertEqual(data['referenceHours'], 672)
        wb = workbook(schedule.outputs(self.config)[schedule.OUTPUTS['workbook']])
        self.assertEqual(wb['Summary']['E13']['value'], 672)
        self.assertEqual(wb['Summary']['B36']['value'], 686)

    def test_registry_totals_and_herd_is_only_an_external_capstone_dependency(self):
        data = schedule.derive(self.config)
        self.assertEqual((len(data['tasks']), data['referenceHours']), (37, 672))
        self.assertEqual([sum(t['hours'] for t in data['tasks'] if t['phase'] == n) for n in range(1, 6)],
                         [98, 116, 278, 142, 38])
        self.assertEqual({t['cat'] for t in data['tasks']}, {'Track-required', 'Specialization'})
        capstone = next(t for t in data['tasks'] if t['id'] == 'P5-03')
        self.assertEqual(capstone['deps'], 'P4-04, P4-05, P4-06')
        self.assertEqual(len(capstone['externalDeps']), 1)
        self.assertIn('Herd serving', capstone['externalDeps'][0])
        built = schedule.outputs(self.config)
        expected = 'P4-04, P4-05, P4-06; external: ' + capstone['externalDeps'][0]
        self.assertIn(expected, built[schedule.OUTPUTS['markdown']].decode())
        row = next(n for n, t in enumerate(data['tasks'], 2) if t['id'] == 'P5-03')
        self.assertEqual(workbook(built[schedule.OUTPUTS['workbook']])['Deliverables'][f'I{row}']['value'], expected)
        gantt = built[schedule.OUTPUTS['gantt']].decode()
        self.assertIn('t.externalDeps', gantt)
        self.assertNotIn('--herd', gantt)
        self.assertNotIn('Herd plan', built[schedule.OUTPUTS['markdown']].decode())

    def test_invalid_external_dependencies_and_retired_fields_are_rejected(self):
        index = next(n for n, r in enumerate(self.config['baseline']) if r['id'] == 'P5-03')
        for field, value in [('external_dependencies', 'Herd'), ('external_dependencies', ['']),
                             ('external_dependencies', [3]), ('external_dependencies', ['a', 'a']),
                             ('schedule_owner', 'herd-plan'), ('category', 'Herd')]:
            with self.subTest(field=field, value=value):
                config = deepcopy(self.config)
                config['baseline'][index][field] = value
                with self.assertRaises(ValueError):
                    schedule.validate(config)

    def test_unknown_dependencies_and_cycles_are_rejected(self):
        for dependency in ['P5-99', 'P1-01']:
            config = deepcopy(self.config)
            config['baseline'][0]['dependencies'] = [dependency]
            with self.assertRaises(ValueError):
                schedule.outputs(config)

    def test_conflicting_calendar_and_duplicate_issue_are_rejected(self):
        bad = deepcopy(self.config)
        bad['calendar_decision']['capstone_demo'] = '2027-03-05'
        with self.assertRaises(ValueError):
            schedule.outputs(bad)
        bad = deepcopy(self.config)
        bad['baseline'][1]['issue_number'] = bad['baseline'][0]['issue_number']
        with self.assertRaises(ValueError):
            schedule.outputs(bad)

    def test_generated_html_cannot_close_json_script_with_a_title(self):
        self.config['baseline'][0]['title'] = '</script><script>alert(1)</script>'
        built = schedule.outputs(self.config)
        text = built[schedule.OUTPUTS['gantt']].decode()
        self.assertNotIn('</script><script>alert(1)', text)
        embedded = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', text, re.S)[1])
        self.assertEqual(embedded['tasks'][0]['name'], self.config['baseline'][0]['title'])

    def test_clean_generation_is_deterministic_and_current_views_are_not_stale(self):
        first, second = schedule.outputs(self.config), schedule.outputs(self.config)
        self.assertEqual(first, second)
        tracked = {path: content for path, content in first.items() if path not in schedule.LOCAL_ONLY}
        self.assertEqual({schedule.OUTPUTS['workbook']}, set(first) - set(tracked))
        for path, content in tracked.items():
            actual = (ROOT / path).read_bytes()
            if not path.endswith('.xlsx'):
                actual = actual.replace(b'\r\n', b'\n')
            self.assertEqual(actual, content, path)
        # A checkout needs only these tracked inputs, not reports or old exports.
        with tempfile.TemporaryDirectory(prefix='aia clean sources ') as destination:
            clean = Path(destination)
            (clean / 'tools').mkdir()
            shutil.copy(ROOT / 'project.json', clean / 'project.json')
            shutil.copy(ROOT / 'tools/generate_schedule.py', clean / 'tools/generate_schedule.py')
            shutil.copy(ROOT / 'tools/tracker_settings.py', clean / 'tools/tracker_settings.py')
            if (ROOT / 'tracker-settings.json').exists():
                shutil.copy(ROOT / 'tracker-settings.json', clean / 'tracker-settings.json')
            shutil.copytree(ROOT / 'tools/templates', clean / 'tools/templates')
            result = subprocess.run([sys.executable, str(clean / 'tools/generate_schedule.py')], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            for path, content in tracked.items():
                self.assertEqual((clean / path).read_bytes(), content, path)
            self.assertFalse((clean / schedule.OUTPUTS['workbook']).exists())
            result = subprocess.run([sys.executable, str(clean / 'tools/generate_schedule.py'), '--workbook'], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertEqual((clean / schedule.OUTPUTS['workbook']).read_bytes(), first[schedule.OUTPUTS['workbook']])

    def test_views_without_tracker_settings_use_plain_issue_numbers(self):
        with patch.object(schedule.tracker_settings, 'read', return_value=None):
            built = schedule.outputs(self.config)
        for relative, content in built.items():
            if relative.endswith(('.md', '.json', '.html')):
                self.assertNotIn(b'github.com/', content.replace(b'github.com/actions', b''), relative)
        self.assertIn(b'| #', built[schedule.OUTPUTS['markdown']])

    def test_check_detects_drift_without_writing(self):
        with tempfile.TemporaryDirectory(prefix='aia schedule ') as destination:
            root = Path(destination)
            for relative, content in schedule.outputs(self.config).items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            stale = root / schedule.OUTPUTS['markdown']
            stale.write_text('stale\n')
            result = subprocess.run([sys.executable, str(ROOT / 'tools/generate_schedule.py'), '--check', '--output-root', str(root)], capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(stale.read_text(), 'stale\n')


if __name__ == '__main__':
    unittest.main()
