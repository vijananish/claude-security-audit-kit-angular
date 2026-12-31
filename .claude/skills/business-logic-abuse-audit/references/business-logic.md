# Business-logic abuse catalogue (Angular)

Grep `**/*.{ts,html}`. The browser is untrusted. Abuse cases target the API the app calls.

Standards: OWASP API6:2023, API4:2023; CWE-840, 362, 841, 345, 639.

## 1. Find the value
Look for `price`, `amount`, `credits`, `plan`, `coupon`, `trial` in services and DTOs, and for the HTTP
methods that POST them. A disabled Buy button is not a control.

## 2-3
Client-sent price/quantity; HttpClient body fields the API trusts.

## 4
If this repo contains webhook handlers (`server.ts` or a Node API), verify signatures. Browser code must
not be the grant path for a success query param.

## 5-10
Races, idempotency, state machines, rate limits, farming - on the API.

## 11
Unbounded export/search called from the UI without a server volume cap.

## 12
`canActivate` / `*ngIf="user.isPro"` without an API check.

## 13-14
Background jobs if present; invariants-as-tests for the API.
