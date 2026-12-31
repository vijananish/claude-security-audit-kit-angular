---
name: httpclient-interceptor-xsrf-audit
description: Angular HttpClient, interceptor and XSRF audit method - functional (HttpInterceptorFn, withInterceptors) and class (HTTP_INTERCEPTORS, withInterceptorsFromDi) interceptors that attach bearer tokens, API keys or tenant headers, origin checks on the final absolute URL (third-party, absolute, protocol-relative and backslash URLs), XSRF protection (withXsrfConfiguration, withNoXsrfProtection, HttpXsrfTokenExtractor, CVE-2025-66035 and its 2026 incomplete-fix GHSA-jfgx-762w-99vr), withCredentials and CORS assumptions, token storage (localStorage, sessionStorage, IndexedDB, cookies) and refresh races, auth libraries (angular-oauth2-oidc, angular-auth-oidc-client, MSAL Angular, Auth0 Angular, Firebase/AngularFire, Keycloak), error interceptors that log or surface sensitive data, HttpContext flags, Fetch (default in v22) vs XHR, httpResource, and URL building from user input. Findings SEC-CLIENT / SEC-CRED. Preloaded by httpclient-interceptor-xsrf-auditor.
---

# HttpClient, interceptor and XSRF audit

Single question: **can a user token, API key or XSRF token be sent to a host that should never receive it,
or can a state-changing request be forged against the user's session?** Shared base: `angular-app-security`
(`../angular-app-security/references/credential-containment.md` INV-07/INV-08, `../angular-app-security/references/angular-sinks.md` §HTTP).

## Inputs
Scope; recon (API base URLs, auth library, interceptor list, cookie vs bearer auth, SSR yes/no); lockfile
versions of `@angular/common` and the auth library; `app.config.ts`.

## Workflow
1. **Version gate.** `@angular/common` below 19.2.16 / 20.3.14 / 21.0.1 = CVE-2025-66035 (XSRF header added
   to protocol-relative `//host` URLs); below the latest 21.2.x / 22.x patch = GHSA-jfgx-762w-99vr (Oct 2026,
   incomplete fix via URL parsing discrepancy). Hand version upgrades to supply-chain-config-auditor; here
   decide reachability (does any request URL come from data?).
2. **Interceptor inventory.** Grep `HttpInterceptorFn`, `withInterceptors(`, `HTTP_INTERCEPTORS`,
   `implements HttpInterceptor`, `withInterceptorsFromDi`. Record order (it matters: a retry or URL-rewriting
   interceptor placed after the auth interceptor changes what the auth interceptor saw). For each one that
   adds `Authorization`, `X-Api-Key`, tenant, cookie or signature headers: does it check
   `new URL(req.url, location.origin).origin` (or `startsWith(environment.apiBase + '/')` with a trailing slash)
   against an allowlist? Patterns that **fail**: no check; `req.url.includes('api')`; `startsWith('http')`;
   `startsWith(apiBase)` without trailing slash (`https://api.example.com.evil.tld`); regex without anchors;
   relative-URL test (`!req.url.startsWith('http')`) that treats `//evil.tld/x` or `\\evil.tld` as relative.
   Library equivalents: angular-oauth2-oidc `resourceServer.allowedUrls` + `sendAccessToken`;
   angular-auth-oidc-client `secureRoutes`; MSAL `protectedResourceMap`; Auth0 `httpInterceptor.allowedList`;
   `@auth0/angular-jwt` `allowedDomains` / `disallowedRoutes`. Wildcards or empty lists that match everything =
   finding.
3. **URL construction from data.** `http.get(url)` where `url` (or a path segment) comes from route params,
   query strings, API responses (pagination `next` links, HATEOAS links, file URLs), postMessage, or CMS.
   Token-bearing interceptors + attacker-chosen absolute URL = token theft (INV-07). Path segments not
   encoded (`encodeURIComponent`) allow `../` traversal to other API routes (client-side path traversal / CSPT,
   CWE-22 on the client): a GET to `/api/users/${id}` with `id = '../admin/...'` re-targets an authenticated
   request; combined with a state-changing method it is a CSRF-like primitive.
4. **XSRF.** Cookie-based session? Then: `withXsrfConfiguration({ cookieName, headerName })` matches the
   backend; `withNoXsrfProtection()` present = finding unless the backend uses only bearer tokens or
   SameSite=Strict plus an Origin check. Angular sends the header only for mutating methods to relative URLs
   (same-origin); APIs on another origin (e.g. `api.example.com` from `app.example.com`) get **no** XSRF header -
   confirm the backend's CSRF defence (SameSite, Origin/Referer check, custom header requirement). Backend
   accepts state changes on GET? Hand to appsec-angular-auditor.
