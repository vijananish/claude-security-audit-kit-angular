# Angular dangerous sinks, sources and safe fixes - quick reference (verified 2026-12-22)

Format: **sink** -> why -> safe alternative. CWE in brackets. Confirm reachability before reporting.
Scope: Angular v19-v22 (standalone components, signals, zoneless, `@angular/ssr` with Express /
`AngularNodeAppEngine`), the Node server that serves it, and legacy AngularJS 1.x (section 15).
Supported majors as of 2026-12-22: **v22 (active)** and **v21 (LTS)**; v20 and older get no patches
(see `angular.dev/reference/releases`). Fixed versions below come from the Angular GitHub advisories.

## 0. Sources (what an attacker controls in an Angular app)
- **Browser-controlled:** `ActivatedRoute` `params` / `queryParams` / `fragment` / `data` merged from URL,
  route inputs bound by `withComponentInputBinding()` (a query param can fill any `input()` of a routed
  component with the same name), `location.href/hash/search`, `document.referrer`, `window.name`,
  `postMessage` event data (`event.data` from any origin unless `event.origin` is checked),
  `localStorage`/`sessionStorage`/IndexedDB (writable by any XSS and by the user), form values
  (Reactive Forms, template-driven forms, Signal Forms), file inputs, clipboard/drag-drop data.
- **Server-controlled but user-authored:** API responses carrying other users' content (comments,
  profile fields, rich text, markdown, SVG uploads), CMS content, translation files from a vendor or
  TMS (XLIFF/JSON - treat as code, see 2026 i18n advisories), feature-flag/remote-config payloads.
- **SSR request inputs:** `REQUEST` / `REQUEST_CONTEXT` injection tokens, Express `req.headers`
  (`Host`, `X-Forwarded-Host`, `X-Forwarded-Proto`, `X-Forwarded-Port`, `X-Forwarded-Prefix`), `req.url`,
  cookies, `req.body` in custom Express routes in `server.ts`.
- **Build-time:** dependencies (npm), `angular.json` `define`, environment files, `ngsw-config.json`.

Client-side checks are **never** a security boundary: anything enforced only in a component, guard,
pipe, validator or interceptor can be skipped by calling the API directly. Report missing server-side
enforcement against the API/server code, and treat the Angular check as UX.

## 1. DOM XSS and the DomSanitizer [CWE-79]
Angular escapes interpolation (`{{ }}`) and sanitizes property bindings by security context:
HTML (`[innerHTML]`, `[outerHTML]`), STYLE (`[style]`), URL (`[href]`, `[src]` on img/a/area/form
action...), RESOURCE_URL (`iframe [src]`, `script [src]`, `embed`, `object [data]`, `base [href]`,
SVG `<script href>`), SCRIPT (never bindable). The sinks below defeat or sidestep that.

