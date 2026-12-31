# Documentation standards - what "complete" means (Angular)

Area codes are used in `DOC-<AREA>-<NNN>` IDs. There is no DOC area named AI.

## 1. Audiences
New engineer, maintainer, API consumer of the backend the app calls, on-call, security reviewer, leadership.

## 2. ONBOARD
Angular CLI version from `package.json` / `angular.json`, `ng serve` / `npm start` / test commands that exist,
`src/app` map, environments setup. Commands must match files on disk.

## 3. ARCH
Browser app, optional SSR `server.ts`, API base URL, auth flow, state, interceptors. Trust boundary: browser vs API.

## 4. API
Document the HTTP APIs the Angular services call: method, path, auth, request/response DTO, errors.
SSR routes on `server.ts` if present. Untyped `any` payloads are a gap.

## 5. CONFIG
Table of `environment.ts` / `environment.prod.ts` keys and server `process.env` names (for SSR).
Public environment files are not secret stores. `.env.example` only for server-side names.

## 6. OPS
`ng build` as a human/CI step, hosting, health, logs, runbooks.

## 7-13
SEC, DECISION, CODE (TSDoc on services/guards/interceptors), DRIFT (`environment*.ts` keys vs docs), safety, Diataxis.
