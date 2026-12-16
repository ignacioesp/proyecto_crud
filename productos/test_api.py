"""Pruebas de la API REST (autenticación por token, permisos, validación y CORS).

Cada prueba indica qué comportamiento comprueba. Las cuatro exigidas por la
evaluación son: operación válida, entrada inválida, solicitud sin autenticación
y operación de un usuario sin permiso.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import Producto

CLAVE = "clave-segura-123"
VALIDO = {"nombre": "Teclado", "descripcion": "Mecánico", "precio": "29990.00", "stock": 5}


class ApiBase(TestCase):
    def setUp(self):
        User = get_user_model()
        self.ana = User.objects.create_user("ana", password=CLAVE)
        self.beto = User.objects.create_user("beto", password=CLAVE)
        self.admin = User.objects.create_user("admin", password=CLAVE, is_staff=True)
        self.p_ana = Producto.objects.create(
            nombre="Producto de Ana", descripcion="x", precio="1000", stock=1, propietario=self.ana
        )
        self.lista = reverse("api-producto-list")
        self.detalle_ana = reverse("api-producto-detail", args=[self.p_ana.pk])

    def cliente(self, usuario=None):
        c = APIClient()
        if usuario:
            token, _ = Token.objects.get_or_create(user=usuario)
            c.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        return c


class OperacionValidaTests(ApiBase):
    """P1: consulta y escritura válidas."""

    def test_obtener_token_con_credenciales_validas(self):
        r = APIClient().post(reverse("api-token"), {"username": "ana", "password": CLAVE})
        self.assertEqual(r.status_code, 200)
        self.assertIn("token", r.json())

    def test_listar_devuelve_solo_los_propios(self):
        Producto.objects.create(nombre="De Beto", descripcion="x", precio="1", stock=1, propietario=self.beto)
        r = self.cliente(self.ana).get(self.lista)
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p["nombre"] for p in r.json()], ["Producto de Ana"])

    def test_crear_valido_asigna_propietario(self):
        r = self.cliente(self.beto).post(self.lista, VALIDO, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Producto.objects.get(nombre="Teclado").propietario, self.beto)

    def test_el_propietario_no_se_puede_falsificar_en_el_cuerpo(self):
        r = self.cliente(self.beto).post(self.lista, {**VALIDO, "propietario": "ana"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Producto.objects.get(nombre="Teclado").propietario, self.beto)

    def test_el_dueno_edita_y_elimina_lo_suyo(self):
        c = self.cliente(self.ana)
        r = c.patch(self.detalle_ana, {"nombre": "Editado"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.p_ana.refresh_from_db()
        self.assertEqual(self.p_ana.nombre, "Editado")
        self.assertEqual(c.delete(self.detalle_ana).status_code, 204)
        self.assertFalse(Producto.objects.filter(pk=self.p_ana.pk).exists())


class EntradaInvalidaTests(ApiBase):
    """Entrada inválida: se rechaza con 400 y la base no cambia."""

    def test_rechaza_entradas_invalidas_sin_modificar_la_base(self):
        casos = {
            "nombre corto": {**VALIDO, "nombre": "ab"},
            "nombre vacío": {**VALIDO, "nombre": "   "},
            "precio negativo": {**VALIDO, "precio": "-1"},
            "stock negativo": {**VALIDO, "stock": -5},
            "stock sobre el máximo": {**VALIDO, "stock": 100_001},
            "falta un campo": {"nombre": "Sin precio"},
        }
        c = self.cliente(self.ana)
        for nombre, datos in casos.items():
            with self.subTest(caso=nombre):
                r = c.post(self.lista, datos, format="json")
                self.assertEqual(r.status_code, 400)
        self.assertEqual(Producto.objects.count(), 1)

    def test_edicion_invalida_no_cambia_el_registro(self):
        r = self.cliente(self.ana).patch(self.detalle_ana, {"stock": -1}, format="json")
        self.assertEqual(r.status_code, 400)
        self.p_ana.refresh_from_db()
        self.assertEqual(self.p_ana.stock, 1)


class SinAutenticacionTests(ApiBase):
    """P3: usuario anónimo o credenciales inválidas."""

    def test_anonimo_recibe_401_en_todas_las_operaciones(self):
        c = self.cliente()
        respuestas = [
            c.get(self.lista), c.post(self.lista, VALIDO, format="json"),
            c.get(self.detalle_ana), c.put(self.detalle_ana, VALIDO, format="json"),
            c.patch(self.detalle_ana, {"nombre": "Hackeado"}, format="json"),
            c.delete(self.detalle_ana),
        ]
        self.assertEqual({r.status_code for r in respuestas}, {401})
        self.assertEqual(Producto.objects.count(), 1)
        self.p_ana.refresh_from_db()
        self.assertEqual(self.p_ana.nombre, "Producto de Ana")

    def test_token_invalido_recibe_401(self):
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION="Token no-es-un-token-valido")
        self.assertEqual(c.get(self.lista).status_code, 401)

    def test_credenciales_incorrectas_no_entregan_token(self):
        r = APIClient().post(reverse("api-token"), {"username": "ana", "password": "incorrecta"})
        self.assertEqual(r.status_code, 400)
        self.assertNotIn("token", r.json())


class SinPermisoTests(ApiBase):
    """P4: un usuario no puede ver ni modificar recursos ajenos (404, sin cambios)."""

    def test_otro_usuario_no_ve_edita_ni_elimina(self):
        c = self.cliente(self.beto)
        respuestas = [
            c.get(self.detalle_ana),
            c.put(self.detalle_ana, {**VALIDO, "nombre": "Hackeado"}, format="json"),
            c.patch(self.detalle_ana, {"nombre": "Hackeado"}, format="json"),
            c.delete(self.detalle_ana),
        ]
        self.assertEqual({r.status_code for r in respuestas}, {404})
        self.p_ana.refresh_from_db()
        self.assertEqual(self.p_ana.nombre, "Producto de Ana")
        self.assertTrue(Producto.objects.filter(pk=self.p_ana.pk).exists())

    def test_el_personal_ve_todos(self):
        r = self.cliente(self.admin).get(self.lista)
        self.assertEqual(len(r.json()), 1)


class CorsTests(ApiBase):
    """CORS en el servidor (la comprobación definitiva se hace en el navegador)."""

    def preflight(self, origen):
        return APIClient().options(
            self.lista,
            HTTP_ORIGIN=origen,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
        )

    def test_origen_autorizado_recibe_la_cabecera_cors(self):
        r = self.preflight("http://localhost:5500")
        self.assertEqual(r["Access-Control-Allow-Origin"], "http://localhost:5500")

    def test_origen_no_autorizado_no_recibe_la_cabecera_cors(self):
        r = self.preflight("http://evil.example")
        self.assertNotIn("Access-Control-Allow-Origin", r)
