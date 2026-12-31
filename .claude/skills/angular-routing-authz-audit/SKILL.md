---
name: angular-routing-authz-audit
description: "Angular routing authorization method - canActivate/canMatch/canActivateChild are UX, lazy admin routes, resolvers, template role checks, withComponentInputBinding, returnUrl open redirects, and server enforcement for every API the route calls. Preloaded by angular-routing-authz-auditor."
---

# Angular routing and authorization audit

`CanActivateFn` / `canActivate` hides a route in the browser. The API must still reject the call.
Lazy `canMatch` hides a route but the chunk under `dist/**/browser` remains downloadable.

References: `../angular-app-security/references/angular-sinks.md` §5 Router and §7 Navigation.
Related: `identity-access-audit` (authorization matrix), `appsec-angular-audit` (API IDOR),
`httpclient-interceptor-xsrf-audit` (token attachment on the calls these routes make).

## Core model
- Guards, hidden menus, and `*ngIf="user.isAdmin"` / `@if (user.isAdmin)` are UX.
- If the API is in this repo, the enforcing cell is the server check (`file:line`). If the API is
  out of repo, status is `Needs verification`, not Clean.
- `withComponentInputBinding()` binds query params onto `input()` names (`isAdmin`, `userId`, `redirectUrl`).

## Workflow
1. **Inventory routes** - `app.routes.ts`, `*.routes.ts`, NgModule `RouterModule.forRoot/forChild`,
   lazy `loadComponent`/`loadChildren`. For each route: path, component, `canActivate`/`canMatch`/
   `canActivateChild`/`canDeactivate`, resolvers, `data` roles. Record Grep patterns and counts.
2. **Map each guarded feature to API calls** - HttpClient methods the routed component/service invokes.
   For each mutating or private GET, find the server check if the API is in the repo (`server.ts`,
   Nest, co-located API). Flag features whose only control is a guard.
3. **Function-level (BFLA)** - admin routes with a guard but API endpoints that any authenticated user
   can call; role read from route `data` or query string on the client only.
4. **Object-level (BOLA)** - `/orders/:id` loads `GET /api/orders/{id}`; check the API for ownership.
5. **returnUrl / redirectTo** - `router.navigateByUrl(queryParams['returnUrl'])` and
   `window.location.href = returnUrl` must constrain to same-origin relative paths (`/` not `//` or `/\`).
   OAuth post-login redirects included.
6. **Resolvers** - fetching private data before the guard result is known; admin resolvers that run for
   every user.
7. **Template and input binding** - role checks only in templates; `withComponentInputBinding()` making
   `isAdmin` or `html` URL-controllable.
8. **Lazy chunks** - admin chunks must not embed secrets, admin-only JSON, or `bypassSecurityTrust*`
   helpers that skip sanitization. Secrets in `dist/**/browser` belong to `client-bundle-exposure-audit`.
9. **Legacy AngularJS** - `$routeProvider` `resolve` and `$http` interceptors are the same UX-only
   pattern; the API still owns authz. Hand sanitizer issues to `angularjs-legacy-audit`.

## Discovery
Grep `canActivate`, `canMatch`, `canActivateChild`, `CanActivateFn`, `CanMatchFn`, `loadChildren`,
`loadComponent`, `resolve:`, `returnUrl`, `withComponentInputBinding`, `navigateByUrl`. Record counts.

## Checklist (status every item)
- [ ] Route table with guards, resolvers, lazy boundaries
- [ ] No security decision exists only in a guard
- [ ] Admin APIs enforce roles server-side or Needs verification
- [ ] Object-level checks on id routes (API side)
- [ ] returnUrl constrained to same-origin paths
- [ ] Resolvers do not fetch private data for unauthorized users
- [ ] `withComponentInputBinding` inputs reviewed for privilege fields
- [ ] Lazy admin chunks do not embed secrets
- [ ] AngularJS resolve/route guards treated as UX when legacy code is present

## Common false positives
- A guard that only redirects and the API is out of repo - `Needs verification`, not a confirmed IDOR.
- A public route with no guard (login, marketing, health).
- `canDeactivate` for unsaved-form UX (not authorization).
- Role claim displayed in the UI while the API re-checks the same role - cite the API line as Clean.

## Output contract
1. Files reviewed / areas not reviewed.
2. Route matrix: `path | component file:line | guards | resolvers | API calls | server authz | verdict`.
3. Findings in CLAUDE.md §6 format, area `APP` (open redirect `APP`, secrets in chunks cite `CLIENT`).
4. Checklist status for every item.
5. Clean checks with `file:line`.

## Self-check before returning
Every guard finding names the API it pretends to protect; every MISSING server check was searched in
the repo before writing Needs verification; no finding claims a guard is authorization.
`paramsInheritanceStrategy: 'always'` (default from v22) is reviewed when a child route relied on
parent-param scoping. Resolvers that fire before guards are listed even when the route is public.
Wildcard `**` routes and `redirectTo` targets are in the inventory. Empty-path parent routes that
inherit guards are recorded with the parent guard `file:line`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
