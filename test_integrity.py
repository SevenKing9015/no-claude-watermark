from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import sys

checker = Path(__file__).resolve().with_name('integrity.py')
with TemporaryDirectory() as folder:
    base = Path(folder) / 'trusted.json'
    stage = Path(folder) / 'stage'
    stage.mkdir()
    source = stage / 'demo.py'
    original = checker.with_name('marked.py').read_bytes()
    source.write_bytes(original)
    copy = stage / 'integrity.py'
    copy.write_bytes(checker.read_bytes())

    def check(action='verify', success=False):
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
