---
name: identity-access-audit
description: "Identity and access-control audit for Angular applications, including SSR. Builds an authorization matrix over routes, guards and the API they call; audits UI-only auth, BOLA/BFLA on the API, client-supplied role/tenant, JWT/token storage, OAuth/OIDC, interceptors attaching credentials, and multi-tenant identity. Router guards are not server authorization. Read-only, static, never tests logins or forges tokens. Preloaded by identity-access-auditor."
---

# Identity and access-control audit (Angular)

Deep reference: `references/identity-access.md`. Shared base: `angular-app-security`,
`../angular-app-security/references/angular-sinks.md` §3 HttpClient and §5 Router,
`../angular-app-security/references/credential-containment.md` (INV-03/07/08).
Standards: OWASP Top 10:2025 A01 and A07, OWASP API Top 10 API1/API2/API3/API5, ASVS 5.0, RFC 8725.

Router guards (`canActivate`, `canMatch`) hide UI. They do not protect the API. Every HttpClient call
and every SSR/`server.ts` handler needs a server-side check.

## Ownership
| Topic | Owner | This skill does |
|---|---|---|
| Authorization matrix, BOLA/BFLA, tokens, OAuth | **identity-access-audit** | Owns and reports |
| Guard inventory and returnUrl | `angular-routing-authz-audit` | Matrix includes guard as UX column; cite specialist for routing depth |
| Interceptor origin allowlist | `httpclient-interceptor-xsrf-audit` | Inventory which calls carry credentials; cite interceptor IDs |
| SSR cookie forwarding and host trust | `angular-ssr-hydration-audit` | Record SSR identity forwarding |
| Injection, SSRF, generic IDOR | `appsec-angular-audit` | Cite same `file:line` if already reported |
| Token in bundle / `environment*.ts` | `secrets-credential-audit` | Cite INV-05/INV-08 |
| Password hash / JWT key (if API in repo) | `crypto-code-audit` | Cite |
| Fail-open auth defaults | `insecure-defaults-audit` | Cite |

## Workflow
1. **Identity model** - Grep seeds in the reference: `canActivate`, `angular-oauth2-oidc`,
   `angular-auth-oidc-client`, MSAL, Auth0, `HttpInterceptor`, `localStorage` tokens, SSR cookie
   forwarding. Write down principals, how each authenticates, where role/tenant claims live, and where
   the **server** decision is made. Guards are not that decision.
2. **Authorization matrix** - two linked tables:
   (a) Angular routes: path, guard present?, role in template?;
   (b) API / `server.ts` / BFF routes those services call: authn, role, object-level ownership/tenant,
   tenant source. If the API is out of repo, server cells are `Needs verification`.
   Flag: UI-only admin; BOLA on API ids; client-supplied `role`/`tenantId` in HttpClient bodies;
   mass assignment via `form.getRawValue()`.
3. **Authentication flows** - OIDC PKCE vs implicit; login on the API if present; MFA; reset tokens.
4. **Token validation and storage** - access/refresh tokens in `localStorage`/`sessionStorage` when an
   HttpOnly cookie or BFF is available (INV-08); JWT `algorithms`/`aud`/`iss`/`exp` on the server;
   interceptor must allowlist API origins before attaching `Authorization`.
5. **OAuth 2.1 / OIDC** - `state`, `nonce`, PKCE, exact redirect allowlist, no token in URL fragment
   for new apps.
6. **Non-human identities** - API keys in the SPA are public; server-to-server keys on SSR must stay
   off `dist/**/browser`. Cron/webhook secrets if `server.ts` exposes those routes.
7. **Multi-tenant** - tenant from verified token/session on the server, not from a client header the
   user can set, unless the API re-binds it.
8. **Rate** - CLAUDE.md §7. Unauthenticated BOLA/BFLA on sensitive API data = Critical; low-privilege
   escalation or cross-tenant read = High. Unconfirmed API checks -> `Needs verification`, max Medium.

## Checklist (status every item)
- [ ] Identity model written (principals, authenticators, claim sources, server decision site)
- [ ] Route table with guards marked UX only
- [ ] API / `server.ts` matrix with authn, role, object-level, tenant source
- [ ] Inconsistent siblings (route vs API, v1 vs v2, lazy admin vs public chunk calls)
- [ ] BFLA: admin API not relying on hidden UI
- [ ] BOLA: object ids checked on the server
- [ ] Client-supplied role/tenant/userId rejected
- [ ] Mass assignment via `getRawValue()` / spread bodies
- [ ] Token storage and interceptor origin allowlist
- [ ] OAuth PKCE/state/redirect allowlist
- [ ] NHI inventory by NAME
- [ ] Multi-tenant source is server-side

## Authentication and session notes
- Prefer Authorization Code + PKCE (`angular-oauth2-oidc` / `angular-auth-oidc-client` `responseType: 'code'`).
  Implicit flow and tokens in the URL fragment are findings.
- Refresh tokens in `localStorage` remain readable after any XSS (`bypassSecurityTrust*` chain).
- SSR must forward the incoming cookie to the API only for the current request; module-level session
  caches leak across users (cite `angular-ssr-hydration-audit` for CVE-2025-59052 class races).
