# Documentation templates (Angular)

## README
Purpose, Angular version, `npm ci`, `ng serve` or `npm start`, tests (`ng test` / `npm test`), `src/app` map.

## ARCHITECTURE
Browser app, guards, interceptors, API base from environment, optional SSR `server.ts`.

## CONFIGURATION
`environment.ts` / `environment.prod.ts` keys (all public after `fileReplacements`) and server env names for SSR.

## API
HttpClient methods: path, auth, DTO, errors. SSR routes if present.

## RUNBOOK / ADR
Same structure as other kits. Document `ng test` and `ng build` for humans; audits never run them without approval.

Do not add an AI.md for this kit.
