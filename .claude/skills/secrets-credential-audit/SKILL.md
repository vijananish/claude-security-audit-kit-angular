---
name: secrets-credential-audit
description: "Credential-containment audit method for Angular apps - walks INV-01 to INV-10 (secrets in source, environment*.ts and git history, server-only loading for SSR, logs, API responses, the browser bundle, TransferState, outbound channels and interceptors, storage at rest, scoping and rotation, telemetry scrubbing), traces each credential NAME, and produces the PASS/PARTIAL/FAIL scorecard and rotation list. Preloaded by secrets-credential-auditor."
---

# Secrets and credential-containment audit (Angular)

Question: **can any credential reach the browser bundle, a log, an API response, TransferState or a
third party?** Reference: `../angular-app-security/references/credential-containment.md` (work through
INV-01 -> INV-10 in order). Shared base: `angular-app-security`.

## Inputs
Scope; recon (credential inventory with exposure class); scanner output under `security-reports/raw/`
if present; audit trail; `client-bundle-exposure-auditor` report if it ran.

## Workflow
1. **Seed candidates** from scanner output and guard blocks in the audit trail; view blocked files
   only via `python3 security/scripts/redact.py -n <file>`. Committed `.env` files reported by path
   only.
2. **Git remotes** - `git remote -v | python3 security/scripts/redact.py`.
3. **Lifecycle per credential NAME** - load -> hold -> use. Can it reach `environment.ts` /
   `environment.prod.ts` after `fileReplacements`, `angular.json` `define`, assets, source maps,
   `dist/**/browser`, `console.log`, TransferState, an interceptor, a URL? Public values (publishable
   keys, API base URLs) belong in environment files; secrets do not.
4. **Sweep channels** - server logs, SSR error pages, `@sentry/angular`, interceptors attaching
   tokens to non-allowlisted hosts (cite `httpclient-interceptor-xsrf-audit`), TransferState
   (`ng-state` script), `ngsw-config.json` caching authenticated responses.
5. **Storage** - tokens in `localStorage` vs HttpOnly cookies / BFF (INV-08); DB encryption of
   refresh tokens on the server.
6. **Score** each invariant PASS / PARTIAL / FAIL with evidence; build the rotation list.

## Severity
Any real-looking secret in the tree or history = **Critical**, rotate immediately. A secret in
`environment*.ts` that `fileReplacements` ships to `dist/**/browser` = **Critical**. Leak path
reachable by an unauthenticated user = Critical; authenticated = High; insider or debug in prod =
Medium.

## Checklist
- [ ] Scanner and guard-block seeds
- [ ] Git remotes redacted
- [ ] Lifecycle per NAME including fileReplacements and dist/**/browser
- [ ] Channel sweep (logs, TransferState, interceptors, telemetry)
- [ ] Storage at rest / browser storage
- [ ] INV-01..INV-10 scorecard
- [ ] Rotation list

## Common false positives
Placeholders in `.env.example`; publishable Stripe/Firebase keys and OIDC client IDs (still check
restrictions); `environment.ts` holding only public API URLs; test fixtures with obviously fake values.

## Output contract
1. Files reviewed / areas not reviewed (with reason).
2. Findings in CLAUDE.md §6 format, area `CRED` (or `CLIENT` when the leak is into the browser),
   numbered from 001, every value masked.
3. Clean checks (one line each, with `file:line`).
4. Scorecard INV-01..INV-10: `ID | status | evidence`.
5. Rotation list: credential NAME -> why -> where used.

## Self-check before returning
`python3 security/scripts/redact.py --check` would pass on your text; no value or length hint beyond
the mask format; every FAIL has a finding.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
