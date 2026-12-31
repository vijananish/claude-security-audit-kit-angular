---
name: angular-template-injection-audit
description: Template-injection audit method for Angular - JIT compilation of runtime strings (Compiler, JitCompilerFactory, @angular/compiler imported at runtime, Component decorators built in code), dynamic component creation from user-chosen types or lazy import paths (ViewContainerRef.createComponent, NgComponentOutlet, createComponent, loadComponent), server-side templates (Express/EJS/Handlebars/Pug, .NET Razor, Java Thymeleaf/JSP, PHP) that emit user data inside an Angular or AngularJS bootstrapped region, ngNonBindable, i18n and translation pipelines (Angular i18n XLIFF/XMB/JSON, ICU messages, $localize, ngx-translate, Transloco) and the 2026 i18n sanitization advisories, plus @angular/upgrade downgradeComponent double compilation. Findings SEC-CLIENT / SEC-SSR. Preloaded by angular-template-injection-auditor.
---

# Angular template-injection audit

Single question: **can attacker-controlled text be interpreted as an Angular (or AngularJS) template,
expression, component type, or translation markup?** Shared base: `angular-app-security`
(`../angular-app-security/references/angular-sinks.md` §Templates).

Why it matters: Angular AOT compiles templates at build time, so `{{ userInput }}` is data. The danger appears
when a *template string* is assembled at runtime (JIT), when the server renders user data into HTML that a
client-side framework then compiles (classic client-side template injection, CSTI), or when translations -
which the compiler treats as trusted template content - come from an untrusted pipeline. An Angular expression
can call component methods and reach the DOM, so template injection is equivalent to XSS (CWE-1336 / CWE-79).

## Inputs
Scope; recon (AOT/JIT, rendering modes, i18n setup, translation vendor/TMS, server templating, hybrid
AngularJS); `angular.json`; `package.json` and lockfile.

## Workflow
1. **JIT presence.** Grep for `Compiler`, `JitCompilerFactory`, `compileModuleAndAllComponentsAsync`,
   `import '@angular/compiler'` in application code, `platformBrowserDynamic` with `jit`, `"aot": false` in
   `angular.json`, `ɵcompileComponent`, `ɵɵdefineComponent`, and decorators applied in code:
   `Component({ template: someVariable })(class {})`. Trace `template` / `templateUrl` contents: any
   concatenation with API data, CMS, user profile, query param, localStorage or translation = **finding**.
   JIT in production also forces CSP `'unsafe-eval'` and the `angular#unsafe-jit` Trusted Types policy -
   hand to browser-security-headers-csp-auditor.
2. **Dynamic component types.** `ViewContainerRef.createComponent(type)`, `createComponent(type, {...})`,
   `NgComponentOutlet` (`*ngComponentOutlet="comp"`), `loadComponent: () => import(path)`, maps like
   `components[name]` where `name` comes from route data, query string, CMS layout JSON or a server-driven UI
   schema. Allowlist of known component types = Clean; arbitrary key lookup = check what the worst reachable
   component does (admin widgets, file uploaders). `inputs` passed via `setInput(name, value)` with
   user-controlled `name` can set unintended inputs. Check against GHSA-692r-grfm-v8x7 (dynamic component
   mounting protection bypass, May 2026) for the installed version.
3. **Server-rendered HTML + client compile (CSTI).** Find server templates (`*.ejs`, `*.hbs`, `*.pug`,
   `*.cshtml`, `*.jsp`, `*.html` served by a backend, `index.html` rewritten by `server.ts`) that interpolate user
   data inside an element Angular bootstraps or an AngularJS `ng-app`. Server-side HTML escaping does **not**
   escape `{{` - AngularJS compiles it (hand to angularjs-legacy-auditor); modern Angular does not compile
   pre-existing DOM content except via hydration of its own output, so for Angular 2+ check instead that the
   server does not inject user data into the `index.html` shell around `<app-root>` (inline scripts,
   `<base href>`, meta tags, preloaded JSON) without context-correct escaping.
4. **`ngNonBindable`.** Present on regions where CMS or user HTML is shown inside a template? (Defense in depth;
   absence matters mainly for AngularJS and JIT setups.)
