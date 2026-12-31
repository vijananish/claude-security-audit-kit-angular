---
name: privacy-data-protection-audit
description: "Privacy and data-protection engineering method for Angular apps, owner of area PRIV. Personal-data inventory and flow map across stores and vendors (forms, HttpClient payloads, browser storage, NgRx, TransferState, service-worker caches, SSR HTML, DB, logs/APM, telemetry INV-10, backups) with special categories flagged; minimisation, retention/deletion, DSAR erasure/export propagation, pseudonymisation/redaction fail-open, cross-border/residency, LINDDUN, PII in logs. CWE-359/532/200/212; engineering controls for GDPR / India DPDP / CCPA / HIPAA - never legal conclusions. Preloaded by privacy-data-protection-auditor."
---

# Privacy and data-protection audit

References: `references/privacy-engineering.md` (this skill: discovery patterns per store, special-category
signals, erasure-propagation checklist, redaction placement, transfer signals, LINDDUN prompts,
regulation-to-engineering-control table, severity examples);
`../angular-app-security/references/privacy-pii.md` (baseline privacy guide - **this skill owns it**);
`../angular-app-security/references/credential-containment.md` INV-03 (logs), INV-05 (client bundle),
INV-08 (browser storage), INV-10 (telemetry scrubbing).

## Ownership (cross-reference, do not duplicate)
| Topic | Owner | What this skill adds |
|---|---|---|
| SQL/NoSQL injection, DB roles/TLS, tenant isolation, field encryption mechanics | `data-layer-audit` | Which columns hold personal data, retention, erasure reach |
| TransferState / hydration leaks | `angular-ssr-hydration-audit` | Which personal fields land in the SSR HTML |
| Tokens and secrets in the bundle | `client-bundle-exposure-audit` / `secrets-credential-audit` | Personal data in `environment*.ts`, assets and source maps |
| Credentials and tokens | `secrets-credential-audit` | Cite only; user tokens in `localStorage` are INV-08 there |
| Security event logging | `logging-detection-audit` | PII **in** logs and access logs **for** personal-data reads |
| Framework/control mapping | `compliance-mapping` | Record-of-processing hand-off |
| **This skill** | Cross-store owner of personal data |

## Workflow
Record every claim with `file:line`. Field types only - never values.

1. **Inventory personal data at the edges.** Reactive/signal/template-driven form fields, TypeScript
   DTOs, HttpClient request/response types, SSR route handlers, webhook payloads, DB models. Classify
   by category and sensitivity tier. Flag **special categories**: health, genetic/biometric,
   children/age, financial, government IDs, precise location (Geolocation API), and free text.
2. **Trace every landing place.** DB, caches, object storage, logs, traces/APM, analytics and session
   replay, error trackers, `localStorage`/`sessionStorage`/IndexedDB, NgRx persisted slices,
   TransferState / HttpTransferCache, `ngsw-config.json` data groups, URLs, third-party scripts,
   backups and exports. Build the inventory table and Mermaid flow map.
3. **Minimisation and purpose limitation.** Fields collected but never read; whole user objects sent
   to the browser, logged, or stored in NgRx; personal data in URL paths/query strings.
4. **Consent enforcement.** Prove each consent flag is enforced at the processing point (including
   before loading analytics scripts). Lawful basis itself is an open question.
5. **Retention.** Per store: TTL, purge jobs, service-worker cache lifetime, log/backup retention.
6. **Data-subject rights.** Erasure and export paths; fill the **erasure propagation table**. Logout
   clears web storage, NgRx and service-worker caches. Export covers every store and is authenticated
   to the subject.
7. **De-identification.** Scrubbers and masking; placement, coverage, fail-open behaviour.
8. **Cross-border transfer.** API/CDN/vendor regions; record facts only.
9. **Privacy logging.** PII in logs/traces; access logging for staff reads.
10. **LINDDUN per trust boundary.** Browser → API, SSR → browser, app → telemetry, staff tools → data.
11. **Rate and hand off.** Findings, then the record-of-processing hand-off. No legal conclusions.

## Severity guidance (CLAUDE.md §7; examples in reference §8)
- **Critical**: special-category or T1 personal data exposed to unauthenticated users or at scale;
  production dumps committed or in a public bucket.
- **High**: whole user records sent to the browser, telemetry or logs on a normal path with no
  minimisation; consent ignored; erasure that leaves personal data in a store that is later served;
  DSAR export returning another user's data; TransferState embedding another user's record in HTML
  a CDN caches.
