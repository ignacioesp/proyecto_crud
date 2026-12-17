"""Pruebas del despliegue: /healthz/, alta inicial del administrador y estáticos."""

import os
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import OperationalError
from django.test import TestCase
from django.urls import reverse


class HealthzTests(TestCase):
    def test_responde_ok_sin_autenticacion_y_con_la_revision(self):
        with mock.patch.dict(os.environ, {"RENDER_GIT_COMMIT": "abc123"}):
            r = self.client.get(reverse("healthz"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"status": "ok", "database": "ok", "revision": "abc123"})

    def test_sin_variable_de_render_informa_revision_desconocida(self):
        with mock.patch.dict(os.environ, clear=False):
            os.environ.pop("RENDER_GIT_COMMIT", None)
            r = self.client.get(reverse("healthz"))
        self.assertEqual(r.json()["revision"], "desconocida")

    def test_si_la_base_falla_responde_503_sin_detalles_internos(self):
        with mock.patch("crud_django.health.connection") as conexion:
            conexion.cursor.side_effect = OperationalError("password authentication failed for user x")
            r = self.client.get(reverse("healthz"))
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.json()["database"], "error")
        self.assertNotIn("password", r.content.decode())

    def test_solo_acepta_get(self):
        self.assertEqual(self.client.post(reverse("healthz")).status_code, 405)


class CrearAdminTests(TestCase):
    def ejecutar(self, **entorno):
        with mock.patch.dict(os.environ, entorno, clear=False):
            for k in ("DJANGO_SUPERUSER_USERNAME", "DJANGO_SUPERUSER_PASSWORD"):
                if k not in entorno:
                    os.environ.pop(k, None)
            salida = StringIO()
            call_command("crear_admin", stdout=salida)
        return salida.getvalue()

    def test_crea_el_administrador_con_la_clave_de_la_variable(self):
        self.ejecutar(DJANGO_SUPERUSER_USERNAME="admin-demo", DJANGO_SUPERUSER_PASSWORD="clave-larga-123")
        u = get_user_model().objects.get(username="admin-demo")
        self.assertTrue(u.is_superuser)
        self.assertTrue(u.check_password("clave-larga-123"))

    def test_sin_variables_no_crea_nada(self):
        self.ejecutar()
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_es_idempotente_y_no_cambia_la_clave_existente(self):
        self.ejecutar(DJANGO_SUPERUSER_USERNAME="admin-demo", DJANGO_SUPERUSER_PASSWORD="clave-larga-123")
        self.ejecutar(DJANGO_SUPERUSER_USERNAME="admin-demo", DJANGO_SUPERUSER_PASSWORD="otra-clave-456")
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertTrue(get_user_model().objects.get(username="admin-demo").check_password("clave-larga-123"))


class EstaticosTests(TestCase):
    def test_whitenoise_esta_activo_y_el_almacenamiento_es_el_esperado(self):
        from django.conf import settings
        self.assertIn("whitenoise.middleware.WhiteNoiseMiddleware", settings.MIDDLEWARE)
        self.assertEqual(
            settings.STORAGES["staticfiles"]["BACKEND"],
            "whitenoise.storage.CompressedStaticFilesStorage",
        )
