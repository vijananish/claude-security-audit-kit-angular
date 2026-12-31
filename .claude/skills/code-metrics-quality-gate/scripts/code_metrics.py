#!/usr/bin/env python3
"""Deterministic static code metrics (SonarQube-style), stdlib only, no network.

Languages (auto-detected by extension, or forced with --lang):
  python                    .py                     (Python `ast`, unchanged behaviour)
  js  (JavaScript/TypeScript, Node.js, React, Next.js, Angular)
                            .js .jsx .mjs .cjs .ts .tsx .mts .cts
  vue (Vue single-file components: <script> / <script setup> blocks only)
                            .vue
  rust                      .rs
  go                        .go

Computes, without importing, compiling or running the code:
  - per file: ncloc (non-blank non-comment lines), comment lines, comment density
  - per function/method: cyclomatic complexity, cognitive complexity, parameter count,
    length in lines, max nesting depth
  - duplication density: % of lines inside blocks (>= WINDOW lines) that recur verbatim elsewhere
    (Python: stripped source lines, as before; other languages: comment-free token lines)
  - project rollup: files, ncloc, function count, counts over complexity thresholds, duplication %,
    plus per-language file counts, test files and skipped generated/minified files

Functions detected: Python def/async def; JS/TS function declarations/expressions, class and object
methods (incl. get/set, constructors), arrow functions (assigned or passed); Rust `fn` (free, impl,
trait default methods); Go `func` declarations, methods and func literals. Nested functions are
measured as their own unit and excluded from the enclosing one.

Generated / minified files (*.min.js, *.d.ts, *.pb.go, "Code generated ... DO NOT EDIT", @generated,
very long lines) are skipped for non-Python languages and counted in rollup.skipped_generated.
Test files (test_*.py, *.test.ts, *.spec.js, __tests__/, *_test.go, Rust tests/ benches/ ...) are
analysed and marked with "is_test" (hotspot lines show [test]).

Prints a summary and, with --json <path>, a full machine-readable report (no source content, only
locations and numbers). Use --self-test to verify the metric logic. Exit 0 always (metrics, not a gate)
except 2 for an unknown --lang.

  python3 .../scripts/code_metrics.py [path] [--json out.json] [--top 20] [--lang go|rust|js|vue|python[,..]]
  python3 .../scripts/code_metrics.py --self-test
"""
import ast
import hashlib
import json
import os
import re
import sys
import tokenize

WINDOW = 6                 # duplication block size (lines)
CC_WARN, CC_HIGH = 10, 15  # cyclomatic thresholds
COG_WARN, COG_HIGH = 15, 25
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "build", "dist",
             "security-reports", ".mypy_cache", ".pytest_cache",
             # JS / TS / Vue / Next / Nuxt / Angular / Svelte build output and caches
             ".next", ".nuxt", ".output", ".angular", ".svelte-kit", "out", "coverage", ".turbo",
             ".vercel", ".parcel-cache", ".vite", ".cache", ".yarn", ".pnpm-store", "bower_components",
             "storybook-static", ".docusaurus", ".expo",
             # Rust / Go
             "target", "vendor"}


# ---- BEGIN SHARED LEXER (keep identical in code_metrics.py and code_fingerprint.py) ----
LANG_BY_EXT = {".py": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js",
               ".ts": "js", ".tsx": "js", ".mts": "js", ".cts": "js", ".vue": "vue",
               ".rs": "rust", ".go": "go"}
LANG_ALIASES = {"python": "python", "py": "python", "js": "js", "javascript": "js", "ts": "js",
                "typescript": "js", "node": "js", "nodejs": "js", "react": "js", "reactjs": "js",
                "next": "js", "nextjs": "js", "angular": "js", "vue": "vue", "vuejs": "vue",
                "rust": "rust", "rs": "rust", "go": "go", "golang": "go"}
JSX_EXTS = {".js", ".jsx", ".mjs", ".cjs", ".tsx"}

_JS_OPS = (">>>=", "...", "===", "!==", "**=", "<<=", ">>=", ">>>", "&&=", "||=", "??=",
           "=>", "==", "!=", "<=", ">=", "&&", "||", "??", "?.", "++", "--", "+=", "-=", "*=",
           "/=", "%=", "&=", "|=", "^=", "**", "<<", ">>")
_RUST_OPS = ("<<=", ">>=", "...", "..=", "::", "->", "=>", "==", "!=", "<=", ">=", "&&", "||",
             "+=", "-=", "*=", "/=", "%=", "^=", "&=", "|=", "<<", ">>", "..")
_GO_OPS = ("<<=", ">>=", "&^=", "...", "&&", "||", "<-", "++", "--", "==", "!=", "<=", ">=", ":=",
           "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<", ">>", "&^")
_REGEX_PREV_KW = {"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw",
                  "case", "do", "else", "yield", "await", "extends"}
_RUST_STR_PREFIX = re.compile(r'(?:br|cr|r|b|c)(#*)"')
_JSX_OPEN = re.compile(r"<\s*(?:>|[A-Za-z_$][\w$.:-]*)")
_TS_GENERIC_ARROW = re.compile(r"<\s*[A-Za-z_$][\w$]*\s*(?:,|extends\b)")
_VUE_SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.S | re.I)


class LexError(ValueError):
    pass


class Tok:
    """kind: id num str tmpl regex char life op comment jsx jsxtext. nl: a line break precedes it."""
    __slots__ = ("kind", "text", "line", "end", "nl")

    def __init__(self, kind, text, line, end, nl):
        self.kind, self.text, self.line, self.end, self.nl = kind, text, line, end, nl


def _id_start(c, lang):
    return c.isalpha() or c == "_" or (c == "$" and lang == "js")


def _id_char(c, lang):
    return c.isalnum() or c == "_" or (c == "$" and lang == "js")