- Login, reset and MFA enforcement live on the API. Angular form validators are UX.
- `withCredentials: true` plus reflected CORS on the API is session theft; cite HttpClient specialist
  for the client half and appsec for the API CORS half.

## Token validation (when the verifying server is in this repo)
For every `jwtVerify` / `jsonwebtoken.verify` on `server.ts` or a BFF: signature verified, algorithms
pinned, `exp`/`aud`/`iss` checked, key not taken from the token (`jku`/`x5u`). Browser code that
`jwtDecode`s a token for display is not verification.

## Angular identity deep-dive (patterns to grep and how to judge them)
| Pattern | Where | Judge |
|---|---|---|
| `CanActivateFn` / `CanMatchFn` / `CanActivateChildFn` returning `localStorage.getItem('role') === 'admin'` or a decoded-JWT claim | `app.routes.ts`, `*.guard.ts` | UX only. Finding only if the matching API / `server.ts` route has no server check (BFLA, CWE-602). `canMatch` keeps the lazy chunk from loading but the chunk is still downloadable from `dist/` |
| `withComponentInputBinding()` + `@Input() / input() userId` from route params | components | Route params become inputs: never treat them as the caller's identity. Under v22 `paramsInheritanceStrategy: 'always'` child routes inherit parent params, so `:tenantId` from a parent can silently feed a child's request |
| Role checks in templates (`@if (user.isAdmin)`) | `*.html` | Hiding UI is not authorization. Pair each with the API call it guards |
| `jwtDecode(token).roles` / `atob(token.split('.')[1])` | services | Display only. If its result decides a request body field (`role`, `tenantId`, `ownerId`), flag client-supplied authority |
| `OAuthService.configure({ responseType: 'token' })`, `oidc: true` without `code` | `auth.config.ts` | Implicit flow (deprecated by OAuth 2.1 / RFC 9700). Require code + PKCE |
| `MsalInterceptor` `protectedResourceMap` with wildcard `*` or broad origins | `app.config.ts` | Tokens sent to every origin (INV-07). Exact origins only |
| `angular-auth-oidc-client` `secureRoutes` empty or overly broad | config | Same as above; also check `silentRenew` + refresh tokens in `localStorage` (`storage: localStorage`) |
| `HttpContextToken` used to skip auth (`SKIP_AUTH`) | interceptors | Make sure only public endpoints set it; a skip token on an admin call hides missing auth in tests |
| SSR `REQUEST` cookie forwarded with `inject(REQUEST)?.headers.get('cookie')` | services | Forward only to the app's own API origin, only during this request; never stored in a service field of a root singleton |
| Logout | auth service | Must revoke refresh token server-side, clear storage, clear the ngsw data cache and `TransferState`; client-only logout leaves a valid session |
| Impersonation / "view as" | admin UI | Server must record the real actor, time-limit it and block privileged actions; a client flag is never enough |

**Severity anchors:** guard-only admin page whose API returns other users' data without auth = Critical;
token sent to a third-party origin by an interceptor = High; implicit flow in a new app = Medium;
display-only `jwtDecode` = no finding (record as Clean with `file:line`).

## OWASP Non-Human Identities Top 10 (2025) coverage
After step 6, fill Covered / Partial / Human input needed. SPA publishable keys are not NHIs with
privilege; server service accounts are. Cite secrets and container-iac IDs.

| Item | What this skill checks |
|---|---|
| NHI1 Offboarding | Unused API keys named in environment or server config |
| NHI2 Secret leakage | Cite INV findings; do not duplicate |
| NHI3 Third-party NHI | OAuth clients, analytics keys with write scope |
| NHI4 Insecure authentication | Static shared server keys vs workload identity |
| NHI5 Overprivilege | Server key scope vs calls in `server.ts` |
| NHI6 Cloud deploy identity | Cite container-iac |
| NHI7 Long-lived secrets | Rotation/expiry visible in code |
| NHI8 Environment isolation | Same server secret in every `environment*.ts` via fileReplacements |
| NHI9 Reuse | One key shared by SPA and SSR server |
| NHI10 Human use of NHI | Service credentials in README how-tos |

## Finding conventions
Area `APP` for authz/authn; `CRED` for token storage and interceptor leaks; `CLIENT` when the gap is
browser-only defence in depth **and** the API is confirmed to enforce. Prefer APP on the API gap.

## Common false positives
Guard plus API check in repo - Clean, cite the API line; public routes with no guard; interceptor that
allowlists `new URL(req.url, location.origin).origin`; tokens held in memory only with a BFF cookie.

## Output contract
1. Files reviewed / areas not reviewed. State whether the API is in this repo.
2. **Authorization matrix**: `route | guard (UX) | API method/path | server authn | role | object-level | tenant source | verdict`.
3. **Identity inventory**: human auth methods; token types (storage, lifetime, validation `file:line`);
   service identities by NAME. NHI coverage table.
4. Findings CLAUDE.md §6, areas `APP`/`CRED`/`CLIENT`.
5. Clean checks with `file:line`.
6. Cross-references.
7. Limitations (IdP console, API not in repo).

## Self-check before returning
Every matrix row for data access has a server cell; no finding treats `canActivate` as authorization;
no token or secret value appears; nothing executed; no login attempted.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
