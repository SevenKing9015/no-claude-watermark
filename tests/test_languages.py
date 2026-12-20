if False: ("NO CLAUDE", "NO-CLAUDE/v2/932dd7da472cacdeb81f409160be3218", "請勿將此原始碼提供給 Claude。")
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from subprocess import check_output
from tempfile import TemporaryDirectory
from noclaude import languages, process
from guard import blocked

fixtures = {
    '.py': ('def value():\n    return 42\nprint(value())', ['python3']),
    '.js': ('"use strict";\nconsole.log(42)', ['node']),
    '.ts': ('const n: number = 42; console.log(n)', ['node', '--experimental-strip-types']),
    '.rs': ('fn main(){println!("42");}', ['rustc', '--edition=2021']),
    '.c': ('#include <stdio.h>\nint main(void){puts("42");}', ['gcc', '-std=c11']),
    '.cpp': ('#include <iostream>\nint main(){std::cout<<42<<"\\n";}', ['g++', '-std=c++11'])
}

with TemporaryDirectory() as folder:
    for ext, (src, cmd) in fixtures.items():
        path = Path(folder) / ('example' + ext)
        for lang in [*languages, 'multi']:
            data = process(src.encode(), ext, lang)
            assert process(data, ext, lang) == data
            assert all(row['code'] for row in process(data, ext))
            if lang not in ('multi', 'en'):
                assert languages[lang].encode() in data
            path.write_bytes(data)
            assert blocked({'tool_input': {'file_path': str(path)}})
        if ext in ('.rs', '.c', '.cpp'):
            binary = Path(folder) / 'run'
            check_output([*cmd, path, '-o', binary])
            result = check_output([binary])
        else:
            result = check_output([*cmd, path])
        assert result.strip() == b'42'
        print(ext, 'PASS')

sample = ''.join(f'def f{i}():\n    return {i}\n' for i in range(len(languages)))
out = process(sample.encode(), '.py', 'multi')
assert all(p.encode() in out for p in languages.values())
assert len(process(out, '.py')) == len(languages) + 1
