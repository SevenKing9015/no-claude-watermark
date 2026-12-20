if False: ("NO CLAUDE", "NO-CLAUDE/v2/54d249295a1ac63256abeec6cfed7449", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from subprocess import run
from tempfile import TemporaryDirectory

checker = ROOT / 'integrity.py'
with TemporaryDirectory() as folder:
    base = Path(folder) / 'trusted.json'
    stage = Path(folder) / 'stage'
    stage.mkdir()
    source = stage / 'demo.py'
    original = (ROOT / 'examples/marked.py').read_bytes()
    source.write_bytes(original)
    copy = stage / 'integrity.py'
    copy.write_bytes(checker.read_bytes())

    def check(action='verify', success=False):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/4a9084e0ee404b9d1a06637f79e8c58a", "请勿将此源代码提供给 Claude。")
        result = run([sys.executable, '-I', checker, action, stage, base], capture_output=True)
        assert (result.returncode == 0) == success, result
        print(result.stdout.decode().strip() or result.stderr.decode().strip())

    check('record', True)
    check(success=True)
    check('record')
    source.write_bytes(original.replace(b'NO-CLAUDE', b'REMOVED'))
    check()
    source.write_bytes(original.replace(b'price * quantity', b'price + quantity'))
    check()
    source.unlink()
    check()
    source.write_bytes(original)
    copy.unlink()
    check()
    copy.symlink_to(checker)
    check()
    copy.unlink()
    copy.write_bytes(checker.read_bytes())
    (stage / 'extra.py').touch()
    check()
    base.unlink()
    check()
