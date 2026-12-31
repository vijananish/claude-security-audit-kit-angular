# Credential Containment - Detection Guide (Angular)

Goal: credentials are used **inside the server boundary** (the APIs, the BFF, the SSR `server.ts`
process, CI) and never cross it. In an Angular app the browser is outside the boundary: **everything in
`dist/<app>/browser/` is public**, including environment files, source maps and the SSR state script.
For each invariant: **what to look for**, **grep starting points**, **bad vs good**.
All searches: use the Grep tool with `glob: "**/*.{ts,html,json,mjs,js}"` (or pipe Bash output through
`python3 security/scripts/redact.py`).

## Contents
INV-01 Source & history · INV-02 Server-side loading · INV-03 Logs · INV-04 Responses ·
INV-05 Client bundle · INV-06 SSR boundary · INV-07 Outbound · INV-08 Tokens at rest ·
INV-09 Scope/rotation · INV-10 Telemetry

---

## INV-01 - No secrets in source, config, or git history
Look for: literals assigned to `apiKey`, `*Token`, `*Secret`, `password`, `clientSecret` in
`src/environments/environment*.ts`, `angular.json` (`define`, `budgets` no, `options.define`),
`proxy.conf.json`/`proxy.conf.mjs` (headers with tokens for the dev proxy), `src/assets/**/*.json`
(runtime config), `ngsw-config.json`, `server.ts`, `.npmrc` (`//registry.npmjs.org/:_authToken=`),
`docker-compose.yml`, `Dockerfile` `ENV`/`ARG`, GitHub workflow `env:`, Playwright/Cypress fixtures
(`cypress.env.json`, `storageState.json` with session cookies), Storybook configs, `.env` tracked in git.

Grep: `(apiKey|api_key|token|secret|password|clientSecret)\s*[:=]\s*['"\x60]` ·
`://[^/\s:]+:[^@\s]+@` · `_authToken=` · `process\.env\.[A-Z_]+\s*\?\?\s*['"][^'"]{8,}` ·
`ENV .*(KEY|TOKEN|SECRET|PASSWORD)`

Use `security-reports/raw/gitleaks.json`, `trufflehog.jsonl`, `secret-files.txt` for history.

```ts
// BAD - src/environments/environment.prod.ts (shipped to every browser)
export const environment = { production: true, stripeSecretKey: 'sk_l****', mapsKey: 'AIza****' };
// BAD - server.ts
const DB_URL = process.env['DB_URL'] ?? 'postgres://app:****@prod-db/app';   // real fallback
// GOOD - server.ts: fail fast, no default
const DB_URL = requireEnv('DB_URL');
```
Fix for history leaks: **rotate first**, then purge (git filter-repo / BFG), force-push by a human,
invalidate caches/forks. Rotation is mandatory; purging alone is not remediation.

## INV-02 - Centralised, server-only loading
Look for: `process.env[...]` scattered across `server.ts`, Express routes and SSR providers; secrets
passed into Angular DI on the server (`{ provide: API_SECRET, useValue: process.env.X }` in
`app.config.server.ts`) - the value may then be rendered or put into `TransferState`; config objects that
`JSON.stringify` or `console.log` whole; secrets in `environment*.ts` "because it is the config file".

```ts
// GOOD - src/server/config.ts (imported only by server.ts / server routes, never by src/app/**)
import 'server-only-guard';                       // any marker your build fails on in browser bundles
function requireEnv(name: string): string {
  const v = process.env[name];
  if (!v) throw new Error(`Missing required env ${name}`);   // name only, never the value
  return v;
}
class Secret { constructor(private readonly v: string) {} reveal() { return this.v; }
  toString() { return '[REDACTED]'; } toJSON() { return '[REDACTED]'; }
  [Symbol.for('nodejs.util.inspect.custom')]() { return '[REDACTED]'; } }
export const serverConfig = Object.freeze({ upstreamApiKey: new Secret(requireEnv('UPSTREAM_API_KEY')) });
```
Secrets managers (AWS Secrets Manager / Parameter Store, GCP Secret Manager, Azure Key Vault,
HashiCorp Vault) read at server startup are equally fine. The Angular app itself gets **no** secrets.

## INV-03 - Nothing secret in logs
Look for:
- `server.ts` / Express middleware logging `req.headers`, `req.cookies`, full `req.body` (`morgan('combined')`
  is fine; custom formats with `:req[authorization]` are not); `pino-http`/`winston` without `redact`
  paths (`req.headers.authorization`, `req.headers.cookie`).
- `console.log(environment)`, `console.log(config)`, `console.log(process.env)` in server or client code;
  `console.*` left in production builds (no lint rule `no-console`, no esbuild `drop`).
