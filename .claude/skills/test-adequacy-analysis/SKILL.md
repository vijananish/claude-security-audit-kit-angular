---
name: test-adequacy-analysis
description: "Coverage and mutation-style test-adequacy analysis for Angular apps (Vitest - default since v21 -, Jasmine/Karma legacy, Jest, TestBed, component harnesses, HttpTestingController, RouterTestingHarness, Playwright/Cypress). Maps critical paths (route guards and their server-side counterparts, auth/token interceptors, sanitization wrappers and bypassSecurityTrust* call sites, payment/checkout flows, NgRx reducers/effects, SSR server routes, destructive actions) to Tested / Weakly tested / Untested, reasons about mutations of top functions, and flags assertion-weak/over-mocked/never-fail tests, scaffold-only `should create` specs, missing negative and security-regression tests, flaky async tests and property-based opportunities. Read-only, static, never runs ng test/vitest/karma/playwright. Preloaded by test-adequacy-reviewer; use via /quality-gate, /review-panel or /run-agents tests."
---

# Test adequacy — "if I flip this operator, would any test fail?"

The coverage + mutation-testing view of the suite: not "how many lines ran" but **would a regression on a
critical path be caught**. Findings use `CQ-TEST-<NNN>`. Read-only, static: never run `ng test`, `vitest`,
Karma, Jest, StrykerJS, Playwright/Cypress or any project code — reason about tests by reading them. `CQ-`
findings are **not** added to `findings.json`/SARIF.

Scope boundary: this is the **per-critical-path, per-mutation** pass. General test strategy (runner setup,
coverage thresholds in CI, false-green patterns in general) belongs to `angular-engineering-quality` (TEST
area) — cross-reference, don't re-report; here a false-green pattern is reported only when it leaves a
*critical path* unprotected. Vulnerabilities belong to the security agents and `finding-verifier`; this skill
only checks that a regression test would catch their reintroduction. Runtime bug patterns belong to
`reliability-bug-analysis`.

## Method
1. **Inventory critical paths** from `00-recon.md` if present, else Grep: route configs (`Routes`,
   `canActivate`, `canMatch`, `canActivateChild`, `resolve`), functional guards (`CanActivateFn`), HTTP
   interceptors (`HttpInterceptorFn`, `HTTP_INTERCEPTORS`), auth/token services, `DomSanitizer`/
   `bypassSecurityTrust*` wrappers, `[innerHTML]`/markdown pipes, checkout/payment/quantity/price
   arithmetic, NgRx reducers/effects/selectors and SignalStore methods, form validators (Reactive/Signal
   Forms), SSR `server.ts` routes and `serverRoutes`, delete/bulk actions, storage of tokens.
2. **Find their tests** — search every plausible location (`*.spec.ts` next to the code, `src/testing/`,
   `projects/*/src/**/*.spec.ts`, `e2e/`, `playwright/`, `cypress/e2e/`, `*.cy.ts`, `*.e2e.ts`) by
   symbol, selector, route path and harness name before calling a path untested. A cited test line must
   literally contain the named symbol or route.
3. **Mutate on paper** the top 5–10 critical functions and check each mutant against the assertions that
   reach it.

