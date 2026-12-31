---
name: angular-ssr-hydration-audit
description: Angular server-side rendering and hydration security method - @angular/ssr server.ts and Express/Fastify/Node handlers (AngularNodeAppEngine, AngularAppEngine, CommonEngine, createNodeRequestHandler, writeResponseToNodeResponse), allowedHosts / NG_ALLOWED_HOSTS / trustProxyHeaders and Host/X-Forwarded-* trust (CVE-2026-27739 and follow-ups), REQUEST / RESPONSE_INIT / REQUEST_CONTEXT tokens, SSR HttpClient SSRF via relative, protocol-relative, backslash and whitespace URLs (CVE-2025-62427, CVE-2026-88056), TransferState and HttpTransferCache leaks and poisoning, module-level cross-request state and the platform-injector race (CVE-2025-59052), zone.js AsyncLocalStorage leak, render modes / server routes / prerender params, CDN and SSR cache personalisation, SSR serialization XSS (domino raw-text advisories), SSR denial-of-service advisories, and server-only code reaching the browser bundle. Findings SEC-SSR / SEC-DOS. Preloaded by angular-ssr-hydration-auditor.
---

# Angular SSR and hydration audit

Single question: **can a request steer the server renderer (host, URL, headers, route), or make it leak one
user's or the server's data into another response or into the browser?** Shared base: `angular-app-security`
(`../angular-app-security/references/angular-sinks.md` §SSR, `../angular-app-security/references/credential-containment.md` INV-06/INV-07). The detailed
advisory table with fixed versions is in `references/ssr-advisories.md`.

The SSR server is a **Node.js server** that holds secrets (API keys, service tokens, cookies of the incoming
request) and makes outbound requests on the user's behalf. Treat `server.ts` like a backend: injection, SSRF,
header trust, logging and error handling all apply.

## Inputs
Scope; recon (render modes, deployment/proxy/CDN topology, hosting adapter such as Netlify, Vercel, Firebase
App Hosting, Cloud Run, Azure, AWS Lambda); `angular.json`; `server.ts`; `src/main.server.ts`;
`src/app/app.config.server.ts`; `src/app/app.routes.server.ts`; lockfile versions of `@angular/ssr`,
`@angular/platform-server`, `@angular/common`, `@angular/core`, `zone.js`, `@nguniversal/*`.

## Applicability
Applicable when any of: `@angular/ssr`, `@angular/platform-server`, `@nguniversal/*`, `server.ts`,
`main.server.ts`, `"ssr"`/`"prerender"`/`"outputMode": "server"|"static"` in `angular.json`, `provideServerRendering`.
Otherwise return **Not applicable** with the Grep searches that prove it.

## Workflow
1. **Versions and legacy.** Record versions; compare with `references/ssr-advisories.md`. `@nguniversal/*`
   (Angular Universal, <= 16.2) is unmaintained and unpatched for CVE-2026-27739 = `SEC-SUPPLY` High hand-off.
   Any `@angular/ssr`/`@angular/platform-server` below the latest patch of a supported line (22.3.x / 21.2.x;
   >= 22.3.4 / 21.2.28 on 2026-12-22) or any major <= 20 carries unpatched 2026 SSR advisories.
2. **Host and proxy trust (SSRF, cache poisoning, open redirect).**
   - `allowedHosts` set? Look in `angular.json` (`"security": { "allowedHosts": [...] }`), `new AngularNodeAppEngine({ allowedHosts })`,
     `new CommonEngine({ allowedHosts })`, `NG_ALLOWED_HOSTS` env in deployment files. Missing, empty, or
     containing `'*'` (a `'*'` entry disables the check) or broad patterns = finding.
   - `trustProxyHeaders` enabled only when behind a proxy the team controls that strips/overwrites
     `X-Forwarded-Host/Proto/Port/Prefix`? Express `app.set('trust proxy', true)` combined with forwarded
     headers from the open internet = finding.
   - Custom code building URLs from `req.headers.host`, `req.get('host')`, `x-forwarded-*`, `req.protocol`,
     `inject(REQUEST).headers`/`.url` = finding unless validated against an allowlist (CVE-2026-27739 pattern;
     also GHSA-xh43-g2fq-wjrj / GHSA-69xr-m8h6-h664 X-Forwarded-Prefix open redirect, GHSA-6f35-j6gv-mcmq /
     GHSA-c9cv-2jpm-q459 path desync).
