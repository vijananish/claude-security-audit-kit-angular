# Commands

Written for everyone. **Part 1** explains every command in plain words for anyone (engineers, managers,
product owners, people new to the project; no security background needed). **Part 2** is the full
technical reference: every agent, skill, option and script.

Current size: **44 agents · 47 skills · 18 slash commands**. Written for **Angular** codebases.

**Contents**

| Part 1: the simple guide | Covers |
|---|---|
| [In one minute](#in-one-minute) · [How to run a command](#how-to-run-a-command) | What commands are and how to use them |
| [Which command do I need?](#which-command-do-i-need) | "I want to…" → the command to type |
| [Three things that work the same](#three-things-that-work-the-same-in-every-command) · [What the colours mean](#what-the-colours-mean) | `base=`, the reports folder, how reports read, action labels |
| [The commands, one by one](#the-commands-one-by-one) | All 18 commands in plain words, with examples |
| [Common routines](#common-routines) · [Questions people ask](#questions-people-ask) · [Words used in reports](#words-used-in-reports) | What to run when, FAQ, glossary |

| Part 2: technical reference | Covers |
|---|---|
| [How invocation works](#how-invocation-actually-works-read-this-first) · [Step by step](#how-to-execute-a-command-step-by-step) | Slash commands vs agents vs skills; worked examples |
| [Security agents](#security-agents-14) · [Verification agents](#verification-agents-5) · [Governance agents](#governance-agents-3) · [Review agents](#review-agents--quality-optimization-docs-14) · [angular](#angular-8) | `/run-agents <alias>` for each of the 44 agents |
| [Groups](#groups--run-several-agents-at-once) | Running several agents at once |
| [Skills](#skills--how-to-run-each-47) | Which command runs each of the 47 skills |
| [Multi-lens commands](#multi-lens-commands--arguments) · [Kit evaluation](#kit-evaluation--kit-eval) | Arguments for `/quality-gate`, `/review-panel`, `/run-agents`, `/kit-eval` |
| [All 18 slash commands](#all-18-slash-commands--full-reference) | Full reference by purpose, plus "Which command for what?" |
| **[Every command in detail](#every-command-in-detail-18)** | One card per command: everything it covers, usage and options, every agent it runs, outputs, IDs, diff mode, read-only or not |
| **[Every reviewer in detail](#every-reviewer-in-detail-44)** | What each of the 44 agents checks: full scope plus its skill checklist, and which commands run it |
| [Terminal commands](#terminal-commands--setup-scripts-ci-not-slash-commands) | Install, setup checks, self-test, scanners, secret handling, redacted git, SARIF/regression, skill scripts, headless/CI, maintenance |

| Also read | For |
|---|---|
| [`docs/README.md`](docs/README.md) | Docs index |
| [`docs/UNDERSTANDING.md`](docs/UNDERSTANDING.md) | Mental model and reading path (start here if new) |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Folders, hooks, audit phases |
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | Terms and finding ID prefixes |
| [`docs/AGENTS_AND_SKILLS.md`](docs/AGENTS_AND_SKILLS.md) | What each agent and skill does in detail |
| [`docs/REFERENCES.md`](docs/REFERENCES.md) | External standards register |
| [`README.md`](README.md) | Install / integrate (Quick start) and full reference |
| [`docs/OVERVIEW_FOR_MANAGEMENT.md`](docs/OVERVIEW_FOR_MANAGEMENT.md) | Leadership overview |
| [`CLAUDE.md`](CLAUDE.md) | Audit rules and finding format |

---

# Part 1: The simple guide

## In one minute

- The kit gives Claude Code **18 commands**. Each one is a ready-made check or job, like "check this
  repository for security problems" or "fix this problem".
- You type a command in Claude Code, starting with `/`. Example: `/security-audit`.
- Claude reads the code, writes a **report** you can open, and ends with a **"How to fix"** list.
- Almost every command only **reads** your code. Only `/fix` and `/docs-fix` change files, and only after
  you approve a plan.
- Claude **never pushes** to git, never shows passwords or keys, and never sends your code anywhere.

---

## How to run a command

1. Open a terminal in the folder where the kit is installed, and start Claude Code:
   ```bash
   cd ~/src/support-portal
   claude
   ```
2. Type the command and press Enter:
   ```
   /api-analysis
   ```
3. If the command shows a plan, read it and choose **Yes** to start.
4. When it finishes, open the report it names, inside the `security-reports/` folder.
5. To fix something, copy a line from the report's **How to fix** table, for example:
   ```
   /fix SEC-APP-004
   ```

---

## Which command do I need?

| I want to… | Type this |
|---|---|
| Check the whole project for security problems | `/security-audit` |
| Check only what my branch changed, before a pull request | `/security-review-diff base=origin/dev` |
| Check secrets and public config in the Angular client bundle | `/bundle-scan` |
| Check every API endpoint: inputs, outputs, errors | `/api-analysis` |
| Make sure no passwords or keys are leaking | `/secrets-scan` |
| See how an attacker could break in, as a diagram | `/threat-model` |
| Get a code-quality score with a pass/fail gate | `/quality-gate` |
| Find ways to make the code faster, cheaper or simpler | `/code-optimize` |
| Get several independent reviews of the same change | `/review-panel` |
| Find missing or out-of-date documentation | `/docs-review` |
| **Fix a problem from any report** | `/fix <ID>` |
| Write the missing documentation | `/docs-fix <ID>` |
| Find every copy of a bug that was found once | `/variant-hunt <ID>` |
| See what got better or worse since the last audit | `/security-regression` |
| Show how we stand against standards (ISO 27001, SOC 2, NIST…) | `/compliance-map` |
| Check a downloaded Claude skill or plugin before installing it | `/skill-vet <path>` |
| Run one specific reviewer, or a custom set | `/run-agents <name>` |
| Test that the kit itself still works well (kit maintainers) | `/kit-eval` |

---

## Three things that work the same in every command

**1. Check only what changed: `base=`**
Add `base=` and a branch name to look only at the changes on your branch since it split from that branch.
Example: `/security-audit base=origin/dev`. This is faster, and ideal before a pull request.
The card for each command below says "Works with `base=`: Yes" or "No".

**2. Reports always go to `security-reports/`**
That folder is created automatically, is never committed to git, and holds every report. Reports from a
`base=` run go to their own folder (`security-reports/diff/…`) so they never replace a full audit.

**3. Every report reads the same way**
- **At a glance** at the top: a verdict (🔴 Not ready / 🟠 Ready with fixes / 🟢 Ready), counts, the top
  risks in plain words, and any decision a manager needs to make.
- **Every problem** starts in plain words, with a real-life example, who is affected, what happens if we
  do nothing, how urgent it is and how much work it is. The engineer detail follows underneath.
- **How to fix** at the end: every problem once, with the exact command to fix it.

---

## What the colours mean

| Label | Meaning | What to do |
|---|---|---|
| 🔴 **Fix now** | A real problem that someone could actually use against us. | Fix before the next release or merge. |
| 🟠 **Fix this sprint** | A real problem with limited reach, or a serious one still being confirmed. | Plan it into the current sprint. |
| 🟡 **Plan it** | Hardening and quality gaps. | Add to the backlog with an owner. |
| 🟢 **No action** | Observations, accepted risks, or things checked and found fine. | Nothing. |
| 👤 **Needs a person** | Not a code change: a decision, a policy, or a test someone must run. | Give it to the named owner. |

Effort is shown as **Small** (under half a day), **Medium** (up to 2 days) or **Large** (more than 2 days).

---

## The commands, one by one

Each command below uses the same layout: what it does, when to use it, how to type it, what you get, and
whether it changes anything.

### Find problems: security

#### `/security-audit`: Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report
- **What it does:** Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/security-audit` · arguments: `[optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

#### `/security-review-diff`: Security review of only the changes on this branch versus a base branch (for PRs)
- **What it does:** Security review of only the changes on this branch versus a base branch (for PRs)
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/security-review-diff` · arguments: `[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `diff/<label>/PR_REVIEW.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

#### `/bundle-scan`: check what ships to the browser
- **What it does:** Scans `environment*.ts` after `fileReplacements`, `angular.json` `define`, assets and an existing `dist/` folder for secrets and source maps. Never runs `ng build`.
- **Use it when:** before a release, or after changing environment files or the Angular build.
- **Type:** `/bundle-scan`
- **You get:** `security-reports/bundle/BUNDLE_SCAN_REPORT.md`
- **Changes code:** No · **Asks first:** Only if no build output exists · **Works with `base=`:** No
- **Example:** "An API secret in `environment.prod.ts` was compiled into `dist/**/browser`."

#### `/api-analysis`: Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref
- **What it does:** Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/api-analysis` · arguments: `[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `API_ANALYSIS.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

#### `/secrets-scan`: Credential-containment audit only — verify INV-01
- **What it does:** Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, the client bundle (`environment*.ts`, assets, source maps), the SSR boundary (TransferState, cross-request state), outbound/interceptor leaks, browser storage, rotation, telemetry)
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/secrets-scan` · arguments: `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `SECRETS_REPORT.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

#### `/threat-model`: Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists)
- **What it does:** Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists)
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/threat-model` · arguments: `[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `THREAT_MODEL.md` (+ `history/`)
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

### Find problems: quality, speed and documentation

#### `/quality-gate`: SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate
- **What it does:** SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/quality-gate` · arguments: `[scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `quality-gate/<date-time>-<topic>.md`, `metrics.json`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** Yes

#### `/code-optimize`: Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling)
- **What it does:** Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling)
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/code-optimize` · arguments: `[focus or scope, e.g. 'bundle' or 'src/app/admin' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `optimization/<date-time>-<topic>.md`
- **Changes code:** No · **Asks first:** Yes · **Works with `base=`:** Yes

#### `/review-panel`: Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots
- **What it does:** Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/review-panel` · arguments: `[scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `panel/<run-id>/PANEL.md`
- **Changes code:** No · **Asks first:** Yes · **Works with `base=`:** Yes

#### `/docs-review`: Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan
- **What it does:** Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/docs-review` · arguments: `[scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `docs/<date-time>-<topic>.md`
- **Changes code:** No · **Asks first:** Yes · **Works with `base=`:** Yes

### Fix problems

#### `/fix`: Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone
- **What it does:** Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/fix` · arguments: `<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001`
- **You get:** `security-reports/Code change + regression test, `FIX_LOG.md`, status updated in the item's report (and `findings.json` for `SEC-`)`
- **Changes code:** Yes, only after you approve the plan · **Asks first:** Yes · **Works with `base=`:** No

#### `/docs-fix`: Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, 
- **What it does:** Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, TSDoc/JSDoc comments without code changes)
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/docs-fix` · arguments: `<DOC-ID list | quick-wins | P0 | P1 | all>`
- **You get:** `security-reports/Doc changes, `docs/DOCS_FIX_LOG.md``
- **Changes code:** Yes, only after you approve the plan · **Asks first:** Yes · **Works with `base=`:** No

#### `/variant-hunt`: Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
- **What it does:** Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/variant-hunt` · arguments: `<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003`
- **You get:** `findings/variants-<ID>.md`, `findings.json` updated
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

### Track progress and standards

#### `/security-regression`: Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
- **What it does:** Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/security-regression` · arguments: `[optional path to an older findings.json]`
- **You get:** `REGRESSION_REPORT.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

#### `/compliance-map`: Map the latest verified audit findings to control frameworks (NIST CSF 2
- **What it does:** Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/compliance-map` · arguments: `[frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]`
- **You get:** `compliance/<date>-<frameworks>.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

### Tools

#### `/skill-vet`: Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
- **What it does:** Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/skill-vet` · arguments: `<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>`
- **You get:** `skill-vetting/<date>-<target>.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

#### `/run-agents`: Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan
- **What it does:** Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/run-agents` · arguments: `<agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **You get:** `runs/<run-id>/` + each agent's usual folder
- **Changes code:** No · **Asks first:** Yes · **Works with `base=`:** Yes

#### `/kit-eval`: Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*
- **What it does:** Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss
- **Use it when:** see [Which command do I need?](#which-command-do-i-need).
- **Type:** `/kit-eval` · arguments: `[suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]`
- **You get:** `evals/<date-time>-<suite>.md`
- **Changes code:** No · **Asks first:** No · **Works with `base=`:** No

---

## Common routines

| Situation | Run, in this order |
|---|---|
| **Before a pull request** | `/security-review-diff base=origin/dev` → fix 🔴 items with `/fix` |
| **High-risk pull request** (payments, logins, admin actions) | `/review-panel base=origin/dev` |
| **Before a release** | `/security-audit` → `/quality-gate` → `/fix` the 🔴 and 🟠 items → `/security-regression` |
| **New environment key or Angular build change** | `/bundle-scan` → `/fix` |
| **New or moved API endpoints** | `/api-analysis base=origin/dev` → `/fix` |
| **Someone may have committed a key** | `/secrets-scan` → change the key first → `/fix` |
| **Audit or customer questionnaire coming** | `/security-audit` → `/compliance-map` |
| **New engineer joining** | `/docs-review` → `/docs-fix quick-wins` |

---

## Questions people ask

**Will it change my code?**
Only `/fix` and `/docs-fix` change files, and only after you approve the plan. Everything else only reads
the code and writes reports.

**Will it push to git?**
No. Pushing from Claude is blocked for everyone. You review and push yourself.

**Can it see our passwords and API keys?**
It is blocked from reading secret files and from printing secret values. When it finds a key in the code,
it reports where it is, masked like `sk-a****[REDACTED len=40]`.

**Does it send our code anywhere?**
No. Network commands are blocked during checks.

**Why does it sometimes ask me before doing something?**
Writing reports never asks. It asks before changing code, installing packages or running tests, so you
stay in control.

**Is a report the final word?**
No. Reports are produced by AI-assisted static review. Treat them as expert advice that a person confirms.
Each problem says how sure it is: Confirmed, Likely, or Needs verification.

**Where are the reports, and can I share them?**
In `security-reports/`. They describe open problems, so share them deliberately with the people who need
them, and never commit them to git.

---

## Words used in reports

| Word | Meaning |
|---|---|
| **Finding** | A problem the review found, with an ID like `SEC-APP-004`. |
| **ID prefix** | The first part of an ID tells you the type: `SEC` security, `API` endpoint contract, `CQ`/`QA` code quality, `OPT` speed or cost, `DOC` documentation, `TM` threat, `CTRL`/`GAP` governance and compliance. |
| **Agent / reviewer** | One specialist inside the kit, for example the API reviewer. Commands run several of them. |
| **Recon** | The first step: a map of what the service exposes. Saved as `security-reports/00-recon.md`. |
| **`base=`** | "Compare with this branch": check only what changed since then. |
| **Verdict** | The overall answer at the top: Not ready, Ready with fixes, or Ready. |
| **Confirmed / Likely / Needs verification** | How sure the review is that the problem is real. |
| **Endpoint** | One address of the API that apps call, like `POST /orders`. |
| **MCP server** | A connector configured for Claude Code (`.mcp.json`). `/skill-vet` checks a downloaded MCP setup before you install it. |
| **Technical debt** | Estimated time needed to clean up quality problems. |

---

# Part 2: Technical reference

## How invocation actually works (read this first)

- **Slash commands** are what you type. There are **18** of them (see the README Quick start and §5).
- **Agents are not slash commands.** You run one agent with `/run-agents <alias>`, or you run a
command that invokes it (often several at once, e.g. `/security-audit`). `/run-agents` always shows a
plan and waits for your OK, auto-adds **recon** first when needed, runs **finding-verifier** after
security agents (unless `--no-verify`), and skips agents that don't apply.
- **Skills are never invoked directly.** Each skill is *preloaded by its agent* (its method), so "running
the skill" = running its agent. Security/verification/governance agents also preload the shared
`angular-app-security` base; the two documentation agents preload the `documentation-review` base.

So every agent below has: `/run-agents <alias>` (run just it) and **"via command"** (run it as part of
a workflow). Optional `scope=<path>` narrows any `/run-agents` run; `--no-verify` skips verification.

---

## How to execute a command (step by step)

1. **Install the kit** into the repo you want to review (one time):

   `./claude-security-audit-kit-angular/install.sh /path/to/your-repo` (see the README Quick start).
2. **Open the repo in Claude Code** from its root:
   ```bash
     cd /path/to/your-repo
     claude
   ```

     Wait for the line `[security-kit] guardrails verified`. If you see an **INTEGRITY ALERT**, stop and
     investigate before running anything.
3. **(First time) confirm the setup:** type `/hooks` (4 hooks), `/permissions` (deny rules loaded),

   `/agents` (all 44 listed). Optional: `bash security/scripts/selftest.sh` → `46 passed, 0 failed`.
4. **Type the command** at the Claude Code prompt and press Enter. Three forms:
   - a **slash command** — `/security-audit`, optionally with an argument: `/security-audit src/api`
   - **one agent** — `/run-agents crypto` (add `scope=src/` to narrow)
   - a **group** — `/run-agents security` (or `security`, `angular`, `client`, `appsec-core`, `infra`, `codequality`, `sonar`, `redteam`, `panel`, `engineering`, `design`, `governance`, `all`)
5. **Review the plan and approve.** Planning commands (`/run-agents`, `/review-panel`, `/code-optimize`,

   `/docs-review`, `/docs-fix`, `/fix`) print a plan and **wait for your confirmation** — answer
     *Yes / Modify / Cancel*. Read-only audits may start immediately.
6. **Let it run.** It writes to `security-reports/` and prints a summary in chat. Agents that don't apply
   are skipped with a reason. Nothing changes your source.
7. **Read the output** under `security-reports/` — e.g. `SECURITY_AUDIT_REPORT.md`, `findings.json`,

   `findings.sarif`, or a command-specific report (`PR_REVIEW.md`, `API_ANALYSIS.md`, `THREAT_MODEL.md`, …).
8. **Act on findings** (optional, approval-gated): `/fix <FINDING-ID>` for code,

   `/docs-fix <IDs>` for docs. Each shows a plan and a diff and waits for your approval before writing.

> **Arguments:** append after the command — a scope path (`/security-audit src/api`), a base ref
> (`/api-analysis base=origin/main`, `/security-review-diff base=origin/main`, `/review-panel base=origin/main`), a finding ID
> (`/fix SEC-CRED-001`, `/variant-hunt SEC-APP-003`), or a `/docs-fix` selector
> (`quick-wins` | `P0` | `all` | `DOC-API-002`).
> **Headless (no prompt):** `claude -p "/security-audit" --output-format json > security-reports/run.json`
> (source edits stay `ask`, so headless runs can't change code).

### Worked examples

```text
# Full audit, then fix the top finding
/security-audit
# …read security-reports/SECURITY_AUDIT_REPORT.md, pick an ID…
/fix SEC-CRED-001        # approve the plan → applies a minimal fix + regression test

# Just the crypto + logging agents over one package, no verification pass
/run-agents crypto,logging scope=src/payments --no-verify

# Review only this branch's changes before a PR
/security-review-diff base=origin/main

# API surface + what a change broke, against main
/api-analysis base=origin/main
/bundle-scan

# Find every sibling of a confirmed bug, then fix them together
/variant-hunt SEC-APP-003
/fix SEC-APP-003

# Documentation: review, then write the quick wins (both plan-gated)
/docs-review
/docs-fix quick-wins

# Code quality
/quality-gate
/quality-gate lenses=core
/run-agents types,tests scope=src/

# Multi-perspective panel
/review-panel
/review-panel base=origin/main

# Identity, business-logic abuse, privacy and policy evidence
/run-agents identity,logic
/run-agents privacy
/run-agents controls
/run-agents angular

# Grade the kit's own runs (after changing agents, skills or CLAUDE.md)
/kit-eval suite=findings k=3
/kit-eval suite=governance             # CTRL answer key
/kit-eval suite=all baseline=security-reports/evals/<earlier-report>.md

# Vet a third-party skill before installing it
/skill-vet vendor/skills/some-skill
```

---

## Security agents (14)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| api-surface-analyzer | `/run-agents api` | `/api-analysis` | `api-surface-analysis` |
| appsec-angular-auditor | `/run-agents appsec` | `/review-panel`, `/security-audit` | `appsec-angular-audit` |
| business-logic-abuse-auditor | `/run-agents logic` | `/review-panel`, `/security-audit` | `business-logic-abuse-audit` |
| container-iac-auditor | `/run-agents iac` | `/security-audit` | `container-iac-audit` |
| crypto-auditor | `/run-agents crypto` | `/review-panel`, `/security-audit` | `crypto-code-audit` |
| data-layer-auditor | `/run-agents data` | `/kit-eval`, `/review-panel`, `/security-audit` | `data-layer-audit` |
| identity-access-auditor | `/run-agents identity` | `/review-panel`, `/security-audit` | `identity-access-audit` |
| insecure-defaults-auditor | `/run-agents defaults` | `/review-panel`, `/security-audit` | `insecure-defaults-audit` |
| logging-detection-auditor | `/run-agents logging` | `/security-audit` | `logging-detection-audit` |
| privacy-data-protection-auditor | `/run-agents privacy` | `/review-panel`, `/security-audit` | `privacy-data-protection-audit` |
| recon-mapper | `/run-agents recon` | `/api-analysis`, `/code-optimize`, `/docs-review`, `/review-panel`, `/security-audit`, `/threat-model` | `recon-mapping` |
| secrets-credential-auditor | `/run-agents secrets` | `/review-panel`, `/secrets-scan`, `/security-audit` | `secrets-credential-audit` |
| supply-chain-config-auditor | `/run-agents supply-chain` | `/security-audit` | `supply-chain-config-audit` |
| threat-modeler | `/run-agents threat` | `/review-panel`, `/threat-model` | `threat-modeling` |

## Verification agents (5)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| attack-chain-analyst | `/run-agents chains` | `/review-panel`, `/security-audit` | `attack-chain-analysis` |
| eval-grader | `/run-agents eval` | `/kit-eval` | `audit-eval-harness` |
| finding-verifier | `/run-agents verify` | `/api-analysis`, `/bundle-scan`, `/review-panel`, `/secrets-scan`, `/security-audit`, `/security-regression`, `/security-review-diff`, `/variant-hunt` | `finding-verification` |
| review-arbiter | `/run-agents arbiter` | `/review-panel` | `multi-perspective-synthesis` |
| variant-analyst | `/run-agents variants` | `/security-audit`, `/variant-hunt` | `variant-analysis` |

## Governance agents (3)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| compliance-mapper | `/run-agents compliance` | `/compliance-map` | `compliance-mapping` |
| policy-control-evidence-auditor | `/run-agents controls` | `/compliance-map`, `/review-panel`, `/security-audit` | `policy-control-evidence-audit` |
| skill-vetter | `/run-agents vet` | `/skill-vet` | `skill-vetting` |

## Review agents — quality, optimization, docs (14)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| algorithm-optimizer | `/run-agents algo` | `/code-optimize`, `/review-panel` | `algorithm-complexity-optimization` |
| angular-quality-reviewer | `/run-agents quality` | `/quality-gate`, `/review-panel` | `angular-engineering-quality` |
| code-metrics-analyzer | `/run-agents metrics` | `/quality-gate` | `code-metrics-quality-gate` |
| code-structure-optimizer | `/run-agents optimize` | `/code-optimize`, `/review-panel` | `code-structure-optimization` |
| concurrency-async-reviewer | `/run-agents async` | `/quality-gate`, `/review-panel` | `concurrency-async-analysis` |
| dependency-hygiene-reviewer | `/run-agents deps` | `/quality-gate`, `/review-panel` | `dependency-hygiene-analysis` |
| documentation-auditor | `/run-agents docs` | `/docs-review`, `/review-panel` | `documentation-audit` |
| documentation-writer | *(no alias — gated)* | `/docs-fix <IDs>` (after an approved plan) | `documentation-writing` |
| maintainability-smell-analyzer | `/run-agents smells` | `/quality-gate`, `/review-panel` | `maintainability-smell-analysis` |
| oop-design-reviewer | `/run-agents oop` | `/code-optimize`, `/review-panel` | `oop-design-optimization` |
| reliability-bug-analyzer | `/run-agents bugs` | `/quality-gate`, `/review-panel` | `reliability-bug-analysis` |
| resilience-sre-reviewer | `/run-agents resilience` | `/quality-gate`, `/review-panel` | `resilience-sre-analysis` |
| test-adequacy-reviewer | `/run-agents tests` | `/quality-gate`, `/review-panel` | `test-adequacy-analysis` |
| type-safety-reviewer | `/run-agents types` | `/quality-gate`, `/review-panel` | `type-safety-analysis` |

## angular (8)

| Agent | Run just it | Also runs via | Skill it loads |
|---|---|---|---|
| angular-routing-authz-auditor | `/run-agents routes` | `/review-panel`, `/security-audit` | `angular-routing-authz-audit` |
| angular-ssr-hydration-auditor | `/run-agents ssr` | `/review-panel`, `/secrets-scan`, `/security-audit` | `angular-ssr-hydration-audit` |
| angular-template-injection-auditor | `/run-agents template-injection` | `/review-panel`, `/security-audit` | `angular-template-injection-audit` |
| angularjs-legacy-auditor | `/run-agents legacy` | `/review-panel`, `/security-audit` | `angularjs-legacy-audit` |
| browser-security-headers-csp-auditor | `/run-agents csp` | `/bundle-scan`, `/review-panel`, `/security-audit` | `browser-security-headers-csp-audit` |
| client-bundle-exposure-auditor | `/run-agents bundle` | `/bundle-scan`, `/review-panel`, `/secrets-scan`, `/security-audit` | `client-bundle-exposure-audit` |
| dom-sanitizer-bypass-auditor | `/run-agents xss` | `/review-panel`, `/security-audit` | `dom-sanitizer-bypass-audit` |
| httpclient-interceptor-xsrf-auditor | `/run-agents http` | `/review-panel`, `/security-audit` | `httpclient-interceptor-xsrf-audit` |

> `documentation-writer` is the only agent that writes repository files, so it is reachable **only** through
> `/docs-fix` after you approve the plan — by design, not an omission.

---

## Groups — run several agents at once

```
/run-agents security         # secrets, appsec, xss, template-injection, ssr, http, legacy, bundle, csp, routes, identity, logic, privacy, data, supply-chain, defaults, crypto, iac, logging, controls (+ verify)
/run-agents angular          # xss, template-injection, ssr, http, legacy, bundle, csp, routes (+ verify) - the eight Angular-specific auditors
/run-agents client           # xss, template-injection, bundle, csp, http, privacy (+ verify) - everything that ships to the browser
/run-agents appsec-core      # appsec, api, routes, identity, logic, data, defaults, crypto (+ verify)
/run-agents infra            # supply-chain, iac, logging, csp (+ verify)
/run-agents codequality      # both quality reviews: quality (normal) + bugs, smells, types, async, tests, deps, resilience, metrics (SonarQube-style gate)
/run-agents sonar            # the `/quality-gate` lens set: bugs, smells, types, async, tests, deps, resilience, then metrics
/run-agents redteam          # security group + chains (+ verify)
/run-agents panel            # the `/review-panel` standard panel: appsec, xss, ssr, secrets, routes, bugs, types, async, tests, resilience, oop, then chains (if High+ SEC) and arbiter
/run-agents engineering      # optimize, algo, oop, quality, bugs, smells, types, async, tests, deps, resilience, metrics, docs
/run-agents design           # threat (after recon)
/run-agents governance       # controls, compliance; not `vet` unless `--vet=` is given
/run-agents all              # security + threat + engineering + bounded variants + chains + governance + arbiter (not `vet` unless `--vet=` is given; never documentation-writer)
/run-agents                # no args: prints the full menu of agents, aliases, groups and options
```

Examples with options: `/run-agents crypto,logging scope=src/` · `/run-agents api base=origin/main` ·
`/run-agents variants --finding=SEC-APP-003` · `/run-agents identity,logic scope=src/billing`.

---

## Skills → how to "run" each (47)

A skill runs when its agent runs. **44 method** skills + **3 shared bases** (incl. `report-completeness`) = **47**.

| Skill | Run it by running… |
|---|---|
| algorithm-complexity-optimization | `/run-agents algo` · `/code-optimize`, `/review-panel` |
| **angular-app-security** (shared base) | loads with every security / verification / governance agent above |
| angular-engineering-quality | `/run-agents quality` · `/quality-gate`, `/review-panel` |
| angular-routing-authz-audit | `/run-agents routes` · `/review-panel`, `/security-audit` |
| angular-ssr-hydration-audit | `/run-agents ssr` · `/review-panel`, `/secrets-scan`, `/security-audit` |
| angular-template-injection-audit | `/run-agents template-injection` · `/review-panel`, `/security-audit` |
| angularjs-legacy-audit | `/run-agents legacy` · `/review-panel`, `/security-audit` |
| api-surface-analysis | `/run-agents api` · `/api-analysis` |
| appsec-angular-audit | `/run-agents appsec` · `/review-panel`, `/security-audit` |
| attack-chain-analysis | `/run-agents chains` · `/review-panel`, `/security-audit` |
| audit-eval-harness | `/run-agents eval` · `/kit-eval` |
| browser-security-headers-csp-audit | `/run-agents csp` · `/bundle-scan`, `/review-panel`, `/security-audit` |
| business-logic-abuse-audit | `/run-agents logic` · `/review-panel`, `/security-audit` |
| client-bundle-exposure-audit | `/run-agents bundle` · `/bundle-scan`, `/review-panel`, `/secrets-scan`, `/security-audit` |
| code-metrics-quality-gate | `/run-agents metrics` · `/quality-gate` |
| code-structure-optimization | `/run-agents optimize` · `/code-optimize`, `/review-panel` |
| compliance-mapping | `/run-agents compliance` · `/compliance-map` |
| concurrency-async-analysis | `/run-agents async` · `/quality-gate`, `/review-panel` |
| container-iac-audit | `/run-agents iac` · `/security-audit` |
| crypto-code-audit | `/run-agents crypto` · `/review-panel`, `/security-audit` |
| data-layer-audit | `/run-agents data` · `/kit-eval`, `/review-panel`, `/security-audit` |
| dependency-hygiene-analysis | `/run-agents deps` · `/quality-gate`, `/review-panel` |
| documentation-audit | `/run-agents docs` · `/docs-review`, `/review-panel` |
| **documentation-review** (shared base) | loads with `documentation-auditor` and `documentation-writer` |
| documentation-writing | `/docs-fix <IDs>` (after approval) |
| dom-sanitizer-bypass-audit | `/run-agents xss` · `/review-panel`, `/security-audit` |
| finding-verification | `/run-agents verify` · `/api-analysis`, `/bundle-scan`, `/review-panel`, `/secrets-scan`, `/security-audit`, `/security-regression`, `/security-review-diff`, `/variant-hunt` |
| httpclient-interceptor-xsrf-audit | `/run-agents http` · `/review-panel`, `/security-audit` |
| identity-access-audit | `/run-agents identity` · `/review-panel`, `/security-audit` |
| insecure-defaults-audit | `/run-agents defaults` · `/review-panel`, `/security-audit` |
| logging-detection-audit | `/run-agents logging` · `/security-audit` |
| maintainability-smell-analysis | `/run-agents smells` · `/quality-gate`, `/review-panel` |
| multi-perspective-synthesis | `/run-agents arbiter` · `/review-panel` |
| oop-design-optimization | `/run-agents oop` · `/code-optimize`, `/review-panel` |
| policy-control-evidence-audit | `/run-agents controls` · `/compliance-map`, `/review-panel`, `/security-audit` |
| privacy-data-protection-audit | `/run-agents privacy` · `/review-panel`, `/security-audit` |
| recon-mapping | `/run-agents recon` · `/api-analysis`, `/code-optimize`, `/docs-review`, `/review-panel`, `/security-audit`, `/threat-model` |
| reliability-bug-analysis | `/run-agents bugs` · `/quality-gate`, `/review-panel` |
| **report-completeness** (shared base) | every agent (preloaded) · every command that writes a report |
| resilience-sre-analysis | `/run-agents resilience` · `/quality-gate`, `/review-panel` |
| secrets-credential-audit | `/run-agents secrets` · `/review-panel`, `/secrets-scan`, `/security-audit` |
| skill-vetting | `/run-agents vet` · `/skill-vet` |
| supply-chain-config-audit | `/run-agents supply-chain` · `/security-audit` |
| test-adequacy-analysis | `/run-agents tests` · `/quality-gate`, `/review-panel` |
| threat-modeling | `/run-agents threat` · `/review-panel`, `/threat-model` |
| type-safety-analysis | `/run-agents types` · `/quality-gate`, `/review-panel` |
| variant-analysis | `/run-agents variants` · `/security-audit`, `/variant-hunt` |

> Skills marked "shared base" hold the reference files (`references/*.md`) and scripts
> (`mcp_config_audit.py`, `code_fingerprint.py`) that the primary skills point at.

---

## Multi-lens commands — arguments

| Command | Arguments | What runs | Output |
|---|---|---|---|
| `/quality-gate` | `[scope path] [gate=strict | `[scope path] [gate=strict\|default] [lenses=core\|all\|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Independent quality lenses in parallel, then `code-metrics-analyzer` aggregates ratings and the gate | `security-reports/quality-gate/` |
| `/review-panel` | `[scope=<path>] [panel=standard | `[scope=<path>] [panel=standard\|full\|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Panel lenses in parallel, then finding-verifier, attack chains when needed, and the arbiter | `security-reports/panel/<run-id>/PANEL.md` |
| `/run-agents` | `<agent | `<agent\|alias\|group>[,<agent\|alias\|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Whatever you name, in recon → analysis → verification order | `security-reports/runs/<run-id>/` + each agent's usual folder |
| `/kit-eval` | `[suite=findings | `[suite=findings\|optimizations\|docs\|quality-gate\|governance\|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]` | `eval-grader` grades already saved runs against `examples/*/EXPECTED_*.md` | `security-reports/evals/<date-time>-<suite>.md` |

`CQ-`, `CHAIN-`, `PANEL-`, `EVAL-` and `CTRL-` IDs are separate from security findings and never enter `findings.json` or SARIF.

---

## Kit evaluation — `/kit-eval`

Grades the kit itself, not your code. It scores runs you have **already saved** against the answer keys in
`examples/*/EXPECTED_*.md` and never runs an audit, changes source, or edits an answer key.

| Suite | Answer key | Run to produce it (in a fresh installed copy of `examples/vulnerable-app/`) |
|---|---|---|
| `findings` | `EXPECTED_FINDINGS.md` | `/security-audit` |
| `optimizations` | `EXPECTED_OPTIMIZATIONS.md` | `/code-optimize` |
| `docs` | `EXPECTED_DOCS.md` | `/docs-review`, then `/docs-fix quick-wins` |
| `quality-gate` | `EXPECTED_QUALITY_GATE.md` | `/quality-gate`, then `/review-panel` |
| `governance` | `EXPECTED_GOVERNANCE.md` | `/security-audit` (or `/run-agents controls`) |

Save each run's `security-reports/` to `security-reports/evals/runs/<n>/` (plus `git-status.txt`); use a new copy
and a new session per run. If no runs exist, `/kit-eval` prints these steps and stops.

```text
/kit-eval                                   # all suites, every saved run
/kit-eval suite=findings k=3                # three /security-audit runs: recall, precision, pass@3, pass^3
/kit-eval suite=quality-gate                # /quality-gate + /review-panel behaviour and expected CQ findings
/kit-eval suite=all baseline=security-reports/evals/<earlier-report>.md
/run-agents eval                            # the grader alone (normally via /kit-eval)
```

---

## All 18 slash commands — full reference

Every command, what it does, its arguments, the agents it runs (recon-mapper is added automatically when
`security-reports/00-recon.md` is missing), and where its output goes. "Plan-gated" = shows a plan and waits
for your OK. Only `/fix` and `/docs-fix` change repository files, and only after you approve.

### Security audits

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/security-audit` | Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report | `[optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `recon-mapper`, `secrets-credential-auditor`, `appsec-angular-auditor`, `dom-sanitizer-bypass-auditor`, `angular-template-injection-auditor`, `angular-ssr-hydration-auditor`, `httpclient-interceptor-xsrf-auditor`, `angularjs-legacy-auditor`, `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `angular-routing-authz-auditor`, `data-layer-auditor`, `privacy-data-protection-auditor`, `supply-chain-config-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `container-iac-auditor`, `logging-detection-auditor`, `identity-access-auditor`, `business-logic-abuse-auditor`, `policy-control-evidence-auditor`, `finding-verifier`, `variant-analyst`, `attack-chain-analyst` | `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif` |
| `/secrets-scan` | Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, the client bundle (`environment*.ts`, assets, source maps), the SSR boundary (TransferState, cross-request state), outbound/interceptor leaks, browser storage, rotation, telemetry) | `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `secrets-credential-auditor`, `client-bundle-exposure-auditor`, `angular-ssr-hydration-auditor`, `finding-verifier` | `SECRETS_REPORT.md` |
| `/bundle-scan` | Scan client exposure and an EXISTING build output for secrets, public env misuse and source maps. Never builds. Read-only | `[build-dir] (no base= option - the input is a build output directory)` | `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `finding-verifier` | `security-reports/bundle/BUNDLE_SCAN_REPORT.md` |
| `/api-analysis` | Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref | `[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `recon-mapper`, `api-surface-analyzer`, `finding-verifier` | `API_ANALYSIS.md` |
| `/threat-model` | Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists) | `[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `recon-mapper`, `threat-modeler` | `THREAT_MODEL.md` (+ `history/`) |
| `/security-review-diff` | Security review of only the changes on this branch versus a base branch (for PRs) | `[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `finding-verifier` | `diff/<label>/PR_REVIEW.md` |

### After an audit: track, hunt, fix

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/security-regression` | Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit | `[optional path to an older findings.json]` | `finding-verifier` | `REGRESSION_REPORT.md` |
| `/variant-hunt` | Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings | `<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003` | `variant-analyst`, `finding-verifier` | `findings/variants-<ID>.md`, `findings.json` updated |
| `/fix` | Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone | `<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001` | None for code items: the main session does the work; `documentation-writer` for `DOC-` items | Code change + regression test, `FIX_LOG.md`, status updated in the item's report (and `findings.json` for `SEC-`) |

### Governance and compliance (decision support, not legal advice)

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/compliance-map` | Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers | `[frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]` | `compliance-mapper`, `policy-control-evidence-auditor` | `compliance/<date>-<frameworks>.md` |
| `/skill-vet` | Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject | `<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>` | `skill-vetter` | `skill-vetting/<date>-<target>.md` |

### Code quality, design and optimization (not security audits; never runs your code)

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/code-optimize` | Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling) | `[focus or scope, e.g. 'bundle' or 'src/app/admin' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `recon-mapper`, `code-structure-optimizer`, `algorithm-optimizer`, `oop-design-reviewer` | `optimization/<date-time>-<topic>.md` |
| `/quality-gate` | SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate | `[scope path] [gate=strict\|default] [lenses=core\|all\|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `resilience-sre-reviewer`, `angular-quality-reviewer`, `code-metrics-analyzer` | `quality-gate/<date-time>-<topic>.md`, `metrics.json` |
| `/review-panel` | Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots | `[scope=<path>] [panel=standard\|full\|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `appsec-angular-auditor`, `secrets-credential-auditor`, `dom-sanitizer-bypass-auditor`, `angular-ssr-hydration-auditor`, `angular-routing-authz-auditor`, `angular-template-injection-auditor`, `httpclient-interceptor-xsrf-auditor`, `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `angularjs-legacy-auditor`, `reliability-bug-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `resilience-sre-reviewer`, `oop-design-reviewer`, `identity-access-auditor`, `business-logic-abuse-auditor`, `privacy-data-protection-auditor`, `data-layer-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `maintainability-smell-analyzer`, `dependency-hygiene-reviewer`, `algorithm-optimizer`, `code-structure-optimizer`, `angular-quality-reviewer`, `documentation-auditor`, `threat-modeler`, `policy-control-evidence-auditor`, `recon-mapper`, `finding-verifier`, `attack-chain-analyst`, `review-arbiter` | `panel/<run-id>/PANEL.md` |

### Documentation

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/docs-review` | Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan | `[scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | `recon-mapper`, `documentation-auditor` | `docs/<date-time>-<topic>.md` |
| `/docs-fix` | Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, TSDoc/JSDoc comments without code changes) | `<DOC-ID list \| quick-wins \| P0 \| P1 \| all>` | `documentation-writer` | Doc changes, `docs/DOCS_FIX_LOG.md` |

### Running agents and evaluating the kit

| Command | What it does | Arguments | Agents it runs | Output |
|---|---|---|---|---|
| `/run-agents` | Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan | `<agent\|alias\|group>[,<agent\|alias\|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]` | Any of the 44 agents, by name, alias or group (see Step 0) | `runs/<run-id>/` + each agent's usual folder |
| `/kit-eval` | Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss | `[suite=findings\|optimizations\|docs\|quality-gate\|governance\|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]` | `eval-grader`, `data-layer-auditor` | `evals/<date-time>-<suite>.md` |

All outputs are under `security-reports/`.

### Which command for what?

See [Which command do I need?](#which-command-do-i-need) in Part 1.

---

<!-- BEGIN GENERATED: command-details -->

<!-- Generated by maintenance/gen_commands_reference.py from the command and agent files, maintenance/agents_plain.yaml and the Part 1 cards. Do not edit by hand. -->

## Every command in detail (18)

For each command: what it does, how to run it, whether it changes anything, and **every reviewer it uses, in plain words**. Engineers can open *Technical detail* under each card.

**Security audits:** [`/security-audit`](#detail-security-audit) · [`/secrets-scan`](#detail-secrets-scan) · [`/bundle-scan`](#detail-bundle-scan) · [`/api-analysis`](#detail-api-analysis) · [`/threat-model`](#detail-threat-model) · [`/security-review-diff`](#detail-security-review-diff)

**After an audit: track, hunt, fix:** [`/security-regression`](#detail-security-regression) · [`/variant-hunt`](#detail-variant-hunt) · [`/fix`](#detail-fix)

**Governance and compliance:** [`/compliance-map`](#detail-compliance-map) · [`/skill-vet`](#detail-skill-vet)

**Code quality, design and optimization:** [`/quality-gate`](#detail-quality-gate) · [`/review-panel`](#detail-review-panel) · [`/code-optimize`](#detail-code-optimize)

**Documentation:** [`/docs-review`](#detail-docs-review) · [`/docs-fix`](#detail-docs-fix)

**Running agents and evaluating the kit:** [`/run-agents`](#detail-run-agents) · [`/kit-eval`](#detail-kit-eval)

### Security audits: in detail

<a id="detail-security-audit"></a>
#### `/security-audit` in detail: Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report

Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/security-audit` · arguments: `[optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (24 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, the files sent to the browser, or outside tools. | SEC-CRED |
| [Web and API attacks](#agent-appsec-angular-auditor) | Looks for the classic ways web apps get attacked, such as running an attacker's script in the page, unsafe redirects, or trusting data the browser can change. | SEC-APP |
| [Unsafe HTML in the page](#agent-dom-sanitizer-bypass-auditor) | Finds places where the app switches off Angular's built-in protection or writes HTML straight into the page, so text from a user could run as code in someone else's browser. | SEC-CLIENT |
| [Template injection](#agent-angular-template-injection-auditor) | Finds places where user text or translations can become part of an Angular template, which lets an attacker run code in the page. | SEC-CLIENT, SEC-SSR |
| [Server-side rendering](#agent-angular-ssr-hydration-auditor) | Checks the server that pre-builds pages: trusted host names, one user's data never leaking into another user's page, and the server not being tricked into calling internal addresses. | SEC-SSR |
| [Login tokens on outgoing calls](#agent-httpclient-interceptor-xsrf-auditor) | Checks that the app only sends login tokens and anti-forgery tokens to its own servers, never to outside websites. | SEC-CLIENT, SEC-CRED |
| [Old AngularJS code](#agent-angularjs-legacy-auditor) | Finds old AngularJS (1.x) code, which stopped getting security fixes at the end of 2021, and checks it for the attacks it is known to allow. | SEC-SUPPLY, SEC-CLIENT |
| [What ships to the browser](#agent-client-bundle-exposure-auditor) | Checks the files every visitor downloads for keys, internal addresses, debug maps and other things that should never leave the server. | SEC-CRED, SEC-CLIENT |
| [Browser protections](#agent-browser-security-headers-csp-auditor) | Checks the browser safety settings (content security policy, trusted types, security headers, offline caching) that limit the damage if an attack slips through. | SEC-CONF, SEC-CLIENT |
| [Page access rules](#agent-angular-routing-authz-auditor) | Checks that hiding a page in the app is backed by a real permission check on the server, and that login redirects cannot send users to a fake site. | SEC-APP |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |
| [Personal data](#agent-privacy-data-protection-auditor) | Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks. | SEC-PRIV |
| [Dependencies and CI](#agent-supply-chain-config-auditor) | Checks the outside libraries and build pipeline for known-vulnerable packages, look-alike package names and unsafe CI settings. | SEC-SUPPLY |
| [Unsafe defaults](#agent-insecure-defaults-auditor) | Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing. | SEC-CONF |
| [Encryption](#agent-crypto-auditor) | Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed. | SEC-CRED, SEC-CONF |
| [Deployment files](#agent-container-iac-auditor) | Checks Docker, Kubernetes and Terraform files for things like running as administrator, secrets baked into images, or services open to the internet. | SEC-CONF |
| [Logging and alerts](#agent-logging-detection-auditor) | Checks that important events (logins, permission denials, admin actions, blocked scripts) are logged, so an attack would actually be noticed. | SEC-CONF |
| [Logins and permissions](#agent-identity-access-auditor) | Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin pages and the server checks behind them. | SEC-APP |
| [Misuse of features](#agent-business-logic-abuse-auditor) | Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or changing a price in the browser. | SEC-APP |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |
| [Copy finder](#agent-variant-analyst) | Takes one confirmed bug and searches the whole project for other places where the same mistake was made. | SEC |
| [Attack chains](#agent-attack-chain-analyst) | Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain. | CHAIN |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-audit.md](.claude/commands/security-audit.md)
- **Exact arguments:** `/security-audit [optional scope path, e.g. src/ or services/api] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Full multi-phase security audit of this Angular application (credentials and client bundle, DOM XSS and sanitizer bypasses, template injection, SSR/hydration, HttpClient/XSRF, routing and server-side authorization, CSP, supply chain, legacy AngularJS) with verified findings and a final report
- **Agent names:** `recon-mapper`, `secrets-credential-auditor`, `appsec-angular-auditor`, `dom-sanitizer-bypass-auditor`, `angular-template-injection-auditor`, `angular-ssr-hydration-auditor`, `httpclient-interceptor-xsrf-auditor`, `angularjs-legacy-auditor`, `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `angular-routing-authz-auditor`, `data-layer-auditor`, `privacy-data-protection-auditor`, `supply-chain-config-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `container-iac-auditor`, `logging-detection-auditor`, `identity-access-auditor`, `business-logic-abuse-auditor`, `policy-control-evidence-auditor`, `finding-verifier`, `variant-analyst`, `attack-chain-analyst`
- **All files it may write:** `SECURITY_AUDIT_REPORT.md`, `findings.json`, `findings.sarif`, `security-reports/diff/<label>/`, `security-reports/findings.json`, `security-reports/history/findings-<date>.json`, `security-reports/raw/summary.md`, `security-reports/raw/angular-surface.txt`, `ngsw-config.json`, `security-reports/raw/bundle-scan.txt`, `security-reports/raw/agent-tooling.txt`, `.mcp.json`, `CLAUDE.md`, `AGENTS.md`, `security-reports/00-recon.md`, `angular.json`, `security-reports/findings/cred.md`, `security-reports/findings/app.md`, `security-reports/findings/data.md`, `security-reports/findings/supply-conf.md`, `security-reports/findings/defaults.md`, `security-reports/findings/crypto.md`, `security-reports/findings/container-iac.md`, `security-reports/findings/logging.md`, `security-reports/findings/client-xss.md`, `security-reports/findings/template-injection.md`, `security-reports/findings/ssr.md`, `security-reports/findings/http-client.md`, `security-reports/findings/angularjs.md`, `security-reports/findings/bundle.md`, `security-reports/findings/csp-headers.md`, `security-reports/findings/routing.md`, `security-reports/findings/identity.md`, `security-reports/findings/privacy.md`, `security-reports/findings/logic.md`, `security-reports/governance/control-evidence.md`, `security-reports/governance/`, `security-reports/findings/verification.md`, `security-reports/findings/variants.md`, `security-reports/findings/chains.md`, `security-reports/SECURITY_AUDIT_REPORT.md`, `.claude/skills/angular-app-security/references/report-template.md`, `chains.md`, `security/schema/findings.schema.json`, `security-reports/findings.sarif`

</details>

<a id="detail-secrets-scan"></a>
#### `/secrets-scan` in detail: Credential-containment audit only — verify INV-01

Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, the client bundle (`environment*.ts`, assets, source maps), the SSR boundary (TransferState, cross-request state), outbound/interceptor leaks, browser storage, rotation, telemetry)

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/secrets-scan` · arguments: `[optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `SECRETS_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (4 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, the files sent to the browser, or outside tools. | SEC-CRED |
| [What ships to the browser](#agent-client-bundle-exposure-auditor) | Checks the files every visitor downloads for keys, internal addresses, debug maps and other things that should never leave the server. | SEC-CRED, SEC-CLIENT |
| [Server-side rendering](#agent-angular-ssr-hydration-auditor) | Checks the server that pre-builds pages: trusted host names, one user's data never leaking into another user's page, and the server not being tricked into calling internal addresses. | SEC-SSR |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/secrets-scan.md](.claude/commands/secrets-scan.md)
- **Exact arguments:** `/secrets-scan [optional scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Credential-containment audit only — verify INV-01..INV-10 (secrets in code/history, logs, API responses, the client bundle (`environment*.ts`, assets, source maps), the SSR boundary (TransferState, cross-request state), outbound/interceptor leaks, browser storage, rotation, telemetry)
- **Agent names:** `secrets-credential-auditor`, `client-bundle-exposure-auditor`, `angular-ssr-hydration-auditor`, `finding-verifier`
- **All files it may write:** `SECRETS_REPORT.md`, `security-reports/diff/<label>/`, `security-reports/findings/cred.md`, `security-reports/findings/bundle.md`, `security-reports/findings/ssr.md`, `security-reports/SECRETS_REPORT.md`

</details>

<a id="detail-bundle-scan"></a>
#### `/bundle-scan` in detail: check what ships to the browser

Scans `environment*.ts` after `fileReplacements`, `angular.json` `define`, assets and an existing `dist/` folder for secrets and source maps. Never runs `ng build`.

- **When to use it:** before a release, or after changing environment files or the Angular build.
- **How to run it:** `/bundle-scan`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. The input is a build output directory, not a file scope
- **Report:** `security-reports/bundle/BUNDLE_SCAN_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (5 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [What ships to the browser](#agent-client-bundle-exposure-auditor) | Checks the files every visitor downloads for keys, internal addresses, debug maps and other things that should never leave the server. | SEC-CRED, SEC-CLIENT |
| [Browser protections](#agent-browser-security-headers-csp-auditor) | Checks the browser safety settings (content security policy, trusted types, security headers, offline caching) that limit the damage if an attack slips through. | SEC-CONF, SEC-CLIENT |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Old AngularJS code](#agent-angularjs-legacy-auditor) | Finds old AngularJS (1.x) code, which stopped getting security fixes at the end of 2021, and checks it for the attacks it is known to allow. | SEC-SUPPLY, SEC-CLIENT |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/bundle-scan.md](.claude/commands/bundle-scan.md)
- **Exact arguments:** `/bundle-scan [build-dir] (no base= option - the input is a build output directory)`
- **Description:** Scan client exposure and an EXISTING build output for secrets, public env misuse and source maps. Never builds. Read-only
- **Agent names:** `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `finding-verifier`, `recon-mapper`, `angularjs-legacy-auditor`
- **All files it may write:** `security-reports/bundle/BUNDLE_SCAN_REPORT.md`, `security-reports/00-recon.md`, `angular.json`, `project.json`, `security-reports/bundle/raw/secret-check.txt`, `ngsw.json`

</details>

<a id="detail-api-analysis"></a>
#### `/api-analysis` in detail: Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref

Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/api-analysis` · arguments: `[scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `API_ANALYSIS.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (3 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [API endpoints](#agent-api-surface-analyzer) | Lists every API endpoint and checks that each one validates what it receives, returns only what it should, and fails safely. | SEC-APP, API-IN/OUT/ERR |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/api-analysis.md](.claude/commands/api-analysis.md)
- **Exact arguments:** `/api-analysis [scope path] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Analyze the API surface and every endpoint's contract - endpoint inventory, input validation, output (response models, over-exposed fields, status codes) and error handling per endpoint, undocumented/debug/shadow/unversioned endpoints (OWASP API9), code-vs-OpenAPI conformance, and breaking changes vs a base ref. Read-only
- **Agent names:** `recon-mapper`, `api-surface-analyzer`, `finding-verifier`
- **All files it may write:** `API_ANALYSIS.md`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/findings/api-surface.md`, `security-reports/API_ANALYSIS.md`

</details>

<a id="detail-threat-model"></a>
#### `/threat-model` in detail: Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists)

Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists)

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/threat-model` · arguments: `[optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `THREAT_MODEL.md` (+ `history/`) (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Threat map](#agent-threat-modeler) | Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it. | TM |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/threat-model.md](.claude/commands/threat-model.md)
- **Exact arguments:** `/threat-model [optional scope path] [--fresh to ignore the previous model] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Produce or update an architecture threat model (trust boundaries, data flows, STRIDE per boundary: browser, SSR server, APIs, third-party scripts and CDNs, build/CI, controls verified in code; incremental comparison when a previous model exists)
- **Agent names:** `recon-mapper`, `threat-modeler`
- **All files it may write:** `THREAT_MODEL.md`, `security-reports/diff/<label>/`, `THREAT_MODEL_DELTA.md`, `security-reports/00-recon.md`, `security-reports/THREAT_MODEL.md`, `security-reports/history/THREAT_MODEL-<date>.md`, `security-reports/findings.json`

</details>

<a id="detail-security-review-diff"></a>
#### `/security-review-diff` in detail: Security review of only the changes on this branch versus a base branch (for PRs)

Security review of only the changes on this branch versus a base branch (for PRs)

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/security-review-diff` · arguments: `[base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `diff/<label>/PR_REVIEW.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-review-diff.md](.claude/commands/security-review-diff.md)
- **Exact arguments:** `/security-review-diff [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Security review of only the changes on this branch versus a base branch (for PRs)
- **Agent names:** `finding-verifier`
- **All files it may write:** `diff/<label>/PR_REVIEW.md`, `security-reports/diff/<label>/`, `security-reports/diff/<label>/PR_REVIEW.md`, `angular.json`, `ngsw-config.json`

</details>

### After an audit: track, hunt, fix: in detail

<a id="detail-security-regression"></a>
#### `/security-regression` in detail: Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit

Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/security-regression` · arguments: `[optional path to an older findings.json]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It compares the current code with an earlier findings file, not with a branch.
- **Report:** `REGRESSION_REPORT.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/security-regression.md](.claude/commands/security-regression.md)
- **Exact arguments:** `/security-regression [optional path to an older findings.json]`
- **Description:** Re-check all open findings at the current commit and report New / Persisting / Fixed versus the last audit
- **Agent names:** `finding-verifier`
- **All files it may write:** `REGRESSION_REPORT.md`, `security-reports/history/`, `security-reports/findings.json`, `security-reports/history/findings-<date>-baseline.json`, `security-reports/REGRESSION_REPORT.md`

</details>

<a id="detail-variant-hunt"></a>
#### `/variant-hunt` in detail: Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings

Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/variant-hunt` · arguments: `<FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. Siblings of a finding can be anywhere in the repository, so the hunt always covers the whole repo.
- **Report:** `findings/variants-<ID>.md`, `findings.json` updated (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Copy finder](#agent-variant-analyst) | Takes one confirmed bug and searches the whole project for other places where the same mistake was made. | SEC |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/variant-hunt.md](.claude/commands/variant-hunt.md)
- **Exact arguments:** `/variant-hunt <FINDING-ID[,FINDING-ID...]> e.g. SEC-APP-003`
- **Description:** Hunt for every sibling of a confirmed security finding (same root cause elsewhere in the repo) and add the verified variants to the findings
- **Agent names:** `variant-analyst`, `finding-verifier`
- **All files it may write:** `findings/variants-<ID>.md`, `findings.json`, `security-reports/findings.json`, `security-reports/findings/*.md`, `security-reports/findings/variants-<ID>.md`

</details>

<a id="detail-fix"></a>
#### `/fix` in detail: Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone

Fix any reported item by its ID, with a plan you approve, a test written first, the smallest safe change, and a re-check that the problem is gone

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/fix` · arguments: `<ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001`
- **Changes your code?** Yes, but only after you approve a plan.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** No. The input is one or more item IDs, not a file scope.
- **What you get:** Code change + regression test, `FIX_LOG.md`, status updated in the item's report (and `findings.json` for `SEC-`)

**Who does the work:** Claude itself makes code fixes in your session; documentation items use:

| Reviewer | What it does, in plain words | Problems labelled |
|---|---|---|
| [Documentation writer](#agent-documentation-writer) | Writes or fixes the documentation you approved, without changing how the code works. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/fix.md](.claude/commands/fix.md)
- **Exact arguments:** `/fix <ID[,ID...]> e.g. SEC-APP-004, API-ERR-003, CQ-BUG-002, OPT-PERF-001`
- **Description:** Fix any reported item by its ID - security findings (SEC), API contract items (API-IN/OUT/ERR), code-quality items (CQ, QA), optimizations (OPT), threats (TM), skill-vetting changes (VET) and the code side of governance and compliance items (CTRL, GAP); DOC items go through the /docs-fix steps. Plan first, waits for approval, test first, minimal change, re-check, fix log.
- **Agent names:** `documentation-writer`
- **All files it may write:** `FIX_LOG.md`, `findings.json`, `SECURITY_AUDIT_REPORT.md`, `findings/*.md`, `API_ANALYSIS.md`, `findings/api-surface.md`, `quality-gate/*.md`, `quality-gate/quality.md`, `optimization/*.md`, `governance/control-evidence.md`, `THREAT_MODEL.md`, `compliance/*.md`, `skill-vetting/*.md`, `docs/*.md`, `.claude/commands/docs-fix.md`, `findings/chains.md`, `security-reports/findings/variants*.md`, `security-reports/FIX_LOG.md`, `security-reports/findings.json`

</details>

### Governance and compliance: in detail

<a id="detail-compliance-map"></a>
#### `/compliance-map` in detail: Map the latest verified audit findings to control frameworks (NIST CSF 2

Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/compliance-map` · arguments: `[frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It maps already-verified findings to frameworks; run the audit in diff mode first if needed.
- **Report:** `compliance/<date>-<frameworks>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Standards mapping](#agent-compliance-mapper) | Maps the verified problems to standards like ISO 27001, SOC 2 and NIST, showing gaps and where the evidence is. | GAP |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/compliance-map.md](.claude/commands/compliance-map.md)
- **Exact arguments:** `/compliance-map [frameworks, e.g. 'nist-csf iso27001 pci-dss' - empty = NIST CSF 2.0 + OWASP ASVS, plus PCI DSS 4.0 req. 6.4.3/11.6.1 if payment pages are served]`
- **Description:** Map the latest verified audit findings to control frameworks (NIST CSF 2.0, ISO 27001, SOC 2, CIS v8, OWASP ASVS 5.0, PCI DSS 4.0 client-side script controls) - gap tables, risk register, audit-evidence pointers. Decision support, not legal advice
- **Agent names:** `compliance-mapper`, `policy-control-evidence-auditor`
- **All files it may write:** `compliance/<date>-<frameworks>.md`, `security-reports/findings.json`, `SECURITY_AUDIT_REPORT.md`, `security-reports/quality-gate/`, `security-reports/docs/`, `security-reports/findings/csp-headers.md`, `security-reports/findings/bundle.md`, `security-reports/findings/privacy.md`, `security-reports/governance/control-evidence.md`, `security-reports/compliance/<YYYY-MM-DD>-<frameworks-slug>.md`

</details>

<a id="detail-skill-vet"></a>
#### `/skill-vet` in detail: Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject

Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/skill-vet` · arguments: `<path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. The input is the path of the skill, plugin or config to vet.
- **Report:** `skill-vetting/<date>-<target>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (1 reviewer, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Skill and plugin safety](#agent-skill-vetter) | Reads every file of a downloaded Claude skill, plugin or MCP setup and checks it for hidden instructions, key theft or data leaks before you install it. | VET |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/skill-vet.md](.claude/commands/skill-vet.md)
- **Exact arguments:** `/skill-vet <path to the downloaded skill/plugin directory or file, e.g. vendor/skills/owasp-security>`
- **Description:** Vet a third-party Claude Code skill, agent, command, plugin, hook or MCP config before installing or trusting it (trust, then verify) - read-only, returns Approve / Approve with changes / Reject
- **Agent names:** `skill-vetter`
- **All files it may write:** `skill-vetting/<date>-<target>.md`, `.mcp.json`, `AGENTS.md`, `security-reports/skill-vetting/<YYYY-MM-DD>-<target-slug>.md`

</details>

### Code quality, design and optimization: in detail

<a id="detail-quality-gate"></a>
#### `/quality-gate` in detail: SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate

SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/quality-gate` · arguments: `[scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `quality-gate/<date-time>-<topic>.md`, `metrics.json` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (9 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Bugs](#agent-reliability-bug-analyzer) | Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed. | CQ-BUG |
| [Messy code](#agent-maintainability-smell-analyzer) | Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs. | CQ-SMELL |
| [Type errors](#agent-type-safety-reviewer) | Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there"). | CQ-TYPE |
| [Parallel work](#agent-concurrency-async-reviewer) | Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other. | CQ-ASYNC |
| [Tests](#agent-test-adequacy-reviewer) | Checks whether the important paths are really tested, and whether the tests would actually catch a bug. | CQ-TEST |
| [Libraries and licences](#agent-dependency-hygiene-reviewer) | Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble. | CQ-DEP |
| [When things go down](#agent-resilience-sre-reviewer) | Checks what users see when an API, the server that renders pages, or another service is slow or down: timeouts, retries and fallbacks. | CQ-RES |
| [Engineering practice](#agent-angular-quality-reviewer) | A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on? | QA |
| [Scorecard](#agent-code-metrics-analyzer) | Measures complexity and duplication, combines every quality reviewer's results into A to E grades, and decides PASS or FAIL. | CQ-CPLX/DUP/HOTSPOT |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/quality-gate.md](.claude/commands/quality-gate.md)
- **Exact arguments:** `/quality-gate [scope path] [gate=strict|default] [lenses=core|all|<alias,...>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** SonarQube-style code-quality scorecard from several independent reviewers - reliability bugs, maintainability smells, type safety, async/concurrency, test adequacy, dependency hygiene/licensing, SRE resilience and engineering practice (angular-eslint/`tsc --noEmit`/`strictTemplates`/CI gates, fail-loud errors, RxJS and signals discipline, change detection, API and config design, destructive-operation guards) run in parallel, then a metrics agent aggregates them into A-E ratings, a technical-debt estimate and a pass/fail quality gate. Read-only, no network, never runs the code
- **Agent names:** `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `resilience-sre-reviewer`, `angular-quality-reviewer`, `code-metrics-analyzer`
- **All files it may write:** `quality-gate/<date-time>-<topic>.md`, `metrics.json`, `security-reports/quality-gate/`, `security-reports/diff/<label>/`, `security-reports/findings.json`, `security-reports/00-recon.md`, `findings.json`, `bugs.md`, `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `quality.md`, `security-reports/quality-gate/<YYYY-MM-DD-HHMM>-<topic>.md`

</details>

<a id="detail-review-panel"></a>
#### `/review-panel` in detail: Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots

Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/review-panel` · arguments: `[scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `panel/<run-id>/PANEL.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (34 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Final judge](#agent-review-arbiter) | Reads every reviewer's notes, challenges weak conclusions, settles disagreements and points out what nobody checked. | PANEL |
| [Web and API attacks](#agent-appsec-angular-auditor) | Looks for the classic ways web apps get attacked, such as running an attacker's script in the page, unsafe redirects, or trusting data the browser can change. | SEC-APP |
| [Passwords and keys](#agent-secrets-credential-auditor) | Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, the files sent to the browser, or outside tools. | SEC-CRED |
| [Unsafe HTML in the page](#agent-dom-sanitizer-bypass-auditor) | Finds places where the app switches off Angular's built-in protection or writes HTML straight into the page, so text from a user could run as code in someone else's browser. | SEC-CLIENT |
| [Server-side rendering](#agent-angular-ssr-hydration-auditor) | Checks the server that pre-builds pages: trusted host names, one user's data never leaking into another user's page, and the server not being tricked into calling internal addresses. | SEC-SSR |
| [Page access rules](#agent-angular-routing-authz-auditor) | Checks that hiding a page in the app is backed by a real permission check on the server, and that login redirects cannot send users to a fake site. | SEC-APP |
| [Template injection](#agent-angular-template-injection-auditor) | Finds places where user text or translations can become part of an Angular template, which lets an attacker run code in the page. | SEC-CLIENT, SEC-SSR |
| [Login tokens on outgoing calls](#agent-httpclient-interceptor-xsrf-auditor) | Checks that the app only sends login tokens and anti-forgery tokens to its own servers, never to outside websites. | SEC-CLIENT, SEC-CRED |
| [What ships to the browser](#agent-client-bundle-exposure-auditor) | Checks the files every visitor downloads for keys, internal addresses, debug maps and other things that should never leave the server. | SEC-CRED, SEC-CLIENT |
| [Browser protections](#agent-browser-security-headers-csp-auditor) | Checks the browser safety settings (content security policy, trusted types, security headers, offline caching) that limit the damage if an attack slips through. | SEC-CONF, SEC-CLIENT |
| [Old AngularJS code](#agent-angularjs-legacy-auditor) | Finds old AngularJS (1.x) code, which stopped getting security fixes at the end of 2021, and checks it for the attacks it is known to allow. | SEC-SUPPLY, SEC-CLIENT |
| [Bugs](#agent-reliability-bug-analyzer) | Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed. | CQ-BUG |
| [Type errors](#agent-type-safety-reviewer) | Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there"). | CQ-TYPE |
| [Parallel work](#agent-concurrency-async-reviewer) | Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other. | CQ-ASYNC |
| [Tests](#agent-test-adequacy-reviewer) | Checks whether the important paths are really tested, and whether the tests would actually catch a bug. | CQ-TEST |
| [When things go down](#agent-resilience-sre-reviewer) | Checks what users see when an API, the server that renders pages, or another service is slow or down: timeouts, retries and fallbacks. | CQ-RES |
| [Code design](#agent-oop-design-reviewer) | Checks how classes and modules are designed, so new features can be added without rewriting old code. | OPT |
| [Logins and permissions](#agent-identity-access-auditor) | Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin pages and the server checks behind them. | SEC-APP |
| [Misuse of features](#agent-business-logic-abuse-auditor) | Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or changing a price in the browser. | SEC-APP |
| [Personal data](#agent-privacy-data-protection-auditor) | Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks. | SEC-PRIV |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |
| [Unsafe defaults](#agent-insecure-defaults-auditor) | Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing. | SEC-CONF |
| [Encryption](#agent-crypto-auditor) | Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed. | SEC-CRED, SEC-CONF |
| [Messy code](#agent-maintainability-smell-analyzer) | Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs. | CQ-SMELL |
| [Libraries and licences](#agent-dependency-hygiene-reviewer) | Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble. | CQ-DEP |
| [Slow algorithms](#agent-algorithm-optimizer) | Finds code that gets much slower as data grows, like searching a long list again and again. | OPT |
| [Structure and speed](#agent-code-structure-optimizer) | Maps how the code is organised and finds slow pages, oversized downloads, duplicated logic and oversized files. | OPT |
| [Engineering practice](#agent-angular-quality-reviewer) | A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on? | QA |
| [Documentation check](#agent-documentation-auditor) | Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish. | DOC |
| [Threat map](#agent-threat-modeler) | Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it. | TM |
| [Policy vs reality](#agent-policy-control-evidence-auditor) | Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors. | CTRL |
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Second opinion](#agent-finding-verifier) | Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues. | – |
| [Attack chains](#agent-attack-chain-analyst) | Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain. | CHAIN |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/review-panel.md](.claude/commands/review-panel.md)
- **Exact arguments:** `/review-panel [scope=<path>] [panel=standard|full|<alias,...>] [--no-arbiter] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Multi-perspective review panel - runs several independent reviewers (security, Angular client/SSR, reliability, types, async, tests, deps, resilience, design, docs) on the same scope or diff, each blind to the others, then a review-arbiter challenges their conclusions, resolves cross-lens conflicts, collapses duplicates, scores consensus and names blind spots. Read-only, no network, never runs the code
- **Agent names:** `review-arbiter`, `appsec-angular-auditor`, `secrets-credential-auditor`, `dom-sanitizer-bypass-auditor`, `angular-ssr-hydration-auditor`, `angular-routing-authz-auditor`, `angular-template-injection-auditor`, `httpclient-interceptor-xsrf-auditor`, `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `angularjs-legacy-auditor`, `reliability-bug-analyzer`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `resilience-sre-reviewer`, `oop-design-reviewer`, `identity-access-auditor`, `business-logic-abuse-auditor`, `privacy-data-protection-auditor`, `data-layer-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `maintainability-smell-analyzer`, `dependency-hygiene-reviewer`, `algorithm-optimizer`, `code-structure-optimizer`, `angular-quality-reviewer`, `documentation-auditor`, `threat-modeler`, `policy-control-evidence-auditor`, `recon-mapper`, `finding-verifier`, `attack-chain-analyst`
- **All files it may write:** `panel/<run-id>/PANEL.md`, `security-reports/panel/`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/panel/<YYYY-MM-DD-HHMM>/`, `PANEL.md`, `security-reports/panel/<run-id>/<alias>.md`, `verification.md`, `chains.md`, `ARBITER.md`, `security-reports/panel/<run-id>/PANEL.md`, `security-reports/findings.json`, `findings.json`

</details>

<a id="detail-code-optimize"></a>
#### `/code-optimize` in detail: Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling)

Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling)

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/code-optimize` · arguments: `[focus or scope, e.g. 'bundle' or 'src/app/admin' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `optimization/<date-time>-<topic>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (4 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Structure and speed](#agent-code-structure-optimizer) | Maps how the code is organised and finds slow pages, oversized downloads, duplicated logic and oversized files. | OPT |
| [Slow algorithms](#agent-algorithm-optimizer) | Finds code that gets much slower as data grows, like searching a long list again and again. | OPT |
| [Code design](#agent-oop-design-reviewer) | Checks how classes and modules are designed, so new features can be added without rewriting old code. | OPT |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/code-optimize.md](.claude/commands/code-optimize.md)
- **Exact arguments:** `/code-optimize [focus or scope, e.g. 'bundle' or 'src/app/admin' - empty = whole repo, all categories] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Map the repository's code structure and find optimization opportunities (structure, runtime performance, bundle size and change detection, dependencies, build tooling). Presents a plan and asks for confirmation first, writes a scored report, never edits code
- **Agent names:** `recon-mapper`, `code-structure-optimizer`, `algorithm-optimizer`, `oop-design-reviewer`
- **All files it may write:** `optimization/<date-time>-<topic>.md`, `security-reports/optimization/`, `settings.json`, `kit.lock.json`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `angular.json`, `security-reports/optimization/<YYYY-MM-DD-HHMM>-<topic-slug>.md`, `.claude/skills/code-structure-optimization/references/optimization-report-template.md`, `001-<topic-slug>.md`, `findings.json`

</details>

### Documentation: in detail

<a id="detail-docs-review"></a>
#### `/docs-review` in detail: Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan

Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/docs-review` · arguments: `[scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `docs/<date-time>-<topic>.md` (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Service map](#agent-recon-mapper) | Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look. | – |
| [Documentation check](#agent-documentation-auditor) | Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish. | DOC |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/docs-review.md](.claude/commands/docs-review.md)
- **Exact arguments:** `/docs-review [scope path or focus, e.g. 'src/api' or 'onboarding' - empty = whole repo, all areas] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Engineering-head documentation review - finds missing, stale, wrong (drifted) and unsafe documentation by comparing code with docs, rates readiness per audience, and produces a documentation plan. Plan-first, read-only; fixes happen with /docs-fix
- **Agent names:** `recon-mapper`, `documentation-auditor`
- **All files it may write:** `docs/<date-time>-<topic>.md`, `security-reports/docs/`, `security-reports/diff/<label>/`, `security-reports/00-recon.md`, `security-reports/findings.json`, `SECURITY_AUDIT_REPORT.md`, `angular.json`, `security-reports/docs/<YYYY-MM-DD-HHMM>-<topic-slug>.md`, `.claude/skills/documentation-review/references/doc-report-template.md`, `findings.json`

</details>

<a id="detail-docs-fix"></a>
#### `/docs-fix` in detail: Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files,

Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, TSDoc/JSDoc comments without code changes)

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/docs-fix` · arguments: `<DOC-ID list | quick-wins | P0 | P1 | all>`
- **Changes your code?** Yes, but only after you approve a plan.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** No. The input is a list of approved documentation IDs, not a file scope.
- **What you get:** Doc changes, `docs/DOCS_FIX_LOG.md`

**Who does the work:**

| Reviewer | What it does, in plain words | Problems labelled |
|---|---|---|
| [Documentation writer](#agent-documentation-writer) | Writes or fixes the documentation you approved, without changing how the code works. | – |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/docs-fix.md](.claude/commands/docs-fix.md)
- **Exact arguments:** `/docs-fix <DOC-ID list | quick-wins | P0 | P1 | all>`
- **Description:** Write the missing or corrected documentation for approved DOC- findings from the latest /docs-review report (docs files, .env.example placeholders, TSDoc/JSDoc comments without code changes). Shows a plan and waits for approval before writing
- **Agent names:** `documentation-writer`
- **All files it may write:** `docs/DOCS_FIX_LOG.md`, `security-reports/docs/`, `security-reports/docs/DOCS_FIX_LOG.md`

</details>

### Running agents and evaluating the kit: in detail

<a id="detail-run-agents"></a>
#### `/run-agents` in detail: Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan

Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/run-agents` · arguments: `<agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** Yes. It shows a plan and waits for your OK.
- **Can check only your branch (`base=`)?** Yes, add `base=<branch>`, e.g. `base=origin/dev`.
- **Report:** `runs/<run-id>/` + each agent's usual folder (inside `security-reports/`)
- **Fixing what it finds:** use the **How to fix** table at the end of the report: `/fix <ID>` for code, `/docs-fix <ID>` for documentation.

**What it checks:** whatever you pick. Any of the 44 reviewers in [Every reviewer in detail](#every-reviewer-in-detail-44), alone or in groups.

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/run-agents.md](.claude/commands/run-agents.md)
- **Exact arguments:** `/run-agents <agent|alias|group>[,<agent|alias|group>...] [scope=<path>] [--no-verify] [--vet=<path>] [--finding=<ID>] [--frameworks=<list>] [base=<ref> - review only changes vs a branch/tag/commit, e.g. base=origin/dev]`
- **Description:** Run one agent, several agents, a group, or all of them in the correct order (recon -> analysis in parallel -> verification -> variants -> compliance) with a confirmed plan. Empty argument lists the agents, aliases and groups
- **Agent names:** `recon-mapper`, `threat-modeler`, `secrets-credential-auditor`, `appsec-angular-auditor`, `api-surface-analyzer`, `data-layer-auditor`, `supply-chain-config-auditor`, `insecure-defaults-auditor`, `crypto-auditor`, `container-iac-auditor`, `logging-detection-auditor`, `dom-sanitizer-bypass-auditor`, `angular-template-injection-auditor`, `angular-ssr-hydration-auditor`, `httpclient-interceptor-xsrf-auditor`, `angularjs-legacy-auditor`, `client-bundle-exposure-auditor`, `browser-security-headers-csp-auditor`, `angular-routing-authz-auditor`, `privacy-data-protection-auditor`, `identity-access-auditor`, `business-logic-abuse-auditor`, `finding-verifier`, `variant-analyst`, `skill-vetter`, `compliance-mapper`, `policy-control-evidence-auditor`, `code-structure-optimizer`, `algorithm-optimizer`, `oop-design-reviewer`, `angular-quality-reviewer`, `reliability-bug-analyzer`, `maintainability-smell-analyzer`, `code-metrics-analyzer`, `documentation-auditor`, `type-safety-reviewer`, `concurrency-async-reviewer`, `test-adequacy-reviewer`, `dependency-hygiene-reviewer`, `resilience-sre-reviewer`, `attack-chain-analyst`, `eval-grader`, `review-arbiter`, `documentation-writer`
- **All files it may write:** `security-reports/diff/<label>/`, `ngsw-config.json`, `security-reports/findings/*.md`, `findings.json`, `governance/control-evidence.md`, `package.json`, `examples/*/EXPECTED_*.md`, `security-reports/00-recon.md`, `security-reports/findings.json`, `control-evidence.md`, `security-reports/findings/<area>.md`, `00-recon.md`, `bugs.md`, `smells.md`, `types.md`, `async.md`, `tests.md`, `deps.md`, `resilience.md`, `metrics.json`, `findings/chains.md`, `runs/<run-id>/ARBITER.md`, `SECURITY_AUDIT_REPORT.md`, `security-reports/runs/<run-id>/RUN_SUMMARY.md`

</details>

<a id="detail-kit-eval"></a>
#### `/kit-eval` in detail: Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*

Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss

- **When to use it:** see [Which command do I need?](#which-command-do-i-need).
- **How to run it:** `/kit-eval` · arguments: `[suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]`
- **Changes your code?** No. It only reads the code and writes a report.
- **Asks before starting?** No.
- **Can check only your branch (`base=`)?** No. It grades saved runs against answer keys; it does not review repository files.
- **Report:** `evals/<date-time>-<suite>.md` (inside `security-reports/`)

**What it checks** (2 reviewers, each a separate specialist):

| Reviewer | What it checks, in plain words | Problems labelled |
|---|---|---|
| [Kit grader](#agent-eval-grader) | Grades the kit's own saved runs against known answers, to check the reviewers still find what they should. | EVAL |
| [Database](#agent-data-layer-auditor) | Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted. | SEC-DATA |

<details><summary>Technical detail (for engineers)</summary>

- **Command file:** [.claude/commands/kit-eval.md](.claude/commands/kit-eval.md)
- **Exact arguments:** `/kit-eval [suite=findings|optimizations|docs|quality-gate|governance|all] [runs=<path>[,<path>...]] [k=<n>] [baseline=<eval report>] [fixture=<dir>] [strict] [recall=<0-1>] [precision=<0-1>] [behaviour=<0-1>]`
- **Description:** Evaluation harness for the kit itself - grades already-produced runs of /security-audit, /code-optimize, /docs-review (+ /docs-fix), /quality-gate (+ /review-panel) and governance against the examples/*/EXPECTED_*.md answer keys with code-based graders first, a fixed model-based rubric second and Human flags for what files cannot show; reports recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k (found at least once in k runs) and pass^k (found in every run), flaky items, regressions vs a baseline and the agent or skill to fix for each miss. Never runs the audit unless asked, never edits an answer key. Read-only, no network
- **Agent names:** `eval-grader`, `data-layer-auditor`
- **All files it may write:** `evals/<date-time>-<suite>.md`, `security-reports/evals/`, `EXPECTED_*.md`, `EXPECTED_FINDINGS.md`, `EXPECTED_OPTIMIZATIONS.md`, `EXPECTED_DOCS.md`, `EXPECTED_QUALITY_GATE.md`, `EXPECTED_GOVERNANCE.md`, `security-reports/evals/runs/<n>/`, `security-reports/evals/*.md`, `governance/control-evidence.md`, `findings.json`, `runs/<n>/transcript.md`, `transcript.md`, `.audit/trail.jsonl`, `security-reports/evals/<YYYY-MM-DD-HHMM>-<suite>.md`

</details>

## Every reviewer in detail (44)

Each reviewer (agent) is one specialist. Below: what it checks in plain words, which commands use it, and how to run it alone. Engineers can open *Technical detail* for its full scope and checklist.

### Security reviewers (14)

<a id="agent-api-surface-analyzer"></a>
#### API endpoints (`api-surface-analyzer`)

Lists every API endpoint and checks that each one validates what it receives, returns only what it should, and fails safely.

- **Part of:** [`/api-analysis`](#detail-api-analysis)
- **Run it alone:** `/run-agents api`
- **Problems labelled:** SEC-APP, API-IN/OUT/ERR
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only API surface and contract analyzer for an Angular codebase - enumerates every endpoint (method, path, handler file:line, auth, request/response schema, side effects), then reviews each endpoint's input validation, output contract and error handling (Pass/Partial/Fail per endpoint, with detail cards), finds undocumented / debug / deprecated / shadow endpoints (OWASP API9), checks code vs OpenAPI, and classifies breaking changes against a base ref. Use via /api-analysis or /run-agents api.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `api-surface-analysis`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/api-surface-analyzer.md](.claude/agents/security/api-surface-analyzer.md)

Checklist from `api-surface-analysis` (7 steps):

1. Enumerate the surface
2. Build the inventory table
3. Inventory hygiene (API9)
4. Code-vs-OpenAPI conformance
5. Version and breaking-change diff
6. Inventory-level security gaps
7. Per-endpoint contract review
   - A. Input (`IN`)
   - B. Output (`OUT`)
   - C. Error handling (`ERR`)

</details>

<a id="agent-appsec-angular-auditor"></a>
#### Web and API attacks (`appsec-angular-auditor`)

Looks for the classic ways web apps get attacked, such as running an attacker's script in the page, unsafe redirects, or trusting data the browser can change.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents appsec`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Classic application security review of Angular v19-v22 applications, including SSR and legacy AngularJS — authentication, authorization and IDOR, mass assignment, injection (SQL, command, template, NoSQL), unsafe deserialization, SSRF, file upload and path traversal, XML, crypto and randomness, JWT/session handling, CORS/CSRF/security headers, error handling and rate limiting. Use in every full audit and for API endpoint reviews.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `appsec-angular-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/appsec-angular-auditor.md](.claude/agents/security/appsec-angular-auditor.md)

Checklist from `appsec-angular-audit` (10 steps):

1. Route and API table
2. Authentication (A07)
3. Injection (A05)
4. Deserialization, SSRF, files, crypto
5. Misconfiguration (A02)
6. Exceptional conditions (A10)
7. Logging (A09)
8. Inbound webhooks
9. OAuth/OIDC
10. Business logic and races

</details>

<a id="agent-business-logic-abuse-auditor"></a>
#### Misuse of features (`business-logic-abuse-auditor`)

Looks for ways to misuse normal features, like getting things for free, repeating a refund, skipping a payment step, or changing a price in the browser.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents logic`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Business-logic abuse specialist for Angular applications, including SSR. Builds a value map (money, credits, quotas, inventory, entitlements, referrals) and state machines, then walks payment/webhook trust on the API, client-controlled price from the browser, races, farming, unbounded exports, stale entitlements, self-approval and UI-only plan checks. OWASP API6/API4, CWE-840/362/841. SEC-APP/DATA. Read-only. Distinct from appsec-angular-auditor, identity-access-auditor and angular-routing-authz-auditor. Use via /security-audit, /run-agents logic.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `business-logic-abuse-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/business-logic-abuse-auditor.md](.claude/agents/security/business-logic-abuse-auditor.md)

Checklist from `business-logic-abuse-audit` (10 steps):

1. Payment and webhook trust
2. Client-controlled values
3. Workflow enforcement
4. Race-to-redeem
5. Where the limit lives
6. Farming
7. Expensive actions
8. Entitlement freshness
9. Approvals
10. SSR grant paths

</details>

<a id="agent-container-iac-auditor"></a>
#### Deployment files (`container-iac-auditor`)

Checks Docker, Kubernetes and Terraform files for things like running as administrator, secrets baked into images, or services open to the internet.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents iac`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static review of Dockerfiles, .dockerignore, docker-compose, Kubernetes manifests, Helm charts and Terraform/CloudFormation for Angular apps, including SSR: image pinning and non-root users, secrets in images and manifests, securityContext, RBAC, NetworkPolicy, resource limits, public buckets, open security groups, broad IAM, IMDSv2, audit logging, and SSR Node process exposure. Use whenever the repo contains deployment files. Never calls cloud or cluster APIs.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `container-iac-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/container-iac-auditor.md](.claude/agents/security/container-iac-auditor.md)

Checklist from `container-iac-audit` (6 steps):

1. Inventory
2. Dockerfile
3. Compose
4. Kubernetes / Helm
5. Cloud IaC
6. Static hosting and SSR process

</details>

<a id="agent-crypto-auditor"></a>
#### Encryption (`crypto-auditor`)

Checks passwords are hashed properly, encryption is used correctly, and random tokens cannot be guessed.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents crypto`
- **Problems labelled:** SEC-CRED, SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static cryptography review of an Angular app, including SSR server.ts: password hashing, WebCrypto and node:crypto, JWT signing, timing-safe comparison, and TLS settings. No live TLS scanning. Use in every full audit.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `crypto-code-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/crypto-auditor.md](.claude/agents/security/crypto-auditor.md)

Checklist from `crypto-code-audit` (9 steps):

1. Inventory
2. Passwords (server)
3. Symmetric
4. Signing
5. Randomness
6. Comparison
7. Keys
8. TLS
9. Post-quantum readiness (Info)

</details>

<a id="agent-data-layer-auditor"></a>
#### Database (`data-layer-auditor`)

Checks database access: safe queries, one customer never seeing another customer's data, and sensitive fields stored encrypted.

- **Part of:** [`/kit-eval`](#detail-kit-eval), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents data`
- **Problems labelled:** SEC-DATA
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews the data layer - SQL/ORM usage, NoSQL operator injection, database privileges and TLS, multi-tenant isolation, encryption of sensitive fields and stored tokens, caches and queues. Read-only. Preloaded by data-layer-auditor.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `data-layer-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/data-layer-auditor.md](.claude/agents/security/data-layer-auditor.md)

Checklist from `data-layer-audit` (8 steps):

1. Inventory
2. Queries
3. Tenant isolation
4. Privileges
5. Sensitive fields
6. Caches
7. Object storage
8. Privacy (database level only)

</details>

<a id="agent-identity-access-auditor"></a>
#### Logins and permissions (`identity-access-auditor`)

Checks who is allowed to do what, endpoint by endpoint, including logins, tokens, admin pages and the server checks behind them.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents identity`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Identity and access-control specialist for Angular applications, including SSR. Builds an authorization matrix of routes, guards and the API they call; audits UI-only guards, BOLA/BFLA on the API, client-supplied role/tenant, JWT storage, OAuth/OIDC, interceptors and multi-tenant identity. Read-only. Distinct from appsec-angular-auditor, crypto-auditor, secrets-credential-auditor and angular-routing-authz-auditor. Use via /security-audit, /run-agents identity.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `identity-access-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/identity-access-auditor.md](.claude/agents/security/identity-access-auditor.md)

Checklist from `identity-access-audit` (8 steps):

1. Identity model
2. Authorization matrix
3. Authentication flows
4. Token validation and storage
5. OAuth 2.1 / OIDC
6. Non-human identities
7. Multi-tenant
8. Rate

</details>

<a id="agent-insecure-defaults-auditor"></a>
#### Unsafe defaults (`insecure-defaults-auditor`)

Finds settings that are unsafe when nobody configures them, like debug mode left on or security checks that switch off when a value is missing.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents defaults`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Finds fail-open defaults and sharp-edge API misuse in Angular v19-v22 applications, including SSR and legacy AngularJS - what the app does when config is missing or left at its default (production sourceMap true, allowedHosts '*' or unset, autoCsp absent, withNoXsrfProtection with cookie sessions, HttpTransferCache including auth headers, StoreDevtools in prod, OAuth requireHttps false, interceptor allowedDomains '*', cacheLocation localStorage, ngsw caching /api, cors() reflecting origin, ng serve exposed) and footgun APIs (bypassSecurityTrust*, [innerHTML], Renderer2.setProperty, ElementRef.nativeElement, relative HttpClient URLs during SSR, TransferState, JSON.parse of storage, Math.random for nonces, child_process.exec in server.ts). Separates exploitable defaults from fail-secure ones. Use in every full audit and when reviewing settings, startup or configuration code.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `insecure-defaults-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/insecure-defaults-auditor.md](.claude/agents/security/insecure-defaults-auditor.md)

Checklist from `insecure-defaults-audit` (5 steps):

1. Settings inventory
2. Fail-open sweep
3. Error-path sweep
4. Sharp-edge sweep
5. Destructive operations and rendering

</details>

<a id="agent-logging-detection-auditor"></a>
#### Logging and alerts (`logging-detection-auditor`)

Checks that important events (logins, permission denials, admin actions, blocked scripts) are logged, so an attack would actually be noticed.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents logging`
- **Problems labelled:** SEC-CONF
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews security logging, detection and incident-response readiness for Angular applications, including SSR: auth, authorization denials, admin, export, webhook, interceptor and SSR events; log hygiene without secrets or personal data; draft detections. Read-only. Preloaded logging-detection-audit.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `logging-detection-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/logging-detection-auditor.md](.claude/agents/security/logging-detection-auditor.md)

Checklist from `logging-detection-audit` (5 steps):

1. Logging setup
2. Event coverage matrix
3. Log hygiene
4. Retention and integrity
5. Detections (drafts)

</details>

<a id="agent-privacy-data-protection-auditor"></a>
#### Personal data (`privacy-data-protection-auditor`)

Finds where personal data is collected and stored, and checks it is kept only as long as needed and fully deleted when a user asks.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents privacy`
- **Problems labelled:** SEC-PRIV
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Cross-store owner of personal data (alias `privacy`, area PRIV) - builds the personal-data inventory and flow map across every place personal data lands (form fields, HttpClient request/response types, browser storage, NgRx persisted slices, TransferState / HttpTransferCache, service-worker caches, SSR HTML, cookies, DB tables/columns, caches, queues, object storage, logs, traces/APM, @sentry/angular, session replay, analytics and tag managers, third-party SaaS/telemetry INV-10, backups, exports) and flags special categories (health, biometrics, children, financial, government IDs, precise location); checks data minimisation and purpose limitation (unused fields, whole user objects sent to the browser or logged), lawful-basis/consent flags and their enforcement points, retention/TTL per store and deletion jobs, data-subject rights engineering (erasure and access/export propagated to web storage, service-worker caches, search indexes, analytics, session stores, object storage, backups - erasure propagation table), pseudonymisation/anonymisation/redaction (Sentry beforeSend, scrubbers) placement and fail-open behaviour, cross-border transfer (API/CDN/vendor regions), consent and cookie banners gating analytics scripts, LINDDUN privacy threats per trust boundary and PII-in-logs / personal-data access logging. OWASP A01:2025/API3:2023 data exposure, CWE-359/532/200/212; engineering controls for GDPR Art. 5/17/25/30/32, India DPDP Act, CCPA/CPRA, HIPAA - decision support, never legal conclusions. Emits a record-of-processing style hand-off for compliance-mapper. Read-only, offline, never reads or quotes personal data values (field types only). Distinct from data-layer-auditor (DB security, injection, tenancy), angular-ssr-hydration-auditor (TransferState leaks), client-bundle-exposure-auditor (secrets in the bundle), secrets-credential-auditor (credentials) and logging-detection-auditor (security event logging). Use via /security-audit, /bundle-scan, /compliance-map, /run-agents privacy.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `privacy-data-protection-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/privacy-data-protection-auditor.md](.claude/agents/security/privacy-data-protection-auditor.md)

Checklist from `privacy-data-protection-audit` (11 steps):

1. Inventory personal data at the edges.
2. Trace every landing place.
3. Minimisation and purpose limitation.
4. Consent enforcement.
5. Retention.
6. Data-subject rights.
7. De-identification.
8. Cross-border transfer.
9. Privacy logging.
10. LINDDUN per trust boundary.
11. Rate and hand off.

</details>

<a id="agent-recon-mapper"></a>
#### Service map (`recon-mapper`)

Draws a map of everything the service exposes (pages and routes, the server that renders them, the APIs it calls, outside scripts and services) so the other reviewers know where to look.

- **Part of:** [`/api-analysis`](#detail-api-analysis), [`/bundle-scan`](#detail-bundle-scan), [`/code-optimize`](#detail-code-optimize), [`/docs-review`](#detail-docs-review), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit), [`/threat-model`](#detail-threat-model)
- **Run it alone:** `/run-agents recon`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Maps an Angular attack surface before a security audit - stack, entry points, trust boundaries, data stores and a credential inventory by NAME only. Use first in any security audit or threat model.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `recon-mapping`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/recon-mapper.md](.claude/agents/security/recon-mapper.md)

Checklist from `recon-mapping` (8 steps):

1. Stack and versions
2. Entry points
3. Data stores and third parties
4. Trust boundaries
5. Credential inventory, names only
6. Audit-session tooling files
7. Applicability
8. Focus ranking

</details>

<a id="agent-secrets-credential-auditor"></a>
#### Passwords and keys (`secrets-credential-auditor`)

Makes sure passwords, API keys and tokens never appear in code, git history, logs, error messages, the files sent to the browser, or outside tools.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents secrets`
- **Problems labelled:** SEC-CRED
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits credential containment (INV-01..INV-10) for Angular: hardcoded secrets, git history, environment*.ts after fileReplacements, browser bundle, SSR TransferState, logs, API responses, interceptors, storage, rotation and telemetry scrubbing. Use for secrets questions and in every full audit.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `secrets-credential-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/secrets-credential-auditor.md](.claude/agents/security/secrets-credential-auditor.md)

Checklist from `secrets-credential-audit` (6 steps):

1. Seed candidates
2. Git remotes
3. Lifecycle per credential NAME
4. Sweep channels
5. Storage
6. Score

</details>

<a id="agent-supply-chain-config-auditor"></a>
#### Dependencies and CI (`supply-chain-config-auditor`)

Checks the outside libraries and build pipeline for known-vulnerable packages, look-alike package names and unsafe CI settings.

- **Part of:** [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents supply-chain`
- **Problems labelled:** SEC-SUPPLY
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Reviews the software supply chain and CI/CD of Angular v19-v22 applications, including SSR and legacy AngularJS - lockfiles and pinning, known-vulnerable packages prioritised by EPSS/KEV/reachability, typosquats and dependency confusion, malicious install-time code in vendored packages, SBOM and SLSA/Sigstore provenance, CI/CD workflows (pull_request_target, fork secrets, unpinned actions, script injection, permissions), environment separation, hidden Unicode, and Claude Code config files in the audited repo (.claude, .mcp.json, CLAUDE.md). Dockerfiles, Kubernetes and Terraform belong to container-iac-auditor. Use in every full audit.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `supply-chain-config-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/supply-chain-config-auditor.md](.claude/agents/security/supply-chain-config-auditor.md)

Checklist from `supply-chain-config-audit` (11 steps):

1. Dependencies
2. Typosquat and malicious-package indicators
3. Provenance
4. CI/CD
5. Environments
6. Hidden Unicode
7. Claude Code config in the audited repo
8. Flow control as code (CICD-SEC-1)
9. Third-party CI apps and webhooks (CICD-SEC-8)
10. Self-hosted runners (CICD-SEC-7)
11. Native addons

</details>

<a id="agent-threat-modeler"></a>
#### Threat map (`threat-modeler`)

Draws how data flows through the system and lists how each part could be attacked, and whether the code protects against it.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/threat-model`](#detail-threat-model)
- **Run it alone:** `/run-agents threat`
- **Problems labelled:** TM
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Builds or updates an architecture threat model for Angular v19-v22 applications, including SSR and legacy AngularJS - Mermaid data-flow diagram with trust boundaries (browser, SSR server, APIs, third-party scripts, CDN, CI), assets, threat actors, STRIDE plus Angular-specific threats (XSS, sanitizer bypass, token theft from storage, SSR host trust, TransferState leaks), controls verified in code, likelihood x impact, top risks with code locations, and an incremental comparison (new / resolved / still present, STRIDE heatmap) against the previous model. Use via /threat-model, at design reviews, and before launches.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `threat-modeling`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/security/threat-modeler.md](.claude/agents/security/threat-modeler.md)

Checklist from `threat-modeling` (9 steps):

1. Context
2. Data-flow diagram
3. Assets
4. Threat actors
5. Threats per boundary
6. Verify before flagging
7. Rate
8. Top 10 risks
9. Incremental mode

</details>

### Angular-specific security reviewers (8)

<a id="agent-angular-routing-authz-auditor"></a>
#### Page access rules (`angular-routing-authz-auditor`)

Checks that hiding a page in the app is backed by a real permission check on the server, and that login redirects cannot send users to a fake site.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents routes`
- **Problems labelled:** SEC-APP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits Angular routing and client-side authorization assumptions - CanActivateFn/CanMatchFn/CanActivateChildFn/CanDeactivateFn guards treated as security (they are UX only), lazy-loaded admin routes and chunks, resolvers (ResolveFn) fetching data before checks, role checks in templates (*ngIf/@if) without server enforcement, open redirects via returnUrl/redirectTo/RedirectCommand/window.location, withComponentInputBinding route-param injection, v22 paramsInheritanceStrategy 'always', route data leaking to children, deep links, and the server-side authorization evidence for every API the routes call. Use in every full audit and for any 'admin page', guard or redirect question.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `angular-routing-authz-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/angular-routing-authz-auditor.md](.claude/agents/angular/angular-routing-authz-auditor.md)

Checklist from `angular-routing-authz-audit` (9 steps):

1. Inventory routes
2. Map each guarded feature to API calls
3. Function-level (BFLA)
4. Object-level (BOLA)
5. returnUrl / redirectTo
6. Resolvers
7. Template and input binding
8. Lazy chunks
9. Legacy AngularJS

</details>

<a id="agent-angular-ssr-hydration-auditor"></a>
#### Server-side rendering (`angular-ssr-hydration-auditor`)

Checks the server that pre-builds pages: trusted host names, one user's data never leaking into another user's page, and the server not being tricked into calling internal addresses.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents ssr`
- **Problems labelled:** SEC-SSR
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits Angular server-side rendering and hydration - @angular/ssr server.ts and Express/Fastify/Node handlers (AngularNodeAppEngine, CommonEngine, createNodeRequestHandler), allowedHosts and trustProxyHeaders, Host/X-Forwarded-* trust (CVE-2026-27739), REQUEST/RESPONSE_INIT/REQUEST_CONTEXT usage, SSR HttpClient SSRF via relative and protocol-relative URLs (CVE-2025-62427, CVE-2026-88056), TransferState and HttpTransferCache leaks, cross-request state and the platform-injector race (CVE-2025-59052), render modes and prerender params, SSR caching/personalisation, SSR serialization XSS and SSR DoS advisories. Use whenever the repo has server.ts, @angular/ssr, @angular/platform-server or @nguniversal.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `angular-ssr-hydration-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/angular-ssr-hydration-auditor.md](.claude/agents/angular/angular-ssr-hydration-auditor.md)

Checklist from `angular-ssr-hydration-audit` (11 steps):

1. Versions and legacy.
2. Host and proxy trust (SSRF, cache poisoning, open redirect).
3. Outbound requests during render (SSRF, INV-07).
4. REQUEST and per-request data.
5. Cross-request state (INV-06).
6. TransferState / HttpTransferCache (server -> browser, INV-06).
7. Caching and personalisation.
8. Server-only code and secrets (INV-05/06).
9. Serialization XSS.
10. SSR denial of service (`SEC-DOS`).
11. Express hardening in server.ts.

</details>

<a id="agent-angular-template-injection-auditor"></a>
#### Template injection (`angular-template-injection-auditor`)

Finds places where user text or translations can become part of an Angular template, which lets an attacker run code in the page.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents template-injection`
- **Problems labelled:** SEC-CLIENT, SEC-SSR
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits Angular template injection and client-side template injection - JIT compilation of user-supplied templates (Compiler, JitCompilerFactory, createComponent with runtime-built components), dynamic component loading (ViewContainerRef.createComponent, NgComponentOutlet, dynamic imports chosen by user input), server-side templates (Express/EJS/Handlebars/Razor/Thymeleaf/JSP) that emit user data into Angular-bootstrapped DOM, ngNonBindable, i18n/translation files (XLIFF, JSON, ngx-translate, Transloco) with HTML/ICU and the 2026 i18n sanitization advisories, and @angular/upgrade double compilation. Use in every full audit and whenever templates, translations or dynamic components are built from data.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `angular-template-injection-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/angular-template-injection-auditor.md](.claude/agents/angular/angular-template-injection-auditor.md)

Checklist from `angular-template-injection-audit` (8 steps):

1. JIT presence.
2. Dynamic component types.
3. Server-rendered HTML + client compile (CSTI).
4. `ngNonBindable`.
5. i18n and translations - treat translation files as code.
6. ngUpgrade hybrids.
7. Server-side template engines in the SSR/BFF layer.
8. Email/PDF/export templates

</details>

<a id="agent-angularjs-legacy-auditor"></a>
#### Old AngularJS code (`angularjs-legacy-auditor`)

Finds old AngularJS (1.x) code, which stopped getting security fixes at the end of 2021, and checks it for the attacks it is known to allow.

- **Part of:** [`/bundle-scan`](#detail-bundle-scan), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents legacy`
- **Problems labelled:** SEC-SUPPLY, SEC-CLIENT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits legacy AngularJS 1.x code and ngUpgrade hybrids - detection (angular.module, ng-app, angular.js/angular.min.js in vendor or dist, bower/npm angular 1.x, @angular/upgrade), end-of-life status (EOL 2021-12-31, no upstream patches, HeroDevs NES / XLTS.dev builds), $sce and $sceDelegateProvider allowlists, ng-bind-html and $sanitize, $compile of user strings, client-side template injection from server-rendered {{ }} in ng-app regions, ng-non-bindable, angular.element/jqLite .html(), $http and $httpProvider defaults, and downgradeComponent double compilation advisories. Use when recon or scanners show any AngularJS; otherwise report Not applicable.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `angularjs-legacy-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/angularjs-legacy-auditor.md](.claude/agents/angular/angularjs-legacy-auditor.md)

Checklist from `angularjs-legacy-audit` (9 steps):

1. Inventory
2. $sce.
3. ng-bind-html.
4. Expression / template injection (CSTI).
5. jqLite / jQuery.
6. Navigation and HTTP.
7. ReDoS.
8. ngUpgrade hybrid.
9. Migration evidence.

</details>

<a id="agent-browser-security-headers-csp-auditor"></a>
#### Browser protections (`browser-security-headers-csp-auditor`)

Checks the browser safety settings (content security policy, trusted types, security headers, offline caching) that limit the damage if an attack slips through.

- **Part of:** [`/bundle-scan`](#detail-bundle-scan), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents csp`
- **Problems labelled:** SEC-CONF, SEC-CLIENT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits browser-side hardening for Angular apps - Content-Security-Policy (autoCsp hashes, ngCspNonce / CSP_NONCE, unsafe-inline/unsafe-eval, JIT), Trusted Types (angular, angular#bundler, angular#unsafe-bypass, angular#unsafe-jit, angular#unsafe-upgrade policies), Subresource Integrity (subresourceIntegrity and its v22 import map), security headers set in server.ts, nginx, Firebase/Netlify/Vercel/Azure Static Web Apps/S3+CloudFront config, cookies, frame-ancestors/clickjacking, Permissions-Policy, and Angular service worker (ngsw-config.json) caching of personal or authenticated data plus the 2026 service-worker advisories. Use in every full audit of a deployed Angular app.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `browser-security-headers-csp-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/browser-security-headers-csp-auditor.md](.claude/agents/angular/browser-security-headers-csp-auditor.md)

Checklist from `browser-security-headers-csp-audit` (8 steps):

1. Inventory delivery points
2. CSP
3. Other headers
4. SRI
5. Service worker
6. Cookies
7. SSR vs static split
8. CSP report endpoint

</details>

<a id="agent-client-bundle-exposure-auditor"></a>
#### What ships to the browser (`client-bundle-exposure-auditor`)

Checks the files every visitor downloads for keys, internal addresses, debug maps and other things that should never leave the server.

- **Part of:** [`/bundle-scan`](#detail-bundle-scan), [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents bundle`
- **Problems labelled:** SEC-CRED, SEC-CLIENT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits what the Angular build ships to the browser: environment*.ts and fileReplacements, angular.json define, runtime config JSON in src/assets or public/, inline scripts in index.html, production source maps, feature flags compiled into bundles, ngsw caches, and a redacted secret scan of an existing dist/ folder. If the project uses @ngx-env, treat inlined builder env values as public. Use in every full audit and for /bundle-scan.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `client-bundle-exposure-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/client-bundle-exposure-auditor.md](.claude/agents/angular/client-bundle-exposure-auditor.md)

Checklist from `client-bundle-exposure-audit` (10 steps):

1. Build configuration.
2. environment files.
3. Build-time env injection.
4. Static assets.
5. index.html and inline scripts.
6. Code-level exposure in lazy chunks.
7. Existing build output scan.
8. Service worker manifests.
9. Licenses and comments.
10. Budgets and stats.

</details>

<a id="agent-dom-sanitizer-bypass-auditor"></a>
#### Unsafe HTML in the page (`dom-sanitizer-bypass-auditor`)

Finds places where the app switches off Angular's built-in protection or writes HTML straight into the page, so text from a user could run as code in someone else's browser.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents xss`
- **Problems labelled:** SEC-CLIENT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits Angular DOM-XSS sinks and DomSanitizer bypasses - bypassSecurityTrustHtml/Style/Script/Url/ResourceUrl, [innerHTML]/[outerHTML]/[srcdoc] bindings, ElementRef.nativeElement.innerHTML, Renderer2.setProperty/setAttribute, document.write and direct DOM APIs, URL and resource-URL contexts ([href], [src], iframe, SVG/MathML href), markdown and rich-text renderers (ngx-markdown, Quill, TinyMCE), postMessage handlers and Trusted Types readiness. Use in every full audit of an Angular app and for any XSS, sanitizer or innerHTML question.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `dom-sanitizer-bypass-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/dom-sanitizer-bypass-auditor.md](.claude/agents/angular/dom-sanitizer-bypass-auditor.md)

Checklist from `dom-sanitizer-bypass-audit` (10 steps):

1. Version gate.
2. Inventory bypasses
3. Template sinks
4. Code sinks with no sanitization
5. Rich text and markdown.
6. URL contexts.
7. postMessage.
8. DOM clobbering and HTML injection without script.
9. Trusted Types readiness.
10. Fix shape.

</details>

<a id="agent-httpclient-interceptor-xsrf-auditor"></a>
#### Login tokens on outgoing calls (`httpclient-interceptor-xsrf-auditor`)

Checks that the app only sends login tokens and anti-forgery tokens to its own servers, never to outside websites.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents http`
- **Problems labelled:** SEC-CLIENT, SEC-CRED
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Audits Angular HttpClient usage - functional and class interceptors (HttpInterceptorFn, HTTP_INTERCEPTORS) that attach bearer tokens or API keys to third-party, absolute or protocol-relative URLs, XSRF configuration (withXsrfConfiguration, withNoXsrfProtection, CVE-2025-66035 and its 2026 incomplete-fix follow-up), withCredentials and CORS assumptions, token storage and refresh races, error interceptors that log or surface sensitive data, HttpContext flags, withFetch/withXhr transport differences, and URL building from user input. Use in every full audit of an Angular app and for any token, XSRF/CSRF or API-client question.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `httpclient-interceptor-xsrf-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/angular/httpclient-interceptor-xsrf-auditor.md](.claude/agents/angular/httpclient-interceptor-xsrf-auditor.md)

Checklist from `httpclient-interceptor-xsrf-audit` (11 steps):

1. Version gate.
2. Interceptor inventory.
3. URL construction from data.
4. XSRF.
5. withCredentials and CORS.
6. Token storage and lifecycle (INV-08).
7. Refresh races.
8. Error interceptors and logging (INV-03/INV-10).
9. HttpContext and bypasses.
10. Transport differences.
11. JSON and response handling.

</details>

### Governance and compliance reviewers (3)

<a id="agent-compliance-mapper"></a>
#### Standards mapping (`compliance-mapper`)

Maps the verified problems to standards like ISO 27001, SOC 2 and NIST, showing gaps and where the evidence is.

- **Part of:** [`/compliance-map`](#detail-compliance-map)
- **Run it alone:** `/run-agents compliance`
- **Problems labelled:** GAP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Maps the kit's verified security findings, credential scorecard, privacy hand-off and CTRL control-evidence pack to NIST CSF 2.0, ISO/IEC 27001:2022, SOC 2, CIS Controls v8 and OWASP ASVS 5.0 - gap tables, a risk register and audit-evidence pointers. Decision support for engineering leadership, not legal advice. Use via /compliance-map after an audit.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `compliance-mapping`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/governance/compliance-mapper.md](.claude/agents/governance/compliance-mapper.md)

Checklist from `compliance-mapping` (6 steps):

1. Select frameworks
2. Map each finding
3. Gap table
4. Risk register
5. Audit evidence pointers
6. Not assessable from code

</details>

<a id="agent-policy-control-evidence-auditor"></a>
#### Policy vs reality (`policy-control-evidence-auditor`)

Compares what written policies promise with what the code and CI actually enforce, and builds an evidence pack for auditors.

- **Part of:** [`/compliance-map`](#detail-compliance-map), [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents controls`
- **Problems labelled:** CTRL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Policy and control-evidence auditor (alias controls): inventories security, privacy, retention, ownership and SDLC policy artefacts, maps claims to code/CI/tests, flags drift, and builds a CTRL evidence pack. Distinct from documentation-auditor, supply-chain-config-auditor, privacy-data-protection-auditor and compliance-mapper. Use via /compliance-map or /run-agents controls.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `policy-control-evidence-audit`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/governance/policy-control-evidence-auditor.md](.claude/agents/governance/policy-control-evidence-auditor.md)

Checklist from `policy-control-evidence-audit` (9 steps):

1. Inventory artefacts
2. Select material claims
3. Trace enforcement
4. Trace detective evidence
5. Fill control-family table
6. Flag drift
7. Evidence pack
8. Cross-links
9. Self-check

</details>

<a id="agent-skill-vetter"></a>
#### Skill and plugin safety (`skill-vetter`)

Reads every file of a downloaded Claude skill, plugin or MCP setup and checks it for hidden instructions, key theft or data leaks before you install it.

- **Part of:** [`/skill-vet`](#detail-skill-vet)
- **Run it alone:** `/run-agents vet`
- **Problems labelled:** VET
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Vets third-party Claude Code skills, subagents, slash commands, hooks, plugins and MCP server configs BEFORE they are installed or trusted - reads every file including scripts, checks allowed-tools/tools breadth, hooks, settings fragments and MCP pinning, hunts prompt injection, concealment, credential access and exfiltration instructions, reviews scripts for network/env/dotfile access, and returns Approve / Approve with changes / Reject. Use when someone wants to add a skill or plugin, or when a repository ships its own .claude/ or .mcp.json.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `skill-vetting`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/governance/skill-vetter.md](.claude/agents/governance/skill-vetter.md)

Checklist from `skill-vetting` (9 steps):

1. Inventory
2. Read every text file completely
3. Permissions
4. Instructions
5. Scripts
6. Provenance
7. MCP configs in the package
8. Integrity
9. Quality and honesty

</details>

### Double-checkers (verification) (5)

<a id="agent-attack-chain-analyst"></a>
#### Attack chains (`attack-chain-analyst`)

Thinks like an attacker and shows how several small problems could be combined into one serious attack, and which single fix breaks the chain.

- **Part of:** [`/review-panel`](#detail-review-panel), [`/security-audit`](#detail-security-audit)
- **Run it alone:** `/run-agents chains`
- **Problems labelled:** CHAIN
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Red-team operator that combines VERIFIED Angular findings into end-to-end attack chains from recon entry points (unauthenticated API, UI-only guard, XSS/sanitizer bypass, poisoned dependency) to credential theft, cross-tenant access or exfiltration. Writes CHAIN-NNN entries and ranks chain-breaker fixes. Never invents vulnerabilities. Use after finding-verifier.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `attack-chain-analysis`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/verification/attack-chain-analyst.md](.claude/agents/verification/attack-chain-analyst.md)

Checklist from `attack-chain-analysis` (8 steps):

1. Index links
2. Entry points
3. Reachability graph
4. Try the classic Angular chains explicitly
5. Write each chain
6. Combined severity
7. Chain breakers
8. Re-rating recommendations

</details>

<a id="agent-eval-grader"></a>
#### Kit grader (`eval-grader`)

Grades the kit's own saved runs against known answers, to check the reviewers still find what they should.

- **Part of:** [`/kit-eval`](#detail-kit-eval)
- **Run it alone:** `/run-agents eval`
- **Problems labelled:** EVAL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only grader for the kit's own evaluation harness - scores one or more already-produced audit, optimization, docs or quality-gate runs against an examples/*/EXPECTED_*.md answer key, using code-based matching first (file + line within 3, category/CWE or area, minimum severity, must-not-report absence, redaction and read-only facts supplied by the orchestrator), a fixed Pass / Partial / Fail rubric with quoted evidence for behaviour checks, and Human flags for anything the files cannot show; returns recall, precision, false-positive and behaviour pass rates, severity accuracy, pass@k / pass^k, flaky items, regressions vs a baseline, EXPECTATION-DRIFT notes and the agent or skill responsible for each miss. Never runs an audit and never edits an answer key. Use via /kit-eval or /run-agents eval.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `audit-eval-harness`, `report-completeness`
- **Source:** [.claude/agents/verification/eval-grader.md](.claude/agents/verification/eval-grader.md)

Checklist from `audit-eval-harness` (12 steps):

1. Vocabulary
2. Which outputs each suite grades
3. Graders, in order of preference
4. 1. Code-based (deterministic)
5. 2. Model-based (fixed rubric)
6. 3. Human
7. Expectation drift
8. Unmatched reported entries
9. Metrics (per run, per suite and per lens)
10. Consistency over k runs
11. Regression against a baseline eval report
12. Verdict (defaults; the command may override)

</details>

<a id="agent-finding-verifier"></a>
#### Second opinion (`finding-verifier`)

Re-checks every problem the others found and removes false alarms, so the report only contains real, reachable issues.

- **Part of:** [`/api-analysis`](#detail-api-analysis), [`/bundle-scan`](#detail-bundle-scan), [`/review-panel`](#detail-review-panel), [`/secrets-scan`](#detail-secrets-scan), [`/security-audit`](#detail-security-audit), [`/security-regression`](#detail-security-regression), [`/security-review-diff`](#detail-security-review-diff), [`/variant-hunt`](#detail-variant-hunt)
- **Run it alone:** `/run-agents verify`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Independent second reviewer that re-verifies candidate security findings to eliminate false positives — confirms attacker control of the source, reachability of the sink from a production entry point, absence of mitigating controls, and correct severity. Use after specialist auditors and before writing any final report.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `finding-verification`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/verification/finding-verifier.md](.claude/agents/verification/finding-verifier.md)

Checklist from `finding-verification` (8 steps):

1. Claim
2. Source
3. Reachability
4. Controls
5. Severity
6. Evidence class
7. Fix quality
8. Secrets

</details>

<a id="agent-review-arbiter"></a>
#### Final judge (`review-arbiter`)

Reads every reviewer's notes, challenges weak conclusions, settles disagreements and points out what nobody checked.

- **Part of:** [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents arbiter`
- **Problems labelled:** PANEL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Devil's-advocate and arbiter over the whole review panel - reads the outputs of every reviewer that ran (SEC- security specialists, finding-verifier, CHAIN- attack chains, threat model, CQ- reliability/smell/metrics/type/async/test/dependency/resilience reviewers, QA- quality, OPT- optimizers, DOC- docs, compliance) and challenges them instead of adding another single lens - builds a perspective coverage matrix (code area x lens) and turns unreviewed high-risk areas into PANEL-GAP items with the exact /run-agents command, finds cross-lens conflicts where one reviewer's fix would weaken another's guardrail (PANEL-CONFLICT; security and correctness win over performance and style), argues both "false positive?" and "under-rated?" for every Critical/Blocker and up to 10 High/Major items by re-reading the cited lines (PANEL-CHALLENGE), collapses duplicates across lenses, scores consensus by independent lenses, and lists blind-spot questions only a human can answer. Read-only; never re-rates or creates SEC/CQ findings itself. Use after a multi-agent run via /run-agents arbiter or as the last step of /run-agents all.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `multi-perspective-synthesis`, `report-completeness`
- **Source:** [.claude/agents/verification/review-arbiter.md](.claude/agents/verification/review-arbiter.md)

Checklist from `multi-perspective-synthesis` (7 steps):

1. Inventory inputs.
2. Perspective coverage matrix.
3. Cross-lens conflicts.
4. Devil's-advocate challenges.
5. Duplicate collapse.
6. Consensus signal.
7. Blind-spot questions.

</details>

<a id="agent-variant-analyst"></a>
#### Copy finder (`variant-analyst`)

Takes one confirmed bug and searches the whole project for other places where the same mistake was made.

- **Part of:** [`/security-audit`](#detail-security-audit), [`/variant-hunt`](#detail-variant-hunt)
- **Run it alone:** `/run-agents variants`
- **Problems labelled:** SEC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Takes one confirmed security finding and hunts for every sibling instance of the same root cause across the repository - characterises source, sink, missing control and coding habit, builds narrow-to-broad detection patterns, sweeps, validates each candidate, and proposes a systemic fix. Use after a Critical/High finding is confirmed, before /fix, or when asked "where else does this happen?".

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `variant-analysis`, `angular-app-security`, `report-completeness`
- **Source:** [.claude/agents/verification/variant-analyst.md](.claude/agents/verification/variant-analyst.md)

Checklist from `variant-analysis` (5 steps):

1. Characterise
2. Patterns
3. Sweep
4. Validate
5. Document

</details>

### Code quality, optimization and documentation reviewers (14)

<a id="agent-algorithm-optimizer"></a>
#### Slow algorithms (`algorithm-optimizer`)

Finds code that gets much slower as data grows, like searching a long list again and again.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents algo`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only algorithmic optimization reviewer for Angular: hot-path complexity in services and templates, Set/Map vs array scans, and nested loops. Use via /code-optimize or /run-agents algo.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `algorithm-complexity-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/algorithm-optimizer.md](.claude/agents/review/algorithm-optimizer.md)

Checklist from `algorithm-complexity-optimization` (4 steps):

1. The discipline
2. DSA / complexity checks
3. Finding format
4. OPT-ALGO-<NNN>: <short title>

</details>

<a id="agent-angular-quality-reviewer"></a>
#### Engineering practice (`angular-quality-reviewer`)

A senior engineer's view: are errors handled, are tests and CI set up well, and is the code safe to build on?

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents quality`
- **Problems labelled:** QA
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only engineering-quality reviewer for Angular v19-v22 applications, including SSR and legacy AngularJS - lint/type/strictTemplates/CI gate baseline, correctness pitfalls and fail-loud error handling, determinism, test strategy and false-green tests, public API design and deprecation, layered config that fails loudly, destructive-operation guards, safe rendering of untrusted content, SSR/hydration engineering. Use for "is this production-ready", code-quality, robustness or test-quality reviews. Not for vulnerabilities or performance.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `angular-engineering-quality`, `report-completeness`
- **Source:** [.claude/agents/review/angular-quality-reviewer.md](.claude/agents/review/angular-quality-reviewer.md)

Checklist from `angular-engineering-quality` (5 steps):

1. Plan first
2. Baseline the tooling
3. Walk the areas
4. Triage
5. Report

</details>

<a id="agent-code-metrics-analyzer"></a>
#### Scorecard (`code-metrics-analyzer`)

Measures complexity and duplication, combines every quality reviewer's results into A to E grades, and decides PASS or FAIL.

- **Part of:** [`/quality-gate`](#detail-quality-gate)
- **Run it alone:** `/run-agents metrics`
- **Problems labelled:** CQ-CPLX/DUP/HOTSPOT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style code metrics, ratings and quality-gate analyzer for Angular. Runs the kit metrics script, aggregates quality reviewers and security findings into A-E ratings, estimates technical debt, and emits a pass/fail gate. Use via /quality-gate or /run-agents metrics.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `code-metrics-quality-gate`, `report-completeness`
- **Source:** [.claude/agents/review/code-metrics-analyzer.md](.claude/agents/review/code-metrics-analyzer.md)

Checklist from `code-metrics-quality-gate` (7 steps):

1. Metrics
2. Complexity hotspots (`CQ-CPLX`)
3. Duplication (`CQ-DUP`)
4. Security hotspots (`CQ-HOTSPOT`)
5. Ratings (A–E)
6. Technical debt (state it is an estimate)
7. Quality gate

</details>

<a id="agent-code-structure-optimizer"></a>
#### Structure and speed (`code-structure-optimizer`)

Maps how the code is organised and finds slow pages, oversized downloads, duplicated logic and oversized files.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents optimize`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Locates and maps an Angular repository's code (components, services, routes, SSR) and finds evidence-based structure and optimization opportunities - oversized components, duplication, dead code, missing OnPush or signals, subscription leaks, oversized bundles, dependency bloat and test gaps. Use for performance and architecture clean-up. Not for vulnerability hunting.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `code-structure-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/code-structure-optimizer.md](.claude/agents/review/code-structure-optimizer.md)

Checklist from `code-structure-optimization` (12 steps):

1. When to use
2. Prerequisites
3. Workflow
4. 1. Plan first
5. 2. Locate and map the code
6. 3. Structure analysis
7. 4. Hot-path and change-detection analysis
8. 5. Dependencies, tests, bundle
9. 6. Triage every candidate
10. 7. Score and report
11. Checklist
12. Rules specific to this skill

</details>

<a id="agent-concurrency-async-reviewer"></a>
#### Parallel work (`concurrency-async-reviewer`)

Finds problems when many requests run at once, such as one slow call freezing everyone or two requests overwriting each other.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents async`
- **Problems labelled:** CQ-ASYNC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Concurrency and async-correctness analysis for Angular apps (RxJS 7, signals, zoneless change detection, HttpClient, NgRx/SignalStore effects, @angular/ssr on Node/Express). Finds wrong flattening operators (mergeMap/switchMap/concatMap/exhaustMap races, lost or duplicated writes), subscription leaks, nested subscribes, unhandled Observable errors that kill streams, shared replay caches leaking stale or other-user data, signal effect misuse (writes in effects, cycles, untracked reads), zoneless change-detection gaps, token-refresh stampedes in interceptors, out-of-order responses, double submits, cross-request state in SSR (module-level singletons, root services holding per-request data), blocking work on the SSR event loop and missing timeouts. Each finding names the interleaving with file:line and a fix. Read-only, static. Preloaded by concurrency-async-reviewer; use via /quality-gate, /review-panel or /run-agents async.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `concurrency-async-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/concurrency-async-reviewer.md](.claude/agents/review/concurrency-async-reviewer.md)

Checklist from `concurrency-async-analysis` (3 steps):

1. Checks (Grep for the pattern, then read in context to confirm it runs concurrently and is reachable)
2. Finding format (CLAUDE.md §6, with a reliability severity)
3. CQ-ASYNC-<NNN>: <short title>

</details>

<a id="agent-dependency-hygiene-reviewer"></a>
#### Libraries and licences (`dependency-hygiene-reviewer`)

Checks the outside libraries: missing, unused or unpinned packages, and licences that could cause legal trouble.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents deps`
- **Problems labelled:** CQ-DEP
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

FOSSA/knip/depcheck/Renovate-style dependency hygiene and license reviewer for Angular workspaces: unused and undeclared packages, Angular version skew, peer-dependency hacks, lockfiles, and an offline license inventory. Read-only, no network. Distinct from supply-chain-config-auditor. Use via /quality-gate or /run-agents deps.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `dependency-hygiene-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/dependency-hygiene-reviewer.md](.claude/agents/review/dependency-hygiene-reviewer.md)

Checklist from `dependency-hygiene-analysis` (4 steps):

1. Sources of fact (offline only)
2. Checks (find the declaration or import, then read in context to confirm)
3. Finding format (CLAUDE.md §6, with a quality severity)
4. CQ-DEP-<NNN>: <short title>

</details>

<a id="agent-documentation-auditor"></a>
#### Documentation check (`documentation-auditor`)

Compares the code with the README and docs, and finds what is missing, out of date, wrong or unsafe to publish.

- **Part of:** [`/docs-review`](#detail-docs-review), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents docs`
- **Problems labelled:** DOC
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Engineering-head documentation reviewer for Angular apps. Compares what the code actually does (routes, guards, interceptors, SSR server.ts, environment*.ts and fileReplacements, public interfaces) with what is written in README, docs/, ADRs, CHANGELOG, OpenAPI metadata, .env.example and TSDoc/JSDoc, and reports missing, incomplete, drifted (wrong) or unsafe documentation with a per-audience readiness scorecard and a documentation plan. Use when asked to review, audit or find gaps in documentation, or before handing a service to a new owner. Read-only; never writes docs.

- **Tools:** Read, Grep, Glob, Bash
- **Skills it loads:** `documentation-audit`, `documentation-review`, `report-completeness`
- **Source:** [.claude/agents/review/documentation-auditor.md](.claude/agents/review/documentation-auditor.md)

Checklist from `documentation-audit` (8 steps):

1. Code facts
2. Doc facts
3. Classify
4. Gap analysis
5. Drift checks
6. Safety screen
7. Triage
8. Score and plan

Checklist from `documentation-review` (4 steps):

1. Who is blocked or misled, and how badly?
2. Is it really missing?
3. Is the fact knowable from code?
4. Is it safe to document?

</details>

<a id="agent-documentation-writer"></a>
#### Documentation writer (`documentation-writer`)

Writes or fixes the documentation you approved, without changing how the code works.

- **Part of:** [`/docs-fix`](#detail-docs-fix), [`/fix`](#detail-fix)
- **Run it alone:** `/run-agents documentation-writer`
- **Problems labelled:** none of its own (it supports the others)
- **Changes code?** Yes, only approved documentation.

<details><summary>Technical detail (for engineers)</summary>

Writes or updates documentation for APPROVED documentation findings only (DOC-<AREA>-<NNN> IDs from a /docs-review report) - README, docs/*.md, ADRs, CHANGELOG, SECURITY.md, .env.example with placeholders, and TSDoc/JSDoc comments in source files without changing code. Every statement is backed by code evidence; unknowns become TODO(owner) markers. Use only from /docs-fix after the human approved the plan.

- **Tools:** Read, Grep, Glob, Edit, Write, Bash
- **Skills it loads:** `documentation-writing`, `documentation-review`, `report-completeness`
- **Source:** [.claude/agents/review/documentation-writer.md](.claude/agents/review/documentation-writer.md)

Checklist from `documentation-writing` (6 steps):

1. Re-confirm
2. Docs files
3. TSDoc/JSDoc and comments
4. Unknowns
5. Safety
6. Check

Checklist from `documentation-review` (4 steps):

1. Who is blocked or misled, and how badly?
2. Is it really missing?
3. Is the fact knowable from code?
4. Is it safe to document?

</details>

<a id="agent-maintainability-smell-analyzer"></a>
#### Messy code (`maintainability-smell-analyzer`)

Finds code that works but is hard to change: unexplained numbers, copy-paste, very long functions, leftover TODOs.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents smells`
- **Problems labelled:** CQ-SMELL
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style maintainability (code smell) analyzer for Angular: magic numbers, commented-out code, long functions, deep nesting, boolean traps, and unused locals. Findings CQ-SMELL. Read-only. Use via /quality-gate or /run-agents smells.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `maintainability-smell-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/maintainability-smell-analyzer.md](.claude/agents/review/maintainability-smell-analyzer.md)

Checklist from `maintainability-smell-analysis` (3 steps):

1. Checks
2. Finding format (CLAUDE.md §6, with a smell severity)
3. CQ-SMELL-<NNN>: <short title>

</details>

<a id="agent-oop-design-reviewer"></a>
#### Code design (`oop-design-reviewer`)

Checks how classes and modules are designed, so new features can be added without rewriting old code.

- **Part of:** [`/code-optimize`](#detail-code-optimize), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents oop`
- **Problems labelled:** OPT
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Read-only object-oriented design reviewer for Angular / TypeScript: SOLID, standalone components, inject() vs constructor coupling, and service cohesion. Use via /code-optimize or /run-agents oop.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `oop-design-optimization`, `report-completeness`
- **Source:** [.claude/agents/review/oop-design-reviewer.md](.claude/agents/review/oop-design-reviewer.md)

Checklist from `oop-design-optimization` (4 steps):

1. The discipline
2. OOP / design checks
3. Finding format
4. OPT-OOP-<NNN>: <short title>

</details>

<a id="agent-reliability-bug-analyzer"></a>
#### Bugs (`reliability-bug-analyzer`)

Finds code likely to crash or misbehave, such as using a value that may be empty or files that are never closed.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents bugs`
- **Problems labelled:** CQ-BUG
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SonarQube-style reliability (bug) analyzer for Angular: null access, unhandled Observable errors, non-null assertions, and swallowed interceptor errors. Findings CQ-BUG. Read-only. Use via /quality-gate or /run-agents bugs.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `reliability-bug-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/reliability-bug-analyzer.md](.claude/agents/review/reliability-bug-analyzer.md)

Checklist from `reliability-bug-analysis` (3 steps):

1. Checks (Grep, then read in context)
2. Finding format
3. CQ-BUG-<NNN>: <short title>

</details>

<a id="agent-resilience-sre-reviewer"></a>
#### When things go down (`resilience-sre-reviewer`)

Checks what users see when an API, the server that renders pages, or another service is slow or down: timeouts, retries and fallbacks.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents resilience`
- **Problems labelled:** CQ-RES
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

SRE production-readiness reviewer for Angular applications, including SSR: what happens when the API, auth provider, cache or object store is slow or down. Dependency failure-mode table, missing HttpClient timeouts, retries on non-idempotent POSTs, SSR hangs, health-check mistakes, unbounded in-memory stores. Read-only. Use via /quality-gate, /review-panel or /run-agents resilience.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `resilience-sre-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/resilience-sre-reviewer.md](.claude/agents/review/resilience-sre-reviewer.md)

Checklist from `resilience-sre-analysis` (7 steps):

1. Step 0 — Deployment model
2. Step 1 — Dependency inventory
3. Workflow
4. Checks (Grep for the pattern, then read in context)
5. Finding format
6. CQ-RES-<NNN>: <short title>
7. Checklist

</details>

<a id="agent-test-adequacy-reviewer"></a>
#### Tests (`test-adequacy-reviewer`)

Checks whether the important paths are really tested, and whether the tests would actually catch a bug.

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents tests`
- **Problems labelled:** CQ-TEST
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Coverage and mutation-testing style test-adequacy reviewer for Angular v19-v22 applications, including SSR and legacy AngularJS (Karma/Jasmine or Jest/Vitest + TestBed + HttpTestingController + Playwright/Cypress, Stryker / fast-check mindset - if I flip this operator, would any test fail?) - builds a critical-path to test map (route guards, interceptors attaching tokens, XSRF, sanitizer bypass sites, SSR allowedHosts, money/quota logic, destructive ops) rated Tested / Weakly tested / Untested, reasons statically about mutations of the top critical functions (boundary `<`/`<=`, negated condition, removed authz check, swapped return), and flags assertion-weak and snapshot-only tests, auth mocked to always-admin, tests that can never fail, missing negative paths (401/403/400/429), missing security-control regression tests (incl. one per confirmed Critical/High SEC finding), live network in tests, property-based opportunities and flaky timing; gives a static test-adequacy estimate. Each finding has file:line, the regression that would ship undetected, a Jasmine/Jest/Vitest sketch and remediation minutes, rated Blocker/Critical/Major/Minor. Read-only, static, never runs ng test, jest, vitest, karma or stryker. Distinct from angular-quality-reviewer (general test layout, config, CI coverage gate, false-green patterns), reliability-bug-analyzer (runtime bugs) and the security agents/finding-verifier (they find vulns; this checks a test would catch their return). Use via /quality-gate, /review-panel or /run-agents tests.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `test-adequacy-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/test-adequacy-reviewer.md](.claude/agents/review/test-adequacy-reviewer.md)

Checklist from `test-adequacy-analysis` (3 steps):

1. Inventory critical paths
2. Find their tests
3. Mutate on paper

</details>

<a id="agent-type-safety-reviewer"></a>
#### Type errors (`type-safety-reviewer`)

Finds places where the code mixes up kinds of data (for example treating "maybe empty" as "always there").

- **Part of:** [`/quality-gate`](#detail-quality-gate), [`/review-panel`](#detail-review-panel)
- **Run it alone:** `/run-agents types`
- **Problems labelled:** CQ-TYPE
- **Changes code?** No.

<details><summary>Technical detail (for engineers)</summary>

Static type-safety reviewer for Angular that reads the code as tsc --strict, strictTemplates would - unvalidated boundary values, unsafe casts, overly broad types and missing strict configuration. Findings CQ-TYPE. Read-only.

- **Tools:** Read, Grep, Glob
- **Skills it loads:** `type-safety-analysis`, `report-completeness`
- **Source:** [.claude/agents/review/type-safety-reviewer.md](.claude/agents/review/type-safety-reviewer.md)

Checklist from `type-safety-analysis` (3 steps):

1. Checks (Grep for the pattern, then read in context to confirm the type flow)
2. Finding format (CLAUDE.md §6, with a type-safety severity)
3. CQ-TYPE-<NNN>: <short title>

</details>

<!-- END GENERATED: command-details -->

## Terminal commands — setup, scripts, CI (not slash commands)

Everything above is typed at the Claude Code prompt. The commands below run in a **shell**, from the root of
the repo the kit is installed in (except `install.sh` and kit maintenance, which run from the kit source).

**Permission column** (from `.claude/settings.json`, when Claude runs them): **allow** = runs without a prompt ·
**ask** = Claude must get your approval · **blocked** = the `guard_secrets.py` hook refuses it · **you** = run it
yourself in a terminal, outside Claude.

### 1. Install and set up

| Command | What it does | Permission |
|---|---|---|
| `./claude-security-audit-kit-angular/install.sh /path/to/your-repo` | Copies agents, skills, commands, hooks and `security/` into the target; merges `.claude/settings.json` (backup first); adds an `@import` to an existing `CLAUDE.md` instead of overwriting it; adds `security-reports/` to `.gitignore`; writes `security/kit.lock.json` | you |
| `./claude-security-audit-kit-angular/install.sh /path/to/your-repo --force` | Same, but overwrites kit-owned files without making `.bak.<timestamp>` copies | you |

### 2. Start Claude Code and confirm the setup

| Command | Where | What it does |
|---|---|---|
| `cd /path/to/your-repo && claude` | shell | Starts a session; expect `[security-kit] guardrails verified` (an **INTEGRITY ALERT** means stop and investigate) |
| `/hooks` | Claude prompt | Shows the 4 hooks: `kit_integrity` (SessionStart), `guard_secrets` (PreToolUse), `scan_written_file` and `injection_sentinel` (PostToolUse) |
| `/permissions` | Claude prompt | Shows the allow / ask / deny rules the kit installed |
| `/agents` | Claude prompt | Lists all 44 agents |
| `/run-agents` | Claude prompt | No arguments: prints the menu of agents, aliases, groups and options |

### 3. Guardrail self-test and integrity

| Command | What it does | Permission |
|---|---|---|
| `bash security/scripts/selftest.sh` | 46 checks against the hooks with throwaway temp files: secret-file blocks, allowed reads, redaction, integrity. Expect `46 passed, 0 failed` | allow |
| `python3 security/scripts/make_lock.py` | Rewrites `security/kit.lock.json` (SHA-256 of every guardrail file). Run it **only** after you have confirmed that a guardrail change was intentional | ask |

### 4. Scanners

| Command | What it does | Permission |
|---|---|---|
| `bash security/scripts/run_scanners.sh` | Runs every installed scanner, redacts all output, writes to `security-reports/raw/` and a `summary.md`. Missing tools are skipped and listed. Never runs `npm install` or `ng build` during an audit | allow |
| `python3 security/scripts/scan_unicode.py` | Hidden / bidirectional Unicode in git-tracked files (Trojan Source, invisible prompt-injection). Prints `path:line:col: U+XXXX NAME`, never content | allow |

Tools `run_scanners.sh` uses when they are on `PATH` (all optional):

| Area | Tools |
|---|---|
| Secrets (tree + full git history) | `gitleaks`, `trufflehog` (unverified mode: no calls to providers) |
| Angular / TypeScript SAST | `semgrep` (`p/typescript`, `p/javascript`, `p/secrets`, `p/owasp-top-ten`; metrics off), locally installed ESLint |
| Dependencies / SBOM | `npm audit` / `pnpm audit` / `yarn audit` (never installs), `osv-scanner` |
| CI / containers / bundle | `zizmor`, `hadolint`, existing `dist/` secret and source-map scan (never runs `ng build`) |
| Built in (no install) | credential inventory by **name**, `environment*.ts` keys (public after `fileReplacements`), secret-file **paths**, hidden Unicode |

### 5. Secret handling — view, check, remove

| Command | What it does | Permission |
|---|---|---|
| `<command> \| python3 security/scripts/redact.py` | Pipe filter: masks secrets in any output (git history, grep, scanner output) | allow |
| `python3 security/scripts/redact.py -n src/server.ts` | Numbered, masked view of a file that `Read` refused because it holds a secret-like value | allow |
| `python3 security/scripts/redact.py --check report.md` | Exit 1 and list `file:line rule masked` if the file contains secret-like values | allow |
| `python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR> --dry-run` | Preview replacing a hardcoded secret with an env-var reference, without printing the value | ask |
| `python3 security/scripts/secret_to_env.py <file> <line> <ENV_VAR>` | Apply it: server `.ts` → `process.env.NAME` (never put secrets in `environment*.ts`); YAML / INI / compose → `${NAME}`; other types refused | ask |

> Removing a secret from the tree does not remove it from git history. Rotate it first (CLAUDE.md rule 10).

### 6. Redacted git and search

Git history, remotes, config and recursive search must go through the redactor, or `guard_secrets.py` blocks them.

| Command | Permission |
|---|---|
| `git log -p \| python3 security/scripts/redact.py` | allow (unpiped: blocked) |
| `git show <sha> \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `git remote -v \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `grep -rn "API_KEY" src/ \| python3 security/scripts/redact.py` | ask (unpiped: blocked) |
| `git log --oneline`, `git status`, `git ls-files`, `git rev-parse`, `git check-ignore`, `git diff --stat`, `git diff --name-only` | allow (metadata only) |

Always **blocked**: reading `.env`, keys, `~/.aws`, `~/.ssh`, `.git/config`; `env` / `printenv` dumps; `base64` /
`xxd` of secret files; network tools (`curl`, `wget`) during an audit.

### 7. Findings output — SARIF and regression tracking

| Command | What it does | Permission |
|---|---|---|
| `python3 security/scripts/findings_to_sarif.py` | Validates `security-reports/findings.json` and writes `security-reports/findings.sarif` (SARIF 2.1.0). Refuses if the JSON contains unmasked secrets | allow |
| `python3 security/scripts/findings_to_sarif.py <in.json> <out.sarif>` | Same, with explicit paths | allow |
| `python3 security/scripts/compare_findings.py security-reports/history/<old>.json security-reports/findings.json` | New / Persisting / Fixed between two audits (false positives excluded) | allow |

### 8. Skill helper scripts (static, standard library only, never run repo code)

Agents call these for you. You can also run them yourself. They are not in the allow list, so Claude asks
before it runs one.

| Command | What it does |
|---|---|
| `python3 .claude/skills/code-metrics-quality-gate/scripts/code_metrics.py [path] [--json out.json] [--top N]` | SonarQube-style metrics: ncloc, comment density, cyclomatic and cognitive complexity, nesting, duplication % |
| `python3 .claude/skills/angular-app-security/scripts/mcp_config_audit.py [repo-root] [--json out.json]` | Claude Code MCP config audit: secrets in args/env, shell-injection shapes, unpinned `npx`/`uvx`, full-env passthrough, remote servers without TLS or auth |
| `python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --save security-reports/docs/fingerprints.json src/app/login.component.ts src/server.ts` | Saves a comment-stripped fingerprint before a docs edit |
| `python3 .claude/skills/documentation-review/scripts/code_fingerprint.py --verify security-reports/docs/fingerprints.json` | Proves the docs edit did not change code behaviour |

### 9. Headless runs and CI

| Command | What it does |
|---|---|
| `claude -p "/security-audit" --output-format json > security-reports/run.json` | Non-interactive audit. Source edits stay `ask`, so a headless run cannot change code |
| `claude -p "/security-review-diff base=origin/main"` | Non-interactive PR review → `security-reports/diff/<label>/PR_REVIEW.md` |
| `claude -p "/quality-gate gate=strict"` | Non-interactive quality gate |
| `.github/workflows/claude-security-review.yml` | On every PR: redacted Gitleaks scan of the PR's commits, then `/security-review-diff base=origin/<base>` via `anthropics/claude-code-action` (same-repo PRs only; needs the `ANTHROPIC_API_KEY` repo secret). Review and pin actions to a commit SHA before you enable it |

### 10. Kit maintenance (kit source only, not installed)

| Command | What it does |
|---|---|
| `python3 maintenance/check_references.py` | Fails if a doc links to a URL that is not registered in [`docs/REFERENCES.md`](docs/REFERENCES.md); reports rows not re-verified within 180 days and rows marked `partial` |
| `python3 maintenance/check_references.py --max-age 90 docs/GLOSSARY.md` | Custom age limit and specific documents |
| `python3 maintenance/check_references.py --online` | Also requests every registered URL. **Maintainers and CI only**, never during an audit |
| `python3 maintenance/gen_commands_reference.py` | Regenerates "Every command in detail" and "Every agent in detail" in this file, and the Arguments column of the summary tables, from the command, agent and skill files. Run after changing any of them |
| `python3 maintenance/gen_commands_reference.py --check` | Exits 1 if this file is out of date, or if any command does not follow [`maintenance/COMMAND_TEMPLATE.md`](maintenance/COMMAND_TEMPLATE.md) (same title, summary bullets and sections) |

See README "Maintainers: external references".
