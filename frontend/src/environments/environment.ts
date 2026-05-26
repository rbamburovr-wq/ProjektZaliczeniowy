export const environment = {
  production: true,
  // In the Docker setup the frontend nginx proxies /api to the backend container,
  // so relative URLs work both in dev (Angular CLI proxy) and in production.
  apiBaseUrl: '/api',
};
