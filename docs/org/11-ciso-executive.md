# Role brief: Chief Information Security Officer (CISO) / Executive Leadership

**Readers:** Chief Information Security Officer (**CISO**), Deputy CISO, Chief Technology Officer (**CTO**), Head of Security, Vice President (**VP**) Risk, founders in small companies, board technology/risk briefers  
**Your job with this kit:** understand **risk reduction, residual risk, and governance** — approve the program, not the pull requests

**Abbreviations:** Application Security (**AppSec**), Governance, Risk, and Compliance (**GRC**), Pull Request (**PR**), Personally Identifiable Information (**PII**), Pull Request (**PR**), Continuous Integration (**CI**), Key Performance Indicator (**KPI**), Service Level Agreement (**SLA**), Full-Time Equivalent (**FTE**), False Positive (**FP**), Security Operations Center (**SOC**), Software Bill of Materials (**SBOM**). Full list: [`../GLOSSARY.md`](../GLOSSARY.md) §0.

Index: [`README.md`](README.md) · Depth: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) · Shared FAQ: [`README.md`](README.md) §6

---

## 0. In plain English (read this first)

You do not merge PRs and you should not live in finding queues. You decide whether this capability is
an **owned control** in your security program:

- Mandate it on the right services?  
- Fund Platform + AppSec maintainers?  
- Accept that READY is an engineering bar — not your automatic signature on every launch?  
- Keep pen tests and detection funded (this kit does not replace them)?  
- Forbid “certified secure by this tool” marketing?  

**Analogy:** approving city-wide smoke-detector standards and inspection capacity — not personally
checking every apartment’s battery.

Adopting the kit **reduces unknown risk** and improves evidence. It does **not** reduce residual risk
to zero. Document what remains.

In a startup where the CEO/CTO is also “CISO,” still name duties: who validates Critical, who can accept
risk, who is forbidden from disabling hooks.

Agency/client delivery: treat the client environment as production trust; do not ship silent Highs.

---

## 1. One-page leadership language

**Capability:** An offline, read-only, multi-specialist review kit for **Angular**
repositories. 44 specialist reviewers cover classic application security, privacy engineering signals, governance evidence, and code quality.

**Business outcome:** Faster, consistent first-pass assurance where human AppSec cannot scale; earlier
detection of credential leakage and cross-tenant data exposure; auditable artifacts
for GRC — without requiring a new security vendor or live attacks against production.

**Controls on the tool itself:** fail-closed secret guardrails, integrity verification, human approval before
any code change, no internet during audit, findings treated as leads with human validation on Critical/High.

**Residual risk you still own:** Static analysis cannot prove absence of vulnerabilities; pen tests and
runtime detections remain mandatory; compliance certifications remain GRC/Legal processes; scope excludes
stacks the kit is not tuned for.

**Ask of leadership:** Endorse a mandate for in-scope services (PR diff + release audit), fund Platform +
AppSec maintainers, accept that READY means an engineering bar — not an automatic executive signature on
every launch.

```mermaid
flowchart TB
  Program[Kit program] --> Reduce[Reduces unknown risk in-scope]
  Program --> Evidence[Produces GRC evidence]
  Program --> Residual[Leaves residual risk]
  Residual --> You[You own residual narrative]
  Reduce --> KPIs[Coverage / Critical / High age]
  Evidence --> Audit[Audit readiness]
```

### Elevator version (30 seconds)
“We install a disciplined, offline multi-specialist reviewer on our Angular apps. Teams fix
Critical/High to a published bar; AppSec validates Criticals; GRC gets evidence — not certification.
It multiplies AppSec; it does not replace pen tests or legal attestation.”

---

## 2. What it reduces vs what it does not replace

| Reduces (when adopted well) | Does not replace | Layman |
|---|---|---|
| Unknown secrets in code/history/logs | Vault/KMS architecture & rotation ops | Finds keys under doormats; doesn’t build the safe |
| Repeatable AppSec blind spots on PRs | Human design review for novel systems | First pass ≠ architecture judgment |
| Classes scanners miss | Authorized penetration testing | Plans ≠ attacking prod |
| Inventory ignorance (dependencies/vendors) | Contractual vendor risk management | SBOM ≠ contract |
| Undocumented accepted risk | Enterprise risk-register discipline | Tickets with expiry ≠ risk forum |
| Inconsistent security/quality storytelling | Production detection & response (SOC) | Review ≠ SOC monitoring |

