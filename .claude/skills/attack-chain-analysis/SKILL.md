---
name: attack-chain-analysis
description: "Red-team attack-chain method for verified Angular findings - builds an attacker-reachability graph from recon entry points (anonymous user, low-privilege user, XSS or sanitizer bypass, leaked token in the bundle or web storage, poisoned dependency) through verified findings and missing controls to credential theft, cross-tenant access or data exfiltration, writes CHAIN-NNN entries with MITRE ATT&CK tactics and a combined severity that may exceed every link, and ranks chain-breaker fixes. Never invents vulnerabilities. Preloaded by attack-chain-analyst."
---

# Attack-chain analysis (Angular)

Specialists rate findings in isolation. This skill asks what an attacker gets by **combining** them.
Output IDs are `CHAIN-<NNN>`. A chain is not a new SEC finding and is not added to `findings.json`
unless the orchestrator chooses to record it. Rubric: CLAUDE.md §7. References:
`../angular-app-security/references/angular-sinks.md`,
`../angular-app-security/references/credential-containment.md` (INV-01..INV-10).
Never execute code, send payloads or make network calls (CLAUDE.md §3 rule 11).

## Scope boundary
Compose **verified** findings and explicitly cited missing controls. Do not discover new bugs, re-verify
single findings, or change severities. Rejected / `false_positive` findings are never links.

## Inputs
- Verified findings and `verification.md`.
- `security-reports/00-recon.md` (required): routes, guards, API hosts, SSR yes/no, credential names,
  `environment*.ts` / `fileReplacements` exposure.
- Threat model if present.
- Cited missing controls (guard-only authz, interceptor without origin allowlist, `allowedHosts: ['*']`).

## Workflow
1. **Index links** - `ID | file:line | precondition | capability gained | severity`. Missing controls:
   `MISSING:<source note>`.
2. **Entry points** - ONLY from recon: unauthenticated API, UI-only guard, XSS via `innerHTML` or
   `bypassSecurityTrust*`, leaked token in `dist/**/browser` or `localStorage`, SSR host-header SSRF,
   poisoned dependency. Insider start only if recon names that actor.
3. **Reachability graph** - edge when capability at A satisfies B's precondition. Stop at credential
   theft (name the INV), cross-tenant access, RCE on the SSR Node process, privilege escalation,
   data exfiltration, integrity loss.
4. **Try the classic Angular chains explicitly** - found / partial / not applicable:
   - Router guard only + API missing authz -> unauthorized data or mutation;
   - XSS / `bypassSecurityTrust*` + token in `localStorage` -> account takeover (INV-08);
   - Interceptor attaching `Authorization` to a third-party or protocol-relative host -> token theft
     (INV-07; CVE-2025-66035 class if XSRF/token sent cross-origin);
   - Secret in `environment.prod.ts` after `fileReplacements` compiled into `dist/**/browser` (INV-05);
   - SSR relative URL + untrusted `Host` / `allowedHosts: ['*']` -> SSRF and credential leak
     (CVE-2026-27739);
   - TransferState or HttpTransferCache embedding personal API data in HTML that a CDN caches;
   - plus threat-model chains (open `returnUrl` + token in query).
5. **Write each chain** with ATT&CK tactics and final impact.
6. **Combined severity** by CLAUDE.md §7; may exceed every link. Hypothetical link -> `Needs verification`,
   max Medium, listed for `finding-verifier`.
7. **Chain breakers** - rank fixes by chains broken, then severity removed, then effort S/M/L.
8. **Re-rating recommendations** to the orchestrator; do not edit findings.

## Chain entry format
```
### CHAIN-<NNN>: <short title>
- **Combined severity:** Critical | High | Medium | Low
- **Confidence:** Confirmed | Likely | Needs verification
- **Entry point:** <route / XSS sink / SSR / bundle> (00-recon.md section)
- **Preconditions:** ...
- **Steps:**
  | # | Tactic (ATT&CK) | Finding ID | file:line | Capability gained |
- **Impact:** ...
- **Chain breaker:** ... (breaks N chains)
```

## Common false positives
A guard plus a confirmed API check is not a missing-authz link. A sanitizer bypass that cannot reach
tokens (no XSS impact, no storage) may still chain with other findings - record Partial if the second
link is missing.

## Output contract
1. Inputs used and coverage; classic chains tried (found / partial / n/a).
2. Mermaid `flowchart LR` attack-path graph (no secrets, no internal hostnames).
3. CHAIN-NNN entries, highest combined severity first.
4. Chain-breaker ranking.
5. Re-rating recommendations.
6. Hypothetical links for verification.
7. Limitations.

## Self-check before returning
Every step cites a verified finding or cited missing control; chains start at recon entry points;
hypothetical links cap at Medium; no SEC ID created; zero chains reported as none found from these
inputs; no secret values.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
