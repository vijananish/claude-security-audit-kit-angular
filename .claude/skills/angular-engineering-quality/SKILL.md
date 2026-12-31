---
name: angular-engineering-quality
description: Engineering-quality review of an Angular (v19-v22) application - TypeScript/angular-eslint/strictTemplates setup, TypeScript and template correctness pitfalls (non-null assertions, `any` leaks, truthiness on numbers, `==`, floating promises, unhandled Observable errors), fail-loud error handling (ErrorHandler, HttpInterceptor error paths), determinism, signals/RxJS/zoneless correctness, test strategy (Vitest/Jasmine with TestBed, component harnesses, HttpTestingController, false-green tests, coverage gates, Playwright/Cypress e2e), public API design of libraries and services, layered runtime configuration that fails loudly, guards on destructive operations, rendering untrusted content safely, and SSR/hydration engineering. Use when asked to review code quality, robustness, test quality, API design, "is this production-ready" for an Angular app or library - even if they do not say "quality review". Not for vulnerability hunting (angular-app-security) or performance/bundle size (code-structure-optimization).
---

# Angular Engineering Quality Review

Read-only engineering-quality method for Angular/TypeScript applications: lint/type/strictTemplates, fail-loud errors, tests, API design and config.

## The stance
A senior staff engineer deciding whether this Angular code base is safe to build on: does it **fail
loudly**, is it **deterministic** (change detection, signals, async ordering), do the **tests actually catch
regressions**, are **interfaces stable** (services, inputs/outputs, library public API), and is the
SSR/hydration path engineered so that server and client agree?

## Prerequisites
- Read `CLAUDE.md` (hard rules). Never read secret files; never print secret values. Read-only.
- Optional: `security-reports/00-recon.md`, the newest `security-reports/optimization/` report (do not
  duplicate its findings), and the previous report in `security-reports/quality-gate/`.
- **Do not execute repository code.** `ng test`, `ng build`, `npx vitest`, `npm run <script>`, `tsc -p`
  with repo plugins, or ESLint with repo-local plugins load untrusted code and npm lifecycle scripts:
  only with explicit human approval. Never `npm install` / `npm ci` without `--ignore-scripts` and approval.
  Reading `angular.json`, `tsconfig*.json`, `eslint.config.*`, `package.json` and lockfiles is always fine.
- Load references on demand:

| Need | Reference |
|---|---|
| TS/lint/template setup, correctness pitfalls, fail-loud, determinism, test strategy | `references/code-quality-testing.md` |
| Service/library API design, runtime config, destructive-operation guards, untrusted rendering, lazy loading | `references/api-config-ops.md` |

## Workflow
1. **Plan first** - scope, areas, reuse, output path; run as the `quality` lens of `/quality-gate` (or `/run-agents quality`, which shows its plan first).
2. **Baseline the tooling** - `tsconfig.json` (`strict`, `noUncheckedIndexedAccess`, `noImplicitOverride`,
   `exactOptionalPropertyTypes`), `angularCompilerOptions` (`strictTemplates` - default on in v22,
   `strictInjectionParameters`, `strictInputAccessModifiers`, `extendedDiagnostics`), `eslint.config.js`
   with `angular-eslint` (ts + template configs), Prettier, husky/lint-staged, CI steps (`ng lint`,
   `ng test --watch=false`, `ng build --configuration production`, coverage threshold). A gate that runs
   locally but not in CI is a finding.
3. **Walk the areas** in the references: LINT, TYPE, TPL (template correctness), ERR (error handling and
   fail-loud), DET (determinism), RX (RxJS/signals correctness - deep dive in `concurrency-async-analysis`),
   TEST, API, CONFIG, DESTRUCT, RENDER, SSR (hydration mismatches, browser-only APIs on the server),
   LAZY (eager imports of heavy libraries).
4. **Triage** every candidate: (1) is it on a path that runs in production or in every change? (2) is the
   defect real in this code, not hypothetical? (3) does an existing mechanism already cover it (compiler
   check, lint rule, test)? (4) what does the fix cost and risk? Unknown (1) or (2) -> `Needs verification`,
   Impact at most Medium.
5. **Report** with the finding format below and the section list in the agent's Output.

## Finding format
```
### QA-<AREA>-<NNN>: <short title>
- **Impact:** High | Medium | Low   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/path/file.component.ts:LINE (+ related .html/.scss)
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** what goes wrong, for whom, and how it would be noticed (or why it would not be)
- **Suggested change:** concrete code, config or test
- **How to verify:** the test, lint rule, compiler flag or check that proves it
```
Impact: **High** = silent wrong results, data loss, or a regression the tests cannot catch on a main path;
**Medium** = loud failure or confusing behaviour on a real path, or a missing gate; **Low** = consistency.

## Angular-specific quick checklist
- [ ] `strict: true` and `strictTemplates: true`; no `// @ts-ignore` / `$any()` clusters in templates.
- [ ] No `!` non-null assertions on inputs/ViewChild used before init; required inputs use `input.required()`.
- [ ] Every `subscribe()` has an owner (`takeUntilDestroyed`, `async` pipe, `toSignal`) and an error path.
- [ ] `effect()` not used to propagate state (use `computed`/`linkedSignal`); no signal writes in templates.
- [ ] `@for` blocks have a stable `track` expression (not `$index` for reorderable lists of entities).
- [ ] Global `ErrorHandler` reports and does not swallow; HttpInterceptor error handling rethrows typed errors.
- [ ] Browser-only APIs (`window`, `document`, `localStorage`) guarded for SSR (`afterNextRender`, `isPlatformBrowser`, `DOCUMENT` injection).
- [ ] Zoneless apps (default v21+) do not rely on zone-triggered change detection (setTimeout mutations of plain fields).
- [ ] Tests use TestBed/harnesses/HttpTestingController and assert behaviour; coverage enforced in CI.

## Rules specific to this skill
- `QA-` findings are **not** added to `findings.json` or SARIF. Security issues go to "Security
  cross-references" (area code and location only); performance and bundle size go to `/code-optimize`.
- Never propose weakening a guardrail (sanitization, auth interceptors, guards backed by server checks,
  validation, CSP) for convenience.
- Write only under `security-reports/quality-gate/`. Source changes happen only if the human asks for a
  specific finding and approves a plan.

## Verification
- Every finding has `file:line`, a failure mode and a way to verify the fix.
- The tooling baseline table (gate, configured, enforced in CI) is present.
- Coverage table marks each area Reviewed / N/A / Not reviewed (with reason).
- `python3 security/scripts/redact.py --check <report>` exits 0.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
