# Angular SSR / hydration / HTTP advisories (verified 2026-12-22)

Sources: GitHub Security Advisories for `angular/angular` and `angular/angular-cli` (see docs/REFERENCES.md).
"Fixed" lists the first patched version per supported line where the advisory states it; where the advisory
lists none for an end-of-support line, that line stays vulnerable. When an advisory has no fixed version in
this table, require the latest patch of a supported line (22.3.x or 21.2.x; >= 22.3.4 / 21.2.28 on 2026-12-22).

Support status on 2026-12-22: v22 Active (until 2027-06), v21 LTS (until 2027-06); v20 and older unsupported.

| Advisory | Package | Class | Fixed (per advisory) |
|---|---|---|---|
| CVE-2025-59052 / GHSA-68x2-mx4q-78m7 (Sep 2025) | @angular/platform-server, @angular/ssr | Platform-injector race, cross-request data leak | platform-server 18.2.14, 19.2.15, 20.3.0; ssr 18.2.21, 19.2.16, 20.3.0 (bootstrap needs `BootstrapContext`) |
| CVE-2025-62427 / GHSA-q63q-pgmf-mxhr (Oct 2025) | @angular/ssr | SSRF via `//` or `\\` request path | 19.2.18, 20.3.6, 21.0.0-next.8 |
| CVE-2025-66035 / GHSA-58c5-g7wp-6w37 (Nov 2025) | @angular/common | XSRF token sent to protocol-relative URLs | 19.2.16, 20.3.14, 21.0.1 |
| GHSA-jfgx-762w-99vr (Oct 2026) | @angular/common | Incomplete fix of CVE-2025-66035 (URL parsing discrepancy) | latest 21.2.x / 22.x |
| CVE-2026-27739 / GHSA-x288-3778-4hhx (Feb 2026, Critical) | @angular/ssr (+ @nguniversal unpatched) | Host / X-Forwarded-* trust, SSRF, credential leak | 19.2.21, 20.3.17, 21.1.5, 21.2.0-rc.1 |
| GHSA-xh43-g2fq-wjrj (Feb 2026) | @angular/ssr | Open redirect via X-Forwarded-Prefix | latest patch |
| GHSA-vfx2-hv2g-xj5f (Mar 2026) | @angular/ssr | Protocol-relative URL injection via single backslash | latest patch |
| GHSA-45q2-gjvg-7973 (Apr 2026) | @angular/platform-server | SSRF via protocol-relative and backslash URLs | latest patch |
| GHSA-69xr-m8h6-h664 (Apr 2026) | @angular/ssr | Open redirect / request steering via encoded X-Forwarded-Prefix | latest patch |
| GHSA-rfh7-fxqc-q52v (May 2026) | @angular/platform-server | SSRF via hostname hijacking | latest patch |
| GHSA-xrxm-cp7j-8xf6 (May 2026) | @angular/platform-server | URL parser differential, SSRF allowlist bypass | latest patch |
| GHSA-q6f4-qqrg-jv6x (May 2026) | @angular/common | HttpTransferCache caches credentialed requests by default | latest patch |
| GHSA-39pv-4j6c-2g6v (Jun 2026) | @angular/common | Weak 32-bit transfer-cache key, cross-request leak/poisoning | latest patch |
| GHSA-rgjc-h3x7-9mwg (Jun 2026) | @angular/platform-browser | Hydration DOM clobbering and response-cache poisoning | latest patch |
| GHSA-gxx4-3xcv-f8qx, GHSA-hqr9-c56f-3x7f (Jun 2026) | @angular/platform-server | SSR XSS (`<noscript>` raw text, platform-server) | latest patch |
| GHSA-jhpw-976m-542j, GHSA-vpx6-8pjr-4g3v (Jul 2026) | @angular/common, platform-server | Cache-key ambiguity; raw-content serialization XSS | latest patch |
| GHSA-p297-fm68-3q8c (Aug 2026) | @angular/common | Transfer-cache bypass with `withRequestsMadeViaParent` | latest patch |
| CVE-2026-88056 / GHSA-f6mr-pjwc-34m4 (Aug 2026) | @angular/platform-server | SSRF / credential disclosure via Unicode whitespace + `trim()` | 20.3.30, 21.2.22, 22.1.4 (19.x not patched) |
| GHSA-j3r3-mxqp-r2p4, GHSA-v3p8-whq6-r5jg (Aug 2026) | @angular/platform-server | SSR XSS (processing instructions, `<template>` content) | latest patch |
| GHSA-7g7c-h8rr-7p6q (Sep 2026) | @angular/ssr | CommonEngine path traversal to sibling dirs on Windows | latest patch |
| GHSA-f67j-2jqw-jpq7, GHSA-ff3f-86qr-9cv3, GHSA-62vg-58rm-qff7 (Sep 2026) | platform-server / router | SSR DoS (DOCTYPE loop, matrix params, empty-path outlet) | latest patch |
| GHSA-w739-gvwx-grc3 (Sep 2026), GHSA-57xq-rjx2-v5xh (Oct 2026) | router / SSR | Open redirect via protocol-relative URL; RouterLink DoS | latest patch |
| GHSA-w34w-96hf-98hj (Oct 2026, High) | @angular/build | Code injection in generated server manifest via route paths | latest patch |
| GHSA-jp2q-rh7r-4vjf (Oct 2026) | @angular/build | Stored XSS in prerendered redirect pages | latest patch |
| GHSA-6f35-j6gv-mcmq, GHSA-c9cv-2jpm-q459 (Dec 2026) | @angular/ssr | Request path desync (proxy headers, backslashes, dot segments) | latest patch |
| GHSA-38mp-g2hm-37rg, GHSA-wvhj-7v3h-7wf6 (Dec 2026) | @angular/ssr | DoS on aborted requests; non-Error rejections crash / leak upstream errors | latest patch |
| GHSA-2frp-8q8f-mmw7 (Dec 2026) | zone.js | Shared microtask queue leaks AsyncLocalStorage context across SSR requests | latest zone.js |
| GHSA-8w5q-8rmj-hq8m, GHSA-c5gg-3qwv-2g5v (Dec 2026) | @angular/platform-server | SSR XSS via raw-text serialization (svg/math, split text nodes) | 22.3.4, 21.2.28 (20.x not patched) |

Service-worker advisories (`@angular/service-worker`, 2026): GHSA-95qp-cmmw-mgqv (credential and cache-policy
stripping), GHSA-gv2q-mqqv-365m (redirect policy bypass), GHSA-qxh6-94w6-9r5p (sensitive headers kept on
cross-origin redirects) - owned by browser-security-headers-csp-auditor.

How to use: quote the installed version from the lockfile, list each advisory that applies, and file one
`SEC-SUPPLY` hand-off per package (not one per advisory) with the target version. File a `SEC-SSR` finding
only where the app's own code makes an advisory reachable (for example user-controlled URLs in SSR HttpClient
calls on a version below the fix).
