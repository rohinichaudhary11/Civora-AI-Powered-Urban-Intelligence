# Civora FastAPI → Django/DRF migration checklist

This checklist is based on the repository at commit `c145c92`. It is the baseline for an incremental migration; it is not a claim that the migration is complete.

## Verified current architecture

- [x] FastAPI entry point: `backend/app/main.py`, loaded by `uvicorn app.main:app`.
- [x] API prefix: `/api/v1`.
- [x] Persistence: SQLAlchemy models in `backend/app/models.py`, `psycopg`, GeoAlchemy2, and PostgreSQL/PostGIS.
- [x] Schema history: Alembic revisions `0001` through `0009` in `backend/migrations/versions`.
- [x] Configuration: `backend/app/config.py` with `.env` loading via `pydantic-settings`.
- [x] Frontend API base: `VITE_API_URL`, defaulting to `http://localhost:8001/api/v1`.
- [x] Browser auth: JWT access and refresh tokens in cookies named `nagar_access_token`, `nagar_refresh_token`, and `nagar_csrf_token`; the frontend sends credentials and the CSRF header.
- [x] Authorization: persisted roles (`Super Admin`, `Municipal Admin`, `Ward Officer`, `Field Staff`, `Citizen`) with route-level checks in `auth.py`, `auth_routes.py`, and `complaint_routes.py`.
- [x] Error contract: structured `{detail, error: {code, message, details, request_id}}` for handled errors.
- [x] Current tests: pytest tests for validation, pagination, errors, analytics PDF, dashboard aggregates, duplicate query bounds, LangGraph approval, and the classifier evaluation export.

## Endpoint inventory and Django replacement

The code contains 57 decorated API routes across `auth_routes.py`, `complaint_routes.py`, `routes.py`, and `main.py`. All routes retain the `/api/v1` prefix and existing HTTP methods unless a compatibility test proves a change is required.

| Existing route group | Existing endpoints | Django replacement |
| --- | --- | --- |
| Health | `GET /health`, `GET /health/database` | `config.urls` health views; database view executes `PostGIS_Full_Version()` |
| Authentication | `GET /auth/roles`, register, login, refresh, logout, me | `apps.accounts` APIViews/serializers; preserve cookie names and token response |
| User administration | users list/create, status/role patch, invitations list/create/revoke, invited registration, password reset | `apps.accounts` views, serializers, permissions, and Django admin |
| Incidents | locations, create, list/filter/page, detail | `apps.incidents` serializers, filterset, pagination, ViewSet/actions |
| ML incident actions | classify, duplicate detection, risk, anomalies, evaluation | `apps.predictions` service adapters and DRF actions |
| Maps/dashboard | map incidents/radius, summary, trends | `apps.incidents` and `apps.analytics` views; GeoDjango distance query |
| Analytics | summary, heatmap, CSV, PDF | `apps.analytics` service/views with streaming/file responses |
| Knowledge/RAG | create, upload, list, delete, reindex, search | `apps.knowledge_base` serializers/views plus `services/rag` |
| Agentic AI | run create/get/logs/approval | `apps.ai_assistant` views plus `services/agentic_ai` |
| RPA | portal-actions create/list; HTML simulated portal GET/POST | DRF actions plus a compatibility Django template/form endpoint |
| Citizen complaints | create/list/detail/status patch | `apps.reports` multipart serializers/views and permissions |
| Impact network | city and incident graph | `apps.analytics` service/view |
| Data sources | list, sync logs, test | `apps.analytics` or `apps.incidents` read/write views |

## Database migration plan

- [ ] Add GeoDjango/PostGIS Django models with `db_table` set to every existing table name.
- [ ] Preserve existing string UUID primary keys and all existing column names, nullability, indexes, and foreign-key delete behavior.
- [ ] Model `location` as a `PointField(srid=4326, geography=True)` and retain latitude/longitude columns for API compatibility.
- [ ] Use `managed = False` for the first compatibility pass where the existing Alembic schema is authoritative; generate Django migrations only for Django-owned changes after comparison.
- [ ] Do not run `migrate`, `makemigrations --check`, or schema-altering commands against a production database until the PostgreSQL schema comparison is reviewed.
- [ ] Decide and document how Django's `auth_user` is avoided: the existing `users` table and role tables must remain authoritative unless a non-destructive compatibility migration is approved.
- [ ] Preserve the existing `content_hash` uniqueness and all PostGIS/GIST indexes.

