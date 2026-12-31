---
name: angular-app-security
description: "White-box security review methodology for Angular v19-v22 applications, including SSR and legacy AngularJS, with a strict credential-containment focus (secrets never reach logs, API responses, the browser bundle, TransferState, or outbound requests). Use this skill whenever the user asks for a security review, audit, pentest-style code review, vulnerability scan, threat model, secrets check, or asks whether Angular code is secure."
---

# Angular Application Security Review

## When to use
- Full or partial security review of Angular v19-v22 applications, including SSR (`@angular/ssr`) and
  legacy AngularJS 1.x, a workspace library under `projects/`, or a Node `server.ts` BFF.
- Any question about secrets, tokens, `environment*.ts`, `fileReplacements`, logging of sensitive data,
  or error handling.
- Any code that handles HTTP, auth, files, templates, `bypassSecurityTrust*`, SSR host headers, or
  outbound requests.
- Reviewing a PR or diff for security regressions.

## Prerequisites
- Read `CLAUDE.md` (hard rules + finding format). Never read secret files; never print secret values.
- Optional but recommended: `bash security/scripts/run_scanners.sh` → `security-reports/raw/`.
- Do not install packages, run `ng build` / `ng test`, or start the application unless the human
  approves it.
- Load references on demand (do not load all at once):

| Need | Reference |
|---|---|
| Credentials, logging, error handling, telemetry, bundle | `references/credential-containment.md` |
| Angular / SSR / Node dangerous sinks and safe fixes | `references/angular-sinks.md` |
| Personal data, TransferState, service worker, retention | `references/privacy-pii.md` |
| Fail-open defaults and footgun APIs (`allowedHosts: ['*']`, `bypassSecurityTrust*`, `withNoXsrfProtection`) | `references/insecure-defaults-sharp-edges.md` |
| Finding every sibling of a confirmed bug | `references/variant-analysis.md` |
| MCP config files in the audited repo, audit-session preflight only | `scripts/mcp_config_audit.py` |
| Vetting third-party skills, agents, plugins, hooks, MCP configs | `references/skill-supply-chain.md` |
| Skill authoring quality | `references/skill-authoring-quality.md` |
| Final report structure | `references/report-template.md`, `security/schema/findings.schema.json` |

Framework-specific depth lives in the Angular bench: `dom-sanitizer-bypass-audit`,
`angular-template-injection-audit`, `angular-ssr-hydration-audit`, `httpclient-interceptor-xsrf-audit`,
`angularjs-legacy-audit`, `client-bundle-exposure-audit`, `browser-security-headers-csp-audit`,
`angular-routing-authz-audit`. This skill supplies the shared triage and references.

## Workflow

### Step 1 — Map the attack surface (never skip)
1. Identify stack and versions from `package.json`, the lockfile, `angular.json`, Dockerfile and CI.
   Record `@angular/core`, `@angular/common`, `@angular/ssr`, `zone.js`. Supported majors as of
   2026-12-22: v22 (active) and v21 (LTS); v20 and older get no patches.
2. Enumerate **entry points**: Angular routes and guards (UX), HttpClient calls, SSR `server.ts`
   routes, Express/Nest handlers shipped with the workspace, WebSockets, webhooks on the Node server.
3. Enumerate **sinks** listed in `references/angular-sinks.md`: `bypassSecurityTrust*`, `[innerHTML]`,
   `Renderer2` HTML/URL, `eval`/`new Function`, interceptor `Authorization` attachment, SSR relative
   URLs, `TransferState`, `ngsw-config.json`, `server.ts` `fs`/`child_process`/`redirect`.
4. Identify **trust boundaries**: browser ↔ API, SSR server ↔ API, SSR HTML ↔ CDN, interceptor ↔
   third-party hosts, tenant ↔ tenant, build time (`fileReplacements`, `angular.json` `define`) ↔
   `dist/**/browser`.
5. Build a **credential inventory by NAME**: `environment*.ts` keys, server `process.env`, where
   loaded, whether they ship to the browser, what privileges each grants.

### Step 2 — Trace untrusted data (source → sink)
Untrusted sources: `ActivatedRoute` params/query, `withComponentInputBinding()` inputs, forms,
`postMessage`, `localStorage`, API responses carrying other users' content, SSR `Host` /
`X-Forwarded-*`, `req.body` on `server.ts`. For each sink, walk backwards: is the input validated,
sanitized, authorized **on the server**, and kept out of the browser bundle?

### Step 3 — Area checks
Run the reference checklists for: credentials (INV-01…10), authentication and access control (guards
are not authz), injection, SSRF (including SSR host trust CVE-2026-27739), files, crypto,
config/CORS/headers/CSP, data layer on the BFF, privacy, webhooks, OAuth/OIDC, business logic,
supply chain, CI/CD, hidden Unicode. Hand stack-specialist sinks to the bench listed above.

### Step 4 — Triage every candidate finding
Files containing secret-like values cannot be opened with Read (the guard blocks it): use
`python3 security/scripts/redact.py -n <file>` for a numbered, masked view.

Before reporting, answer all four:
1. **Is the input attacker-controlled?**
2. **Is the sink reachable** from a production entry point?
3. **Do existing controls stop it?** (server authz, default sanitizer, interceptor origin allowlist,
   `allowedHosts`). A guard or template role check is **not** a control.
4. **What is the blast radius?** (one user, all tenants, tokens, the Node server)

If (1) or (2) is unknown → `Needs verification`, max Medium. Tests/examples → Info unless shipped.

### Step 5 — Report
Use the finding format in `CLAUDE.md` and `references/report-template.md`. Mask every secret.
Include the credential-containment scorecard (INV-01…INV-10 PASS/PARTIAL/FAIL) and a prioritised
remediation roadmap.

## Worked examples (input → expected handling)
- Route `/admin` uses `canActivate: [AdminGuard]` and the API `DELETE /api/users/:id` has no role check
  → **APP finding** (guard is UX; server is missing BFLA).
- `this.sanitizer.bypassSecurityTrustHtml(comment.body)` → **CLIENT finding**; hand depth to
  `dom-sanitizer-bypass-audit`.
- Interceptor sets `Authorization` on every `req.url` including `https://analytics.example` →
  **CRED/CLIENT finding**; hand to `httpclient-interceptor-xsrf-audit`.
- `angular.json` `"allowedHosts": ["*"]` with SSR → **SSR finding** (CVE-2026-27739 pattern); hand to
  `angular-ssr-hydration-audit`.
- `environment.prod.ts` holds a private API key after `fileReplacements` → **Critical CRED** (the value
  is inlined into `dist/**/browser`).

## Verification
- Every finding has file:line, source → sink, scenario, fix, and verification step.
- Scorecard covers all 10 invariants with evidence.
- `python3 security/scripts/redact.py --check security-reports/*.md` exits 0.
- Coverage table lists every area as Reviewed / Not applicable / Not reviewed (with reason).

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
