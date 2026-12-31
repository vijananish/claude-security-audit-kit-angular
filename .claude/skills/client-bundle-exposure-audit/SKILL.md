---
name: client-bundle-exposure-audit
description: Client-bundle exposure audit method for Angular - everything under dist/<app>/browser is public, so it checks environment*.ts and fileReplacements, angular.json define and build configurations, @ngx-env/builder NG_APP_* and import.meta.env, runtime config JSON under src/assets or public/, index.html inline scripts and meta tags, production source maps (sourceMap scripts/styles/hidden/vendor, .map files deployed, sourceMappingURL comments, Sentry upload flows), license and comment extraction, internal hostnames and admin routes compiled into lazy chunks, feature flags, ngsw-config.json and ngsw.json manifests, budgets and stats, plus a redacted secret scan of an existing build output with security/scripts/redact.py --check. Findings SEC-CRED / SEC-CLIENT. Preloaded by client-bundle-exposure-auditor; used by /bundle-scan.
---

# Client-bundle exposure audit

Single question: **what does the shipped JavaScript, HTML, JSON and source-map output reveal that should
have stayed on a server?** Shared base: `angular-app-security`
(`../angular-app-security/references/credential-containment.md` INV-05, INV-09).

Ground truth: every value referenced by browser code - `environment.ts`, `fileReplacements` targets,
`define` constants, `import.meta.env.NG_APP_*`, files in `src/assets` / `public` - is copied into
`dist/<project>/browser/**` and served to anyone. Minification is not protection. "Hidden" source maps are
still files on disk that hosting may serve.

## Inputs
Scope; recon credential inventory (names); `angular.json` / `project.json` (Nx); `src/environments/*.ts`;
`.env*.example` (never `.env`); an existing build folder (default `dist/`, or the one `/bundle-scan` passes);
deployment config (Firebase `firebase.json`, `netlify.toml`, `vercel.json`, `staticwebapp.config.json`,
nginx, S3/CloudFront IaC) to see what gets uploaded.

## Workflow
1. **Build configuration.** For each project and configuration in `angular.json`: `fileReplacements`,
   `define`, `sourceMap` (boolean or object `{scripts, styles, hidden, vendor}`), `optimization`,
   `extractLicenses`, `namedChunks`, `statsJson`, `budgets`, `outputHashing`, `subresourceIntegrity`,
   `allowedCommonJsDependencies`, `externalDependencies`, `assets` globs (a glob like `{"glob": "**/*",
   "input": "./"}` or copying `src/` can publish `.env`, keys or backups), `"outputMode"`, `"ssr"`.
   Production configuration with `sourceMap: true` (or `vendor: true`) and maps uploaded = finding
   (`SEC-CLIENT`, Medium; High if server code or secrets appear in sources). `hidden: true` is fine only when
   the deploy step excludes `*.map` or the host blocks them - look for that evidence.
2. **environment files.** Every `src/environments/environment*.ts` (and Nx `apps/*/src/environments`): list
   each key by NAME; classify as public-by-design (API base URL, publishable key such as Stripe `pk_`,
   Firebase web config, Google Maps browser key with HTTP-referrer restriction - note restriction cannot be
   verified statically), or secret (anything named secret/private/password/token/service account, `sk_`,
   AWS secret keys, database URLs, JWT signing keys, SMTP creds, admin API keys, OAuth client secrets). A
   secret here = `SEC-CRED` **Critical**, INV-05 FAIL, rotate immediately; view values only through
   `python3 security/scripts/redact.py -n <file>`. Also check `environment.prod.ts` vs `environment.ts`
   drift (prod accidentally pointing to dev, debug flags on).
3. **Build-time env injection.** `@ngx-env/builder` (`NG_APP_*` via `import.meta.env` / `process.env` in
   browser code), custom webpack `DefinePlugin` / esbuild `define`, `set-env.ts`/`envsubst` scripts that write
   environment.ts in CI from secrets, Docker `ARG` + `RUN sed` into `main*.js`. Any CI secret written into a
   browser file = Critical. Runtime config pattern (`fetch('/assets/config.json')` / `APP_INITIALIZER` /
   `provideAppInitializer`) is better (INV-09: rotate without rebuild) but the JSON is still public - same
   classification rules.
4. **Static assets.** `src/assets/**`, `public/**`: JSON/YAML/CSV with credentials, internal endpoints, user
   exports, test fixtures, `.map`, `.env`, backups, `*.pem`, Postman collections, OpenAPI specs of internal
   admin APIs.
