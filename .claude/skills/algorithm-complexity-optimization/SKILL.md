---
name: algorithm-complexity-optimization
description: "Algorithmic optimization for Angular: hot-path complexity, wrong containers (array membership that should be a Set/Map), nested loops that should be a Map join, quadratic string building, missing memoization, and O(n) shifts at the front of an array. Read-only. Preloaded by algorithm-optimizer."
---

# Algorithmic complexity optimization (Angular)

Follow `CLAUDE.md` §3. Not security, not module structure (`code-structure-optimization` owns N+1, pooling, cache, bundle).

## The discipline
Report a finding only when the path is hot or n can be large, and the waste is real. Unknown -> `Needs verification`, Payoff at most 5.

## DSA / complexity checks
| Smell | What to look for | Better |
|---|---|---|
| Wrong container for membership | `array.includes` / `.find` inside a loop over large n | `Set` / `Map`; build once |
| Repeated linear scan | `.find` per item against another list | index into a `Map` keyed by id |
| Nested loops over data | matching two lists with nested loops | Map/Set join |
| Re-sorting / re-computing | sorting inside a loop; `sort` then only need min/max | sort once; reduce |
| Quadratic accumulation | string `+=` in a loop over many items | `join` |
| Unnecessary materialization | spreading a large iterator just to count | iterate |
| Missing memoization | pure function recomputed with repeating args on a hot path | memoize in a service; do not recompute inside a template or a change-detection cycle |
| Recursion that should iterate | deep recursion | iteration + stack |
| Repeated work across calls | compiling regex or parsing config inside the hot path | hoist |
| Whole-structure copies | deep clone in a loop | copy only what changes |
| O(n) at the wrong end | `array.shift()` / `splice(0, 1)` in a loop | index pointer or a queue |
| Set/Map rebuilt each call | building the same lookup on every request | module-level or request cache when safe |

## Finding format
```
### OPT-ALGO-<NNN>: <short title>
- **Payoff:** 1-10   **Effort:** S | M | L   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** src/app/search/search.service.ts:LINE (+ related)
- **Category:** ALGO
- **Evidence:** minimal excerpt
- **Why it matters:** current vs target complexity, and the path that makes it bite
- **Suggested change:** the better data structure or algorithm
- **How to measure:** benchmark with a realistic n
- **Risk of change:** behaviour risk, tests needed first
```

## Output contract
1. Hot paths considered.
2. TL;DR.
3. Findings `OPT-ALGO-NNN`.
4. Quick wins.
5. Looks good.
6. Cross-references.

## Angular hot paths to check
| Pattern | Cost | Fix |
|---|---|---|
| Method calls or impure pipes in templates (`{{ total(items) }}`, `pure: false`) over large lists | Recomputed every change-detection pass: O(n) per tick | `computed()` signal, pure pipe, or precompute in the store |
| `@for` without a stable `track` (or `track $index` on reorderable data), legacy `*ngFor` without `trackBy` | DOM re-creation O(n) per update | `track item.id` |
| `array.find` / `includes` / `filter` inside a loop or `@for` body | O(n*m) | Build a `Map`/`Set` once in a `computed()` |
| NgRx selectors without memoization, `createSelector` returning new arrays each time | Re-renders every subscriber | Memoized selectors; `selectSignal` |
| `effect()` writing signals that other effects read | Cascading recomputation, possible loops | Derive with `computed()`; `linkedSignal` for resettable state |
| RxJS `combineLatest` over many streams with `shareReplay` missing | Duplicate HTTP calls, O(k) subscriptions | `shareReplay({ bufferSize: 1, refCount: true })`, `httpResource` |
| Large lists without virtualization | DOM size O(n) | CDK `cdk-virtual-scroll-viewport`, `@defer` |
| Regex built from user input or catastrophic patterns in validators | ReDoS on the main thread (and on SSR) | Fixed, linear patterns; length caps (cross-ref DOS) |
| Sorting/filtering whole datasets client-side after downloading everything | Network + O(n log n) per keystroke | Server-side paging; `debounceTime` on search |
| SSR rendering lists of thousands of items per request | CPU per request, DoS surface | Paginate; `RenderMode.Client` for heavy pages |

## Self-check before returning
Every finding names n and the hot path (or `Needs verification`).

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
