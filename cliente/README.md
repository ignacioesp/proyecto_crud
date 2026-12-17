# Cliente web de prueba

Página única (HTML + JS, sin dependencias) para probar la API desde **otro origen** que Django.

## Uso local

1. Terminal 1 (API, origen `http://localhost:8000`): en `.env` debe estar `CORS_ALLOWED_ORIGINS=http://localhost:5500`.
   ```
   python manage.py runserver 8000
   ```
2. Terminal 2 (cliente autorizado, origen `http://localhost:5500`):
   ```
   python -m http.server 5500 --directory cliente
   ```
   Abrir http://localhost:5500
3. Terminal 3 (cliente NO autorizado, origen `http://localhost:5501`), para demostrar el bloqueo CORS:
   ```
   python -m http.server 5501 --directory cliente
   ```
   Abrir http://localhost:5501 y entrar: el navegador bloquea la petición (ver Consola y Network en DevTools).

El token se guarda solo en memoria y no se muestra en pantalla. Usar solo datos ficticios.