The SOC does **not** run this kit — eng/AppSec/Platform do. SOC consumes detections.

Keep pen tests. This kit does not replace runtime assurance.

---

## 3. Governance model

```text
CISO / CTO / Security leadership
 ├── AppSec Accountable — method, Critical truth, kit quality gates
 ├── Eng Director/VP Accountable — coverage mandate, READY org bar, capacity
 ├── Platform Responsible — fleet install, CI, integrity
├── Privacy/Legal Accountable — regulatory conclusions
├── GRC Accountable — attestations & audit response
 └── Service EMs Accountable — fixing & local risk acceptance under policy
```

**Non-negotiables**

1. No disabling of kit guardrails.  
2. Critical findings → AppSec + rotate secrets if applicable.  
3. Written exceptions with expiry.  
4. Kit upgrades gated on `/kit-eval`.  
5. No marketing claim of “certified secure” from kit reports alone.

The reviewer itself depends on the Claude Code subscription your org already uses;
offline audit mode limits new egress; analysis quality remains a dependency to manage.

---

## 4. Executive KPIs (quarterly)

Prefer coverage + Critical/High trends + exception ageing over one magic “security score.”

| KPI | Healthy | Board-friendly sentence |
|---|---|---|
| In-scope coverage | High % audited within policy window | “Most in-scope services inspected recently” |
| Open Critical (org) | 0 sustained | “No open Critical fires” |
| High age p90 | Within published SLA | “Serious issues don’t rot” |
| Exception hygiene | Very low % past expiry | “Temporary waivers stay temporary” |
| Kit-eval | Above AppSec thresholds each release | “The reviewer itself is tested” |
| Material incidents in covered classes | Down over time | “Fewer of the bugs this program targets” |
| Audit evidence lead time | Days, not weeks | “We don’t scramble for auditors” |

Update cadence: quarterly KPIs; immediate notice on org-wide Critical or INTEGRITY incidents affecting many repos.

### Why refuse a single 0–100 score
A composite can hide “Critical = 2” behind “we closed 5,000 Infos.” Give a small KPI set instead.

---

## 5. Investment framing

| Cost | Benefit | Comparison |
|---|---|---|
| Existing Claude spend (incremental tokens) | AppSec leverage across many PRs | vs hiring linear AppSec headcount for first-pass |
| Partial/full FTE Platform + AppSec maintainers | Avoid N broken forks | vs every team inventing a snowflake |
| Eng triage time (esp. first quarter) | Fewer high-severity incidents from known classes | vs one cross-tenant data incident |
| No new scanner vendor required | Optional open-source scanners only | vs another SaaS contract |

Compare to the cost of one cross-tenant data incident or a leaked cloud key.

---

## 6. Decisions only leadership should make

| Decision | Guidance | Layman |
|---|---|---|
| Org-wide mandate vs voluntary | Mandate for in-scope; expand by risk | Seatbelts on these cars first |
| Blocking CI on Critical | Yes after FP rate acceptable | Soft alarm → hard stop |
| Launch with open High | Rare; leadership + Eng + written expiry | Adults sign the waiver |
| Public claims | GRC/Legal only | No freelance “certified” |
| Funding a pen test to execute kit plans | Separate program — recommended for high-risk apps | Recipes need a kitchen with rules |
| Expanding beyond Angular | New program proposal | Don’t fake coverage |

---

## 7. Crisis use

| Event | Kit’s role | Not its role |
|---|---|---|
| Suspected secret leak | Secrets scan + history discipline; **rotate first** | Containment tooling / key vault ops |
| Tenant data bleed | data-layer and privacy sections; AppSec validate | Live traffic blocking |
| Regulator asks for a data inventory | Privacy map from the audit | Legal classification |
| “Did process fail?” | Trail + whether review was skipped on the change | Blame theater without facts |

