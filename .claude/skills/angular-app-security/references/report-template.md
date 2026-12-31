# Security Audit Report — <repository name>

| | |
|---|---|
| Date | YYYY-MM-DD |
| Commit | `<git rev-parse HEAD>` |
| Scope | <paths / services in scope> |
| Out of scope | <excluded> |
| Method | White-box code review assisted by Claude Code + deterministic scanners (list which ran) |
| Reviewer | Claude Code (security-audit kit) — **requires human validation** |

## At a glance
**Verdict:** 🔴 Not ready / 🟠 Ready with fixes / 🟢 Ready - <one sentence why>

**In one paragraph:** <what was reviewed, what is good, what is worrying, whether passwords and keys are
kept safe - written for someone who does not write code>

| Action | Count | What it means |
|---|---|---|
| 🔴 Fix now | | Real, reachable problems. Fix before the next release or merge. |
| 🟠 Fix this sprint | | Real problems with limited reach, or serious ones still being confirmed. |
| 🟡 Plan it | | Hardening and quality gaps. Backlog with an owner. |
| 🟢 No action | | Observations, accepted risks, things confirmed to be fine. |

**Top risks in plain words:**
1. <what could happen, to whom - one sentence>
2. <...>
3. <...>

**Decision needed from you:** <accept a risk / fund work / pick an owner - or "None">
**Effort for everything in 🔴 and 🟠:** about <N> engineer-days.

**Contents:** 1 Summary · 2 System overview · 3 Credential scorecard · 4 Findings · 5 Roadmap · 6 Coverage ·
7 Changes since last audit · 8 Rejected candidates · 9 Machine-readable output · 10 Limitations ·
11 Completeness · Glossary

## 1. Executive summary
3–6 sentences for leadership: overall risk posture, the most important issues in plain
language, whether credentials are contained, and the top three actions.

| Severity | Count | Fix now | Fix this sprint | Plan it | No action |
|---|---|---|---|---|---|
| Critical | | | | | |
| High | | | | | |
| Medium | | | | | |
| Low | | | | | |
| Info | | | | | |

## 2. System overview & threat model
- Architecture summary (Angular app and version, render modes (CSR / SSR / prerender), `server.ts` / BFF,
  APIs called, identity provider, CDN/hosting, third-party scripts and SDKs).
- Trust boundaries and the main data flows (a Mermaid diagram is welcome).
- Assets: credentials and session tokens, user data, tenant data, money/actions, the integrity of the
  delivered JavaScript (bundle, CDN, third-party scripts).
- Threat actors considered: anonymous internet user, authenticated user, malicious tenant, attacker-controlled
  content rendered by the app (stored XSS, CSTI), malicious website (CSRF, postMessage, clickjacking),
  attacker-controlled request headers to the SSR server, compromised npm dependency or CDN script, insider.

## 3. Credential containment scorecard
| ID | Invariant | Status | Evidence |
|---|---|---|---|
| INV-01 | No secrets in source/history | | |
| INV-02 | Server-only centralised loading | | |
| INV-03 | No secrets in logs | | |
| INV-04 | No secrets in responses / SSR errors | | |
| INV-05 | No secrets in the client bundle | | |
| INV-06 | SSR boundary: TransferState, cross-request state | | |
| INV-07 | No outbound leakage (interceptors, XSRF, URLs) / SSR SSRF | | |
| INV-08 | Tokens at rest (browser storage, SW cache, DB) | | |
| INV-09 | Scoped, separated, rotatable | | |
| INV-10 | Telemetry scrubbed | | |

Credential inventory (names only):
| Name | Loaded at | Used by | Privilege | Notes |
|---|---|---|---|---|

### 3b. Angular platform posture
| Item | Value | Evidence |
|---|---|---|
| Angular version (`@angular/core`, `@angular/ssr`, `@angular/build`) | <x.y.z> - supported? (v22 active, v21 LTS as of 2026-12-22) | package.json / lockfile |
| Patched against 2025-2026 advisories (>= 22.3.4 / 21.2.28) | yes / no - list missing | `npm audit` / osv-scanner |
| Render modes | CSR / SSR / prerender per route | `app.routes.server.ts` |
| `allowedHosts` / `trustProxyHeaders` (SSR) | | angular.json / server.ts |
| CSP (`autoCsp`, header) and Trusted Types | | angular.json / server / hosting config |
| Source maps in production | on / off / hidden | angular.json |
| `bypassSecurityTrust*` count | N (each listed in findings or clean checks) | search used |
| AngularJS 1.x present | yes (finding) / no | retire.js / search |

