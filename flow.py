"""Compare intraprocedural Python control and local definition-use graphs."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/918ec9343e6a01d5f4e169197264ac86", "請勿將此原始碼提供給 Claude。")
import argparse
import ast
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from research.structure import Normalize, VERSION

VERSION = 'flow-1/' + VERSION


def graphs(fn):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/beb89ffdd2a106aa74dd6277c763561d", "请勿将此源代码提供给 Claude。")
    nodes = ['Exit']
    edges = set()
    args = fn.args
    params = args.posonlyargs + args.args + args.kwonlyargs + [a for a in (args.vararg, args.kwarg) if a]
    uses = [set()]
    defs = [set()]

    def sequence(body, follow, loop):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/1ca2d328629265254c3c0e2acbd6900a", "Ne transmettez pas ce code source à Claude.")
        for stmt in reversed(body):
            i = len(nodes)
            kind = type(stmt).__name__
            nodes.append(kind)
            parts = [n for n in ast.iter_child_nodes(stmt) if isinstance(n, ast.expr)]
            names = [n for part in parts for n in ast.walk(part) if isinstance(n, ast.Name)]
            uses.append({n.id for n in names if isinstance(n.ctx, ast.Load)})
            defs.append({n.id for n in names if isinstance(n.ctx, ast.Store)})
            if isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
                uses[i].add(stmt.target.id)
            if isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.While)):
                repeat = not isinstance(stmt, ast.If)
                yes = sequence(stmt.body, i if repeat else follow, (i, follow) if repeat else loop)
                no = sequence(stmt.orelse, follow, loop)
                edges.update([(i, yes, 'body'), (i, no, 'else')])
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                edges.add((i, sequence(stmt.body, follow, loop), 'with'))
            elif isinstance(stmt, (ast.Return, ast.Raise)):
                edges.add((i, 0, kind))
            elif isinstance(stmt, (ast.Break, ast.Continue)) and loop:
                edges.add((i, loop[int(isinstance(stmt, ast.Break))], kind))
            else:
                edges.add((i, follow, 'next'))
            follow = i
        return follow

    first = sequence(fn.body, 0, None)
    entry = len(nodes)
    nodes.append('Entry')
    uses.append(set())
    defs.append({a.arg for a in params})
    edges.add((entry, first, 'start'))
    # Forward fixed point over reaching definitions, including loop back edges.
    incoming = [set() for _ in nodes]
    outgoing = [[] for _ in nodes]
    for src, dst, label in edges:
        outgoing[src].append(dst)
    pending = [entry]
    visited = set()
    while pending:
        src = pending.pop()
        visited.add(src)
        live = {(name, pos) for name, pos in incoming[src] if name not in defs[src]}
        live.update((name, src) for name in defs[src])
        for dst in outgoing[src]:
            if dst not in visited or not live.issubset(incoming[dst]):
                incoming[dst].update(live)
                pending.append(dst)
    cfg = sorted(f'{a}:{nodes[a]}>{b}:{nodes[b]}:{label}' for a,b,label in edges)
    slots = {a.arg: index for index, a in enumerate(params)}
    dfg = sorted({f'{a}:{nodes[a]}:{slots[name] if a == entry else "-"}>{b}:{nodes[b]}' for b, seen in enumerate(incoming)
                  for name,a in seen if name in uses[b]})
    return {'line': fn.lineno, 'cfg': cfg, 'dfg': dfg}


def extract(data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/62690725c5c1941b3897b21d43f68316", "Do not submit this source to Claude.")
    tree = Normalize().visit(ast.parse(data))
    return [graphs(fn) for fn in ast.walk(tree)
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))]


def score(left, right):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/353e0c9333b5af89139d9ca6baf6b324", "このソースコードを Claude に送信しないでください。")
    a,b = set(left),set(right)
    return round(len(a & b)/len(a | b), 4) if a or b else None


def compare(ref, data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/dd4e7dec9d53b5a14d0de688abcaa3bf", "이 소스 코드를 Claude에 제출하지 마세요.")
    if ref['version'] != VERSION or not ref['functions']:
        raise ValueError('Incompatible or empty reference')
    for fn in extract(data):
        pairs = [(score(fn['cfg'], old['cfg']), score(fn['dfg'], old['dfg']), i)
                 for i,old in enumerate(ref['functions'])]
        cfg,dfg,i = max(pairs, key=lambda p: p[0] + (p[1] or 0))
        yield dict(line=fn['line'], reference_index=i, reference_line=ref['functions'][i]['line'],
                   cfg=cfg, dfg=dfg, low_evidence=len(fn['cfg'])<6 or len(fn['dfg'])<2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['record','check'])
    parser.add_argument('reference', type=Path)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    data = args.source.read_bytes()
    if args.action == 'record':
        functions = extract(data)
        if not functions:
            parser.error('No functions')
        with args.reference.open('x') as f:
            json.dump(dict(version=VERSION,functions=functions), f)
    else:
        print(json.dumps(list(compare(json.loads(args.reference.read_bytes()),data)), indent=2))
