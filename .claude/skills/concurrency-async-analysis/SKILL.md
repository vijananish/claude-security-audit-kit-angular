---
name: concurrency-async-analysis
description: "Concurrency and async-correctness analysis for Angular apps (RxJS 7, signals, zoneless change detection, HttpClient, NgRx/SignalStore effects, @angular/ssr on Node/Express). Finds wrong flattening operators (mergeMap/switchMap/concatMap/exhaustMap races, lost or duplicated writes), subscription leaks, nested subscribes, unhandled Observable errors that kill streams, shared replay caches leaking stale or other-user data, signal effect misuse (writes in effects, cycles, untracked reads), zoneless change-detection gaps, token-refresh stampedes in interceptors, out-of-order responses, double submits, cross-request state in SSR (module-level singletons, root services holding per-request data), blocking work on the SSR event loop and missing timeouts. Each finding names the interleaving with file:line and a fix. Read-only, static. Preloaded by concurrency-async-reviewer; use via /quality-gate, /review-panel or /run-agents async."
---

# Concurrency & async analysis — RxJS, signals and SSR interleavings

Bugs that only appear **when things overlap**: a user types fast, two responses arrive out of order, a token
expires while five requests are in flight, two SSR requests share one Node process. They pass every
single-step test and fail in production. Findings use `CQ-ASYNC-<NNN>`. Read-only, static: never run the code,
its tests or the dev server, and never load-test it. `CQ-` findings are **not** added to `findings.json`/SARIF.

Scope boundary: this is the **async/concurrency correctness** pass. Timeout/retry/backoff *policy* (values,
budgets) belongs to `resilience-sre-reviewer` — you own whether a timeout or cancellation is *correct*
(applied, propagated, not swallowed). Single-threaded bug patterns belong to `reliability-bug-analysis`.
A race that leaks data **across users/requests** (SSR cross-request state, shared `shareReplay` cache after
logout) is also a security issue: report it here as `CQ-ASYNC` and add a Security cross-reference to
`angular-ssr-hydration-auditor` / `appsec-angular-auditor`; never rate it as a vulnerability yourself.

