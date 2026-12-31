---
name: threat-modeling
description: "Architecture threat-modelling method for Angular v19-v22 applications, including SSR and legacy AngularJS - system context, Mermaid data-flow diagram with trust boundaries (browser, SSR server, APIs, third-party scripts and CDNs, build/CI), assets, threat actors, STRIDE plus Angular-specific threats (XSS, sanitizer bypass, token theft from storage, SSR host trust, TransferState leaks), existing controls verified in code, likelihood x impact, top risks with code locations, and an incremental mode that compares against the previous model (new / resolved / still present, STRIDE heatmap). Preloaded by the threat-modeler subagent; used by /threat-model."
---

# Threat modelling (STRIDE + Angular browser/SSR boundaries)

Topics adapted from the threat-model-analyst skill in github.com/github/awesome-copilot (MIT, (c) GitHub)
and the kit's own recon. References: `../angular-app-security/references/angular-sinks.md`,
`../angular-app-security/references/credential-containment.md` (credential assets).

## Inputs
`security-reports/00-recon.md` (required), scope, and optionally the previous `security-reports/THREAT_MODEL.md`
and `security-reports/findings.json` (incremental mode).

## Workflow
1. **Context** - purpose, users, deployment (static host, CDN, `@angular/ssr` Node server), external
   dependencies (from recon; verify key facts in code).
2. **Data-flow diagram** - Mermaid flowchart: processes, data stores, external entities, data flows,
   trust boundaries (internet/CDN, browser, SSR `server.ts`, backend API, third-party scripts, CI/CD/build,
   tenant/tenant).
3. **Assets** - credentials (by NAME), session tokens, user and tenant data by sensitivity tier,
   money/credit operations, actions with real-world effect, availability of the SSR server.
4. **Threat actors** - anonymous visitor, authenticated user, XSS on any page, malicious third-party
   script, insider, compromised npm package, Host-header attacker against SSR.
5. **Threats per boundary** - STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of
   service, Elevation of privilege) plus Angular-specific: `bypassSecurityTrust*` / `[innerHTML]`,
   interceptor sending tokens to third-party hosts, tokens in `localStorage`, `allowedHosts` `*`,
   TransferState personal data in HTML, service-worker cache of `/api/**`, open redirects,
   `withNoXsrfProtection` with cookie sessions, AngularJS `$sce.trustAs*` if legacy code is present.
6. **Verify before flagging** - for each threat, look for the control in code (`file:line`); classify
   Mitigated / Partially mitigated / Unmitigated / Unknown. A threat with an existing confirmed finding
   cites the finding ID instead of restating it.
7. **Rate** likelihood (1-5) x impact (1-5); map to CWE and OWASP Top 10:2025 / API Top 10 where
   it fits (optional CVSS 4.0 vector for unmitigated High risks).
8. **Top 10 risks** with recommended controls, each linked to the code location where the control belongs.
9. **Incremental mode** (previous model exists) - label each threat New / Still present / Resolved
   (with evidence of the fix) / Changed severity; add a STRIDE x boundary heatmap of counts and a
   "what changed in the architecture" section (new routes, SSR config, third-party scripts, data stores).

## Output contract
`THREAT_MODEL.md` body: context; Mermaid DFD; assets; actors; per-boundary threat table
(`ID | boundary | category | threat | control (file:line) | status | L | I | risk | finding ID`), where ID is
`TM-<NNN>` (stable across incremental runs; a threat keeps its ID); an Unmitigated or Partially mitigated
threat with no finding ID is fixable with `/fix TM-<NNN>` (add the missing control);
STRIDE heatmap; top 10 risks and controls; changes since the previous model (incremental mode);
assumptions and open questions; limitations.

## Self-check before returning
Every "Mitigated" cites a `file:line`; every trust boundary in the diagram appears in the threat table;
no credential value or internal hostname appears.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
