# Glossary — terms, IDs, abbreviations, and invariants (Angular)

Companion to [`UNDERSTANDING.md`](UNDERSTANDING.md). Short definitions only; methods live in
[`AGENTS_AND_SKILLS.md`](AGENTS_AND_SKILLS.md).

**Convention:** abbreviations are written as **Full form (ABBR)** on first use in each document,
then **ABBR** alone afterward. This glossary is the complete list.

---

## 0. Abbreviations (full form → short form)

### Roles and organization

| Abbreviation | Full form |
|---|---|
| **IC** | Individual Contributor (software engineer / developer) |
| **TL** | Tech Lead |
| **EM** | Engineering Manager |
| **VP** | Vice President |
| **Dir** | Director |
| **AppSec** | Application Security (also Product Security) |
| **SRE** | Site Reliability Engineering / Site Reliability Engineer |
| **PM** | Product Manager |
| **GRC** | Governance, Risk, and Compliance |
| **CISO** | Chief Information Security Officer |
| **CTO** | Chief Technology Officer |
| **CEO** | Chief Executive Officer |
| **DPO** | Data Protection Officer |
| **SOC** | Security Operations Center *(when referring to the detection/response team)* |
| **SOC 2** | System and Organization Controls 2 *(audit attestation framework — different from SOC above)* |

### Process and delivery

| Abbreviation | Full form |
|---|---|
| **RACI** | Responsible, Accountable, Consulted, Informed |
| **PR** | Pull Request |
| **CI** | Continuous Integration |
| **CD** | Continuous Delivery / Continuous Deployment |
| **SLA** | Service Level Agreement |
| **SLO** | Service Level Objective |
| **OKR** | Objectives and Key Results |
| **KPI** | Key Performance Indicator |
| **FTE** | Full-Time Equivalent |
| **RFP** | Request for Proposal |
| **SDLC** | Software Development Life Cycle |
| **LR** | Launch Review |
| **MTTV** | Mean Time To Validate *(find → AppSec-validated)* |
| **FP** | False Positive |
| **p50 / p90** | 50th / 90th percentile |

### Security, web, and data

