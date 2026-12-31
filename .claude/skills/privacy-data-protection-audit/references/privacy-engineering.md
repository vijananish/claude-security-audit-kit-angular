# Privacy engineering reference (area PRIV) - Angular

Companion to `../SKILL.md`. Baseline: `../../angular-app-security/references/privacy-pii.md`.

## 1. Discovery patterns
| Landing place | Patterns |
|---|---|
| Forms / DTOs | `FormControl`, `formControlName`, interfaces with `email`, `phone`, `dob`, `health`, `lat` |
| Browser storage | `localStorage`, `sessionStorage`, IndexedDB, NgRx persist |
| SSR | `TransferState`, `makeStateKey`, HttpTransferCache |
| Service worker | `ngsw-config.json` `dataGroups` |
| HTTP | `HttpClient` payloads |
| Analytics / replay | gtag, Segment, Hotjar, FullStory, LogRocket |
| Error trackers | `@sentry/angular` |
| Geolocation | `navigator.geolocation` |
| Consent | cookie banner, `consent` flags |

## 2-8
Use the same category tiers, erasure checklist (including web storage, NgRx and service-worker caches
cleared on logout), de-identification, region facts, LINDDUN and regulation-to-control tables as a
privacy review of a browser app. Severity: whole user objects in `localStorage` or SSR HTML is High;
emails in URLs Medium; real PII in fixtures High (path + types only).
