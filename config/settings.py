"""
PrimeAlpha Securities – Django Settings
All configurable values driven from environment variables (see .env.example).
Change FIRM_NAME, FIRM_TAGLINE etc. to rebrand instantly.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ─── BRANDING (edit to rebrand the entire site) ──────────────────────────────
FIRM_NAME         = os.getenv("FIRM_NAME")
FIRM_TAGLINE      = os.getenv("FIRM_TAGLINE" )
FIRM_EMAIL        = os.getenv("FIRM_EMAIL")
FIRM_CREDIT_EMAIL = os.getenv("FIRM_CREDIT_EMAIL")
FIRM_PHONE        = os.getenv("FIRM_PHONE")
FIRM_ADDRESS      = os.getenv("FIRM_ADDRESS")

# ─── SECURITY ─────────────────────────────────────────────────────────────────
SECRET_KEY    = os.getenv("DJANGO_SECRET_KEY", "CHANGE-ME-IN-PRODUCTION-USE-ENV")
DEBUG         = os.getenv("DEBUG", "True") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")

INVESTOR_SUBDOMAIN = os.getenv("INVESTOR_SUBDOMAIN", "investor")
WORKER_SUBDOMAIN   = os.getenv("WORKER_SUBDOMAIN", "worker")

# ─── APPS ─────────────────────────────────────────────────────────────────────
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "public",
    "investor_portal",
    "worker_portal",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "core.middleware.SubdomainMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.debug",
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "core.context_processors.firm_context",
    ]},
}]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        # Production: swap for PostgreSQL env vars
    }
}

# ─── AWS / DYNAMODB ───────────────────────────────────────────────────────────
AWS_ACCESS_KEY_ID     = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION    = os.getenv("AWS_DEFAULT_REGION", "eu-west-2")

DYNAMO_TABLES = {
    "investors":    os.getenv("DYNAMO_INVESTORS_TABLE"),
    "portfolios":   os.getenv("DYNAMO_PORTFOLIOS_TABLE"),
    "documents":    os.getenv("DYNAMO_DOCUMENTS_TABLE"),
    "workers":      os.getenv("DYNAMO_WORKERS_TABLE"),
    "calendar":     os.getenv("DYNAMO_CALENDAR_TABLE"),
    "pe_companies": os.getenv("DYNAMO_PE_TABLE"),
    "credit_apps":  os.getenv("DYNAMO_CREDIT_TABLE"),
    "real_estate":  os.getenv("DYNAMO_RE_TABLE"),
    "articles":     os.getenv("DYNAMO_ARTICLES_TABLE"),
    "enquiries":    os.getenv("DYNAMO_ENQUIRIES_TABLE"),
}


EMAIL_BACKEND       = os.getenv("EMAIL_BACKEND")
EMAIL_HOST          = os.getenv("EMAIL_HOST", "smtp.zoho.com")
EMAIL_PORT          = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USE_TLS       = os.getenv("EMAIL_USE_TLS") == "True"
EMAIL_HOST_USER     = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL  = os.getenv("DEFAULT_FROM_EMAIL", FIRM_EMAIL)

TWO_FA_EXPIRY_SECONDS = 300  # 5 minutes

SESSION_COOKIE_AGE              = 3600 * 8
SESSION_EXPIRE_AT_BROWSER_CLOSE = True

STATIC_URL       = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT      = BASE_DIR / "staticfiles"
MEDIA_URL        = "/media/"
MEDIA_ROOT       = BASE_DIR / "media"

LANGUAGE_CODE = "en-us"
TIME_ZONE     = "UTC"
USE_I18N      = True
USE_TZ        = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ─── EMAIL – AWS SES ──────────────────────────────────────────────────────────
# django-ses uses boto3 under the hood; it picks up the same AWS credentials
# already declared above (AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY).
# Make sure the "From" address is verified in SES before going live.

EMAIL_BACKEND   = "django_ses.SESBackend"
AWS_SES_REGION_NAME     = os.getenv("AWS_SES_REGION_NAME",     "eu-west-2")
AWS_SES_REGION_ENDPOINT = os.getenv("AWS_SES_REGION_ENDPOINT", "email.eu-west-2.amazonaws.com")

# Optional: dedicated sending rate / configuration set
AWS_SES_CONFIGURATION_SET = os.getenv("AWS_SES_CONFIGURATION_SET", "")  # leave blank if unused

DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", FIRM_EMAIL)
SERVER_EMAIL       = DEFAULT_FROM_EMAIL
