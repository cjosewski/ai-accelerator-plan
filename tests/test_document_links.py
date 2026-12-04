import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('check_docs', Path(__file__).resolve().parents[1] / 'tools/check_docs.py')
docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(docs)


class DocumentationLinksTests(unittest.TestCase):
    def test_real_broken_link_is_reported_but_code_and_archive_are_ignored(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / 'README.md').write_text('[broken](missing.md)\n`[not-a-link](code.md)`\n```\n[x](fenced.md)\n```\n', encoding='utf-8')
            (root / 'archive').mkdir()
            (root / 'archive/old.md').write_text('[old](obsolete.md)', encoding='utf-8')
            result = docs.check(root)
            self.assertEqual(result['broken_links'], [{'source': 'README.md', 'target': 'missing.md'}])

    def test_encoded_space_angle_and_reference_links_resolve(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / 'A file.md').write_text('# A', encoding='utf-8')
            (root / 'README.md').write_text('[a](A%20file.md#heading)\n[b](<A file.md>)\n[ref]: A%20file.md\n[web](https://example.com/no-local-check)\n', encoding='utf-8')
            result = docs.check(root)
            self.assertEqual(result['broken_links'], [])
            self.assertEqual(result['checked_file_links'], 3)

    def test_standalone_clone_reports_external_links_and_workspace_checks_them(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name) / 'repo'
            root.mkdir()
            (root / 'README.md').write_text('[sibling](../missing-sibling/doc.md)', encoding='utf-8')
            self.assertEqual(docs.check(root)['result'], 'passed')
            self.assertEqual(len(docs.check(root)['external_workspace_links']), 1)
            self.assertEqual(docs.check(root, workspace=True)['result'], 'failed')


if __name__ == '__main__':
    unittest.main()
