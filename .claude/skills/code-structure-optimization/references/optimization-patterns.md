# Optimization Patterns - Angular

Format: **pattern** - how to spot it - why it costs - fix - caveat.
Rule zero: **measure before and after, and never state a speed-up you did not measure.**

## Contents
1. Change detection - 2. RxJS / signals - 3. HTTP - 4. Bundle -
5. SSR - 6. CPU - 7. Dependencies - 8. How to measure - 9. Guardrails

---

## 1. Change detection
- Default change detection on large lists. Fix: `OnPush` or signals.
- `@for` without `track` on reorderable entities.

## 2. RxJS / signals
- `subscribe` without teardown. Fix: `async` pipe, `toSignal`, `takeUntilDestroyed`.
- `effect()` used to copy state instead of `computed`.

## 3. HTTP
- No `timeout` on HttpClient calls that can hang SSR renders.
- Duplicate fetches; missing `shareReplay({ refCount: true })` where appropriate (reset on logout).

## 4. Bundle
- Eager import of heavy chart/editor libraries; prefer `loadComponent` / `loadChildren`.
- Entire icon sets imported.
- Production source maps deployed (also security).

## 5. SSR
- Personalised responses in TransferState bloating HTML.
- Browser-only APIs forcing bail-out from prerender.

## 6. CPU
- Template methods called every cycle; expensive pipes without purity.

## 7. Dependencies
- Unused packages; Angular package version skew is a hygiene finding (`dependency-hygiene-analysis`).

## 8. How to measure
- Bundle: `ng build --stats-json` / source-map-explorer only with human approval. Never run `ng build`
  yourself without approval.
- Runtime: Angular DevTools / Performance panel locally.

## 9. Guardrails
Never weaken sanitization, CSP, interceptors or server authz for speed.
