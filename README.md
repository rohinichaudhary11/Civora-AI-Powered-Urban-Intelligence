# 🏙️ NagarPravah — Urban Disruption Intelligence

<div align="center">

### AI-Powered Urban Disruption Intelligence & Smart City Coordination Platform

<p>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React%2019-61DAFB?style=for-the-badge&logo=react&logoColor=20232A" alt="React 19"></a>
  <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL"></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"></a>
</p>

<p>
  <a href="https://nagarpravah.vercel.app"><img src="https://img.shields.io/badge/🌐%20Live%20App-nagarpravah.vercel.app-111827?style=flat-square" alt="Live app"></a>
  <a href="https://github.com/rohinichaudhary11/NagarPravah"><img src="https://img.shields.io/badge/📦%20Source-GitHub-181717?style=flat-square&logo=github" alt="Source code"></a>
  <img src="https://img.shields.io/badge/Status-Active-22C55E?style=flat-square" alt="Project status">
</p>

**From urban signals to smarter decisions.**

</div>

NagarPravah helps municipal teams collect, map, investigate and coordinate
urban disruptions from a single operational workspace. It combines incident
intelligence, geospatial analysis, explainable analytics, semantic knowledge
retrieval and human-approved automation in a clean light-theme interface.

> **Deployment note:** The public Vercel link currently hosts the frontend.
> The FastAPI backend, PostgreSQL/PostGIS database and Qdrant service are
> available through the local Docker Compose setup and must be deployed
> separately for public authentication and live data operations.

## 🔗 Quick links

<div align="center">

| Resource | Link |
| --- | --- |
| Live frontend | [nagarpravah.vercel.app](https://nagarpravah.vercel.app) |
| GitHub repository | [rohinichaudhary11/NagarPravah](https://github.com/rohinichaudhary11/NagarPravah) |
| Local frontend | [localhost:5173](http://localhost:5173) |
| Local API documentation | [localhost:8001/docs](http://localhost:8001/docs) |
| Local Qdrant dashboard | [localhost:6333/dashboard](http://localhost:6333/dashboard) |

</div>

## ✨ Key features

- Incident dashboard with severity, status, search, trends and operational summaries.
- India-wide Leaflet GeoView with markers, popups, filters, zoom, navigation and current-location support.
- Lazy-loaded map bundle with separate Leaflet and React-Leaflet vendor chunks.
- Data-source catalog, sync logs and evidence-labelled operational data.
- Explainable classification, duplicate detection, risk scoring and anomaly diagnostics.
- Knowledge base with TXT, DOCX and PDF ingestion, citations and source metadata.
- Qdrant semantic retrieval using `all-MiniLM-L6-v2`, with TF-IDF fallback when semantic services are unavailable.
- LangGraph supervisor workflow with persisted execution logs and human approval.
- Simulated municipal RPA portal with auditable browser actions.
- Analytics summaries, heatmap data, CSV exports and PDF reports.
- Secure RBAC authentication, administrative invitations, password reset and HttpOnly cookies.
- Citizen complaints with ownership enforcement, validated attachments and privacy-safe responses.

## 🧭 How it works

```text
Signals and documents
          │
          ▼
React + Vite command workspace
          │  REST API + credentialed cookies
          ▼
FastAPI services ── LangGraph workflows ── RAG retrieval
          │                                  │
          ▼                                  ▼
PostgreSQL/PostGIS                       Qdrant vectors
```

The `frontend/` application owns the React workspace and reusable UI. The
`backend/app/` service owns API routes, schemas, persistence, analytics,
agents, retrieval, automation and security. Docker Compose provides the local
PostgreSQL/PostGIS and Qdrant services.

## 🚀 Quick start guide

### Requirements

- Node.js 22+
- Python 3.12+
- Docker Desktop with Compose

### 1. Configure the environment and services

```powershell
Copy-Item .env.example .env
docker compose up -d postgres qdrant
```

### 2. Start the backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### 3. Start the frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The API explorer is
available at [http://localhost:8001/docs](http://localhost:8001/docs).

## 🐳 Production-style local deployment

```powershell
docker compose -f docker-compose.prod.yml up --build
```

The production-style stack exposes the frontend on port `8080` and the API on
port `8001`. Configure `.env` first and replace all development secrets before
using it outside a local demonstration.

## 🔌 API reference

The REST API is prefixed with `/api/v1`. The main operations include:

| Area | Routes |
| --- | --- |
| Dashboard | `/dashboard/summary`, `/dashboard/trends` |
| Incidents | `/incidents`, `/incidents/{id}`, `/maps/incidents` |
| Knowledge base | `/knowledge/documents`, `/knowledge/upload`, `/knowledge/search` |
| Authentication | `/auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me` |
| Administration | `/auth/invitations`, `/auth/users` |
| Complaints | `/complaints`, `/complaints/{id}`, `/complaints/{id}/status` |
| Analytics | `/analytics/summary`, `/analytics/heatmap`, `/analytics/report.pdf` |
| Operations | `/agents/runs`, `/automation/runs` |

## 🧪 Validation

```powershell
cd frontend
npm run build

cd ..\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m pytest -q
```

The frontend build passes without a Leaflet bundle-size warning. The map is
loaded with `React.lazy()` only when the Live City Map view is selected, while
Vite emits dedicated map and Leaflet vendor chunks.

## 🔐 Configuration and security

Copy [.env.example](.env.example) to `.env` for local development. Production
must provide a strong `AUTH_SECRET`, HTTPS cookie settings, credentialed CORS,
SMTP settings, PostgreSQL/PostGIS access and Qdrant access. Actual secrets are
intentionally excluded from this repository.

- Passwords use Argon2id hashing.
- Authentication tokens use HttpOnly cookies instead of browser storage.
- Administrative registration requires an expiring, single-use invitation.
- Password-reset tokens are random, hashed at rest, time-limited and single-use.
- Complaint access is restricted to the owning citizen or authorized staff.
- Upload types and sizes are validated server-side.
- Production secrets are loaded from environment configuration and never committed.

Semantic retrieval uses the local `all-MiniLM-L6-v2` model and a
384-dimensional Cosine collection named `nagar_pravah_knowledge`. Search
responses identify whether `qdrant-semantic` or `tfidf-fallback` retrieval was
used.

## 🛠️ Technology stack

| Domain | Technologies |
| --- | --- |
| Client application | React 19, TypeScript, Vite, React Router, TanStack Query, Leaflet, Framer Motion |
| Backend API | Python 3.12+, FastAPI, SQLAlchemy, Alembic, Pydantic |
| Intelligence | Sentence Transformers, scikit-learn TF-IDF, LangGraph, Qdrant |
| Data and maps | PostgreSQL, PostGIS, OpenStreetMap, Qdrant vectors |
| Automation | Playwright, simulated municipal portal, approval workflows |
| Deployment | Docker Compose, Nginx, Vercel frontend deployment |

## 🤝 Contributing

Bug reports and improvements are welcome. Include reproduction steps, avoid
committing secrets or raw personal data, and run the relevant frontend and
backend checks before opening a pull request.

## 📄 License

No open-source license has been selected yet. All rights are reserved unless a
license is added to the repository.

<div align="center">

**NagarPravah · Smarter coordination for better cities.**

</div>