- Global `ErrorHandler` / `provideBrowserGlobalErrorListeners()` handlers serializing `HttpErrorResponse`
  (which includes request URL with tokens and headers) to a log endpoint.
- HttpInterceptor "logging" interceptors that print `req.headers`, `req.body`, `res.body`.
- NgRx `provideStoreDevtools()` / `@ngrx/store-logger` / `ngrx-store-logger` enabled in prod: every action
  and state (tokens, PII) is visible.

```ts
// GOOD - pino with redaction in server.ts
const logger = pino({ redact: { paths: ['req.headers.authorization', 'req.headers.cookie',
  'res.headers["set-cookie"]', '*.password', '*.token'], censor: '[REDACTED]' } });
```

## INV-04 - Nothing secret in responses (SSR server, BFF, APIs the app calls)
Look for:
- Express error handlers returning `err.stack`, `err.message` from upstream, or `JSON.stringify(err)`;
  SSR render failures sent with details (`.catch(err => res.status(500).send(String(err)))`, GHSA-wvhj-7v3h-7wf6
  class); `NODE_ENV` not `production` so Express shows stack traces.
- `/health`, `/debug`, `/config`, `/env` routes in `server.ts` returning config.
- A runtime config endpoint (`/assets/config.json` or `/api/config`) returning server-only values.
- Proxy routes forwarding upstream headers/bodies verbatim (`http-proxy-middleware` without `onProxyRes`
  header stripping).

```ts
// GOOD - generic error page, correlation id to the logs
app.use((err: unknown, req: Request, res: Response, _next: NextFunction) => {
  const cid = randomUUID();
  logger.error({ cid, err }, 'ssr render failed');
  res.status(500).type('text/plain').send(`Internal error (ref ${cid})`);
});
```

## INV-05 - No secret reaches the client bundle
Everything compiled into `dist/**/browser` is downloadable by anyone. Look for:
- `environment*.ts` and `fileReplacements` in `angular.json` (all replacement files ship): API keys,
  client secrets, signing secrets, DB URLs, admin tokens, internal hostnames.
- `angular.json` `"define": { "API_KEY": "'...'" }` (esbuild define - inlined into the bundle).
- Values that belong in `src/environments/environment.ts` / `environment.prod.ts` after
  `fileReplacements`: every field of those objects is compiled into `dist/<app>/browser/` and is public.
  A secret does not become private by living in `environment.prod.ts`.
- Only if the project actually uses `@ngx-env/builder`: treat every `import.meta.env` / `process.env`
  value that the builder inlines as public. Do not assume Angular exposes a public env prefix by default.
- `src/assets/**` and `public/**` JSON (runtime config, mock data with real tokens), `index.html` inline
  `<script>` blocks setting `window.__CONFIG__`.
- Source maps in production: `"sourceMap": true` in the production configuration, or
  `"sourceMap": { "scripts": true, "hidden": false }` - exposes original source including comments; hidden
  source maps uploaded to Sentry are fine if not deployed.
- License/comment banners or debug strings containing internal URLs; `ngsw.json` listing private assets.
- Firebase/Supabase/Maps/Stripe **publishable** keys are public by design - report only if the key is a
  secret type (`sk_live`, service-role key, server API key) or lacks referrer/API restrictions (Info/Low).

Verification on a built bundle (when `dist/` exists; never build without human approval):
`python3 security/scripts/redact.py --check dist/` and `grep -rlE "sk_live|service_role|BEGIN .*PRIVATE KEY" dist/`
(file names only). The `client-bundle-exposure-auditor` agent and `/bundle-scan` own the deep review.

```ts
// BAD
export const environment = { production: true, openWeatherApiKey: 'f3a9****' };   // shipped
// GOOD - browser calls your BFF; the BFF holds the key
this.http.get<Weather>('/api/weather', { params: { city } });
```

## INV-06 - Nothing server-only crosses the SSR boundary (or leaks between requests)
Look for:
- `TransferState.set(makeStateKey('x'), value)` where `value` includes tokens, internal URLs, raw upstream
  responses, other users' data; `HttpTransferCache` options `includeRequestsWithAuthHeaders: true`,
  `includePostRequests: true`, `includeHeaders: ['set-cookie', 'authorization', ...]` (embedded in the
  `ng-state` script in the HTML).
- Server providers (`app.config.server.ts`) providing secrets via DI that components also inject and bind.
- Module-level variables, singletons and caches in SSR code that hold per-request data
  (`let currentUser`, `const cache = new Map()` keyed without user/tenant) - cross-request leak
  (CVE-2025-59052 class; zone.js GHSA-2frp-8q8f-mmw7). Check `bootstrapApplication` receives the
  `BootstrapContext` (`(context) => bootstrapApplication(App, config, context)`).
