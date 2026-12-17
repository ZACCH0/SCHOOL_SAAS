from datetime import timedelta
from pathlib import Path
from decouple import Csv, config

# base.py is three levels below the project root now
BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="", cast=Csv())
# Public school pages: `<slug>.<PUBLIC_BASE_DOMAIN>` serves that school's
# public site (e.g. fivestar.skulmark.com). Empty until a custom domain exists;
# `/schools/<slug>/` works on any host without it.
PUBLIC_BASE_DOMAIN = config("PUBLIC_BASE_DOMAIN", default="")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "apps.accounts",
    "apps.schools",
    "apps.academics",
    "apps.core",
    "axes",
    "apps.audit",
    "apps.classes",
    "apps.subjects",
    "apps.students",
    "apps.admissions",
    "apps.attendance",
    "apps.fees",
    "apps.results",
    "apps.notifications",
    "apps.portal",
    "apps.announcements",
    "apps.timetable",
    "apps.documents",
    "apps.website",
    "rest_framework",
    "rest_framework.authtoken",
    "apps.api",


]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # T18: serve collected static files in production without a web server.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "apps.website.middleware.PublicSubdomainMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.middleware.ForcePasswordChangeMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.schools.middleware.ActiveSchoolMiddleware",
    "axes.middleware.AxesMiddleware",
    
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
                "apps.core.context_processors.shell",
                "apps.core.context_processors.unread_notifications",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# T18: defaults keep build-time commands (collectstatic, check) working on the
# build server, where no database is reachable. Real values come from env.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME", default="school_saas"),
        "USER": config("DB_USER", default="school_saas"),
        "PASSWORD": config("DB_PASSWORD", default=""),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
# collectstatic writes here; WhiteNoise serves it in production.
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Local files by default; production.py swaps `default` to Backblaze B2
# (S3-compatible) when the AWS_* variables are present.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# T18: `console` in dev/test (no cost), `termii` in production.
SMS_BACKEND = config("SMS_BACKEND", default="console")
# Only used when SMS_BACKEND == "termii"; empty in dev/test.
TERMII_API_KEY = config("TERMII_API_KEY", default="")
TERMII_SENDER_ID = config("TERMII_SENDER_ID", default="")
# T18: `console` in dev/test; `brevo` (HTTPS API) in production because Render
# Free blocks outbound SMTP. `smtp` remains for hosts that allow it.
EMAIL_PROVIDER = config("EMAIL_PROVIDER", default="console")
EMAIL_TIMEOUT = config("EMAIL_TIMEOUT", default=15, cast=int)
# Where `db_backup` writes its dumps (None = ./backups next to manage.py).
BACKUP_DIR = config("BACKUP_DIR", default=None)
# Bucket used by `db_backup --upload` (empty = local backups only).
BACKUP_BUCKET = config("BACKUP_BUCKET", default="")
AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",  # must come first
    "django.contrib.auth.backends.ModelBackend",
]

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]  # lock the pair, not just the IP
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = "accounts/locked_out.html"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:dashboard"
LOGOUT_REDIRECT_URL = "core:home"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
PASSWORD_RESET_TIMEOUT = 60 * 60 * 3  # reset links expire after 3 hours

# T17: small read-only API. Token auth for future phone apps, session auth
# for the browser. Permissions are re-checked per endpoint in apps.api.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_PAGINATION_CLASS": None,
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
}

LOG_LEVEL = config("LOG_LEVEL", default="INFO")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "standard"},
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        "django.security": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        "axes": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        "weasyprint": {"level": "WARNING"},
        "fontTools": {"level": "WARNING"},
        "PIL": {"level": "WARNING"},
    },
}