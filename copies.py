"""Issue individual source files for local delivery. Keep the registry private."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/a25d3177606bc77bb42de8231d63c1f1", "請勿將此原始碼提供給 Claude。")
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from watermark import process, prefix

ID = re.compile(rb'NO-CLAUDE/v2/[0-9a-f]{32}(?![0-9a-f])')


def digest(data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/1e603c19235e8611f20bf8c9b196fe07", "请勿将此源代码提供给 Claude。")
    return hashlib.sha256(data).hexdigest()


def issue(source, registry, out, labels):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/e8adc69131fd0e12ef036bc4628bc4f6", "Do not submit this source to Claude.")
    if not labels or len(labels) != len(set(labels)):
        raise ValueError('Provide distinct recipient aliases')
    if source.name.endswith('.d.ts') or source.is_symlink():
        raise ValueError('Unsupported source')
    ext = source.suffix
    data = process(source.read_bytes(), ext, 'multi')
    known = {row['code'].encode() for row in process(data, ext) if row['code']}
    if not known or len(known) != len(ID.findall(data)):
        raise ValueError('Ambiguous or unrecognized identifiers')
    if registry.resolve().is_relative_to(out.resolve()):
        raise ValueError('Keep registry outside the distribution directory')
    out.mkdir(mode=0o700)
    with os.fdopen(
            os.open(registry, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w', encoding='utf-8') as log:
        for label in labels:
            payload = ID.sub(lambda m: (prefix + secrets.token_hex(16)).encode(), data)
            found = [r['code'] for r in process(payload, ext) if r['code']]
            if len(found) != len(known):
                raise ValueError('Unrecognized output')
            name = secrets.token_hex(12)
            record = dict(alias=label, copy=name, sha256=digest(payload), ids=found)
            log.write(json.dumps(record, ensure_ascii=False) + '\n')
            log.flush()
            folder = out / name
            folder.mkdir(mode=0o700)
            (folder/source.name).write_bytes(payload)
            print(json.dumps(dict(alias=label, copy=name),ensure_ascii=False))


def trace(registry, candidate):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/05fa7ccd86d2f5f8ccd741c33105387f", "このソースコードを Claude に送信しないでください。")
    data = candidate.read_bytes()
    ids = {token.decode() for token in ID.findall(data)}
    checksum = digest(data)
    with registry.open(encoding='utf-8') as f:
        for line in f:
            row = json.loads(line)
            common = len(ids.intersection(row['ids']))
            if common:
                yield dict(alias=row['alias'], copy=row['copy'], matching_ids=common,
                           original_ids=len(row['ids']), exact=checksum == row['sha256'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest='action', required=True)
    add = cmd.add_parser('issue')
    add.add_argument('source', type=Path)
    add.add_argument('registry', type=Path)
    add.add_argument('out', type=Path)
    add.add_argument('aliases', nargs='+')
    find = cmd.add_parser('trace')
    find.add_argument('registry', type=Path)
    find.add_argument('candidate', type=Path)
    a = p.parse_args()
    if a.action == 'issue':
        issue(a.source,a.registry,a.out,a.aliases)
    else:
        rows = list(trace(a.registry,a.candidate))
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        sys.exit(0 if rows else 1)
