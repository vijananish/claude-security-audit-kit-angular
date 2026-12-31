# Code Structure - Locating and Mapping Guide (Angular)

Goal: find where the code is, understand how it is organised, and spot structural problems
before looking for performance wins. All searches use the Grep tool with a glob such as
`**/*.{ts,html,json}` or the Glob tool. Pipe any Bash search output through
`python3 security/scripts/redact.py`.

## Contents
1. Locate the code - 2. Reference architecture for an Angular app - 3. Smells and thresholds -
4. Proving code is dead - 5. What to produce

---

## 1. Locate the code
**Skip (never review as first-party code):** `.git`, `node_modules`, `dist`, `.angular`,
`coverage`, `security-reports`, vendored directories, generated code (note that it exists, do not
review it).

**Glob starting points:** `src/app/**/*.{ts,html}` - `src/environments/**` - `src/main.ts` -
`src/server.ts` - `angular.json` - `tsconfig*.json` - `package.json` - `**/Dockerfile*` -
`.github/workflows/*.yml` - `.claude/**`. For NgModules projects also `*.module.ts`.

**Source roots:** `src/app/` (standalone components or NgModules), `src/environments/`, SSR
`server.ts` / `main.server.ts`. Libraries live under `projects/` in a workspace.

**Size per file:** Grep with `pattern: "^"`, `output_mode: "count"`. List the ten largest and the total.

**Entry points (where code is actually used):**

| Kind | Look for |
|---|---|
| Bootstrap | `bootstrapApplication`, `platformBrowserDynamic().bootstrapModule` |
| Routes | `provideRouter`, `Routes`, `loadComponent`, `loadChildren`, `canActivate` |
| Components / services | `@Component`, `@Injectable`, `providedIn: 'root'` |
| HTTP | `HttpClient`, interceptors (`HttpInterceptorFn`, `HTTP_INTERCEPTORS`) |
| SSR | `server.ts`, `@angular/ssr`, `AngularNodeAppEngine`, `CommonEngine` |
| AngularJS legacy | `angular.module`, `ng-app`, `$routeProvider` |
| Process start | Dockerfile `CMD`, `node dist/.../server.mjs` |

If `security-reports/00-recon.md` exists, reuse its entry-point table instead of recomputing it.

---

## 2. Reference architecture for an Angular app
Use this as the yardstick, not as a rule.

```
UI             standalone components / templates           (thin: bind, emit, call facades)
   |
feature        routes, guards, resolvers                   (UX gates; not authorization)
   |
data           services + HttpClient                       (API calls, mapping to DTOs)
   |
server         server.ts / BFF / backend API               (authn/authz, secrets, DB)
```

- Guards are UX only; the API enforces authorization.
- Secrets never live in `environment*.ts`.
- Feature folders (or NgModules) own their components; shared code sits in `shared/` or `core/`.
- Dependencies point downwards only.

---

## 3. Smells and thresholds
| Smell | Signal | How to confirm | Typical fix |
|---|---|---|---|
| God component | More than ~400 lines, or template + HTTP + business rules in one class | Read it | Split presentational vs container; move HTTP to a service |
| Long function | More than ~60 lines or nesting deeper than 4 | Read it | Extract |
| Default change detection on large trees | Missing `OnPush` / signals on hot lists | Read `@Component` | `ChangeDetectionStrategy.OnPush` or signals |
| Subscription leaks | `subscribe` without `takeUntilDestroyed` / `async` pipe | Grep `subscribe\(` | `async` pipe, `toSignal`, or destroy ref |
| Dumping-ground module | `shared.module.ts` or `utils.ts` over ~300 lines | Read headings | Split by feature |
| Config sprawl | `environment` fields read everywhere plus raw `fetch` URLs | Grep | One API base + typed config |
| Dead code | Defined but never referenced | Section 4 | Delete |
| Untested critical path | Guards, interceptors, checkout with no spec | Glob `**/*.spec.ts` | Add tests |

---

## 4. Proving code is dead
Never report dead code from a single-name search. Check all of these:
1. Search the name across the **whole repository**, including templates, `angular.json` and docs.
2. Dynamic use: `loadComponent` / `loadChildren` string paths, `entryComponents` (legacy), route
   `component:` / `loadChildren`, `providedIn`, barrel `index.ts` re-exports.
3. Public API: is it exported from a library `public-api.ts`?
4. Referenced only from tests: call it "test-only code", not dead.

Classify: **Confirmed**, **Likely**, **Needs verification**.

---

## 5. What to produce
| Path | Role | Lines | Notes |
|---|---|---|---|
| `src/app/admin/admin.component.ts` | admin UI + HTTP + guards | 82 | god component candidate |

Followed by language and file counts, the ten largest files, the entry points, the test layout,
and anything skipped with the reason.
