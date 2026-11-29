# Civora

## See. Sense. Stay Ahead.

Civora is a citizen-first, AI-powered urban intelligence platform that helps people understand what is happening around them, discover nearby disruptions, report civic issues, and receive clear locality insights.

It turns community reports, geographic information, weather context, incident classification, duplicate detection, risk indicators, anomaly analysis, and knowledge resources into an understandable city experience.

> Civora is an independent community intelligence platform. It does not represent a government authority and does not replace official emergency or municipal services.

### Citizen experience

- Explore public incident reports without signing in.
- Browse a live OpenStreetMap-powered city map.
- Submit civic issues with location and optional evidence.
- Track personal reports and moderation status.
- Review locality patterns and clearly labelled insights.
- Learn about civic awareness, weather safety, and preparedness.

### Intelligence layer

- TF-IDF and Logistic Regression incident classification.
- Semantic and geographic duplicate suggestions.
- Explainable locality risk indicators.
- Isolation Forest anomaly detection.
- Urban impact relationships with evidence labels.
- LangGraph investigation workflow and source-grounded RAG where configured.

Predictions and possible impacts are labelled as estimates, experimental results, or unverified possibilities. Synthetic records are clearly identified.

---

<div align="center">

# Civora

### See. Sense. Stay Ahead.

<p>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=20232A" alt="React"></a>
  <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL"></a>
  <a href="https://postgis.net/"><img src="https://img.shields.io/badge/PostGIS-684F9B?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostGIS"></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"></a>
</p>

<p>
  <a href="https://qdrant.tech/"><img src="https://img.shields.io/badge/Qdrant-D32F2F?style=for-the-badge" alt="Qdrant"></a>
  <a href="https://www.sbert.net/"><img src="https://img.shields.io/badge/Sentence%20Transformers-FF6F00?style=for-the-badge" alt="Sentence Transformers"></a>
  <a href="https://python.langchain.com/docs/langgraph/"><img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge" alt="LangGraph"></a>
  <a href="https://en.wikipedia.org/wiki/Retrieval-augmented_generation"><img src="https://img.shields.io/badge/RAG-7C3AED?style=for-the-badge" alt="RAG"></a>
  <a href="https://leafletjs.com/"><img src="https://img.shields.io/badge/Leaflet-199900?style=for-the-badge&logo=leaflet&logoColor=white" alt="Leaflet"></a>
  <a href="https://playwright.dev/"><img src="https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge&logo=playwright&logoColor=white" alt="Playwright"></a>
  <a href="https://vercel.com/"><img src="https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Vercel"></a>
</p>

**From urban signals to smarter decisions.**

</div>

Civora is a citizen-first platform for discovering, mapping, understanding and
reporting urban disruptions through a professional, privacy-conscious city
experience.