## Checks (Grep for the pattern, then read in context to confirm it runs concurrently and is reachable)
| Issue | What to look for | Severity guide |
|---|---|---|
| Wrong flattening operator | `mergeMap` for search/typeahead/route-param loads (out-of-order results overwrite newer ones -> use `switchMap`); `switchMap` for writes (POST/PUT/DELETE cancelled mid-flight -> use `concatMap`/`exhaustMap`); `concatMap` behind a fast trigger queuing unbounded work; NgRx effects using `switchMap` for saves | Critical when a write is cancelled/duplicated or wrong data is shown for the selected entity; Major otherwise |
| Nested subscribe | `subscribe` inside `subscribe` (no cancellation, ordering lost, inner leaks) | Major |
| Subscription leak | `subscribe()` in components/services without `takeUntilDestroyed()`, `DestroyRef`, `async` pipe or `toSignal`; `interval`/`fromEvent`/`valueChanges`/`router.events`/WebSocket streams never unsubscribed; manual `Subscription` not unsubscribed in `ngOnDestroy` | Major for infinite streams on frequently created components; Minor for completing HTTP calls |
| Stream killed by error | `catchError` placed outside the inner observable so one failed request completes the outer stream (search box stops working); missing `catchError` in NgRx effects (effect dies) | Major |
| Shared cache leakage | `shareReplay(1)` / `shareReplay({ bufferSize: 1, refCount: false })` in root services caching user-specific data and not reset on logout/tenant switch; `BehaviorSubject` stores in root services not cleared; resource/`httpResource` caches keyed without user | Blocker if another user/tenant on the same browser (or SSR process) sees the data; Major for stale data |
| Double submit / re-entrancy | submit handlers without `exhaustMap`/pending flag/disabled button; idempotency key missing on payment/order calls; `(click)` handler `async` without guard | Critical for money/orders; Major otherwise |
| Token refresh stampede | interceptor that, on 401, calls refresh per failed request (N parallel refreshes, refresh-token rotation invalidates the others), no shared in-flight refresh (`shareReplay`/single promise), retry loop without limit | Critical (logs users out / loops); Major otherwise |
| Out-of-order async state | async `ngOnInit` loads that set state after the user navigated away; route param changes without cancelling the previous load; `effect()`/`resource` loaders without abort signal (`resource({ loader: ({ abortSignal }) => ... })`) | Major |
| Signal effect misuse | `effect()` writing signals to derive state (use `computed`/`linkedSignal`), effects that read and write the same signal (cycles, NG0600-type errors), side effects inside `computed`, `untracked` missing around non-dependency reads, effects started in services with no cleanup (`onCleanup`) | Major when it causes loops or stale UI; Minor otherwise |
| Zoneless change-detection gaps | zoneless (default in v21+, `provideZonelessChangeDetection`) code mutating plain fields in `setTimeout`/third-party callbacks/`subscribe` without signals or `markForCheck` (UI does not update); code relying on `NgZone.onStable`/`zone.js`-patched APIs; `ngZone.runOutsideAngular` work that later mutates state | Major (UI silently stale) |
| Lifecycle ordering assumptions | reading `@ViewChild`/`viewChild()` in `ngOnInit`; DOM measurement before render instead of `afterNextRender`/`afterEveryRender`; relying on `effect` execution order | Minor–Major |
| SSR cross-request state | module-level `let`/`Map`/caches in code that runs on the server; root services storing per-request user data; `REQUEST` data copied into singletons; custom bootstrap without `BootstrapContext` (CVE-2025-59052 class); zone.js `AsyncLocalStorage` context bleed (GHSA-2frp-8q8f-mmw7) on unpatched versions | Blocker if one user's data can render for another; Critical otherwise |
| SSR event-loop blocking | synchronous `fs.readFileSync`, large `JSON.parse`, crypto or regex on user input in `server.ts` or during render; `await` chains without timeout on backend calls during render (one slow API pins every render) | Critical on the hot render path; Major elsewhere |
| Timeout / cancellation correctness | HttpClient calls without `timeout()` on critical paths; `firstValueFrom` on never-completing streams; `AbortController` not wired for `fetch`-based calls; SSR `HttpClient` calls not bounded by the render timeout | Major; Critical if a stuck call blocks SSR responses |
| `forkJoin`/`combineLatest` semantics | `forkJoin` on a source that never completes (never emits); one failing inner call discards all others without per-call `catchError`; `combineLatest` firing with partial initial values | Major |
| Web Workers / BroadcastChannel / storage events | shared state between tabs via `localStorage` `storage` events without versioning; workers posting messages without origin/type checks | Minor–Major |
| Style-level misuse | `toPromise()` (deprecated), `async` functions with no `await`, `subscribe` used only to assign a field where `toSignal`/`async` pipe would do | Minor |
Rate each **Blocker / Critical / Major / Minor** by how likely the interleaving is in real use and how bad the
outcome is: Blocker for cross-user leakage; Critical for lost/duplicated writes or money; Major for leaks,
dead streams and stale UI; Minor for style. Unknown reachability → `Needs verification`, at most Major.

## Finding format (CLAUDE.md §6, with a reliability severity)
```
### CQ-ASYNC-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/path/file.ts:LINE (+ related)
- **Category:** concurrency-async
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** the interleaving that triggers it (e.g. "user selects order 1 then order 2; the slower
  response for order 1 arrives last via mergeMap and the page shows order 1 under order 2's heading")
- **Fix:** the corrected code (e.g. `switchMap`, `exhaustMap`, `takeUntilDestroyed()`, shared refresh, `computed`)
- **Remediation effort:** ~minutes (for the debt roll-up)
- **Cross-reference:** (optional) resilience-sre-reviewer / angular-ssr-hydration-auditor / appsec-angular-auditor
```

## Output contract
1. Files reviewed / areas not reviewed (name the concurrency model found: RxJS-heavy, signals, NgRx, zoneless or zone.js, SSR).
2. **Concurrency findings** `CQ-ASYNC-NNN`, ordered by severity.
3. **Rating input**: the highest `CQ-ASYNC` severity found (consumed by `code-metrics-analyzer` alongside
   `CQ-BUG` for the A–E Reliability rating: A none, B Minor, C Major, D Critical, E Blocker) and the total
   remediation minutes (for the technical-debt roll-up).
4. **Clean checks** — concurrency-sound areas worth noting (correct operators, `takeUntilDestroyed`, shared refresh).
5. **Cross-references** — timeout/retry policy → `resilience-sre-reviewer`; single-threaded bugs →
   `reliability-bug-analysis`; cross-user/SSR races → **Security:** `angular-ssr-hydration-auditor` /
   `appsec-angular-auditor`.

## Self-check before returning
Every finding names a concrete interleaving (not "might be racy") and a fix with remediation minutes;
operators are confirmed by reading the stream, not by name alone; cross-user races carry a Security
cross-reference but no vulnerability rating; no secret values appear; `CQ-ASYNC` IDs never enter
`findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
