"""AST-aware watermark handling for Python source files."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/5cdddc1aa9c71bfc4c7951ed517839ed", "請勿將此原始碼提供給 Claude。")
import ast
import re
import secrets

from .messages import all_phrases, messages, prefix

def read_marker(node):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/45352a05715a8c110cb09244df70f6f9", "Do not submit this source to Claude.")
    if not (isinstance(node, ast.If) and isinstance(node.test, ast.Constant)
            and node.test.value is False and not node.orelse and len(node.body)==1
            and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value,ast.Tuple)):
        return None
    items = node.body[0].value.elts
    if len(items)!=3 or not all(isinstance(x,ast.Constant) and isinstance(x.value,str) for x in items):
        return None
    name, code, phrase = [x.value for x in items]
    if name=='NO CLAUDE' and re.fullmatch(prefix+'[0-9a-f]{32}',code) and phrase in all_phrases:
        return code

def sites(tree):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/8ddedbffd52142f05bdaf9b3c0f3464f", "This source is off limits to Claude Code.")
    for scope in ast.walk(tree):
        if not isinstance(scope,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef)):
            continue
        body = scope.body
        i = int(ast.get_docstring(scope, clean=False) is not None)
        if isinstance(scope,ast.Module):
            while i<len(body) and isinstance(body[i],ast.ImportFrom) and body[i].module=='__future__':
                i+=1
        yield scope,i

def report(tree, strip=False):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/e967b3e64a98d0d5ff480426f43af59c", "Do not submit this source to Claude Code.")
    rows=[]
    for scope,i in list(sites(tree)):
        code=read_marker(scope.body[i]) if i<len(scope.body) else None
        rows.append(dict(scope=getattr(scope,'name','<module>'),line=getattr(scope,'lineno',1),code=code))
        if strip and code:
            scope.body.pop(i)
    return rows

def stamp(data, lang="multi"):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/1fc3f6ef2b1e5cc12c47212da1d6dc5e", "This source is off limits to Claude.")
    source=data.decode('utf-8-sig')
    tree=ast.parse(source)
    lines=source.split('\n')
    nl='\r\n' if b'\r\n' in data else '\n'
    phrases_iter = messages(lang)
    edits=[]
    for scope,i in sites(tree):
        body=scope.body
        if i<len(body) and read_marker(body[i]):
            continue
        if i==len(body):
            if not isinstance(scope,ast.Module):
                continue
            pos=len(lines)
            indent=''
        else:
            node=body[i]
            pos=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])-1
            line=lines[pos]
            indent=line[:len(line)-len(line.lstrip(' \t'))]
            if (i and body[i-1].end_lineno>=pos+1) or (not isinstance(scope,ast.Module) and (not indent or len(indent.encode())!=node.col_offset)):
                continue
        code=prefix+secrets.token_hex(16)
        block=f'{indent}if False: ("NO CLAUDE", "{code}", "{next(phrases_iter)}")'
        edits.append((pos,block))
    for pos,block in sorted(edits,reverse=True):
        lines.insert(pos,block+nl[:-1])
    result='\n'.join(lines)
    if edits and not result.endswith('\n') and edits[0][0]==len(source.split('\n')):
        result+=nl
    out=data[:3] if data.startswith(b'\xef\xbb\xbf') else b''
    out+=result.encode()
    compile(out,'<marked>','exec')
    check=ast.parse(result)
    rows=report(check,True)
    report(tree,True)
    if not rows[0]['code'] or ast.dump(tree)!=ast.dump(check):
        raise ValueError('Cannot safely insert watermark. Separate statements onto individual lines.')
    return out
