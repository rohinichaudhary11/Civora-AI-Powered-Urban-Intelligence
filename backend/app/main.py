from datetime import datetime, timezone
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import DBAPIError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException
import secrets
import psycopg
from sqlalchemy import func, select
from .config import settings
from .db import Base, SessionLocal, engine
from .errors import CivoraServiceError, error_code_for_status, serialize_detail
from .models import Incident
app = FastAPI(title=settings.app_name, version="0.1.0", description="Urban disruption intelligence foundation API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


def _error_response(request: Request, status_code: int, code: str, message: str, details: list[dict] | None = None, headers: dict[str, str] | None = None) -> JSONResponse:
    response_headers = {"X-Request-ID": _request_id(request)}
    if headers:
        response_headers.update(headers)
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": message,
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
                "request_id": _request_id(request),
            },
        },
        headers=response_headers,
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exception: StarletteHTTPException) -> JSONResponse:
    message = serialize_detail(exception.detail)
    return _error_response(request, exception.status_code, error_code_for_status(exception.status_code), message, headers=exception.headers)


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exception: RequestValidationError) -> JSONResponse:
    details = [
        {
            "field": ".".join(str(part) for part in item["loc"]),
            "message": item["msg"],
            "type": item["type"],
        }
        for item in exception.errors()
    ]
    return _error_response(request, 422, "VALIDATION_ERROR", "Request validation failed", details)


@app.exception_handler(CivoraServiceError)
async def service_exception_handler(request: Request, exception: CivoraServiceError) -> JSONResponse:
    return _error_response(request, exception.status_code, exception.code, exception.message)


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request: Request, exception: SQLAlchemyError) -> JSONResponse:
    if isinstance(exception, DBAPIError):
        return _error_response(request, 503, "DATABASE_UNAVAILABLE", "The database is temporarily unavailable")
    return _error_response(request, 500, "DATABASE_ERROR", "The database operation could not be completed")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exception: Exception) -> JSONResponse:
    return _error_response(request, 500, "INTERNAL_SERVER_ERROR", "An unexpected server error occurred")


@app.middleware("http")
async def request_context(request: Request, call_next):
    request.state.request_id = request.headers.get("X-Request-ID") or uuid4().hex
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response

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