- **Medium**: no retention; erasure gaps in backups/analytics; redaction fail-open; personal data in
  URLs; no access logging for staff reads.
- **Low / Info**: unused low-sensitivity fields; full IPs where truncation would do.

## Inputs
Scope; recon (entry points, third parties, SSR yes/no); `references/privacy-engineering.md`.
Field types only. Never quote a personal-data value, fixture row, or log sample.

## Discovery greps
`FormControl`, `formControlName`, `localStorage`, `sessionStorage`, `IndexedDB`, `TransferState`,
`makeStateKey`, `ngsw-config.json`, `navigator.geolocation`, `gtag`, `posthog`, `@sentry/angular`,
`consent`, `email`, `phone`, `dob`. Record hit counts.

## Checklist
- [ ] Edge inventory with special categories
- [ ] Landing places including browser storage, TransferState, service worker, SSR HTML
- [ ] Minimisation
- [ ] Consent enforcement
- [ ] Retention per store
- [ ] Erasure propagation table covering every store
- [ ] De-identification
- [ ] Transfer facts
- [ ] Privacy logging
- [ ] LINDDUN
- [ ] Compliance hand-off without legal conclusions
- [ ] Logout clears web storage, NgRx persist and service-worker caches

## Common false positives
- Personal data sent to a vendor that is the purpose of the flow.
- Hashed identifiers in analytics where the vendor cannot reverse them.
- Opaque user IDs in logs rather than direct identifiers.
- Synthetic fixtures.
- Data in `examples/` or docs not shipped to production: Info at most.

## Angular personal-data stores and flows (inventory every one)
| Store / flow | Where to look | Typical finding |
|---|---|---|
| `localStorage` / `sessionStorage` / IndexedDB (`idb`, `@ngrx/store-localstorage`, `ngx-indexed-db`) | services, meta-reducers | Profile, health, payment or support data persisted on shared devices; no clearing on logout |
| Service worker `ngsw-config.json` `dataGroups` | repo root | `/api/me`, `/api/orders/**` cached for days with `performance` strategy; survives logout |
| SSR `TransferState` / HttpTransferCache | `app.config.ts`, `provideClientHydration` | Personal API responses embedded in HTML (`<script id="ng-state">`), then cached by a CDN or SSR page cache |
| Prerendered routes (`RenderMode.Prerender`, `getPrerenderParams`) | `app.routes.server.ts` | Per-user pages generated at build time and served to everyone |
| URL and router state | `router.navigate`, `queryParams` | Email, phone or national IDs in query params end up in logs, Referer and analytics |
| Telemetry (INV-10) | `@sentry/angular` `beforeSend`, `replayIntegration`, Datadog RUM `beforeSend`, `defaultPrivacyLevel`, GA4, Hotjar/FullStory | Session replay of form fields without masking; breadcrumbs with request bodies |
| `ErrorHandler` / `HttpInterceptor` logging | `app.config.ts`, interceptors | Full request/response bodies sent to a log endpoint |
| Browser console | `console.log(user)` | Personal data in production console |
| Forms autocomplete | templates | `autocomplete` on sensitive fields (card, national ID) when policy forbids it |
| Third-party scripts | `index.html`, `angular.json` `scripts` | Tag managers reading the DOM (PCI DSS 4.0 6.4.3 / 11.6.1 on payment pages) |

Erasure and export must also clear: browser storage, the ngsw cache (`caches.delete` on logout), the SSR
page cache, CDN caches of SSR HTML, and telemetry vendors.

## Output contract
1. Files reviewed / areas not reviewed.
2. Personal-data inventory: `data category | sensitivity | collected at | stored in | sent to | retention | consent evidence`.
3. Data-flow map - Mermaid `flowchart LR` (categories only, no values).
4. Erasure propagation table: one row per store in the inventory.
5. LINDDUN table per boundary.
6. Findings in CLAUDE.md §6 format, area `PRIV` primarily, numbered from 001.
7. Hand-off for compliance-mapper (engineering controls only).
8. Clean checks (with `file:line`).
9. Limitations.

## Self-check before returning
- Every store in the inventory appears in the erasure table.
- Every special category is a finding or a clean check.
- No personal data value in the output.
- No legal conclusion; IDs match `^SEC-(CRED|APP|DATA|SUPPLY|CONF|PRIV|CLIENT|SSR|DOS)-[0-9]{3}$`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
