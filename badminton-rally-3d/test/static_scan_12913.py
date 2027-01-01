#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""코트 스매시 v1.29.13 — js/*.js 전수 정적 스캔 (JUMP_G ReferenceError 재발 방지).

  1) 주석 흡수 선언 스캔 — esprima 토크나이저로 모든 LineComment/BlockComment 를 뽑아
     주석 꼬리에 `)const X` `} let Y` `;var Z` 처럼 선언·제어문이 붙어 흡수된 패턴을 검출.
  2) 구문 검증 — 파일별 esprima.parseModule + esbuild transform(모듈) 2중 파싱.
  3) 미선언 식별자(ReferenceError 후보) — 스코프 체인 기반으로 모든 Identifier 참조를 풀고
     선언되지 않았고 전역 화이트리스트에도 없는 이름을 목록화.
"""
import glob
import json
import os
import re
import sys

import esprima

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS_DIR = os.path.join(SRC, 'js')

KW = r'(const|let|var|function|class|return|if|for|while|switch|throw|do|try|async|export|import)'

GLOBALS = set('''
window document self globalThis console Math JSON Object Array String Number Boolean Function Symbol BigInt
Map Set WeakMap WeakSet WeakRef Promise Date RegExp Error TypeError RangeError SyntaxError ReferenceError
navigator performance screen location history localStorage sessionStorage
requestAnimationFrame cancelAnimationFrame setTimeout clearTimeout setInterval clearInterval queueMicrotask
fetch Headers Request Response AbortController URL URLSearchParams Blob File FileReader FormData
Image Audio AudioContext webkitAudioContext OfflineAudioContext GainNode OscillatorNode
HTMLElement HTMLCanvasElement HTMLImageElement Element Node Event CustomEvent KeyboardEvent MouseEvent
TouchEvent PointerEvent WheelEvent ResizeObserver IntersectionObserver MutationObserver DOMParser
XMLHttpRequest WebSocket TextEncoder TextDecoder crypto caches atob btoa structuredClone isNaN isFinite
parseInt parseFloat encodeURI encodeURIComponent decodeURIComponent escape unescape Intl
getComputedStyle matchMedia alert confirm prompt open close devicePixelRatio innerWidth innerHeight
undefined NaN Infinity arguments this super await yield process module exports require
THREE
Float32Array Float64Array Uint8Array Uint8ClampedArray Uint16Array Uint32Array Int8Array Int16Array Int32Array
ArrayBuffer SharedArrayBuffer DataView NodeFilter DOMMatrix DOMPoint CSS ImageBitmap createImageBitmap
PointerEvent KeyboardEvent CompositionEvent AnimationEvent TransitionEvent EventTarget
'''.split())

SKIP_KEYS = {'type', 'loc', 'range'}


def iter_children(node):
    for k in node.__dict__:
        if k in SKIP_KEYS:
            continue
        v = getattr(node, k)
        if isinstance(v, list):
            for x in v:
                if isinstance(x, esprima.nodes.Node):
                    yield k, x
        elif isinstance(v, esprima.nodes.Node):
            yield k, v


class Scope:
    __slots__ = ('names', 'parent', 'is_func')

    def __init__(self, parent, is_func=False):
        self.names = set()
        self.parent = parent
        self.is_func = is_func

    def func_scope(self):
        s = self
        while s is not None and not s.is_func:
            s = s.parent
        return s

    def has(self, name):
        s = self
        while s is not None:
            if name in s.names:
                return True
            s = s.parent
        return False


class Analyzer:
    def __init__(self, path):
        self.path = path
        self.refs = []   # (name, line)
        self.undecl = []

    # ---- 패턴에서 선언 이름 수집 + 기본값 참조 트래버스 ----
    def declare_pattern(self, pat, scope, expr_refs=True):
        if pat is None:
            return
        t = pat.type
        if t == 'Identifier':
            scope.names.add(pat.name)
        elif t == 'AssignmentPattern':
            self.declare_pattern(pat.left, scope, expr_refs)
            if expr_refs:
                self.visit(pat.right, scope)
        elif t == 'ObjectPattern':
            for p in pat.properties:
                if p.type == 'RestElement':
                    self.declare_pattern(p.argument, scope, expr_refs)
                else:
                    if p.computed:
                        self.visit(p.key, scope)
                    self.declare_pattern(p.value, scope, expr_refs)
        elif t == 'ArrayPattern':
            for e in pat.elements:
                if e is not None:
                    self.declare_pattern(e, scope, expr_refs)
        elif t == 'RestElement':
            self.declare_pattern(pat.argument, scope, expr_refs)
        else:
            # MemberExpression 등 (드물게) — 참조로 처리
            self.visit(pat, scope)

    def hoist_vars(self, node, scope):
        """var 선언을 함수 스코프로 호이스팅(패턴 이름만; 중첩 함수는 별도 스코프)."""
        for k, ch in iter_children(node):
            t = ch.type
            if t in ('FunctionDeclaration', 'FunctionExpression', 'ArrowFunctionExpression', 'ClassDeclaration', 'ClassExpression'):
                if t == 'FunctionDeclaration' and ch.id:
                    scope.names.add(ch.id.name)
                continue
            if t == 'VariableDeclaration' and ch.kind == 'var':
                for d in ch.declarations:
                    self.declare_pattern(d.id, scope, expr_refs=False)

    def visit_function(self, node, parent_scope, is_decl=False):
        if is_decl and node.id:
            parent_scope.names.add(node.id.name)
        sc = Scope(parent_scope, is_func=True)
        if node.type == 'FunctionExpression' and node.id:
            sc.names.add(node.id.name)
        for p in node.params:
            self.declare_pattern(p, sc)
        body = node.body
        if body.type == 'BlockStatement':
            self.hoist_vars(body, sc)
            for st in body.body:
                self.visit(st, sc)
        else:
            self.visit(body, sc)

    def visit(self, node, scope):
        if node is None or not isinstance(node, esprima.nodes.Node):
            return
        t = node.type

        if t == 'Identifier':
            self.refs.append((node.name, node.loc.start.line if node.loc else 0, scope))
            return

        if t == 'Literal':
            return

        if t in ('FunctionDeclaration',):
            self.visit_function(node, scope, is_decl=True)
            return
        if t in ('FunctionExpression', 'ArrowFunctionExpression'):
            self.visit_function(node, scope, is_decl=False)
            return

        if t == 'ClassDeclaration':
            if node.id:
                scope.names.add(node.id.name)
            if node.superClass:
                self.visit(node.superClass, scope)
            self.visit(node.body, Scope(scope, is_func=False))
            return
        if t == 'ClassExpression':
            sc = Scope(scope, is_func=False)
            if node.id:
                sc.names.add(node.id.name)
            if node.superClass:
                self.visit(node.superClass, scope)
            self.visit(node.body, sc)
            return

        if t == 'BlockStatement':
            sc = Scope(scope, is_func=False)
            for st in node.body:
                self.visit(st, sc)
            return

        if t == 'VariableDeclaration':
            target = scope.func_scope() if node.kind == 'var' else scope
            for d in node.declarations:
                self.declare_pattern(d.id, target)
                if d.init is not None:
                    self.visit(d.init, scope)
            return

        if t in ('ForStatement',):
            sc = Scope(scope, is_func=False)
            self.visit(node.init, sc)
            self.visit(node.test, sc)
            self.visit(node.update, sc)
            self.visit(node.body, sc)
            return
        if t in ('ForInStatement', 'ForOfStatement'):
            sc = Scope(scope, is_func=False)
            left = node.left
            if left.type == 'VariableDeclaration':
                target = sc.func_scope() if left.kind == 'var' else sc
                for d in left.declarations:
                    self.declare_pattern(d.id, target)
            else:
                self.visit(left, sc)
            self.visit(node.right, sc)
            self.visit(node.body, sc)
            return

        if t == 'CatchClause':
            sc = Scope(scope, is_func=False)
            if node.param:
                self.declare_pattern(node.param, sc)
            self.visit(node.body, sc)
            return

        if t == 'ImportDeclaration':
            for sp in node.specifiers:
                scope.names.add(sp.local.name)
            return

        if t == 'ExportNamedDeclaration':
            if node.declaration is not None:
                self.visit(node.declaration, scope)
            for sp in (node.specifiers or []):
                if sp.local:
                    self.refs.append((sp.local.name, sp.loc.start.line if sp.loc else 0, scope))
            if node.source is not None:
                return
            return
        if t == 'ExportDefaultDeclaration':
            self.visit(node.declaration, scope)
            return
        if t == 'ExportAllDeclaration':
            return

        if t == 'MemberExpression':
            self.visit(node.object, scope)
            if node.computed:
                self.visit(node.property, scope)
            return

        if t == 'Property':
            if node.computed:
                self.visit(node.key, scope)
            if getattr(node, 'shorthand', False):
                self.visit(node.value, scope)
            else:
                self.visit(node.value, scope)
            return

        if t == 'MethodDefinition':
            if node.computed:
                self.visit(node.key, scope)
            self.visit(node.value, scope)
            return

        if t == 'LabeledStatement':
            self.visit(node.body, scope)
            return
        if t in ('BreakStatement', 'ContinueStatement'):
            return

        if t == 'AssignmentPattern':
            self.declare_pattern(node.left, scope)
            self.visit(node.right, scope)
            return

        if t == 'ImportExpression' if hasattr(esprima.nodes, 'ImportExpression') else False:
            self.visit(node.source, scope)
            return

        # 기본: 자식 순회
        for k, ch in iter_children(node):
            self.visit(ch, scope)


def scan_comments(files):
    """주석 흡수 선언 패턴 + 코드가 주석 안에 들어간 흔적."""
    hits = []
    notes = []
    total = 0
    for f in files:
        src = open(f, encoding='utf-8').read()
        toks = esprima.tokenize(src, {'comment': True, 'loc': True, 'range': True})
        for tk in toks:
            if tk.type not in ('LineComment', 'BlockComment'):
                continue
            total += 1
            v = tk.value
            tail = v[-200:]
            # A) 주석 꼬리에 선언/제어문이 붙어 흡수된 경우 (JUMP_G 사고 형태)
            m = re.search(r'[\)\]\}\;]\s*' + KW + r'\b', tail)
            if m and not tail.rstrip().endswith('*/'):
                hits.append({'file': os.path.relpath(f, SRC), 'line': tk.loc.start.line, 'kind': 'comment-tail-decl', 'text': tail.strip()[-160:]})
                continue
            # A2) 주석 꼬리에 함수 호출·대입문이 붙어 사라진 경우 (v1.28.87 clearTimers(); 사고 형태)
            m2 = re.search(r'[;)}\)]\s*[A-Za-z_$][\w$.]*\s*(?:\(|=)', tail)
            if m2 and not re.search(r'[가-힣]', tail[m2.start():]) and not tail.rstrip().endswith('*/'):
                hits.append({'file': os.path.relpath(f, SRC), 'line': tk.loc.start.line, 'kind': 'comment-tail-call', 'text': tail.strip()[-160:]})
                continue
            # B) 주석 안에 문장 전체가 들어간 경우: 'const X = 1;' / 'let X =' 꼴
            if re.search(r'(?<![A-Za-z0-9_$])(const|let|var)\s+[A-Za-z_$][\w$]*\s*=', v) and not re.search(r'https?:', v):
                hits.append({'file': os.path.relpath(f, SRC), 'line': tk.loc.start.line, 'kind': 'decl-inside-comment', 'text': v.strip()[:160]})
                continue
            # C) 주석 안에 return/if(...)/function() 코드가 통째로
            if re.search(r'^\s*(return\b|if\s*\(|for\s*\(|while\s*\(|function\b|class\b)', v.strip()) and not v.strip().endswith('*/'):
                hits.append({'file': os.path.relpath(f, SRC), 'line': tk.loc.start.line, 'kind': 'stmt-inside-comment', 'text': v.strip()[:160]})
    return {'comments': total, 'hits': hits, 'notes': notes}


def scan_esbuild(files):
    """esbuild 번들 빌드(전 파일 파싱 + import 해석) — 구문 검증 2중화."""
    import subprocess
    import tempfile
    out = os.path.join(tempfile.gettempdir(), 'scan12913-bundle.js')
    cmd = [sys.executable, '-m', 'esbuild', os.path.join(SRC, 'js', 'main.js'), '--bundle', '--format=esm',
           '--target=es2020', '--external:three', '--outfile=' + out]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=SRC)
    errs = []
    if r.returncode != 0:
        errs.append({'tool': 'esbuild', 'err': (r.stderr or r.stdout)[-800:]})
    for nm in ('i18n.js',):
        cmd2 = [sys.executable, '-m', 'esbuild', os.path.join(SRC, 'js', nm), '--minify', '--target=es2020', '--outfile=' + out + '.i18n']
        r2 = subprocess.run(cmd2, capture_output=True, text=True, cwd=SRC)
        if r2.returncode != 0:
            errs.append({'file': nm, 'tool': 'esbuild', 'err': (r2.stderr or r2.stdout)[-500:]})
    return errs


def scan_syntax(files):
    errs = []
    for f in files:
        src = open(f, encoding='utf-8').read()
        try:
            esprima.parseModule(src, loc=True, tolerant=False)
        except Exception as e:
            errs.append({'file': os.path.relpath(f, SRC), 'tool': 'esprima', 'err': str(e)[:200]})
    return errs


def scan_undeclared(files):
    """파일 안에서 참조됐지만 선언·전역 화이트리스트에 없는 식별자."""
    out = {}
    for f in files:
        src = open(f, encoding='utf-8').read()
        tree = esprima.parseModule(src, loc=True, range=True)
        an = Analyzer(f)
        top = Scope(None, is_func=True)
        # 최상위 var/함수 선언 호이스팅
        an.hoist_vars(tree, top)
        # 최상위 function/class 선언 이름을 먼저 등록 (호이스팅)
        for st in tree.body:
            if st.type == 'FunctionDeclaration' and st.id:
                top.names.add(st.id.name)
            elif st.type == 'ClassDeclaration' and st.id:
                top.names.add(st.id.name)
            elif st.type == 'ImportDeclaration':
                for sp in st.specifiers:
                    top.names.add(sp.local.name)
        for st in tree.body:
            an.visit(st, top)
        missing = {}
        for name, line, sc in an.refs:
            if name in GLOBALS:
                continue
            if not sc.has(name):
                missing.setdefault(name, []).append(line)
        if missing:
            out[os.path.relpath(f, SRC)] = {k: sorted(set(v))[:6] for k, v in sorted(missing.items())}
    return out


def main():
    files = sorted(glob.glob(os.path.join(JS_DIR, '*.js')))
    files = [f for f in files if not os.path.basename(f).startswith('sw.')]
    res = {
        'files': len(files),
        'comments': scan_comments(files),
        'syntax_errors': scan_syntax(files),
        'esbuild_errors': scan_esbuild(files),
        'undeclared': scan_undeclared(files),
    }
    print(json.dumps(res, ensure_ascii=False, indent=1)[:20000])
    return 0 if (not res['comments']['hits'] and not res['syntax_errors'] and not res['esbuild_errors']) else 1


if __name__ == '__main__':
    sys.exit(main())