class _Lexer:
    def __init__(self, src, lang, jsx, strict):
        self.s, self.n, self.lang, self.jsx, self.strict = src, len(src), lang, jsx, strict
        self.i, self.line, self.saw_nl = 0, 1, True
        self.toks, self.stack, self.last = [], [], None
        self.ops = {"js": _JS_OPS, "rust": _RUST_OPS, "go": _GO_OPS}[lang]

    def err(self, msg):
        if self.strict:
            raise LexError(f"{msg} (line {self.line})")

    def emit(self, kind, start, stop):
        text = self.s[start:stop]
        nls = text.count("\n")
        if kind == "comment":
            self.toks.append(Tok(kind, text, self.line, self.line + nls, False))
            if nls:
                self.saw_nl = True
        else:
            t = Tok(kind, text, self.line, self.line + nls, self.saw_nl)
            self.toks.append(t)
            self.last = t
            self.saw_nl = False
        self.line += nls
        self.i = stop

    def run(self):
        s = self.s
        if s.startswith("#!") and not (self.lang == "rust" and s.startswith("#![")):
            j = s.find("\n")
            self.emit("comment", 0, self.n if j < 0 else j)
        while self.i < self.n:
            top = self.stack[-1] if self.stack else None
            if top == "tag":
                self.jsx_tag()
            elif top == "child":
                self.jsx_child()
            else:
                self.code()
        if any(x in ("tag", "child", "${") for x in self.stack):
            self.err("unterminated template literal or JSX element")
        return self.toks

    # -- helpers ---------------------------------------------------------------------------
    def space(self, c):
        if c == "\n":
            self.line += 1
            self.saw_nl = True
            self.i += 1
            return True
        if c.isspace() or c == "\ufeff":
            self.i += 1
            return True
        return False

    def line_comment(self):
        j = self.s.find("\n", self.i)
        self.emit("comment", self.i, self.n if j < 0 else j)

    def block_comment(self):
        s, i, n = self.s, self.i, self.n
        j, depth, closed = i + 2, 1, False
        while j < n:
            if s.startswith("*/", j):
                depth -= 1
                j += 2
                if depth == 0:
                    closed = True
                    break
                continue
            if self.lang == "rust" and s.startswith("/*", j):
                depth += 1
                j += 2
                continue
            j += 1
        if not closed:
            self.err("unterminated block comment")
            j = n
        self.emit("comment", i, j)

    def quoted(self, q, kind, multiline, start=None, body=None):
        s, n = self.s, self.n
        i = self.i if start is None else start
        j = (i + 1) if body is None else body
        while j < n:
            ch = s[j]
            if ch == "\\":
                j += 2
                continue
            if ch == q:
                self.emit(kind, i, j + 1)
                return
            if ch == "\n" and not multiline:
                break
            j += 1
        self.err("unterminated string")
        if self.strict:
            return
        self.emit("op", i, i + 1)  # lenient: treat the quote as punctuation and carry on

    def template(self, start, body):
        s, n = self.s, self.n
        j = body
        while j < n:
            ch = s[j]
            if ch == "\\":
                j += 2
                continue
            if ch == "`":
                self.emit("tmpl", start, j + 1)
                return
            if ch == "$" and j + 1 < n and s[j + 1] == "{":
                self.emit("tmpl", start, j + 2)
                self.stack.append("${")
                return
            j += 1
        self.err("unterminated template literal")
        self.emit("tmpl", start, n)

    def regex_allowed(self):
        p = self.last
        if p is None:
            return True
        if p.kind in ("num", "str", "regex", "char", "jsx", "jsxtext", "life"):
            return False
        if p.kind == "tmpl":
            return p.text.endswith("${")
        if p.kind == "id":
            return p.text in _REGEX_PREV_KW
        if p.kind == "op":
            return p.text not in (")", "]", "}", "++", "--")
        return True

    def regex(self):
        s, n, i = self.s, self.n, self.i
        j, in_class = i + 1, False
        while j < n:
            ch = s[j]
            if ch == "\\":
                j += 2
                continue
            if ch == "\n":
                return False
            if in_class:
                if ch == "]":
                    in_class = False
            elif ch == "[":
                in_class = True
            elif ch == "/":
                break
            j += 1
        else:
            return False
        j += 1
        while j < n and (s[j].isalnum() or s[j] == "_"):
            j += 1
        self.emit("regex", i, j)
        return True

    def number(self):
        s, n, i = self.s, self.n, self.i
        hexy = s.startswith(("0x", "0X", "0b", "0B", "0o", "0O"), i)
        j, dot = i + 1, s[i] == "."
        while j < n:
            ch = s[j]
            if ch.isalnum() or ch == "_":
                if ch in "eE" and not hexy and j + 1 < n and s[j + 1] in "+-":
                    j += 2
                    continue
                j += 1
            elif ch == "." and not dot and j + 1 < n and s[j + 1].isdigit():
                dot = True
                j += 1
            else:
                break
        self.emit("num", i, j)

    def ident(self, start, j):
        s, n, lang = self.s, self.n, self.lang
        while j < n and _id_char(s[j], lang):
            j += 1
        self.emit("id", start, j)

    def rust_char_or_lifetime(self, start, q):
        s, n = self.s, self.n
        nx = s[q + 1] if q + 1 < n else ""
        if nx == "\\":
            k = s.find("'", q + 3)
            if 0 < k <= q + 12:
                self.emit("char", start, k + 1)
                return
        elif q + 2 < n and s[q + 2] == "'" and nx not in ("'", "\n"):
            self.emit("char", start, q + 3)
            return
        if start == q and nx and _id_start(nx, "rust"):
            j = q + 1
            while j < n and _id_char(s[j], "rust"):
                j += 1
            self.emit("life", q, j)
            return
        self.err("bad character literal")
        self.emit("op", start, q + 1)

    # -- code mode ---------------------------------------------------------------------------
    def code(self):
        s, i, n, lang = self.s, self.i, self.n, self.lang
        c = s[i]
        if self.space(c):
            return
        nx = s[i + 1] if i + 1 < n else ""
        if c == "/" and nx == "/":
            return self.line_comment()
        if c == "/" and nx == "*":
            return self.block_comment()
        if lang == "js":
            if c == "`":
                return self.template(i, i + 1)
            if c in "\"'":
                return self.quoted(c, "str", multiline=False)
            if c == "/" and self.regex_allowed() and self.regex():
                return
            if c == "<" and self.jsx and self.regex_allowed() and _JSX_OPEN.match(s, i) \
                    and not _TS_GENERIC_ARROW.match(s, i):
                self.stack.append("tag")
                self.emit("jsx", i, i + 1)
                return
            if c == "#" and nx and _id_start(nx, lang):
                return self.ident(i, i + 1)
        elif lang == "go":
            if c == "`":
                j = s.find("`", i + 1)
                if j < 0:
                    self.err("unterminated raw string")
                    j = n - 1
                return self.emit("str", i, j + 1)
            if c == '"':
                return self.quoted('"', "str", multiline=False)
            if c == "'":
                return self.quoted("'", "char", multiline=False)
        else:  # rust
            if c == '"':
                return self.quoted('"', "str", multiline=True)
            if c == "'":
                return self.rust_char_or_lifetime(i, i)
            if c in "rbc":
                m = _RUST_STR_PREFIX.match(s, i)
                if m:
                    pre = m.group(0)
                    if "r" in pre[:2]:
                        close = '"' + m.group(1)
                        j = s.find(close, m.end())
                        if j < 0:
                            self.err("unterminated raw string")
                            return self.emit("str", i, n)
                        return self.emit("str", i, j + len(close))
                    return self.quoted('"', "str", multiline=True, start=i, body=m.end())
                if c == "b" and nx == "'":
                    return self.rust_char_or_lifetime(i, i + 1)
                if c == "r" and nx == "#" and i + 2 < n and _id_start(s[i + 2], lang):
                    return self.ident(i, i + 2)
        if c.isdigit() or (c == "." and nx.isdigit()):
            return self.number()
        if _id_start(c, lang):
            return self.ident(i, i + 1)
        text = c
        for op in self.ops:
            if s.startswith(op, i):
                text = op
                break
        if lang == "js":
            if text == "?." and i + 2 < n and s[i + 2].isdigit():
                text = "?"
            if text == "{":
                self.stack.append("{")
            elif text == "}" and self.stack:
                top = self.stack.pop()
                if top == "${":
                    return self.template(i, i + 1)
        self.emit("op", i, i + len(text))

    # -- JSX modes ---------------------------------------------------------------------------
    def jsx_tag(self):
        s, i, n = self.s, self.i, self.n
        c = s[i]
        if self.space(c):
            return
        nx = s[i + 1] if i + 1 < n else ""
        if c == "/" and nx == "/":
            return self.line_comment()
        if c == "/" and nx == "*":
            return self.block_comment()
        if c == "/" and nx == ">":
            self.stack.pop()
            return self.emit("jsx", i, i + 2)
        if c == ">":
            self.stack[-1] = "child"
            return self.emit("jsx", i, i + 1)
        if c == "{":
            self.stack.append("{")
            return self.emit("op", i, i + 1)
        if c in "\"'":
            return self.quoted(c, "str", multiline=True)
        if _id_start(c, "js"):
            j = i + 1
            while j < n and (_id_char(s[j], "js") or s[j] in ".:-"):
                j += 1
            return self.emit("id", i, j)
        self.emit("op", i, i + 1)

    def jsx_child(self):
        s, i, n = self.s, self.i, self.n
        c = s[i]
        if c == "{":
            self.stack.append("{")
            return self.emit("op", i, i + 1)
        if c == "<":
            if i + 1 < n and s[i + 1] == "/":
                j = s.find(">", i)
                if j < 0:
                    self.err("unterminated JSX closing tag")
                    j = n - 1
                self.stack.pop()
                return self.emit("jsx", i, j + 1)
            self.stack.append("tag")
            return self.emit("jsx", i, i + 1)
        j1, j2 = s.find("<", i), s.find("{", i)
        j = min(x for x in (j1, j2, n) if x >= 0)
        self.emit("jsxtext", i, j)


