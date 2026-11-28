<div align="center">

# NAGARPRAVAH

### AI-Powered Urban Disruption Intelligence & Smart City Coordination Platform

<p>
  <a href="https://nagarpravah.vercel.app"><img src="https://img.shields.io/badge/Live%20Frontend-Vercel-black?style=for-the-badge&logo=vercel" alt="Live frontend"></a>
  <a href="https://github.com/rohinichaudhary11/NagarPravah"><img src="https://img.shields.io/badge/Source-GitHub-181717?style=for-the-badge&logo=github" alt="GitHub repository"></a>
  <a href="http://localhost:8001/docs"><img src="https://img.shields.io/badge/API-FastAPI-009688?style=for-the-badge&logo=fastapi" alt="FastAPI docs"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=20232A" alt="React">
  <img src="https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/FastAPI-Python-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL%20%2B%20PostGIS-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL and PostGIS">
  <img src="https://img.shields.io/badge/Qdrant-Semantic%20Search-D32F2F?style=flat-square" alt="Qdrant">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker Compose">
</p>

<p><strong>From urban signals to smarter decisions.</strong></p>

</div>

NagarPravah is an India-focused command platform for collecting, mapping,
investigating and coordinating urban disruptions. It combines operational
incident intelligence, geospatial views, explainable analytics, semantic
knowledge retrieval and human-approved automation in a professional light-theme
workspace.

## Quick links

- **Live frontend:** [nagarpravah.vercel.app](https://nagarpravah.vercel.app)
- **Repository:** [github.com/rohinichaudhary11/NagarPravah](https://github.com/rohinichaudhary11/NagarPravah)
- **Local frontend:** [localhost:5173](http://localhost:5173)
- **Local API documentation:** [localhost:8001/docs](http://localhost:8001/docs)
- **Local Qdrant dashboard:** [localhost:6333/dashboard](http://localhost:6333/dashboard)

> The Vercel deployment currently hosts the frontend. The FastAPI backend,
> PostgreSQL/PostGIS database and Qdrant service must be deployed separately
> for public login and data-backed features.

## Platform capabilities

- Incident dashboard with filters, trends, severity and status views.
- India-wide Leaflet map with markers, popups, filters, navigation and current-location support.
- Lazy-loaded map bundle with dedicated Leaflet vendor chunks.
- Data-source catalog and synchronization logs.
- Explainable classification, duplicate detection, risk scoring and anomaly diagnostics.
- Knowledge base with TXT, DOCX and PDF ingestion, citations and source metadata.
- Qdrant semantic retrieval using `all-MiniLM-L6-v2`, with TF-IDF fallback when semantic services are unavailable.
- LangGraph supervisor workflow with execution logs and human approval.
- Simulated municipal RPA portal with auditable browser actions.
- Analytics summaries, heatmap data, CSV exports and PDF reports.
- Secure authentication with role-based access, invitation workflow, password reset, HttpOnly cookies and CSRF protection.
- Citizen complaints with ownership enforcement, validated attachments and privacy-safe responses.

## Architecture

```text
React + Vite + TypeScript
            │
            │ REST / credentialed cookies
            ▼
FastAPI + SQLAlchemy + LangGraph + RAG services
       │                         │
       ▼                         ▼
PostgreSQL/PostGIS          Qdrant vectors
```

The frontend lives in `frontend/`. The backend lives in `backend/app/` and is
organized around API routes, schemas, models, services, agents, retrieval,
analytics and integrations. Docker Compose provides reproducible local
PostgreSQL/PostGIS and Qdrant services.

## Run locally

Requirements: Node.js 22+, Python 3.12+, and Docker Desktop with Compose.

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

Open [http://localhost:5173](http://localhost:5173). API documentation is
available at [http://localhost:8001/docs](http://localhost:8001/docs).

## Production-style Compose

```powershell
docker compose -f docker-compose.prod.yml up --build
```

This exposes the frontend on port `8080` and the API on port `8001`. Configure
`.env` first and replace all development secrets and credentials before using
this configuration outside a local demo.

## Validation

```powershell
cd frontend
npm run build

cd ..\backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m pytest -q
```

The current frontend build passes without a Leaflet bundle-size warning. The
map is loaded with `React.lazy()` only when the Live City Map view is selected;
Vite emits separate map and Leaflet vendor chunks.

## Configuration

Copy [.env.example](.env.example) to `.env` for local development. Production
must provide a strong `AUTH_SECRET`, HTTPS cookie settings, credentialed CORS,
SMTP settings for email delivery, PostgreSQL/PostGIS access and Qdrant access.
Actual secrets are intentionally excluded from this repository.

Semantic retrieval uses the local `all-MiniLM-L6-v2` model and a 384-dimensional
Cosine collection named `nagar_pravah_knowledge`. Search responses identify
whether `qdrant-semantic` or `tfidf-fallback` retrieval was used.

## Security notes

- Passwords use Argon2id hashing.
- Authentication tokens are stored in HttpOnly cookies rather than browser storage.
- Administrative registration requires a secure, expiring, single-use invitation.
- Password-reset tokens are random, hashed at rest, time-limited and single-use.
- Complaint access is restricted to the owning citizen or authorized staff.
- Upload types and sizes are validated server-side.
- Production secrets are loaded from environment configuration and are never committed.

## License

This project is currently maintained as a private demonstration and engineering
portfolio project. Add a formal license before distributing it publicly.
