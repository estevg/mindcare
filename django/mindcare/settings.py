"""
MindCare - Tu entrenador emocional diario.
Configuración del proyecto Django.

Autor: Esteban David Vega Iriarte - Ficha 3235908
Proyecto SENA, Análisis y Desarrollo de Software.
"""

from pathlib import Path

from django.contrib.messages import constants as mensajes

# Carpeta raíz del proyecto (la que contiene manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# Clave de desarrollo. En un despliegue real se lee de una variable de
# entorno y nunca se sube al repositorio.
SECRET_KEY = "django-insecure-mindcare-clave-solo-para-desarrollo-local"

# DEBUG activo: es un proyecto de aprendizaje que corre en local.
DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]

# Aplicaciones instaladas. "bienestar" es la app propia de MindCare.
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "bienestar",
]

# El middleware de CORS va primero para responder las peticiones previas
# (OPTIONS) del módulo React antes de que lleguen al resto de capas.
MIDDLEWARE = [
    "bienestar.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "mindcare.urls"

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
                "bienestar.contexto.usuario_actual",
            ],
        },
    },
]

WSGI_APPLICATION = "mindcare.wsgi.application"

# Base de datos SQLite: un solo archivo, sin instalar nada más.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation."
        "UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "NumericPasswordValidator",
    },
]

# Idioma y zona horaria de Colombia.
LANGUAGE_CODE = "es"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# Archivos estáticos (CSS, imágenes y JavaScript del proyecto).
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Los mensajes de error usan la clase "error" en las plantillas.
MESSAGE_TAGS = {mensajes.ERROR: "error"}

# Sesión del sitio web: el id del usuario de MindCare se guarda aquí.
LOGIN_URL = "/login/"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

# Orígenes que pueden consumir la API desde el navegador (módulo React).
CORS_ORIGENES_PERMITIDOS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
