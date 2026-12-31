---
name: angularjs-legacy-audit
description: Legacy AngularJS 1.x audit method - detects any shipped AngularJS (angular.module, ng-app, angular.js / angular.min.js in vendor, assets or dist, npm or bower "angular" 1.x, CDN script tags, @angular/upgrade hybrids), states the end-of-life status (EOL 2021-12-31, final 1.8.3, upstream does not patch new CVEs; HeroDevs NES / XLTS.dev are commercial options), lists known post-EOL CVEs, and reviews AngularJS sinks - $sce / $sceDelegateProvider allowlists and $sceProvider.enabled(false), ng-bind-html and $sanitize, $compile / $interpolate / $parse / $eval of user strings, client-side template injection from server-rendered {{ }} inside ng-app, ng-non-bindable, angular.element / jqLite .html(), $http defaults and XSRF, $location / $window redirects, linky ReDoS, and ngUpgrade downgradeComponent double compilation. Findings SEC-SUPPLY / SEC-CLIENT. Applies only when AngularJS is detected. Preloaded by angularjs-legacy-auditor.
---

# Legacy AngularJS (1.x) audit

Single question: **does any AngularJS code ship, and if so, which of its unpatched sinks are reachable by
attacker data?** Shared base: `angular-app-security` (`../angular-app-security/references/angular-sinks.md` §AngularJS).

The user-facing name "Angular.js" often means modern Angular; this skill covers the **legacy** framework
(`angular` npm package 1.x, `angular.module(...)`). Modern Angular (2+) is covered by the other skills.

## Facts to state in every report where AngularJS is present
- AngularJS reached end of life on **2021-12-31**; the final release is **1.8.3**. New vulnerabilities are
  published with "End-of-Life and will not receive any updates" (NVD wording). Post-EOL CVEs include
  CVE-2024-8373 (`<source>` `srcset` sanitization), CVE-2025-0716 (SVG `<image>` href sanitization),
  CVE-2025-2336 (ngSanitize image source bypass), CVE-2025-4690 (`linky` filter ReDoS) and CVE-2026-11998 -
  none fixed upstream.
- Options: migrate (ngUpgrade incremental path or rewrite), or a commercial long-term-support build
  (HeroDevs NES for AngularJS, XLTS.dev) as a bridge. Vendor patch claims are the vendor's; verify in their notes.
- The expression sandbox was removed in 1.6: any expression injection is script execution.

## Detection (Applicability)
Grep / Glob: `angular.module(`, `ng-app`, `data-ng-app`, `ng-controller`, `ng-bind-html`, `$scope`,
`$compile`, `**/angular.js`, `**/angular.min.js`, `**/angular-sanitize*.js`, `bower.json` with `angular`,
`package.json` / lockfile `"angular": "1.`, CDN tags (`ajax.googleapis.com/ajax/libs/angularjs`,
`cdnjs.cloudflare.com/ajax/libs/angular.js`), `@angular/upgrade`, `UpgradeModule`, `downgradeComponent`,
`downgradeInjectable`. Also built output (`dist/**`, `public/**`, `wwwroot/**`) - retire.js results in
`security-reports/raw/` if present. No hit = **Not applicable** with the searches listed.

## Workflow
1. **Inventory** every AngularJS copy: path, version (from file header comment or lockfile), how it is loaded
   (bundled, CDN with/without SRI, vendored), which pages load it. File one `SEC-SUPPLY` finding per distinct
   copy/version: severity **High** for an internet-facing app (Medium for internal-only with no untrusted
   content), "end-of-life framework, unpatched CVEs".
2. **$sce.** `$sceProvider.enabled(false)` (strict contextual escaping off = every binding trusted) = High.
   `$sce.trustAsHtml|trustAsResourceUrl|trustAsJs|trustAsUrl(x)` - trace `x`. `$sceDelegateProvider.
   resourceUrlWhitelist / trustedResourceUrlList` with `'**'` or broad wildcards = finding.
   `$compileProvider.aHrefSanitizationWhitelist / imgSrcSanitizationWhitelist` (or `...TrustedUrlList`)
   widened to allow `javascript:`/`data:` = finding.
3. **ng-bind-html.** Without ngSanitize it throws unless value is `$sce`-trusted; with ngSanitize it sanitizes
   (subject to the post-EOL sanitizer CVEs above). Trusted user HTML = XSS.
