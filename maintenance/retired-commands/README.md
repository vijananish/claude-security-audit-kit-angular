# Retired commands

Removed because another command already covered them (kept here for reference; not installed).

| Retired | Use instead |
|---|---|
| `/control-evidence` | `/run-agents controls`; also part of `/security-audit`, `/compliance-map` |
| `/quality-review` | `/quality-gate` (the `quality` lens, on by default), `/quality-gate lenses=quality`, or `/run-agents quality` |
| `/security-fix` | `/fix <ID>`: same plan, approval and test-first flow, now for every item type (SEC, API, CQ, QA, OPT, code side of CTRL; DOC via the /docs-fix steps) |

`/bundle-scan` in this kit scans the Angular client bundle. `install.sh` still moves retired commands aside (with a backup) if an earlier install left them in the target repository.
