import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from personas.models import Militar


def nombre_completo(*partes):
    return " ".join(parte.strip() for parte in partes if parte and parte.strip())


class Command(BaseCommand):
    help = "Crea el único superusuario inicial configurado en variables de entorno."

    def handle(self, *args, **options):
        User = get_user_model()

        militar_id = os.getenv("DJANGO_SUPERUSER_MILITAR_ID")
        if not militar_id:
            raise CommandError("Configura DJANGO_SUPERUSER_MILITAR_ID.")
        try:
            militar = Militar.objects.get(pk=int(militar_id))
        except (ValueError, Militar.DoesNotExist) as exc:
            raise CommandError(
                f"No existe un militar con id={militar_id} en content.militar."
            ) from exc

        persona = militar.persona
        first_name = nombre_completo(persona.primer_nombre, persona.segundo_nombre)
        last_name = nombre_completo(persona.apellido_paterno, persona.apellido_materno)

        # No crear cuentas adicionales en cada reinicio; completar nombres si
        # el superusuario ya existía sin ellos.
        existente = User.objects.filter(is_superuser=True).first()
        if existente:
            actualizados = []
            if existente.militar_id != militar.pk:
                existente.militar = militar
                actualizados.append("militar")
            if not existente.first_name.strip():
                existente.first_name = first_name
                actualizados.append("first_name")
            if not existente.last_name.strip():
                existente.last_name = last_name
                actualizados.append("last_name")
            if actualizados:
                existente.save(update_fields=actualizados)
            self.stdout.write(self.style.SUCCESS(
                f"Ya existe el superusuario ({existente.email}); "
                + ("se completaron sus nombres." if actualizados else "no se creó otro.")
            ))
            return

        email = os.getenv("DJANGO_SUPERUSER_EMAIL")
        username = os.getenv("DJANGO_SUPERUSER_USERNAME") or email
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD")
        if not all((email, username, password)):
            raise CommandError(
                "Configura DJANGO_SUPERUSER_EMAIL y DJANGO_SUPERUSER_PASSWORD "
                "(DJANGO_SUPERUSER_USERNAME es opcional)."
            )

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            militar_id=militar.pk,
            first_name=first_name,
            last_name=last_name,
        )
        self.stdout.write(self.style.SUCCESS(f"Superusuario {email} creado."))
