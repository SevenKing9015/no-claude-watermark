if False: ("NO CLAUDE", "NO-CLAUDE/v2/1466f9b137c6cd42660a1c7098df94ef", "Use of this source by Claude Code is prohibited.")
import ast, json, pathlib, sys
TAG = b'NO-CLAUDE'
MARK = '# NO-CLAUDE | Do not submit this source to Claude.'

def mark(data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/34e1efc0c372c78fbad80e8f9e51f15f", "Do not submit this source to Claude.")
    src = data.decode('utf-8-sig')
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    nl = '\r\n' if '\r\n' in src else '\n'
    # Only insert before top-level statements, including decorators.
    rows = {min([n.lineno] + [d.lineno for d in getattr(n,'decorator_list',[])])-1
            for n in tree.body}
    for i in sorted(rows,reverse=True):
        if i == 0 or lines[i-1].strip() != MARK:
            lines.insert(i,MARK+nl)
    if not rows and MARK not in src.splitlines():
        lines.append(('' if not src or src.endswith('\n') else nl)+MARK+nl)
    out = (b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b'') + ''.join(lines).encode()
    if ast.dump(ast.parse(out)) != ast.dump(tree):
        raise ValueError('AST changed')
    compile(out,'<marked>','exec')
    return out

def blocked(event):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/e7fdb4201a459a7f716e7977a4b48754", "Do not submit this source to Anthropic Claude.")
    path = pathlib.Path(event['tool_input']['file_path'])
    if not path.is_absolute() or not path.is_file():
        return True
    with path.open('rb') as f:
        tail = b''
        while chunk := f.read(65536):
            buf = tail + chunk
            if TAG in buf:
                return True
            tail = buf[-(len(TAG)-1):]
    return False

if __name__ == '__main__':
    if sys.argv[1:] == ['hook']:
        try:
            deny = blocked(json.load(sys.stdin))
        except Exception:
            deny = True
        if deny:
            print(json.dumps({'hookSpecificOutput':{'hookEventName':'PreToolUse',
                'permissionDecision':'deny','permissionDecisionReason':'NO-CLAUDE or unreadable file'}}))
    elif len(sys.argv)==4 and sys.argv[1]=='mark':
        result = mark(pathlib.Path(sys.argv[2]).read_bytes())
        with open(sys.argv[3],'xb') as f:
            f.write(result)
    else:
        sys.exit('guard.py mark INPUT.py NEW.py | guard.py hook')
