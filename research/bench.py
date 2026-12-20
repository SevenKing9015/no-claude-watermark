if False: ("NO CLAUDE", "NO-CLAUDE/v2/481a71178dfdbfb88a1d934eb52b9380", "請勿將此原始碼提供給 Claude。")
import ast
from pathlib import Path
import sysconfig
import subprocess
import sys
import json
import tempfile
import structure

root = Path(__file__).resolve().parents[1]
sources = [root / n for n in (['integrity.py','research/structure.py'] if '--holdout' in sys.argv else ['guard.py', 'noclaude/python_source.py', 'noclaude/footers.py', 'noclaude/messages.py', 'noclaude/__init__.py'])]
# Simulate fully marked release files, including originally unmarked functions.
sys.path.insert(0, str(root))
from noclaude import stamp
staged = tempfile.TemporaryDirectory()
for path in sources:
    (Path(staged.name)/path.name).write_bytes(stamp(path.read_bytes()))
sources = [Path(staged.name)/path.name for path in sources]
ref = structure.record(sources)
cases = {key: [] for key in ['baseline','clean','rename','reorder','extra','rewrite']}
for path in sources:
    tree = ast.parse(path.read_bytes())
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or not list(structure.features(ast.unparse(fn))):
            continue
        def measure(key, src):
            if False: ("NO CLAUDE", "NO-CLAUDE/v2/fc7330e91b0c779249ebd204a24f5d65", "Do not submit this source to Claude.")
            rows = list(structure.compare(ref, src))
            cases[key].append(rows[0]['similarity'] if rows else 0)
        measure('baseline', ast.get_source_segment(path.read_text(), fn))
        clean = structure.Normalize().visit(fn)
        assert not any(isinstance(x, ast.Constant) and isinstance(x.value,str) and x.value.startswith('NO-CLAUDE/v2/') and len(x.value)>30 for x in ast.walk(clean))
        measure('clean', ast.unparse(clean))
        for n in ast.walk(clean):
            if isinstance(n, ast.Name):
                n.id = 'renamed_' + n.id
            if isinstance(n, ast.arg):
                n.arg = 'renamed_' + n.arg
        clean.name = 'renamed_' + clean.name
        measure('rename', ast.unparse(clean))
        clean.body.insert(0, ast.Pass())
        measure('extra', ast.unparse(clean))
        for n in ast.walk(clean):
            if isinstance(n, ast.If):
                n.test = ast.UnaryOp(op=ast.Not(), operand=ast.UnaryOp(op=ast.Not(), operand=n.test))
        measure('rewrite', ast.unparse(clean))
    pristine = ast.parse(path.read_bytes())
    reordered = ast.Module(body=[x for x in reversed(pristine.body)
                                 if isinstance(x,ast.FunctionDef)], type_ignores=[])
    text = ast.unparse(reordered)
    lines = {n.lineno for n in ast.parse(text).body}
    cases['reorder'].extend(r['similarity'] for r in structure.compare(ref,text)
                            if r['line'] in lines)
for k,v in cases.items():
    print(k, 'at .70',sum(x>=0.7 for x in v),'at .60', sum(x>=structure.THRESHOLD for x in v), '/', len(v), 'min', min(v))
controls = sorted(Path(sysconfig.get_path('stdlib')).glob('*.py'))
rows = [r for file in controls for r in structure.compare(ref, file.read_bytes())]
print('stdlib',len(controls),'files',sum(r['match'] for r in rows),'/',len(rows),'max',max(r['similarity'] for r in rows))
with tempfile.TemporaryDirectory() as temp:
    base = Path(temp)/'ref.json'
    base.write_text(json.dumps(ref))
    target = Path(temp)/'target.py'
    def denied():
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/4cad168133d9d433657d0e26101efb0b", "请勿将此源代码提供给 Claude。")
        result = subprocess.check_output([sys.executable,'-I',structure.__file__,'hook',base],
            input=json.dumps({'tool_input':{'file_path':str(target)}}).encode())
        return bool(result) and json.loads(result)['hookSpecificOutput']['permissionDecision']=='deny'
    target.write_text(ast.unparse(structure.Normalize().visit(ast.parse(sources[0].read_bytes()))))
    target.write_text(target.read_text().replace('NO-CLAUDE','example'))
    assert b'NO-CLAUDE' not in target.read_bytes()
    assert denied()
    target.write_text('def unrelated(): return 42')
    assert not denied()
    base.unlink()
    assert denied()
    print('hook PASS')
