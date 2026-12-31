// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
import { AngularNodeAppEngine, createNodeRequestHandler, writeResponseToNodeResponse } from '@angular/ssr/node';
import express from 'express';

const app = express();
const angularApp = new AngularNodeAppEngine();
const pageCache = new Map<string, string>();
const SERVICE_TOKEN = process.env['CRM_SERVICE_TOKEN'];

app.use((req, _res, next) => {
  console.log('ssr request', req.method, req.url, JSON.stringify(req.headers));
  next();
});

app.get('/api/admin/users', async (_req, res) => {
  const upstream = await fetch('http://crm.corp-internal.net:8080/users?fields=all');
  res.json(await upstream.json());
});

app.get('/api/me', async (req, res) => {
  const origin = `${req.protocol}://${req.headers['x-forwarded-host'] ?? req.headers.host}`;
  const upstream = await fetch(`${origin}/internal/session`, {
    headers: { Authorization: `Bearer ${SERVICE_TOKEN}`, Cookie: req.headers.cookie ?? '' },
  });
  res.json(await upstream.json());
});

app.use(async (req, res, next) => {
  const cached = pageCache.get(req.path);
  if (cached) {
    res.send(cached);
    return;
  }
  const response = await angularApp.handle(req);
  if (!response) return next();
  const html = await response.clone().text();
  pageCache.set(req.path, html);
  await writeResponseToNodeResponse(response, res);
});

app.use((err: Error, _req: express.Request, res: express.Response, _next: express.NextFunction) => {
  res.status(500).json({ error: err.message, stack: err.stack });
});

app.listen(Number(process.env['PORT'] ?? 4000));
export const reqHandler = createNodeRequestHandler(app);
