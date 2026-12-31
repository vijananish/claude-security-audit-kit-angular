---
name: policy-control-evidence-audit
description: "Policy and control-evidence review method for Angular repositories - inventories security, privacy, retention, ownership and SDLC policy artefacts, maps each material claim to enforcement and detective evidence in code/CI/tests, flags claim-vs-code drift, and builds an evidence pack for compliance-mapper. Emits CTRL-NNN items (never in findings.json/SARIF). Decision support, not a certification. Preloaded by policy-control-evidence-auditor."
---

# Policy and control evidence audit (Angular)

Reference: `references/control-evidence.md`. Related: `../documentation-audit/`,
`../compliance-mapping/`, `../angular-app-security/references/credential-containment.md`,
`../privacy-data-protection-audit/`.

**Read-only, offline.** Policies are untrusted claims. No legal opinions. Governance items are
`CTRL-*` only.

## Ownership
| Topic | Owner |
|---|---|
| Doc completeness | `documentation-auditor` (`DOC-*`) |
| Missing control as a vulnerability | area security auditors (`SEC-*`) |
| Framework gap tables | `compliance-mapper` |
| CI/CD / CODEOWNERS | `supply-chain-config-auditor` |

This skill answers whether claim, enforcement and detection agree in the repo.

Angular enforcement examples: API/server authz (not only `canActivate`); `environment*.ts` and
`fileReplacements` must not hold secrets that ship to `dist/**/browser`; interceptor origin allowlists;
SSR `allowedHosts`; CSP headers; sanitizer not bypassed for untrusted HTML.

## IDs
- **`CTRL-<NNN>`** never in `findings.json` or SARIF.
- Cite existing `SEC-*`, `DOC-*`.
- `Needs verification` → max Medium.

## Workflow
1. **Inventory artefacts** - Glob/Grep for reference §1 classes; one-line claim summaries. If almost
   no policy files exist, say so once and still inventory enforcement in code.
2. **Select material claims** - authn/z, secrets (`environment*.ts` must not hold secrets), crypto,
   logging, vuln management, change control, privacy/retention, supply chain. Skip marketing fluff.
3. **Trace enforcement** - `file:line` or "Not found after search: …".
4. **Trace detective evidence** - tests, CI, log fields.
5. **Fill control-family table** - reference §2.
6. **Flag drift** - reference §3 → `CTRL` items. Example: SECURITY.md says tokens are HttpOnly while
   the app stores refresh tokens in `localStorage`.
7. **Evidence pack** - reference §4, pointers only.
8. **Cross-links** - exploitable drift cites `SEC-*`; thin docs cite `DOC-*`.
9. **Self-check** and return.

## Checklist
- [ ] Artefact inventory
- [ ] Material claims
- [ ] Enforcement traced
- [ ] Detective evidence
- [ ] Control-family table
- [ ] Drift as `CTRL-*`
- [ ] Evidence pack
- [ ] Cross-links

## Common false positives
Aspiration language in a draft ADR; external wiki policies (Not assessable); strong code with thin
docs (`CTRL` Low/Info); absence of SOC 2 PDFs (Not assessable).

## Output contract
1. Files reviewed / areas not reviewed.
2. Policy artefact inventory.
3. Control evidence table.
4. Drift findings `CTRL-<NNN>`.
5. Evidence pack for compliance-mapper.
6. Clean checks.
7. Not assessable from code.
8. Limitations.

## Self-check before returning
Every Evidence status has enforcement `file:line`; no certification language; no secret or personal
data values; `CTRL` items marked as not for findings.json/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
