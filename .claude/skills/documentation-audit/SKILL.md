---
name: documentation-audit
description: "Engineering-head documentation gap analysis for Angular - inventories code facts (routes, guards, interceptors, SSR server.ts, environment.ts and fileReplacements, dependencies, public interfaces, ng build/ng test commands) and doc facts (README, docs/, ADRs, CHANGELOG, .env.example, TSDoc), finds Missing / Incomplete / Drift / Unsafe / Unfindable documentation per area, rates per-audience readiness, and builds a documentation plan with open questions for owners. Preloaded by the documentation-auditor subagent. Read-only."
---

# Documentation audit

Shared base: `documentation-review` (stance, triage, rules). References:
`../documentation-review/references/doc-standards.md` (minimum bars, drift checks, safety rules),
`../documentation-review/references/doc-report-template.md` (report, `DOC-` format, P0-P3 scale).

## Inputs
Scope; optional recon; previous docs report. Read-only; never write docs (`/docs-fix`). Names only for
config keys.

## Ownership
| Topic | Owner |
|---|---|
| `DOC-*` gap analysis | **documentation-audit** |
| Policy claim vs evidence | `policy-control-evidence-audit` (`CTRL-*`) |
| Filling gaps | `/docs-fix` after approval |

## Workflow
1. **Code facts** - routes, guards, interceptors, SSR `server.ts`; config NAMES from `environment*.ts`,
   `fileReplacements`, `angular.json` and server `process.env`; APIs called; public services and
   library `public-api.ts`; `ng serve` / `ng test` / `ng build` commands from `package.json` and CI.
2. **Doc facts** - every Markdown doc, TSDoc, `.env.example` if SSR uses it; owner and last-verified date.
3. **Classify** each doc by Diataxis type (doc-standards §14).
4. **Gap analysis** per area (ONBOARD, ARCH, API, CONFIG, OPS, SEC, DECISION, CODE). CONFIG must explain
   `fileReplacements` and that secrets do not belong in environment files that ship to `dist/**/browser`.
5. **Drift checks** (doc-standards §11) - every doc claim verified against code.
6. **Safety screen** - secret-like values, internal hostnames, open-vulnerability detail (`Unsafe`, P0).
7. **Triage** - who is blocked, really missing (searches listed), knowable from code, safe to document.
8. **Score and plan** - P0-P3, Effort S/M/L, readiness scorecard, ordered plan.

## Checklist
- [ ] Code facts with `file:line`
- [ ] Doc facts
- [ ] Diataxis classification
- [ ] Gap analysis per area
- [ ] Drift checks
- [ ] Safety screen
- [ ] Triage and plan

## Common false positives
`fileReplacements` documented in `angular.json` comments; generated API clients; placeholder values in
`.env.example`.

## Output contract
Full report per doc-report-template.md: TL;DR, Readiness scorecard, Code facts vs documentation,
Findings (`DOC-<AREA>-<NNN>`), Quick wins, Documentation plan, Open questions, Looks good, Security
cross-references, Coverage, Limitations.

## Self-check before returning
Every finding has code evidence and a doc location or the searches run; no proposed text contains a
value, internal host or exploit detail; drift rated above absence on the same topic.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
