# Insecure defaults (fail-open) and sharp-edge APIs - Angular apps and their Node SSR server

Adapted for this kit from the "insecure-defaults" and "sharp-edges" ideas in Trail of Bits' skills
(github.com/trailofbits/skills, CC BY-SA 4.0), rewritten for Angular v19-v22, `@angular/ssr` and Express.

## 1. The question
**What does this app (and its SSR server) do when configuration is missing, malformed, or left at its
default?** A fail-open default runs insecurely and silently; a fail-secure default refuses to start or
refuses the request. Only fail-open defaults that are reachable in production are findings.

## 2. Triage - separate exploitable from fail-secure (cuts false positives)
For every default you find:
1. **Is the insecure value what production gets?** Check the `production` configuration in `angular.json`,
   `environment.prod.ts`, `fileReplacements`, Dockerfile/compose/Helm env, hosting config (`firebase.json`,
   `vercel.json`, `netlify.toml`, `staticwebapp.config.json`, nginx). If prod always overrides it, rate lower.
2. **Does the code fail closed elsewhere?** (server-side authz on the API, a startup check in `server.ts`,
   a CSP that blocks the sink, Trusted Types)
3. **What does an attacker gain?** (XSS, token theft, SSRF, auth bypass, data exposure)
4. **Is it a dev-only path?** (`ng serve`, `isDevMode()` branches, `environment.ts` when prod replaces it,
   tests, Storybook) -> Info.

## 3. Fail-open defaults - what to grep for
| Pattern | Why it is fail-open | Fail-secure fix |
|---|---|---|
| `angular.json` production config with `"sourceMap": true`, `"optimization": false`, `"namedChunks": true`, `"extractLicenses": false` | Original source and comments public; dev build shipped | Production config: `optimization: true`, `sourceMap: false` (or `hidden: true` and not deployed) |
| No `security.allowedHosts` (or `'*'`) for `@angular/ssr`; `trustProxyHeaders: true` without a trusted proxy | SSR resolves relative URLs against attacker Host -> SSRF (CVE-2026-27739) | Explicit host list; trust proxy headers only behind your own proxy |
| `security.autoCsp` absent and no CSP header anywhere | Any HTML injection becomes script execution | `"security": { "autoCsp": true }` + server CSP header, Trusted Types |
| `provideHttpClient(withNoXsrfProtection())` with cookie sessions | CSRF | Keep XSRF; align cookie/header names with the backend |
| `withHttpTransferCacheOptions({ includeRequestsWithAuthHeaders: true, includePostRequests: true })` | Personal responses embedded in HTML | Defaults (off) + `filter` |
| `provideStoreDevtools()` not gated by `isDevMode()`, `logOnly: false` in prod | State (tokens/PII) inspectable and replayable | `!isDevMode() ? [] : provideStoreDevtools(...)` |
| `enableProdMode()` missing in pre-v17 apps; `ngDevMode` forced on | Dev-only checks/logging in prod | Production builds; never set `ngDevMode` |
| `angular-oauth2-oidc` `requireHttps: false`, `strictDiscoveryDocumentValidation: false`, `skipIssuerCheck: true`, `disablePKCE: true`; implicit flow | Token theft / mix-up | Code + PKCE, HTTPS, issuer checks |
| `@auth0/angular-jwt` `allowedDomains: ['*']` or broad regex; custom interceptor with no URL check | Token sent to any host | Exact origin allowlist |
| MSAL `cacheLocation: 'localStorage'`, `protectedResourceMap` with `*` | Tokens persistent / sent widely | `sessionStorage` or memory; exact resources |
| `ngsw-config.json` `dataGroups` matching `/api/**` with `performance` strategy | Personal data cached on shared devices; stale authorization | Only public data; `freshness`; clear on logout |
| Hosting rewrites `"source": "**"` -> `index.html` also catching `/api/**` or `/.well-known` | Masks missing endpoints; cache confusion | Explicit rewrites |
| Express `app.use(cors())` (reflects any origin) + `credentials: true`; `app.set('trust proxy', true)` | Credentialed cross-origin reads; IP spoofing for rate limits | Origin allowlist; numeric hop count |
| `express.json()` without `limit`; no render timeout; `maxResponseBodySize` raised | DoS | `limit: '100kb'`; v22 default 1 MB |
| `ng serve --host 0.0.0.0 --disable-host-check` in Docker/production | Dev server (no hardening) exposed | Serve `dist/` via `server.mjs` or a static host |
| Feature flags/remote config with security controls defaulting off when the config fetch fails (`catchError(() => of({ requireMfa: false }))`) | Fail-open on network error | Fail closed (`requireMfa: true`) |
| Router guards that return `true` on error (`catchError(() => of(true))`) | UX gate opens on API failure (UX only, but hides missing server checks) | `of(router.parseUrl('/login'))` + server authz |
| `DomSanitizer` wrapped in a generic `safe` pipe "for convenience" | Every caller bypasses sanitization | Remove; targeted, reviewed bypasses only |
| `strictTemplates: false` / `strict: false` in tsconfig (v22 migration sets `strictTemplates: false` when it was off) | Type holes hide `any` flowing into sinks | Enable; fix errors |

