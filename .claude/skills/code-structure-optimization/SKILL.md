---
name: code-structure-optimization
description: "Methodology for locating an Angular repository's code, mapping its structure, and finding evidence-based optimization opportunities - oversized or tangled components, duplication, dead code, config sprawl, missing OnPush or signals, subscription leaks, oversized bundles, dependency bloat, and test gaps. Use whenever the user asks to optimize, speed up, clean up, restructure, find dead code, review architecture or code structure of an Angular codebase. Not for vulnerability hunting - use angular-app-security for that."
---

# Code Structure and Optimization Review

## When to use
- "Where is the code and how is it organised?" or "Can this be optimised / cleaned up?"
- Runtime performance, bundle size, change detection, SSR payload and dependency clean-ups.
- Dead-code, duplication, layering and dependency clean-ups.

Not for vulnerabilities. Anything security-related goes into "Security cross-references".

## Prerequisites
- Read `CLAUDE.md` (hard rules). Never read secret files; never print secret values. Read-only.
- Do not run `ng build` or `ng test` unless the human approves it.
- Optional: `security-reports/00-recon.md` and the previous `security-reports/optimization/` report.
- Load references on demand:

| Need | Reference |
|---|---|
| Locating code, layering, smells, proving dead code | `references/structure-checklist.md` |
| Runtime, bundle, change detection, dependencies, how to measure | `references/optimization-patterns.md` |
| Report structure and scoring scale | `references/optimization-report-template.md` |

## Workflow

### 1. Plan first
State scope, categories, reuse, and report path. Get confirmation (the `/code-optimize` command
enforces this).

### 2. Locate and map the code
Follow section 1 of the structure checklist: `src/app/`, `src/environments/`, `fileReplacements`,
SSR `server.ts` / `main.server.ts`, `projects/` libraries. Produce the "Code found" table.
Skip `dist`, `.angular`, `node_modules` as first-party review, but note `dist/**/browser` as build
output if present.

### 3. Structure analysis
Walk the smell table (god components, cycles, duplication, config sprawl across `environment*.ts`,
NgModules vs standalone mix without reason, untested critical paths). Prove dead code with the full
procedure (routes, `imports`, `providers`, templates).

### 4. Hot-path and change-detection analysis
Per route: default change detection on large trees, missing `OnPush` or signals, subscriptions without
`takeUntilDestroyed` / `async` pipe, `HttpClient` calls duplicated across components, resolvers that
block navigation, SSR work that re-fetches what TransferState already holds.

### 5. Dependencies, tests, bundle
Unused or duplicate packages, heavy imports in the initial chunk, missing lazy routes, source maps
shipped to production, untested guards/services.

### 6. Triage every candidate
1. Hot path? 2. Real waste (evidence)? 3. Already covered (OnPush, lazy route, TransferState)?
4. Cost and risk of change? Unknown (1) or (2) -> `Needs verification`, Payoff capped at 5.

### 7. Score and report
Payoff 1-10 and Effort S/M/L. Never state a speed-up you did not measure.

## Checklist
- [ ] Code found table
- [ ] Structure smells and dead-code procedure
- [ ] Change detection / subscriptions / HTTP hot paths
- [ ] Bundle and lazy loading
- [ ] Dependencies and tests
- [ ] Four-question triage

## Rules specific to this skill
- IDs `OPT-<AREA>-<NNN>`, not in `findings.json` or SARIF.
- Never weaken sanitization, auth interceptors, CSRF, or server authz for speed.
- Write only under `security-reports/optimization/`.

## Common false positives
Default change detection on a tiny leaf component; an `async` pipe that already unsubscribes;
`fileReplacements` itself (it is the intended config mechanism).

## Output contract
Template in `references/optimization-report-template.md`. Include Code found, findings with
`file:line`, Looks good, Security cross-references, coverage table.

## Self-check before returning
Every finding has `file:line`, evidence, suggested change, how to measure, risk of change; dead-code
findings list searches; redact check would pass.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
