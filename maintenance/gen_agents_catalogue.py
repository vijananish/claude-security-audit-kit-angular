#!/usr/bin/env python3
"""Regenerate the detailed agent and skill cards in docs/AGENTS_AND_SKILLS.md from the kit's own files.

Reads only .claude/agents/**/*.md, .claude/skills/*/SKILL.md (+ references/, scripts/), .claude/commands/*.md and
maintenance/agents_plain.yaml. Writes the block between the GENERATED markers below (appended at the end of the
document the first time). Hand-written sections outside the markers are never touched. No network, stdlib only.

Usage: python3 maintenance/gen_agents_catalogue.py [--check]
  --check  exit 1 if the generated block is out of date (for CI), without writing.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "docs", "AGENTS_AND_SKILLS.md")
BEGIN = "<!-- BEGIN GENERATED: agent-skill-cards -->"
END = "<!-- END GENERATED: agent-skill-cards -->"
CATEGORY_TITLES = {"security": "Security", "review": "Code quality, optimization and documentation",
                   "verification": "Verification and cross-lens", "governance": "Governance"}


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta, key = {}, None
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"^([\w-]+):\s*(.*)$", line)
            if kv:
                key = kv.group(1)
                meta[key] = kv.group(2).strip().strip('"')
            elif key and re.match(r"^\s+-\s*", line):
                if not isinstance(meta.get(key), list):
                    meta[key] = []
                meta[key].append(line.split("-", 1)[1].strip())
    return meta, text[m.end():] if m else text


def headings(body, level="##"):
    return [h.strip() for h in re.findall(rf"^{level}\s+(.+)$", body, re.M)]


def plain_map():
    path = os.path.join(ROOT, "maintenance", "agents_plain.yaml")
    out, cur = {}, None
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^([a-z0-9-]+):\s*$", line)
        if m:
            cur = m.group(1); out[cur] = {}
            continue
        m = re.match(r'^\s+(name|plain|ids):\s*"?(.*?)"?\s*$', line)
        if cur and m:
            out[cur][m.group(1)] = m.group(2)
    return out


def aliases(run_agents_text):
    out = {}
    for alias, target in re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*`?([a-z0-9-]+)`?\s*\|", run_agents_text, re.M):
        out.setdefault(target, []).append(alias)
    return out


def build():
    agents = {}
    for p in sorted(glob.glob(os.path.join(ROOT, ".claude", "agents", "**", "*.md"), recursive=True)):
        meta, body = frontmatter(p)
        agents[meta.get("name", os.path.basename(p)[:-3])] = (meta, body, os.path.basename(os.path.dirname(p)))
    skills = {}
    for p in sorted(glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))):
        meta, body = frontmatter(p)
        d = os.path.dirname(p)
        refs = sorted(os.path.basename(r) for r in glob.glob(os.path.join(d, "references", "*.md")))
        scripts = sorted(os.path.basename(s) for s in glob.glob(os.path.join(d, "scripts", "*")) if os.path.isfile(s))
        skills[os.path.basename(d)] = (meta, body, refs, scripts, d)
    commands = {os.path.basename(p)[:-3]: open(p, encoding="utf-8").read()
                for p in sorted(glob.glob(os.path.join(ROOT, ".claude", "commands", "*.md")))}
    plain = plain_map()
    alias_of = aliases(commands.get("run-agents", ""))

    out = [BEGIN, "", f"## Detailed cards (generated from the kit files: {len(agents)} agents, {len(skills)} skills, "
           f"{len(commands)} commands)", "",
           "Regenerate with `python3 maintenance/gen_agents_catalogue.py` after adding or changing an agent or skill. "
           "Everything below is read from the agent and skill files themselves, so it cannot drift from them.", ""]
    out += ["### Agent cards", ""]
    cats = sorted({c for (_, _, c) in agents.values()}, key=lambda c: (list(CATEGORY_TITLES).index(c) if c in CATEGORY_TITLES else 99, c))
    for cat in cats:
        names = [n for n, (_, _, c) in agents.items() if c == cat]
        out += [f"#### {CATEGORY_TITLES.get(cat, cat.capitalize() + ' specialists')} ({len(names)})", ""]
        for n in names:
            meta, body, _ = agents[n]
            pm = plain.get(n, {})
            used = [f"`/{c}`" for c, t in commands.items() if re.search(rf"\b{re.escape(n)}\b", t)]
            sk = meta.get("skills") or []
            out += [f"##### `{n}`" + (f" - {pm['name']}" if pm.get("name") else ""), ""]
            if pm.get("plain"):
                out += [f"**In plain words.** {pm['plain']}", ""]
            out += [f"**What it reviews.** {meta.get('description', '')}", ""]
            rows = [("Tools", meta.get("tools", "")), ("Preloaded skills", ", ".join(f"`{s}`" for s in sk) or "-"),
                    ("Finding IDs", pm.get("ids") or "-"), ("Used by commands", ", ".join(used) or "-"),
                    ("Run alone", ", ".join(f"`/run-agents {a}`" for a in alias_of.get(n, [])) or f"`/run-agents {n}`")]
            out += ["| | |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows] + [""]
            secs = [h for h in headings(body) if h.lower() not in ("output",)]
            if secs:
                out += ["**Sections of the agent file:** " + " · ".join(secs), ""]
    out += ["### Skill cards", ""]
    for s, (meta, body, refs, scripts, d) in skills.items():
        users = [f"`{n}`" for n, (m, _, _) in agents.items() if s in (m.get("skills") or [])]
        cmd_users = [f"`/{c}`" for c, t in commands.items() if re.search(rf"\b{re.escape(s)}\b", t)]
        out += [f"#### `{s}`", "", f"**Method.** {meta.get('description', '')}", ""]
        rows = [("Preloaded by", ", ".join(users) or "-"), ("Named in commands", ", ".join(cmd_users) or "-"),
                ("Reference files", ", ".join(f"`references/{r}`" for r in refs) or "-"),
                ("Helper scripts", ", ".join(f"`scripts/{x}`" for x in scripts) or "-")]
        out += ["| | |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows] + [""]
        secs = headings(body)
        if secs:
            out += ["**Workflow and sections:** " + " · ".join(secs), ""]
        for r in refs:
            rh = headings(open(os.path.join(d, "references", r), encoding="utf-8").read())
            if rh:
                out += [f"- `references/{r}` covers: " + " · ".join(rh[:25]) + (" · ..." if len(rh) > 25 else ""), ""]
    out += [END]
    return "\n".join(out) + "\n"


def main():
    block = build()
    doc = open(DOC, encoding="utf-8").read() if os.path.isfile(DOC) else "# Agents and Skills\n"
    if BEGIN in doc and END in doc:
        new = doc[:doc.index(BEGIN)] + block.rstrip("\n") + doc[doc.index(END) + len(END):]
    else:
        new = doc.rstrip("\n") + "\n\n---\n\n" + block
    if "--check" in sys.argv:
        print("up to date" if new == doc else "OUT OF DATE: run python3 maintenance/gen_agents_catalogue.py")
        return 0 if new == doc else 1
    if new != doc:
        open(DOC, "w", encoding="utf-8").write(new)
    print(f"docs/AGENTS_AND_SKILLS.md updated ({len(new)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