def lex(src, lang, jsx=False, strict=False):
    """Tokenise JS/TS ('js'), Rust ('rust') or Go ('go') source. Never executes anything."""
    return _Lexer(src, lang, jsx, strict).run()


def vue_split(src):
    """Return (script_src, jsx, rest): script_src keeps only <script> block contents (everything
    else blanked, newlines kept, so token line numbers equal file line numbers); rest is the
    template/style/other text."""
    out, rest, last, jsx = [], [], 0, False
    for m in _VUE_SCRIPT.finditer(src):
        if re.search(r"""lang\s*=\s*["']?(tsx|jsx)""", m.group(1)):
            jsx = True
        head = src[last:m.start(2)]
        out.append(re.sub(r"[^\n]", " ", head))
        rest.append(head)
        out.append(m.group(2))
        last = m.end(2)
    out.append(re.sub(r"[^\n]", " ", src[last:]))
    rest.append(src[last:])
    return "".join(out), jsx, "\x00".join(rest)


def lex_file_source(src, ext, lang=None, strict=False):
    """Pick the lexer for a file. Returns (tokens, lex_lang, rest_text_or_None)."""
    lang = lang or LANG_BY_EXT.get(ext)
    if lang == "vue":
        script, jsx, rest = vue_split(src)
        return lex(script, "js", jsx=jsx, strict=strict), "js", rest
    jsx = lang == "js" and (ext in JSX_EXTS or ext not in LANG_BY_EXT)
    return lex(src, lang, jsx=jsx, strict=strict), lang, None
# ---- END SHARED LEXER ----


# =============================== Python (unchanged logic) ===============================

class FuncVisitor(ast.NodeVisitor):
    """Cyclomatic + cognitive complexity for one function body."""

    def __init__(self):
        self.cc = 1
        self.cog = 0

    def run(self, node):
        for child in node.body:
            self._walk(child, nesting=0)
        return self.cc, self.cog

    def _walk(self, node, nesting):
        inc_nesting = 0
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While)):
            self.cc += 1
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, ast.ExceptHandler):
            self.cc += 1
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, ast.IfExp):          # ternary
            self.cc += 1
            self.cog += 1 + nesting
        elif isinstance(node, ast.BoolOp):          # a and b or c -> extra decision points
            self.cc += len(node.values) - 1
            self.cog += 1
        elif isinstance(node, ast.comprehension):
            self.cc += 1 + len(node.ifs)
            self.cog += 1 + nesting
        elif isinstance(node, (ast.Assert,)):
            self.cc += 1
        elif hasattr(ast, "Match") and isinstance(node, ast.Match):
            self.cc += max(0, len(node.cases) - 1)
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return  # nested function: counted as its own unit elsewhere
        elif isinstance(node, (ast.Break, ast.Continue)):
            self.cog += 1
        for child in ast.iter_child_nodes(node):
            self._walk(child, nesting + inc_nesting)


def _max_nesting(node, level=0):
    best = level
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith,
                              ast.Try, ast.ExceptHandler)):
            best = max(best, _max_nesting(child, level + 1))
        elif not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            best = max(best, _max_nesting(child, level))
    return best


def _analyze_python(path, rel):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        src = raw.decode("utf-8", errors="replace")
        tree = ast.parse(src, filename=rel)
    except (SyntaxError, OSError, ValueError):
        return None
    ncloc, comment = _line_counts(path)
    funcs = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            cc, cog = FuncVisitor().run(node)
            end = getattr(node, "end_lineno", node.lineno) or node.lineno
            args = node.args
            nparams = (len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
                       + (1 if args.vararg else 0) + (1 if args.kwarg else 0))
            funcs.append({"name": node.name, "line": node.lineno, "cc": cc, "cognitive": cog,
                          "params": nparams, "length": end - node.lineno + 1,
                          "max_nesting": _max_nesting(node)})
    return {"file": rel, "ncloc": ncloc, "comment_lines": comment,
            "comment_density": round(comment / (ncloc + comment), 3) if (ncloc + comment) else 0.0,
            "functions": funcs}


def _line_counts(path):
    ncloc = comment = 0
    try:
        with tokenize.open(path) as fh:
            code_rows, comment_rows = set(), set()
            for tok in tokenize.generate_tokens(fh.readline):
                if tok.type == tokenize.COMMENT:
                    comment_rows.add(tok.start[0])
                elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                                      tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER):
                    for r in range(tok.start[0], tok.end[0] + 1):
                        code_rows.add(r)
            ncloc = len(code_rows)
            comment = len(comment_rows - code_rows)
    except (tokenize.TokenError, OSError, IndentationError, SyntaxError):
        pass
    return ncloc, comment


# =============================== C-like languages ===============================

_LOGICAL = {"js": ("&&", "||", "??"), "rust": ("&&", "||"), "go": ("&&", "||")}
_NON_OPERAND_KW = {"return", "move", "in", "of", "typeof", "instanceof", "new", "delete", "void",
                   "throw", "case", "do", "else", "yield", "await", "if", "while", "match", "let",
                   "mut", "const", "var", "for", "loop", "go", "defer", "select", "switch", "break",
                   "continue", "extends", "as", "satisfies", "keyof", "ref", "dyn", "impl"}
_JS_NOT_METHOD = {"if", "for", "while", "switch", "catch", "function", "return", "typeof", "new",
                  "delete", "void", "await", "yield", "with", "do", "else", "case", "in", "of",
                  "instanceof", "super", "import", "export", "class", "extends", "implements",
                  "throw", "const", "let", "var", "try", "finally", "async", "interface", "type",
                  "enum", "namespace", "module", "declare"}
_JS_MEMBER_PREV = {"{", "}", ";", ",", "*", ")", "]"}
_JS_MODIFIERS = {"static", "async", "get", "set", "public", "private", "protected", "readonly",
                 "override", "abstract", "declare", "accessor"}
_JS_NO_CONTINUE = {"{", "++", "--", "!", "~", "...", "@", "#"}
_GO_KEYWORDS = {"break", "default", "func", "interface", "select", "case", "defer", "go", "map",
                "struct", "chan", "else", "goto", "package", "switch", "const", "fallthrough", "if",
                "range", "type", "continue", "for", "import", "return", "var"}


def _match_map(code):
    stack, m = [], {}
    pairs = {")": "(", "]": "[", "}": "{"}
    for i, t in enumerate(code):
        if t.kind != "op":
            continue
        if t.text in ("(", "[", "{"):
            stack.append(i)
        elif t.text in pairs:
            want = pairs[t.text]
            k = len(stack) - 1
            while k >= 0 and code[stack[k]].text != want:
                k -= 1
            if k >= 0:
                j = stack[k]
                del stack[k:]
                m[j], m[i] = i, j
    return m


def _enclosing(code, m):
    """index -> index of innermost open bracket containing it (or -1)."""
    enc, stack = [], []
    for i, t in enumerate(code):
        enc.append(stack[-1] if stack else -1)
        if t.kind == "op" and t.text in ("(", "[", "{") and i in m:
            stack.append(i)
        elif t.kind == "op" and t.text in (")", "]", "}") and i in m:
            while stack and stack[-1] != m[i]:
                stack.pop()
            if stack:
                stack.pop()
    return enc


