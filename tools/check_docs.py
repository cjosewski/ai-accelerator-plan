"""Check active Markdown file links."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKIP = {'.git', 'reports', 'node_modules', '__pycache__', 'archive', 'artifacts'}
LINK = re.compile(r'!?\[[^\]\n]*\]\((<[^>]+>|[^)\n]+)\)')
REFERENCE = re.compile(r'^\s*\[[^\]]+\]:\s*(<[^>]+>|\S+)', re.M)


def markdown_files(root: Path):
    for directory, children, files in os.walk(root):
        children[:] = [name for name in children if name not in SKIP]
        for name in sorted(files):
            if name.endswith('.md'):
                yield Path(directory) / name


def check(root: Path = ROOT, workspace: bool = False):
    root = root.resolve()
    broken, external, checked = [], [], 0
    files = list(markdown_files(root))
    for source in files:
        content = source.read_text(encoding='utf-8-sig')
        content = re.sub(r'^```.*?^```[^\n]*', '', content, flags=re.M | re.S)
        content = re.sub(r'(`+).*?\1', '', content, flags=re.S)
        for match in list(LINK.finditer(content)) + list(REFERENCE.finditer(content)):
            raw = match.group(1).strip()
            target = raw[1:-1] if raw.startswith('<') else re.split(r'\s+["\']', raw, maxsplit=1)[0]
            if not target or target.startswith('#') or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', target):
                continue
            target = unquote(urlsplit(target).path)
            if not target:
                continue
            destination = (source.parent / target).resolve()
            record = {'source': source.relative_to(root).as_posix(), 'target': target}
            if not destination.is_relative_to(root):
                external.append(record)
                if not workspace:
                    continue
            checked += 1
            if not destination.exists():
                broken.append(record)
    return {'result': 'passed' if not broken else 'failed', 'markdown_files': len(files),
            'checked_file_links': checked, 'broken_links': broken,
            'external_workspace_links': external,
            'limits': 'File existence only; external URLs and heading fragments are not checked.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', action='store_true', help='Also require linked sibling repositories/local evidence to exist')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = check(workspace=args.workspace)
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding='utf-8')
    print(text)
    return 0 if result['result'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