5. **withCredentials and CORS.** `withCredentials: true` on requests to third parties; backend CORS echoing
   `Origin` with `Access-Control-Allow-Credentials: true` (if backend in repo); `credentials: 'include'` in raw
   `fetch`.
6. **Token storage and lifecycle (INV-08).** `localStorage.setItem('token'|'access_token'|'refresh_token'|...)`,
   `sessionStorage`, IndexedDB, NgRx state persisted with `ngrx-store-localstorage`, cookies set from JS without
   `Secure`/`SameSite`. Refresh tokens in JS-readable storage = High when any XSS exists (cross-reference
   dom-sanitizer findings). Prefer BFF/HttpOnly cookies, or in-memory access tokens + refresh via HttpOnly cookie,
   or OAuth 2.1 code flow with PKCE (implicit flow = finding). Token in URL query (`?access_token=`), in route
   params, `window.name`, or logged.
7. **Refresh races.** 401 interceptor that triggers parallel refreshes (no shared `Observable`/`shareReplay`/
   lock), replays non-idempotent POSTs, loops on refresh failure, or keeps the old token after logout.
8. **Error interceptors and logging (INV-03/INV-10).** `catchError` that logs `HttpErrorResponse` with
   `headers`, request body or `url` with tokens to console/Sentry/Datadog; toast/dialog showing server error
   bodies (stack traces, SQL) to users; global `ErrorHandler` forwarding everything.
9. **HttpContext and bypasses.** `HttpContextToken`s like `SKIP_AUTH`, `BYPASS_INTERCEPTOR` set from data;
   `HttpBackend` injected directly (`new HttpClient(handler)`) to skip interceptors - list where and why.
10. **Transport differences.** v22 default is Fetch (`withFetch()` deprecated; `withXhr()` opts back). With Fetch,
    redirects are followed by the browser and `reportProgress` semantics changed; `keepalive`, `priority`,
    `cache`, `credentials`, `mode` options on requests - check `credentials: 'include'` and `cache` on personal
    responses. `httpResource()` (signal-based) goes through the same interceptors - include it in the inventory.
11. **JSON and response handling.** `responseType: 'text'` then `JSON.parse` + `eval`-like use; JSONP
    (`withJsonpSupport`, `HttpClientJsonpModule`) to untrusted endpoints = script injection.

## Checklist
- HTTP-01 `@angular/common` version vs XSRF advisories.
- HTTP-02 Interceptor inventory and order.
- HTTP-03 Origin allowlist in every credential-adding interceptor / library config.
- HTTP-04 Request URLs or path segments from data (absolute URL steering, CSPT).
- HTTP-05 XSRF config vs backend; cross-origin API CSRF defence.
- HTTP-06 `withNoXsrfProtection` usage.
- HTTP-07 `withCredentials` / `credentials: 'include'` targets.
- HTTP-08 Token storage location and flow type.
- HTTP-09 Tokens in URLs / logs / window.name.
- HTTP-10 Refresh logic races and logout invalidation.
- HTTP-11 Error interceptors and global ErrorHandler data exposure.
- HTTP-12 HttpContext bypass tokens and direct HttpBackend use.
- HTTP-13 Fetch/XHR option differences; httpResource coverage.
- HTTP-14 JSONP and unsafe response parsing.

## Severity
Bearer/refresh token sent to an attacker-chosen host = **High** (Critical if long-lived, admin, or no user
interaction needed). XSRF disabled on a cookie-session app with state-changing endpoints = High. Tokens in
localStorage with no known XSS = Medium (defense-in-depth), High if an XSS finding exists. Missing trailing slash
in an origin prefix check = Medium unless a data-driven URL reaches it.

## Common false positives
- Interceptor only adds `Accept-Language` or correlation IDs.
- Absolute URLs that are compile-time constants on the allowlisted origin.
- Bearer-only APIs (no cookies) without XSRF - XSRF is not needed there.
- Public tokens (publishable keys, Firebase web config) - they are public by design (INV-05 note only).

## Output contract
1. Files reviewed / not reviewed; versions; auth model (cookie / bearer / BFF).
2. Interceptor table: `order, file:line, headers added, origin check (exact text), verdict`.
3. Request inventory where URLs come from data (count + search used).
4. Findings in CLAUDE.md §6 format, area `CLIENT` or `CRED`, Category `OWASP A07:2025 Authentication Failures
   — CWE-522` (token exposure), `A01:2025 — CWE-352` (CSRF), `CWE-201`/`CWE-200` (leak), `CWE-922` (storage).
5. Clean checks with `file:line`.
6. INV-07 / INV-08 evidence lines for secrets-credential-auditor.

## Self-check before returning
No real token or key values; each token-leak finding names the attacker-controlled part of the URL.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
