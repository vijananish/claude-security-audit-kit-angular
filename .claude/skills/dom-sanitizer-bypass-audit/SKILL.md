---
name: dom-sanitizer-bypass-audit
description: Angular DOM-XSS and DomSanitizer bypass audit method - inventories every bypassSecurityTrustHtml/Style/Script/Url/ResourceUrl call, [innerHTML]/[outerHTML]/[srcdoc] binding, ElementRef.nativeElement and Renderer2 write, document.*/window.* DOM API, URL and resource-URL context ([href], [src], iframe, object/embed, SVG/MathML href), rich-text and markdown renderer (ngx-markdown, marked, Quill, TinyMCE, CKEditor), postMessage handler and third-party DOM library (jQuery, D3, chart tooltips), traces the data source of each, checks the 2025-2026 sanitizer advisories against the installed Angular version, and rates Trusted Types readiness. Findings SEC-CLIENT. Preloaded by dom-sanitizer-bypass-auditor; use for any Angular XSS, innerHTML or "is this bypass safe" question.
---

# DOM sanitizer and DOM-XSS audit (Angular)

Single question: **can attacker-controlled data reach a DOM sink without Angular's contextual sanitization,
or through a place where the code explicitly switched it off?** Shared base: `angular-app-security`
(`../angular-app-security/references/angular-sinks.md` §DOM, `../angular-app-security/references/insecure-defaults-sharp-edges.md`).

Angular's model in one paragraph: interpolation `{{ }}` and property bindings are escaped or sanitized by
security context (HTML, STYLE, URL, RESOURCE_URL, SCRIPT). `[innerHTML]` is sanitized (scripts, event handlers,
`javascript:` URLs dropped - content silently lost, which pushes developers to "fix" it with a bypass).
RESOURCE_URL bindings (`<iframe [src]>`, `<script [src]>`, `<object [data]>`, `<embed [src]>`, `<base [href]>`,
SVG `<script [href]>`) throw unless the value is a `SafeResourceUrl`. Everything outside the template compiler
(ElementRef, Renderer2, `document`, third-party DOM libraries) gets **no** sanitization at all.

## Inputs
Scope; recon (components, rich-text features, UI libraries, CMS/markdown content, package versions);
`security-reports/raw/semgrep.json`, eslint output if present; `package-lock.json`/`pnpm-lock.yaml`/`yarn.lock`.

## Workflow
1. **Version gate.** Read the installed `@angular/core`, `@angular/compiler`, `@angular/platform-browser`
   versions from the lockfile. Note sanitizer-schema advisories that apply below the fixed versions:
   CVE-2025-66412 (SVG animation `attributeName`, SVG `xlink:href`, MathML href; fixed 19.2.17 / 20.3.15 / 21.0.2),
   CVE-2026-22610 (SVG `<script>` href not a ResourceURL; fixed 19.2.18 / 20.3.16 / 21.0.7),
   GHSA-f3m7-gqxr-g87x (template/attribute namespace bypass, Jun 2026), GHSA-58w9-8g37-x9v5 (two-way property
   binding bypass, Jun 2026), GHSA-692r-grfm-v8x7 (dynamic component mounting protection bypass, May 2026),
   CVE-2026-88057 / GHSA-hh8m-fm6v-7cvg (directive host bindings on concrete host elements; fixed 20.3.28 /
   21.2.20 / 22.1.0). Any supported line below its latest patch (>= 22.3.4 / 21.2.28 on 2026-12-22) or any
   major <= 20 is a `SEC-SUPPLY` hand-off to supply-chain-config-auditor; here, record which advisories make a
   given template pattern exploitable.
2. **Inventory bypasses** (Grep `type: "ts"`): `bypassSecurityTrust(Html|Style|Script|Url|ResourceUrl)`,
   `SafeHtml|SafeUrl|SafeResourceUrl|SafeStyle|SafeScript`, custom pipes named `safe`, `safeHtml`, `trustHtml`,
   `bypass`, `noSanitize`. For every call: where does the argument come from (literal, app constant, route
   param, query string, API response, user profile field, CMS, localStorage, `postMessage`, translation)?
   A pipe like `| safeHtml` applied in templates turns every use site into a sink - list every template use.
