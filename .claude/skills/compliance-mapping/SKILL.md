---
name: compliance-mapping
description: "Maps verified security findings, the credential-containment scorecard, privacy hand-offs and CTRL control-evidence items to control frameworks for engineering leadership - NIST CSF 2.0, ISO/IEC 27001:2022 Annex A, SOC 2 TSC, CIS Controls v8, OWASP ASVS 5.0, OWASP Top 10:2025 and OWASP API Security Top 10 - producing a gap table, a risk register and audit-evidence pointers. Engineering decision support, never a legal or certification opinion. Preloaded by the compliance-mapper subagent; use via /compliance-map."
---

# Compliance mapping (decision support, not legal advice)

Topics adapted from skill 19-grc-compliance in github.com/Masriyan/Claude-Code-CyberSecurity-Skill (MIT,
author Masriyan). Input is the kit's **verified** output only; this skill creates no new SEC findings.

## Inputs
`security-reports/findings.json` (or `SECURITY_AUDIT_REPORT.md`), the INV scorecard, optional
`security-reports/quality-gate/` and `docs/` reports, `findings/privacy.md`,
`governance/control-evidence.md` + `CTRL-*`, and the framework(s) requested. Artefact list:
`references/framework-inputs.md`.

## Workflow
1. **Select frameworks** - only those requested (default: NIST CSF 2.0 + OWASP ASVS 5.0). Add ISO 27001,
   SOC 2 or CIS when the human asks. Privacy regulation items stay engineering controls.
2. **Map each finding** to the controls it evidences as failing, by control ID and name. Examples:
   access-control findings -> CSF PR.AA, ISO 27001 A.5.15/A.8.3, SOC 2 CC6.1, ASVS V8;
   secrets in source or `environment*.ts` -> CSF PR.DS, ISO A.8.24/A.5.17, CIS 3/16;
   logging gaps -> CSF DE.CM, ISO A.8.15/A.8.16, SOC 2 CC7.2;
   supply chain -> CSF GV.SC, ISO A.5.21, SSDF PW.4;
   XSS / sanitizer bypass / missing CSP -> ASVS output-encoding and browser chapters;
   SSR host trust and TransferState leaks -> ASVS session and data-protection chapters;
   `CTRL-*` -> evidence-pointer / drift rows;
   privacy findings -> GDPR/DPDP/CCPA engineering controls, never legal conclusions.
   Verify control numbering against the framework edition you cite; when unsure, cite the control name only.
3. **Gap table** per framework - control | status (Gap / Partial / Evidence of control / Not assessed) |
   finding IDs or evidence (`file:line`) | owner role. Governance IDs support Gap/Partial only (see reference).
4. **Risk register** - one row per open Critical/High (and grouped Medium): Risk | Asset | Threat |
   Likelihood 1-5 | Impact 1-5 | Inherent | Existing controls | Residual | Treatment | Owner | Due.
5. **Audit evidence pointers** - prefer the pack from `policy-control-evidence-auditor` when present;
   otherwise where an auditor would find proof (CI config, `angular.json`, tests, policies in the repo),
   and what is missing (policies, procedures, records not in code).
6. **Not assessable from code** - list explicitly (training, HR, vendor contracts, BC/DR tests, legal basis).

## Rules
- Never state that the system "is compliant" or "passes" a framework; say what the code evidences.
- Privacy regulation items are engineering controls, not legal conclusions; recommend legal review.
- No new findings; disagreements with a finding go back to `/security-audit` verification.

## Output contract
Executive summary (3-5 sentences); per-framework gap table (every Gap or Partial row cites the finding IDs
behind it; a gap with no finding gets `GAP-<NNN>` with the missing control, fixable with `/fix GAP-<NNN>` for
its code side, with owner or policy actions listed separately); risk register; audit evidence pointers;
not-assessable list; limitations.

## Self-check before returning
Every Gap row cites at least one finding ID or governance ID (`CTRL`/`SEC`/`PRIV`/`GAP`);
every control ID is from the edition named in the header; no certification language.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
