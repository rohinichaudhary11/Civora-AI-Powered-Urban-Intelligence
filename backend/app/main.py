from datetime import datetime, timezone
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import secrets
import psycopg
from sqlalchemy import func, select
from .config import settings
from .db import Base, SessionLocal, engine
from .models import Incident
app = FastAPI(title=settings.app_name, version="0.1.0", description="Urban disruption intelligence foundation API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def seed_demo_data_if_empty() -> None:
    """Ensure a fresh hosted database has the demo catalog on first startup."""
    try:
        Base.metadata.create_all(engine)
        with SessionLocal() as db:
            incident_count = db.scalar(select(func.count()).select_from(Incident)) or 0
        from .seed import EXPECTED_INCIDENT_COUNT, main as seed_main

        if incident_count < EXPECTED_INCIDENT_COUNT:

            seed_main()
            print(f"Initialized database with {EXPECTED_INCIDENT_COUNT} India-wide demo incidents across multiple localities per city.")
    except Exception as error:
        # Keep health and diagnostics endpoints available if a database is temporarily cold.
        print(f"Demo data initialization skipped: {error}")

@app.on_event("startup")
def initialize_demo_data() -> None:
    seed_demo_data_if_empty()

@app.middleware("http")
async def csrf_protection(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.url.path.startswith("/api/v1") and not request.url.path.endswith("/auth/logout"):
        access_cookie = request.cookies.get("nagar_access_token")
        authorization = request.headers.get("Authorization")
        if access_cookie and not authorization:
            csrf_cookie = request.cookies.get("nagar_csrf_token")
            csrf_header = request.headers.get("X-CSRF-Token")
            if not csrf_cookie or not csrf_header or not secrets.compare_digest(csrf_cookie, csrf_header):
                return JSONResponse(status_code=403, content={"detail": "CSRF validation failed"})
    return await call_next(request)
from .routes import router
from .auth_routes import router as auth_router
from .complaint_routes import router as complaint_router
app.include_router(router)
app.include_router(auth_router)
app.include_router(complaint_router)

@app.get("/api/v1/health", tags=["health"])
def health() -> dict[str, object]:
    return {"status": "ok", "service": "api", "demo_mode": settings.demo_mode, "timestamp": datetime.now(timezone.utc).isoformat()}

@app.get("/api/v1/health/database", tags=["health"])
def database_health() -> dict[str, object]:
    connection_url = settings.database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    try:
        with psycopg.connect(connection_url, connect_timeout=3) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT PostGIS_Full_Version()")
                postgis_version = cursor.fetchone()[0]
        return {"status": "ok", "service": "postgresql-postgis", "postgis_version": postgis_version}
    except Exception as error:
        return {"status": "unavailable", "service": "postgresql-postgis", "detail": str(error)}