4. **Expression / template injection (CSTI).** `$compile(userString)`, `$interpolate(userString)`,
   `$parse(userString)`, `$scope.$eval(userString)`, `$templateCache.put(key, userString)`, `ng-include` with a
   user-chosen URL, directives with `template: someVar`. Server-side templates (JSP, Razor, PHP, Express, the API
   etc.) that write user data **inside** an `ng-app` region: server HTML escaping does not neutralise `{{ }}`,
   so stored names/comments containing interpolation markers execute. Fix: `ng-non-bindable` on user-content
   regions, render user data via `ng-bind` from JSON, or move `ng-app` to a container that excludes
   server-rendered user content; change interpolation symbols only as defense in depth.
5. **jqLite / jQuery.** `angular.element(userHtml)`, `.html(x)`, `.append(x)`, `.after(x)` with user data;
   jQuery loaded before AngularJS (Angular then uses full jQuery - check jQuery version too).
6. **Navigation and HTTP.** `$window.location.href = $location.search().next`, `$location.url(user)` open
   redirects; `$http` default headers holding tokens for all hosts (`$httpProvider.defaults.headers.common.
   Authorization`) - tokens sent to any absolute URL; XSRF (`$httpProvider.defaults.xsrfCookieName/
   xsrfHeaderName`, `xsrfTrustedOrigins` in 1.8) - same-origin only by default; JSONP (`$http.jsonp`) with
   `$sce` trusted URLs.
7. **ReDoS.** `linky` filter on user text (CVE-2025-4690), `ng-pattern` / custom regex validators on long input.
8. **ngUpgrade hybrid.** `@angular/upgrade` with `downgradeComponent`: GHSA-ffj9-42qx-f38h (Nov 2026) and the
   incomplete-fix follow-up GHSA-xv7p-c2jx-4fj7 (Dec 2026) - AngularJS double compilation of projected content
   (XSS). Record `@angular/upgrade` version and whether user content is projected into downgraded components.
   Trusted Types: hybrid apps need the `angular#unsafe-upgrade` policy - hand to the CSP auditor.
9. **Migration evidence.** Count AngularJS files/components vs Angular; note whether a migration plan exists
   (docs/ADRs) - informational, for the report's recommendation.

## Checklist
- AJS-01 Detection searches (code, vendor, dist, CDN, lockfile, bower).
- AJS-02 Version and EOL finding per copy; SRI on CDN tags.
- AJS-03 `$sceProvider.enabled(false)`.
- AJS-04 `$sce.trustAs*` sources.
- AJS-05 Resource-URL / href / img allowlists widened.
- AJS-06 `ng-bind-html` with trusted user HTML; ngSanitize version.
- AJS-07 `$compile`/`$interpolate`/`$parse`/`$eval`/`$templateCache`/`ng-include` with user data.
- AJS-08 Server-rendered user data inside `ng-app` (CSTI) and `ng-non-bindable` use.
- AJS-09 jqLite/jQuery HTML sinks; jQuery version.
- AJS-10 `$location`/`$window` redirects.
- AJS-11 `$http` default auth headers, XSRF config, JSONP.
- AJS-12 `linky` / regex ReDoS.
- AJS-13 ngUpgrade double compilation advisories.
- AJS-14 Migration status (informational).

## Severity
EOL AngularJS on an internet-facing app = High (SEC-SUPPLY). CSTI from stored user data = High (Critical if it
reaches admins). `$sceProvider.enabled(false)` with any user-bound HTML = High.

## Common false positives
- `angular` 1.x only in an archived folder that is not built or served (prove it: not referenced by
  `angular.json` assets, server static paths, or HTML).
- Documentation pages mentioning `ng-app`.
- `@angular/*` (modern) packages - not AngularJS.

## Output contract
1. Applicability verdict with every search used and its hit count.
2. AngularJS inventory table: `path, version, load method, pages, SRI`.
3. Findings in CLAUDE.md §6 format, areas `SUPPLY` (EOL, Category `OWASP A03:2025 Software Supply Chain
   Failures — CWE-1104`) and `CLIENT` (sinks, `A05:2025 Injection — CWE-79 / CWE-1336`).
4. Clean checks with `file:line`.
5. Recommendation: migration path or LTS bridge, with the EOL facts above.

## Self-check before returning
No template-injection payloads in the text; EOL facts stated; each sink finding names who writes the data.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