3. **Outbound requests during render (SSRF, INV-07).** Inventory `HttpClient` calls that run on the server
   (constructors, resolvers, `resource`/`httpResource`, `APP_INITIALIZER`/`provideAppInitializer`, effects not
   guarded by `afterNextRender`). Relative URLs resolve against the request origin - safe only with a patched
   version **and** allowedHosts. URLs built from route params/query strings (`http.get(params.get('url'))`,
   `` `${base}/${userPath}` `` where `userPath` may start with `//`, `\`, `%5C`, or Unicode whitespace) = SSRF
   (CVE-2025-62427, GHSA-45q2-gjvg-7973, GHSA-rfh7-fxqc-q52v, GHSA-xrxm-cp7j-8xf6, CVE-2026-88056). Interceptors
   that add service credentials on the server (`isPlatformServer` + `Authorization`) must check the final
   absolute URL's origin against an allowlist. Cloud metadata (`169.254.169.254`, `metadata.google.internal`)
   reachable from the SSR host?
4. **REQUEST and per-request data.** `inject(REQUEST)`, `REQUEST_CONTEXT`, `RESPONSE_INIT`: cookies/headers
   forwarded to backend calls only to the intended origin; incoming `Authorization`/`Cookie` never forwarded to
   third parties; `RESPONSE_INIT` headers not built from user input (header injection); redirects
   (`RedirectCommand`, server routes `redirectTo`, `res.redirect(req.query.next)`) validated (GHSA-w739-gvwx-grc3).
5. **Cross-request state (INV-06).** Module-level `let`/`const` caches, `static` fields, services
   `providedIn: 'platform'`, singletons in `server.ts`, memoised user objects, global `Map`s keyed by nothing
   request-specific. Under concurrent renders one user's data leaks into another's HTML. Confirm the
   CVE-2025-59052 fix (bootstrap receives `BootstrapContext`; `bootstrapApplication(App, config, context)` in
   `main.server.ts`); flag custom async bootstrap code. zone.js apps: GHSA-2frp-8q8f-mmw7 (Dec 2026) shared
   microtask queue leaks `AsyncLocalStorage` context across requests - check use of `AsyncLocalStorage` for
   per-request identity in zone-based SSR.
6. **TransferState / HttpTransferCache (server -> browser, INV-06).** `TransferState.set(makeStateKey(...))`
   with tokens, server config, other users' data or full API responses where only a slice is needed; it is
   serialized into the HTML as `<script id="ng-state" type="application/json">` - readable by anyone who
   gets the page, and cached by CDNs. `provideClientHydration(withHttpTransferCacheOptions({...}))`:
   `includeRequestsWithAuthHeaders: true`, `includeHeaders` with `Set-Cookie`/auth headers,
   `includePostRequests: true`, `filter` missing for personal endpoints. Advisories: GHSA-q6f4-qqrg-jv6x
   (credentialed requests cached by default), GHSA-39pv-4j6c-2g6v and GHSA-jhpw-976m-542j (cache-key
   collisions/ambiguity), GHSA-p297-fm68-3q8c (`withRequestsMadeViaParent` bypass), GHSA-rgjc-h3x7-9mwg
   (hydration DOM clobbering and response-cache poisoning). Per-request `HttpContext` opt-out
   (`transferCache: false`) on personal endpoints.
7. **Caching and personalisation.** Server routes with `RenderMode.Prerender` or CDN caching
   (`Cache-Control: public`, `s-maxage`, hosting cache rules, `server.ts` LRU/in-memory HTML cache keyed by URL)
   for pages that render user-specific content = cross-user leak. `getPrerenderParams` reading from data that
   includes private records publishes them as static files. `resource`/`rxResource` server caching (`id`
   option, v22) for per-user data.
8. **Server-only code and secrets (INV-05/06).** `process.env.*` read inside components/services that also
   run in the browser build (value becomes `undefined` in the browser, but code paths may fall back to
   environment.ts constants); `*.server.ts` or `node:` imports reachable from browser entry; `isPlatformServer`
   branches containing secrets that the bundler still inlines into the browser chunk (literals in shared
   code ship to both bundles). Child processes or workers started from `server.ts` with `env: process.env`.
9. **Serialization XSS.** Untrusted text rendered inside `<noscript>`, `<iframe>`, `<noembed>`, `<noframes>`,
   `<template>`, SVG/MathML raw-text, processing-instruction or comment positions during SSR -
   GHSA-gxx4-3xcv-f8qx, GHSA-hqr9-c56f-3x7f, GHSA-vpx6-8pjr-4g3v, GHSA-j3r3-mxqp-r2p4, GHSA-v3p8-whq6-r5jg,
   GHSA-8w5q-8rmj-hq8m, GHSA-c5gg-3qwv-2g5v (Dec 2026; fixed 22.3.4 / 21.2.28; v20 unpatched). Mitigate with a
   patched version and a strict CSP without `'unsafe-inline'` (autoCsp). Also prerendered redirect pages
   (GHSA-jp2q-rh7r-4vjf) and route paths written into the server manifest (GHSA-w34w-96hf-98hj - build-time
   code injection when route paths come from external data).
10. **SSR denial of service (`SEC-DOS`).** Version vs GHSA-f67j-2jqw-jpq7 (malformed DOCTYPE loop),
    GHSA-ff3f-86qr-9cv3 (numeric matrix params), GHSA-62vg-58rm-qff7 (empty-path outlet matching),
    GHSA-57xq-rjx2-v5xh (RouterLink query param retention), GHSA-38mp-g2hm-37rg (aborted request teardown),
    GHSA-wvhj-7v3h-7wf6 (non-Error render rejections crash Express / leak upstream errors); `formatDate` /
    `DecimalPipe` `digitsInfo` with user input (GHSA-48r7-hpm6-gfxm, GHSA-p3vc-36g9-x9gr). App-level: render
    timeouts, `maxResponseBodySize` (v22 default 1 MB) not raised without reason, body-size limits in Express
    (`express.json({ limit })`), unbounded `@for` over user-controlled sizes, rate limiting in front of SSR.
11. **Express hardening in server.ts.** `express.static` serving the browser folder with `dotfiles: 'allow'`
    or serving the server folder; `app.get('**')`/`'*'` catch-all placed before API routes; error handler
    returning `err.stack` (INV-04); request logging with cookies/authorization (INV-03); `x-powered-by`
    enabled; API proxy (`http-proxy-middleware`) forwarding arbitrary paths/hosts.

## Checklist
- SSR-01 Versions vs `references/ssr-advisories.md`; `@nguniversal/*` present.
- SSR-02 allowedHosts configured, no `'*'`.
- SSR-03 trustProxyHeaders / `trust proxy` justified by topology.
- SSR-04 Custom URL building from Host / X-Forwarded-* / REQUEST.
- SSR-05 Server-side HttpClient URLs from user input; credential-adding interceptors origin-checked.
- SSR-06 Cloud metadata / internal hosts reachable.
- SSR-07 REQUEST cookies/headers forwarded only to intended origins.
- SSR-08 RESPONSE_INIT / redirects built from input.
- SSR-09 Module-level / platform-scoped state across requests; BootstrapContext fix present.
- SSR-10 zone.js AsyncLocalStorage usage.
- SSR-11 TransferState contents.
- SSR-12 HttpTransferCache options and per-request opt-outs.
- SSR-13 CDN / server HTML cache / prerender of personal content.
- SSR-14 Server-only code and secrets reaching the browser bundle; child-process env.
- SSR-15 Serialization XSS contexts.
- SSR-16 Build-time route path injection; prerendered redirects.
- SSR-17 SSR DoS advisories and app-level limits.
- SSR-18 Express hardening (static, catch-all order, errors, logging, proxy).

## Severity
SSRF that forwards service credentials or reaches metadata = **Critical**. Cross-request data leak of personal
data = High (Critical at scale or with tokens). TransferState with secrets = Critical (INV-05/06 - secret is
public). Missing allowedHosts on a patched version behind a header-normalising proxy = Medium; directly exposed
= High. SSR DoS on unpatched version reachable anonymously = High.

## Common false positives
- `REQUEST` used only to read `Accept-Language` or a theme cookie.
- TransferState holding public catalog data.
- `RenderMode.Client` routes (no server render).
- `trust proxy` set to a specific hop count / IP list matching a documented load balancer.

## Output contract
1. Applicability verdict with evidence; versions table; render-mode table per server route.
2. Outbound request inventory during SSR (file:line, URL construction, credentials attached, verdict).
3. Findings in CLAUDE.md §6 format, area `SSR` (or `DOS`), Category `OWASP A01:2025 Broken Access Control
   — CWE-918` for SSRF, `A02:2025 Security Misconfiguration — CWE-644/CWE-20` for host trust, `CWE-488/CWE-524`
   for cross-request leaks, `CWE-79/CWE-116` for serialization, `CWE-400/CWE-835` for DoS.
4. Clean checks with `file:line`.
5. INV-05, INV-06, INV-07 evidence lines for secrets-credential-auditor.
6. Hand-offs (CSP to browser-security-headers-csp-auditor, version upgrades to supply-chain-config-auditor).

## Self-check before returning
Each SSRF finding names who controls which part of the URL; no exploit URLs that work against a real host;
versions quoted from the lockfile, not guessed.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