- `*.server.ts` or `node:*` imports reachable from browser code; `isPlatformServer(platformId) ?
  process.env.X : ...` - the code and any literal still ship to the browser.
- SSR spawning child processes/workers (`child_process`, `worker_threads`, PDF renderers like Puppeteer)
  with the full `process.env` -> pass a minimal `env`.
- Prerendered (`RenderMode.Prerender`) pages for routes that read cookies/session or tenant data.

```ts
// GOOD - filter the transfer cache
provideClientHydration(withHttpTransferCacheOptions({
  includeRequestsWithAuthHeaders: false,
  filter: (req) => !req.url.startsWith('/api/me') && !req.url.includes('/account/'),
}));
```

## INV-07 - No secret leaves via outbound channels
Look for:
- Interceptors attaching `Authorization` / API keys to every request regardless of URL (third-party APIs,
  absolute URLs from API data, protocol-relative `//host`, backslash URLs) - check with exact `origin`
  comparison.
- XSRF token sent cross-origin (CVE-2025-66035 and follow-up GHSA-jfgx-762w-99vr on unpatched versions).
- Tokens in URLs: `?access_token=`, `HttpParams` with keys, OAuth implicit flow fragments, WebSocket
  query-string tokens; links built with tokens then shared (Referer leak).
- `postMessage(token, '*')`, `window.name`, `BroadcastChannel` carrying tokens.
- SSR SSRF: relative `HttpClient` URLs resolved against attacker `Host`/`X-Forwarded-Host`
  (CVE-2026-27739), `//`/backslash paths (CVE-2025-62427), user-supplied URLs fetched in `server.ts`
  or resolvers on the server (cloud metadata `169.254.169.254`, `localhost`, internal DNS).
- Third-party scripts/pixels on pages that show tokens or PII (they can read the DOM).

## INV-08 - Tokens at rest (browser and server)
Look for: access/refresh tokens in `localStorage`/`sessionStorage`/IndexedDB (`localStorage.setItem('token'`,
`@auth0/angular-jwt` `tokenGetter: () => localStorage.getItem(...)`, MSAL `cacheLocation: 'localStorage'`,
`angular-oauth2-oidc` `OAuthStorage` = `localStorage`); NgRx state persisted with `ngrx-store-localstorage`
including the auth slice; service worker `dataGroups` caching `/api/auth/**` or personal responses;
server side: OAuth tokens/third-party keys of users stored in plaintext columns, not isolated per tenant.
Prefer a BFF (HttpOnly `Secure` `SameSite=Lax|Strict` cookie), in-memory short-lived access tokens, refresh
token rotation, and clearing caches on logout.

## INV-09 - Scope, separation, rotation
Look for: one API key reused across dev/staging/prod environment files; keys baked into the bundle that
need a rebuild to rotate (use runtime config fetched from the server, and only for public values);
long-lived static cloud keys in CI instead of OIDC federation; npm publish tokens not scoped/granular or
used where trusted publishing works; Sentry auth tokens (source-map upload) available to fork PRs
(`pull_request_target`).

## INV-10 - Third-party telemetry scrubbing
Look for:
- `@sentry/angular` `Sentry.init({ sendDefaultPii: true })`, Replay integration without
  `maskAllText`/`blockAllMedia`, no `beforeSend`/`beforeBreadcrumb` stripping URLs with tokens, request
  bodies, `Authorization` headers; `@sentry/node` in `server.ts` with request data capture.
- Datadog RUM (`@datadog/browser-rum`) `defaultPrivacyLevel: 'allow'`, `trackUserInteractions` capturing
  input values; LogRocket/FullStory/Hotjar/Clarity without input masking; Google Analytics / GTM receiving
  `page_location` with tokens or emails in query strings.
- OpenTelemetry web (`@opentelemetry/instrumentation-fetch`/`-xml-http-request`) propagating trace headers
  (`propagateTraceHeaderCorsUrls: /.*/`) to third parties, or recording full URLs with tokens.

```ts
Sentry.init({ dsn: environment.sentryDsn, sendDefaultPii: false,
  integrations: [Sentry.replayIntegration({ maskAllText: true, blockAllMedia: true })],
  beforeSend: scrubEvent, beforeBreadcrumb: scrubBreadcrumb });   // strip headers, cookies, query tokens
```
(A Sentry DSN is public by design; the auth token used for source-map upload is a secret.)

---

## Scorecard (copy into the report)
| ID | Status | Evidence (file:line or "none found after reviewing X") |
|---|---|---|
| INV-01 | PASS/PARTIAL/FAIL | |
| INV-02 | | |
| INV-03 | | |
| INV-04 | | |
| INV-05 | | |
| INV-06 | | |
| INV-07 | | |
| INV-08 | | |
| INV-09 | | |
| INV-10 | | |