🌐 **Live app:** [Civora](https://civora-ai-powered-urban-intelligence.vercel.app)

**[Key Features](#-key-features) · [How It Works](#-how-it-works) · [Quick Start Guide](#-quick-start-guide) · [API Reference](#-api-reference)**

---

## ✨ Key Features

### Incident Intelligence

- Searchable incident workspace with severity, status and location filters.
- Dashboard summaries, operational trends and evidence-labelled records.
- Explainable classification, duplicate detection, risk scoring and anomaly diagnostics.

### India GeoView

- India-wide Leaflet map for all available incident locations.
- Marker popups, tooltips, zoom, navigation, severity filters and current-location support.
- Lazy-loaded map component with separated Leaflet vendor chunks for a smaller initial bundle.

### Knowledge Base and RAG

- TXT, DOCX and PDF ingestion with document, page and chunk metadata.
- Local Sentence Transformer embeddings using all-MiniLM-L6-v2.
- Qdrant semantic search with 384-dimensional Cosine vectors.
- TF-IDF fallback when Qdrant or the embedding model is unavailable.
- Source-grounded excerpts with document names, page references and citations.

### Agentic Operations and RPA

- LangGraph supervisor, evidence and approval workflow.
- Persisted execution logs with human approval before sensitive actions.
- Simulated municipal portal with auditable Playwright browser workflows.

### Analytics and Citizen Services

- Analytics summaries, heatmap data, CSV exports and PDF reports.
- Secure citizen complaint submission, tracking and privacy-preserving access.
- Role-based administrative workspace with invitation and account-management flows.

### Security

- Argon2id password hashing and HttpOnly authentication cookies.
- CSRF protection, credentialed CORS and secure refresh/logout handling.
- Expiring, single-use administrative invitations and hashed password-reset tokens.
- Server-side upload validation and complaint ownership enforcement.

---

## 🧭 How It Works

~~~text
Urban signals, incidents and documents
                  │
                  ▼
        React + Vite command workspace
                  │  REST API + secure cookies
                  ▼
 FastAPI services ── LangGraph ── RAG retrieval
        │                              │
        ▼                              ▼
 PostgreSQL/PostGIS              Qdrant vectors
~~~

1. Operators capture incidents, upload source documents or review connected data.
2. The backend validates, persists and enriches records with geospatial and operational metadata.
3. RAG search creates local embeddings and retrieves relevant Qdrant chunks with citations.
4. Agent workflows pause for human approval before simulated municipal actions run.
5. Dashboards and reports turn the resulting evidence into coordinated decisions.

---

## 🚀 Quick Start Guide

### Requirements

- Node.js 22+
- Python 3.12+
- Docker Desktop with Compose

### Start PostgreSQL/PostGIS and Qdrant

~~~powershell
Copy-Item .env.example .env
docker compose up -d postgres qdrant
~~~

### Start the backend

~~~powershell
cd backend
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
~~~

### Start the frontend

In a second terminal:

~~~powershell
cd frontend
npm install
npm run dev
~~~

Open [http://localhost:5173](http://localhost:5173). API documentation is
available at [http://localhost:8001/docs](http://localhost:8001/docs).

### Production-style Compose

~~~powershell
docker compose -f docker-compose.prod.yml up --build
~~~

This exposes the frontend on port 8080 and the API on port 8001. Replace
development secrets before using this setup outside a local demonstration.

---

## 📜 Available Scripts and Checks

| Command | Purpose |
| --- | --- |
| npm run dev | Start the Vite development frontend. |
| npm run build | Type-check and build the production frontend. |
| python -m pytest -q | Run the backend test suite. |
| python -m alembic upgrade head | Apply database migrations. |
| python -m app.seed | Load deterministic local demo incident data. |
| docker compose up -d postgres qdrant | Start local data services. |

The current production frontend build passes without a Leaflet bundle-size
warning. Vite emits separate map and Leaflet vendor chunks.

---

## 🔐 Environment Variables

Use [.env.example](.env.example) as the local template. Production values must
be stored in the hosting provider secret manager.

| Variable | Purpose |
| --- | --- |
| DATABASE_URL | PostgreSQL/PostGIS connection string. |
| AUTH_SECRET | Strong server-side authentication secret. |
| FRONTEND_URL | Exact allowed browser origin for credentialed CORS. |
| COOKIE_SECURE | Enables Secure cookies behind HTTPS. |
| QDRANT_URL | Qdrant service URL. |
| QDRANT_API_KEY | Optional Qdrant authentication key. |
| EMBEDDING_MODEL | Local Sentence Transformer model name. |
| SMTP_HOST, SMTP_PORT | Email provider connection settings. |
| SMTP_USERNAME, SMTP_PASSWORD, SMTP_SENDER | Password reset and invitation email settings. |
| VITE_API_URL | Frontend API base URL. |

Never commit real credentials, tokens, private URLs or production secrets.

---

## 🔌 API Reference

The REST API is prefixed with /api/v1. Full interactive documentation is
available at /docs when the backend is running.

| Route | Purpose |
| --- | --- |
| /health | Service and database readiness. |
| /dashboard/summary, /dashboard/trends | Operational dashboard metrics. |
| /incidents, /incidents/{id} | Incident search and detail views. |
| /maps/incidents | Map-ready incident locations. |
| /knowledge/documents, /knowledge/upload | Knowledge document ingestion. |
| /knowledge/search | Semantic retrieval with TF-IDF fallback. |
| /auth/register, /auth/login, /auth/refresh, /auth/logout | Secure authentication lifecycle. |
| /auth/invitations, /auth/users | Administrative invitation and user management. |
| /complaints, /complaints/{id} | Citizen complaint workflow. |
| /analytics/summary, /analytics/heatmap, /analytics/report.pdf | Analytics and report exports. |
| /agents/runs, /automation/runs | Agentic and RPA workflows. |

---

## 🎨 Customising

- **Pilot geography:** Configure the default city and state through environment settings; the map supports India-wide navigation.
- **Knowledge retrieval:** Set the Qdrant collection, embedding model and semantic threshold through environment variables.
- **Demo records:** Use the backend seed command only for deterministic local demonstration data.
- **Email delivery:** Configure SMTP variables for real invitation and password-reset delivery; development mode uses the local email outbox.
- **Deployment:** Use Docker Compose for the complete local stack and Vercel for the frontend deployment.
- **Branding:** The interface uses the NagarPravah light-theme system and a shared visual mark across pages.

---

## 🛠️ Technology Stack

| Domain | Technologies Used |
| --- | --- |
| Client application | React, TypeScript, Vite, React Router, TanStack Query, Framer Motion |
| Maps and geospatial UI | Leaflet, React-Leaflet, OpenStreetMap, PostGIS |
| Backend API | Python, FastAPI, SQLAlchemy, Alembic, Pydantic |
| AI and retrieval | RAG, Qdrant, Sentence Transformers, scikit-learn TF-IDF |
| Agent workflows | LangGraph, approval gates, execution logs |
| Browser automation | Playwright, simulated municipal portal, RPA workflows |
| Data layer | PostgreSQL, PostGIS, Qdrant vectors |
| Deployment | Docker Compose, Nginx, Vercel |

---

## 📚 Documentation

- [Environment template](.env.example)
- [Frontend application](frontend/)
- [Backend application](backend/)
- [Production Compose](docker-compose.prod.yml)
- [Local Compose](docker-compose.yml)
- [Live frontend](https://nagarpravah.vercel.app)
- [GitHub repository](https://github.com/rohinichaudhary11/NagarPravah)

---

## 🤝 Contributing

Bug reports and improvements are welcome. Include reproduction steps, avoid
committing secrets or personal data, check relevant data-source licences and
run the frontend build plus backend tests before opening a pull request.

## 📄 License

No open-source license has been selected yet. All rights are reserved unless a
license is added to the repository.

<div align="center">

**NagarPravah · Smarter coordination for better cities.**

</div>
