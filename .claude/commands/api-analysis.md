---
description: "Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref. Read-only"
argument-hint: "[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]"
---

# /api-analysis

- **Purpose:** Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref
- **Arguments:** `[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Agents:** `recon-mapper`, `api-surface-analyzer`, `finding-verifier`
- **Writes:** `API_ANALYSIS.md`
- **Changes code:** No: read-only; writes reports under `security-reports/` only
- **Asks first:** No
- **Diff mode:** Yes: add `base=<ref>`

## Inputs and rules

Request: `$ARGUMENTS`. Use the `api-surface-analysis` skill. Follow CLAUDE.md §3. Read-only except the
report under `security-reports/`.

Do not modify source code in this command.

## Diff mode

**Diff mode:** if the arguments contain `base=<ref>` (any branch, tag or commit, e.g. `base=origin/dev`), remove it from the arguments and follow CLAUDE.md §4a: review only the changes in `<ref>...HEAD` and write outputs under `security-reports/diff/<label>/`. In diff mode: the endpoint inventory covers the changed files, and the breaking-change diff compares the API at `<ref>` with HEAD.

## Report standard

**Report completeness:** apply the `report-completeness` skill (CLAUDE.md §6a) to every report this command writes: save each agent's full output, carry every item into the report, reconcile the counts, include the coverage ledger, checklist status and completeness statement, and re-invoke any agent that returns `OUTPUT INCOMPLETE` until it is complete. Write reports only with the Write/Edit tools under `security-reports/` (pre-approved), saving each agent's output as soon as it returns and splitting large reports into part files, as in the skill's "How to write report files". Make every report readable by managers and non-specialists as well as engineers: "At a glance" box, a plain-language block with a practical example and an action label for every item, and a glossary (skill §9). End the report and the chat reply with the "How to fix" table (skill §10): every fixable item once, by action label, with the exact `/fix` or `/docs-fix` command. The chat reply is a summary; the report file is complete.

## Steps

1. `mkdir -p security-reports/findings`. If `security-reports/00-recon.md` is missing, invoke
   **recon-mapper** (it enumerates entry points) and save it.
2. Parse `base=<ref>` if given (enables the breaking-change diff). Note any OpenAPI/Swagger file, GraphQL schema or
   generated client (`ng-openapi-gen`, `openapi-generator` typescript-angular, Orval) in scope. For an Angular
   app the surface is (a) the server routes it owns (`server.ts` Express handlers, SSR `/api` routes, BFF) and
   (b) the backend endpoints it calls through `HttpClient` services; only (a) gets contract findings, (b) gets a
   client-side consumption table (typed responses, error handling, no over-fetching of personal fields).
3. Invoke **api-surface-analyzer** with the scope, the recon path, the base ref and the spec path.
   Save its output to `security-reports/findings/api-surface.md`.
4. If it produced `APP` findings (inventory or contract), invoke **finding-verifier** on them and apply verdicts.
   Spot-check every `Fail` in the contract matrix yourself at its `file:line`; downgrade any that a shared
   middleware, schema validator, interceptor or global error handler already covers.
5. Write `security-reports/API_ANALYSIS.md`: endpoint inventory, surface summary, contract matrix
   (input / output / errors per endpoint), endpoint cards, error-handling baseline, findings and
   `API-IN/OUT/ERR` items, conformance table, breaking-change table, and cross-references
   (security -> `/security-audit`/appsec, docs -> `/docs-review`).
6. Self-check: `python3 security/scripts/redact.py --check security-reports/API_ANALYSIS.md`.
7. In chat: endpoint count (authenticated/typed), contract totals (Pass/Partial/Fail for input, output,
   errors), the 5 worst endpoints with their main issue, the top inventory issues, and any breaking changes.