## Checks (Grep for the pattern, then read the test and the code under test to confirm)
| Issue | What to look for | Severity guide |
|---|---|---|
| Critical path untested | a path from the inventory with no spec reaching it (Untested in the map) | Blocker if authz guard/interceptor/sanitization/destructive; else Critical |
| Mutation survives | `<`→`<=`, `&&`→`\|\|`, `!` removed, guard `return true` instead of `UrlTree`/`false`, interceptor attaches token unconditionally, role check removed, quantity check dropped — and no existing assertion would fail | Critical on a critical path; Major elsewhere |
| Scaffold-only spec | the only test is `it('should create', () => expect(component).toBeTruthy())` | Critical if it is the only test of a critical component; else Major |
| Assertion-weak test | only `toBeTruthy()`, `toHaveBeenCalled()` without args, "does not throw"; no assertion on rendered DOM, emitted output, request URL/headers/body (`HttpTestingController.expectOne(...).request`) or store state | Critical if it is the only test of a critical path; else Major |
| Over-mocking | the unit under test spied/stubbed; the guard/interceptor/sanitizer itself replaced with a stub (`{ provide: AuthGuard, useValue: { canActivate: () => true } }`); `NO_ERRORS_SCHEMA` hiding the component being tested | Critical if it hides a security control; else Major |
| Test can never fail | assertions inside `subscribe` that never emits without `done`/`await`; `fakeAsync` without `tick`/`flush`; missing `fixture.detectChanges()`/`await fixture.whenStable()` so the DOM is never checked; `xit`/`it.skip`/`fit`/`fdescribe` committed; `expect(spy.and.returnValue(x))` | Critical on a critical path; else Minor |
| HttpTestingController not verified | no `httpTesting.verify()` in `afterEach` — unexpected (e.g. token to a foreign URL) requests pass silently | Major (Critical for auth interceptors) |
| Negative path absent | no test for 401/403/404/422/429 responses, expired token, refresh failure, network error, guard denial (redirect to login `UrlTree`), invalid form, empty list | Major |
| Security-control regression test absent | no test that: the interceptor does NOT attach the bearer token to third-party/absolute/protocol-relative URLs; a non-admin is redirected by the guard AND the API returns 403 (e2e or contract); `[innerHTML]` content strips `<script>`/`on*`; `returnUrl` rejects external URLs; logout clears tokens/state/caches; or a confirmed Critical/High SEC finding with no regression test | Blocker (authz/token leak) / Critical (other controls) |
| SSR untested | `server.ts` routes, `allowedHosts`, `REQUEST`-dependent providers, TransferState keys with no server-side render test (`renderApplication`/`AngularAppEngine` test) or e2e against the SSR build | Major |
| E2E gap on critical journey | login, checkout/payment, permission denied, account deletion with no Playwright/Cypress test against the production build | Major |
| Property-based opportunity | parsers, formatters, URL builders, money/quantity arithmetic, pipes tested only by 1–2 examples (`fast-check`) | Minor (Major for money/quantity) |
| Flaky signal | real timers/`setTimeout` waits, `Date.now()` without fake timers, unseeded randomness, dependence on test order or shared `TestBed`/module state, network in unit tests, e2e `wait(ms)` instead of auto-waiting locators | Minor (Major if on a critical path) |
| Secret in fixture | a spec, mock, `cypress.env.json`, Playwright `storageState` or snapshot holding a secret-like value or real session token | Report masked; cross-ref `secrets-credential-auditor` (do not rate as a CQ finding) |
Rate each **Blocker / Critical / Major / Minor**: Blocker = an authz / token-handling / sanitization /
destructive path with no test at all; Critical = a critical path whose tests would survive an obvious
mutation; Major = missing negative-path tests on an entry point; Minor = test hygiene. Test location
uncertain → `Needs verification`.

## Finding format (CLAUDE.md §6, with a test-adequacy severity)
```
### CQ-TEST-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/path/code.ts:LINE (code under test) + src/app/path/code.spec.ts:LINE (or "no test found: searched <how>")
- **Category:** test-adequacy (untested-path | surviving-mutant | scaffold-only | weak-assertion | over-mock | never-fails | negative-path | security-regression | ssr | e2e | property | flaky)
- **Evidence:** minimal excerpt of the code and the (weak or missing) test, secrets masked
- **Failure mode:** the regression that would ship undetected (e.g. "remove the `isSameOrigin(req.url)` check in auth.interceptor.ts:18 — all specs still pass")
- **Fix:** the concrete test to add, as a short Vitest/Jasmine sketch (TestBed + HttpTestingController / RouterTestingHarness / harness)
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed (code and specs) / areas not reviewed (and "surveyed but not deeply inspected"); test runner(s) detected.
2. **Critical-path → test map** table: path | file:line | test(s) file:line | Tested / Weakly tested /
   Untested | note.
3. **Mutation table** for the top critical functions: function | mutation | caught by (test:line) or
   **SURVIVES**.
4. **SEC regression coverage** — when `security-reports/findings.json` exists, each confirmed Critical/High
   `SEC-` finding | regression test present? (test:line or none). Otherwise state "no security audit input".
5. **Findings** `CQ-TEST-NNN`, ordered by severity.
6. **Static test-adequacy estimate** — critical paths with a meaningful test / total critical paths (%),
   labelled an **estimate from static reading, not line coverage**.
7. **Rating input**: count of Untested critical paths, highest `CQ-TEST` severity (the gate adds the condition
   "no Blocker `CQ-TEST`"), and total remediation minutes for the debt roll-up.
8. **Clean checks** — well-tested paths and good patterns worth keeping.
9. **Cross-references** — general test strategy / CI coverage gate → `angular-engineering-quality`; runtime
   bugs → `reliability-bug-analysis`; vulnerabilities → security agents; fixture secrets →
   `secrets-credential-auditor`.

## Self-check before returning
Every "Untested" claim states what was searched; every finding names the undetected regression and gives a
spec sketch with no real secrets or live endpoints; the adequacy figure is labelled an estimate; nothing
was executed; `CQ-TEST` IDs never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
