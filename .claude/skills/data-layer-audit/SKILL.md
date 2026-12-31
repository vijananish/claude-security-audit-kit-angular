---
name: data-layer-audit
description: "Data-layer security method for Angular apps that talk to a backend or BFF: raw query and operator injection on the server, tenant isolation, database privileges and TLS, encryption of stored tokens, caches keyed without tenant, object storage, and database-level personal-data protection. Cross-store privacy is owned by privacy-data-protection-auditor. Preloaded by data-layer-auditor."
---

# Data-layer audit (Angular)

Angular components and services call APIs. This skill reviews the **server/BFF data access** the repo
actually ships (Nest, Express in `server.ts`, or co-located API), plus client-visible query
construction. Browser code must not assemble SQL.

References: `../angular-app-security/references/angular-sinks.md`,
`../angular-app-security/references/privacy-pii.md`,
`../angular-app-security/references/credential-containment.md` INV-08.

If no server data access exists in the repo, return a data-store inventory of client-side stores only
(IndexedDB, NgRx persist) and mark server query checks Not applicable with the searches run. Client
store privacy depth belongs to `privacy-data-protection-audit`.

## Workflow
1. **Inventory** data stores, drivers and connection setup: TLS, credentials source, pool. Include
   SSR server connections and any BFF.
2. **Queries** - every raw/string-built query on the server (`query(\`...${x}\`)`, string-built
   `ORDER BY`, Mongo filters from `req.body`). Client code concatenating query strings for an API is
   a contract smell; injection lives on the server.
3. **Tenant isolation** - how scoping is enforced; hunt admin helpers, jobs, exports and caches keyed
   without tenant. Guards do not enforce tenant filters.
4. **Privileges** - app connects as owner/superuser? migrations with app credentials?
5. **Sensitive fields** - password hashing; tokens encrypted; PII masked in logs. Tokens in
   `localStorage` are INV-08 for secrets; here cover server-side token tables.
6. **Caches** - Redis/session stores without auth/TLS, sensitive data without TTL, keys without tenant.
   SSR `HttpTransferCache` personal data is owned by `angular-ssr-hydration-audit` - cross-reference.
7. **Object storage** - public buckets, presigned URL lifetimes, user-controlled keys.
8. **Privacy (database level only)** - field encryption, retention, deletes that remove rows.
   Cross-store erasure belongs to `privacy-data-protection-audit`.

## SQL and row-level security details
- Parameterise dynamic queries; allowlist `ORDER BY` columns.
- RLS on tenant tables if Postgres/Supabase is used from a BFF; app role not table owner.
- `SELECT *` of sensitive tables into API responses.

## Breach blast radius
Tier T1-T5 as in the gold method. Do not estimate fines.

## Checklist
- [ ] Store inventory
- [ ] Raw queries / operator injection on the server
- [ ] Tenant isolation paths
- [ ] DB privileges and TLS
- [ ] Sensitive field handling
- [ ] Caches and object storage
- [ ] DB-level privacy

## Common false positives
Parameterized ORM queries; tenant filter in a shared repository the code actually uses; no DB in this
repo (N/A, not a Gap).

## Output contract
1. Files reviewed / areas not reviewed.
2. Data-store inventory (store | driver | TLS | credential NAME | tenancy mechanism).
3. Findings in CLAUDE.md §6 format, areas `DATA` and `PRIV`, numbered from 001 per area.
4. Clean checks (with `file:line`).

## Self-check before returning
Each tenant-isolation finding names the query path that skips scoping and the entry point that
reaches it.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
