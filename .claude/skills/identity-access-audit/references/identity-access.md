# Identity and access-control reference (Angular)

Companion to `../SKILL.md`. Grep `**/*.{ts,html}`.

## 1. Surfaces
- Angular routes and `canActivate` / `canMatch` / `canActivateChild`
- HttpClient services and the API paths they call
- SSR `server.ts` routes
- Interceptors attaching `Authorization`

Guards are not the matrix's enforcing cell for data access.

## 2. Auth greps
`AuthGuard`, `canActivate`, `angular-oauth2-oidc`, `oidc`, `HttpInterceptor`, `withCredentials`,
`localStorage.getItem.*token`.

## 3. Tokens in the browser
Access/refresh tokens in `localStorage`/`sessionStorage` when an HttpOnly cookie or BFF is available (INV-08).
Interceptor must allowlist API origins.

## 4. SSR
Forwarding cookies to the API; Host-header trust; personalised SSR without `Cache-Control: private`.

## 5. Legacy AngularJS
`$http` interceptors and `$routeProvider` `resolve` are the same UX-only pattern; the API still owns authz.
