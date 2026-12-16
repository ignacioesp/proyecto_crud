# API de productos

Base local: `http://localhost:8000/api/` · Formato: JSON · Autenticación: token (`Authorization: Token <token>`).
No usa cookies de sesión ni CSRF, así que el cliente en otro origen (`http://localhost:5500`) solo envía el token.

## Autenticación

| Método | URL | Entrada | Respuesta |
|---|---|---|---|
| POST | `/api/token/` | `username`, `password` | 200 `{"token": "..."}` · 400 si las credenciales son inválidas |

## Productos (requieren token; cada usuario ve solo los suyos, el personal ve todos)

| Método | URL | Entrada | Respuestas |
|---|---|---|---|
| GET | `/api/productos/` | — | 200 lista · 401 sin token |
| POST | `/api/productos/` | `nombre`, `descripcion`, `precio`, `stock`, `skills` (opcional) | 201 creado · 400 inválido · 401 |
| GET | `/api/productos/<id>/` | — | 200 · 401 · 404 si no existe o es de otro usuario |
| PUT / PATCH | `/api/productos/<id>/` | campos a cambiar | 200 · 400 · 401 · 404 |
| DELETE | `/api/productos/<id>/` | — | 204 · 401 · 404 |

El propietario lo asigna el servidor con el usuario del token; si el cuerpo trae `propietario`, se ignora.

## Reglas de validación (servidor)

- `nombre`: mínimo 3 caracteres (sin contar espacios de los extremos).
- `precio`: no negativo, hasta 10 dígitos con 2 decimales.
- `stock`: entero entre 0 y 100000.

## Privados

Todos los productos son privados de su propietario. Pedir el `id` de un producto ajeno devuelve 404 (no 403), para no revelar que existe.

## CORS

Solo se autoriza el origen indicado en `CORS_ALLOWED_ORIGINS` (por defecto `http://localhost:5500`), y solo para rutas `/api/`.
La comprobación definitiva debe hacerse en el navegador (DevTools → Network).

## Ejemplos

```bash
curl -X POST http://localhost:8000/api/token/ -d "username=ana&password=CLAVE"
curl http://localhost:8000/api/productos/ -H "Authorization: Token TOKEN"
```
