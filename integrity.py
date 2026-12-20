"""Compare a staged directory against an independently protected inventory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

MARK = re.compile(rb'NO-CLAUDE/v2/[0-9a-f]{32}(?![0-9a-f])')


def inventory(root):
    files = {}
    def walk(folder):
        for entry in sorted(folder.iterdir()):
            name = entry.relative_to(root).as_posix()
            if entry.is_symlink():
                raise ValueError(f'Symlink refused: {name}')
            if entry.is_dir():
                walk(entry)
            elif entry.is_file():
                data = entry.read_bytes()
                files[name] = {'sha256': hashlib.sha256(data).hexdigest(),
                               'markers': len(MARK.findall(data))}
            else:
                raise ValueError(f'Unsupported file: {name}')
    walk(root)
    return files


def compare(expected, actual):
    for name in sorted(expected.keys() | actual.keys()):
        if name not in actual:
            yield f'MISSING {name}'
        elif name not in expected:
            yield f'ADDED {name}'
        elif expected[name] != actual[name]:
            yield f"CHANGED {name} markers {expected[name]['markers']} -> {actual[name]['markers']}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['record', 'verify'])
    parser.add_argument('root', type=Path)
    parser.add_argument('baseline', type=Path)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.root.is_symlink() or args.baseline.is_symlink() or args.baseline.resolve().is_relative_to(root):
        raise ValueError('Use a real directory and a separate trusted baseline outside it')
    actual = inventory(root)
    if args.command == 'record':
        if not any(f['markers'] for f in actual.values()):
            raise ValueError('No v2 identifiers. Inspect the trusted source before recording.')
        with args.baseline.open('x', encoding='utf-8') as f:
            json.dump({'version': 1, 'files': actual}, f, indent=2, ensure_ascii=False)
    else:
        baseline = json.loads(args.baseline.read_text(encoding='utf-8'))
        if baseline['version'] != 1 or not baseline['files']:
            raise ValueError('Bad baseline')
        errors = list(compare(baseline['files'], actual))
        if errors:
            print(*errors, sep='\n', file=sys.stderr)
            return 1
    print(f'{args.command} OK: {len(actual)} files')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
        sys.exit(f'FAILED: {err}')
