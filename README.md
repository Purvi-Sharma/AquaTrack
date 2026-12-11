# AquaTrack — 3D AI-Powered Aquarium Management Ecosystem

AquaTrack is a full-stack aquarium management platform for **Freshwater**, **Saltwater (FOWLR)**, and **Coral Reef** aquariums. It pairs an interactive Three.js / React Three Fiber 3D underwater web application with a modular 12-app **Python Django 5 + Django REST Framework + PostgreSQL** backend and server-side **Gemini AI Aquarium Copilot**.

---

## Architecture Overview

- **Frontend (`/src`)**: React 19, TypeScript, Vite, Tailwind CSS v4, React Router, Axios (in-memory JWT), Framer Motion (`motion/react`), Recharts, Three.js, React Three Fiber, and Drei.
- **Backend (`/aquatrack_backend`)**: Python 3.12+, Django 5.x, Django REST Framework, PostgreSQL (`psycopg`), SimpleJWT (with refresh rotation & blacklisting), `drf-spectacular` Swagger/OpenAPI docs, `django-cors-headers`, and server-side Gemini AI via the official Python `google-genai` SDK.
- **No Node.js/Express Backend**: Node.js is used strictly to build/serve the React frontend; Django owns all backend business logic, authentication, database persistence, and Gemini API calls.

### Twelve Django Applications (`aquatrack_backend/`)
1. `accounts` — Registration, SimpleJWT login/refresh/logout, password reset, `UserProfile`, `Notification`
2. `aquariums` — `Aquarium`, `AquariumImage` (validated uploads), `seed_demo_data` management command
3. `water_quality` — Category-specific `WaterParameterConfig` and normalized `WaterTestRecord`
4. `livestock` — Fish, corals, plants, invertebrates, quarantine status & care logs
5. `compatibility` — `Species` reference table + `POST /api/compatibility/check/` (`compatible` / `potential_conflict` / `insufficient_info`)
6. `maintenance` — Recurring `MaintenanceTask` + atomic `/complete/` action recording `MaintenanceHistory`
7. `calculators` — Validated server-side Volume, Water Change, and Salinity calculator endpoints
8. `equipment` — Hardware registry, warranties, wattage, and `EquipmentMaintenance` logs
9. `expenses` — Categorized spending ledger + aggregation summaries
10. `journal` — Growth logs with photo and before/after comparison image uploads
11. `analytics` — Aggregated real-database summaries + streaming CSV export (`/api/analytics/export/csv/`)
12. `ai_assistant` — `AIConversation`, `AIMessage`, and `GeminiAquariumService` (`POST /api/ai/chat/`)

---

## Local Setup Instructions (Windows PowerShell)

### 1. Prerequisites
- **Python 3.12+** (`python --version`)
- **PostgreSQL 15+** running locally
- **Node.js 20+** (`node --version`)

### 2. Create the PostgreSQL Database
Open `psql` or pgAdmin and run:
```sql
CREATE DATABASE aquatrack_db;
CREATE USER aquatrack_user WITH PASSWORD 'your_strong_password';
ALTER ROLE aquatrack_user SET client_encoding TO 'utf8';
ALTER ROLE aquatrack_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE aquatrack_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE aquatrack_db TO aquatrack_user;
\c aquatrack_db
GRANT ALL ON SCHEMA public TO aquatrack_user;
```

### 3. Configure and Run the Django Backend (Windows PowerShell)
```powershell
cd aquatrack_backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit aquatrack_backend\.env with your PostgreSQL credentials, DJANGO_SECRET_KEY, and GEMINI_API_KEY

python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo_data
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

- **Swagger UI API Docs**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **Django Admin**: `http://127.0.0.1:8000/admin/`

### 4. Configure and Run the React Frontend (Windows PowerShell)
In a second terminal from the repository root:
```powershell
Copy-Item .env.example .env
# Ensure VITE_API_BASE_URL=http://127.0.0.1:8000
npm install
npm run dev
```
Open `http://localhost:3000`.

---

## Hackathon Demonstration Flow (10 Steps)

AquaTrack separates **Hackathon Demo Data** from real user accounts. You can either run `python manage.py seed_demo_data` and sign in as `demo_aquarist` via `/auth`, or click **Enter Demo Dashboard** directly in the preview sandbox:

1. **Immersive 3D Landing Page (`/`)**: Orbit the live 3D underwater aquarium and switch between Coral Reef, Planted Freshwater, and Saltwater FOWLR biomes.
2. **Enter Dashboard (`/app/dashboard`)**: Click **Enter Demo Dashboard** to open the workspace.
3. **Explore the 3D Aquarium**: Orbit, zoom, switch lighting (`Daylight` / `Actinic` / `Moon`), toggle camera presets, and click fish, corals, or equipment to inspect details.
4. **Select Reef Tank**: Ensure **Coral Spire 340L Reef** is active.
5. **View Water Parameters (`/app/water-quality`)**: Inspect reef-specific reference ranges, out-of-range alerts (Alkalinity 7.8 dKH, Nitrate 16.4 ppm), and the missing Magnesium indicator.
6. **Add a New Water Test**: Click **Add Water Test**, log new readings, and save.
7. **View Updated Charts**: Watch the dual-parameter comparison chart and testing history update immediately.
8. **Ask AI Copilot (`/app/copilot`)**: Ask *"Explain my latest water test results"* or *"Generate a safe weekly maintenance checklist"*.
9. **Add a Maintenance Task (`/app/maintenance`)**: Schedule a new task and complete an existing task.
10. **View Updated Timeline & Reports**: Inspect the updated activity timeline on `/app/dashboard`, compare Month-1 vs Month-6 reef photos in `/app/journal`, and export CSV/PDF reports in `/app/analytics`.

---

## Production Deployment Checklist

- Set `DJANGO_DEBUG=False`, a high-entropy `DJANGO_SECRET_KEY`, strict `DJANGO_ALLOWED_HOSTS`, and exact `CORS_ALLOWED_ORIGINS` (never wildcard).
- Run `python manage.py collectstatic --noinput` and serve Django behind Gunicorn (`gunicorn aquatrack_backend.wsgi:application --bind 0.0.0.0:8000`) + Nginx/Cloud Run with managed PostgreSQL and object storage for media uploads.
- Build the React SPA with `npm run build` and set `VITE_API_BASE_URL` to your deployed Django HTTPS endpoint.
