"""Configuración solo para CI: entorno aislado, sin tocar la base de Neon.

Se usa con: python manage.py test --settings=crud_django.ci_settings
Fija las variables ANTES de importar settings.py, que las exige al cargarse.
"""

import os

os.environ.setdefault("SECRET_KEY", "solo-ci-sin-uso-en-produccion")
os.environ.setdefault("DEBUG", "False")
os.environ.setdefault("ALLOWED_HOSTS", "testserver,localhost")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("CORS_ALLOWED_ORIGINS", "http://localhost:5500")
os.environ["SECURE_SSL_REDIRECT"] = "False"
os.environ["SESSION_COOKIE_SECURE"] = "False"
os.environ["CSRF_COOKIE_SECURE"] = "False"

from .settings import *  # noqa: E402,F401,F403

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