def _operand_end(t):
    if t is None:
        return False
    if t.kind in ("num", "str", "char", "regex", "jsx", "life"):
        return True
    if t.kind == "tmpl":
        return t.text.endswith("`")
    if t.kind == "id":
        return t.text not in _NON_OPERAND_KW
    return t.kind == "op" and t.text in (")", "]", "}", "?", "!", "++", "--")


class _Code:
    def __init__(self, code):
        self.c, self.N = code, len(code)
        self.m = _match_map(code)

    def tx(self, k):
        return self.c[k].text if 0 <= k < self.N else ""

    def kind(self, k):
        return self.c[k].kind if 0 <= k < self.N else ""

    def skip_angles(self, j):
        depth, k = 0, j
        while k < self.N and k - j < 300:
            t = self.tx(k)
            if t in ("(", "[") and k in self.m:
                k = self.m[k] + 1
                continue
            if t == "<":
                depth += 1
            elif t == ">":
                depth -= 1
            elif t == ">>":
                depth -= 2
            elif t == ">>>":
                depth -= 3
            elif t in (";", "{", "}", "=>"):
                return k
            k += 1
            if depth <= 0:
                return k
        return k

    def count_params(self, po, pc):
        if pc <= po + 1:
            return 0
        count, k, angle, last_comma = 1, po + 1, 0, False
        while k < pc:
            t = self.c[k]
            if t.kind == "op":
                if t.text in ("(", "[", "{") and k in self.m:
                    k = self.m[k] + 1
                    last_comma = False
                    continue
                if t.text == "<":
                    angle += 1
                elif t.text == ">":
                    angle = max(0, angle - 1)
                elif t.text == ">>":
                    angle = max(0, angle - 2)
                elif t.text == "," and angle == 0:
                    count += 1
                    last_comma = True
                    k += 1
                    continue
            last_comma = False
            k += 1
        return count - 1 if last_comma else count


def _unit(name, start, po, pc, bs, be, nparams=None, cd=None):
    return {"name": name, "start": start, "po": po, "pc": pc, "bs": bs, "be": be,
            "nparams": nparams if nparams is not None else cd.count_params(po, pc)}


# ---- JS / TS ----

def _js_body_after(cd, k):
    if cd.tx(k) == "{":
        return k
    if cd.tx(k) != ":":
        return None
    k += 1
    first, steps = True, 0
    while k < cd.N and steps < 200:
        t = cd.c[k]
        if t.kind == "op":
            if t.text == "{":
                if (first or cd.tx(k - 1) in ("|", "&", "<", ",", "(", ":", "=>")) and k in cd.m:
                    k = cd.m[k] + 1
                    first = False
                    continue
                return k
            if t.text in ("(", "[") and k in cd.m:
                k = cd.m[k] + 1
                first = False
                continue
            if t.text in (";", ",", ")", "]", "}", "="):
                return None
        k += 1
        first = False
        steps += 1
    return None


def _js_ctx_name(cd, s):
    p = s - 1
    if cd.tx(p) == "async":
        p -= 1
    if cd.tx(p) in ("=", ":"):
        q = p - 1
        if cd.kind(q) == "id" and cd.tx(q) not in _NON_OPERAND_KW:
            return cd.tx(q)
        if cd.kind(q) == "str":
            return cd.tx(q).strip("'\"")
        if cd.tx(p) == "=":
            for r in range(p - 1, max(-1, p - 25), -1):
                if cd.tx(r) in ("const", "let", "var") and cd.kind(r + 1) == "id":
                    return cd.tx(r + 1)
                if cd.tx(r) in (";", "{", "}"):
                    break
    return "<anonymous>"


def _is_class_or_interface_body(cd, b):
    k, steps = b - 1, 0
    while k >= 0 and steps < 40:
        t = cd.tx(k)
        if t in ("class", "interface"):
            return True
        if t in (")", "]") and k in cd.m:
            k = cd.m[k] - 1
            steps += 1
            continue
        if t in (";", "{", "}", "=", "=>", "(", "return"):
            return False
        k -= 1
        steps += 1
    return False


def _js_type_arrow(cd, po, enc):
    """True when `(...) =>` at po is a TS function *type*, not a function."""
    p = po - 1
    pt = cd.tx(p)
    if pt == "<":
        return True
    if pt == "=":
        k = p - 1
        if cd.tx(k) == ">":
            while k >= 0 and cd.tx(k) != "<" and p - k < 30:
                k -= 1
            k -= 1
        if cd.kind(k) == "id" and cd.tx(k - 1) == "type":
            return True
    if pt == ":":
        q = p - 1
        if cd.tx(q) == ")":
            return True
        e = enc[po]
        if e >= 0 and cd.tx(e) == "(":
            return True
        if e >= 0 and cd.tx(e) == "{" and _is_class_or_interface_body(cd, e):
            return True
        if cd.kind(q) == "id" and cd.tx(q - 1) in ("const", "let", "var", "readonly"):
            return True
        if cd.tx(q) == "?" and cd.kind(q - 1) == "id":
            return True
    return False


def _js_expr_end(cd, k):
    j, last, pending_q = k, k, 0
    while j < cd.N:
        t = cd.c[j]
        if j > k and t.nl and _operand_end(cd.c[j - 1]):
            cont = (t.kind == "op" and t.text not in _JS_NO_CONTINUE) or \
                   (t.kind == "id" and t.text in ("instanceof", "in", "as", "satisfies")) or \
                   (t.kind == "tmpl" and t.text.startswith("`"))
            if not cont:
                break
        if t.kind == "op":
            if t.text in ("(", "[", "{") and j in cd.m:
                last = cd.m[j]
                j = cd.m[j] + 1
                continue
            if t.text in (")", "]", "}", ",", ";"):
                break
            if t.text == "?":
                pending_q += 1
            elif t.text == ":":
                if pending_q == 0:
                    break
                pending_q -= 1
        last = j
        j += 1
    return last


def _js_units(cd):
    units, taken = [], set()
    enc = _enclosing(cd.c, cd.m)
    for i, t in enumerate(cd.c):
        if t.kind == "id" and t.text == "function" and cd.tx(i - 1) not in (".", "?."):
            j = i + 1
            if cd.tx(j) == "*":
                j += 1
            name = None
            if cd.kind(j) == "id":
                name = cd.tx(j)
                j += 1
            if cd.tx(j) == "<":
                j = cd.skip_angles(j)
            if cd.tx(j) != "(" or j not in cd.m:
                continue
            pc = cd.m[j]
            b = _js_body_after(cd, pc + 1)
            if b is None or b not in cd.m:
                continue
            taken.add(j)
            units.append(_unit(name or _js_ctx_name(cd, i), i, j, pc, b, cd.m[b], cd=cd))
        elif t.kind == "id" and t.text not in _JS_NOT_METHOD:
            p = cd.tx(i - 1)
            if p in (".", "?.", "function", "new", "extends", "implements"):
                continue
            if not (i == 0 or p in _JS_MEMBER_PREV or p in _JS_MODIFIERS or t.nl):
                continue
            j = i + 1
            if cd.tx(j) == "<":
                j = cd.skip_angles(j)
            if cd.tx(j) != "(" or j not in cd.m or j in taken:
                continue
            pc = cd.m[j]
            b = _js_body_after(cd, pc + 1)
            if b is None or b not in cd.m:
                continue
            taken.add(j)
            units.append(_unit(t.text, i, j, pc, b, cd.m[b], cd=cd))
        elif t.kind == "op" and t.text == "=>":
            if cd.kind(i - 1) == "id" and cd.tx(i - 1) not in _NON_OPERAND_KW:
                po = pc = start = i - 1
                nparams = 1
            else:
                pc = None
                if cd.tx(i - 1) == ")" and (i - 1) in cd.m:
                    pc = i - 1
                else:  # (params): ReturnType =>
                    k = i - 1
                    while k > i - 80 and k >= 0:
                        tk = cd.tx(k)
                        if tk in (")", "]", "}") and k in cd.m and not (tk == ")" and cd.tx(k + 1) == ":"):
                            k = cd.m[k] - 1
                            continue
                        if tk == ":" and cd.tx(k - 1) == ")" and (k - 1) in cd.m:
                            pc = k - 1
                            break
                        if tk in (";", "{", "}", "=", ",", "(", "[", "=>"):
                            break
                        k -= 1
                if pc is None:
                    continue
                po = cd.m[pc]
                start = po
                nparams = None
                if _js_type_arrow(cd, po, enc):
                    continue
            if cd.tx(i + 1) == "{" and (i + 1) in cd.m:
                bs, be = i + 1, cd.m[i + 1]
            else:
                bs, be = i + 1, _js_expr_end(cd, i + 1)
            name = _js_ctx_name(cd, start - (1 if cd.tx(start - 1) == "async" else 0))
            units.append(_unit(name, start, po, pc, bs, be, nparams=nparams, cd=cd))
    return units


