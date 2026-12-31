// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
// Bundled into the browser via fileReplacements in angular.json (production configuration).
export const environment = {
  production: true,
  apiBaseUrl: '/api',
  reportingDsn: 'https://svc_reporter:Wq7Lp2Zr9Tx4@reports.corp-internal.net/ingest',
  apiSecret: 'n4Vb8Kq2Mz6Xr1Ts',
  internalApiOrigin: 'http://crm.corp-internal.net:8080',
};