5. **index.html and inline scripts.** Analytics/tag-manager IDs (public, fine), inline config objects with
   keys, `<base href>`, comments with internal hosts or TODOs, CSP meta (hand to CSP auditor).
6. **Code-level exposure in lazy chunks.** Admin feature modules and routes compiled into the public bundle are
   normal (guards are UX) - but they reveal API endpoints and role names; flag only when they reveal
   undocumented privileged endpoints or hard-coded bypass flags (`isAdmin = true` debug switches,
   `localStorage.getItem('debug') === '1'` enabling admin UI that the server also trusts - hand to
   angular-routing-authz-auditor). Feature-flag SDK keys: client-side keys are public; server-side SDK keys
   (LaunchDarkly server key, Unleash admin token) are secrets.
7. **Existing build output scan.** If a build folder exists (never run `ng build` yourself):
   `python3 security/scripts/redact.py --check <dist>` (reports secret-like matches masked); list
   `find <dist> -name '*.map' | wc -l`; Grep (files_with_matches) for `sourceMappingURL`, internal host
   patterns (`.internal`, `.corp`, `localhost:`, RFC1918 IPs), `BEGIN .* PRIVATE KEY`, `eyJ` JWT-looking
   strings, `AKIA`, `sk_live`, `-----BEGIN`; never print matched values. Compare the dist date with the
   source - a stale dist may not reflect the current code (say so).
8. **Service worker manifests.** `ngsw.json` in dist lists every cached URL and hash - check it does not list
   private API routes or config files; data-group caching of authenticated APIs is owned by the CSP/headers
   auditor (cross-reference).
9. **Licenses and comments.** `extractLicenses: false` leaves license banners inline (minor); `3rdpartylicenses.txt`
   reveals dependency versions (informational, useful to attackers mapping CVEs).
10. **Budgets and stats.** `statsJson: true` in production publishes `stats.json` (full module graph and file
    paths) if not excluded from deploy - Low.

## Checklist
- BND-01 Production build options (sourceMap, optimization, namedChunks, statsJson, extractLicenses).
- BND-02 Source maps deployed / excluded evidence.
- BND-03 `assets` globs that could publish sensitive files.
- BND-04 environment*.ts keys classified (public vs secret).
- BND-05 Prod vs dev environment drift; debug flags in prod.
- BND-06 `define`, @ngx-env, DefinePlugin, CI scripts writing env into browser files.
- BND-07 Runtime config JSON contents.
- BND-08 `src/assets` / `public` sensitive files.
- BND-09 index.html inline config/comments.
- BND-10 Privileged endpoints / debug switches revealed in chunks.
- BND-11 Feature-flag and third-party SDK keys (client vs server keys).
- BND-12 Existing dist scan with `redact.py --check`, map count, pattern hits.
- BND-13 ngsw.json listing private resources.
- BND-14 statsJson / license files published.

## Severity
Secret (server credential) in any browser-reachable file or in git history of environment files =
**Critical** (CLAUDE.md §3 rule 10). Source maps with server-only code or internal hosts = Medium/High.
Publishable/public keys = Info (state the restriction the provider requires, e.g. referrer/app restrictions).

## Common false positives
- Firebase web `apiKey`, Stripe `pk_live_`, Google Analytics / Tag Manager IDs, Sentry DSN (public by
  design - but note Sentry DSN abuse for spam, Low at most).
- `environment.ts` URLs pointing at public APIs.
- Source maps only in development configuration.

## Output contract
1. Files reviewed / not reviewed; build folder scanned (path, timestamp) or "no build output present".
2. Build-configuration table per project/configuration.
3. Environment key inventory by NAME with classification and `file:line` (never values).
4. Findings in CLAUDE.md §6 format, area `CRED` (INV-05, Category `OWASP A04:2025 Cryptographic Failures —
   CWE-798` for hardcoded secrets, `CWE-540` for secrets in source shipped to clients) or `CLIENT`
   (`A02:2025 Security Misconfiguration — CWE-540/CWE-615/CWE-200`).
5. Clean checks with `file:line`.
6. INV-05 and INV-09 scorecard lines with evidence; rotation list (NAMES only).

## Self-check before returning
`python3 security/scripts/redact.py --check` would pass on your text; no key prefix beyond the mask format.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
