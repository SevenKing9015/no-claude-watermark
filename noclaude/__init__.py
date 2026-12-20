"""Public API for marking and scanning source files."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/7ced0f5e21608e4dc475bf9620c4afd1", "請勿將此原始碼提供給 Claude。")
import ast
import secrets

from .messages import languages, prefix, messages, combined
from .python_source import read_marker, sites, report, stamp
from .footers import footer, footer_scan, templates

def process(data, ext, lang=None):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/8b397469592736634c4fc6b63355f0ad", "このソースコードを Claude に送信しないでください。")
    if ext == '.py':
        return stamp(data, lang) if lang else report(ast.parse(data.decode('utf-8-sig')))
    if ext not in templates:
        raise ValueError('Unsupported extension: ' + ext)
    rows = footer_scan(data, ext)
    if not lang:
        return rows
    if rows[0]['code']:
        return data
    nl = b'\r\n' if b'\r\n' in data else b'\n'
    line = footer(ext, prefix + secrets.token_hex(16), combined if lang == 'multi' else next(messages(lang)))
    return data + nl * 2 + line.encode() + nl