3. **Template sinks** (Grep `*.html` and inline `template:`): `[innerHTML]`, `[outerHTML]`, `[srcdoc]`,
   `[attr.srcdoc]`, `[href]`/`[attr.href]`/`[routerLink]` with external values, `[src]` on iframe/frame/
   object/embed/script, `[style]`/`[attr.style]` with user values, SVG `<a [attr.xlink:href]>`, `<use>`,
   `<animate>`/`<set>` with bound `attributeName`, MathML `href`, `<base [href]>`, `[formAction]`.
   `[innerHTML]` of user content is sanitized - report it only when combined with a bypass, with a vulnerable
   framework version, with downstream code that re-reads `innerHTML` into another sink, or when HTML injection
   without script (phishing forms, CSS overlay, link spoofing, DOM clobbering via `id`/`name`) matters.
4. **Code sinks with no sanitization** (Grep): `nativeElement.innerHTML|outerHTML|insertAdjacentHTML`,
   `Renderer2.setProperty(..., 'innerHTML'|'outerHTML'|'srcdoc'|'href'|'src', ...)`, `renderer.setAttribute(el,
   'href'|'src'|'on*'|'style', ...)`, `document.write|writeln`, `document.createRange().createContextualFragment`,
   `DOMParser` output inserted into the DOM, `element.setAttribute('on…')`, `location.href|assign|replace =`,
   `window.open(userUrl)`, `eval|new Function|setTimeout(string)|setInterval(string)`, `import(userValue)`,
   jQuery `$(...).html|append|prepend|after`, D3 `.html()`, chart-library tooltip `formatter` returning HTML
   (Highcharts `useHTML`, ECharts, Chart.js external tooltips), Leaflet `bindPopup`, Google Maps InfoWindow
   `setContent`, PDF/print helpers writing to a new window.
