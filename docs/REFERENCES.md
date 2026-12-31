# References — sources behind the kit's agents and skills

The single source of truth for every external link the kit's documents cite.

Supports the kit's **44 agents · 47 skills · 18 commands**.

**How to maintain**
- Add a row here first, then cite it elsewhere.
- Agents run offline during audits.

Status: `ok` · `redirect-fixed` · `partial` · `unverified`.

## Application and API security
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| owasp-top10-2025 | OWASP Top 10:2025 | https://top10.owasp.org/2025/ | appsec-angular-auditor, identity-access-auditor, insecure-defaults-auditor | 2026-11-27 | redirect-fixed |
| owasp-asvs-5 | OWASP Application Security Verification Standard 5.0 | https://asvs.owasp.org/ | compliance-mapper, appsec-angular-auditor, identity-access-auditor | 2026-11-27 | redirect-fixed |
| owasp-api6-2023 | OWASP API6:2023 | https://api-security.owasp.org/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows | business-logic-abuse-auditor, api-surface-analyzer | 2026-11-27 | redirect-fixed |
| owasp-api-top10-2023 | OWASP API Security Top 10 2023 | https://api-security.owasp.org/editions/2023/en/0x11-t10 | api-surface-analyzer, identity-access-auditor, business-logic-abuse-auditor | 2026-11-27 | ok (gap search) |
| owasp-nhi-top10-2025 | OWASP Non-Human Identities Top 10 (2025) | https://owasp.org/www-project-non-human-identities-top-10/2025/ | identity-access-auditor | 2026-11-27 | ok (gap search) |
| owasp-cicd-top10 | OWASP Top 10 CI/CD Security Risks | https://owasp.org/projects/top-10-cicd-security-risks | supply-chain-config-auditor | 2026-11-27 | ok (gap search) |
| cwe-top25-2025 | 2025 CWE Top 25 | https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html | appsec-angular-auditor, supply-chain-config-auditor | 2026-11-27 | ok (gap search) |
| rfc8693 | RFC 8693: OAuth 2.0 Token Exchange | https://www.rfc-editor.org/rfc/rfc8693 | identity-access-auditor | 2026-11-27 | ok |

## Angular releases and 2025-2026 advisories
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| angular-releases | Angular versioning and releases (support policy, v22 Active, v21 LTS, v20 and older unsupported) | https://angular.dev/reference/releases | README, supply-chain-config-auditor, angular-quality-reviewer | 2026-12-22 | ok |
| angular-advisories | angular/angular GitHub security advisories (2025-2026 list) | https://github.com/angular/angular/security/advisories | README, angular-ssr-hydration-auditor, dom-sanitizer-bypass-auditor | 2026-12-22 | ok |
| angular-cli-advisories | angular/angular-cli GitHub security advisories (@angular/ssr, @angular/build) | https://github.com/angular/angular-cli/security/advisories | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| ghsa-x288 | GHSA-x288-3778-4hhx / CVE-2026-27739 SSRF and header injection in Angular SSR | https://github.com/angular/angular-cli/security/advisories/GHSA-x288-3778-4hhx | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| ghsa-q63q | GHSA-q63q-pgmf-mxhr / CVE-2025-62427 SSRF in Angular SSR | https://github.com/angular/angular-cli/security/advisories/GHSA-q63q-pgmf-mxhr | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| ghsa-f6mr | GHSA-f6mr-pjwc-34m4 / CVE-2026-88056 SSRF and cross-origin credential disclosure in SSR | https://github.com/angular/angular/security/advisories/GHSA-f6mr-pjwc-34m4 | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| ghsa-c5gg | GHSA-c5gg-3qwv-2g5v SSR XSS via split text nodes in raw-content elements (Dec 2026) | https://github.com/angular/angular/security/advisories/GHSA-c5gg-3qwv-2g5v | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| nvd-cve-2025-66035 | NVD CVE-2025-66035 HttpClient XSRF token leak via protocol-relative URLs | https://nvd.nist.gov/vuln/detail/CVE-2025-66035 | README, httpclient-interceptor-xsrf-auditor | 2026-12-22 | ok |
| nvd-cve-2025-59052 | NVD CVE-2025-59052 SSR platform injector race / cross-request leak | https://nvd.nist.gov/vuln/detail/CVE-2025-59052 | README, angular-ssr-hydration-auditor | 2026-12-22 | ok |
| nvd-cve-2026-22610 | NVD CVE-2026-22610 XSS via SVG script href | https://nvd.nist.gov/vuln/detail/CVE-2026-22610 | README, dom-sanitizer-bypass-auditor | 2026-12-22 | ok |
| ghsa-v4hv | GHSA-v4hv-rgfq-gp49 / CVE-2025-66412 stored XSS via SVG animation / MathML attributes | https://github.com/advisories/GHSA-v4hv-rgfq-gp49 | README, dom-sanitizer-bypass-auditor | 2026-12-22 | ok |
| ninja-squad-ng22 | What's new in Angular 22.0 (Ninja Squad) | https://blog.ninja-squad.com/2026/06/03/what-is-new-angular-22.0 | README | 2026-12-22 | ok |
| herodevs-2026-surge | HeroDevs: Angular's 2026 CVE surge, no patches for EOL apps | https://www.herodevs.com/blog-posts/angulars-2026-cve-surge-21-new-advisories-no-patches-for-eol-apps | README, angularjs-legacy-auditor | 2026-12-22 | ok |
| snyk-tinycolor-ngx | Snyk: embedded malicious code in tinycolor and ngx-bootstrap releases (Shai-Hulud, Sep 2025) | https://snyk.io/blog/embedded-malicious-code-in-tinycolor-and-ngx-bootstrap-releases-on-npm | README, supply-chain-config-auditor | - | unverified |

