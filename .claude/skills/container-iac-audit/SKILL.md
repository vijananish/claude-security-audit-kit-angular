---
name: container-iac-audit
description: "Static review of how an Angular app (static SPA or SSR) is packaged and deployed: Dockerfiles and .dockerignore, docker-compose, Kubernetes and Helm, Terraform for hosting buckets/CDN, public assets, secrets in images, source maps in dist, and SSR Node process hardening. Files only. Preloaded by container-iac-auditor."
---

# Container and infrastructure-as-code audit (Angular)

Static files only. No cloud CLI, kubectl, or live cluster calls (CLAUDE.md §3 rules 7 and 11).
Map to CIS Docker / Kubernetes / cloud Foundations benchmarks by control name. Use
`security-reports/raw/{hadolint.json,checkov*.json,trivy*.json}` if present.
SSR host allowlisting in `angular.json` is also reviewed by `angular-ssr-hydration-audit`; here cover
how the image and orchestrator run that process.

## Workflow
1. **Inventory** - `Dockerfile*`, `.dockerignore`, `docker-compose*.yml`, `k8s/`, `charts/`, `helm/`,
   `kustomization.yaml`, `*.tf`, `*.tfvars` (path only - never open), CloudFormation/CDK, `nginx`
   configs, `firebase.json`, CDN/bucket IaC.
2. **Dockerfile** - Node base pinned by digest for SSR (or nginx/static for SPA); multi-stage;
   `ng build` in the builder; runner copies only the built server output and `dist/**/browser` (not
   the TypeScript sources or `.env`); non-root `USER`; no secrets in `ARG`/`ENV`/`RUN`;
   `.dockerignore` excludes `.env`, `.git`, keys, `security-reports/`; source maps not copied into the
   image if they should not ship; `HEALTHCHECK` that does not leak; `COPY` not `ADD` for local files.
3. **Compose** - internal services not published on 0.0.0.0; no Docker socket; secrets outside git.
4. **Kubernetes / Helm** - `runAsNonRoot`, drop capabilities, NetworkPolicy, resource limits, ingress
   TLS, secrets from an external store, SSR `allowedHosts` / `NG_ALLOWED_HOSTS` set (never `*`).
5. **Cloud IaC** - buckets/CDN not accidentally public for private assets; SPA fallback must not
   serve `*.map` if maps are uploaded; IAM least privilege; IMDSv2; logging on; state backend encrypted.
6. **Static hosting and SSR process** - `try_files` SPA fallback; TLS termination documented;
   `trust proxy` only behind a controlled proxy; Node process non-root.

## Checklist
- [ ] Inventory of container and IaC files
- [ ] Dockerfile multi-stage, non-root, no secrets, maps policy
- [ ] Compose exposure
- [ ] Kubernetes/Helm hardening
- [ ] Cloud buckets/CDN/IAM
- [ ] SPA fallback and SSR allowedHosts in deployment files

## Common false positives
Root in a build stage that is not the final stage; `latest` tags in local-only compose;
`fileReplacements` during `ng build` (expected; still check no secrets are replaced in).

## Output contract
1. Files reviewed / areas not reviewed.
2. Findings in CLAUDE.md §6 format, area `CONF` (secrets in images/manifests: `CRED`), each stating
   misconfiguration -> reachable identity or data -> blast radius, with the exact file fix.
3. Clean checks.

## Self-check before returning
No cloud command was run; every finding points at a file line, not at a live resource.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
