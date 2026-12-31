# API design, configuration, destructive operations, rendering, lazy loading (Angular)

## 1. API - service, component and library interface design
- **Explicit surface**: libraries (`projects/<lib>`) export only through `public-api.ts`; deep imports
  (`@org/lib/src/internal/...`) are a finding (enforce with ESLint `no-restricted-imports` or Nx module
  boundaries). Internal services are not `providedIn: 'root'` when they should be scoped.
- **Component contracts**: signal `input()` / `input.required()` / `model()` / `output()` with precise types;
  no `any` inputs; `transform` functions (`booleanAttribute`, `numberAttribute`) instead of ad-hoc parsing;
  no two-way binding to objects that children mutate.
- **Fail loud at the boundary**: services validate arguments before side effects (HTTP calls, store
  dispatch); throw typed errors (an app error base class) rather than returning `null`/`false`; HttpClient
  wrappers map `HttpErrorResponse` to a typed domain error once.
- **Empty-filter guard**: bulk actions ("delete selected", "archive all matching") reject an empty selection
  or missing filter instead of acting on everything; the server must enforce the same rule.
- **Stable contracts**: options objects instead of boolean flag parameters; no overloads that change the
  return type based on a flag; return typed models/DTOs (interfaces generated from OpenAPI with
  `openapi-typescript`/`ng-openapi-gen`) rather than `Record<string, any>`.
- **HTTP usage**: one API client layer (services or generated client), typed request/response, consistent
  error handling, bounded pagination, cancellation via `switchMap`/`takeUntilDestroyed`.
- **Evolution**: libraries follow semver; deprecations use `/** @deprecated use X (removal in vN) */`
  JSDoc; `ng update` schematics/migrations shipped for breaking library changes; changelog maintained.

## 2. CONFIG - runtime configuration that fails loudly
- Build-time `environment*.ts` + `fileReplacements` are **public** (bundled) and fixed at build time; they
  may hold feature flags and public endpoints only, never secrets (INV-05). Prefer **runtime config**
  (`/assets/config.json` or a server endpoint) loaded in `provideAppInitializer()` so one artifact can
  be promoted across environments (INV-09).
- Runtime config is typed and **validated at bootstrap** (zod/valibot): unknown keys rejected, required
  keys present, URLs well-formed and `https:`; bootstrap fails visibly instead of rendering a broken app.
- One `InjectionToken<AppConfig>` provides config; no `environment` imports scattered through services
  (hard to test and override).
- Production invariants enforced: `isDevMode()` false in prod builds; no `enableProdMode` hacks;
  `ngDevMode` checks not used for security decisions.
- SSR server config (`server.ts`) reads `process.env` once in a server-only module, validates it, and
  never passes it to the browser (INV-06).
- Tests cover: missing key fails, malformed URL fails, environment override precedence works.

## 3. DESTRUCT - guards on destructive operations
Applies to UI and service code that deletes, overwrites, bulk-updates, clears storage/caches, or builds a
server path/storage key from user input (including SSR `server.ts` file serving).
- **Preconditions**: refuse empty, wildcard or "all" targets unless explicitly confirmed; require an
  explicit ID set.
- **Confirmation UX**: destructive actions behind a confirmation dialog (`MatDialog`) naming the target and
  count; the confirmation is UX only - the server must authorize.
- **Idempotency and double-submit**: disable the button while pending, use `exhaustMap` for submit streams,
  send an idempotency key for payments/orders.
- **Containment on the server side of SSR**: `express.static` restricted to `dist/<app>/browser`; no
  `res.sendFile(path.join(dir, req.params.x))` without `path.resolve` + prefix check.
- **Client storage**: `localStorage.clear()` / `caches.delete` scoped to the app's keys; logout clears
  tokens, NgRx state and service worker data caches containing personal data.

## 4. RENDER - rendering untrusted content
- Default interpolation `{{ }}` and `[textContent]` escape; `[innerHTML]` runs Angular's HTML sanitizer
  (strips scripts/handlers, logs "sanitizing HTML stripped some content" in dev).
- Review every `bypassSecurityTrustHtml/Script/Style/Url/ResourceUrl`, `ElementRef.nativeElement.innerHTML`,
  `Renderer2.setProperty(el, 'innerHTML', ...)`, `insertAdjacentHTML`, `document.write`, and libraries that
  write HTML directly (charts, rich-text editors, `ngx-markdown` with `sanitize: SecurityContext.NONE`).
- Markdown: render with the Angular sanitizer or DOMPurify (Trusted Types aware) after conversion; restrict
  link schemes to `http`, `https`, `mailto`; `rel="noopener noreferrer"`; block remote images when content is
  user-supplied (tracking/exfiltration via query strings).
- Tests assert that `<script>`, `javascript:` links and `on*` attributes are removed for each rendering path.
  Deep security review: `dom-sanitizer-bypass-audit`.

## 5. LAZY - heavy dependencies on the initial bundle
- Heavy libraries (charting, PDF, rich-text editors, moment/lodash full builds, icon sets, maps) imported
  eagerly in the root component or shared barrels inflate the initial bundle and Time-to-Interactive.
- Defer with `loadComponent`/`loadChildren` lazy routes, `@defer (on viewport)` blocks, or dynamic
  `import()` in the function that needs them; avoid barrel files that defeat tree shaking.
- Measure with the build's `stats.json`/esbuild metafile and `source-map-explorer` - only with approval
  when it requires `ng build` (runs repo code); budgets in `angular.json` (`initial`, `anyComponentStyle`)
  enforced as `error` in CI.