The kit is for **assurance and process forensics**, not incident containment tooling.

---

## 8. Worked examples (stories)

### Example A — Board update
You report: in-scope coverage 88%; Critical open 0 for 12 weeks; High p90 age 14 days; two exceptions
active with dates; kit-eval pass on last upgrade; one tenant-filter class closed via Platform. Residual
risk: static analysis limits; pen test schedule unchanged.

### Example B — Marketing draft
Marketing writes “certified secure with Claude audits.”

You block. Replace with: “We perform automated multi-specialist security reviews on in-scope
services, with human validation of high-severity issues.”

### Example C — Launch waiver
Product wants to launch with an open High. You require Eng VP + AppSec + written expiry + customer-impact
note. If denied, launch slips — that is the control working.

### Example D — INTEGRITY wave
Twenty repos alert after a bad script edited hooks. Platform rolls back; AppSec investigates; you get a
same-day incident note — process integrity is part of security posture.

### Example E — “Single score” request
Finance wants one number 0–100. You provide a small KPI set instead (coverage, Critical, High age,
exceptions). A single composite hides whether Critical is non-zero.

### Example F — “We can cut pen tests now”
A VP suggests canceling pen tests because the kit exists.

You refuse. Static review ≠ runtime assurance. Keep both; tell Finance why.

### Example G — Founder dual-hat startup
You are CTO and de-facto CISO. You still write on a wiki: who validates Critical (you or a contractor),
who can accept High risk (you + eng lead), hooks never disabled. Dual-hat without written duties becomes
tribal chaos at the first launch crunch.

---

## 9. Safe vs unsafe external language

| Safe | Unsafe |
|---|---|
| “We perform automated multi-specialist security reviews on in-scope services, with human validation of high-severity issues.” | “Our product is certified secure by this tool.” |
| “We map where personal data flows in code for privacy engineering.” | “We are GDPR compliant because of this kit.” |
| “Red-team *plans* are produced for authorized testing.” | “We continuously pen test with this kit.” |
| “Findings are tracked to SLA with human validation on Critical.” | “Zero residual risk.” |

---

## 10. One-year success picture

In-scope mandate is normal. Critical stays at zero. Audit packs are routine. No one confuses kit green
with certification. Residual risk is explicit. Pen test and detection programs remain funded. Board
updates use the KPI set without a scramble.

For more depth: [`../OVERVIEW_FOR_MANAGEMENT.md`](../OVERVIEW_FOR_MANAGEMENT.md) §1 and §§8–13.  
Shared Q&A for every role: [`README.md`](README.md) §6 FAQ.

---

## 11. Leadership decision checklist

- [ ] Endorse in-scope mandate  
- [ ] Fund Platform distribution + AppSec kit governance  
- [ ] Approve org READY / exception policy  
- [ ] Require human validation on Critical  
- [ ] Forbid public certification claims from kit alone  
- [ ] Keep pen test + detection programs funded  
- [ ] Review quarterly KPIs in risk/leadership forum  
- [ ] Confirm residual-risk narrative is written  

When checked, the program is an **owned control**, not a side project.

---

## 12. Mistakes to avoid

| Mistake | Better approach |
|---|---|
| Treating adoption as residual risk = 0 | Document residual risk |
| Letting SOC “own” the kit | Eng/AppSec/Platform operate |
| Approving certification marketing | GRC/Legal language only |
| One magic score | KPI set |
| Defunding pen tests after kit rollout | Keep runtime assurance |
| Reading every Medium yourself | Read rollups; trust the operating model |

---

## 13. What to read once, then delegate

| Read once | Then delegate |
|---|---|
| This brief + Overview §1 | Day-to-day triage |
| FAQ §6 (shared mental model) | Command mechanics |
| Quarterly KPI pack | Individual ticket debates |
| Exception ageing summary | Writing each exception |
| Kit-eval pass/fail on upgrades | Agent method details |

You are succeeding when the board can explain the program in one minute, marketing cannot freelance
certification claims, and Critical stays at zero without you living in GitHub.
