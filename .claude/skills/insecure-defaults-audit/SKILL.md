---
name: insecure-defaults-audit
description: "Fail-open defaults and sharp-edge API method for Angular v19-v22 applications, including SSR and legacy AngularJS - what the app does when configuration is missing or left at its default (sourceMap true in production, allowedHosts '*' or unset, autoCsp absent, withNoXsrfProtection with cookie sessions, HttpTransferCache including auth headers, StoreDevtools in prod, OAuth requireHttps false, interceptor allowedDomains '*', cacheLocation localStorage, ngsw caching /api, cors() reflecting origin, ng serve exposed) and footgun APIs (bypassSecurityTrust*, [innerHTML], Renderer2.setProperty, ElementRef.nativeElement, $sceProvider.enabled(false) / $sce.trustAsHtml on AngularJS, relative HttpClient URLs during SSR, TransferState, JSON.parse of storage, Math.random for nonces, child_process.exec in server.ts). Separates exploitable defaults from fail-secure ones. Preloaded by the insecure-defaults-auditor subagent."
---

# Insecure defaults and sharp edges

Reference: `../angular-app-security/references/insecure-defaults-sharp-edges.md` (triage §2,
default patterns §3, sharp edges §4, destructive ops and rendering §4b).

## Workflow
1. **Settings inventory** - every config source (`angular.json`, `environment*.ts` after
   `fileReplacements`, `server.ts`, `ngsw-config.json`, hosting files, Dockerfile `ENV`, compose, Helm, CI).
   Per setting: default in code, value production gets (if visible), effect when unset.
2. **Fail-open sweep** - walk §3; for every candidate answer the four triage questions of §2
   (prod value? fail-closed elsewhere? attacker gain? dev-only?).
3. **Error-path sweep** - `catchError` / `try` blocks in auth interceptors, guards, XSRF and signature
   checks: does an exception grant access or skip a check?
4. **Sharp-edge sweep** - §4; report only uses reachable with attacker-influenced input, or security
   checks that silently disappear.
5. **Destructive operations and rendering** - §4b.

## Ownership (avoid duplicates)
Hardcoded secret values -> `secrets-credential-audit` (reference its ID, report only the fail-open
behaviour). Crypto primitives -> `crypto-code-audit`. Container/K8s defaults -> `container-iac-audit`.
Template sanitizer bypass depth -> `dom-sanitizer-bypass-audit`. SSR host trust -> `angular-ssr-hydration-audit`.

## Common false positives
Source maps enabled only in a development configuration that production replaces; `ng serve` flags in a
local README; startup validation in `server.ts` that refuses to boot without a required host list.

## Output contract
1. Files reviewed / areas not reviewed.
2. Settings table: `setting | default in code | prod value (if known) | effect when unset | fail-open?` (names only, values masked).
3. Findings in CLAUDE.md §6 format, areas `CONF`, `CLIENT`, `SSR`, `APP`, `CRED`.
4. Clean checks (fail-secure patterns confirmed, with `file:line`).

## Self-check before returning
Every fail-open finding states what production actually gets, or says `Needs verification`.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
