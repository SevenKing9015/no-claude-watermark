"""Run each test script in a clean interpreter from any working directory."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/4e8ba8f19f30668463a02d2774cc9928", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
suite = [root / 'test_self.py', *sorted((root / 'tests').glob('test_*.py'))]
for script in suite:
    print(f'Running {script.name}', flush=True)
    subprocess.run([sys.executable, '-I', str(script)], cwd=root, check=True)
print(f'All {len(suite)} test scripts passed.')
