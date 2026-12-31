---
name: api-surface-analysis
description: "API surface and contract analysis for an Angular codebase - enumerate every HTTP/WebSocket endpoint (method, path, handler file:line, auth, schemas, side effects), then review EACH endpoint's contract: input (every parameter source validated, typed, bounded; uploads, pagination, mass assignment, unbounded input size), output (response matches what is returned, no over-exposed, internal or personal fields, correct status codes, streaming) and error handling (central handlers, one error schema, no stack traces or upstream errors leaked, correct 4xx/5xx mapping, upstream timeouts and failures, no swallowed exceptions). Also undocumented/debug/shadow endpoints (OWASP API9), code-vs-OpenAPI conformance and breaking changes vs a base ref. Preloaded by the api-surface-analyzer subagent; use via /api-analysis. Read-only, no network."
---

# API surface and contract analysis

This is inventory **and per-endpoint contract** analysis: for every endpoint, is the input fully
validated, does the output match its contract without over-exposing data, and are errors handled
consistently and safely? Deep exploit hunting (injection, SSRF, deserialization) stays with
`appsec-angular-audit`, and API documentation quality with `documentation-audit`: hand those over by
location. Shared base:
`angular-app-security`. Maps to OWASP API Security Top 10 (2023), especially **API9 Improper
Inventory Management** and **API8 Security Misconfiguration**.

## Inputs
Scope; `security-reports/00-recon.md` (entry points) if present; a base ref (e.g. `origin/main`) for
breaking-change detection; an OpenAPI/Swagger file or the framework's generated schema if the app exposes one.

## Workflow
1. **Enumerate the surface** - every HTTP route across the frameworks in use: Angular SSR Express routes in `src/server.ts` / `server.ts`, plus any NestJS/Express API shipped with the workspace. Client `HttpClient` calls are consumers, not the server surface, but list them so undocumented backends and third-party URLs are visible. Include WebSocket services.
   For each: method(s), full path (resolve prefixes and mounts), handler `file:line`, auth
   middleware/guard/extractor present?, request schema or untyped body, response schema or raw return,
   declared status codes, and side effects (DB writes, outbound calls, money/credit, email, file).
2. **Build the inventory table** and derive: total endpoints, how many authenticated, how many typed,
   grouped by resource and by version prefix (`/v1`, `/v2`, `/api/...`).
3. **Inventory hygiene (API9)** - find endpoints that are:
   - **undocumented** - present in code, absent from the OpenAPI/README surface;
   - **debug/test/internal** - `/debug`, `/test`, `/_internal`, `/admin` reachable without clear gating;
   - **deprecated but live** - marked deprecated yet still routed, or old versions still mounted;
   - **shadow/duplicate** - the same resource exposed by two handlers or two versions with diverging auth;
   - **unversioned** - public endpoints with no version strategy.
4. **Code-vs-OpenAPI conformance** (if a spec exists) - endpoints in code but not the spec, spec paths
   with no handler, method/param/response mismatches, security schemes declared but not enforced.
5. **Version and breaking-change diff** (if a base ref is given) - `git diff --name-only <base>...HEAD`
   over route files, then read changed handlers in context: removed or renamed endpoints, changed path
   or method, removed/renamed/newly-required request fields, changed response shape, auth added or
   removed. Classify each as **breaking / backward-compatible / additive**.
6. **Inventory-level security gaps** - endpoints with no auth, inconsistent auth across a resource,
   missing rate-limit/pagination on list endpoints. Hand concrete vulnerabilities to `appsec` by location.
