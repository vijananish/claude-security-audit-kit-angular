---
description: "Scan client exposure and an EXISTING build output for secrets, public env misuse and source maps. Never builds. Read-only"
argument-hint: "[build-dir] (no base= option - the input is a build output directory)"
---

# /bundle-scan

- **Purpose:** Scan client exposure and an EXISTING build output for secrets, public env misuse and source maps. Never builds. Read-only
- **Arguments:** `[build-dir] (no base= option - the input is a build output directory)`
- **Agents:** `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `finding-verifier`
- **Writes:** `security-reports/bundle/BUNDLE_SCAN_REPORT.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** Only if no build output exists
- **Diff mode:** No: the input is a build output directory, not a file scope

## Inputs and rules

Build directory: `$ARGUMENTS` (empty = the kit's usual output directory if present). Never run a build.
Scan artifacts only through `python3 security/scripts/redact.py --check`.

## Diff mode

**Diff mode:** not available. Use `/security-review-diff` for source diffs.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. `mkdir -p security-reports/bundle/raw`. If `security-reports/00-recon.md` is missing, invoke **recon-mapper**
   first (it records the Angular version, builder, configurations and SSR entry).
2. **Locate the build output.** Use the argument if given; otherwise read `angular.json` (or `project.json` for
   Nx) `architect.build.options.outputPath` and look for `dist/<app>/browser` (and `dist/<app>/server` for SSR).
   Record `ls -la` of the directory and the newest file time. If nothing exists, tell the human the scan
   needs a production build they run themselves (`ng build --configuration production`); never run it.
   Continue with source-side checks and mark artifact checks `Not checked - no build output`.
3. **Artifact checks (no values printed):**
   - `find <dist>/browser -type f \( -name '*.js' -o -name '*.mjs' -o -name '*.html' -o -name '*.json' -o -name '*.map' -o -name '*.txt' \)`
     piped one file at a time to `python3 security/scripts/redact.py --check` → `security-reports/bundle/raw/secret-check.txt`.
   - Source maps: list every `*.map` and every `sourceMappingURL` comment (counts only) → `raw/source-maps.txt`.
   - Internal hostnames / private IPs / staging URLs: `grep -oE` for `https?://[a-z0-9.-]+` over the bundle,
     piped through the redactor, de-duplicated → `raw/urls.txt` (hosts only).
   - Third-party and legacy libraries: AngularJS (`angular.js`, `angular.module(`), jQuery, `3rdpartylicenses.txt`;
     `retire --path <dist>` only if `security/scripts/run_scanners.sh` reports it installed.
   - `ngsw.json` / `ngsw-worker.js`: which `dataGroups` URLs are cached on devices.
   - `index.html`: inline scripts, `ngCspNonce`, CSP `<meta>`, SRI `integrity` attributes and the v22
     import map with integrity hashes when `subresourceIntegrity` is on.
   - SSR (`<dist>/server`): server bundle is not public, but check that it was not copied into `browser/` and
     that no `server.mjs` or `*.server.*` chunk is served statically.
4. **Source-side checks:** `src/environments/environment*.ts` and `fileReplacements` per configuration;
   `angular.json` `define`, `sourceMap`, `optimization`, `budgets`, `subresourceIntegrity`, `security.autoCsp`;
   `@ngx-env/builder` `NG_APP_*` / `import.meta.env` names; `src/assets/**` and `public/**` runtime config JSON.
5. Invoke in parallel, each with the paths from steps 2-4:
   - **client-bundle-exposure-auditor** (secrets, public env misuse, source maps, internal URLs, budgets)
   - **browser-security-headers-csp-auditor** (CSP, Trusted Types, SRI, service-worker caching in the built output)
   - **angularjs-legacy-auditor** only if step 3 found AngularJS.
6. Invoke **finding-verifier** on every SEC- candidate. A secret found in a built bundle is Critical and must
   be rotated (CLAUDE.md §3 rule 10), even if the source was already fixed: deployed bundles and CDN caches keep it.
7. Write `security-reports/bundle/BUNDLE_SCAN_REPORT.md` (masked values only): At a glance, build output
   inventory (path, size, file counts), findings, a "public by design" table (API base URLs, public keys such as
   analytics IDs - not findings), coverage ledger and completeness statement, How to fix.
