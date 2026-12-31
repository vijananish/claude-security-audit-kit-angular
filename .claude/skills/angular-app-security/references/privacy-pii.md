# Privacy & Personal Data - Review Guide for Angular apps (area code PRIV)

A browser app moves personal data to places a backend team rarely sees: browser storage, service-worker
caches, the SSR state script in the HTML, CDN caches, analytics/session-replay vendors, tag managers,
error trackers and third-party scripts that can read the whole DOM. Review where personal data flows,
whether that flow is necessary, and whether it is controlled.

Regulations commonly in scope (confirm with the team's legal/compliance owner - Claude does not give
legal advice): GDPR (EU), UK GDPR, ePrivacy (cookies/consent), India DPDP Act 2023, CCPA/CPRA (California),
HIPAA (US health), PCI DSS 4.0 (card data; client-side script requirements 6.4.3 and 11.6.1), COPPA,
sector rules. Map findings to *engineering* controls, not legal conclusions.

## 1. Inventory personal data
- TypeScript models/interfaces and API DTOs holding PII: names, emails, phones, addresses, government IDs,
  health, financial, biometric, precise location (Geolocation API), children's data, free text.
- Forms collecting it (Reactive Forms / Signal Forms / template-driven): which fields, which are optional,
  which are sent where.
- Where it is **sent or kept**: API calls, `localStorage`/`sessionStorage`/IndexedDB, NgRx store and
  persisted slices, `TransferState`/HttpTransferCache (embedded in SSR HTML), `ngsw-config.json` data groups,
  URLs (route params, query params, fragments), analytics/session replay/error tracking, third-party
  widgets (chat, maps, payment iframes), print/export features (PDF/CSV generated client-side), clipboard.

## 2. Browser- and Angular-specific flows
- PII in URLs: `/users/:email`, `?email=` -> browser history, server/CDN logs, Referer to third parties,
  analytics `page_location`. Use opaque IDs and POST bodies.
- PII persisted in web storage without need or TTL; not cleared on logout (`localStorage.clear()` /
  store reset / `caches.delete` / service worker `unregister` where appropriate).
- Service worker `dataGroups` caching `/api/profile`, `/api/orders` -> data survives logout on shared
  devices.
- SSR: personalised pages cached by a CDN (missing `Cache-Control: private, no-store`); `TransferState`
  containing more fields than the page shows; prerendered pages for authenticated routes.
- Over-fetching: components receive whole user objects (incl. internal notes, hashes, roles) and display
  a few fields - the full object is in the network tab and in NgRx DevTools.
- Third-party scripts (tag managers, A/B testing, chat widgets) on pages with personal data or payment
  forms; no SRI; consent not collected before loading them (consent management platform wiring).
- Session replay (FullStory, LogRocket, Hotjar, Clarity, Sentry Replay, Datadog Session Replay) without input
  masking (`maskAllInputs`, `data-private`, `sentry-mask`) on personal-data forms.
- Client-side redaction only (masking in the template) while the API returns full values.
- Autocomplete on sensitive fields (`autocomplete="off"` is not a control, but `one-time-code`,
  `new-password` are correct hints); clipboard copy of secrets/IDs.

## 3. Storage & lifecycle (server side the app depends on)
- Encryption at rest for sensitive categories on the API side; field-level encryption for IDs/health data.
- Retention policies enforced by jobs vs "forever by default"; client caches have TTLs.
- Deletion/export endpoints (DSAR) cover DB + object storage + caches + logs + analytics vendors; the
  Angular app exposes them (account deletion/export UI) where required.
- Test fixtures, Storybook stories, Playwright/Cypress fixtures and mocks (`src/assets/mock/*.json`) with
  real personal data; production dumps in the repo.

## 4. Logging & telemetry
- `console.log(user)` in production bundles; error interceptors sending `HttpErrorResponse` (URL + body)
  to logging endpoints; Sentry `sendDefaultPii: true`; breadcrumbs with URLs containing emails.
- Analytics events with raw emails/phones as user IDs; GA4 user-provided data without consent.
- Server-side (`server.ts`/BFF) request logging with bodies.

## 5. Access
- Admin/support screens showing raw personal data; whether the **API** restricts them (not just a guard);
  audit logging of that access server-side.
- Debug routes or hidden components (`/debug`, `?debug=1`) rendering user records.

## Finding mapping
Use area `PRIV`, CWE-359 (Exposure of Private Personal Information), CWE-532, CWE-200, CWE-598 (sensitive
data in query strings), CWE-922 (insecure storage), CWE-524 (caching sensitive data).

## GDPR-oriented engineering rules (engineering controls, not legal advice)
Golden rule: collect less, store less, expose less, retain less.
- No personal data in URL paths or query strings (they end up in logs, caches and referrers).
- No third-party scripts or non-essential cookies before consent; consent state checked before analytics init.
- Logs: no request bodies with personal data; mask IPs where full IPs are not needed.
- Errors: RFC 9457 problem details with a correlation ID; no personal data or stack traces in bodies.
- Every personal-data store (including browser storage and SW caches) has an owner, a purpose and a
  retention rule; erasure covers DB, object storage, caches, analytics vendors, backups policy and logs.
- Typical retention starting points to confirm with legal: auth/audit logs 12-24 months, session tokens
  30-90 days, analytics around 13 months.
- Pseudonymise analytics identifiers; tests and fixtures use generated fake data (`@faker-js/faker`), never
  production copies.
- PR checklist: new personal fields justified, minimised, encrypted if sensitive, covered by retention and
  erasure, excluded from logs, URLs, browser storage and telemetry unless necessary.
(Adapted from github.com/github/awesome-copilot skills, MIT, (c) GitHub: gdpr-compliant.)
