import os
import secrets
import sys
from datetime import timedelta
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
dotenv_path = BASE_DIR / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path, override=False)

DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
IS_COLLECTSTATIC = len(sys.argv) > 1 and sys.argv[1] == "collectstatic"

# Never hardcode production secrets; allow ephemeral fallback only in local DEBUG or static collection
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or (
    secrets.token_urlsafe(48) if (DEBUG or IS_COLLECTSTATIC) else ""
)
if not SECRET_KEY:
    raise RuntimeError("DJANGO_SECRET_KEY environment variable must be set when DEBUG is False.")

raw_allowed_hosts = os.getenv("DJANGO_ALLOWED_HOSTS") or os.getenv("DJANGO_ALLOWED_HOST") or (
    "localhost,127.0.0.1" if DEBUG else ""
)
ALLOWED_HOSTS = [h.strip() for h in raw_allowed_hosts.split(",") if h.strip()]

RAILWAY_PUBLIC_DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN", "").strip()
RAILWAY_PRIVATE_DOMAIN = os.getenv("RAILWAY_PRIVATE_DOMAIN", "").strip()
IS_RAILWAY = bool(
    os.getenv("RAILWAY_ENVIRONMENT")
    or os.getenv("RAILWAY_PROJECT_ID")
    or RAILWAY_PUBLIC_DOMAIN
)
for auto_host in (
    RAILWAY_PUBLIC_DOMAIN,
    RAILWAY_PRIVATE_DOMAIN,
    "healthcheck.railway.app" if IS_RAILWAY else "",
    "localhost" if IS_RAILWAY else "",
    "127.0.0.1" if IS_RAILWAY else "",
):
    if auto_host and auto_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(auto_host)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "django_filters",
    "drf_spectacular",
    # AquaTrack 12 domain apps
    "accounts",
    "aquariums",
    "water_quality",
    "livestock",
    "compatibility",
    "maintenance",
    "calculators",
    "equipment",
    "expenses",
    "journal",
    "analytics",
    "ai_assistant",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "aquatrack_backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "aquatrack_backend.wsgi.application"
ASGI_APPLICATION = "aquatrack_backend.asgi.application"

# Database configuration: PostgreSQL via DATABASE_URL, or local PostgreSQL credentials
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
DB_CONN_MAX_AGE = int(os.getenv("DB_CONN_MAX_AGE", "60"))
DB_SSL_REQUIRE = os.getenv("DB_SSL_REQUIRE", "False").lower() == "true"

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=DB_CONN_MAX_AGE,
            conn_health_checks=True,
            ssl_require=DB_SSL_REQUIRE,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("POSTGRES_DB", "aquatrack_db"),
            "USER": os.getenv("POSTGRES_USER", "aquatrack_user"),
            "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
            "HOST": os.getenv("POSTGRES_HOST", "127.0.0.1"),
            "PORT": os.getenv("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": DB_CONN_MAX_AGE,
            "CONN_HEALTH_CHECKS": True,
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

MEDIA_URL = "/media/"
_media_root_env = os.getenv("DJANGO_MEDIA_ROOT", "").strip()
_railway_volume_path = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "").strip()
if _media_root_env:
    MEDIA_ROOT = Path(_media_root_env)
elif _railway_volume_path:
    MEDIA_ROOT = Path(_railway_volume_path) / "media"
else:
    MEDIA_ROOT = BASE_DIR / "media"
DATA_UPLOAD_MAX_MEMORY_SIZE = 8 * 1024 * 1024  # 8 MB upload ceiling

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CORS & CSRF configuration (explicit origins, never wildcard)
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000" if DEBUG else "",
    ).split(",")
    if origin.strip()
]

raw_frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")
if raw_frontend_url:
    FRONTEND_URL = (
        raw_frontend_url
        if raw_frontend_url.startswith(("http://", "https://"))
        else f"https://{raw_frontend_url}"
    )
    if FRONTEND_URL not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(FRONTEND_URL)
else:
    FRONTEND_URL = ""

CORS_ALLOWED_ORIGIN_REGEXES = [
    rx.strip()
    for rx in os.getenv("CORS_ALLOWED_ORIGIN_REGEXES", "").split(",")
    if rx.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]
if RAILWAY_PUBLIC_DOMAIN:
    _railway_origin = f"https://{RAILWAY_PUBLIC_DOMAIN.rstrip('/')}"
    if _railway_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_railway_origin)
for origin in CORS_ALLOWED_ORIGINS:
    if origin not in CSRF_TRUSTED_ORIGINS and (origin.startswith("https://") or origin.startswith("http://")):
        CSRF_TRUSTED_ORIGINS.append(origin)

# Proxy & production HTTPS security headers
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = os.getenv("DJANGO_SECURE_SSL_REDIRECT", "False").lower() == "true"

# Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "user": "300/hour",
        "ai_copilot": "40/hour",
    },
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=45),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "AquaTrack API",
    "DESCRIPTION": "REST API for the AquaTrack 3D AI-Powered Aquarium Management Ecosystem.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Gemini AI configuration (server-side only)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
