# AquaTrack — 3D AI-Powered Aquarium Intelligence Platform

AquaTrack is a full-stack aquarium intelligence platform for **Freshwater**, **Saltwater (FOWLR)**, and **Coral Reef** aquariums. It pairs an interactive Three.js / React Three Fiber 3D underwater web application (including an **Aquarium Digital Twin**, **AI Early Warning System**, **Smart What-If Lab**, and **Shareable QR Aquarium Passport**) with a modular 12-app **Python Django 5 + Django REST Framework + PostgreSQL** backend and server-side **Google Gemini AI** integration.

---

## Architecture Overview

- **Frontend (`/src` + `/server.mjs`)**: React 19, TypeScript, Vite, Tailwind CSS v4, React Router, Axios (in-memory JWT), Framer Motion (`motion/react`), Recharts, Three.js, React Three Fiber, Drei, `qrcode`, and a lightweight Express production server (`server.mjs`) for SPA routing and `/healthz`.
- **Backend (`/aquatrack_backend`)**: Python 3.12+, Django 5.x, Django REST Framework, PostgreSQL (`psycopg` + `dj-database-url`), SimpleJWT (with refresh rotation & blacklisting), WhiteNoise static file serving, Gunicorn WSGI server, `drf-spectacular` Swagger/OpenAPI docs, `django-cors-headers`, `/api/health/` DB+AI probe, and server-side Gemini AI via the official Python `google-genai` SDK.

---

## Single-Platform Deployment on Railway (1 Project, 3 Services)

Host the entire stack inside **one Railway Project** with three services:

| Service | Root Directory | Railway Config File | Start Command | Healthcheck |
| --- | --- | --- | --- | --- |
| **`Postgres`** | Managed Railway Database | — | Managed PostgreSQL | Built-in |
| **`aquatrack-backend`** | `aquatrack_backend` | `/aquatrack_backend/railway.toml` | `gunicorn aquatrack_backend.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120` | `/api/health/` |
| **`aquatrack-frontend`** | `/` (repo root) | `/railway.toml` | `node server.mjs` | `/healthz` |

> **Important Monorepo Note:** On `aquatrack-backend`, set both **Root Directory** = `aquatrack_backend` AND **Settings → Config-as-code → Railway Config File** = `/aquatrack_backend/railway.toml` (Railway resolves config file paths from the repository root, not from the service's Root Directory).

### Required Variables in Railway

**On `aquatrack-backend`:**
- `DATABASE_URL` = `${{Postgres.DATABASE_URL}}`
- `DJANGO_SECRET_KEY` = strong random secret (never commit to git)
- `DJANGO_DEBUG` = `False`
- `FRONTEND_URL` = `https://${{aquatrack-frontend.RAILWAY_PUBLIC_DOMAIN}}`
- `GEMINI_API_KEY` = your Google AI Studio API key (server-side only)
- `GEMINI_MODEL` = `gemini-2.5-flash`

*(Railway automatically sets `PORT`, `RAILWAY_PUBLIC_DOMAIN`, and `RAILWAY_PRIVATE_DOMAIN`, which `settings.py` automatically permits in `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` along with `healthcheck.railway.app`. Database migrations run automatically via `preDeployCommand` before traffic switches.)*

**On `aquatrack-frontend`:**
- `VITE_API_BASE_URL` = `https://${{aquatrack-backend.RAILWAY_PUBLIC_DOMAIN}}`

---

## Local Development Setup

### Backend (`/aquatrack_backend`)
```bash
cd aquatrack_backend
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # Set DATABASE_URL (or local POSTGRES_*), DJANGO_DEBUG=True, GEMINI_API_KEY
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver 0.0.0.0:8000
```

### Frontend (`/`)
```bash
cp .env.example .env        # Set VITE_API_BASE_URL=http://127.0.0.1:8000
npm install
npm run dev
```
