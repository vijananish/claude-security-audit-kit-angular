#!/usr/bin/env python3
"""Prove that a documentation edit did not change code behaviour (Python, JS/TS, Vue, Rust, Go).

Computes a SHA-256 per file of its code with documentation removed:
  .py                       AST with docstrings removed, without line/column info (comments are
                            not part of the AST)
  .js .jsx .mjs .cjs .ts .tsx .mts .cts
                            token stream without comments (JSDoc, //, /* */); string, template and
                            regex contents kept exactly; whitespace normalised, but line breaks
                            between tokens are kept (automatic semicolon insertion depends on them);
                            JSX text normalised the way the JSX compiler does; `{/* */}` comment
                            containers dropped
  .vue                      <script> blocks as above + template/style text with <!-- --> comments
                            removed and whitespace collapsed
  .rs                       token stream without comments (incl. nested /* */, ///, //!, /** */)
  .go                       token stream without comments, with Go's automatic semicolons made
                            explicit, imports sorted and number-literal case normalised, so a
                            `gofmt` run (whitespace, alignment, import order) leaves it unchanged
Compiler-relevant comments are KEPT as code: Go //go:build //go:embed //go:generate //export //line
// +build; JS /*#__PURE__*/ @jsx pragmas, webpack/vite magic comments, @ts-ignore/@ts-expect-error.
Comment and docstring edits leave the fingerprint unchanged; any change to code changes it. Prints
only file names and hashes - never file content.

  python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --save  security-reports/docs/fingerprints.json a.py b.ts c.go
  python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --verify security-reports/docs/fingerprints.json
  python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --self-test
  (optional: --lang python|js|vue|rust|go after --save forces the language for files with other
   extensions; it is recorded in the store as "<lang>:<sha256>")

Exit codes: 0 = all unchanged, 1 = at least one file's code changed, 2 = usage or parse error.
"""
import ast
import hashlib
import json
import os
import re
import sys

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


def _strip_docstrings(tree: ast.AST) -> ast.AST:
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
    return tree


