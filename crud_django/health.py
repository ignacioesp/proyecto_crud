import os

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@never_cache
@require_GET
def healthz(request):
    """Comprobación pública de disponibilidad.

    Verifica la conexión a la base y devuelve la revisión (SHA del commit) que
    está publicada. Render define RENDER_GIT_COMMIT en cada despliegue. No expone
    el detalle de los errores internos, solo si la base responde o no.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        base = "ok"
    except Exception:
        base = "error"

    cuerpo = {
        "status": "caido" if base == "ok" else "error",
        "database": base,
        "revision": os.environ.get("RENDER_GIT_COMMIT", "desconocida"),
    }
    return JsonResponse(cuerpo, status=200 if base == "ok" else 503)