## Angular and browser security
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| angular-security | Angular security guide | https://angular.dev/best-practices/security | dom-sanitizer-bypass-auditor, angular-ssr-hydration-auditor | - | unverified |
| owasp-xss | OWASP Cross Site Scripting Prevention Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html | appsec-angular-auditor, dom-sanitizer-bypass-auditor | - | unverified |

## Classic compliance frameworks
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| nist-csf-2 | NIST Cybersecurity Framework 2.0 | https://www.nist.gov/cyberframework | compliance-mapper, OVERVIEW_FOR_MANAGEMENT.md | 2026-11-27 | ok |
| iso-27001 | ISO/IEC 27001 | https://www.iso.org/standard/27001.html | compliance-mapper, policy-control-evidence-auditor | 2026-11-27 | ok (landing page) |
| cis-controls-v8 | CIS Controls Version 8 | https://www.cisecurity.org/controls/v8 | compliance-mapper | 2026-11-27 | ok |

## Supply chain
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| package-hallucination | Package hallucinations by code-generating models | https://arxiv.org/abs/2406.10279 | supply-chain-config-auditor (slopsquatting) | 2026-11-27 | ok |

## Code quality
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| iso-25010-2023 | ISO/IEC 25010:2023 | https://www.iso.org/standard/78176.html | code-metrics-analyzer | 2026-11-27 | partial |
| sonarqube-qualities | SonarQube software qualities | https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-rules/software-qualities | code-metrics-analyzer | 2026-11-27 | ok (gap search) |
| sonarqube-metrics | SonarQube metrics | https://docs.sonarsource.com/sonarqube-server/latest/user-guide/code-metrics/metrics-definition/ | code-metrics-analyzer | 2026-11-27 | ok |

## Kit provenance
| ID | Title | URL | Used by | Verified | Status |
|---|---|---|---|---|---|
| claude-code | Claude Code | https://code.claude.com | README.md | - | unverified |
| claude-code-sandboxing | Claude Code Sandboxing | https://code.claude.com/docs/en/sandboxing | README.md | - | unverified |
| claude-code-owasp | agamm/claude-code-owasp | https://github.com/agamm/claude-code-owasp | README.md | - | unverified |
| awesome-claude-code-security | efij/awesome-claude-code-security | https://github.com/efij/awesome-claude-code-security | README.md | - | unverified |
| anthropic-cybersecurity-skills | mukul975/Anthropic-Cybersecurity-Skills | https://github.com/mukul975/Anthropic-Cybersecurity-Skills | README.md | - | unverified |
| claude-code-optimizer | t0dorakis/claude-code-optimizer | https://github.com/t0dorakis/claude-code-optimizer | README.md | - | unverified |

## Open follow-ups
- Re-verify `partial` and `unverified` rows.
- SOC 2: add a primary AICPA URL when chosen.
