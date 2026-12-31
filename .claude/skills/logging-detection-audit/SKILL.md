---
name: logging-detection-audit
description: "Security logging, detection and incident-response-readiness review for Angular applications, including SSR (OWASP A09:2025) - whether security-relevant events are logged on the API and SSR server (auth success/failure, authorization denials, admin and export actions, webhook failures, interceptor/auth errors), whether browser console logs leak tokens or personal data, retention, draft detections, and a detection-validation table for confirmed Critical/High findings. Static, no-network. Preloaded by logging-detection-auditor."
---

# Security logging and detection audit (Angular)

Browser `console.log` is visible to the user; the API and `server.ts` are where audit logs must live.
Secrets in logs -> secrets auditor (INV-03). Tokens in browser logs are a finding.
References: `../angular-app-security/references/credential-containment.md`.

## Inputs
Scope; recon; logger on the API/SSR server; Angular `ErrorHandler`; `@sentry/angular`; confirmed
Critical/High findings if available.

## Workflow
1. **Logging setup** - server logger (pino/winston/`console` in `server.ts`), Angular `ErrorHandler`,
   Sentry Angular, request IDs forwarded from interceptors, UTC timestamps, forwarding target.
2. **Event coverage matrix** - who / what / when / outcome / source IP on the **server**:
   - login success and failure, token refresh, logout
   - 401/403 from the API and SSR handlers
   - admin actions, exports, deletions
   - webhook signature failures
   - SSR auth failures and interceptor stripping/rejecting tokens (server-side if logged)
   - startup with insecure settings
3. **Log hygiene** - no tokens, cookies, or PII in `console`, TransferState, or server logs; error
   interceptor must not print `Authorization` headers; log injection neutralised; volume bounded.
   Personal data -> `PRIV`; secret values -> cite INV-03.
4. **Retention and integrity** - retention, off-host shipping, access to logs, no client-side "audit log"
   as the only record.
5. **Detections (drafts)** - Sigma-style rules on server fields (login brute force, 403 spikes,
   webhook signature failures, SSR 5xx bursts). Mark **unverified**.

## Incident-response / forensic readiness
- Audit trail on the API/SSR server with actor, request ID, action, outcome, UTC time.
- Tamper evidence; correlation IDs from browser interceptor through API/`server.ts`.
- Retention vs privacy limits; breach-scope fields (tenant, records touched).
Gaps are `CONF` or `APP`, Low-to-Medium unless they blind the team to Critical/High exploitation.

## Detection validation
For each confirmed Critical/High finding: what log event would appear, and does a detection exist?
`finding ID | observable signal | emitted today? | draft detection | gap`. Never fabricate log lines.
Detection coverage never downrates the finding.

## Checklist
- [ ] Logging setup (server vs browser)
- [ ] Event coverage matrix
- [ ] Hygiene (console, TransferState, server)
- [ ] Retention and integrity
- [ ] Draft detections labelled unverified
- [ ] IR readiness
- [ ] Detection-validation table when findings provided

## Common false positives
Platform access logs configured in hosting files; `console.error` of a generic user-facing message
without tokens; framework HTTP error logs on the API that already record status (still need user id
for authz events).

## Angular and SSR logging specifics
- **Server side (`server.ts`, BFF):** structured logger (pino, winston) with redaction paths for
  `req.headers.authorization`, `req.headers.cookie`, `set-cookie`; request ID middleware; log SSR render
  failures (`AngularNodeAppEngine.handle` rejections) without the error's upstream body (2026 advisory
  GHSA-wvhj-7v3h-7wf6 shows non-Error rejections leaking upstream details); log rejected hosts
  (`allowedHosts`) and oversized bodies (`maxResponseBodySize`) as security events.
- **Browser side:** a custom `ErrorHandler` or `provideBrowserGlobalErrorListeners()` sending errors to a
  backend must scrub URLs (tokens in query strings), request bodies and `HttpErrorResponse.error`.
  `console.*` in production builds is a leak path and noise; check for a logging service with levels.
- **Security events the server must log** (the browser cannot be trusted to): login success/failure,
  MFA, password reset, authorization denials on API routes, admin actions, data export, CSP violation
  reports (`report-to` / `report-uri` endpoint), Trusted Types violations, rejected XSRF tokens,
  rate-limit hits.
- **CSP and Trusted Types reports** are a cheap XSS detection signal: if CSP exists but has no reporting
  endpoint, record a detection gap.
- **Telemetry:** Sentry Angular `beforeSend` / `beforeBreadcrumb`, Datadog RUM `beforeSend`, OpenTelemetry
  web exporters - scrub tokens, cookies and personal data (INV-10).
- **Draft detections:** spikes of 4xx on `/api/admin/**` from non-admin sessions; SSR requests with
  unexpected `Host` / `X-Forwarded-Host`; CSP violation bursts for `script-src`; repeated XSRF failures.

## Output contract
1. Files reviewed / areas not reviewed.
2. Event coverage matrix.
3. IR/forensic-readiness checklist.
4. Findings `APP` / `CONF` / `PRIV`.
5. Draft detection rules with unverified label.
6. Detection-validation table when provided.
7. Clean checks.

## Self-check before returning
No real log values quoted; detections use fields the server emits; no live IR or network.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
