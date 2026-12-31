---
name: dependency-hygiene-analysis
description: "FOSSA/knip/depcheck/Renovate-style dependency hygiene and license analysis for Angular workspaces (npm/pnpm/yarn, Nx or Angular CLI multi-project). Matches imports to package.json to find declared-but-unused and imported-but-undeclared deps, dependencies vs devDependencies mistakes, Angular package version skew (@angular/* majors/minors out of lockstep, CLI/build vs core, TypeScript/zone.js/RxJS ranges outside the Angular support matrix), peer-dependency conflicts and `--legacy-peer-deps`/`overrides` hacks, missing or multiple lockfiles, git/file/link deps, EOL Angular majors and AngularJS, and an offline license inventory with compatibility notes (copyleft, AGPL, unknown, license comments in the shipped bundle). Read-only, no network, never installs packages; not legal advice. Preloaded by dependency-hygiene-reviewer; use via /quality-gate, /review-panel or /run-agents deps. Distinct from supply-chain-config-audit (CVEs, malware)."
---

# Dependency hygiene & license analysis — the "Dependencies" view

The FOSSA / knip / Renovate perspective: do the declared dependencies match what the code imports, are they
specified, grouped and locked sanely, does the Angular toolchain move in lockstep, and do their licenses fit
how the product ships (an Angular app **ships its dependencies to every browser**)? Findings use
`CQ-DEP-<NNN>`. Read-only, static, **no network** (no registry, license or advisory lookups), never
`npm install`/`ng update`/`npx`, never import a package. `CQ-` findings are **not** added to
`findings.json`/SARIF. License notes are **decision support, not a legal conclusion** — recommend counsel
review for Blocker items.

Scope boundary: CVEs, malicious versions (Shai-Hulud-style), typosquats, dependency confusion, install
scripts and CI supply chain belong to `supply-chain-config-audit` (security) — cross-reference, don't
re-report. Bundle cost and eager imports as a *performance* issue belong to `code-structure-optimization`
(`OPT-DEP`). AngularJS as a security risk belongs to `angularjs-legacy-auditor`; here you only note it as a
hygiene/EOL item.

## Sources of fact (offline only)
- **Manifests**: root `package.json` (`dependencies`, `devDependencies`, `peerDependencies`,
  `optionalDependencies`, `overrides`/`resolutions`/`pnpm.overrides`, `engines`, `packageManager`),
  `projects/*/package.json` (libraries; `ng-package.json` `allowedNonPeerDependencies`), Nx
  `project.json`, workspace files (`pnpm-workspace.yaml`, `workspaces`).
- **Lockfiles**: `package-lock.json`, `npm-shrinkwrap.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock(b)`.
- **Imports**: Grep `from ['"][^./]` and `import\(['"][^./]` and `require\(` in `*.ts`/`*.mjs`/`*.js`;
  also `angular.json` (`builder` packages, `styles`/`scripts` arrays, `assets` from `node_modules`),
  `*.scss` `@use`/`@import` of packages (`@angular/material`), `tsconfig` `paths`/`types`, ESLint/Vitest/
  Karma/Playwright configs, `server.ts`. Map deep imports to the package (`@angular/common/http` →
  `@angular/common`, `rxjs/operators` → `rxjs`, `@ngrx/store` → `@ngrx/store`).
- **String-loaded packages are not unused**: builders (`@angular/build`, `@angular-devkit/build-angular`,
  `@angular-builders/*`), schematics, ESLint plugins, `@angular/localize` (polyfill/`$localize`),
  `zone.js` (listed in `polyfills`), `@types/*`, Karma launchers — mark `Needs verification` rather than guess.
- **Licenses**: lockfile metadata (`package-lock.json` has `license` for many entries), vendored
  `LICENSE`/`NOTICE`, `security-reports/raw/sbom.cdx.json` if present, `node_modules/<pkg>/package.json`
  only if `node_modules` is already present (never install), `3rdpartylicenses.txt` produced by `ng build`
  (`extractLicenses`) if present in `dist/`. If no offline source states it: **"Unknown — verify"**.
- Never read `.npmrc`/`.yarnrc.yml` that hold auth tokens; mask credentials embedded in registry URLs or
  `git+https://user:token@` URLs.

