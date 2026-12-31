# Code quality, determinism and test strategy (Angular / TypeScript)

## 1. LINT / TYPE / TPL - tooling baseline
| Gate | Good state | Finding when |
|---|---|---|
| TypeScript | `strict: true`, `noUncheckedIndexedAccess`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`; TypeScript version supported by the Angular major (v22 needs TS 6) | `strict` off, `skipLibCheck` used to hide app errors, many `any` |
| Angular compiler | `strictTemplates` (default on in v22; migration may have set it `false`), `strictInjectionParameters`, `strictInputAccessModifiers`, `extendedDiagnostics` with `checks` at `error` for `nullishCoalescingNotNullable`, `optionalChainNotNullable`, `invalidBananaInBox`, `missingControlFlowDirective`, `uninvokedFunctionInEventBinding` | `strictTemplates: false` (pre-v22 default or migration), `fullTemplateTypeCheck` only |
| angular-eslint | Flat config with `angular.configs.tsRecommended` + `templateRecommended` + `templateAccessibility`; `@typescript-eslint/no-floating-promises`, `no-misused-promises`, `no-explicit-any`, `strict-boolean-expressions` for core libs; `@angular-eslint/prefer-standalone`, `prefer-on-push-component-change-detection` (pre-v22), `no-lifecycle-call`, `template/no-any`, `template/no-call-expression` (perf) | Only defaults, rules disabled file-wide, `eslint-disable` without reason |
| Formatting | Prettier `--check` in CI | Enforced locally only |
| CI parity | CI runs `ng lint`, `ng test --watch=false --code-coverage` (or `vitest run --coverage`), `ng build -c production` read-only (no `--fix`) | CI auto-fixes or skips a gate developers rely on |
| Pinned tool versions | Lockfile committed; `@angular/*`, `@angular/cli`, `@angular/build`, `typescript`, `eslint` versions pinned via lockfile; `npm ci` in CI | Unpinned gate tools, no lockfile, mixed package managers |

## 2. ERR - correctness pitfalls and fail-loud
| Pattern | Why it is wrong | Fix |
|---|---|---|
| `value \|\| default` when `0`, `''`, `false` are valid (`page \|\| 1`, `price \|\| 'N/A'`) | Valid falsy values replaced | `value ?? default` |
| `==` / `!=` (except `== null` by convention) | Coercion surprises (`'0' == 0`) | `===` (`eqeqeq` rule) |
| Non-null assertion `!` on `@ViewChild`, `input()` values, `route.snapshot.paramMap.get('id')!` | Runtime `undefined` crash or silent NaN | `viewChild.required()`, `input.required()`, explicit check + error |
| `subscribe()` without error callback; `catchError(() => of(null))` / `EMPTY` everywhere | Errors swallowed; UI shows empty state as if no data | Typed error state; rethrow; show error UI; report to ErrorHandler |
| Floating promises (`router.navigate(...)` result ignored where it matters, `async` handler in `(click)` with no catch) | Unhandled rejections, lost failures | `await` + try/catch or `void` with explicit intent; `no-floating-promises` |
| Custom `ErrorHandler` that only `console.log`s, or swallows in prod | Errors invisible | Report to monitoring (scrubbed) and keep default behaviour |
| `parseInt(x)` without radix / `Number(x)` without `Number.isFinite` check on route/query params | `NaN` propagates to API calls | Validate with a schema (zod/valibot) or explicit checks |
| `JSON.parse` of `localStorage`/`TransferState`/`postMessage` data without validation | Crash or type lies | Parse + validate at the boundary |
| `as SomeType` casts on HttpClient responses (`http.get<User>()` is a cast, not validation) | Server drift becomes silent wrong UI | Runtime validation for critical payloads (zod/valibot/typia) |
| Mutating `@Input`/`input()` objects or signal values in place (`this.items().push(x)`) | Change detection does not see it (OnPush default in v22, zoneless) | Immutable updates: `items.update(xs => [...xs, x])` |
| `setTimeout`/`ChangeDetectorRef.detectChanges()` to "fix" ExpressionChangedAfterItHasBeenChecked | Hides a data-flow bug | Fix the flow: `computed`, move state up, `afterNextRender` |
| Lifecycle misuse: work in `constructor` that needs inputs; `ngOnChanges` without `SimpleChanges` checks | Wrong values on first render | `ngOnInit`/`computed` from `input()` signals |
| Validating after mutating shared state (store/service) | Partial updates on error | Validate first, then mutate/dispatch |
| Silent fallbacks for required runtime config (`config.apiUrl ?? ''`) | Misconfiguration runs on | Fail at bootstrap (`provideAppInitializer` that throws) |

## 3. DET - determinism
- Iteration over `Object.keys`/`Map` from external data that feeds IDs, cache keys or snapshots: sort first.
- `@for` `track` uses a stable identity; `track $index` on reorderable/filterable lists causes state to
  stick to the wrong row (input values, focus, animations).
- Randomness and time injected: no `Math.random()`/`Date.now()`/`new Date()` inline in components under test
  - provide a clock/ID token; tests use `vi.useFakeTimers()` / `fakeAsync`+`tick` with a fixed TZ (`TZ=UTC`).
- `DatePipe`/`formatDate` with explicit timezone and locale; `LOCALE_ID` provided; no locale-dependent parsing.
- SSR/hydration: server and client must render the same DOM - no `Date.now()`, random IDs, `window` size or
  `localStorage` reads during the first render (NG0500-series hydration mismatch errors). Use `afterNextRender`,
  `TransferState`, or `ngSkipHydration` only as a last resort (each use is a finding to justify).
- Signals: `computed` must be pure (no side effects, no signal writes); `effect` ordering must not be relied on.

## 4. TEST - strategy and false greens
**Structure**: specs next to the code (`*.spec.ts`); Vitest is the default runner for new projects since
v21 (`@angular/build:unit-test`), Karma/Jasmine is legacy (Karma deprecated) - Jest via community builders;
`TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] })`;
`HttpTestingController.expectOne` + `verify()` in `afterEach`; Angular CDK **component harnesses** for
Material/CDK components; `provideRouter([])` + `RouterTestingHarness` for routing; zoneless tests with
`provideZonelessChangeDetection()` and `await fixture.whenStable()`; coverage threshold enforced in CI
(Vitest `coverage.thresholds`, Karma `coverageReporter.check`), branch coverage on core services, guards,
interceptors and reducers/stores.

**False-green patterns (each is a finding)**:
- `expect(component).toBeTruthy()` as the only assertion (the CLI scaffold test) - counts as zero coverage.
- Assertions that cannot fail: `expect(true).toBe(true)`, asserting on a spy's own `returnValue`, `expect(x).toEqual(x)`.
- Async tests that finish before the assertion: missing `await`, `subscribe` assertions never reached
  (use `firstValueFrom`, `fakeAsync`/`flush`, `done` misuse), `fixture.detectChanges()` missing so the DOM is stale.
- `HttpTestingController` without `verify()` - unexpected requests go unnoticed.
- Mocking the unit under test (`spyOn(service, 'method')` on the service being tested), or shallow tests with
  `NO_ERRORS_SCHEMA`/`CUSTOM_ELEMENTS_SCHEMA` hiding template binding errors.
- `xit`/`xdescribe`/`it.skip`/`fit`/`fdescribe` committed; `it.todo` without ticket.
- Snapshot tests updated wholesale without review.
- Tests depending on order, real timers, real network (`HttpClient` without testing backend), or real `localStorage`.
- Guard/interceptor tests that only check the happy path (no 401/403/expired-token/foreign-URL cases).

**E2E**: Playwright (preferred) or Cypress for critical journeys (login, checkout, permission denied); run
against a built production bundle; no production credentials in e2e config (`playwright.config.ts`, `cypress.env.json`).

**Property-based tests** (`fast-check`) for parsers, formatters, money/quantity arithmetic, URL builders and
round-trips (`decode(encode(x))`).

**Mutation sanity check** (manual, or StrykerJS with approval): for one critical guard/interceptor/pipe, flip a
comparison or drop a branch and confirm a test fails. If none does, the suite is false-green for that unit.

**Build check**: CI builds the production configuration (AOT, `strictTemplates`, budgets) so template errors
and budget breaches fail the pipeline, not only `ng serve`.

## 5. Review commands (only when safe)
- Static reads (`angular.json`, `tsconfig*.json`, specs) are always safe.
- `npx eslint <scope>` loads the repo's ESLint config and plugins - **executes repo code**: ask first.
- `ng test`, `ng build`, `npx vitest`, `npx tsc` with repo plugins/transformers execute repo code: ask first.
- Never run `npm install`/`npm ci` without `--ignore-scripts` and approval (lifecycle scripts run arbitrary code).

## 6. Test-gap audit rubric and evidence standards
- **P0** missing coverage on data loss, security/privacy exposure (auth interceptor, guards, sanitization
  wrappers), payments, or destructive actions with no safety net; **P1** auth flows, critical API contracts,
  SSR server routes, NgRx reducers/effects; **P2** edge cases and weak tests; **P3** cleanup.
- Evidence: a cited line must literally contain the named symbol; every count states the command or search
  that produced it; before calling something untested, search every plausible location (`*.spec.ts`,
  `e2e/`, `cypress/`, `playwright/`, library `projects/*/src`, CI jobs).
- Large repos: inventory surfaces, rank by risk, inspect the top ones deeply, and list the rest under
  "Surveyed but not deeply inspected".
- Coverage loop (only with approval, it runs repo code): `ng test --watch=false --code-coverage` (Karma/Jasmine)
  or `npx vitest run --coverage`; read `coverage/**/lcov.info`. Aim at risk-weighted branch coverage on
  critical units, not 100% line coverage everywhere.
- Guardrail for any test change: never delete, skip, `xit` or weaken a failing test to make a change
  pass; never use flags that skip tests in CI.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: test-gap-audit, coverage and junit guardrails.)