def _py_fingerprint(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    dumped = ast.dump(_strip_docstrings(tree), annotate_fields=True, include_attributes=False)
    return hashlib.sha256(dumped.encode()).hexdigest()


_GO_DIRECTIVE = re.compile(r"^//(go:|export |line |extern |\s*\+build\b)")
_JS_DIRECTIVE = re.compile(r"[#@]__PURE__|@__NO_SIDE_EFFECTS__|@jsx|webpack[A-Z]|@vite-ignore|@ts-(ignore|expect-error|nocheck)")
_GO_ASI_KW = {"break", "continue", "fallthrough", "return"}


def _clean_jsx_text(value):
    """Babel's cleanJSXElementLiteralChild: what the JSX compiler actually renders."""
    lines = re.split(r"\r\n|\n|\r", value)
    last_non_empty = max((i for i, l in enumerate(lines) if re.search(r"[^ \t]", l)), default=-1)
    out = []
    for i, line in enumerate(lines):
        t = line.replace("\t", " ")
        if i != 0:
            t = t.lstrip(" ")
        if i != len(lines) - 1:
            t = t.rstrip(" ")
        if t:
            if i != last_non_empty:
                t += " "
            out.append(t)
    return "".join(out)


def _go_num(text):
    if text[:2] in ("0X", "0B", "0O"):
        text = text[0] + text[1].lower() + text[2:]
    if text[:2] == "0x":
        return text.replace("P", "p")
    return text.replace("E", "e")


def _stream(toks, lang):
    """Comment-free canonical token list [(kind, text)] for a C-like language."""
    out = []
    keep = []
    for t in toks:
        if t.kind == "comment":
            body = t.text.strip()
            if (lang == "go" and _GO_DIRECTIVE.match(body)) or (lang == "js" and _JS_DIRECTIVE.search(body)):
                keep.append(Tok("directive", body, t.line, t.end, True))
            continue
        keep.append(t)
    if lang == "js":
        # drop empty JSX expression containers ({/* comment */}) and merge adjacent JSX text
        cleaned = []
        i = 0
        while i < len(keep):
            t = keep[i]
            if t.kind == "op" and t.text == "{" and i + 1 < len(keep) and keep[i + 1].kind == "op" \
                    and keep[i + 1].text == "}" and cleaned and cleaned[-1].kind in ("jsx", "jsxtext"):
                i += 2
                continue
            if t.kind == "jsxtext" and cleaned and cleaned[-1].kind == "jsxtext":
                prev = cleaned.pop()
                t = Tok("jsxtext", prev.text + t.text, prev.line, t.end, prev.nl)
            cleaned.append(t)
            i += 1
        for n, t in enumerate(cleaned):
            if t.kind == "jsxtext":
                v = _clean_jsx_text(t.text)
                if v:
                    out.append(("jsxtext", v))
                continue
            if n and t.nl and t.kind not in ("jsx",) and cleaned[n - 1].kind not in ("jsx", "jsxtext"):
                out.append(("nl", ""))
            out.append((t.kind, t.text))
        return out
    if lang == "rust":
        return [(t.kind, t.text) for t in keep]
    # go: make automatic semicolons explicit, then line breaks no longer matter
    seq = []
    for n, t in enumerate(keep):
        seq.append(("num", _go_num(t.text)) if t.kind == "num" else (t.kind, t.text))
        nxt = keep[n + 1] if n + 1 < len(keep) else None
        if nxt is None or nxt.nl:
            if (t.kind == "id" and (t.text not in _GO_KEYWORDS or t.text in _GO_ASI_KW)) \
                    or t.kind in ("num", "str", "char") \
                    or (t.kind == "op" and t.text in ("++", "--", ")", "]", "}")):
                seq.append(("op", ";"))
    # a semicolon before a closing ) or } is optional (gofmt drops it)
    seq = [x for n, x in enumerate(seq)
           if not (x == ("op", ";") and n + 1 < len(seq) and seq[n + 1] in (("op", ")"), ("op", "}")))]
    # import groups: order is irrelevant and gofmt sorts them
    res, n = [], 0
    while n < len(seq):
        if seq[n] == ("id", "import") and n + 1 < len(seq) and seq[n + 1] == ("op", "("):
            j = n + 2
            while j < len(seq) and seq[j] != ("op", ")"):
                j += 1
            specs, cur = [], []
            for x in seq[n + 2:j]:
                if x == ("op", ";"):
                    if cur:
                        specs.append(tuple(cur))
                    cur = []
                else:
                    cur.append(x)
            if cur:
                specs.append(tuple(cur))
            res.append(seq[n])
            res.append(seq[n + 1])
            for sp in sorted(set(specs), key=lambda s: (s[-1][1], s)):
                res.extend(sp)
                res.append(("op", ";"))
            n = j
            continue
        res.append(seq[n])
        n += 1
    return res


_GO_KEYWORDS = {"break", "default", "func", "interface", "select", "case", "defer", "go", "map",
                "struct", "chan", "else", "goto", "package", "switch", "const", "fallthrough", "if",
                "range", "type", "continue", "for", "import", "return", "var"}


def _clike_digest(src, ext, lang=None):
    toks, llang, rest = lex_file_source(src, ext, lang, strict=True)
    parts = ["%s\x1f%s" % kv for kv in _stream(toks, llang)]
    if rest is not None:  # Vue template / style
        other = re.sub(r"<!--.*?-->", "", rest, flags=re.S)
        parts.append("\x1dVUE-REST\x1f" + re.sub(r"\s+", " ", other).strip())
    return hashlib.sha256("\x1e".join(parts).encode("utf-8")).hexdigest()


def fingerprint(path: str, lang: str = None) -> str:
    ext = os.path.splitext(path)[1].lower()
    lang = lang or LANG_BY_EXT.get(ext)
    if lang == "python":
        return _py_fingerprint(path)
    if lang not in ("js", "vue", "rust", "go"):
        raise ValueError("unsupported language")
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    return _clike_digest(src, ext, lang)


def _parse_stored(value):
    if ":" in value:
        lang, digest = value.split(":", 1)
        return lang, digest
    return None, value


_PARSE_ERRORS = (SyntaxError, OSError, ValueError, UnicodeDecodeError, RecursionError)


def main() -> int:
    args = sys.argv[1:]
    if args[:1] == ["--self-test"]:
        return self_test()
    forced = None
    if "--lang" in args:
        k = args.index("--lang")
        forced = LANG_ALIASES.get(args[k + 1].lower()) if k + 1 < len(args) else None
        if forced is None:
            print("unknown --lang; use one of: python, js, vue, rust, go")
            return 2
        args = args[:k] + args[k + 2:]
    if len(args) < 2 or args[0] not in ("--save", "--verify"):
        print(__doc__.strip().splitlines()[0])
        print("usage: --save <store.json> <file>... [--lang L] | --verify <store.json> | --self-test")
        return 2
    mode, store = args[0], args[1]
    if mode == "--save":
        def supported(f):
            return forced is not None or LANG_BY_EXT.get(os.path.splitext(f)[1].lower()) is not None
        files = [f for f in args[2:] if supported(f)]
        skipped = [f for f in args[2:] if not supported(f)]
        out = {}
        for f in files:
            try:
                digest = fingerprint(f, forced)
            except _PARSE_ERRORS as exc:
                print(f"cannot fingerprint {f}: {type(exc).__name__}")
                return 2
            out[f] = f"{forced}:{digest}" if forced else digest
        os.makedirs(os.path.dirname(store) or ".", exist_ok=True)
        with open(store, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
        print(f"saved {len(out)} fingerprint(s) to {store}")
        for f in skipped:
            print(f"skipped (unsupported language, cannot verify): {f}")
        return 0
    try:
        saved = json.load(open(store, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"cannot read {store}: {type(exc).__name__}")
        return 2
    changed = 0
    for f, stored in saved.items():
        lang, digest = _parse_stored(stored)
        try:
            now = fingerprint(f, lang)
        except _PARSE_ERRORS as exc:
            print(f"CHANGED  {f} (now unparseable: {type(exc).__name__})")
            changed += 1
            continue
        if now == digest:
            print(f"OK       {f} (only docstrings/comments differ, if anything)")
        else:
            print(f"CHANGED  {f} (code changed - revert the non-documentation part)")
            changed += 1
    return 1 if changed else 0


# =============================== self-test ===============================
# Each case: (file name, original, doc-only edits that must keep the hash, code edits that must change it)
_CASES = [
    ("a.py",
     'def f(x):\n    """Doc."""\n    return x + 1  # c\n',
     ['def f(x):\n    """New doc, longer."""\n    # added comment\n    return x + 1\n'],
     ['def f(x):\n    """Doc."""\n    return x + 2\n']),
    ("a.ts",
     'export function f(a: number): string {\n  const s = `v=${a} // not a comment`;\n'
     '  const r = /\\/\\*x/g;\n  return s + "/* kept */" + r;\n}\n',
     ['/**\n * JSDoc added.\n * @param a value\n */\nexport function f(a: number): string { // trailing\n'
      '  const s = `v=${a} // not a comment`; /* inline */\n  const r = /\\/\\*x/g;\n'
      '  return s + "/* kept */" + r;\n}\n',
      'export   function f(a: number):  string {\n\tconst s = `v=${a} // not a comment`;\n'
      '\tconst r = /\\/\\*x/g;\n\treturn s + "/* kept */" + r;\n}\n'],
     ['export function f(a: number): string {\n  const s = `v=${a} // NOT a comment`;\n'
      '  const r = /\\/\\*x/g;\n  return s + "/* kept */" + r;\n}\n',
      'export function f(a: number): string {\n  const s = `v=${a} // not a comment`;\n'
      '  const r = /\\/\\*x/gi;\n  return s + "/* kept */" + r;\n}\n',
      'export function f(a: number): string {\n  const s = `v=${a} // not a comment`;\n'
      '  const r = /\\/\\*x/g;\n  return\n  s + "/* kept */" + r;\n}\n',
      '/*#__PURE__*/ export function f(a: number): string {\n  const s = `v=${a} // not a comment`;\n'
      '  const r = /\\/\\*x/g;\n  return s + "/* kept */" + r;\n}\n']),
    ("a.jsx",
     'export const A = ({ n }) => (\n  <div className="x">\n    Hello {n} world\n    <b>bold</b>\n  </div>\n);\n',
     ['// comment\nexport const A = ({ n }) => (\n  <div className="x">\n    {/* JSX comment */}\n'
      '    Hello {n} world\n    <b>bold</b>\n  </div>\n);\n'],
     ['export const A = ({ n }) => (\n  <div className="x">\n    Hello {n} World\n    <b>bold</b>\n  </div>\n);\n',
      'export const A = ({ n }) => (\n  <div className="y">\n    Hello {n} world\n    <b>bold</b>\n  </div>\n);\n']),
    ("a.vue",
     '<template>\n  <p>{{ msg }}</p>\n</template>\n<script setup>\nconst msg = "hi"\n</script>\n',
     ['<template>\n  <!-- doc -->\n  <p>{{ msg }}</p>\n</template>\n<script setup>\n// doc\nconst msg = "hi"\n</script>\n'],
     ['<template>\n  <p>{{ msg }}!</p>\n</template>\n<script setup>\nconst msg = "hi"\n</script>\n',
      '<template>\n  <p>{{ msg }}</p>\n</template>\n<script setup>\nconst msg = "ho"\n</script>\n']),
    ("a.rs",
     'fn f<\'a>(x: &\'a str) -> usize {\n    let s = r#"// not "comment""#;\n    let c = \'/\';\n'
     '    x.len() + s.len() + (c as usize)\n}\n',
     ['/// Doc comment.\n/// More.\nfn f<\'a>(x: &\'a str) -> usize {\n    /* outer /* nested */ still */\n'
      '    let s = r#"// not "comment""#; // trailing\n    let c = \'/\';\n'
      '    x.len() + s.len() + (c as usize)\n}\n'],
     ['fn f<\'a>(x: &\'a str) -> usize {\n    let s = r#"// not "Comment""#;\n    let c = \'/\';\n'
      '    x.len() + s.len() + (c as usize)\n}\n',
      'fn f<\'a>(x: &\'a str) -> usize {\n    let s = r#"// not "comment""#;\n    let c = \'/\';\n'
      '    x.len() - s.len() + (c as usize)\n}\n']),
    ("a.go",
     'package main\n\nimport (\n\t"fmt"\n\t"os"\n)\n\nfunc f(x int) int {\n\ts := `raw // x`\n'
     '\tfmt.Println(s, os.Args, 0X1F)\n\treturn x + 1\n}\n',
     ['// Package main doc.\npackage main\n\nimport (\n\t"os"\n\t"fmt"\n)\n\n// f doc.\nfunc f(x int) int {\n'
      '\ts := `raw // x` // c\n\tfmt.Println(s, os.Args, 0x1F)\n\treturn x + 1;\n}\n',
      'package main\nimport ("fmt"; "os")\nfunc f(x int) int { s := `raw // x`; fmt.Println(s, os.Args, 0X1F); '
      'return x + 1 }\n'],
     ['package main\n\nimport (\n\t"fmt"\n\t"os"\n)\n\nfunc f(x int) int {\n\ts := `raw // y`\n'
      '\tfmt.Println(s, os.Args, 0X1F)\n\treturn x + 1\n}\n',
      'package main\n\nimport (\n\t"fmt"\n\t"os"\n)\n\n//go:noinline\nfunc f(x int) int {\n\ts := `raw // x`\n'
      '\tfmt.Println(s, os.Args, 0X1F)\n\treturn x + 1\n}\n']),
]


def self_test():
    import tempfile
    d = tempfile.mkdtemp()
    ok = True
    for name, base, same, diff in _CASES:
        p = os.path.join(d, name)

        def fp(text):
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text)
            return fingerprint(p)
        h0 = fp(base)
        same_ok = [fp(t) == h0 for t in same]
        diff_ok = [fp(t) != h0 for t in diff]
        good = all(same_ok) and all(diff_ok)
        ok = ok and good
        print(f"  {name}: doc-only edits unchanged {sum(same_ok)}/{len(same)}, "
              f"code edits detected {sum(diff_ok)}/{len(diff)} {'ok' if good else 'FAIL'}")
    # CLI round trip: save -> doc edit -> verify 0; code edit -> verify 1; parse error -> 2
    p = os.path.join(d, "r.go")
    store = os.path.join(d, "fp.json")
    open(p, "w").write("package x\n\nfunc g() int { return 1 }\n")
    argv = sys.argv
    try:
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sys.argv = ["x", "--save", store, p, os.path.join(d, "notes.txt")]
            r_save = main()
            open(p, "w").write("package x\n\n// g doc.\nfunc g() int { return 1 }\n")
            sys.argv = ["x", "--verify", store]
            r_ok = main()
            open(p, "w").write("package x\n\nfunc g() int { return 2 }\n")
            r_changed = main()
            open(p, "w").write("package x\n\nfunc g() int { return `1 }\n")
            r_broken = main()
            sys.argv = ["x", "--save", store, p]
            r_err = main()
    finally:
        sys.argv = argv
    cli = (r_save, r_ok, r_changed, r_broken, r_err) == (0, 0, 1, 1, 2)
    print(f"  cli exit codes save/ok/changed/unparseable/save-error = "
          f"{r_save}/{r_ok}/{r_changed}/{r_broken}/{r_err} {'ok' if cli else 'FAIL'}")
    ok = ok and cli
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
