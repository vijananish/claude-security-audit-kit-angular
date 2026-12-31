# Changelog

All notable changes to this kit are listed here. The format follows Keep a Changelog, and versions follow
semantic versioning.

## [1.1.0] - 2026-12-22

### Added
- First release of the **Angular edition**, built on the shared kit core (credential containment invariants
  INV-01…INV-10, guardrail hooks, verification, report-completeness rules) with stack-specific agents, skills,
  commands, a deliberately vulnerable fixture app and answer keys. AI/ML-specific lenses of the Python
  edition are not included.
- Stack facts (supported versions, current advisories, end-of-life dates) checked on 2026-12-22; sources in
  `docs/REFERENCES.md`.
- Repository files for publishing: `LICENSE` (MIT), `SECURITY.md`, `CONTRIBUTING.md`, this changelog, and a
  kit CI workflow (`.github/workflows/kit-ci.yml`).

### Changed
- The GitHub Actions review template lives in `templates/github-workflows/`; `install.sh` copies it into target
  repositories that have a `.github/` folder. It uses `actions/checkout@v6` and Gitleaks 8.30.1 (`gitleaks git`).

Size: 44 agents · 47 skills · 18 commands.
