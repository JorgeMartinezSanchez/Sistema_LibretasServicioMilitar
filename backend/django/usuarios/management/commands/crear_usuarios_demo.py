from django.core.management.base import BaseCommand

from usuarios.models import Rol, Usuario

DEMO = [
    ("admin", "admin@servicio-militar.bo", "admin123", Rol.ADMIN, "Admin", "Sistema"),
    ("supervisor", "supervisor@servicio-militar.bo", "super123", Rol.SUPERVISOR, "Sara", "Supervisora"),
    ("registrador", "registrador@servicio-militar.bo", "regis123", Rol.REGISTRADOR, "Raúl", "Registrador"),
]


class Command(BaseCommand):
    help = "Crea (o reinicia) los usuarios demo, los mismos que usa el mock del frontend."

    def handle(self, *args, **options):
        for username, email, password, role, first, last in DEMO:
            user, created = Usuario.objects.update_or_create(
                email=email,
                defaults={"username": username, "role": role, "first_name": first, "last_name": last, "is_active": True},
            )
            user.set_password(password)
            user.save()
            self.stdout.write(f"{'Creado' if created else 'Actualizado'}: {email} / {password} ({role})")
