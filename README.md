<div align="center">

# Civora

### See. Sense. Stay Ahead.

**AI-Powered Urban Intelligence for Citizens**

<p>
  <a href="http://localhost:5173"><img src="https://img.shields.io/badge/Local%20Demo-Civora-0F766E?style=for-the-badge" alt="Local Demo"></a>
  <a href="https://github.com/rohinichaudhary11/Civora-AI-Powered-Urban-Intelligence"><img src="https://img.shields.io/badge/GitHub-Repository-10243A?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Repository"></a>
</p>

<p>
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=20232A" alt="React">
  <img src="https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/FastAPI-Python-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL-PostGIS-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Leaflet-OpenStreetMap-199900?style=flat-square&logo=leaflet&logoColor=white" alt="Maps">
  <img src="https://img.shields.io/badge/ML-scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="Machine Learning">
</p>

<p align="center">
  <strong>Understand your city. Stay informed. Participate responsibly.</strong><br>
  Civora helps citizens discover urban disruptions, explore community reports,<br>
  report civic issues, and understand locality-level insights.
</p>

</div>

---

## Overview

Civora is a citizen-first, AI-powered urban intelligence platform designed to make local civic information easier to discover, understand, and act on.

It brings together live urban signals, community reports, map-based exploration, risk indicators, and explainable insights in one clear experience for everyday citizens.

> **Important:** Civora is an independent civic information platform. It is not a government authority and does not replace official emergency or public-service channels.

## Why Civora?

- **See** what is happening across your city through a focused map and locality view.
- **Sense** patterns using AI-assisted classification, prioritisation, and risk analysis.
- **Stay ahead** with timely context, transparent confidence signals, and actionable civic updates.

## Features

### Citizen experience

- Responsive citizen dashboard for desktop and mobile screens.
- Interactive urban map with locality-focused discovery.
- Community issue reporting with category, location, and description fields.
- Search and filtering for incidents, alerts, and civic updates.
- Clear report status, confidence, and verification cues.

### Urban intelligence

- Incident classification and severity estimation.
- Duplicate-report detection to reduce repeated noise.
- Risk scoring and locality-level hotspot signals.
- Anomaly detection for unusual urban activity.
- Impact-network views for understanding connected civic issues.
- Explainable AI summaries through LangGraph and retrieval-augmented workflows.

### Trust and privacy

- Citizen-focused language and transparent product boundaries.
- Secure authentication flow with an eight-character minimum password requirement.
- Privacy-conscious reporting experience.
- Explicit distinction between community intelligence and official advisories.

## Product experience

| Area | What citizens can do |
| --- | --- |
| Discover | Explore urban signals, alerts, and reports by locality. |
| Understand | Review summaries, confidence levels, and likely impact. |
| Participate | Submit civic issues and contribute local context. |
| Track | Follow report status and emerging issue patterns. |

## Architecture

```text
React + TypeScript + Vite
        |
        | REST API + secure cookies
        v
FastAPI + Pydantic + SQLAlchemy
        |
        +--> PostgreSQL + PostGIS
        +--> Machine-learning services
        +--> LangGraph / RAG workflows
        +--> OpenStreetMap / Leaflet
```

## Machine learning and AI

Civora is structured to support practical civic-intelligence workflows, including:

- Incident classification and category prediction.
- Duplicate and near-duplicate report detection.
- Severity and risk scoring.
- Locality anomaly detection.
- Impact-network analysis for connected incidents.
- Retrieval-augmented explanations and workflow orchestration.

Some development and demonstration flows may use synthetic or seeded data. Production deployments should connect these workflows to validated, consent-aware, and appropriately governed data sources.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, React Router, Leaflet |
| Styling | Responsive CSS, motion transitions, accessible UI states |
| Backend | FastAPI, Pydantic, SQLAlchemy, Python |
| Data | PostgreSQL, PostGIS, Redis-compatible caching patterns |
| Machine learning | scikit-learn and extensible model services |
| AI workflows | LangGraph, RAG-oriented retrieval and explanations |
| Maps | OpenStreetMap and Leaflet |

## Local development

### Requirements

- Node.js 18 or newer
- Python 3.11 or newer
- PostgreSQL with PostGIS for the full backend experience
- Docker Desktop, if using the provided container workflow

### Start the frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend is available at `http://localhost:5173`.

### Start the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Run with Docker Compose

```powershell
docker compose up --build
```

Check the backend environment configuration before connecting the application to a non-local database or external service.

## Validation

```powershell
cd frontend
npm run build

cd ..\backend
python -m pytest -q
```

On Windows, `npm.cmd` can be used in place of `npm` when required by the shell environment.

## Project structure

```text
.
├── frontend/       # Civora citizen-facing web experience
├── backend/        # FastAPI API, schemas, services, and data access
├── docker-compose.yml
└── README.md
```

## Privacy and security

Civora should be deployed with secure cookies, environment-based secrets, HTTPS, least-privilege database access, input validation, and appropriate retention controls. Do not commit credentials, private datasets, production tokens, or personally identifiable information to the repository.

## Project status

Civora is an evolving prototype focused on making civic intelligence more accessible, understandable, and useful for citizens. Interfaces, model quality, integrations, and deployment configuration may continue to change as the project develops.

## License

Add the project license here before distributing Civora as an open-source project.

## Links

- [Civora repository](https://github.com/rohinichaudhary11/Civora-AI-Powered-Urban-Intelligence)
- [Local development demo](http://localhost:5173)