## 4. Sharp-edge APIs (footguns that are easy to misuse even when "configured")
| API / pattern | Edge | Safe use |
|---|---|---|
| `bypassSecurityTrust*` | Disables sanitization for that value forever | Only for constants or values validated by an allowlist sanitizer; comment why |
| AngularJS `$sceProvider.enabled(false)` or `$sce.trustAsHtml` on user input | Turns off SCE; XSS | Keep SCE on; `$sanitize` / ng-bind-html after server sanitization |
| `[innerHTML]` | Sanitizer strips scripts but keeps markup (phishing, clobbering) | Text binding; server allowlist sanitizer |
| `Renderer2.setProperty/setAttribute` | No sanitization | `sanitizer.sanitize(ctx, v)` first |
| `ElementRef.nativeElement` | Raw DOM; also breaks SSR | Bindings; `afterNextRender` for browser-only DOM |
| `HttpClient` relative URLs during SSR | Resolved against request host | Absolute API base from config on the server; `allowedHosts` |
| `TransferState` | Everything in it is in the HTML | Public data only |
| `isPlatformBrowser` / `isPlatformServer` | Hides code paths, not code | Never put secrets behind it |
| `Router.navigateByUrl(url)` vs `window.location.href = url` | The latter follows absolute/`javascript:` URLs | Validate `url` is an app-relative path |
| `withComponentInputBinding()` | Query params set component inputs | Name inputs carefully; validate |
| `Validators.pattern(str)` | String patterns are anchored, user regex => ReDoS | Fixed regexes; length limits first |
| `formatDate(value, userFormat)`, `DecimalPipe` `digitsInfo` from input | OOM DoS (GHSA-48r7-hpm6-gfxm, GHSA-p3vc-36g9-x9gr) | Constant formats |
| `JSON.parse` of storage / `postMessage` data | Prototype pollution / type confusion | Schema validation (zod/valibot) |
| `Math.random()` for nonces/state/IDs | Predictable | `crypto.getRandomValues` / `crypto.randomUUID()` |
| RxJS `shareReplay()` without `refCount` in root services caching user data | Data persists across logins (and across SSR requests if module-scoped) | Reset on logout; request-scoped on server |
| Express `res.redirect(req.query.next)` | Open redirect | Allowlist |
| Node `child_process.exec`, `vm`, `eval` in `server.ts` | RCE | `execFile` with arrays; remove `vm` |
| `lodash.merge`/`_.defaultsDeep` on request JSON | Prototype pollution | Validate first; `Object.create(null)` |
| `fetch`/`HttpClient` without timeout on the server | Hung SSR renders | `AbortSignal.timeout(ms)` / RxJS `timeout()` |

## 4b. Destructive operations and untrusted rendering (security view)
- Delete/bulk actions where the target id comes from the URL or a list selection and the API lacks an
  ownership check -> `APP` (the Angular confirm dialog is not a control).
- `[innerHTML]` / markdown / rich-text renderers on user content without a server-side allowlist sanitizer
  -> `CLIENT`; remote images in rendered user content -> tracking/exfiltration (INV-07).
- Config objects that accept unknown keys (`Partial<Config>` spread from JSON) where a misspelled security
  flag (`requireHttps`, `allowedHosts`) silently falls back to an insecure default -> `CONF`.
(Engineering-quality counterparts live in `angular-engineering-quality/references/api-config-ops.md`.)

## 5. Reporting
Use area `CONF` for configuration defaults, `CLIENT` for browser-side sharp edges, `SSR` for server rendering
defaults, `APP` for sharp-edge API misuse in request paths (`CRED` when the default is a credential, `DOS` for
limits). In each finding state: the default value's **effect when unset** (masked if secret-like), where
production config sets or omits it, and the fail-secure fix. Confirmed fail-secure patterns go under
"Clean checks" so nobody "fixes" them.