7. **Per-endpoint contract review** - open every handler and follow it into the service layer it calls.
   Check all three parts for every endpoint (WebSocket and SSE included):

   **A. Input (`IN`)**
   - Server routes list every source: `req.params`, `req.query`, `req.body`, headers (`Host`, `X-Forwarded-Host`), cookies. Untyped bodies are unvalidated. Admin routes authenticate on the server; a client `canActivate` guard is not enough. Body size limited on Express.
   - Size limits: request body, list/array lengths, nesting depth, file size and type (checked by content,
     not only extension), page size capped with a sane default.
   - IDs in the path or body are checked for ownership (cross-reference `identity-access` for IDOR).
   - Side-effecting POST/PUT/PATCH (payments, emails): idempotency key or duplicate guard.
   - Validation happens before any side effect, DB write or outbound call.

   **B. Output (`OUT`)**
   - Server routes return a DTO, not every user field (`ssn`). SSR HTML must not serialize another user's TransferState. Client templates are not the API contract; `bypassSecurityTrust*` is a client sink, cross-referenced to the sanitizer auditor.
   - No over-exposure (OWASP API3): whole rows returned; password hashes, tokens, API keys, internal IDs,
     other users' or tenants' data, internal hostnames, debug fields, raw upstream responses.
     Personal data only where the endpoint needs it.
   - Status codes are right: 201 on create, 204 with no body, 404 vs 403 chosen deliberately, never
     `200` with `{"error": ...}`.
   - One response shape per resource (envelope, field naming, null vs missing, pagination metadata).
   - Sensitive responses carry `Cache-Control: no-store`; downloads set `Content-Type` and
     `Content-Disposition` explicitly.

   **C. Error handling (`ERR`)**
   - Express error handler exists and does not return `err.stack`. Mapping: 400/401/403/404/409/429/502/504/500. Upstream `fetch` has a timeout. SSR render errors do not leak internals into the HTML.
   - Nothing internal leaks (INV-04): stack traces, raw exception strings, SQL/ORM errors, file paths,
     upstream provider error bodies, and debug handlers.
   - Correct mapping: validation 400/422, unauthenticated 401, forbidden 403, missing 404, conflict 409,
     rate limit 429 with `Retry-After`, upstream failure 502, upstream timeout 504, unexpected 500.
   - No swallowed errors: empty catch, returning null or an empty list on failure, or logging and then
     reporting success.
   - Upstream calls (DB, cache, external APIs) have timeouts, and their throttling/timeout/unavailable
     errors are caught and mapped; retries are bounded (cross-reference `resilience`).
   - Errors are logged once, server-side, with a correlation/request ID that is also returned to the
     client, and without secrets or full request bodies.
   - Partial failure: a multi-step handler that fails mid-way does not leave half-written state.
   - Background tasks started by the endpoint report failures somewhere visible.

   Rate each part per endpoint: **Pass** (all checks hold), **Partial** (gaps without direct harm) or
   **Fail** (a missing control on a reachable path). Mark anything decided only at runtime (middleware
   order, proxy limits) `Needs verification`.

   **Large APIs:** the matrix covers every endpoint. If there are more than ~60, write detail cards for
   every Fail plus all endpoints that are unauthenticated, side-effecting, or call an upstream service.
   List the rest as "matrix only".

## Common false positives
`[innerHTML]` without bypass uses Angular sanitizer; `{{ interpolation }}` is escaped; constant internal `fetch` URL is not SSRF by itself. Health/readiness probes intentionally unauthenticated (note, do not flag as a vuln); versioned
endpoints kept live during a documented deprecation window; internal endpoints already gated by
middleware; additive fields on responses (backward-compatible); validation done by a shared schema
or middleware rather than the handler (follow it before writing "unvalidated"); exceptions converted
by a global handler that the handler itself does not show.

## IDs
Security-relevant contract gaps (over-exposure, leaked errors, missing validation on a reachable sink,
mass assignment) are findings in CLAUDE.md §6 format, area `APP`, and go through `finding-verifier`.
Contract-quality gaps without a direct security impact (wrong status code, inconsistent error schema,
missing idempotency on a non-financial action) are `API-IN-<NNN>`, `API-OUT-<NNN>` or `API-ERR-<NNN>`:
same fields, kept in the API report only, never in `findings.json` or SARIF.

## Output contract
1. Files reviewed / areas not reviewed.
2. **Endpoint inventory** table: `method | path | handler file:line | auth? | request schema | response schema | version | side effects`.
3. **Surface summary**: totals (endpoints, authenticated, typed), by resource, by version, and contract
   totals (Pass / Partial / Fail for input, output and errors).
4. **Contract matrix** (every endpoint): `method path | input | output | errors | worst issue (ID)`, each
   cell Pass / Partial / Fail.
5. **Endpoint cards** (see "Large APIs" for which endpoints get one):
   ```
   ### POST /webhooks/payments  (src/server.ts:15)  auth: none  side effects: credit
   Input:  Fail    - body is untyped; no amount bounds; account_id accepted from client  -> SEC-APP-004
   Output: Partial - returns the updated row including internal fields                    -> API-OUT-002
   Errors: Fail    - upstream json() without ok check, leaks stack                                                       -> API-ERR-003
   Fix first: SEC-APP-004
   ```
6. **Error-handling baseline**: the central handlers found (`file:line`), the error schema(s) in use,
   whether stack traces can reach clients, and a status-code mapping table (exception type -> status).
7. **Findings** in CLAUDE.md §6 format, area `APP` (undocumented/debug/shadow/unversioned,
   inventory-level misconfig, and security-relevant contract gaps), then `API-IN/OUT/ERR` items.
8. **Conformance table** (code vs OpenAPI), when a spec exists.
9. **Breaking-change table** (vs base ref), when one is given.
10. **Cross-references**: exploit hunting -> `appsec`; IDOR -> `identity-access`; timeouts/retries -> `resilience`; missing/incorrect API docs -> `documentation`.
11. Clean checks.

## Self-check before returning
Every path is fully resolved (prefixes and mounts applied); every "auth? no" was checked at route,
router/middleware and guard/extractor level; every endpoint has a row in the contract matrix with all
three parts rated; every Fail cites `file:line` and was checked against shared validators and global
error handlers; breaking-change calls name the removed/changed symbol at `file:line`;
nothing ran the app or the network.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
