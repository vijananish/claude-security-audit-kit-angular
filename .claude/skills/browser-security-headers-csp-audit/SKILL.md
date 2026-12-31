---
name: browser-security-headers-csp-audit
description: "Angular CSP and headers method - autoCsp, ngCspNonce, Trusted Types policies, SRI, headers in server.ts, index.html, angular.json or hosting config, service worker caches, cookie flags. Preloaded by browser-security-headers-csp-auditor."
---

# Angular browser headers and CSP audit

Angular can emit CSP hashes and nonces, but only if the build and the host actually send the header.
References: `../angular-app-security/references/angular-sinks.md` §1 DOM XSS and Trusted Types, §8
service worker. Related: `dom-sanitizer-bypass-audit` (sinks CSP must contain),
`angular-ssr-hydration-audit` (SSR HTML headers), `httpclient-interceptor-xsrf-audit` (cookies).

## Workflow
1. **Inventory delivery points** - `angular.json` (`security.autoCsp`, `optimization`, `subresourceIntegrity`,
   `index`), `src/index.html`, `src/server.ts` / SSR `helmet` / `RESPONSE_INIT` headers, hosting files
   (`nginx`, `firebase.json`, `netlify.toml`, `_headers`, CloudFront response headers, `vercel.json` if
   present). Record which file is supposed to set headers in production (`ng build` vs `ng serve`).
2. **CSP** - header present on HTML responses (not only as a meta tag that cannot set `frame-ancestors`).
   Nonce (`ngCspNonce` / `CSP_NONCE`) or hash strategy must match the build. `'unsafe-inline'` /
   `'unsafe-eval'` in production script-src is a finding unless a documented exception exists.
   `require-trusted-types-for 'script'` and the `trusted-types` list: policies `angular`,
   `angular#bundler`; presence of `angular#unsafe-bypass` documents that `bypassSecurityTrust*` is in
   use - report as accepted-risk evidence, cite `dom-sanitizer-bypass-audit`.
3. **Other headers** - `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`,
   `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors` / `X-Frame-Options`, `Cross-Origin-Opener-Policy`.
   SSR personalised pages need `Cache-Control: private, no-store`.
4. **SRI** - `subresourceIntegrity` in `angular.json`; third-party scripts in `index.html` or
   `angular.json` `scripts` inventoried; tag managers on payment pages.
5. **Service worker** - `ngsw-config.json` `dataGroups` must not cache authenticated `/api/**` with a
   `performance` strategy on shared devices; logout should clear caches. 2026 service-worker advisories
   already listed in the kit (GHSA-95qp-cmmw-mgqv and siblings) - version findings go to supply-chain;
   here report reachable cache of personal API data.
6. **Cookies** - if this app or its SSR server sets cookies: `Secure`, `HttpOnly`, `SameSite`. SPA
   tokens in `localStorage` are owned by secrets/HttpClient skills; cite them.
7. **SSR vs static split** - static `dist/**/browser` hosting and `server.ts` HTML responses can set
   different headers. Inventory both. `RESPONSE_INIT` headers on a single route do not cover the
   document response unless the engine applies them globally.
8. **CSP report endpoint** - if `report-to` / `report-uri` is set, it must not log cookies or tokens.

## Discovery
Read `angular.json` projects.*.architect.build.options; Grep `autoCsp`, `ngCspNonce`, `CSP_NONCE`,
`Content-Security-Policy`, `helmet(`, `ngsw-config.json`, `subresourceIntegrity`. Record the searches.

## Checklist (status every item)
- [ ] CSP delivered on HTML (name the file that sets or omits it)
- [ ] Nonce or hash strategy matches the build (`autoCsp` / `ngCspNonce`)
- [ ] Trusted Types policies listed if required; unsafe-bypass policies inventoried
- [ ] SRI enabled or CDN/third-party scripts inventoried
- [ ] frame-ancestors / clickjacking header set
- [ ] HSTS, nosniff, Referrer-Policy reviewed
- [ ] Service worker does not cache personal API data indiscriminately
- [ ] Personalised SSR HTML is not publicly cacheable
- [ ] Cookie flags on cookies this app sets
- [ ] SSR HTML and static hosting headers both inventoried when both exist
- [ ] CSP reporting does not capture credentials

## Common false positives
- CSP `Content-Security-Policy-Report-Only` during a documented rollout - Partial, not a missing header.
- A library build (`ng-packagr`) with no `index.html` - headers Not applicable; the consuming app owns them.
- `ng serve` headers that differ from production - report production delivery, note dev separately.
- Meta CSP in `index.html` that cannot express `frame-ancestors` - still require the HTTP header for framing.

## Output contract
1. Files reviewed / areas not reviewed.
2. Header matrix: `header | set where (file:line) | delivery (SSR HTML / static host / meta) | value summary | verdict`.
   Include CSP, HSTS, nosniff, frame-ancestors, Referrer-Policy, Permissions-Policy, COOP, Cache-Control on personalised HTML.
3. Findings in CLAUDE.md §6 format, areas `CONF` / `CLIENT`.
4. Checklist status for every item.
5. Clean checks with `file:line`.

## Self-check before returning
Every header finding names the file that sets or omits it; SSR and static hosting paths were both
considered when both exist; no finding invents a CVE not already in this kit.
`index.html` third-party scripts without SRI are listed even when `angular.json` enables SRI for
first-party bundles only. A missing CSP on `ng serve` alone is not a production finding.
`ngsw-config.json` and hosting `_headers` / nginx snippets are both opened when present. Cookie
flags are reported only for cookies this app or `server.ts` actually sets.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