# ---- Rust ----

def _rust_units(cd):
    units = []
    for i, t in enumerate(cd.c):
        if not (t.kind == "id" and t.text == "fn" and cd.kind(i + 1) == "id"):
            continue
        name, j = cd.tx(i + 1), i + 2
        if cd.tx(j) == "<":
            j = cd.skip_angles(j)
        if cd.tx(j) != "(" or j not in cd.m:
            continue
        pc, k, body = cd.m[j], cd.m[j] + 1, None
        while k < cd.N:
            tk = cd.tx(k)
            if tk in ("(", "[") and k in cd.m:
                k = cd.m[k] + 1
                continue
            if tk == "{":
                body = k
                break
            if tk in (";", "}"):
                break
            k += 1
        if body is not None and body in cd.m:
            units.append(_unit(name, i, j, pc, body, cd.m[body], cd=cd))
    return units


# ---- Go ----

def _go_units(cd):
    units = []
    for i, t in enumerate(cd.c):
        if not (t.kind == "id" and t.text == "func"):
            continue
        j, name = i + 1, None
        if cd.kind(j) == "id":
            name = cd.tx(j)
            j += 1
            if cd.tx(j) == "[" and j in cd.m:
                j = cd.m[j] + 1
        elif cd.tx(j) == "(" and j in cd.m:
            r = cd.m[j]
            if cd.kind(r + 1) == "id" and cd.tx(r + 2) in ("(", "["):
                recv = [cd.tx(x) for x in range(j + 1, r) if cd.kind(x) == "id"]
                name = (recv[-1] + "." if recv else "") + cd.tx(r + 1)
                j = r + 2
                if cd.tx(j) == "[" and j in cd.m:
                    j = cd.m[j] + 1
        if cd.tx(j) != "(" or j not in cd.m:
            continue
        pc, k, body = cd.m[j], cd.m[j] + 1, None
        while k < cd.N:
            tk = cd.c[k]
            if tk.text == "{" and tk.kind == "op":
                body = k
                break
            if tk.nl:
                break
            if tk.kind == "id" and tk.text in ("interface", "struct") and cd.tx(k + 1) == "{" \
                    and (k + 1) in cd.m:
                k = cd.m[k + 1] + 1
                continue
            if tk.text in ("(", "[") and k in cd.m:
                k = cd.m[k] + 1
                continue
            if tk.kind == "op" and tk.text in (",", ")", ";", "=", "]", "}", ":=", ":"):
                break
            k += 1
        if body is None or body not in cd.m:
            continue
        if name is None:
            p = cd.tx(i - 1)
            name = cd.tx(i - 2) if p in ("=", ":=") and cd.kind(i - 2) == "id" else "<anonymous>"
        units.append(_unit(name, i, j, pc, body, cd.m[body], cd=cd))
    return units


# ---- complexity over a unit ----

def _find_body(cd, j, lang, after=None):
    """First `{` that opens a control-structure body starting at token j."""
    seen = after is None
    k = j
    while k < cd.N and k - j < 3000:
        t = cd.c[k]
        if t.kind == "op":
            if t.text in ("(", "[") and k in cd.m:
                k = cd.m[k] + 1
                continue
            if t.text == "{":
                if k not in cd.m:
                    return None
                if not seen:
                    k = cd.m[k] + 1
                    continue
                e = cd.m[k]
                if lang == "go" and cd.tx(e + 1) == "{" and not cd.c[e + 1].nl:
                    k = e + 1  # composite literal in header: `range []int{1, 2} {`
                    continue
                return k
            if t.text in (";", "}") and not (lang == "go" and t.text == ";"):
                return None
            if after == "=" and t.text == "=":
                seen = True
        elif after == "in" and t.kind == "id" and t.text == "in":
            seen = True
        k += 1
    return None


def _rust_is_guard(cd, k):
    """`pat if cond => ...` match-arm guard (already counted as an arm)."""
    j = k + 1
    while j < cd.N and j - k < 500:
        x = cd.tx(j)
        if x in ("(", "[") and j in cd.m:
            j = cd.m[j] + 1
            continue
        if x == "=>":
            return True
        if x in ("{", ";", "}"):
            return False
        j += 1
    return False


def _control_marks(cd, idxs, lang):
    """brace index -> True (cognitive nesting) / False (structural only); do-while skips."""
    marks, kw_brace, skip_while, guards = {}, {}, set(), set()
    tx = cd.tx
    for k in idxs:
        t = cd.c[k]
        if t.kind != "id" or tx(k - 1) in (".", "?."):
            continue
        kw, b, cog = t.text, None, True
        if lang == "js":
            if kw in ("if", "for", "while", "switch", "catch", "with"):
                j = k + 1
                if kw == "for" and tx(j) == "await":
                    j += 1
                if tx(j) == "(" and j in cd.m:
                    if tx(cd.m[j] + 1) == "{":
                        b = cd.m[j] + 1
                elif kw == "catch" and tx(j) == "{":
                    b = j
            elif kw in ("do", "try", "finally", "else") and tx(k + 1) == "{":
                b = k + 1
                cog = kw not in ("try", "finally")
                if kw == "do" and b in cd.m:
                    skip_while.add(cd.m[b] + 1)
        elif lang == "rust":
            if kw == "if" and _rust_is_guard(cd, k):
                guards.add(k)
            elif kw in ("if", "while"):
                b = _find_body(cd, k + 1, lang, "=" if tx(k + 1) == "let" else None)
            elif kw == "for" and tx(k + 1) != "<":
                b = _find_body(cd, k + 1, lang, "in")
            elif kw == "match":
                b = _find_body(cd, k + 1, lang)
            elif kw in ("loop", "else", "unsafe") and tx(k + 1) == "{":
                b, cog = k + 1, kw != "unsafe"
        else:  # go
            if kw in ("if", "for", "switch", "select"):
                b = _find_body(cd, k + 1, lang)
            elif kw == "else" and tx(k + 1) == "{":
                b = k + 1
        if b is not None and tx(b) == "{":
            marks[b] = cog
            kw_brace[k] = b
    return marks, kw_brace, skip_while | guards


