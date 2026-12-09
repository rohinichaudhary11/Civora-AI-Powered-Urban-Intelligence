"""Environment-based Django settings for Civora.

The compatibility models in the first migration stage are unmanaged. Django is
therefore read-only with respect to the existing Alembic-owned schema until a
reviewed schema comparison authorizes managed migrations.
"""

from pathlib import Path
from urllib.parse import quote, urlparse
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / ".env")
load_dotenv(BASE_DIR / ".env")


def env(name: str, default: str = "") -> str:
    import os

    return os.getenv(name, default)


def env_bool(name: str, default: bool = False) -> bool:
    return env(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


USE_GEODJANGO = env_bool("USE_GEODJANGO", False)
GDAL_LIBRARY_PATH = env("GDAL_LIBRARY_PATH", "") or None
GEOS_LIBRARY_PATH = env("GEOS_LIBRARY_PATH", "") or None
if os.name == "nt" and GDAL_LIBRARY_PATH:
    _geo_dll_directory = str(Path(GDAL_LIBRARY_PATH).resolve().parent)
    if Path(_geo_dll_directory).is_dir() and hasattr(os, "add_dll_directory"):
        os.add_dll_directory(_geo_dll_directory)


def database_config() -> dict[str, object]:
    raw = env("DATABASE_URL", "")
    explicit_db_fields = any(env(name, "") for name in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT"))
    if raw and not explicit_db_fields:
        parsed = urlparse(raw.replace("postgresql+psycopg://", "postgresql://", 1))
    else:
        parsed = urlparse(
            "postgresql://{user}:{password}@{host}:{port}/{name}".format(
                user=quote(env("DB_USER", "postgres"), safe=""),
                password=quote(env("DB_PASSWORD", ""), safe=""),
                host=env("DB_HOST", "127.0.0.1"),
                port=env("DB_PORT", "5432"),
                name=env("DB_NAME", "civora_db"),
            )
        )
    return {
        "ENGINE": "django.contrib.gis.db.backends.postgis" if USE_GEODJANGO else "django.db.backends.postgresql",
        "NAME": parsed.path.lstrip("/"),
        "USER": parsed.username or "",
        "PASSWORD": parsed.password or "",
        "HOST": parsed.hostname or "localhost",
        "PORT": str(parsed.port or 5432),
        "CONN_MAX_AGE": int(env("DB_CONN_MAX_AGE", "60")),
    }


SECRET_KEY = env("DJANGO_SECRET_KEY", env("AUTH_SECRET", "unsafe-development-key"))
AUTH_SECRET = env("AUTH_SECRET", SECRET_KEY)
ACCESS_TOKEN_MINUTES = int(env("ACCESS_TOKEN_MINUTES", "30"))
REFRESH_TOKEN_DAYS = int(env("REFRESH_TOKEN_DAYS", "14"))
DEBUG = env_bool("DJANGO_DEBUG", env("ENVIRONMENT", "development") != "production")
DEMO_MODE = env_bool("DEMO_MODE", True)
ALLOWED_HOSTS = [host.strip() for host in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",") if host.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "django_filters",
    "apps.core",
    "apps.accounts",
    "apps.incidents",
    "apps.reports",
    "apps.analytics",
    "apps.predictions",
    "apps.knowledge_base",
    "apps.ai_assistant",
]
if USE_GEODJANGO:
    INSTALLED_APPS.append("django.contrib.gis")

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "apps.core.middleware.RequestIDMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
DATABASES = {"default": database_config()}

LANGUAGE_CODE = "en-us"
TIME_ZONE = env("DEFAULT_TIMEZONE", "Asia/Kolkata")
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = []
SESSION_COOKIE_SECURE = env_bool("COOKIE_SECURE", False)
CSRF_COOKIE_SECURE = env_bool("COOKIE_SECURE", False)
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in env("CSRF_TRUSTED_ORIGINS", env("FRONTEND_URL", "http://localhost:5173")).split(",") if origin.strip()]
CORS_ALLOWED_ORIGINS = [origin.strip() for origin in env("CORS_ALLOWED_ORIGINS", env("FRONTEND_URL", "http://localhost:5173")).split(",") if origin.strip()]
CORS_ALLOW_CREDENTIALS = True

REST_FRAMEWORK = {
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.accounts.authentication.ExistingJWTAuthentication"],
    "EXCEPTION_HANDLER": "apps.core.exceptions.exception_handler",
}

# The legacy role_permissions table uses a two-column primary key. Django 5.1
# cannot express composite primary keys; this unmanaged compatibility model
# intentionally keeps the legacy role column as its identity and is not used
# for writes until a dedicated compatibility strategy is approved.
SILENCED_SYSTEM_CHECKS = ["fields.W342"]

QDRANT_URL = env("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = env("QDRANT_API_KEY", "") or None
QDRANT_COLLECTION = env("QDRANT_COLLECTION", "civora_knowledge")
EMBEDDING_MODEL = env("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
SEMANTIC_SIMILARITY_THRESHOLD = float(env("SEMANTIC_SIMILARITY_THRESHOLD", "0.35"))
UPLOAD_DIR = BASE_DIR / env("UPLOAD_DIR", "runtime/uploads")

# The existing Alembic schema remains authoritative in this compatibility stage.
MIGRATION_MODULES = {
    "core": None,
    "accounts": None,
    "incidents": None,
    "reports": None,
    "analytics": None,
    "predictions": None,
    "knowledge_base": None,
    "ai_assistant": None,
}
import os

GDAL_LIBRARY_PATH = r"C:\OSGeo4W\bin\gdal313.dll"
GEOS_LIBRARY_PATH = r"C:\OSGeo4W\bin\geos_c.dll"