## 4. Findings
Ordered by severity, then confidence. Use the mandatory format from CLAUDE.md §6. AREA codes for this kit:
`CRED` credentials, `APP` API/web/authz, `DATA` databases, `SUPPLY` dependencies/CI/EOL framework,
`CONF` configuration/deployment/headers, `PRIV` personal data, `CLIENT` browser/bundle/DOM XSS/sanitizer/
storage, `SSR` server rendering/hydration/TransferState/server.ts, `DOS` resource exhaustion.

### 4b. Attack chains (red-team view — from `findings/chains.md`, when attack-chain-analyst ran)
| Chain | Combined severity | Confidence | Entry point | Steps (finding IDs) | Final impact |
|---|---|---|---|---|---|
| CHAIN-001 | | | | SEC-…→SEC-…→SEC-… | |

**Chain breakers** (fix these first — each breaks the most chains):
| Fix / finding ID | Chains broken | Effort |
|---|---|---|

Chains link only verified findings; a chain with a hypothetical link is `Needs verification` and capped at
Medium. CHAIN entries are not new findings and are not in `findings.json`/SARIF.

## 5. Remediation roadmap
Order within each priority: chain breakers first, then by severity.
| Priority | Finding IDs | Action | Owner | Effort |
|---|---|---|---|---|
| Immediate (24–48h) | | Rotate exposed credentials; disable debug; close unauth endpoints | | |
| Short term (≤2 weeks) | | | | |
| Medium term (≤1 quarter) | | | | |

## 6. Coverage
| Area | Status | Notes |
|---|---|---|
| Credentials & secrets | Reviewed / N/A / Not reviewed | |
| AuthN / AuthZ | | |
| DOM XSS / DomSanitizer bypasses / template injection | | |
| HttpClient, interceptors, XSRF, token storage | | |
| SSR / hydration / TransferState / server.ts | | |
| Router guards vs server authorization | | |
| CSP / Trusted Types / security headers / service worker | | |
| Client bundle exposure (environment files, source maps, dist) | | |
| Legacy AngularJS 1.x | | |
| Injection in server.ts / BFF (SQL, command, path, SSRF) | | |
| Database layer | | |
| Configuration & deployment | | |
| Privacy / personal data | | |
| Webhooks / OAuth / GraphQL / business logic | | |
| Dependencies & CI/CD | | |
| Hidden Unicode | | |
| Claude/agent tooling config in repo (`.claude/`, `.mcp.json`, CLAUDE.md, AGENTS.md) - audit-session safety | | |

Scanners run: <gitleaks / trufflehog / semgrep / npm audit / osv-scanner / eslint (angular-eslint, security) / retire.js / zizmor / hadolint — versions>; not run: <list>.

### 6b. File coverage ledger (merged from every agent; see the `report-completeness` skill)
Files in scope: N (`git ls-files <scope> | wc -l`, or the diff-mode list) | Reviewed R | Partially reviewed P |
Not reviewed U | Not applicable A  (R+P+U+A = N). List every Partially reviewed and Not reviewed file with
the reason and which agent should cover it next.

### 6c. Not checked
Every check any agent marked `Not checked`: agent | check | reason | how to close it.

### 6d. Agents run
| Agent | Ran? (or skipped: reason) | Full output | Items returned | Output complete? |
|---|---|---|---|---|

## 7. Change since last audit
New / Persisting / Fixed table from `compare_findings.py` (omit on first audit).

## 8. Rejected / downgraded candidates
Brief list of candidates the verifier rejected and why (shows rigor, prevents re-reporting).

## 8b. Reconciliation
| Agent | Items returned | In this report | Rejected by verifier | Merged as duplicate (into ID) |
|---|---|---|---|---|
Totals must satisfy: returned = in report + rejected + merged. Any gap is a defect in the report.

## 9. Machine-readable output
`security-reports/findings.json` (schema `security/schema/findings.schema.json`) and
`security-reports/findings.sarif` (upload to GitHub code scanning). Audit trail: `security-reports/.audit/trail.jsonl`.

## 10. Limitations
Static review only; no runtime testing against live services; findings require human
validation; secret values were intentionally never read or reproduced.

## 11. Completeness statement
```
Files in scope: N | reviewed R | partial P | not reviewed U | not applicable A
Checks: C | finding F | clean K | not applicable X | not checked Y
Findings: n (Critical a, High b, Medium c, Low d, Info e) | rejected r | merged m
Agents: run g of h planned | all outputs complete: yes / no - <which, why>
```

## Glossary
Every technical term used in this report, in one plain sentence each. For example:
| Term | Meaning |
|---|---|
| IDOR | One user reading or changing another user's records just by changing an ID in the request. |
| XSS | Getting the victim's browser to run the attacker's script inside our site, with the victim's session. |
| CSP | A browser rule set, sent by our server, that limits which scripts may run. |
| SSRF | Making our server fetch a URL chosen by an attacker, often to reach internal systems. |