## Service migration plan

- [ ] Move current business logic from `app/ml.py` into cached service objects under `services/ml` without changing prediction payloads.
- [ ] Preserve the TF-IDF + Logistic Regression classifier and the leakage-safe evaluator in `app/model_evaluation.py`.
- [ ] Preserve the current cosine-distance duplicate detector, spatial/time bounds, explainable risk calculation, and Isolation Forest anomaly summary.
- [ ] Verify whether an XGBoost risk model exists outside this repository. No XGBoost import, dependency, model file, or prediction service was found in the inspected tree; do not invent one during migration.
- [ ] Preserve `all-MiniLM-L6-v2` lazy loading, Qdrant collection settings, chunking, PDF/DOCX/TXT extraction, and TF-IDF fallback under `services/rag`.
- [ ] Preserve the LangGraph supervisor → evidence → approval graph and database audit/log writes under `services/agentic_ai`.
- [ ] Preserve Playwright municipal portal automation and the simulated portal compatibility route.
- [ ] Use Django app-ready/module-level caching or `lru_cache` for heavy ML/embedding objects; do not instantiate them per request.

## Auth and security checklist

- [ ] Implement DRF authentication that accepts the existing bearer token and cookie token paths.
- [ ] Preserve refresh-token rotation, SHA-256 token hashes, revocation, expiry, and existing response fields.
- [ ] Implement DRF permissions for role checks and object-level complaint ownership.
- [ ] Preserve CSRF behavior for cookie-authenticated unsafe methods and configure CORS for the existing frontend origin.
- [ ] Add throttles for login, refresh, password reset, file upload, knowledge search, and ML actions.
- [ ] Move settings to environment variables; never add `.env` or the existing frontend Vercel token to source control.
- [ ] Keep the structured error/request-ID contract through DRF exception handling.

## Frontend compatibility checklist

- [ ] Keep `VITE_API_URL` and `/api/v1` paths unchanged initially.
- [ ] Preserve JSON property names, pagination envelope, status codes, cookie names, CSRF header, multipart field names, CSV/PDF responses, and error shape.
- [ ] Run the existing TypeScript build after each endpoint family migration.
- [ ] Update frontend code only if an endpoint contract test shows an unavoidable Django difference.

## Deployment checklist

- [ ] Add `manage.py`, `config/settings.py`, `config/urls.py`, `config/wsgi.py`, and `config/asgi.py`.
- [ ] Add `gunicorn` and Django/DRF/PostGIS dependencies; remove FastAPI/Uvicorn/SQLAlchemy/Alembic only after no import remains.
- [ ] Update backend Dockerfile and production compose command to Gunicorn or ASGI server.
- [ ] Keep PostgreSQL/PostGIS and Qdrant services; do not substitute SQLite or an in-memory vector store.
- [ ] Configure `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, static files, secure cookies, and health checks from environment variables.
- [ ] Update deployment documentation and retain the Vercel frontend deployment.

## Verification gates

- [ ] Django system checks pass with PostgreSQL/PostGIS configured.
- [ ] Existing database connectivity and a non-destructive schema comparison pass.
- [ ] All 57 route contracts pass endpoint tests, including auth cookies/CSRF and error codes.
- [ ] ML, duplicate, risk, anomaly, RAG, Qdrant, LangGraph, and RPA focused tests pass.
- [ ] Frontend `npm run build` passes and a browser smoke test covers login, map, incident list, AI investigation, knowledge search/upload, complaints, and admin flows.
- [ ] Only after these gates: remove FastAPI runtime entry points and obsolete dependencies in a separate commit.

## Recommended migration order

1. Add Django project/configuration and read-only database model mapping; keep FastAPI running.
2. Add shared error, request-ID, CORS, auth, and permission compatibility layers.
3. Migrate read-only health, data-source, incident, dashboard, map, and analytics endpoints.
4. Migrate incident creation, complaints, and authentication writes with contract tests.
5. Move ML services and evaluation, then RAG/Qdrant and knowledge endpoints.
6. Move LangGraph/agentic and RPA workflows.
7. Run full backend/frontend verification against PostgreSQL/PostGIS and Qdrant.
8. Switch deployment entrypoint, remove FastAPI only after import and route audits, and document rollback.