5. **i18n and translations - treat translation files as code.** Inventory `src/locale/*.xlf|*.xlf2|*.json|*.arb`,
   `assets/i18n/*.json` (ngx-translate, Transloco), translation loaders fetching from a remote TMS/CDN at
   runtime (`TranslateHttpLoader` pointing at another origin), and the build step that imports vendor
   translations. Check: (a) installed version vs GHSA-prjf-86w9-mfqv / CVE-2026-27970 (unsanitized HTML in
   translated ICU messages, Feb 2026), GHSA-g93w-mfhg-p222 / CVE-2026-32635 (i18n attribute bindings bypassing
   sanitization for `href` and other sensitive attributes, Mar 2026), GHSA-jj27-h5hq-8x99 (event-handler
   attributes in i18n, Jul 2026) - fixed in the 2026 patch lines, so latest 21.2.x / 22.x required;
   (b) ngx-translate `[innerHTML]="'KEY' | translate"` or `translate` directive with HTML in values, and
   translation parameters (`{{ 'HELLO' | translate: {name: userName} }}`) - parameters are interpolated into
   the HTML string before sanitization, so user values in params + `[innerHTML]` = HTML injection;
   (c) Transloco `transloco` with `[innerHTML]` and custom transpilers; (d) who can write translations (TMS
   accounts, crowd-sourced translations, pull requests from vendors) and whether CI diffs them for markup.
6. **ngUpgrade hybrids.** `@angular/upgrade` with `downgradeComponent` / `UpgradeModule`: GHSA-ffj9-42qx-f38h
   (Nov 2026) and its incomplete-fix GHSA-xv7p-c2jx-4fj7 (Dec 2026) - AngularJS double compilation of content
   projected into downgraded components. Record versions and projected user content.
7. **Server-side template engines in the SSR/BFF layer.** `server.ts` or a Node BFF using `ejs.render(userString)`,
   `Handlebars.compile(userString)`, `pug.compile`, `lodash.template(userString)`, `new Function` on templates =
   server-side template injection (RCE class) - `SEC-SSR`, Critical when reachable.
8. **Email/PDF/export templates** built in the app (e.g. `@angular/platform-server` `renderApplication` used to
   render emails or PDFs with user-provided component templates).

## Checklist
- TPL-01 JIT compiler present in the production bundle / `aot: false`.
- TPL-02 Runtime-built template strings.
- TPL-03 Dynamic component type selection (allowlist vs arbitrary).
- TPL-04 `setInput` / input names from data.
- TPL-05 Server templates emitting user data into framework-bootstrapped regions or the index shell.
- TPL-06 `ngNonBindable` around CMS/user HTML regions (where relevant).
- TPL-07 Angular i18n advisories vs installed version.
- TPL-08 Translation values with HTML bound via `[innerHTML]`; user values in translation params.
- TPL-09 Translation supply chain (who writes, remote loaders, CI review).
- TPL-10 ngUpgrade double compilation.
- TPL-11 Server-side template engines compiling user strings.
- TPL-12 Template rendering for emails/PDF/exports.

## Severity
User-controlled template string compiled at runtime = **High** (Critical if admins render it). Server-side
template compile of user strings = **Critical** (code execution on the server). Untrusted translation pipeline
with HTML on a vulnerable version = High; on a patched version with `[innerHTML]` and user parameters = Medium.
Dynamic component allowlist present = Clean.

## Common false positives
- `@angular/compiler` present only as a devDependency or in tests/`main.server.ts` for AOT tooling.
- `createComponent` with a fixed set of imported classes.
- Translation files authored only in-repo, reviewed via PR, with no HTML.
- `{{ }}` in server templates where the page never bootstraps a client framework.

## Output contract
1. Files reviewed / not reviewed; AOT/JIT status with evidence; i18n stack and version.
2. Inventory: runtime templates, dynamic component sites, translation sources (count + search used).
3. Findings in CLAUDE.md §6 format, area `CLIENT` (browser) or `SSR` (server), Category
   `OWASP A05:2025 Injection — CWE-1336` (CWE-79 for the resulting XSS, CWE-94 for server-side compile).
4. Clean checks with `file:line`.
5. Hand-offs (AngularJS to angularjs-legacy-auditor, CSP/JIT to browser-security-headers-csp-auditor, version
   upgrades to supply-chain-config-auditor).

## Self-check before returning
No working template payload in the text (describe "an expression that calls a constructor", never write one);
each finding names who can write the injected text.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
