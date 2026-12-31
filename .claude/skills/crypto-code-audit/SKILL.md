---
name: crypto-code-audit
description: "Static cryptography review for Angular apps, including SSR server.ts: password hashing on the server, WebCrypto and node:crypto usage, ECB/static IV, Math.random for tokens, JWT signing, timing-safe comparison, and TLS settings (rejectUnauthorized, NODE_TLS_REJECT_UNAUTHORIZED, nginx). No live TLS scanning. Preloaded by crypto-auditor."
---

# Cryptography code review (Angular)

Static review only. No `openssl s_client`, sslyze or live handshakes (CLAUDE.md §3).
Standards: NIST SP 800-63B, SP 800-52r2, SP 800-57, OWASP crypto cheat sheets.
Browser WebCrypto can protect data at rest in the client only weakly - keys in the SPA are public.
Server/`server.ts` crypto is the high-impact surface.

## Workflow
1. **Inventory** - Grep `**/*.{ts,js,mjs}` and server config for `node:crypto`, `createCipheriv`,
   `subtle`, `getRandomValues`, `Math.random`, `jsonwebtoken`, `jose`, `bcrypt`, `argon2`,
   `timingSafeEqual`, `rejectUnauthorized`, `NODE_TLS_REJECT_UNAUTHORIZED`. Build:
   purpose | primitive | mode | key size | key source | runtime (browser/SSR) | file:line.
2. **Passwords (server)** - argon2id or bcrypt (cost >= 12); never unsalted fast hashes. SPA must not
   hash passwords as the only control.
3. **Symmetric** - AEAD (`aes-256-gcm`, WebCrypto `AES-GCM`); flag ECB, CBC without MAC, static/reused
   IV, `Math.random` nonces, home-made XOR.
4. **Signing** - JWT algorithms pinned; no `none`; adequate secrets, never in `environment*.ts` that
   `fileReplacements` ships to `dist/**/browser`.
5. **Randomness** - tokens, reset codes, CSP nonces from `crypto.getRandomValues` / `randomBytes`, not
   `Math.random`.
6. **Comparison** - MACs and tokens compared with `timingSafeEqual` on the server, not `===`.
7. **Keys** - KMS/env on the server, rotated, never in the browser bundle.
8. **TLS** - `rejectUnauthorized: false` or `NODE_TLS_REJECT_UNAUTHORIZED=0`; weak ciphers in
   nginx/ingress; HSTS on the edge. Cite `browser-security-headers-csp-audit` for HSTS on HTML.
9. **Post-quantum readiness (Info)** - long-lived RSA/ECDH uses; not a vulnerability by itself.

## Checklist
- [ ] Crypto inventory
- [ ] Password hashing (if server in repo)
- [ ] Symmetric modes and IVs
- [ ] JWT/signing and key location
- [ ] CSPRNG for tokens
- [ ] Timing-safe compares
- [ ] TLS verification settings

## Common false positives
MD5/SHA-1 for non-security checksums; `Math.random` for UI jitter; TLS skip only in tests against a
local mock; WebCrypto used after a BFF already authenticated the user (still inventory it).

## Output contract
1. Files reviewed / areas not reviewed.
2. Crypto inventory table.
3. Findings in CLAUDE.md §6 format, area `APP` or `CONF` (or `CRED` for key handling), stating
   primitive, mode, and upgrade path; CWE (327, 328, 329, 330, 916, 295).
4. Clean checks.

## Self-check before returning
Every finding says what the primitive protects; a weak hash used for a non-security purpose is not
reported; no live handshake was run.

## Completeness
Apply the `report-completeness` standard on top of the output contract above: coverage ledger, checklist status for every step and bullet in this skill, every instance listed, no empty fields, reproducible inventories, and a reconciled completeness statement. Output without these is incomplete.
