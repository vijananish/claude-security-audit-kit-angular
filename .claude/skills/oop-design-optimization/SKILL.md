---
name: oop-design-optimization
description: "Object-oriented design review for Angular / TypeScript: SOLID, composition over inheritance, cohesion, feature envy, primitive obsession, leaky encapsulation, and TypeScript specifics (classes vs plain modules, discriminated unions, interfaces). Read-only. Preloaded by oop-design-reviewer."
---

# Object-oriented design optimization (Angular / TypeScript)

Follow `CLAUDE.md` §3. Not a security review, not module structure (`code-structure-optimization`), not
correctness (`angular-engineering-quality`).

## The discipline
An OOP finding must name the **concrete cost**. Rate with `Payoff 1-10`, `Effort S/M/L`.

## OOP / design checks
| Principle / smell | What to look for | Better |
|---|---|---|
| SRP - god class/module | one service/module owns auth, billing and email | split by responsibility |
| OCP | adding a case edits a long `if (kind === ...)` ladder | discriminated union + exhaustive `switch` |
| LSP | a subtype that throws or returns a narrower unexpected shape | redesign; prefer composition |
| ISP - fat interface | callers forced to depend on methods they do not use | split interfaces |
| DIP | high-level logic importing concrete DB/HTTP clients | inject via function args or a small interface |
| Composition over inheritance | class hierarchies used only to share code | modules and functions; has-a |
| Cohesion / coupling | a class whose methods share no state | regroup by the data they use |
| Feature envy | a method that mostly reads another object's fields | move the behaviour |
| Primitive obsession | bare strings for roles, ids, money | branded types, unions, `as const` |
| Law of Demeter | `a.b.c.d()` train wrecks | intention-revealing methods |
| Leaky encapsulation | exported mutable objects callers mutate | return copies / readonly |
| Data vs behaviour | DTOs with methods that belong in the DAL | keep transport types dumb; put rules in the DAL |
| Server/client split | a class used on both sides that imports `server-only` secrets | split modules |

Angular specifics: prefer standalone components, `inject()`, and provided services over NgModule inheritance; keep components thin; put HTTP and state in services; avoid `providedIn: 'root'` services that hold request-specific SSR state.

## Finding format
```
### OPT-OOP-<NNN>: <short title>
- **Payoff:** 1-10   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/billing/billing.service.ts:LINE (+ related)
- **Category:** OOP
- **Evidence:** minimal excerpt
- **Why it matters:** the concrete maintenance or correctness cost
- **Suggested change:** the better design
- **How to measure:** the maintainability signal
- **Risk of change:** behaviour risk, tests needed first
```

## Output contract
1. Classes/modules considered.
2. TL;DR.
3. Findings `OPT-OOP-NNN`.
4. Quick wins.
5. Looks good.
6. Cross-references.

## Angular design smells
- **God service** (`providedIn: 'root'`) mixing HTTP, state, formatting and navigation; split into a data
  access service, a store (SignalStore / NgRx feature) and presentational helpers.
- **Smart/presentational confusion:** components that inject `HttpClient` directly and also render
  complex UI; prefer container + presentational components with `input()` / `output()`.
- **Inheritance of components** (`BaseComponent` with lifecycle hooks and subscriptions) instead of
  composition (`inject()`-based helper functions, host directives, `DestroyRef`).
- **Service locator:** `Injector.get()` sprinkled in methods instead of `inject()` at construction.
- **Primitive obsession:** `string` IDs for users, tenants and orders passed around interchangeably;
  use branded types (`type UserId = string & { __brand: 'UserId' }`).
- **Boolean inputs soup** (`[isAdmin] [isCompact] [isReadonly]`) instead of a discriminated-union `mode`.
- **Leaky state:** public `WritableSignal` / `BehaviorSubject` on services lets any component write;
  expose `asReadonly()` / `asObservable()` and named update methods.
- **Module-era leftovers:** `SharedModule` exporting everything, `forRoot()` misuse creating duplicate
  singletons; prefer standalone and `provide*` functions.
- **Global mutable state in SSR:** module-level variables or root services caching per-user data are
  a design smell *and* a cross-request leak (hand to `angular-ssr-hydration-audit`).

## Self-check before returning
Every finding names a concrete cost; no nitpicking of small stable modules.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
