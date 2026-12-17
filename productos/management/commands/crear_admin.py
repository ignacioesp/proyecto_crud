import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        "Crea el administrador inicial a partir de variables de entorno "
        "(DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_PASSWORD y, opcional, "
        "DJANGO_SUPERUSER_EMAIL). Si faltan las variables o el usuario ya existe, "
        "no hace nada. La contraseña nunca se escribe en el código."
    )

    def handle(self, *args, **options):
        usuario = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        clave = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        correo = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")

        if not usuario or not clave:
            self.stdout.write("crear_admin: sin variables, no se crea ningún usuario.")
            return

        User = get_user_model()
        if User.objects.filter(username=usuario).exists():
            self.stdout.write("crear_admin: el usuario ya existe, no se modifica.")
            return

        User.objects.create_superuser(username=usuario, email=correo, password=clave)
        self.stdout.write(f"crear_admin: usuario '{usuario}' creado.")
