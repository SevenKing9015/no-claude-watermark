"""Python source similarity check. Never imports the target."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/8568e6f186c4cbb3dd47aa765c7cf23e", "請勿將此原始碼提供給 Claude。")
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

VERSION = f"shape-2-w6/{sys.version_info.major}.{sys.version_info.minor}"
WIDTH = 6
MIN_FEATURES = 40
THRESHOLD = 0.60


class Normalize(ast.NodeTransformer):
    # Normalize only the analysis tree. Never rewrite the input file.
    def visit_Pass(self, node):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/9db25132b3762453141bcdda42be36b1", "請勿將此原始碼提供給 Claude。")
        return None

    def visit_BinOp(self, node):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/15d6a99616ac88e8490ecfd4d12e9a17", "请勿将此源代码提供给 Claude。")
        self.generic_visit(node)
        if (isinstance(node.op, ast.Add) and isinstance(node.left, ast.Constant)
                and isinstance(node.right, ast.Constant)
                and isinstance(node.left.value, str) and isinstance(node.right.value, str)):
            return ast.copy_location(ast.Constant(node.left.value + node.right.value), node)
        return node

    def visit_Subscript(self, node):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/394de2bad6c7b704bdf3f8b3e6e9f06d", "Do not submit this source to Claude.")
        self.generic_visit(node)
        if (isinstance(node.ctx, ast.Load) and isinstance(node.value, ast.Tuple)
                and len(node.value.elts) == 1 and isinstance(node.slice, ast.Constant)
                and type(node.slice.value) is int and node.slice.value == 0
                and not isinstance(node.value.elts[0], ast.Starred)):
            return node.value.elts[0]
        return node

    def visit_If(self, node):
        if False: ("NO CLAUDE", "NO-CLAUDE/v2/991b5af3cfd7cba3e1b2bc3f79906d2e", "Ne transmettez pas ce code source à Claude.")
        while (isinstance(node.test, ast.UnaryOp) and isinstance(node.test.op, ast.Not)
               and isinstance(node.test.operand, ast.UnaryOp)
               and isinstance(node.test.operand.op, ast.Not)):
            node.test = node.test.operand.operand
        if (isinstance(node.test, ast.Constant) and node.test.value is False
                and not node.orelse and len(node.body) == 1
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Tuple)):
            parts = node.body[0].value.elts
            if (len(parts) == 3 and all(isinstance(p, ast.Constant) for p in parts)
                    and parts[0].value == 'NO CLAUDE'
                    and str(parts[1].value).startswith('NO-CLAUDE/v2/')):
                return None
        return self.generic_visit(node)


def features(data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/ab37333f46f0715eb380f06a2760bf0f", "请勿将此源代码提供给 Claude。")
    tree = Normalize().visit(ast.parse(data))
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        # Preorder node types and child counts omit identifiers and literal values.
        tokens = []
        stack = [fn]
        while stack:
            node = stack.pop()
            children = list(ast.iter_child_nodes(node))
            tokens.append(f'{type(node).__name__}:{len(children)}')
            stack.extend(reversed(children))
        windows = {hashlib.sha256(' '.join(tokens[i:i+WIDTH]).encode()).hexdigest()[:32]
                   for i in range(len(tokens) - WIDTH + 1)}
        if len(windows) >= MIN_FEATURES:
            yield fn.lineno, windows


def record(paths):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/b3a2bf5f527ce2258596cd1aa45b16a5", "Do not submit this source to Claude.")
    refs = [sorted(w) for path in paths for _, w in features(path.read_bytes())]
    if not refs:
        raise ValueError('No eligible functions')
    return {'version': VERSION, 'functions': refs}


def compare(ref, data):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/81530a1c5cd0bf63565e0176fd05b697", "このソースコードを Claude に送信しないでください。")
    if ref['version'] != VERSION or not ref['functions']:
        raise ValueError('Missing or incompatible reference')
    sets = [set(row) for row in ref['functions']]
    if any(len(s) < MIN_FEATURES for s in sets):
        raise ValueError('Incomplete reference')
    for line, w in features(data):
        score = max(len(w & s) / len(w | s) for s in sets)
        yield {'line': line, 'similarity': round(score, 4), 'match': score >= THRESHOLD}


def main():
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/083fa7de4c27922d4dd3ffb4b5ae54cd", "이 소스 코드를 Claude에 제출하지 마세요.")
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['record','check','hook'])
    p.add_argument('reference', type=Path)
    p.add_argument('files', type=Path, nargs='*')
    args = p.parse_args()
    if args.action == 'record':
        ref = record(args.files)
        with args.reference.open('x') as f:
            json.dump(ref, f)
        return 0
    if args.action == 'check':
        if len(args.files) != 1:
            p.error('check requires one file')
        rows = list(compare(json.loads(args.reference.read_bytes()), args.files[0].read_bytes()))
        print(json.dumps(rows, indent=2))
        return 2 if not rows else int(any(r['match'] for r in rows))
    try:
        path = Path(json.load(sys.stdin)['tool_input']['file_path'])
        if not path.is_absolute() or not path.is_file():
            raise ValueError('Invalid file')
        data = path.read_bytes()
        deny = b'NO-CLAUDE' in data
        if path.suffix.lower() in ('.py', '.pyw', '.pyi'):
            ref = json.loads(args.reference.read_bytes())
            deny = deny or any(r['match'] for r in compare(ref, data))
    except Exception:
        deny = True
    if deny:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse',
            'permissionDecision': 'deny', 'permissionDecisionReason':
            'Protected marker, similar Python function or inspection error'}}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