def _measure(cd, u, inner, lang):
    """Return (cc, cognitive, max_nesting) for unit u, skipping nested unit ranges in `inner`."""
    idxs, k = [], u["bs"]
    while k <= u["be"]:
        if k in inner:
            k = inner[k] + 1
            continue
        idxs.append(k)
        k += 1
    marks, kw_brace, skip_while = _control_marks(cd, idxs, lang)
    logical = _LOGICAL[lang]
    tx = cd.tx
    cc, cog, maxn = 1, 0, 0
    stack, cur_cog, cur_struct, seq = [], 0, 0, [None]
    for k in idxs:
        t = cd.c[k]
        x = t.text
        if t.kind == "op":
            if x == "{":
                flag = marks.get(k)
                stack.append(flag)
                if flag is not None:
                    cur_struct += 1
                    maxn = max(maxn, cur_struct)
                    if flag:
                        cur_cog += 1
                seq[-1] = None
            elif x == "}":
                if stack:
                    flag = stack.pop()
                    if flag is not None:
                        cur_struct -= 1
                        if flag:
                            cur_cog -= 1
                seq[-1] = None
            elif x in ("(", "["):
                seq.append(None)
            elif x in (")", "]"):
                if len(seq) > 1:
                    seq.pop()
            elif x in (";", ",", "=", ":=", "=>"):
                seq[-1] = None
            elif x in logical and _operand_end(cd.c[k - 1] if k else None):
                cc += 1
                if seq[-1] != x:
                    cog += 1
                    seq[-1] = x
            elif lang == "js" and x in ("&&=", "||=", "??="):
                cc += 1
            elif lang == "js" and x == "?" and tx(k + 1) not in (":", ")", ",", "=", ";", "]", "}", ""):
                cc += 1
                cog += 1 + cur_cog
            continue
        if t.kind != "id" or (k and tx(k - 1) in (".", "?.")):
            continue
        nxt = cd.c[k + 1] if k + 1 < cd.N else None
        if x == "if":
            if k in skip_while:  # Rust match-arm guard
                continue
            cc += 1
            cog += 1 if tx(k - 1) == "else" else 1 + cur_cog
        elif x == "else":
            if tx(k + 1) != "if":
                cog += 1
        elif lang == "js":
            if x in ("for", "do"):
                cc += 1
                cog += 1 + cur_cog
            elif x == "while":
                if k not in skip_while:
                    cc += 1
                    cog += 1 + cur_cog
            elif x == "switch":
                cog += 1 + cur_cog
            elif x == "case":
                cc += 1
            elif x == "catch":
                cc += 1
                cog += 1 + cur_cog
            elif x in ("break", "continue") and nxt is not None and nxt.kind == "id" and not nxt.nl:
                cog += 1
        elif lang == "rust":
            if x in ("while", "loop") or (x == "for" and tx(k + 1) != "<"):
                cc += 1
                cog += 1 + cur_cog
            elif x == "match":
                cog += 1 + cur_cog
                b = kw_brace.get(k)
                if b is not None:
                    arms, j = 0, b + 1
                    while j < cd.m[b]:
                        if tx(j) in ("(", "[", "{") and j in cd.m:
                            j = cd.m[j] + 1
                            continue
                        if tx(j) == "=>":
                            arms += 1
                        j += 1
                    cc += max(0, arms - 1)
            elif x in ("break", "continue") and nxt is not None and nxt.kind == "life":
                cog += 1
        else:  # go
            if x == "for":
                cc += 1
                cog += 1 + cur_cog
            elif x in ("switch", "select"):
                cog += 1 + cur_cog
            elif x == "case":
                cc += 1
            elif x == "goto":
                cog += 1
            elif x in ("break", "continue") and nxt is not None and nxt.kind == "id" and not nxt.nl:
                cog += 1
    return cc, cog, maxn


def _generated_reason(rel, src):
    base = os.path.basename(rel).lower()
    if base.endswith((".min.js", ".min.mjs", ".min.cjs", ".bundle.js", ".chunk.js",
                      ".d.ts", ".d.mts", ".d.cts")):
        return "minified/declaration"
    if base.endswith((".pb.go", ".pb.gw.go", "_generated.go", ".gen.go")) or base.startswith("zz_generated"):
        return "generated"
    head = src[:4000]
    if re.search(r"^// Code generated .* DO NOT EDIT\.$", head, re.M) or "@generated" in head[:1500]:
        return "generated"
    lines = src.split("\n")
    if lines and max(len(x) for x in lines) > 1500 and len(src) / max(1, len(lines)) > 300:
        return "minified"
    return None


_TEST_DIRS = {"tests", "test", "__tests__", "__mocks__", "spec", "e2e", "benches", "testdata",
              "cypress", "playwright"}


def is_test_file(rel):
    parts = re.split(r"[\\/]", rel)
    base = parts[-1].lower()
    if any(p.lower() in _TEST_DIRS for p in parts[:-1]):
        return True
    return bool(re.match(r"^test_.*\.py$", base) or re.search(r"_test\.(py|go)$", base)
                or re.search(r"\.(test|spec|e2e|cy|stories)\.[cm]?[jt]sx?$", base)
                or base in ("conftest.py",))


def _analyze_clike(path, rel, lang):
    try:
        with open(path, "rb") as fh:
            src = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return None
    if _generated_reason(rel, src):
        return {"file": rel, "skipped": "generated"}
    ext = os.path.splitext(path)[1].lower()
    try:
        toks, llang, _ = lex_file_source(src, ext, lang)
    except (LexError, RecursionError):
        return None
    code_rows, comment_rows, per_line = set(), set(), {}
    for t in toks:
        if t.kind == "comment":
            comment_rows.update(range(t.line, t.end + 1))
        elif not (t.kind == "jsxtext" and not t.text.strip()):
            code_rows.update(range(t.line, t.end + 1))
            per_line.setdefault(t.line, []).append(t.text)
    ncloc, comment = len(code_rows), len(comment_rows - code_rows)
    code = [t for t in toks if t.kind != "comment"]
    cd = _Code(code)
    units = {"js": _js_units, "rust": _rust_units, "go": _go_units}[llang](cd)
    funcs = []
    for u in units:
        inner = {}
        for v in units:
            if v is not u and u["bs"] <= v["start"] and v["be"] <= u["be"] and v["start"] not in inner:
                inner[v["start"]] = max(v["be"], v["bs"])
        inner.pop(u["start"], None)
        cc, cog, nest = _measure(cd, u, inner, llang)
        line = code[u["start"]].line
        end = code[u["be"]].end
        funcs.append({"name": u["name"], "line": line, "cc": cc, "cognitive": cog,
                      "params": u["nparams"], "length": end - line + 1, "max_nesting": nest})
    funcs.sort(key=lambda f: f["line"])
    norm = [(ln, " ".join(parts)) for ln, parts in sorted(per_line.items())]
    return {"file": rel, "ncloc": ncloc, "comment_lines": comment,
            "comment_density": round(comment / (ncloc + comment), 3) if (ncloc + comment) else 0.0,
            "functions": funcs, "_norm": norm}


def analyze_file(path, rel, lang=None):
    lang = lang or LANG_BY_EXT.get(os.path.splitext(path)[1].lower())
    if lang == "python":
        r = _analyze_python(path, rel)
    elif lang in ("js", "vue", "rust", "go"):
        r = _analyze_clike(path, rel, lang)
    else:
        return None
    if r and "skipped" not in r:
        r["lang"] = lang
        r["is_test"] = is_test_file(rel)
    return r


def duplication_density(files_src, normalised=None):
    """Fraction of normalised code lines that belong to a >=WINDOW-line block occurring >1 time.
    files_src: rel -> raw source lines (Python behaviour); normalised: rel -> [(lineno, text)]."""
    windows = {}
    per_file_lines = {}
    for rel, lines in files_src.items():
        norm = [(i + 1, l.strip()) for i, l in enumerate(lines)]
        norm = [(n, l) for n, l in norm if l and not l.startswith("#")]
        per_file_lines[rel] = norm
    for rel, norm in (normalised or {}).items():
        per_file_lines[rel] = [(n, l) for n, l in norm if l]
    for rel, norm in per_file_lines.items():
        for i in range(len(norm) - WINDOW + 1):
            block = tuple(l for _, l in norm[i:i + WINDOW])
            h = hashlib.sha1("\n".join(block).encode()).hexdigest()
            windows.setdefault(h, []).append((rel, i))
    dup_line_keys = set()
    total = 0
    for rel, norm in per_file_lines.items():
        total += len(norm)
    for h, occ in windows.items():
        if len(occ) > 1:
            for rel, i in occ:
                for j in range(i, i + WINDOW):
                    dup_line_keys.add((rel, j))
    dup = len(dup_line_keys)
    return (round(100 * dup / total, 2) if total else 0.0), dup, total