| Sink | Why | Safe alternative |
|---|---|---|
| `DomSanitizer.bypassSecurityTrustHtml(x)` / `bypassSecurityTrustScript` / `Style` / `Url` / `ResourceUrl` with any user- or API-derived `x` | Marks value trusted: no sanitization at all | Do not bypass; bind plain strings; if HTML is required run a vetted allowlist sanitizer (DOMPurify with `RETURN_TRUSTED_TYPE`) **first** and document why; for URLs validate scheme+host allowlist before `bypassSecurityTrustResourceUrl` |
| A pipe named `safe`, `safeHtml`, `trustHtml`, `bypass*` wrapping the sanitizer | Turns every use site into a bypass; hides it from grep for `bypassSecurityTrust` | Remove the pipe; review every template using it (`grep -rn "\| *safe"`) |
| `[innerHTML]="x"` | Sanitized (scripts/handlers stripped) but still renders attacker markup: phishing forms, CSS overlay, `<a href>` to attacker, DOM clobbering via `id`/`name` (see GHSA-rgjc-h3x7-9mwg hydration clobbering) | Prefer text binding; if rich text is needed sanitize server-side with an allowlist and keep `[innerHTML]`; never combine with `bypassSecurityTrustHtml` |
| `ElementRef.nativeElement.innerHTML = x`, `.outerHTML`, `.insertAdjacentHTML`, `document.write/writeln`, `Range.createContextualFragment`, `DOMParser` result appended to live DOM | Raw DOM APIs: Angular never sees them | Template binding; `Renderer2.setProperty(el, 'textContent', x)`; Trusted Types to make these fail closed |
| `Renderer2.setProperty(el, 'innerHTML', x)`, `setAttribute(el, 'href'|'src'|'srcdoc'|'on*', x)` | Renderer2 does **not** sanitize | `sanitizer.sanitize(SecurityContext.HTML/URL, x)` before setting, or use a binding |
| `[attr.href]`, `[attr.src]`, `[attr.style]` | Sanitized by context, but `[attr.srcdoc]`, `[attr.formaction]`, `[attr.xlink:href]` on SVG and MathML were the subject of compiler schema bugs (CVE-2025-66412, CVE-2026-22610, GHSA-f3m7-gqxr-g87x) | Upgrade (>= 21.2.28 / 22.3.4); avoid binding user data to SVG/MathML URL attributes, `srcdoc`, `formaction` |
| Host bindings: `host: { '[innerHTML]': ... }`, `@HostBinding('innerHTML')`, `@HostBinding('attr.href')` | Directive host bindings had a sanitization bypass (GHSA-hh8m-fm6v-7cvg / CVE-2026-88057, fixed 20.3.28, 21.2.20, 22.1.0) | Upgrade; no user data in host HTML/URL bindings |
| Two-way bindings `[(x)]` onto security-sensitive properties | GHSA-58w9-8g37-x9v5 (two-way property binding sanitization bypass, Jun 2026) | Upgrade; avoid two-way binding of HTML/URL properties |
| `iframe [src]` with `bypassSecurityTrustResourceUrl(userUrl)` | Loads attacker page / `javascript:` | Allowlist of embed origins; build the URL from an ID (`https://www.youtube-nocookie.com/embed/${id}` with `id` matched against `^[\w-]{11}$`); add `sandbox` |
| `[href]` with `javascript:` | Angular rewrites unsafe URLs to `unsafe:...` (logged in dev). Safe by default; the bypass is the bug | Keep default sanitization; validate redirect targets separately (section 7) |
| `[style]` / `[ngStyle]` / `bypassSecurityTrustStyle` | CSS injection: overlay UI, data exfiltration through attribute selectors + background URLs | Bind individual properties (`[style.width.px]`) with typed values |
| `window.open(userUrl)`, `location.href = userUrl`, `location.assign/replace`, `Router.navigateByUrl(userUrl)` | `javascript:` URL execution / open redirect | Allowlist scheme + host; use relative app paths; `noopener,noreferrer` |
| `postMessage` listeners (`fromEvent(window, 'message')`, `@HostListener('window:message')`) without `event.origin` check; `targetWindow.postMessage(data, '*')` | Cross-origin script injection / token leak | Check `event.origin` against an exact allowlist; validate `event.data` with a schema; specify target origin |
| Markdown: `ngx-markdown` with `sanitize: SecurityContext.NONE`, `marked` output to `[innerHTML]` via bypass, `markdown-it({ html: true })` | Raw HTML in markdown -> XSS | Keep ngx-markdown default sanitize (`SecurityContext.HTML`) or DOMPurify; block remote images if markdown is untrusted |
| Rich-text editors (Quill/ngx-quill, TinyMCE, CKEditor) storing HTML that is later rendered with bypass | Stored XSS | Server-side allowlist sanitization on save **and** default sanitization on render |
| SVG uploads displayed inline (`[innerHTML]`, `<object>`, `bypassSecurityTrustResourceUrl` with `blob:`/`data:`) | Script-bearing SVG | Serve as `<img>` from a separate origin with `Content-Disposition: attachment` and `Content-Type: image/svg+xml` + CSP sandbox |
| `URL.createObjectURL(blob)` from untrusted bytes then bound via bypass | Same-origin HTML/SVG execution | Force a safe MIME, download instead of render |
| Third-party wrappers that take HTML input (`MatTooltip` is safe text; `matTooltip` vs. custom tooltip libs using innerHTML; chart libraries' `formatter` returning HTML; Leaflet `bindPopup(html)`) | Library-level `innerHTML` | Escape before passing; check library docs for `html: true` options |

Trusted Types: when the CSP contains `require-trusted-types-for 'script'; trusted-types angular angular#bundler`,
raw DOM sinks fail closed. Each bypass needs a named policy: `angular#unsafe-bypass` (bypassSecurityTrust*),
`angular#unsafe-jit` (JIT compiler), `angular#unsafe-upgrade` (ngUpgrade). A CSP listing these unsafe policies
documents that bypasses are in use - report them as accepted-risk evidence, not as protection.

## 2. Template injection (client-side template injection, CSTI) [CWE-1336 / CWE-94]
| Sink | Why | Safe alternative |
|---|---|---|
| JIT compilation of strings: `@Component({ template: userString })` built at runtime, `Compiler.compileModuleAndAllComponentsAsync` (removed in v17+ but present in older apps), `createComponent` with a dynamically created component class whose template is user data, `JitCompilerFactory`, `@angular/platform-browser-dynamic` in prod | Angular expressions in the template run with component context -> XSS, data theft | AOT only (default since v9); never build templates from data; render user content as data through fixed components (`NgComponentOutlet` choosing from an allowlist map) |
| Server-side templates (Express + EJS/Handlebars/Pug, CMS, PHP/Java/.NET pages) emitting user data **inside an element that Angular later compiles/hydrates**, containing `{{ }}` | Server escaping does not escape `{{`; Angular evaluates it | Never let server templating write into Angular-managed DOM; `ngNonBindable` on any server-rendered user text region; prefer a pure Angular app |
| `ngNonBindable` missing on regions that show raw `{{` user content inside AngularJS or ngUpgrade hybrids | CSTI | Add `ngNonBindable` / `ng-non-bindable` |
| i18n: translated ICU messages / translation files with HTML or event-handler attributes | XSS via translations (GHSA-prjf-86w9-mfqv / CVE-2026-27970, GHSA-g93w-mfhg-p222 / CVE-2026-32635, GHSA-jj27-h5hq-8x99, 2026) | Upgrade; treat XLIFF/JSON translations as code (review + CI diff); no HTML/handlers in translation units; runtime translation libs (`@ngx-translate`, Transloco) with `[innerHTML]="'KEY' \| translate"` need sanitized params |
| `@ngx-translate` / Transloco params interpolated into HTML translations (`{{ 'WELCOME' \| translate: {name: userName} }}` rendered via `[innerHTML]`) | Param injection into HTML | Escape params; render via text binding |
| Dynamic component instantiation by name from URL/API (`componentMap[route.queryParams.c]` without allowlist), `ViewContainerRef.createComponent(type)` where `type` comes from data | Mount arbitrary components (GHSA-692r-grfm-v8x7 was a framework-side bypass) | Explicit `Record<AllowedKey, Type<unknown>>` with type-checked keys |
| `@angular/upgrade` `downgradeComponent()` in hybrid apps | XSS via AngularJS double compilation (GHSA-ffj9-42qx-f38h + incomplete fix GHSA-xv7p-c2jx-4fj7, Nov/Dec 2026) | Upgrade `@angular/upgrade` to the latest patch; finish migration off AngularJS |

## 3. HttpClient, interceptors, XSRF and tokens [CWE-200 / CWE-352 / CWE-522]
| Sink | Why | Safe alternative |
|---|---|---|
| `HttpInterceptorFn` / class `HttpInterceptor` that adds `Authorization: Bearer` to **every** request (`req.clone({ setHeaders: { Authorization } })`) without checking the URL | Token leaks to third-party APIs, CDN, analytics, absolute URLs from API data, `//attacker` protocol-relative URLs | Attach only when `new URL(req.url, location.origin).origin` is in an exact allowlist (`environment.apiOrigin`); use `HttpContextToken` opt-in; reject protocol-relative and backslash URLs |
| `url.startsWith(apiBase)` / `includes('api.example.com')` checks | Bypass via `https://api.example.com.attacker.net`, userinfo `https://api.example.com@evil`, backslashes, Unicode whitespace (CVE-2026-88056 class) | Parse with `URL`, compare `origin` exactly; reject leading whitespace/backslashes |
| XSRF: `withNoXsrfProtection()`, custom `cookieName`/`headerName` not matching the backend, backend not validating the header, absolute same-origin URLs (Angular only adds the header for mutating requests to **relative** URLs) | Cookie-session CSRF | `provideHttpClient(withXsrfConfiguration({ cookieName: 'XSRF-TOKEN', headerName: 'X-XSRF-TOKEN' }))`, relative URLs for same-origin APIs, server validates token + `SameSite=Lax/Strict`. Patch: CVE-2025-66035 (XSRF token sent to `//host`, fixed 19.2.16, 20.3.14, 21.0.1) and the incomplete-fix follow-up GHSA-jfgx-762w-99vr (Oct 2026) - require latest 21.2.x / 22.x |
| `withCredentials: true` on cross-origin requests + backend `Access-Control-Allow-Origin` reflecting origin with `Allow-Credentials: true` | Any site reads authenticated responses | Backend: exact origin allowlist; only send credentials where required |
| Tokens in `localStorage`/`sessionStorage` (`localStorage.setItem('access_token', ...)`, `@auth0/angular-jwt` `tokenGetter` reading localStorage) | Any XSS steals long-lived tokens | BFF pattern with HttpOnly `Secure` `SameSite` cookies; short-lived in-memory access tokens; never store refresh tokens in web storage |
| Tokens in URLs (`?access_token=`, OAuth implicit flow `#access_token`), `HttpParams` with API keys | Leak via logs, Referer, history | Authorization Code + PKCE (angular-oauth2-oidc / angular-auth-oidc-client `responseType: 'code'`), header auth |
| Error interceptor `catchError(err => { console.error(err); toast(err.error.message) })` | Leaks server internals / tokens in error bodies to UI and console/telemetry | Map to generic messages; log a correlation id only |
| Token refresh interceptors with concurrent 401s (no shared `refresh$` observable), infinite retry loops | Race -> token reuse, refresh token rotation detection lockouts, DoS on auth server | Single in-flight refresh (`shareReplay(1)`), retry once, exclude the refresh endpoint |
| `HttpClient.jsonp()` / `withJsonpSupport()` | Executes remote script | Remove; use CORS |
| `responseType: 'text'` HTML bound via bypass | XSS | Keep JSON; sanitize |
| HttpClient default transport is Fetch in v22 (`withFetch()` deprecated, `withXhr()` opts back) | Behaviour change: interceptors relying on XHR progress events; `keepalive`/`credentials` defaults | Re-test interceptors and `credentials` handling after upgrade |

## 4. Server-side rendering (@angular/ssr, server.ts, Express) [CWE-918 / CWE-79 / CWE-200 / CWE-362]
| Sink | Why | Safe alternative |
|---|---|---|
| Relative `HttpClient` URLs during SSR, resolved against the request's `Host` / `X-Forwarded-*` headers | SSRF + credential leak (CVE-2026-27739, Critical, fixed `@angular/ssr` 19.2.21, 20.3.17, 21.1.5; CVE-2025-62427 `//` and `\\` paths, fixed 19.2.18, 20.3.6; 2026 platform-server series GHSA-45q2-gjvg-7973, GHSA-rfh7-fxqc-q52v, GHSA-xrxm-cp7j-8xf6, CVE-2026-88056) | Upgrade; configure `allowedHosts` (angular.json `security.allowedHosts`, `AngularNodeAppEngine({ allowedHosts })` or `NG_ALLOWED_HOSTS`), never `'*'`; enable `trustProxyHeaders` only behind a proxy you control that overwrites `X-Forwarded-*`; on the server use absolute API URLs from config |
| `inject(REQUEST)` / `REQUEST_CONTEXT` / Express `req.headers.host` used to build URLs, redirects or cache keys | Host header injection, cache poisoning, password-reset link poisoning | Canonical origin from config |
| Module-level variables, `providedIn: 'root'` services holding per-user data on the server, caches keyed without user | Cross-request data leak (CVE-2025-59052 platform injector race, fixed 18.2.14/19.2.15/20.3.0; zone.js GHSA-2frp-8q8f-mmw7 AsyncLocalStorage context leak, Dec 2026) | Request-scoped state only (DI per request, `REQUEST_CONTEXT`); `bootstrapApplication(App, config, context)` with the `BootstrapContext`; no globals |
| `TransferState` / `makeStateKey` storing server-only data (tokens, internal IDs, other tenants' data, feature flags with secrets) | Serialized into `<script id="ng-state">` in HTML - public | Store only what the browser would receive from the API anyway |
| `HttpTransferCache` (`withHttpTransferCacheOptions`): `includeRequestsWithAuthHeaders: true`, `includePostRequests: true`, `includeHeaders` listing `set-cookie`/auth headers; credentialed responses cached; `withRequestsMadeViaParent` | Personal API responses embedded in HTML that a shared cache/CDN may store; 2026 advisories GHSA-q6f4-qqrg-jv6x, GHSA-39pv-4j6c-2g6v, GHSA-jhpw-976m-542j, GHSA-p297-fm68-3q8c | Upgrade; `filter` out personal endpoints; `Cache-Control: private, no-store` on personalised SSR pages |
| `RenderMode.Prerender` / `getPrerenderParams` for pages containing user or tenant data | Static HTML of private data published to the CDN | Prerender only public pages; `RenderMode.Client` or `Server` for private routes |
| `RenderMode.Server` personalised HTML behind a CDN without `Vary: Cookie`/`private` | Shared cache serves user A's page to user B | `Cache-Control: private, no-store`; CDN bypass on auth cookie |
| Custom Express routes in `server.ts` (`app.get('/api/**', ...)`, `express.static` with `dotfiles: 'allow'`, proxying with `http-proxy-middleware` to internal services) | Classic Node sinks: path traversal, SSRF, open proxy, missing auth | Same rules as any Express app: `express.static(browserDistFolder, { maxAge: '1y', index: false, dotfiles: 'ignore' })`, auth middleware, `helmet()` |
| `res.redirect(req.query.next)` / `RedirectCommand` / `RESPONSE_INIT` `Location` from input | Open redirect (GHSA-w739-gvwx-grc3, GHSA-xh43-g2fq-wjrj, GHSA-69xr-m8h6-h664 were framework-side variants) | Allowlist relative paths |
| SSR serialization of raw-text elements (`<noscript>`, `<iframe>`, `<noembed>`, `<noframes>`, `<svg>`/`<math>` raw text, `<template>`, processing instructions) containing user data | XSS on SSR pages via domino serializer bugs (GHSA-gxx4-3xcv-f8qx, GHSA-vpx6-8pjr-4g3v, GHSA-j3r3-mxqp-r2p4, GHSA-v3p8-whq6-r5jg, GHSA-8w5q-8rmj-hq8m, GHSA-c5gg-3qwv-2g5v - last fixed 21.2.28 / 22.3.4) | Upgrade; no user text in those elements; strict CSP without `'unsafe-inline'` (`autoCsp`) |
| SSR render DoS: malformed DOCTYPE, numeric matrix params, empty-path outlets, RouterLink query retention, aborted requests, `formatDate`/`DecimalPipe` digitsInfo OOM (GHSA-f67j-2jqw-jpq7, GHSA-ff3f-86qr-9cv3, GHSA-62vg-58rm-qff7, GHSA-57xq-rjx2-v5xh, GHSA-38mp-g2hm-37rg, GHSA-48r7-hpm6-gfxm, GHSA-p3vc-36g9-x9gr) | Node process hang / crash | Upgrade; never pass user input as date format or `digitsInfo`; render timeouts; `maxResponseBodySize` (v22, 1 MB default) |
| Render errors returned to the client (`res.status(500).send(err.stack)`, non-Error rejections - GHSA-wvhj-7v3h-7wf6) | Stack traces, upstream error details | Generic error page, log a correlation id |
| Server-only code imported by browser code (`*.server.ts` imported from a component, `node:fs`/`process.env` referenced in shared services) | Secrets or internal URLs in the browser bundle | Keep server providers in `app.config.server.ts`; `isPlatformServer` guards are not a secrecy boundary - the code still ships |
| `@angular/build` generated server manifest with unescaped route paths (GHSA-w34w-96hf-98hj, High, Oct 2026); prerendered redirect pages (GHSA-jp2q-rh7r-4vjf) | Code injection / stored XSS at build time from route config sourced from CMS | Upgrade `@angular/build`; validate route paths that come from data |

## 5. Router, guards and authorization [CWE-285 / CWE-639 / CWE-601]
- `canActivate`/`canMatch`/`canActivateChild` (`CanActivateFn`, `CanMatchFn`) and hidden menu items are
  **UX only**: the API must authorize every call. A guard is never evidence of authorization.
- `canMatch` hides a lazy route but the lazy chunk is still downloadable (`/chunk-*.js`) - never place
  secrets or admin-only data in admin chunks.
- Resolvers (`ResolveFn`) that fetch data before the guard result is known, or fetch admin data
  for all users; `paramsInheritanceStrategy: 'always'` (default from v22) exposing parent params to
  child routes that relied on scoping.
- `withComponentInputBinding()` binds query params to component inputs with the same name - an
  input such as `isAdmin`, `userId`, `redirectUrl`, `html` becomes URL-controllable.
- Open redirects: `this.router.navigateByUrl(this.route.snapshot.queryParams['returnUrl'])` is safe only
  for in-app paths; `window.location.href = returnUrl` is not. Validate `returnUrl` starts with a single `/`
  and not `//` or `/\`.
- IDOR: `/orders/:id` component calls `GET /api/orders/{id}` - check the **API** for ownership checks.

## 6. Forms and validation [CWE-20]
- Reactive Forms / Signal Forms validators (`Validators.pattern`, `maxLength`, custom validators) are UX:
  the server must re-validate. Missing server validation is the finding.
- `Validators.pattern(userSuppliedRegex)` or catastrophic patterns -> ReDoS in the browser/SSR (`DOS`).
- Mass assignment: sending `form.getRawValue()` (includes disabled controls such as `role`, `price`) or a
  spread of the whole model to the API - check the API accepts only expected fields.
- File inputs: client-side type/size checks only; uploads sent with `withCredentials` to a third party.

## 7. Navigation, URLs and redirects [CWE-601]
- `window.location = param`, `router.navigateByUrl(param)` with absolute URLs, `<a [href]="param">`
  (sanitized against `javascript:` but still an open redirect), OAuth `redirect_uri`/`post_logout_redirect_uri`
  built from input.
- `document.domain` assignments; `target="_blank"` without `rel="noopener"` for user links (modern browsers
  default `noopener`, but `window.open` with features does not).

## 8. Browser storage, service worker and caching [CWE-922 / CWE-524]
- PII or tokens in `localStorage`, `sessionStorage`, IndexedDB, `@ngrx/store` persisted via
  `ngrx-store-localstorage`, NgRx DevTools enabled in production (`provideStoreDevtools` without `logOnly`
  / not gated by `isDevMode()`).
- `ngsw-config.json` `dataGroups` caching authenticated API responses (`/api/**` with `performance`
  strategy) -> personal data persists on shared devices after logout; clear caches on logout.
  Service worker advisories 2026: GHSA-95qp-cmmw-mgqv, GHSA-gv2q-mqqv-365m, GHSA-qxh6-94w6-9r5p.
- Logout that only clears client state without revoking the server session/refresh token.

## 9. Code execution in the browser and build [CWE-95 / CWE-829]
- `eval`, `new Function(str)`, `setTimeout(string)`, `setInterval(string)` -> blocked by a strict CSP
  without `'unsafe-eval'`; remove.
- Dynamic `import(userUrl)`, `<script [src]>` added via `Renderer2.createElement('script')` from data,
  loading plugins/micro-frontends (Module Federation / Native Federation `remoteEntry.js`) from URLs in
  runtime config without integrity -> code injection.
- Third-party scripts in `index.html` or `angular.json` `scripts` without SRI; tag managers loading
  arbitrary scripts (PCI DSS 4.0 6.4.3 / 11.6.1 on payment pages).

## 10. Node server sinks (server.ts, BFF, Angular-adjacent Express/Nest APIs)
- `child_process.exec(str)`, `execSync`, `spawn(cmd, { shell: true })` [CWE-78] -> `execFile`/`spawn` with
  arg arrays and allowlists.
- `fs.readFile(path.join(base, req.params.x))` [CWE-22] -> `path.resolve` + prefix check; `express.static`
  only on `dist/browser`.
- `vm.runInNewContext`, `eval` on request data [CWE-95] - `vm` is not a sandbox.
- Prototype pollution: `lodash.merge`/`_.set`/custom deep-merge of `req.body` into config objects,
  `Object.assign({}, JSON.parse(x))` followed by `obj[key]` reads [CWE-1321].
- SQL/NoSQL in a BFF: template literals in `pool.query(\`... ${x}\`)`, Prisma `$queryRawUnsafe`,
  TypeORM `query()` with concatenation, Sequelize `literal()`, Mongo filters from raw `req.body`
  (`{ $ne: null }` operator injection) -> parameterized queries, schema validation (zod/valibot/class-validator).
- SSRF in BFF proxies (`fetch(req.query.url)`, `http-proxy-middleware` with `router` from input) ->
  allowlist, block private/link-local/metadata ranges, re-validate redirects.
- Missing `helmet()`, `app.disable('x-powered-by')`, body size limits (`express.json({ limit: '100kb' })`),
  `trust proxy` set to `true` instead of the actual hop count.

## 11. Auth, session, JWT, OAuth/OIDC (Angular as a client)
- Implicit flow (`responseType: 'id_token token'`) -> Authorization Code + PKCE.
- `angular-oauth2-oidc` with `requireHttps: false`, `strictDiscoveryDocumentValidation: false`,
  `skipIssuerCheck: true`, `disablePKCE: true`, `showDebugInformation: true` in prod.
- `angular-auth-oidc-client` with `ignoreNonceAfterRefresh`, `disableIatOffsetValidation`, `autoUserInfo`
  pointing at a non-issuer URL; silent renew via iframe on third-party cookie-blocked browsers falling back
  to storing refresh tokens in localStorage.
- `@auth0/angular-jwt` `allowedDomains` too broad (`['*']` or regex) -> token to any domain.
- MSAL Angular (`@azure/msal-angular`) `protectedResourceMap` with wildcard resources; `cacheLocation:
  'localStorage'`.
- Client-side JWT decoding (`jwt-decode`) used for authorization decisions: fine for UX, never trust it for
  security; never verify JWTs in the browser with a shared secret (the secret would ship in the bundle).
- Session fixation / logout: server cookie not invalidated; `postLogoutRedirectUri` unvalidated.

## 12. Webhooks, GraphQL, realtime
- Webhook receivers in `server.ts` or the BFF: verify HMAC over the **raw** body (`express.raw()` before
  `express.json()`), `crypto.timingSafeEqual`, timestamp tolerance, idempotency keys.
- GraphQL clients (Apollo Angular, urql): persisted queries, no introspection in prod server, field-level
  authz on the **server**; `fetchPolicy: 'cache-first'` with per-user data in a shared InMemoryCache on SSR
  (create the cache per request).
- WebSockets / SignalR / socket.io: token in query string (logged), no origin check, server trusting
  client-sent `userId`.

## 13. Business logic and races [CWE-362 / CWE-840]
- Prices, discounts, quotas, roles or feature entitlements computed in the Angular app and sent to the API.
- Double-submit: no `exhaustMap`/disabled button + **no server idempotency key** -> double charges.
- RxJS `switchMap` cancelling a request in the client does not cancel it on the server.
- Multi-step wizards where step N is callable directly via the API.

## 14. Supply chain and build [OWASP A03:2025]
- Angular majors <= 20 are unsupported as of 2026-12-22 and carry unpatched 2026 advisories -> `SUPPLY`.
  Minimum patched lines: 22.3.4+ or 21.2.28+ for `@angular/*` (check `@angular/ssr`, `@angular/build`,
  `@angular/service-worker`, `@angular/upgrade`, `zone.js` too).
- `@nguniversal/*` (no patches for CVE-2026-27739); `@angular/platform-browser-dynamic` in production
  bootstrap (JIT).
- Lockfile missing/ignored, `npm install` in CI instead of `npm ci --ignore-scripts`, unpinned git deps,
  postinstall scripts (Shai-Hulud 2025: ngx-bootstrap, ngx-toastr and `@ctrl/tinycolor` versions were
  trojanized - check lockfiles), `.npmrc` with tokens, registry overrides (dependency confusion for scoped
  `@company/*` packages).
- `angular.json` `scripts`/`styles` loading CDN files; `allowedCommonJsDependencies` masking old CJS deps.
- VS Code Angular Language Service extension advisories 2026 (GHSA-ccq4-xmxr-8hcq Critical,
  GHSA-q94j-3wj3-4xcm RCE via JSDoc hover) -> keep it updated; open untrusted repos in Restricted Mode.

## 15. Legacy AngularJS 1.x (EOL 2021-12-31) - flag whenever detected
Detection: `angular.module(`, `ng-app`, `ng-controller`, `angular.min.js`, `"angular": "1.x"` in
package.json/bower.json, `@angular/upgrade/static` (hybrid), retire.js output.
Any AngularJS in production = `SEC-SUPPLY` High (no upstream patches; CVEs still published in 2024-2026,
e.g. CVE-2024-8373, CVE-2025-0716, CVE-2025-2336, CVE-2025-4690, CVE-2026-11998). Commercial forks:
HeroDevs NES, XLTS.dev. Sinks:
- `$sce.trustAsHtml(x)`, `$sce.trustAsResourceUrl(x)`, `$sceProvider.enabled(false)`, `$sceDelegateProvider.
  resourceUrlWhitelist(['**'])` / `trustedResourceUrlList` with wildcards.
- `ng-bind-html` without `ngSanitize`, or with `$sce.trustAsHtml`; `ng-bind-html-unsafe` (1.0/1.1).
- Expression injection / CSTI: user data rendered server-side inside `ng-app` containing `{{ }}`; the
  1.x sandbox was removed in 1.6 and was bypassable before that -> any injected expression is XSS.
  Fix: `ng-non-bindable`, render user data only through bindings, move off AngularJS.
- `$compile(userString)($scope)`, `$parse(user)`, `$scope.$eval(user)`, `$interpolate(user)`, `orderBy`/`filter`
  with user expressions.
- `angular.element(userHtml)` / jqLite `.html(x)`, `.append(x)` with jQuery loaded.
- `$httpProvider` interceptors adding tokens to all URLs; `$http.jsonp`; `$compileProvider.
  aHrefSanitizationTrustedUrlList(/.*/)` / `imgSrcSanitizationTrustedUrlList`.
- `ngSanitize` `linky` filter (ReDoS CVE-2025-4690), `$sanitize` bypasses for SVG/`srcset`.
- Hybrid apps: `downgradeComponent()` XSS (see section 2).

## 16. Runtime and toolchain
- Node.js used for SSR/build: Node 20 reached EOL April 2026 and Angular 22 dropped it; use Node 22/24
  LTS (or 26 current). TypeScript 6 is required by Angular 22.
- `ng serve` / Vite dev server exposed on `0.0.0.0` (`--host 0.0.0.0`, `--disable-host-check`) or used in
  production containers -> dev server is not a production server.
