---
name: appsec-angular-audit
description: "API-layer application security method for Angular v19-v22 applications, including SSR and legacy AngularJS - access control and IDOR first, authentication and session handling, injection, deserialization, SSRF, files and path traversal, crypto, CORS/CSRF/headers, error handling, webhooks, OAuth/OIDC, business logic and races. Guards are UX only; the API must enforce authorization. Preloaded by the appsec-angular-auditor subagent."
---

# AppSec review of Angular

Reference: `../angular-app-security/references/angular-sinks.md` (sinks, safe fixes, SSR, HttpClient,
router). Shared base: `angular-app-security` (triage questions).
Deeper single-lens methods exist; this skill is the breadth pass and cites those lenses instead of
duplicating them: `dom-sanitizer-bypass-audit`, `angular-template-injection-audit`,
`angular-ssr-hydration-audit`, `httpclient-interceptor-xsrf-audit`, `angularjs-legacy-audit`,
`client-bundle-exposure-audit`, `browser-security-headers-csp-audit`, `angular-routing-authz-audit`.

## Ownership
| Topic | Owner | This skill does |
|---|---|---|
| Injection, SSRF, files, generic IDOR on the API/BFF the repo ships | **appsec-angular-audit** | Owns and reports |
| Guard-only authz, returnUrl | `angular-routing-authz-audit` | Spot-check; cite specialist |
| `bypassSecurityTrust*`, innerHTML | `dom-sanitizer-bypass-audit` | Cite; do not re-file the same sink |
| Template/i18n injection | `angular-template-injection-audit` | Cite |
| SSR host trust, TransferState | `angular-ssr-hydration-audit` | Cite; treat `server.ts` as a Node backend when this pass walks sinks |
| Interceptors attaching tokens | `httpclient-interceptor-xsrf-audit` | Cite |
| Authorization matrix depth | `identity-access-audit` | Spot-check IDOR; cite matrix IDs |
| Secrets in `environment*.ts` / `dist/**/browser` | `secrets-credential-audit` / `client-bundle-exposure-audit` | Cite |
| Fail-open defaults | `insecure-defaults-audit` | Cite |

Client-side checks (guards, validators, `*ngIf`/`@if` role flags, interceptors) are **never** a security
boundary. Report missing **server** enforcement.

## Workflow (access control first)
1. **Route and API table** - Angular routes with guards (UX), plus every API the HttpClient services
   call and every `server.ts` / BFF / Nest/Express handler the repo actually ships. Columns:
   authentication and **object-level authorization** on the **server**. A handler that reads or writes
   an object by id without an ownership or tenant filter is an IDOR candidate. If the API is not in
   the repo, mark server authz `Needs verification`.
2. **Authentication (A07)** - OIDC/OAuth libraries, token storage (`localStorage` vs HttpOnly cookie /
   BFF), cookie flags on SSR, reset flows, MFA if the API is in repo, login rate limits on the server.
3. **Injection (A05)** - walk every sink in `angular-sinks.md` back to `ActivatedRoute` params, form
   values, API responses, `postMessage`, SSR `REQUEST` headers. On the Node server: SQL, `child_process`,
   `fs` paths, prototype pollution.
4. **Deserialization, SSRF, files, crypto** - follow the sink reference. SSR relative `HttpClient` URLs
   resolved against `Host`/`X-Forwarded-*` are SSRF (CVE-2026-27739, CVE-2025-62427, CVE-2026-88056) -
   hand depth to `angular-ssr-hydration-audit`. An outbound URL influenced by user input must allowlist
   scheme and host, block private ranges including `169.254.169.254`, and not follow redirects blindly.
5. **Misconfiguration (A02)** - debug flags, CORS with credentials, CSRF (`withNoXsrfProtection`),
   security headers. Fail-open defaults belong to `insecure-defaults-audit`.
6. **Exceptional conditions (A10)** - error interceptor surfacing `err.error.message`, SSR render
   errors returned to the client, fail-open auth in `server.ts`.
7. **Logging (A09)** - auth failures on the API/SSR server; no tokens in `console`.
8. **Inbound webhooks** - if `server.ts` or a co-located API handles webhooks: signature over the raw
   body, constant-time compare, timestamp, idempotency.
9. **OAuth/OIDC** - Authorization Code + PKCE, `state`, exact redirect URI, no implicit flow.
10. **Business logic and races** - client-sent prices, success-query-param grants, API races. Full walk
    belongs to `business-logic-abuse-audit`.

Frameworks in scope: Angular v19-v22, Angular SSR (`@angular/ssr`), legacy AngularJS 1.x.

## SSRF - concrete allowlist and DNS-rebinding check
Any outbound request from `server.ts`, a BFF, or browser code that fetches a user-influenced URL is an
SSRF candidate (browser SSRF is usually CORS-limited; the SSR server is the high-impact case). A safe
fetcher must allowlist scheme and exact host; resolve DNS and block private/link-local ranges including
`169.254.169.254`; disable or re-validate redirects; set timeouts. `allowedHosts: ['*']` on
`@angular/ssr` disables host allowlisting (CVE-2026-27739).

## OWASP API Security Top 10 (2023) cross-check
Tag API findings: API1 BOLA; API2 Broken Authentication; API3 mass assignment / over-exposed fields;
API4 unrestricted consumption; API5 BFLA; API6 business-flow abuse; API7 SSRF; API8 misconfiguration;
API9 inventory (debug routes on `server.ts`); API10 unsafe consumption of API responses (trusting
third-party JSON into `bypassSecurityTrustHtml`).

## Checklist
- [ ] Server entry table with authn and object-level authz; guards not counted as enforcement
- [ ] Token storage and OAuth/OIDC
- [ ] Injection sinks traced to sources (browser and `server.ts`)
- [ ] SSRF, files, crypto
- [ ] Misconfiguration, errors, logging
- [ ] Webhooks if present
- [ ] Specialist applicability named for hand-off

## Common false positives
- Parameterised queries on the server ORM; Angular interpolation `{{ }}` (escaped by default).
- A guard that only redirects when the API (in repo) enforces authorization - report server Clean.
- Constant-time compares already in use on webhook/cron secrets.
- A missing client-side guard when the server route enforces authorization; report the server gap, not the UI.
- Publishable keys in `environment.ts` that are public by design (still check restrictions).

## Output contract
1. Files reviewed / areas not reviewed (with reason). Name whether the API lives in this repo.
2. Route/API table: `kind (route/http-call/ssr/bff) | method | path | handler file:line | guard (UX) | server authn | server object authz`.
3. Findings in CLAUDE.md §6 format, area `APP` (use `CLIENT`/`SSR`/`DOS`/`CRED` where the root cause belongs), numbered from 001.
4. Clean checks (one line each, with `file:line`).
5. Cross-references to the specialist lenses listed above.

## Self-check before returning
Every finding names the attacker-controlled source, the sink, the missing control and the entry point;
no finding treats a guard, interceptor or template role check as authorization; reachability unknown ->
`Needs verification`, max Medium.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
