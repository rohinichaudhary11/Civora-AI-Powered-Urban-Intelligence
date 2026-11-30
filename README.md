<div align="center">

# 🌆 Civora

### See. Sense. Stay Ahead.

**AI-powered urban intelligence for citizens**

Understand what is happening around you, make sense of city signals, and participate in building better communities.

<p>
  <a href="https://civora-city.vercel.app"><img src="https://img.shields.io/badge/Live%20App-Civora-0F766E?style=for-the-badge" alt="Live Civora app"></a>
  <a href="https://github.com/rohinichaudhary11/Civora-AI-Powered-Urban-Intelligence"><img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub repository"></a>
  <a href="https://civora-api-h5jn.onrender.com/api/v1/health"><img src="https://img.shields.io/badge/API-Health%20Check-2563EB?style=for-the-badge" alt="API health check"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=20232A" alt="React">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/React%20Router-CA4245?style=flat-square&logo=reactrouter&logoColor=white" alt="React Router">
  <img src="https://img.shields.io/badge/React%20Query-FF4154?style=flat-square&logo=reactquery&logoColor=white" alt="React Query">
  <img src="https://img.shields.io/badge/Framer%20Motion-EF008F?style=flat-square&logo=framer&logoColor=white" alt="Framer Motion">
  <img src="https://img.shields.io/badge/Leaflet-199900?style=flat-square&logo=leaflet&logoColor=white" alt="Leaflet">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/PostGIS-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostGIS">
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Vercel-000000?style=flat-square&logo=vercel&logoColor=white" alt="Vercel">
  <img src="https://img.shields.io/badge/Render-46E3B7?style=flat-square&logo=render&logoColor=111827" alt="Render">
</p>

</div>

---

## 🏙️ Overview

Civora is a citizen-first urban intelligence platform that turns scattered city information into clear, useful context. Citizens can explore nearby incidents, understand locality patterns, report civic issues, and learn from evidence-backed knowledge in one accessible experience.

> ⚠️ Civora is an independent civic information platform. It is not a government authority and does not replace official emergency or public-service channels.

## ✨ What Civora offers

- 👀 **See:** Explore reports, disruptions, maps, and locality updates.
- 🧭 **Sense:** Review AI-assisted classification, risk signals, trends, and connected impacts.
- 🚀 **Stay ahead:** Follow clear status, confidence, verification, and participation cues.
- 🙋 **Participate:** Submit civic issues with location, context, and optional evidence.
- 📚 **Learn:** Search civic knowledge and inspect document provenance before relying on it.

## 🌟 Key features

### For citizens

- 📱 Responsive desktop and mobile-friendly experience.
- 🗺️ Interactive live city map with locality-focused discovery.
- 📝 Civic issue reporting and complaint tracking.
- 🔎 Search and filtering for incidents and updates.
- ✅ Clear status, severity, confidence, and verification indicators.

### For civic teams

- 📊 Dashboard summaries, trends, and analytics reports.
- 🏷️ Incident classification and severity estimation.
- ♻️ Duplicate-report detection and locality anomaly signals.
- 🔗 Impact-network views for connected urban issues.
- 🤖 Agentic investigation and approval-ready workflows.
- 📄 CSV and PDF reporting support.

### Trust and privacy

- 🔐 Secure authentication with an eight-character minimum password requirement.
- 🛡️ Role-aware access and secure cookie-based sessions.
- 🧑‍🤝‍🧑 Privacy-conscious citizen reporting.
- 📢 Clear separation between community intelligence and official advisories.

## 🧩 Architecture

```text
React + TypeScript + Vite
        │
        │ REST API + secure cookies
        ▼
FastAPI + Pydantic + SQLAlchemy
        │
        ├── PostgreSQL + PostGIS
        ├── scikit-learn intelligence services
        ├── Knowledge ingestion and retrieval
        ├── LangGraph workflow orchestration
        └── OpenStreetMap + Leaflet mapping
```

## 🛠️ Technology stack

| Layer | Technologies |
| --- | --- |
| 🎨 Frontend | React, TypeScript, Vite, React Router, React Query, Framer Motion |
| 🗺️ Mapping | Leaflet, React Leaflet, OpenStreetMap |
| ⚡ Backend | Python, FastAPI, Pydantic, SQLAlchemy, Alembic |
| 🧠 Intelligence | scikit-learn, LangGraph, retrieval workflows |
| 📄 Documents | PyMuPDF, python-docx, ReportLab |
| 🔐 Security | Argon2, JWT, secure cookies, CSRF protection |
| 🗄️ Data | PostgreSQL, PostGIS |
| 🚀 Deployment | Docker, Vercel, Render |

## 🔗 Live links

- 🌐 **Web app:** [civora-city.vercel.app](https://civora-city.vercel.app)
- 💚 **API health:** [civora-api-h5jn.onrender.com/api/v1/health](https://civora-api-h5jn.onrender.com/api/v1/health)
- 💻 **Repository:** [Civora on GitHub](https://github.com/rohinichaudhary11/Civora-AI-Powered-Urban-Intelligence)

## 🚀 Local development

### Prerequisites

- Node.js
- Python
- PostgreSQL with PostGIS for the full backend experience
- Docker Desktop for the container workflow

### Start the frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

### Start the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Run the local services with Docker

```powershell
docker compose up --build
```

## ✅ Validation

```powershell
cd frontend
npm run build

cd ..\backend
python -m pytest -q
```

## 📁 Project structure

```text
.
├── frontend/            # Citizen-facing Civora web experience
├── backend/             # FastAPI API, services, schemas, and data access
├── docker-compose.yml   # Local PostgreSQL/PostGIS and Qdrant services
└── README.md
```

## 🔒 Responsible use

Civora is an evolving prototype. Some development and demonstration flows use synthetic or seeded data. Before production use, connect the platform to validated, consent-aware, appropriately governed data sources and review security, retention, accessibility, and emergency communication requirements.

## 📌 Project status

Civora is actively evolving across citizen services, urban intelligence, mapping, knowledge retrieval, analytics, and deployment workflows.

## 📄 License

Add the project license before distributing Civora as an open-source project.

<div align="center">

### 🌆 See. Sense. Stay Ahead.

Built for clearer city understanding and more responsible civic participation.

</div>
