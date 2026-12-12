import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crea el único superusuario inicial configurado en variables de entorno."

    def handle(self, *args, **options):
        User = get_user_model()

        # No crear cuentas adicionales en cada reinicio del contenedor.
        existente = User.objects.filter(is_superuser=True).first()
        if existente:
            self.stdout.write(self.style.SUCCESS(
                f"Ya existe un superusuario ({existente.email}); no se creó otro."
            ))
            return

        email = os.getenv("DJANGO_SUPERUSER_EMAIL")
        username = os.getenv("DJANGO_SUPERUSER_USERNAME") or email
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD")
        militar_id = os.getenv("DJANGO_SUPERUSER_MILITAR_ID")

        if not all((email, username, password, militar_id)):
            raise CommandError(
                "Configura DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD "
                "y DJANGO_SUPERUSER_MILITAR_ID (DJANGO_SUPERUSER_USERNAME es opcional)."
            )

        try:
            militar_id = int(militar_id)
        except ValueError as exc:
            raise CommandError("DJANGO_SUPERUSER_MILITAR_ID debe ser un número entero.") from exc

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            militar_id=militar_id,
        )
        self.stdout.write(self.style.SUCCESS(f"Superusuario {email} creado."))