## Checks (find the declaration or import, then read in context to confirm)
| Issue | What to look for | Severity guide |
|---|---|---|
| Undeclared runtime dependency | imported by app code but declared in no manifest (works only via hoisting/transitive install; breaks under pnpm strict) | Critical (Major if only in scripts/tests) |
| Declared but unused | dependency with no import, builder, style, polyfill, config or string-load anywhere | Major runtime / Minor dev |
| dependencies vs devDependencies | `@angular/cli`, `@angular/build`, `typescript`, test runners, `eslint` in `dependencies` of an app (bloats server images for SSR); runtime packages (`@angular/ssr`, `express`) only in `devDependencies` when SSR runs from `node_modules` | Major |
| Angular version skew | `@angular/*` packages on different majors/minors (`@angular/core` 21.2 with `@angular/router` 20.x), `@angular/cli`/`@angular/build` major ≠ `@angular/core`, Material/CDK major ≠ core | Critical (runtime/compile breakage, missed security fixes) |
| Support-matrix violation | TypeScript, Node (`engines`), RxJS, zone.js versions outside the matrix for the Angular major (e.g. Angular 22 requires TypeScript 6 and dropped Node 20) | Major |
| EOL Angular major | `@angular/core` ≤ 20 (unsupported as of Dec 2026 - v22 active, v21 LTS) or AngularJS (`angular` 1.x) present | Critical (cross-ref supply-chain-config-auditor / angularjs-legacy-auditor for CVEs) |
| Peer-dependency conflicts | `.npmrc` `legacy-peer-deps=true`, `--force` in scripts/CI, `overrides` forcing a third-party Angular library onto an unsupported Angular major, `ng update` blocked notes | Major |
| Unbounded / loose specifiers | `*`, `latest`, `>=` without upper bound, `x` ranges on runtime deps of an app | Major app / Minor library (libraries should use peer ranges) |
| Lockfile problems | no lockfile for an application; more than one lockfile (`package-lock.json` + `yarn.lock`); lockfile out of sync with `package.json` versions; `packageManager` missing | Major |
| Library packaging | `projects/<lib>/package.json` declaring Angular as `dependencies` instead of `peerDependencies`; missing `sideEffects: false`; `allowedNonPeerDependencies` hiding runtime deps | Major |
| Duplicate-purpose libraries | `moment` + `date-fns` + `dayjs`; `lodash` + `lodash-es` + `underscore`; two UI kits (Material + PrimeNG + Bootstrap); two state libraries (NgRx + Akita + NGXS); `jquery` in an Angular app | Minor–Major |
| Heavy dep for trivial use | full `lodash`/`moment`/`rxjs-compat` for one helper the platform covers | Minor (perf angle → `OPT-DEP`) |
| Deprecated packages | `@angular/http`, `@angular/flex-layout`, `protractor`, `tslint`/`codelyzer`, `@nguniversal/*` (replaced by `@angular/ssr`), `rxjs-compat`, `karma` (deprecated) | Major for runtime, Minor for dev tooling |
| Strong copyleft in proprietary product | GPL/AGPL code in the browser bundle or SSR server of a proprietary product (the bundle is *distributed* to every user) | Blocker |
| No license at all, shipped | runtime dependency or vendored script (`src/assets/vendor/*.js`, `angular.json` `scripts`) with no license anywhere offline | Blocker if confirmed shipped / else Needs verification |
| License notices stripped | `extractLicenses: false` in production config and no other notice mechanism for bundled MIT/BSD/Apache code | Minor–Major |
| Vendored code without LICENSE/NOTICE | `src/assets/vendor/`, `third_party/`, copied directives with an upstream header but no license file | Major |
| Project license missing or contradicting | no `LICENSE` file, or it disagrees with `license` in `package.json` | Minor–Major |
| Abandoned / pinned-forever signals | exact pins majors behind siblings, "do not upgrade" comments, `git+`/`github:` deps to forks, `file:`/`link:` deps in runtime groups, unmaintained `ngx-*` wrappers blocking Angular upgrades | Minor–Major |
Rate each **Blocker / Critical / Major / Minor**: Blocker = strong copyleft or unlicensed code shipped in a
proprietary product; Critical = undeclared runtime dependency, Angular version skew, or an EOL Angular major;
Major = unused runtime deps, lockfile problems, peer hacks; Minor = hygiene. Distribution model unknown →
state the assumption and mark license findings `Needs verification`.

## Finding format (CLAUDE.md §6, with a quality severity)
```
### CQ-DEP-<NNN>: <short title>
- **Severity:** Blocker | Critical | Major | Minor   **Confidence:** Confirmed | Likely | Needs verification
- **Location:** package.json:LINE / package-lock.json:LINE / src/app/path/file.ts:LINE (import site) (+ related)
- **Category:** dependency-hygiene | version-skew | license
- **Evidence:** minimal excerpt (registry/git URL credentials masked)
- **Risk:** what breaks, bloats, drifts or exposes the product to license obligations, and when
- **Fix:** the corrected manifest entry / move to devDependencies / `ng update @angular/core@<n> @angular/cli@<n>` plan (one major at a time) / lockfile / replacement / license action
- **Remediation effort:** ~minutes (for the debt roll-up)
```

## Output contract
1. Files reviewed (manifests, lockfiles, license sources) / areas not reviewed; application vs library, package manager, and the distribution model assumed.
2. **Angular toolchain table**: package | declared | locked | expected for the Angular major | OK / skew.
3. **Dependency map**: package | manifest:line | group (dependencies/dev/peer/optional) | import or config site(s) | used? (Y / N / Needs verification).
4. **License inventory** table: dependency | version | license | source of that fact (lockfile / SBOM /
   vendored LICENSE / 3rdpartylicenses.txt / "Unknown — verify") | compatibility note.
5. **Findings** `CQ-DEP-NNN`, ordered by severity.
6. **Rating input**: the highest `CQ-DEP` severity found and the total remediation minutes (the
   metrics/gate agent adds them to the debt and the gate condition "no Blocker `CQ-DEP`").
7. **Clean checks** — hygiene-sound areas worth noting (e.g. single lockfile, lockstep Angular versions).
8. **Cross-references** — CVEs/malware/install scripts/CI → `supply-chain-config-auditor`; bundle cost →
   `code-structure-optimizer` (`OPT-DEP`); AngularJS → `angularjs-legacy-auditor`; Blocker license items →
   legal/counsel review.

## Self-check before returning
Every finding has a manifest or import `file:line`, the risk and a fix; string-loaded packages (builders,
polyfills, schematics, types) were checked before calling anything unused; every license traces to an in-repo
source or says "Unknown — verify"; no network was used and no package was installed; no CVE findings (those
are security); no secret or registry credential appears unmasked; no legal conclusion is stated; `CQ-DEP` IDs
never enter `findings.json`/SARIF.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
