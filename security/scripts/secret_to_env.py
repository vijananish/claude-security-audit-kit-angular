#!/usr/bin/env python3
"""Replace a hardcoded secret with an environment-variable reference — without
ever printing the secret. Used by /fix (requires human approval).

  python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR_NAME> [--dry-run]
  python3 security/scripts/secret_to_env.py --self-test

  .py                        -> os.environ["NAME"]   (adds `import os` if missing)
  .ts .tsx .js .jsx .mjs .cjs .mts .cts
                             -> process.env.NAME     (server-side code only; refuses browser code:
                                .vue files, 'use client' modules, src/components/, src/pages/
                                (except pages/api/), Angular *.component.ts and src/environments/,
                                public/ and static/ dirs, and NEXT_PUBLIC_/VITE_/NUXT_PUBLIC_/
                                REACT_APP_/PUBLIC_/EXPO_PUBLIC_/GATSBY_ names, which are inlined
                                into the client bundle)
  .rs                        -> std::env::var("NAME").expect("NAME must be set")
                                (refuses `const` / `static` items: they need a compile-time value)
  .go                        -> os.Getenv("NAME")    (adds "os" to the imports if missing;
                                refuses `const` declarations)
  .yml/.yaml/.env-like/.ini  -> ${NAME}
  .toml/.json/.cfg/others    -> refuses (edit manually with the redacted view)

Prints a MASKED before/after of the changed line. Remember: the old value is still
in git history -> it must be ROTATED.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secret_patterns import RULES, _looks_placeholder, redact  # noqa: E402

JS_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts")
CLIENT_PREFIXES = ("NEXT_PUBLIC_", "VITE_", "NUXT_PUBLIC_", "REACT_APP_", "PUBLIC_", "EXPO_PUBLIC_",
                   "GATSBY_", "VUE_APP_", "NG_APP_")


def _client_side_reason(path, text, name):
    """Why this JS/TS/Vue file is (probably) shipped to the browser, or None."""
    p = "/" + os.path.abspath(path).replace("\\", "/").lower()
    ext = os.path.splitext(p)[1]
    if ext == ".vue":
        return "Vue single-file components are compiled into the browser bundle"
    if name.startswith(CLIENT_PREFIXES):
        return f"variables named {name.split('_')[0]}_* are inlined into the client bundle at build time"
    head = re.sub(r"^\s*(//[^\n]*\n|/\*.*?\*/\s*)*", "", text, flags=re.S)
    if re.match(r"""\s*(['"])use client\1""", head):
        return "'use client' modules run in the browser"
    if "/pages/api/" not in p and any(s in p for s in ("/src/components/", "/src/pages/")):
        return "files under src/components or src/pages are bundled for the browser"
    if p.endswith((".component.ts", ".component.js")) or "/src/environments/" in p:
        return "Angular components and src/environments files are compiled into the browser bundle"
    if any(s in p for s in ("/public/", "/static/")):
        return "files under public/ or static/ are served to the browser as-is"
    return None


def _in_go_const(lines, idx):
    if re.match(r"^\s*const\b", lines[idx]):
        return True
    for k in range(idx - 1, -1, -1):
        s = lines[k]
        if re.match(r"^\s*const\s*\(", s):
            return True
        if re.match(r"^\s*(var|import|type)\s*\(", s) or re.match(r"^\)", s) or re.match(r"^\s*func\b", s):
            return False
    return False


def _rust_const_item(lines, idx):
    pat = re.compile(r"^\s*(pub(\([^)]*\))?\s+)?(const|static)\s")
    if pat.match(lines[idx]):
        return True
    # value on a continuation line: `const KEY: &str =\n    "..."`
    k = idx - 1
    while k >= 0 and not lines[k].strip():
        k -= 1
    return k >= 0 and lines[k].rstrip().endswith("=") and bool(pat.match(lines[k]))


def _ensure_go_os_import(text):
    if re.search(r'^\s*import\s+"os"\s*$', text, re.M):
        return text, False
    for m in re.finditer(r"^import\s*\((.*?)^\)", text, re.M | re.S):
        if re.search(r'^\s*"os"\s*(//.*)?$', m.group(1), re.M):
            return text, False
    m = re.search(r"^import\s*\(\s*\n", text, re.M)
    if m:
        return text[:m.end()] + '\t"os"\n' + text[m.end():], True
    m = re.search(r'^import\s+(?:[\w.]+\s+)?"[^"]*"[^\n]*\n', text, re.M)
    if m:
        return text[:m.end()] + 'import "os"\n' + text[m.end():], True
    m = re.search(r"^package\s+\w+[^\n]*\n", text, re.M)
    if m:
        return text[:m.end()] + '\nimport "os"\n' + text[m.end():], True
    return 'import "os"\n' + text, True


def convert(path, lineno, name, dry=False):
    ext = os.path.splitext(path)[1].lower()
    base = os.path.basename(path).lower()
    lang = None
    if ext == ".py":
        repl, lang = f'os.environ["{name}"]', "py"
    elif ext in JS_EXTS or ext == ".vue":
        repl, lang = f"process.env.{name}", "js"
    elif ext == ".rs":
        repl, lang = f'std::env::var("{name}").expect("{name} must be set")', "rust"
    elif ext == ".go":
        repl, lang = f'os.Getenv("{name}")', "go"
    elif ext in (".yml", ".yaml", ".ini", ".conf", ".properties") or base.startswith(("docker-compose", "compose")):
        repl = "${" + name + "}"
    else:
        print(f"Unsupported file type '{ext}'. Edit manually using: python3 security/scripts/redact.py -n {path}")
        return 2

    text0 = open(path, encoding="utf-8").read()
    lines = text0.split("\n")
    if not 1 <= lineno <= len(lines):
        print("line out of range")
        return 2
    if lang == "js":
        why = _client_side_reason(path, text0, name)
        if why:
            print(f"Refused: {path} looks like client-side code ({why}).")
            print("A secret in browser code is readable by every visitor and cannot be protected by an")
            print("environment variable. Move the call that needs it to server-side code (API route,")
            print("route handler, server action, backend service) and ROTATE the credential.")
            return 2
    if lang == "rust" and _rust_const_item(lines, lineno - 1):
        print(f"Refused: {path}:{lineno} is a `const`/`static` item, which needs a compile-time value.")
        print('Change it to a runtime value (e.g. a function or std::sync::LazyLock<String> calling')
        print(f'std::env::var("{name}")), adjust the &\'static str users, then re-run on the new line.')
        return 2
    if lang == "go" and _in_go_const(lines, lineno - 1):
        print(f"Refused: {path}:{lineno} is in a Go `const` declaration; os.Getenv is not a constant.")
        print("Move it to a `var` (or a config struct loaded at startup), then re-run on the new line.")
        return 2

    line = lines[lineno - 1]
    spans = []
    for rule in RULES:
        for m in rule.regex.finditer(line):
            v = m.group(rule.group)
            if v and not _looks_placeholder(v):
                spans.append(m.span(rule.group))
    if not spans:
        print(f"No secret-like value detected on {path}:{lineno}. Nothing changed.")
        return 1
    s0, e0 = min(s for s, _ in spans), max(e for _, e in spans)
    # widen to the enclosing quoted literal, if any
    quotes = {"js": ('"', "'", "`"), "rust": ('"',), "go": ('"', "`")}.get(lang, ('"', "'"))
    q = None
    for qc in quotes:
        ls, rs = line.rfind(qc, 0, s0), line.find(qc, e0)
        if ls != -1 and rs != -1:
            q = (ls, rs + 1)
            break
    note = None
    if q and lang == "rust":
        a, b = q
        h = 0
        while a > 0 and line[a - 1] == "#":
            a -= 1
            h += 1
        if a > 0 and line[a - 1] == "r":
            a -= 1
            b += h if line[b:b + h] == "#" * h else 0
        elif h:
            a += h
        if a > 0 and line[a - 1] in "bc" and (a < 2 or not (line[a - 2].isalnum() or line[a - 2] == "_")):
            a -= 1
            note = "the literal was a byte/C string; the replacement is a String - convert with .as_bytes() if needed"
        q = (a, b)
        note = note or ("the literal was a &'static str and is now a String: callers expecting &str may need "
                        "`&value` / `.as_str()`")
    if lang == "js" and ext in (".ts", ".tsx", ".mts", ".cts"):
        note = "process.env values are typed string | undefined in TypeScript: validate at startup"
    if q and lang in ("py", "js", "rust", "go"):
        new = line[: q[0]] + repl + line[q[1]:]
    elif q:
        new = line[: q[0]] + '"' + repl + '"' + line[q[1]:]
    else:
        new = line[:s0] + repl + line[e0:]

    print(f"{path}:{lineno}")
    print("  before: " + redact(line).strip())
    print("  after:  " + new.strip())
    if note:
        print("  note:   " + note)
    if dry:
        print("(dry run — no change written)")
        return 0
    lines[lineno - 1] = new
    text = "\n".join(lines)
    if lang == "py" and not re.search(r"^\s*import os\b|^\s*from os\b|^\s*import .*\bos\b", text, re.M):
        text = "import os\n" + text
        print("  added: import os")
    if lang == "go":
        text, added = _ensure_go_os_import(text)
        if added:
            print('  added: "os" import (run gofmt to re-sort imports)')
    open(path, "w", encoding="utf-8").write(text)
    print(f"Done. Set {name} in your secrets manager / environment, and ROTATE the old credential.")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["--self-test"]:
        return self_test()
    a = [x for x in sys.argv[1:] if x != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(a) != 3 or not re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", a[2]) or not a[1].isdigit():
        print(__doc__)
        return 2
    return convert(a[0], int(a[1]), a[2], dry)


def self_test() -> int:
    import contextlib
    import io
    import secrets
    import tempfile

    d = tempfile.mkdtemp()
    ok = True
    # fake values built at runtime (hex only, so no placeholder words); never printed
    gh = "ghp" + "_" + secrets.token_hex(18)
    sk = "sk" + "-ant-" + secrets.token_hex(16)

    def run(rel, content, lineno, name, want_rc, must_contain=(), must_not_contain=(), dry=False):
        nonlocal ok
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(content)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = convert(p, lineno, name, dry)
        out = buf.getvalue()
        after = open(p, encoding="utf-8").read()
        good = rc == want_rc and gh not in out and sk not in out
        if want_rc == 0 and not dry:
            good = good and gh not in after and sk not in after
        else:
            good = good and after == content
        good = good and all(s in after for s in must_contain) and not any(s in after for s in must_not_contain)
        print(f"  {rel}: rc={rc} {'ok' if good else 'FAIL'}")
        ok = ok and good

    run("app.py", f'TOKEN = "{gh}"\n', 1, "GITHUB_TOKEN", 0,
        ('os.environ["GITHUB_TOKEN"]', "import os\n"))
    run("server/client.ts", f'const key = "{sk}";\nexport default key;\n', 1, "ANTHROPIC_API_KEY", 0,
        ("process.env.ANTHROPIC_API_KEY;",))
    run("server/tmpl.mjs", f"const h = `Bearer {gh}`;\n", 1, "GH_TOKEN", 0, ("const h = process.env.GH_TOKEN;",))
    run("server/dry.cjs", f"module.exports = {{ t: '{gh}' }};\n", 1, "GH_TOKEN", 0, dry=True)
    run("web/src/components/Widget.tsx", f'const k = "{sk}";\n', 1, "ANTHROPIC_API_KEY", 2)
    run("web/app/page.tsx", f'"use client";\nconst k = "{sk}";\n', 2, "ANTHROPIC_API_KEY", 2)
    run("web/app/api/route.ts", f'const k = "{sk}";\n', 1, "NEXT_PUBLIC_KEY", 2)
    run("web/src/App.vue", f'<script setup>\nconst k = "{sk}"\n</script>\n', 2, "ANTHROPIC_API_KEY", 2)
    run("ng/src/environments/environment.ts", f"export const env = {{ k: '{sk}' }};\n", 1, "API_KEY", 2)
    run("web/src/pages/api/x.js", f'const k = "{sk}";\n', 1, "ANTHROPIC_API_KEY", 0, ("process.env.ANTHROPIC_API_KEY",))
    run("rs/src/main.rs", f'fn main() {{\n    let t = "{gh}";\n    println!("{{}}", t.len());\n}}\n', 2,
        "GITHUB_TOKEN", 0, ('let t = std::env::var("GITHUB_TOKEN").expect("GITHUB_TOKEN must be set");',))
    run("rs/src/raw.rs", f'fn k() -> String {{ String::from(r#"{gh}"#) }}\n', 1, "GITHUB_TOKEN", 0,
        ('String::from(std::env::var("GITHUB_TOKEN").expect("GITHUB_TOKEN must be set"))',), ('r#', '"#'))
    run("rs/src/consts.rs", f'pub const TOKEN: &str = "{gh}";\n', 1, "GITHUB_TOKEN", 2)
    run("go/a.go", f'package main\n\nimport (\n\t"fmt"\n)\n\nvar token = "{gh}"\n\nfunc main() {{ fmt.Println(len(token)) }}\n',
        7, "GITHUB_TOKEN", 0, ('var token = os.Getenv("GITHUB_TOKEN")', '\t"os"\n'))
    run("go/b.go", f'package main\n\nimport "fmt"\n\nfunc k() string {{ return `{gh}` }}\nfunc main() {{ fmt.Println(k()) }}\n',
        5, "GITHUB_TOKEN", 0, ('return os.Getenv("GITHUB_TOKEN")', 'import "os"\n'))
    run("go/c.go", f'package main\n\nimport (\n\t"os"\n)\n\nfunc k() string {{ return "{gh}" + os.Args[0] }}\n',
        7, "GITHUB_TOKEN", 0, ('return os.Getenv("GITHUB_TOKEN") + os.Args[0]',), ('"os"\n\t"os"',))
    run("go/d.go", f'package main\n\nconst (\n\tA = 1\n\tToken = "{gh}"\n)\n', 5, "GITHUB_TOKEN", 2)
    run("config.toml", f'token = "{gh}"\n', 1, "GITHUB_TOKEN", 2)
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
