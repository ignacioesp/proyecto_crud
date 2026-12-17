# Despliegue: Render + Neon + GitHub Actions

## Arquitectura

```
LOCAL                                        NUBE
Navegador ── cliente web (localhost:5500)    GitHub (repo) ── Actions: CI + CD
   │  fetch + token                              │  deploy hook (secret)
   ▼                                             ▼
Django (localhost:8000) ── SQLite            Render (backend Django, HTTPS) ── PostgreSQL en Neon
                                             /healthz/ → { status, database, revision }
```

Secretos y dónde viven:

| Secreto | Dónde se guarda | Quién lo usa |
|---|---|---|
| `SECRET_KEY`, `DATABASE_URL`, `DJANGO_SUPERUSER_*` | Variables de entorno de Render | Django en producción |
| `RENDER_DEPLOY_HOOK` | Secret del repositorio (GitHub → Settings → Secrets and variables → Actions) | Workflow CD |
| `RENDER_URL` | Variable (no secreta) del repositorio | Workflow CD |
| `.env` local | Solo en el computador (fuera de git) | Desarrollo |

El CI no usa Neon: corre con SQLite en memoria (`crud_django/ci_settings.py`). El CD no tiene ninguna credencial de la base.

## Render (servicio web)

- **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput && python manage.py crear_admin`
- **Start Command:** `gunicorn crud_django.wsgi:application --bind 0.0.0.0:$PORT`
- **Python:** `.python-version` (3.13).
- **Auto-Deploy:** *No* (publica el workflow CD mediante el deploy hook).
- **Health Check Path:** `/healthz/`
- **Variables:** `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL` (cadena de Neon), `DJANGO_SUPERUSER_USERNAME` y `DJANGO_SUPERUSER_PASSWORD` (temporales). No se definen `SECURE_SSL_REDIRECT` ni las cookies seguras: quedan en `True` por defecto. `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` incorporan solos el dominio de Render (`RENDER_EXTERNAL_HOSTNAME`).
- **Estáticos:** whitenoise sirve `/static/` (admin y API). Las páginas del CRUD cargan Tailwind desde el CDN, así que no hay paso de compilación de Tailwind.

## Neon

Django lee `DATABASE_URL` con `django-environ` (`env.db`) y se conecta con `psycopg`. La cadena incluye `sslmode=require`. Se usa la cadena directa (no la "pooled"). `migrate` corre en el build, porque el plan gratuito de Render no ofrece shell.

## `/healthz/`

Público, solo GET. Ejecuta `SELECT 1` y devuelve `{"status": "ok", "database": "ok", "revision": "<SHA>"}`. Si la base no responde, devuelve 503 sin detalles internos. `revision` viene de `RENDER_GIT_COMMIT`.

## CD (`.github/workflows/cd.yml`)

1. **Disparador:** termina el workflow `CI` en la rama `main`.
2. **Condiciones:** CI exitoso, evento `push` (no pull request) y variable `RENDER_URL` definida (interruptor).
3. **Despliegue:** `POST` al deploy hook con `&ref=<SHA>`, de modo que se publica exactamente el commit aprobado.
4. **Verificación:** consulta `/healthz/` hasta que `revision` sea ese SHA y `database` sea `ok` (hasta 10 minutos).
5. **Permisos:** `contents: read`. Sin checkout y sin credenciales de Neon.

## Límites de los planes (consultados el 16-12-2026)

Render, servicio web gratuito ([docs](https://render.com/docs/free)): se apaga tras 15 min sin tráfico y tarda cerca de 1 min en volver; 750 horas de instancia al mes por workspace; sin shell/SSH ni one-off jobs; sin disco persistente (el sistema de archivos se borra en cada despliegue o reinicio); el puerto SMTP está bloqueado.

Neon, plan Free ([docs](https://neon.com/docs/introduction/free-plan)): 1 GB por proyecto; 100 CU-hours al mes; el cómputo se suspende tras 5 min sin actividad (no se puede desactivar); 5 GB de transferencia al mes; hasta 10 ramas por proyecto.

Referencias: [Deploy hooks](https://render.com/docs/deploy-hooks), [Deploying a specific commit](https://render.com/docs/deploy-a-commit), [Variables de entorno de Render](https://render.com/docs/environment-variables), [Python version en Render](https://render.com/docs/python-version).

Última verificación del flujo CI/CD: 17-12-2026.