5. **Rich text and markdown.** ngx-markdown (`provideMarkdown({ sanitize: SecurityContext.NONE })` or a custom
   `sanitize` function = sanitization off; current major sanitizes with Angular's sanitizer by default unless
   overridden - verify the installed version's default), `marked`/`markdown-it` output bound with a bypass
   (`html: true` in markdown-it), DOMPurify configuration (`ADD_TAGS`, `ADD_ATTR`, `ALLOW_UNKNOWN_PROTOCOLS`,
   `RETURN_DOM` reinserted, hooks), ngx-quill/TinyMCE/CKEditor stored HTML rendered elsewhere with a bypass,
   email/template previewers in `<iframe [srcdoc]>` without `sandbox`.
6. **URL contexts.** Angular sanitizes `javascript:` in `[href]` (URL context) but not when a bypass was used,
   not in `Renderer2.setAttribute`, not in `window.open`/`location.*`, and not in `[routerLink]` that reaches
   `router.navigateByUrl(external)` patterns. Check `data:`/`blob:` URL creation from user content
   (`URL.createObjectURL(new Blob([userHtml], {type:'text/html'}))` opened in a tab = same-origin XSS).
7. **postMessage.** `window.addEventListener('message', ...)` / `fromEvent(window, 'message')`: origin checked
   against an exact allowlist (not `indexOf`, `includes`, `endsWith` on a non-anchored host, or `'*'`)?
   Data routed into any sink above? Outbound `postMessage(data, '*')` carrying tokens or personal data (INV-07).
8. **DOM clobbering and HTML injection without script.** Sanitized `[innerHTML]` keeps `id`/`name`; check code
   that reads globals or `document.getElementById` values that user HTML could shadow (also the 2026 hydration
   DOM clobbering advisory GHSA-rgjc-h3x7-9mwg for SSR apps - hand to angular-ssr-hydration-auditor).
9. **Trusted Types readiness.** Is `require-trusted-types-for 'script'` planned or present? Every bypass needs
   the `angular#unsafe-bypass` policy; JIT needs `angular#unsafe-jit`. Each third-party DOM sink found in step
   4 would break or need its own policy - list them so the CSP auditor can size the rollout.
10. **Fix shape.** Prefer: remove the bypass and bind sanitized HTML; sanitize explicitly with
    `inject(DomSanitizer).sanitize(SecurityContext.HTML, value)` or DOMPurify (configured, with Trusted Types)
    **before** any unavoidable bypass; allowlist URL schemes/hosts before `bypassSecurityTrustResourceUrl`
    (e.g. a fixed embed origin with a path-only ID); use `Renderer2.setProperty(el, 'textContent', v)`; sandbox
    preview iframes (`sandbox` without `allow-same-origin` + `allow-scripts` together).

## Checklist (each gets Finding / Clean / Not applicable / Not checked)
- DSB-01 Framework version vs the sanitizer advisories in step 1.
- DSB-02 Every `bypassSecurityTrust*` call traced to its source.
- DSB-03 Every custom "safe" pipe/directive and every template using it.
- DSB-04 `[innerHTML]`/`[outerHTML]`/`[srcdoc]` bindings and what feeds them.
- DSB-05 RESOURCE_URL bindings (iframe/object/embed/script/base, SVG script).
- DSB-06 SVG/MathML attribute bindings (`xlink:href`, `attributeName`, `href`).
- DSB-07 ElementRef / Renderer2 / `document` writes.
- DSB-08 Third-party DOM libraries (jQuery, D3, charts, maps, editors) fed user data.
- DSB-09 Markdown / rich-text pipeline and its sanitizer configuration.
- DSB-10 `eval`/`Function`/string timers/dynamic `import()` with data.
- DSB-11 Navigation sinks (`location.*`, `window.open`, `navigateByUrl`) with user URLs (open redirect hand-off to angular-routing-authz-auditor).
- DSB-12 Blob/data URL creation from user content.
- DSB-13 postMessage listeners (origin check) and senders (target origin).
- DSB-14 DOM clobbering / script-less HTML injection impact.
- DSB-15 Trusted Types readiness list.

## Severity
Stored user content -> bypass -> script execution in an authenticated app = **High** (Critical if it reaches
admin users who can act for all tenants, or tokens are readable from JS storage). Reflected (query/route param)
= High. Source is a developer constant or an admin-only, trusted CMS field = Low/Info, but say who can write
that field. Sanitized `[innerHTML]` with no bypass and a patched framework = Clean (note content loss only).

## Common false positives
- `bypassSecurityTrustResourceUrl` on a compile-time constant or on a URL built from a fixed origin plus an
  encoded, validated ID.
- `[innerHTML]` with sanitizer intact (Angular logs "sanitizing HTML stripped some content" in dev mode - that
  is the protection working).
- `ElementRef.nativeElement.textContent`, `Renderer2.createText`, `setStyle` with numeric values.
- Test files and Storybook stories, unless Storybook is deployed publicly.

## Output contract
1. Files reviewed / not reviewed (with reason) and the installed Angular versions.
2. Sink inventory table: `#, file:line, sink kind, bound value, source, sanitized? (Y/N/bypassed), verdict`, with
   the Grep patterns used and the count.
3. Findings in CLAUDE.md §6 format, area `CLIENT`, numbered from 001, Category `OWASP A05:2025 Injection — CWE-79`
   (CWE-83/CWE-87 for attribute/URL variants, CWE-1021 for frame issues).
4. Clean checks with `file:line`.
5. Trusted Types readiness: list of sinks that would need a policy, and the policies required.
6. Hand-offs (version upgrades to supply-chain, SSR serialization to angular-ssr-hydration-auditor, CSP to
   browser-security-headers-csp-auditor, open redirects to angular-routing-authz-auditor).

## Self-check before returning
Every bypass in the inventory has a source; no finding without `file:line` and source -> sink; no working payload
anywhere (describe "a script-bearing attribute", never write one); masked values only.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
