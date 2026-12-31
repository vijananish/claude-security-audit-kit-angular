---
description: Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers. Decision support, not legal advice
argument-hint: "[frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]"
---

# /compliance-map

- **Purpose:** Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers
- **Arguments:** `[frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]`
- **Agents:** `compliance-mapper`, `policy-control-evidence-auditor`
- **Writes:** `compliance/<date>-<frameworks>.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** No: it maps already-verified findings to frameworks; run the audit in diff mode first if needed.

## Inputs and rules

Frameworks: `$ARGUMENTS`. Use the `compliance-mapping` skill. Follow CLAUDE.md §3.

Do not modify source code or findings in this command.

## Diff mode

Not available: it maps already-verified findings to frameworks; run the audit in diff mode first if needed.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. Require a verified audit: `security-reports/findings.json` (preferred) or `SECURITY_AUDIT_REPORT.md`.
   If neither exists, stop and suggest `/security-audit` first.
2. Resolve frameworks. Add PCI DSS 4.0 requirements 6.4.3 (inventory and integrity of scripts on payment
   pages) and 11.6.1 (change/tamper detection of payment-page headers and scripts) when recon shows the
   Angular app renders a payment page or embeds a payment iframe; whether PCI DSS applies is the team's call.
3. `mkdir -p security-reports/compliance`. Invoke **compliance-mapper** with the findings file, the
   scorecard, the Angular version/advisory status table, optional `security-reports/quality-gate/` and `security-reports/docs/`
   report paths, and the frameworks. For PCI DSS client-side requirements also pass
   `security-reports/findings/csp-headers.md` and `security-reports/findings/bundle.md` (CSP, SRI, third-party
   script inventory). For privacy frameworks (GDPR, DPDP, CCPA, HIPAA engineering
   controls) pass `security-reports/findings/privacy.md` (personal-data inventory, browser storage, analytics and session replay, erasure propagation table). For audit evidence pointers and
   claim-vs-code drift pass `security-reports/governance/control-evidence.md` (invoke
   **policy-control-evidence-auditor** first if missing and evidence-pack quality matters for the request).
4. Write `security-reports/compliance/<YYYY-MM-DD>-<frameworks-slug>.md`. Self-check with
   `python3 security/scripts/redact.py --check`.
5. In chat: the executive summary, the number of Gap / Partial / Evidence rows per framework, the top 5
   risks from the register, and the not-assessable list. State plainly that this is engineering decision
   support, not a compliance attestation or legal advice.
