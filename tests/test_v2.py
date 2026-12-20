if False: ("NO CLAUDE", "NO-CLAUDE/v2/af774853e62135173349d9a044b40c28", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import ast
from noclaude import stamp, report
from guard import blocked
import io, tokenize
for src in [b'',b'# empty',b'"""doc"""',(ROOT / 'examples/example.py').read_bytes(),
            b'\xef\xbb\xbf# hello\r\nasync def f():\r\n\tpass\r\n',
            b'class A:\n    @classmethod\n    def f(cls):\n        def g():\n            return 1\n        return g()\n',
            b'def f(): return 1\n']:
    out=stamp(src)
    assert stamp(out)==out
    if not report(ast.parse(src))[0]["code"]:
        assert stamp(src)!=out
    a,b={},{}
    exec(src,a)
    exec(out,b)
    assert a.keys()==b.keys() and a.get('__doc__')==b.get('__doc__')
    if 'total' in a:
        assert b['total'](3,4)==12 and a['total'].__doc__==b['total'].__doc__
    clean=tokenize.untokenize(t for t in tokenize.tokenize(io.BytesIO(out).readline) if t.type!=tokenize.COMMENT)
    rows=report(ast.parse(clean))
    assert rows[0]['code']
    if b'def f(): return' not in src:
        assert all(r['code'] for r in rows)
assert blocked({'tool_input':{'file_path':str((ROOT / 'examples/marked.py').resolve())}})
print('PASS v2')
