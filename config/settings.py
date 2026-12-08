
import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Segurança
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "chave-apenas-para-desenvolvimento-local"
)

DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

IS_VERCEL = os.environ.get("VERCEL") == "1"

if IS_VERCEL and (
    not os.environ.get("DJANGO_SECRET_KEY")
    or DEBUG
):
    raise ImproperlyConfigured(
        "Configure DJANGO_SECRET_KEY e DEBUG=False no Vercel."
    )

# Domínios permitidos
hosts = os.environ.get("ALLOWED_HOSTS", "")

ALLOWED_HOSTS = [
    "avaliador-acessibilidade-web-steel.vercel.app",
    "avaliador-acessibilidade-ol7p7lfeu-forella-design.vercel.app",
    "localhost",
    "127.0.0.1",
]

CSRF_TRUSTED_ORIGINS = [
    "https://avaliador-acessibilidade-web-steel.vercel.app",
    "https://avaliador-acessibilidade-ol7p7lfeu-forella-design.vercel.app",
]

if hosts:
    ALLOWED_HOSTS.extend(
        host.strip() for host in hosts.split(",") if host.strip()
    )

vercel_url = os.environ.get("VERCEL_URL")

if vercel_url:
    ALLOWED_HOSTS.append(vercel_url)

# Aplicações
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "myapp",
]

MIDDLEWARE = [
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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Banco de dados
DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=IS_VERCEL,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# Validação de senhas
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"

USE_I18N = True
USE_TZ = True

# Arquivos estáticos
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# E-mail
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# CSRF
CSRF_TRUSTED_ORIGINS = []

if vercel_url:
    CSRF_TRUSTED_ORIGINS.append(f"https://{vercel_url}")

for host in ALLOWED_HOSTS:
    if host not in ["localhost", "127.0.0.1"]:
        if "." in host and not host.startswith("."):
            origin = f"https://{host}"
            if origin not in CSRF_TRUSTED_ORIGINS:
                CSRF_TRUSTED_ORIGINS.append(origin)

if IS_VERCEL:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

