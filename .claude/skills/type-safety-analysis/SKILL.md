---
name: type-safety-analysis
description: "Static type-safety analysis for Angular/TypeScript as `tsc --strict` plus the Angular compiler with strictTemplates would see it: nullable values used without narrowing, non-null assertions (`!`), `any` leakage (HttpClient generics as casts, JSON.parse, `$any()` in templates), unjustified @ts-ignore/@ts-expect-error, lying `as` casts, untyped public boundaries (services, inputs/outputs, library public-api), model drift between DTO interfaces and API/OpenAPI, discriminated-union exhaustiveness, Observable/Promise/Signal type confusion, stringly-typed enums, template type holes, and missing/loosened tsconfig/angularCompilerOptions, plus a type-coverage estimate. Findings CQ-TYPE with file:line and a fix. Read-only, never runs tsc or ng. Preloaded by type-safety-reviewer; use via /quality-gate, /review-panel or /run-agents types."
---

# Type-safety analysis — the strict compiler's view (TypeScript + Angular templates)

Read the code the way `tsc` with `strict: true` (plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`)
and the Angular compiler with `strictTemplates: true` would: every place the compiler would reject, or could
only accept through `any`, a non-null assertion, a suppression comment or a lying `as` cast, is a hole that
lets a wrong-shaped value reach logic that assumes a shape. Findings use `CQ-TYPE-<NNN>`. Read-only, static:
never run the code, its tests, `tsc`, `ng build` or ESLint — emulate them by reading. `CQ-` findings are
**not** added to `findings.json`/SARIF.

Scope boundary: this is the **type-hole** pass. The runtime crash a hole permits (e.g. `Cannot read
properties of undefined`) belongs to `reliability-bug-analysis` — if both apply, report the type hole and
write "see CQ-BUG-NNN" rather than double-counting the debt. Whether `tsc`/`ng lint` run as CI gates belongs
to `angular-engineering-quality` — here you only report *what* the config fails to enforce. Class design
belongs to `oop-design-optimization`; style to `maintainability-smell-analysis`; vulnerabilities to the
security agents (e.g. `any` HTML reaching `bypassSecurityTrustHtml` -> `dom-sanitizer-bypass-auditor`).

## Checks (Grep for the pattern, then read in context to confirm the type flow)
| Issue | What to look for | Severity guide |
|---|---|---|
| Nullable used without narrowing | `paramMap.get()`, `queryParamMap.get()`, `localStorage.getItem()`, `Array.find()`, `Map.get()`, `document.querySelector()`, `viewChild()`/`@ViewChild` before init, optional DTO fields, then property access/call with no guard | Major on a user path; Minor internal (see CQ-BUG if it crashes) |
| Non-null assertion `!` | `foo!.bar`, `get('id')!`, definite-assignment `prop!: T` on inputs/ViewChild instead of `input.required()`/`viewChild.required()` | Major when the value can be missing at runtime; Minor otherwise |
| Untyped public boundary | exported functions/services without explicit return types; `@Input() data: any`, `input<any>()`, `output<any>()`; `EventEmitter<any>`; library `public-api.ts` exports with `any`; route `data`/`resolve` typed as `any` | Major at a component/library/API boundary; Minor on internal helpers |
| `any` leakage | `http.get<any>()`, `http.get<User>()` treated as validated (generic = cast), `JSON.parse`, `res.json()` (fetch), `postMessage` `event.data`, `TransferState.get` with wrong key type, `Record<string, any>`, untyped third-party libs (`declare module 'x';`), `catch (e: any)` | Major when it crosses an API/storage/message boundary into logic assuming a shape |
| Template type holes | `$any(...)` in templates, `strictTemplates: false`, `strictNullInputTypes`/`strictAttributeTypes` disabled, `CUSTOM_ELEMENTS_SCHEMA`/`NO_ERRORS_SCHEMA` hiding unknown bindings, `?.` chains masking required data, `*ngFor`/`@for` over `any` | Major when it hides a binding error on a main view; Minor otherwise |
| Unjustified suppression | `// @ts-ignore` (prefer `@ts-expect-error` with reason), `// eslint-disable` of `no-explicit-any`/`no-unsafe-*` without reason, file-level `// @ts-nocheck` | Minor; Major when it masks a boundary or return-type error |
| Lying cast | `x as User`, `x as unknown as T`, `<T>x`, `as const` misuse on values that can provably be `null`, another type, or unvalidated input | Major; Critical if it hides a provable contract violation on a write path |
| Return-type violation | function annotated `T` with a reachable path returning `undefined` (allowed only if `strict` off), `Promise<T>` resolving `void`; `never`-returning helper that returns | Critical when the violating path is provably reachable |
| Exhaustiveness | `switch` over a union/enum without `default: assertNever(x)`; NgRx reducer/`on()` handlers missing action types; `@switch` without `@default` for a union | Minor–Major (Major when a new state silently renders nothing or the wrong UI) |
| Model drift | DTO interfaces differing from the backend/OpenAPI (generated client out of date, hand-written interfaces with optional/required mismatch), form models (`FormGroup<...>`, Signal Forms schema) differing from the DTO sent, `Partial<T>` sent where `T` required | Major on request/response models; Minor internal |
| Typed forms disabled | `UntypedFormGroup`/`UntypedFormControl` or `FormBuilder` returning `any`; `form.value` (partial) used where `getRawValue()` needed | Major on submit paths |
| Observable/Promise/Signal confusion | `Observable<T>` used as `T` (missing `async` pipe/`toSignal`); signal read without call (`count` vs `count()`) in TS or template; `Promise` returned where `Observable` expected; `subscribe` returning value assumed sync; `toSignal` without `initialValue`/`requireSync` then treated as non-undefined | Critical if the wrong value is used on a reachable path; else Major |
| Stringly-typed values | roles/status/permissions passed as `string` and compared to literals across modules; route paths and storage keys as raw strings | Minor; Major when a typo silently selects the wrong branch on an authz or payment path |
| DI token typing | `InjectionToken<any>`, `inject(TOKEN) as Foo`, `@Inject('string-token')` | Minor–Major |
| Config absent / loosened | `tsconfig.json` without `strict`; `strict` overridden in `tsconfig.app.json`; `skipLibCheck` hiding app errors; `angularCompilerOptions.strictTemplates: false` (pre-v22 default, or set by the v22 migration); `noImplicitAny: false`; projects/libraries with their own looser tsconfig; spec tsconfig looser than app tsconfig is acceptable only for specs | Major if strict is off for app code; Minor for loose secondary settings (cross-ref angular-engineering-quality for the CI gate) |
Rate each **Blocker / Critical / Major / Minor** by how reachable the hole is and how much a wrong-shaped
value can do once through it. Reserve **Blocker** for a provable violation on a main user path that
corrupts or loses data. Reachability unknown → `Needs verification`, at most Major.

**Type-coverage estimate.** Count `any` occurrences (`: any`, `<any>`, `as any`, `$any(`) and suppression
comments per top-level folder with Grep `count`; count exported functions/methods with and without explicit
return types; report `typed / total` and `any` density per 1k lines. Label it an **estimate**. If
`type-coverage` (npm) output already exists in `security-reports/raw/`, quote it instead.

## Finding format (CLAUDE.md §6, with a type-safety severity)
```
### CQ-TYPE-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/path/file.ts:LINE (+ related: where the value enters, where the shape is assumed, template line)
- **Category:** type-safety — <check name> (compiler/lint rule it maps to, e.g. TS2532, TS18048, NG8107, @typescript-eslint/no-unsafe-member-access, no-non-null-assertion)
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** the concrete wrong-typed value/path and what happens when it reaches the assuming code (see CQ-BUG-NNN if a crash is already reported)
- **Fix:** the corrected type / narrowing / runtime validation (zod/valibot) / config
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed / areas not reviewed; tsconfig files and `angularCompilerOptions` found (or "none").
2. **Type-coverage estimate** — typed exports / total, `any` density, suppression count, labelled an estimate.
3. **Type-safety holes** `CQ-TYPE-NNN`, ordered by severity.
4. **Rating input**: the highest `CQ-TYPE` severity found (consumed by `code-metrics-analyzer` for the
   Reliability rating: A none, B Minor, C Major, D Critical, E Blocker) and the **total remediation minutes**
   (for the technical-debt roll-up; exclude findings marked "see CQ-BUG" to avoid double-counting).
5. **Clean checks** — boundaries fully typed, runtime-validated API responses, strict config enforced.
6. **Cross-references** — runtime crashes → `reliability-bug-analysis` (`CQ-BUG`); CI gate baseline →
   `angular-engineering-quality`; class design → `oop-design-optimization`; vulnerabilities enabled by
   unvalidated input → security agents.

## Self-check before returning
Every hole names where the wrong-typed value enters, where the shape is assumed, and a fix; no finding is
"would be flagged by tsc" without a `file:line`; nothing was established by running a compiler; the coverage
figure is labelled an estimate; overlaps say "see CQ-BUG" instead of double-counting; `CQ-TYPE` IDs never
enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