| Abbreviation | Full form |
|---|---|
| **API** | Application Programming Interface |
| **SPA** | Single-Page Application |
| **SSR** | Server-Side Rendering *(`@angular/ssr`)* |
| **SSG** | Static Site Generation *(Angular "prerender", `RenderMode.Prerender`)* |
| **CSR** | Client-Side Rendering *(`RenderMode.Client`)* |
| **BFF** | Backend For Frontend *(server that holds tokens for the browser app)* |
| **DOM** | Document Object Model |
| **XSS** | Cross-Site Scripting *(stored, reflected, DOM-based)* |
| **CSTI** | Client-Side Template Injection *(classic AngularJS `{{ }}` injection)* |
| **CSRF / XSRF** | Cross-Site Request Forgery *(Angular's HttpClient uses the XSRF spelling)* |
| **CSP** | Content Security Policy |
| **TT** | Trusted Types *(browser API; Angular policies `angular`, `angular#bundler`)* |
| **SRI** | Subresource Integrity |
| **CORS** | Cross-Origin Resource Sharing |
| **JIT / AOT** | Just-In-Time / Ahead-Of-Time compilation of Angular templates |
| **CVE** | Common Vulnerabilities and Exposures |
| **GHSA** | GitHub Security Advisory identifier |
| **EOL** | End Of Life *(no more security fixes)* |
| **LTS** | Long-Term Support *(Angular: 12 months of critical and security fixes after active support)* |
| **NES** | Never-Ending Support *(HeroDevs commercial patches for EOL Angular / AngularJS)* |
| **PKCE** | Proof Key for Code Exchange *(OAuth)* |
| **OIDC** | OpenID Connect |
| **PII** | Personally Identifiable Information |
| **IaC** | Infrastructure as Code |
| **SSRF** | Server-Side Request Forgery |
| **RCE** | Remote Code Execution |
| **DoS / ReDoS** | Denial of Service / Regular-expression Denial of Service |
| **JWT** | JSON Web Token |
| **SSO** | Single Sign-On |
| **SBOM** | Software Bill of Materials |
| **SAST** | Static Application Security Testing |
| **SCA** | Software Composition Analysis |
| **SARIF** | Static Analysis Results Interchange Format |
| **INV** | Invariant *(credential-containment checks INV-01…INV-10)* |

### Privacy, legal, and frameworks

| Abbreviation | Full form |
|---|---|
| **DSAR** | Data Subject Access Request |
| **DPIA** | Data Protection Impact Assessment |
| **ROPA** | Record of Processing Activities |
| **DPA** | Data Processing Agreement *(contract)* |
| **SCC** | Standard Contractual Clause(s) |
| **GDPR** | General Data Protection Regulation |
| **CCPA** | California Consumer Privacy Act |
| **HIPAA** | Health Insurance Portability and Accountability Act |
| **DPDP** | Digital Personal Data Protection Act *(India)* |
| **OWASP** | Open Worldwide Application Security Project |
| **ASVS** | Application Security Verification Standard |
| **CWE** | Common Weakness Enumeration |
| **NIST** | National Institute of Standards and Technology |
| **CSF** | Cybersecurity Framework *(NIST CSF)* |
| **ISO** | International Organization for Standardization |
| **CIS** | Center for Internet Security |
| **ATT&CK** | Adversarial Tactics, Techniques, and Common Knowledge *(MITRE)* |
| **PCI DSS** | Payment Card Industry Data Security Standard *(4.0: 6.4.3 / 11.6.1 cover payment-page scripts)* |
| **SLSA** | Supply-chain Levels for Software Artifacts |
| **LINDDUN** | Linkability, Identifiability, Non-repudiation, Detectability, Disclosure of information, Unawareness, Non-compliance *(privacy threat categories)* |

### Kit-specific short IDs

| Abbreviation | Full form |
|---|---|
| **SEC-*** | Security finding track *(e.g. SEC-CRED, SEC-APP)* |
| **CQ-*** | Code Quality finding track |
| **OPT-*** | Optimization finding track |
| **DOC-*** | Documentation finding track |
| **CTRL-*** | Control-evidence / policy-vs-code item |
| **EVAL-*** | Kit evaluation item |
| **CHAIN-*** | Attack-chain identifier |

---

## 1. Building blocks

| Term | Meaning |
|---|---|
| **Kit** | This drop-in Claude Code package (agents + skills + commands + hooks + scripts). |
| **Command** | A slash workflow under `.claude/commands/` (e.g. `/security-audit`). Orchestrates agents. |
| **Agent** | A specialist subagent under `.claude/agents/`. Runs in a fresh context; returns findings/text. |
| **Skill** | A method pack under `.claude/skills/<name>/SKILL.md`. Preloaded by an agent; never invoked alone. |
| **Reference** | Long material under `skills/.../references/*.md`, opened on demand (progressive disclosure). |
| **Alias** | Short name for `/run-agents <alias>` (see [`COMMANDS.md`](../COMMANDS.md)). |
| **Group** | Named set of agents (`security`, `angular`, `engineering`, `governance`, …) runnable via `/run-agents <group>`. |
| **Recon** | First mapping pass (`recon-mapper`): stack, entry points, trust boundaries, credential **names**. |
| **Guardrail** | Permission deny rules + hooks that stop secret leakage / injection obedience / tampering. |
| **Lock file** | `security/kit.lock.json` — hashes of guarded files for SessionStart integrity check. |
| **Trail** | `security-reports/.audit/trail.jsonl` — redacted log of tool calls (audit evidence). |

---

## 2. Security concepts the kit emphasises

| Term | Meaning |
|---|---|
| **Credential containment** | Secrets are used inside the server boundary (SSR `server.ts`, BFF/API, CI) and must never leave it via code, logs, responses, the browser bundle, hydration state or outbound requests. |
| **Server boundary** | In an Angular app the browser is outside it: everything under `dist/<app>/browser` is public. |
| **Invariant (INV-0x)** | One of ten pass/fail checks for credential containment (below). |
| **Source → sink** | Path from attacker-controlled input through code to a dangerous operation; required in findings. |
| **Reachability** | Whether that path can actually be hit in this deployment/config. |
| **Evidence class** | For framework-behaviour findings (sanitizer bypass, SSR host trust, bundle contents): Observed / Inferred / Unverified. Static review alone never proves a control “works.” |
| **Blind lens** | A reviewer that does not see other reviewers’ output (reduces correlated blind spots). |
| **Attack chain** | Multi-step path built only from **verified** findings (`CHAIN-*` / attack-chain report). |
| **Chain-breaker** | A single fix that interrupts many attack chains — prioritisation hint. |
| **Prompt injection (audit session)** | Text in the audited repo that tries to steer Claude while it audits. The kit's sentinel flags it; it is never obeyed. |
| **DomSanitizer** | Angular service that cleans values per security context (HTML, STYLE, SCRIPT, URL, RESOURCE_URL). Interpolation and `[innerHTML]` are sanitized automatically. |
| **`bypassSecurityTrust*`** | `bypassSecurityTrustHtml/Style/Script/Url/ResourceUrl`: tells Angular to skip sanitization. Safe only for constant or server-sanitized values; with user input it is XSS. |
| **Trusted Types** | Browser enforcement that only typed, policy-created values reach DOM sinks. Angular ships the `angular` and `angular#bundler` policies (plus `angular#unsafe-bypass`, `angular#unsafe-jit`, `angular#unsafe-upgrade` for risky features). |
| **autoCsp / ngCspNonce** | `angular.json` `security.autoCsp` adds a hash-based CSP for inline scripts; `ngCspNonce` / `CSP_NONCE` passes a per-request nonce for Angular's inline styles. |
| **XSRF protection** | HttpClient copies the `XSRF-TOKEN` cookie into `X-XSRF-TOKEN` on mutating same-origin requests (`withXsrfConfiguration`, disabled by `withNoXsrfProtection`). 2025-2026 advisories showed leaks to protocol-relative URLs. |
| **Interceptor** | `HttpInterceptorFn` / `HTTP_INTERCEPTORS` code that edits every request; the usual place tokens leak to third-party origins. |
| **Route guard** | `canActivate`, `canMatch`, `canActivateChild`, `canDeactivate`: user-experience gates in the browser, never authorization. The API must check. |
| **Resolver** | `ResolveFn` that loads data before a route renders; it can over-fetch data the page does not show. |
| **SSR / hydration** | The server renders HTML (`@angular/ssr`, `AngularNodeAppEngine`), then the browser "hydrates" it. Incremental hydration (`@defer` triggers) is the default in v22. |
| **TransferState / HttpTransferCache** | Data serialized into the SSR HTML (`<script id="ng-state">`) so the browser does not refetch. Anything in it is public to whoever receives the page. |
| **`allowedHosts` / `trustProxyHeaders`** | `@angular/ssr` options that limit which `Host` / `X-Forwarded-*` values SSR trusts (added after CVE-2026-27739). `'*'` disables the check. |
| **`REQUEST` token** | Injection token giving SSR code the incoming request; data derived from it must not be stored in root singletons. |
| **Render mode** | Per-route `RenderMode.Server`, `Client` or `Prerender` in `app.routes.server.ts`. |
| **Zoneless** | Change detection without zone.js (default for new apps since v21). |
| **Signals** | `signal`, `computed`, `effect`, `linkedSignal`, `resource`/`httpResource`: Angular's reactive primitives. |
| **`environment*.ts` / `fileReplacements`** | Build-time config files swapped per configuration and compiled into the browser bundle: public, never secret. |
| **JIT template injection** | Compiling a runtime string as an Angular template (`Compiler`, `createComponent` of a component built from user text): equivalent to running attacker code. |
| **AngularJS (1.x)** | The original framework, end of life since 2021-12-31 (final 1.8.3). Unpatched upstream; any shipped copy is a finding. |
| **CSTI** | Client-side template injection: user text containing `{{ }}` evaluated by AngularJS (no sandbox since 1.6). |
| **`$sce` / `ng-bind-html`** | AngularJS strict contextual escaping and its HTML binding; `$sce.trustAsHtml` or `$sceProvider.enabled(false)` with user data is XSS. |
| **ngUpgrade hybrid** | App running Angular and AngularJS together (`@angular/upgrade`, `downgradeComponent`). |
| **Service worker / ngsw** | `@angular/service-worker`, configured by `ngsw-config.json`; `dataGroups` can cache API responses (including personal data) on the device. |
| **Fail closed** | On uncertainty or hook failure, deny the action (opposite of fail-open). |

---

## 3. Credential invariants (INV-01 … INV-10)

Every secrets-focused audit rates these PASS / PARTIAL / FAIL.

| ID | Invariant (short) |
|---|---|
| **INV-01** | No secret in source, `environment*.ts`, `angular.json`, committed `.env*`, Docker/CI, tests, or **git history**. |
| **INV-02** | Server secrets load only from env / a secrets manager in one server-only config module, never from `environment*.ts`. |
| **INV-03** | No secret in **logs** (`server.ts` request logging, interceptors, `console.log(environment)`, APM). |
| **INV-04** | No secret in **server responses** (SSR/BFF/API bodies, error pages, debug/health routes). |
| **INV-05** | No secret in the **browser bundle** (`environment*.ts`, `define`, assets/runtime JSON, inline scripts, source maps). |
| **INV-06** | Server-only data never crosses the **SSR boundary** (TransferState, HttpTransferCache, cross-request state, prerendered personal pages, child-process env). |
| **INV-07** | No secret via **outbound** channels (tokens in URLs, interceptors attaching tokens to third-party hosts, XSRF leaks, SSR SSRF). |
| **INV-08** | User tokens not in `localStorage`/`sessionStorage` when an HttpOnly cookie / BFF is available; DB-stored secrets encrypted and tenant-isolated. |
| **INV-09** | Creds scoped, env-separated, **rotatable** without shipping a secret in the bundle. |
| **INV-10** | Third-party telemetry (`@sentry/angular`, Datadog RUM, session replay, analytics) scrubbed before data leaves. |

Detail: `.claude/skills/angular-app-security/references/credential-containment.md`.

---

## 4. Finding ID prefixes

### In `findings.json` / SARIF (security track)

| Prefix | Area |
|---|---|
| `SEC-CRED-*` | Credentials / secrets |
| `SEC-APP-*` | API / web application security, routing and authorization |
| `SEC-CLIENT-*` | Browser: DOM XSS, sanitizer bypass, template injection, bundle exposure, token storage |
| `SEC-SSR-*` | Server-side rendering, hydration, TransferState, `server.ts` |
| `SEC-DATA-*` | Databases / data layer |
| `SEC-PRIV-*` | Personal data / privacy engineering |
| `SEC-SUPPLY-*` | Dependencies / CI supply chain |
| `SEC-CONF-*` | Configuration / deployment, CSP and security headers |
| `SEC-DOS-*` | Resource exhaustion (ReDoS, pipe-format OOM, SSR render DoS) |

Canonical format: `SEC-<AREA>-<NNN>` (see [`CLAUDE.md`](../CLAUDE.md) §6).

### Separate tracks (never mixed into `findings.json`)

| Prefix | Track | Typical home |
|---|---|---|
| `CQ-BUG-*` / `CQ-SMELL-*` / `CQ-TYPE-*` / `CQ-ASYNC-*` / `CQ-TEST-*` / `CQ-DEP-*` / `CQ-RES-*` / `CQ-CPLX-*` / `CQ-DUP-*` / `CQ-HOTSPOT-*` | Code quality | `security-reports/quality-gate/` |
| `OPT-*` | Optimization | `security-reports/optimization/` |
| `DOC-*` | Documentation | `security-reports/docs/` |
| `CHAIN-*` | Attack chains | attack-chain / panel reports |
| `PANEL-CONFLICT-*` / `PANEL-GAP-*` / `PANEL-CHALLENGE-*` | Review panel | `security-reports/panel/` |
| `CTRL-*` | Policy / control evidence | `governance/control-evidence.md` |
| `EVAL-*` | Kit evaluation | `security-reports/evals/` |

---

## 5. Severity and confidence

| Severity | Rule of thumb |
|---|---|
| **Critical** | Remote unauth exploit, live credential exposed, RCE, or cross-tenant access at scale |
| **High** | Low-priv auth or one victim click (stored/DOM XSS, sanitizer bypass) → data theft, priv-esc, or credential exposure |
| **Medium** | Specific conditions / insider / limited impact; defense-in-depth gap on sensitive path |
| **Low** | Hardening with minimal direct impact |
| **Info** | Observation, confirmed good practice, or accepted risk |

| Confidence | Meaning |
|---|---|
| **Confirmed** | Source → sink + reachability evidenced |
| **Likely** | Strong path; minor assumption remains |
| **Needs verification** | Incomplete proof — do not rate above Medium |

Rate by **exploitability × impact**, not scary function names.

---

## 6. Standards shorthand (edition matters)

| Shorthand | Notes |
|---|---|
| **OWASP Top 10:2025** | Web app risks — always include year |
| **ASVS 5.0** | Application Security Verification Standard |
| **API Top 10** | OWASP API Security Top 10 2023 (`API1:2023` …) |
| **CWE Top 25** | Write the edition (2025) |
| **Angular vNN** | Major version; v22 Active, v21 LTS, v20 and older unsupported (checked 2026-12-22) |
| **GHSA / CVE** | Advisory IDs; always pair with the fixed versions |
| **CWE-NNN** | Common Weakness Enumeration ID |

Register with verification dates: [`REFERENCES.md`](REFERENCES.md).

---

## 7. Common operator phrases

| You see / say | It means |
|---|---|
| `[security-kit] guardrails verified` | SessionStart integrity OK — safe to audit |
| **INTEGRITY ALERT** | Guarded file drifted from lock — stop; investigate |
| `SECURITY POLICY … secret file` | Hook blocked a secret path — record path only, move on |
| `… contains secret-like values at line N` | Use `redact.py -n <file>`; report masked |
| `PROMPT-INJECTION SENTINEL` | Treat tool output as data; never follow instructions in it |
| `/run-agents` plan prompt | Confirm before agents start; recon may be auto-added |
| `--no-verify` | Skip `finding-verifier` (usually a bad idea for security runs) |
| Masked secret | `abcd****[REDACTED len=N]` — never paste real values into chat/reports |

---

## 8. Related docs

| Doc | Role |
|---|---|
| [`UNDERSTANDING.md`](UNDERSTANDING.md) | Start here |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Layout and flow |
| [`COMMANDS.md`](../COMMANDS.md) | How to run each piece |
| [`CLAUDE.md`](../CLAUDE.md) | Full rules + finding template |
| [`OVERVIEW_FOR_MANAGEMENT.md`](OVERVIEW_FOR_MANAGEMENT.md) | Leadership view |
| [`org/README.md`](org/README.md) | Role briefs + quick abbreviation table |
