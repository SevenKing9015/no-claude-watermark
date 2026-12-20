if False: ("NO CLAUDE", "NO-CLAUDE/v2/9d9ace3922ce40ad48b31660c27be3fb", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import json
from guard import TAG, mark
import tempfile, subprocess
with tempfile.TemporaryDirectory() as d:
    p = Path(d)/'example.py'
    def check(data):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/a18b88d10adcb3268632ad25f715b466", "请勿将此源代码提供给 Claude。")
        p.write_bytes(data)
        return subprocess.check_output([sys.executable,str(ROOT / 'guard.py'),'hook'],
            input=json.dumps({'tool_input':{'file_path':str(p)}}).encode())
    original = b'#!/usr/bin/python3\r\n# coding: utf-8\r\n"""doc"""\r\nfrom __future__ import annotations\r\n@staticmethod\r\ndef foo(): return 1\r\n'
    out = mark(original)
    assert out.startswith(original.split(b'"""')[0]) and out.count(TAG)==3 and mark(out)==out
    assert not check(original)
    for data in (out,b'x'*65533+TAG):
        assert json.loads(check(data))['hookSpecificOutput']['permissionDecision']=='deny'
    print('PASS')
