---
name: resilience-sre-analysis
description: "SRE production-readiness (resilience) analysis for Angular applications, including SSR: what happens when the API, auth provider, cache or object store is slow or down. Builds a dependency failure-mode table and finds missing HttpClient/fetch timeouts, retries on non-idempotent POSTs, retry storms, SSR hanging on upstream calls, liveness/readiness mistakes, unbounded in-memory stores, and missing request-ID signals. Read-only, static. Preloaded by resilience-sre-reviewer."
---

# Resilience & SRE production readiness (Angular)

The **outage/load lens**. Findings use `CQ-RES-<NNN>`. Read-only, static: never run `ng build`,
`ng test`, or call live APIs. `CQ-` findings are **not** added to `findings.json`/SARIF.

Scope boundary: failure modes under outage and load. Security event logging belongs to
`logging-detection-audit`; async correctness of subscription teardown belongs to
`concurrency-async-analysis`; SSR host/header trust belongs to `angular-ssr-hydration-audit`
(you own hang/timeout on those upstream calls). Unbounded resource use an attacker can trigger is
**also** a `SEC-DOS` risk: report it as `CQ-RES` and add a Security cross-reference.

## Step 0 — Deployment model
SPA static hosting vs SSR (`@angular/ssr` Node process), CDN in front, whether `server.ts` calls
internal APIs, replica count if visible in IaC.

## Step 1 — Dependency inventory
From recon and Grep (`HttpClient`, `fetch`, `httpResource`, auth SDKs, Redis if a BFF exists, Prisma
if a BFF exists), list every outbound dependency and fill: dependency | client + file:line | timeout |
retries | backoff | fallback | idempotent? | gaps. Record SDK defaults (HttpClient has **no** default
timeout unless `timeout` operator or interceptor sets one). Mark unknowns `?`.

## Workflow
1. Establish the deployment model (Step 0).
2. Build the dependency failure-mode table (Step 1).
3. Walk the checks table; Grep then read in context.
4. Rate Blocker / Critical / Major / Minor; unknown reachability -> `Needs verification`, max Major.
5. Write `CQ-RES` findings, clean checks, cross-references, rating input.

## Checks (Grep for the pattern, then read in context)
| Issue | Look for | Severity guide |
|---|---|---|
| No timeout | `HttpClient` without `timeout`; SSR `fetch` with no `AbortSignal`; `httpResource` waiting forever | Blocker if SSR render waits on a hung upstream for every page; else Major |
| Retry of POST | interceptor `retry(3)` on payments/writes without idempotency | Blocker if money/destructive; else Major |
| Retry storm | interceptor + service + `retry` stacked; retries on 4xx; `refreshInterval` hammering | Major |
| SSR hang | `server.ts` / render awaiting the API with no timeout or `maxResponseBodySize` | Critical on the primary render path |
| Error UX | no global `ErrorHandler`; HTTP errors swallowed; user stuck on a blank route | Major |
| Health | SSR health that calls a paid upstream or has no timeout; liveness that checks every dependency | Major |
| Graceful shutdown | SSR Node process without SIGTERM drain | Major |
| Memory | unbounded in-memory caches keyed by user input; unbounded export assembled in the browser or BFF | Major |
| Load | no rate limit on expensive API calls | Major (+ Security cross-ref API4) |
| Signals | no request ID from interceptor to API; no client error reporting | Minor–Major |
| Tuning | client timeout longer than gateway timeout | Minor |

## Finding format
```
### CQ-RES-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** path/to/file.ts:LINE or server.ts:LINE
- **Category:** resilience — <dependency | timeout | retry | ssr | health | shutdown | memory | signals | load>
- **Evidence:** minimal excerpt (secrets masked)
- **Failure mode:** ... blast radius ...
- **Fix:** ...
- **Remediation effort:** ~minutes
- **Cross-reference:** (optional) SEC-DOS, logging-detection-audit, concurrency-async-analysis, angular-ssr-hydration-audit
```

## Checklist
- [ ] Deployment model
- [ ] Dependency table complete
- [ ] Timeouts, retries, SSR hang
- [ ] Health and shutdown if SSR
- [ ] Memory and load
- [ ] Operational signals

## Common false positives
A single `timeout` interceptor covering all HttpClient calls - cite that line as Clean. Browser
`retry` on idempotent GET with backoff. Static SPA with no `server.ts` - SSR rows Not applicable.

## Output contract
1. Files reviewed / areas not reviewed; deployment model.
2. Dependency failure-mode table.
3. Resilience findings `CQ-RES-NNN`, ordered by severity.
4. Rating input: highest `CQ-RES` severity and total remediation minutes.
5. Clean checks.
6. Cross-references.

## Self-check before returning
Every outbound dependency has a table row; every finding names the outage/load condition, blast
radius, fix and remediation minutes; nothing was run or load-tested; no secret values; `CQ-RES` IDs
never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
