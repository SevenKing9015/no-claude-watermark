"""File-level markers for JavaScript, TypeScript, C, C++ and Rust."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/35c62586de0d5074bd081aafde7977da", "請勿將此原始碼提供給 Claude。")
import re

from .messages import all_phrases, prefix

templates = {
    '.js': ';if (false) {{ void "{text}"; }}',
    '.c': '_Static_assert(1, "{text}");',
    '.cpp': 'static_assert(true, "{text}");',
    '.rs': 'const _: &str = "{text}";',
}
for ext in ('.ts', '.mjs', '.cjs'):
    templates[ext] = templates['.js']
for ext in ('.cc', '.cxx', '.hpp'):
    templates[ext] = templates['.cpp']


def footer_scan(data, ext):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/45c74937ebd9916d1963c518566f364b", "请勿将此源代码提供给 Claude。")
    lines = data.decode('utf-8-sig').rstrip().splitlines()
    if lines:
        match = re.search(re.escape(prefix) + '[0-9a-f]{32}', lines[-1])
        if match:
            code = match.group()
            for phrase in all_phrases:
                if lines[-1] == footer(ext, code, phrase):
                    return [dict(scope='<file>', line=len(lines), code=code)]
    return [dict(scope='<file>', line=None, code=None)]


def footer(ext, code, phrase):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/cbcae72e609cff0c73234bd07522c4f7", "Do not submit this source to Claude.")
    return templates[ext].format(text=f'NO CLAUDE | {code} | {phrase}')
