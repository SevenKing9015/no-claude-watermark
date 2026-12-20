if False: ("NO CLAUDE", "NO-CLAUDE/v2/5eb2675f49a4b24a5c6c7f768c14dc8e", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
import io
import xml.etree.ElementTree as ET
import flow
import copies
from noclaude import stamp

src = b"""def total(xs):
    s = 0
    for x in xs:
        if x < 0:
            continue
        s += x
    return s
"""
ref = dict(version=flow.VERSION, functions=flow.extract(stamp(src)))
renamed = src.replace(b'total', b'sum_positive').replace(b'xs', b'items')
assert next(flow.compare(ref,renamed))['cfg'] == 1
assert next(flow.compare(ref,renamed))['dfg'] == 1
assert next(flow.compare(ref,src.replace(b'continue',b'break')))['cfg'] < 1
assert next(flow.compare(ref,src.replace(b's += x',b's += 1')))['dfg'] < 1
with TemporaryDirectory() as d:
    root = Path(d)
    for ext in ['.py','.js','.ts','.cpp','.c','.rs']:
        source = root / ('demo'+ext)
        source.write_bytes(stamp(src) if ext == '.py' else b'')
        registry = root / ('registry'+ext)
        out = root / ('out'+ext)
        with redirect_stdout(io.StringIO()):
            copies.issue(source,registry,out,['A','B'])
        a,b = sorted(out.glob('*/*'))
        assert a.read_bytes()!=b.read_bytes()
        first, = copies.trace(registry,a)
        second, = copies.trace(registry,b)
        assert first['alias'] != second['alias'] and first['exact'] and second['exact']
        a.write_bytes(a.read_bytes()+b'\n')
        changed, = copies.trace(registry,a)
        assert not changed['exact'] and changed['alias']==first['alias']
        assert not list(copies.trace(registry,source))
svg = ET.parse(ROOT/'assets/no-claude.svg')
assert svg.getroot().get('viewBox') == '0 0 248 56'
print('PASS: control flow, data flow, 6 copy formats, SVG')

from research import structure
original = ROOT / 'guard.py'
ref = structure.record([original])
text = original.read_text().replace('if TAG in buf:', 'if not not (TAG in buf):').replace('return False', 'pass\n    return (False,)[0]')
rows = list(structure.compare(ref,text))
assert rows and all(r['similarity'] == 1 for r in rows)
print('PASS: normalized Python comparison')
