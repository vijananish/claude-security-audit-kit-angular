---
name: business-logic-abuse-audit
description: "Business-logic abuse analysis for Angular applications, including SSR. Builds a value map (money, credits, inventory, entitlements, referrals) and a state-machine map, then walks each as an abuser: payment/webhook trust on the API or server.ts, client-controlled price/plan from the browser, illegal transitions, race-to-redeem, referral/trial farming, bulk export, stale entitlements, self-approval and UI-only plan checks (router guards). OWASP API6, CWE-840/362/841. Findings SEC-APP/DATA. Preloaded by business-logic-abuse-auditor."
---

# Business-logic abuse audit (Angular)

Angular screens and guards are not the authorization or billing boundary. Value changes happen on the
API the app calls (or in `server.ts` BFF routes). Walk those handlers as an abuser. A disabled Buy
button and `canActivate` returning false are not controls.

References: `references/business-logic.md`,
`../angular-app-security/references/angular-sinks.md`.
Standards: OWASP API6:2023, API4:2023; CWE-840/362/841/345/639/20/1284/190/682/799/770.

## Ownership
- `angular-routing-authz-auditor`: who may navigate. You: whether the API still performs the priced action.
- `httpclient-interceptor-xsrf-auditor`: token attachment. You: value abuse of an allowed call.
- `appsec-angular-auditor`: injection, IDOR, webhook signature hygiene on the server.
- `identity-access-auditor`: who may call the endpoint.
- `concurrency-async-reviewer`: check-then-act correctness. You: attacker gain.
- `data-layer-auditor`: tenant isolation. You: ledger integrity.
- `test-adequacy-reviewer`: invariants-as-tests.
Do not cite agents that are not in this kit.

## Workflow
### 1. Value map
Grep `references/business-logic.md` §1 (`price`, `amount`, `credits`, `plan`, `coupon`, `trial`).
Use HttpClient service methods and `server.ts` handlers as entry points, not click handlers.
For every asset record: what it is, where it is stored, every call that increases it, every call
that decreases or consumes it, and the invariant (credits never increase without a verified payment
event; one trial per person; plan checks happen on the API).

### 2. State-machine map
Order/payment/subscription/refund/invitation/approval: states, field, transitions, and whether the
**API** guards the transition in the same atomic write.

### 3. Abuser walk
1. **Payment and webhook trust** - if this repo contains webhook handlers, signature over the raw
   body, timestamp, event-id dedup, amount re-read from the verified provider object. Browser success
   query params never grant. A checkout component that writes `plan=pro` into NgRx after redirect is
   not a grant if the API still checks the subscription.
2. **Client-controlled values** - price, quantity, discount, plan id, seats, trial length from the
   HttpClient body or `form.getRawValue()`. Negative, zero, fractional, huge, NaN. The API must look
   up catalogue prices. Float money on a BFF is abusable.
3. **Workflow enforcement** - step skipping, reviving cancelled objects, out-of-order webhooks,
   re-entering a completed checkout route.
4. **Race-to-redeem** - check-then-act on the API without a lock or unique constraint. Cite read and
   write lines when the API is in repo. Double-click in the UI is not the race; concurrent API calls are.
5. **Where the limit lives** - UI only, per-tab memory, per-IP only, interceptor retry multiplying POSTs.
6. **Farming** - signup bonuses, trials, referrals: email aliases, self-referral, reward on signup
   instead of on a paid event, reward not clawed back on refund.
7. **Expensive actions** - unbounded export/search/SMS/PDF called from the UI without a server volume
   cap (API4/API6).
8. **Entitlement freshness** - plan cached in the client (`localStorage`, NgRx) after downgrade;
   `*ngIf="user.isPro"` or `canActivate` without an API check.
9. **Approvals** - maker == checker; bulk approve skipping per-item checks.
10. **SSR grant paths** - `server.ts` routes that award credits from query params or unsigned webhooks.

### 4. Confirm and rate
Unauthenticated minting of money -> Critical; low-privilege double-spend -> High. If the API is not in
this repo, client-trusted fields are `Needs verification` against the backend contract, max Medium
unless the client is clearly the grant path (success query param awarding credits in this repo).

## Area codes
`SEC-APP-NNN` logic, workflow, pricing, webhooks, farming, limits. `SEC-DATA-NNN` ledger integrity.

## Checklist
- [ ] Value map with invariants
- [ ] State machines and API transition guards
- [ ] Webhook/payment trust (or N/A)
- [ ] Client-controlled price/quantity
- [ ] Races, limits, farming, expensive actions
- [ ] UI-only plan/entitlement gates
- [ ] Approvals

## Common false positives
Price displayed in the UI but looked up on the server; webhook verified on raw bytes; unique constraint
on provider event id; `canActivate` plus an API that re-checks the plan.

## Angular-specific abuse patterns
- **Client-computed totals.** Price, discount, tax, quantity limits or plan entitlements computed in a
  component, `computed()` signal, NgRx selector or reactive-form validator and then POSTed. The server must
  recompute. Grep request bodies built from `form.getRawValue()` / `{ ...state }` for `price`, `total`,
  `amount`, `discount`, `plan`, `credits`, `role`.
- **Disabled-is-not-denied.** `[disabled]="!canRefund"` buttons and `@if (isPremium)` blocks hide UI only;
  the HttpClient call behind them must be authorised by the API. List each hidden action with its endpoint.
- **Double submit / race to redeem.** `exhaustMap` vs `mergeMap` on submit streams, missing
  `Idempotency-Key` headers, retry interceptors (`retry()`, `retry({ count })`) that replay non-idempotent
  POSTs, and service-worker background replays. Client-side de-duplication is UX; the server must use an
  idempotency key or a unique constraint.
- **State machines in the client.** Wizard steps (`canDeactivate`, step guards) that let a user jump to
  "confirm" by URL. The server must check the previous state.
- **Feature flags and trials.** Flags read from `environment*.ts`, `localStorage` or a public config JSON
  that unlock paid features are user-editable. Entitlements belong on the server.
- **Optimistic updates in NgRx / SignalStore.** UI shows success before the server confirms; on failure
  the store must roll back, otherwise users act on a state that never happened (integrity, not security,
  unless money moves).
- **Bulk export / scraping.** Infinite-scroll services or `httpResource` loops that page through
  `/api/*` with no server-side rate limit or page-size cap (API4/API6:2023).
- **Coupon and referral fields** validated only by a synchronous/async validator in the form.

## Output contract
1. Files reviewed / areas not reviewed. State whether billing API code is in this repo.
2. Value & workflow map: `Asset / state machine | Entry points (file:line) | Invariant | Enforced where | Gap`.
3. Abuse-case table: `ID | Actor | Steps | Gain | Invariant violated | Finding ID or blocked by file:line`.
4. Findings with `- **Abuse case:**` and `- **Invariant violated:**` after Attack scenario.
5. Invariants to encode as tests (descriptions only).
6. Clean checks with `file:line`.
7. Cross-references.
8. Limitations (API out of repo, provider dashboard).

## Self-check before returning
Value map first; every finding has entry point, abuse steps, gain, invariant, `file:line`; no exploit
code; no secret values; guards not treated as billing controls.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
