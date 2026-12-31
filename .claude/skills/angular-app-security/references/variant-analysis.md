# Variant analysis - find every sibling of a confirmed bug

Adapted from Trail of Bits' variant-analysis workflow (github.com/trailofbits/skills, CC BY-SA 4.0).

## When to run
After a confirmed Critical or High finding, or `/variant-hunt <FINDING-ID>`.

## Step 1 - Characterise
- **Source:** route param, query param, HttpClient response, `postMessage`, storage, Host header.
- **Sink:** `bypassSecurityTrustHtml`, `[innerHTML]`, `Renderer2.setProperty`, `window.location.href`,
  interceptor attaching Authorization, relative HttpClient URL during SSR.
- **Missing control:** sanitizer context, origin allowlist, server-side authz, `allowedHosts`.
- **Habit:** a generic `safe` pipe; interceptor with no URL check; `$sce.trustAsHtml` in AngularJS.

## Step 2 - Patterns
1. Exact call. 2. Semantic siblings (`bypassSecurityTrust*` family, `innerHTML` / `outerHTML`).
3. Structural: every template binding the same field. 4. Config: `angular.json` `security`, CSP.

## Steps 3-5
Grep, confirm, name the systemic fix.
