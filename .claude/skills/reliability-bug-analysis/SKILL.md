---
name: reliability-bug-analysis
description: "SonarQube-style reliability (bug) analysis for Angular: null/undefined access, unhandled Observable errors, non-null assertions on ViewChild/inputs, change-detection bugs, and swallowed interceptor errors. Findings CQ-BUG. Read-only, static, never runs the code. Preloaded by reliability-bug-analyzer; use via /quality-gate or /run-agents bugs."
---

# Reliability (bug) analysis - the "Bugs" rating (Angular)

SonarQube's **Reliability** dimension: code that is likely to misbehave or crash at runtime, independent of
security. Findings use `CQ-BUG-<NNN>`. Read-only, static, never run the code. `CQ-` findings are **not**
added to `findings.json`/SARIF.

Scope boundary: this is the **static bug-pattern** pass. Deeper correctness (fail-loud design, determinism,
test gaps) belongs to `angular-engineering-quality`. Vulnerabilities belong to the security agents. Code smells
belong to `maintainability-smell-analysis`.

## Checks (Grep, then read in context)
| Bug | What to look for | Severity guide |
|---|---|---|
| Null/undefined access | `user!.email`, optional `params` used without a guard, `route.snapshot.paramMap.get` treated as always present | Major on a request path |
| Unhandled subscribe | `subscribe()` with no error path; `catchError(() => EMPTY)` hiding failures | Major |
| Unreachable code | statements after `return`/`throw`; `if (false)` | Minor-Major |
| Always true/false | tautologies, constant conditions | Minor-Major |
| Resource leak | DB clients created per request without close on self-hosted Node; timers never cleared | Major |
| Swallowed error | empty `catch`, `catch { return null }` that hides failure to the user | Major |
| Non-null assertion | `viewChild(...)!`, `paramMap.get('id')!` | Major |
| `==` vs `===` | accidental coercion on ids or flags | Minor |
| Shadowed / unused that hides a bug | assigned then overwritten; `=` where `===` was meant | Minor-Major |
| Shared mutable module state | request data stored on a module-level object in a server module | Major |

Rate **Blocker / Critical / Major / Minor**. Reachability unknown -> `Needs verification`.

## Finding format
```
### CQ-BUG-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/orders/orders.service.ts:LINE (+ related)
- **Category:** reliability-bug
- **Evidence:** minimal excerpt
- **Failure mode:** the concrete input/state that makes it fail, and what happens
- **Fix:** the corrected code
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed / areas not reviewed.
2. **Bugs** `CQ-BUG-NNN`, ordered by severity.
3. **Reliability rating input**: the highest bug severity found.
4. **Clean checks**.
5. **Cross-references** - design correctness/tests -> `angular-engineering-quality`; vulnerabilities -> security agents.

## Self-check before returning
Every bug names the failing input/state and a fix; no style-only nits; `CQ-BUG` IDs never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
