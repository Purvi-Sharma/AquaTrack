# AquaTrack — 3D AI-Powered Aquarium Intelligence Platform

AquaTrack is a full-stack aquarium intelligence platform for **Freshwater**, **Saltwater (FOWLR)**, and **Coral Reef** aquariums. It pairs an interactive Three.js / React Three Fiber 3D underwater web application (including an **Aquarium Digital Twin**, **AI Early Warning System**, **Smart What-If Lab**, and **Shareable QR Aquarium Passport**) with a modular 12-app **Python Django 5 + Django REST Framework + PostgreSQL** backend and server-side **Google Gemini AI** integration.

---

## Architecture Overview

- **Frontend (`/src`)**: React 19, TypeScript, Vite, Tailwind CSS v4, React Router, Axios (in-memory JWT), Framer Motion (`motion/react`), Recharts, Three.js, React Three Fiber, Drei, and `qrcode`.
- **Backend (`/aquatrack_backend`)**: Python 3.12+, Django 5.x, Django REST Framework, PostgreSQL (`psycopg` + `dj-database-url`), SimpleJWT (with refresh rotation & blacklisting), WhiteNoise static file serving, Gunicorn WSGI server, `drf-spectacular` Swagger/OpenAPI docs, `django-cors-headers`, and server-side Gemini AI via the official Python `google-genai` SDK.

### Twelve Django Applications (`aquatrack_backend/`)
1. `accounts` — Registration, SimpleJWT login/refresh/logout, password reset, `UserProfile`, `Notification`
2. `aquariums` — `Aquarium`, `AquariumImage`, `digital-twin`, `passport` privacy & public read-only endpoint, `seed_demo_data`
3. `water_quality` — Category-specific `WaterParameterConfig`, `WaterTestRecord`, and `/early-warnings/` analysis
4. `livestock` — Fish, corals, plants, invertebrates, quarantine status & care logs
5. `compatibility` — `Species` reference table + `POST /api/compatibility/check/`
6. `maintenance` — Recurring `MaintenanceTask` + atomic `/complete/` action recording `MaintenanceHistory`
7. `calculators` — Validated server-side Volume, Water Change, Salinity, and `/what-if/` simulation endpoints
8. `equipment` — Hardware registry, warranties, wattage, and `EquipmentMaintenance` logs
9. `expenses` — Categorized spending ledger + aggregation summaries
10. `journal` — Growth logs with photo and before/after comparison image uploads
11. `analytics` — Aggregated real-database summaries + streaming CSV export (`/api/analytics/export/csv/`)
12. `ai_assistant` — `AIConversation`, `AIMessage`, and Gemini Copilot (`POST /api/ai/chat/`)

---

## Free Cloud Deployment Stack (Zero Credit Card Required)

| Layer | Free Service | Root / Directory | Entry / Config |
| --- | --- | --- | --- |
| **Frontend SPA** | **Vercel (Hobby Free)** | `/` (repo root) | `vercel.json`, `package.json` |
| **Backend API** | **Render (Web Service Free)** | `aquatrack_backend` | `render.yaml`, `aquatrack_backend/build.sh` |
| **Database** | **Neon PostgreSQL (Free)** | Managed Postgres | `DATABASE_URL` (`sslmode=require`) |
| **AI Service** | **Google Gemini API (Free Tier)** | Server-side only | `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-2.5-flash` |

### Free-Tier Platform Caveats to Know
1. **Render Free Web Service Cold Starts**: Render sleeps free web services after 15 minutes of inactivity; the first API request after idle takes ~30–50 seconds (the frontend Axios timeout is set to `45000ms` to absorb this).
2. **Ephemeral Media Filesystem on Render Free**: User-uploaded photos (`AquariumImage`, `JournalEntry` uploads) stored on Render's local disk reset on deploy/restart. Bundled demo showcase photos and all database rows in Neon PostgreSQL persist normally.
3. **Password Reset Emails**: Without an external SMTP service configured, password-reset endpoints queue tokens without sending live emails.

---

## Production Deployment Steps (GitHub → Neon → Render → Vercel)

### 1. Neon PostgreSQL (Free Database)
1. Create a free project on **Neon** (`neon.tech`).
2. Copy the **Pooled** or **Direct** PostgreSQL connection string (it must end with `?sslmode=require`, e.g., `postgresql://user:pass@ep-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require`).

### 2. Render Web Service (Free Backend)
- **Root Directory**: `aquatrack_backend`
- **Build Command**: `bash build.sh`
- **Start Command**: `gunicorn aquatrack_backend.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
- **Health Check Path**: `/api/health/`
- **Environment Variables on Render**:
  - `DJANGO_DEBUG=False`
  - `DJANGO_SECRET_KEY=<generate strong random 50+ char key>`
  - `DATABASE_URL=<your Neon PostgreSQL connection string>`
  - `GEMINI_API_KEY=<your Google AI Studio Gemini API key>`
  - `GEMINI_MODEL=gemini-2.5-flash`
  - `CORS_ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app`
  - `CSRF_TRUSTED_ORIGINS=https://<your-vercel-app>.vercel.app,https://<your-render-service>.onrender.com`
  - `AUTO_SEED_DEMO=true` (optional on first deploy to seed `demo_aquarist`, then change back to `false`)

### 3. Vercel (Free Frontend)
- **Framework Preset**: `Vite`
- **Root Directory**: `./`
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Environment Variable on Vercel**:
  - `VITE_API_BASE_URL=https://<your-render-service>.onrender.com`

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
