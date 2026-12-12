import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express from 'express';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const distDir = path.join(__dirname, 'dist');
const indexHtmlPath = path.join(distDir, 'index.html');

const port = Number(process.env.PORT) || 3000;
const host = '0.0.0.0';

function normalizePublicUrl(rawValue) {
  const trimmed = (rawValue || '').trim().replace(/\/+$/, '');
  if (!trimmed) return '';
  const withScheme = /^https?:\/\//i.test(trimmed)
    ? trimmed
    : /^(localhost|127\.0\.0\.1)(:\d+)?$/i.test(trimmed)
      ? `http://${trimmed}`
      : `https://${trimmed}`;
  try {
    const parsed = new URL(withScheme);
    if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') return '';
    return parsed.toString().replace(/\/+$/, '');
  } catch {
    return '';
  }
}

const runtimeApiBaseUrl = normalizePublicUrl(
  process.env.VITE_API_BASE_URL || process.env.BACKEND_URL || ''
);

const app = express();
app.disable('x-powered-by');

app.use((_req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  res.setHeader('X-Frame-Options', 'SAMEORIGIN');
  next();
});

app.get('/healthz', (_req, res) => {
  res.status(200).json({
    status: 'ok',
    service: 'aquatrack-frontend',
    api_configured: Boolean(runtimeApiBaseUrl),
  });
});

app.use(
  express.static(distDir, {
    index: false,
    maxAge: '1h',
    setHeaders: (res, filePath) => {
      if (filePath.includes(`${path.sep}assets${path.sep}`)) {
        res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
      }
    },
  })
);

app.get('*', (_req, res) => {
  if (!fs.existsSync(indexHtmlPath)) {
    res.status(503).send('Frontend build not found. Run npm run build first.');
    return;
  }

  let html = fs.readFileSync(indexHtmlPath, 'utf8');
  if (runtimeApiBaseUrl) {
    const serialized = JSON.stringify(runtimeApiBaseUrl).replace(/</g, '\\u003c');
    const injection = `<script>window.__AQUATRACK_API_BASE_URL__=${serialized};</script>`;
    html = html.includes('</head>') ? html.replace('</head>', `${injection}</head>`) : `${injection}${html}`;
  }

  res.setHeader('Cache-Control', 'no-store');
  res.type('html').send(html);
});

app.listen(port, host, () => {
  console.log(`AquaTrack frontend listening on http://${host}:${port}`);
});
