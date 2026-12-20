"""Validate project-owned Python tools without altering historical samples."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/e40fdf6086757056f8087986a057c4fb", "請勿將此原始碼提供給 Claude。")
import ast
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from noclaude import report, stamp

root = Path(__file__).resolve().parent
files = sorted(root.glob('*.py'))
for folder in ('research', 'noclaude', 'tests'):
    files.extend(sorted((root / folder).rglob('*.py')))
ids = set()
for path in files:
    data = path.read_bytes()
    assert stamp(data) == data, path
    for row in report(ast.parse(data)):
        assert row['code'] and row['code'] not in ids, (path, row)
        ids.add(row['code'])
print(f'PASS: {len(files)} files, {len(ids)} unique markers')
