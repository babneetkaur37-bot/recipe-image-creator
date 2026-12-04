import {
  AngularNodeAppEngine,
  createNodeRequestHandler,
  isMainModule,
  writeResponseToNodeResponse,
} from '@angular/ssr/node';
import express from 'express';
import { join } from 'node:path';

const browserDistFolder = join(import.meta.dirname, '../browser');
const app = express();
const angularApp = new AngularNodeAppEngine();

app.post('/api/generate-image', express.json({ limit: '16kb' }), async (req, res) => {
  try {
    const response = await fetch('http://127.0.0.1:8000/api/generate-image', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req.body ?? {}),
      signal: AbortSignal.timeout(125_000),
    });
    res.status(response.status).json(await response.json());
  } catch {
    res.status(502).json({ error: 'Could not reach the Python API. Check that FastAPI is running.' });
  }
});

app.use(express.static(browserDistFolder, { maxAge: '1y', index: false, redirect: false }));
app.use((req, res, next) => {
  angularApp.handle(req)
    .then((response) => response ? writeResponseToNodeResponse(response, res) : next())
    .catch(next);
});

if (isMainModule(import.meta.url) || process.env['pm_id']) {
  const port = process.env['PORT'] || 4000;
  app.listen(port, (error) => {
    if (error) throw error;
    console.log(`Recipe Image Studio running at http://localhost:${port}`);
  });
}

export const reqHandler = createNodeRequestHandler(app);
