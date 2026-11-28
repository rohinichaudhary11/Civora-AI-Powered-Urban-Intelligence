# NagarPravah

NagarPravah is an India-focused urban disruption intelligence platform. Its product promise is **From Urban Signals to Smarter Decisions.** The pilot city is Meerut, Uttar Pradesh, and the default timezone is Asia/Kolkata.

## Current implementation status

Phase 1 established the modular monorepo, professional light-theme shell, initial brand mark, FastAPI service, health endpoints, environment contract, and PostGIS-ready Compose service. Phase 2 added SQLAlchemy persistence, Alembic, a reproducible 500-record synthetic Meerut dataset, dashboard APIs, incident APIs, and connected frontend filters. Phase 3 adds React Leaflet GeoView with OpenStreetMap attribution, severity-colored markers, India-wide navigation, current-location support, map filters, marker popups, selected-incident context, and the `/api/v1/maps/incidents` endpoint.

Phase 4 adds the data-source catalog and sync-log API. Phase 5 adds explainable ML classification, duplicate detection, risk scoring, anomaly detection, and evaluation diagnostics. Phase 6 adds an evidence-labelled impact network. Phase 7 adds a knowledge base with PDF, DOCX, and TXT ingestion, citations, semantic Qdrant retrieval, and a TF-IDF fallback.

Phase 8 adds a LangGraph supervisor/evidence/approval workflow with persisted
execution logs. Phase 9 adds a simulated municipal portal and auditable portal
actions. Phase 10 adds analytics summaries plus CSV and PDF exports. Phase 11
adds focused backend tests and production Docker deployment files.

The map is loaded with `React.lazy()` only when the Live City Map view is selected. Vite emits separate `MapView` and `map-vendor` chunks for Leaflet and React-Leaflet, keeping the initial application bundle below the warning threshold. Leaflet and React-Leaflet are installed once and npm deduplicates their shared Leaflet dependency.

## Requirements

- Node.js 22+
- Python 3.12+
- Docker Desktop with Compose

## Run locally (PowerShell)

```powershell
Copy-Item .env.example .env
docker compose up -d postgres qdrant
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The shell shows the FastAPI health state. API documentation is available at http://localhost:8001/docs.

## Checks

```powershell
cd frontend
npm run build
cd ..\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m app.seed
..\.venv\Scripts\python.exe -c "from app.main import app; print(app.title)"
```

Qdrant is available at http://localhost:6333. The application creates the
`nagar_pravah_knowledge` collection on first use with 384-dimensional
`all-MiniLM-L6-v2` vectors and Cosine similarity. The embedding model is
downloaded and cached locally on first use; no paid embedding API is required.

Knowledge-base operations:

```text
POST /api/v1/knowledge/documents
POST /api/v1/knowledge/upload
GET  /api/v1/knowledge/documents
POST /api/v1/knowledge/search
POST /api/v1/knowledge/documents/{document_id}/reindex
DELETE /api/v1/knowledge/documents/{document_id}
```

Search responses identify `retrieval_method` as `qdrant-semantic` when Qdrant
and the embedding model are available, or `tfidf-fallback` when the semantic
services cannot be reached. Existing documents created before semantic
retrieval can be indexed with the reindex endpoint.

The database health endpoint performs a real PostGIS connection check. The seed command clears and recreates the labelled synthetic Meerut records using a fixed random seed; it must only be used for local demo data.

Production-oriented Compose can be started with `docker compose -f
docker-compose.prod.yml up --build`. It exposes the frontend on port 8080 and
the API on port 8001. Configure `.env` before using it; the default credentials
are suitable only for local demonstration.

Phase 2 API examples:

```text
GET /api/v1/dashboard/summary?city=Meerut
GET /api/v1/dashboard/trends?city=Meerut&days=7
GET /api/v1/incidents?city=Meerut&page_size=25&severity=Critical
GET /api/v1/incidents/NP-MRT-0001
```

## Phase 3 map notes

The incident coordinates are generated synthetic demo coordinates within the Meerut pilot bounding area. A marker establishes the stored geographic position only; it does not prove a road blockage, service impact, or official observation. The base map is OpenStreetMap and carries attribution in the map UI.

## Authentication and citizen services

Migration `0007_auth_rbac` adds users, roles, permissions, refresh tokens and
audit logs. Migration `0008_security_citizen_services` adds single-use
administrative invitations, hashed password-reset tokens, complaints and
validated complaint attachments. Public registration creates only Citizen
accounts. Administrative accounts must be created through an authorized
invitation or administrator workflow.

Authentication uses Argon2id password hashes and HttpOnly cookies. The browser
does not persist access or refresh tokens in localStorage/sessionStorage. Set
`AUTH_SECRET` to a strong secret of at least 32 characters in deployment
secrets; `.env.example` contains placeholders only. Set `ENVIRONMENT=production`
and `COOKIE_SECURE=true` behind HTTPS. Configure `SMTP_HOST`, `SMTP_PORT`,
`SMTP_USERNAME`, `SMTP_PASSWORD`, and `SMTP_SENDER` for real password-reset and
invitation email delivery. In development only, `DEV_EMAIL_OUTBOX=true` writes
test messages to `backend/runtime/email-outbox`; tokens are never returned by
the HTTP API.

Authentication endpoints include:

```text
POST /api/v1/auth/register
POST /api/v1/auth/register/invited
POST /api/v1/auth/login
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
GET  /api/v1/auth/me
POST /api/v1/auth/invitations
POST /api/v1/auth/password/forgot
POST /api/v1/auth/password/reset
GET  /api/v1/auth/users

POST /api/v1/complaints
GET  /api/v1/complaints
GET  /api/v1/complaints/{complaint_id}
PATCH /api/v1/complaints/{complaint_id}/status
```

## Architecture direction

`frontend/` owns the React/Vite client and reusable shell components. `backend/app/` will be divided into API routes, schemas, models, services, agents, RAG, ML, integrations, automation, and database modules as phases add those capabilities. PostgreSQL/PostGIS is isolated in Compose so the local demo remains reproducible without external services.