def walk(root, langs=None):
    if os.path.isfile(root):
        yield root
        return
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
        for f in sorted(fn):
            lang = LANG_BY_EXT.get(os.path.splitext(f)[1].lower())
            if lang and (not langs or lang in langs):
                yield os.path.join(dp, f)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--self-test"]:
        return self_test()
    root = args[0] if args and not args[0].startswith("-") else "."
    out = args[args.index("--json") + 1] if "--json" in args else None
    top = int(args[args.index("--top") + 1]) if "--top" in args else 15
    langs = None
    if "--lang" in args:
        raw = args[args.index("--lang") + 1] if args.index("--lang") + 1 < len(args) else ""
        langs = set()
        for x in raw.split(","):
            if x.strip().lower() not in LANG_ALIASES:
                print(f"unknown --lang '{x}'; use one of: python, js, vue, rust, go")
                return 2
            langs.add(LANG_ALIASES[x.strip().lower()])
    single = os.path.isfile(root)
    files, files_src, normalised, skipped = [], {}, {}, 0
    for p in walk(root, langs):
        rel = os.path.relpath(p, root if os.path.isdir(root) else os.path.dirname(root) or ".")
        forced = next(iter(langs)) if (single and langs and len(langs) == 1) else None
        r = analyze_file(p, rel, forced)
        if not r:
            continue
        if "skipped" in r:
            skipped += 1
            continue
        files.append(r)
        if "_norm" in r:
            normalised[rel] = r.pop("_norm")
        else:
            try:
                files_src[rel] = open(p, encoding="utf-8", errors="replace").read().splitlines()
            except OSError:
                pass
    dup_pct, dup_lines, total_norm = duplication_density(files_src, normalised)
    allfuncs = [dict(f, file=fr["file"], is_test=fr.get("is_test", False))
                for fr in files for f in fr["functions"]]
    ncloc = sum(f["ncloc"] for f in files)
    comments = sum(f["comment_lines"] for f in files)
    by_lang = {}
    for f in files:
        by_lang[f["lang"]] = by_lang.get(f["lang"], 0) + 1
    rollup = {
        "files": len(files), "ncloc": ncloc,
        "comment_density": round(comments / (ncloc + comments), 3) if (ncloc + comments) else 0.0,
        "functions": len(allfuncs),
        "cc_warn": sum(1 for f in allfuncs if f["cc"] > CC_WARN),
        "cc_high": sum(1 for f in allfuncs if f["cc"] > CC_HIGH),
        "cognitive_high": sum(1 for f in allfuncs if f["cognitive"] > COG_HIGH),
        "long_functions": sum(1 for f in allfuncs if f["length"] > 60),
        "many_params": sum(1 for f in allfuncs if f["params"] > 5),
        "deep_nesting": sum(1 for f in allfuncs if f["max_nesting"] > 4),
        "duplication_pct": dup_pct, "duplicated_lines": dup_lines,
        "languages": by_lang,
        "test_files": sum(1 for f in files if f.get("is_test")),
        "test_ncloc": sum(f["ncloc"] for f in files if f.get("is_test")),
        "skipped_generated": skipped,
    }
    hotspots = sorted(allfuncs, key=lambda f: (f["cognitive"], f["cc"]), reverse=True)[:top]
    print(f"files={rollup['files']} ncloc={ncloc} functions={rollup['functions']} "
          f"duplication={dup_pct}% comment_density={rollup['comment_density']}")
    print(f"complexity: cc>{CC_WARN}={rollup['cc_warn']} cc>{CC_HIGH}={rollup['cc_high']} "
          f"cognitive>{COG_HIGH}={rollup['cognitive_high']} long_funcs={rollup['long_functions']} "
          f"many_params={rollup['many_params']} deep_nesting={rollup['deep_nesting']}")
    print("languages: " + (" ".join(f"{k}={v}" for k, v in sorted(by_lang.items())) or "none")
          + f"  test_files={rollup['test_files']} skipped_generated={skipped}")
    print("top complexity hotspots (cognitive / cyclomatic):")
    for f in hotspots:
        if f["cognitive"] >= COG_WARN or f["cc"] >= CC_WARN:
            print(f"  {f['file']}:{f['line']} {f['name']}  cog={f['cognitive']} cc={f['cc']} "
                  f"len={f['length']} params={f['params']} nest={f['max_nesting']}"
                  + ("  [test]" if f.get("is_test") else ""))
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump({"rollup": rollup, "hotspots": hotspots, "files": files}, open(out, "w"), indent=2)
        print("wrote", out)
    return 0


# =============================== self-test ===============================

_ST_JS = r"""// comment with fake if && || for while
/* block if (x) { && } */
function simple(x) { return x + 1; }
function complexFn(items, flag) {
  let total = 0;
  for (const it of items) {
    if (it && flag) {
      for (const j of it) {
        if (j > 0) { total += j; }
      }
    }
  }
  return total;
}
function tricky(a, b, c) {
  const s = `if (${a ? b : c}) && ${`nested ${b}`} || while`;
  const r = /if|for\/&&[/]||/g;
  const d = a / b / c;
  const q = "for ( && || \" while";
  return s + r + d + q;
}
const add = (a, b) => a + b;
class K extends Base {
  get size() { return this.n; }
  static method(a) {
    switch (a) { case 1: return 1; case 2: return 2; default: return 0; }
  }
  loop(i) {
    do { i++; } while (i < 3);
    try { f(); } catch (e) { g(); }
    return i ?? 0;
  }
}
items.map(x => x * 2);
"""
_ST_TS = r"""export async function load<T>(a: Map<string, T>, b?: number): Promise<T | undefined> {
  type Fn = (x: number) => void;
  const cb: (x: number) => void = (x) => { if (x) { return; } };
  return a.size > 0 ? undefined : undefined;
}
interface I { m(a: string, b: number): void; cb: (x: number) => void }
export const handler = async (req: Request): Promise<Response> => {
  if (!req.ok || req.redirected) { throw new Error("x"); }
  return new Response(null);
};
"""
_ST_JSX = r"""export function App({ items, user }) {
  return (
    <ul className="list" data-x='a && b'>
      {items.length > 0 && items.map(i => <li key={i}>Don't // stop {i} https://e.com</li>)}
      <>{user ? <b>hi</b> : null}</>
    </ul>
  );
}
"""
_ST_RS = r"""//! crate doc if && ||
/// doc comment with if && ||
fn simple(x: i32) -> i32 { x + 1 }
/* outer /* nested { if */ still comment && */
fn complex<'a>(items: &'a [Vec<i32>], flag: bool) -> i32 {
    let s = r#"if "quoted" && || { "#;
    let b = b"bytes {";
    let c = '{';
    let mut total = 0;
    for it in items {
        if !it.is_empty() && flag {
            for j in it.iter() {
                match *j {
                    0 => {}
                    n if n > 0 => total += n,
                    _ => {}
                }
            }
        }
    }
    let _ = (s, b, c);
    total
}
struct Foo;
impl Foo {
    fn method(&self) -> Option<u8> {
        let v = self.get()?;
        if v > 1 { Some(v) } else { None }
    }
}
trait T { fn decl(&self); fn dflt(&self) -> bool { true } }
"""
_ST_GO = r"""package main

import "fmt"

// Simple doc if && ||
func simple(x int) int { return x + 1 }

func complex(items [][]int, flag bool) int {
	total := 0
	s := `raw if && || {
	multi`
	r := '{'
	for _, it := range items {
		if len(it) > 0 && flag {
			for _, j := range it {
				switch {
				case j > 0:
					total += j
				case j < 0:
				default:
				}
			}
		}
	}
	_, _ = s, r
	return total
}

type T struct{}

func (t *T) Method(a, b int) (int, error) {
	f := func(x int) bool { return x > 0 }
	if f(a) {
		return 1, nil
	}
	fmt.Println(b)
	return 0, nil
}

type H struct {
	F func(int) error
	G int
}
"""
_ST_VUE = """<template>
  <div v-if="a && b || c">{{ x ? 1 : 2 }}</div>
</template>

<script setup lang="ts">
const props = defineProps<{ a: boolean }>()
function toggle(v: boolean) {
  if (v) { return 1 }
  return 0
}
</script>

<style scoped>
.a { color: red; }
</style>
"""


def self_test():
    import tempfile
    code = (
        "def simple(x):\n"
        "    return x + 1\n"
        "\n"
        "def complex_fn(items, flag):\n"
        "    total = 0\n"
        "    for it in items:            # +1 cc, cog +1\n"
        "        if it and flag:         # +1 cc (if) +1 cc (bool) , cog nested\n"
        "            for j in it:        # nested\n"
        "                if j > 0:\n"
        "                    total += j\n"
        "    return total\n"
    )
    d = tempfile.mkdtemp()
    open(os.path.join(d, "m.py"), "w").write(code)
    r = analyze_file(os.path.join(d, "m.py"), "m.py")
    fns = {f["name"]: f for f in r["functions"]}
    ok = (fns["simple"]["cc"] == 1 and fns["simple"]["cognitive"] == 0
          and fns["complex_fn"]["cc"] >= 5 and fns["complex_fn"]["cognitive"] >= 6
          and fns["complex_fn"]["max_nesting"] >= 3)
    # duplication: two identical blocks
    dup_src = {"a.py": (["def f():"] + [f"    x{i} = {i}" for i in range(8)]),
               "b.py": (["def g():"] + [f"    x{i} = {i}" for i in range(8)])}
    pct, dup, tot = duplication_density(dup_src)
    ok = ok and pct > 0 and dup > 0
    print(f"  [python] simple cc={fns['simple']['cc']} cog={fns['simple']['cognitive']}")
    print(f"  [python] complex cc={fns['complex_fn']['cc']} cog={fns['complex_fn']['cognitive']} "
          f"nest={fns['complex_fn']['max_nesting']}")
    print(f"  [python] duplication pct={pct} dup_lines={dup}")

    failures = []

    def check(label, fname, src, expect):
        nonlocal ok
        p = os.path.join(d, fname)
        with open(p, "w") as fh:
            fh.write(src)
        res = analyze_file(p, fname)
        got = {}
        for f in (res or {}).get("functions", []):
            got.setdefault(f["name"], f)
        for name, want in expect.items():
            f = got.get(name)
            if want is None:
                good = f is None
                desc = "absent" if good else "unexpectedly present"
            else:
                good = f is not None and all(f[k] == v for k, v in want.items())
                desc = ("missing" if f is None else
                        " ".join(f"{k}={f[k]}" for k in ("line", "cc", "cognitive", "params",
                                                           "max_nesting", "length")))
            print(f"  [{label}] {name}: {desc} {'ok' if good else 'FAIL want ' + str(want)}")
            if not good:
                ok = False
                failures.append((label, name))
        return res

    check("js", "s.js", _ST_JS, {
        "simple": {"cc": 1, "cognitive": 0, "params": 1, "line": 3},
        "complexFn": {"cc": 6, "cognitive": 11, "max_nesting": 4, "params": 2, "length": 11},
        "tricky": {"cc": 2, "cognitive": 1, "params": 3},
        "add": {"cc": 1, "params": 2},
        "size": {"cc": 1, "params": 0},
        "method": {"cc": 3, "cognitive": 1, "max_nesting": 1},
        "loop": {"cc": 4, "cognitive": 3, "max_nesting": 1},
        "<anonymous>": {"cc": 1, "params": 1},
        "Base": None,
    })
    check("ts", "s.ts", _ST_TS, {
        "load": {"cc": 2, "cognitive": 1, "params": 2, "line": 1},
        "cb": {"cc": 2, "cognitive": 1, "params": 1},
        "handler": {"cc": 3, "cognitive": 2, "params": 1, "line": 7},
        "Fn": None, "m": None,
    })
    res = check("jsx", "s.jsx", _ST_JSX, {
        "App": {"cc": 3, "cognitive": 2, "params": 1, "length": 8},
        "<anonymous>": {"cc": 1, "params": 1, "line": 4},
    })
    ok = ok and res is not None and res["ncloc"] == 8
    check("rust", "s.rs", _ST_RS, {
        "simple": {"cc": 1, "cognitive": 0, "params": 1, "line": 3},
        "complex": {"cc": 7, "cognitive": 11, "max_nesting": 4, "params": 2, "line": 5},
        "method": {"cc": 2, "cognitive": 2, "params": 1},
        "decl": None,
        "dflt": {"cc": 1},
    })
    check("go", "s.go", _ST_GO, {
        "simple": {"cc": 1, "cognitive": 0, "params": 1, "line": 6},
        "complex": {"cc": 7, "cognitive": 11, "max_nesting": 4, "params": 2, "line": 8},
        "T.Method": {"cc": 2, "cognitive": 1, "params": 2},
        "f": {"cc": 1, "params": 1},
    })
    res = check("vue", "s.vue", _ST_VUE, {
        "toggle": {"cc": 2, "cognitive": 1, "params": 1, "line": 7, "length": 4},
    })
    ok = ok and res is not None and res["ncloc"] == 5
    # duplication over token lines (comments/whitespace differences ignored)
    body = [f"  const v{i} = compute({i}, 'k');" for i in range(8)]
    for n, extra in (("d1.ts", "// header one\n"), ("d2.ts", "/* other header */\n")):
        open(os.path.join(d, n), "w").write(extra + "export function f() {\n" + "\n".join(body) + "\n}\n")
    norm = {n: analyze_file(os.path.join(d, n), n)["_norm"] for n in ("d1.ts", "d2.ts")}
    pct2, dup2, _ = duplication_density({}, norm)
    print(f"  [ts] duplication pct={pct2} dup_lines={dup2}")
    ok = ok and dup2 >= 2 * WINDOW
    # generated / test detection
    gen = _generated_reason("x.go", "// Code generated by protoc-gen-go. DO NOT EDIT.\npackage x\n")
    ok = ok and gen == "generated" and _generated_reason("a.min.js", "") and not _generated_reason("a.ts", "x")
    ok = ok and is_test_file("pkg/a_test.go") and is_test_file("src/a.spec.ts") \
        and is_test_file("src/__tests__/a.tsx") and is_test_file("tests/it.rs") and not is_test_file("src/a.ts")
    # lexer edge cases: lifetimes vs chars, nested comments, regex vs division, unterminated (strict)
    rk = [t.kind for t in lex("fn f<'a>(x: &'a str) -> char { 'x' }", "rust")]
    ok = ok and rk.count("life") == 2 and rk.count("char") == 1
    ok = ok and [t.kind for t in lex("a = b / c / d", "js")].count("regex") == 0
    ok = ok and [t.kind for t in lex("x = /=+/.test(s)", "js")].count("regex") == 1
    try:
        lex("let s = `abc", "js", strict=True)
        ok = False
    except LexError:
        pass
    print("self-test:", "PASS" if ok else f"FAIL {failures}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
