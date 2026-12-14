"""
Crea las cuentas iniciales del sistema, una por rol, como usuarios reales:
cada una queda vinculada a un registro de content.militar (Usuario.militar)
y su nombre, apellidos y correo salen de ese militar.

Se corre después de `cargar_datos` (necesita content.militar con filas).
Es idempotente: si se vuelve a correr, reutiliza el mismo militar y el mismo
usuario; la contraseña solo se pone al crear la cuenta (o con --reiniciar-claves),
para no pisar la que el usuario haya cambiado.

Elección del militar: el de menor id con el grado indicado que no esté ya
vinculado a otro usuario. Como data.sql es fijo (semilla 2026), las cuentas
salen siempre iguales.
"""
import unicodedata

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from personas.models import Militar
from usuarios.models import Rol, Usuario

DOMINIO = "servicio-militar.bo"

# (rol, grado del militar, contraseña inicial, correo antiguo del usuario demo)
CUENTAS = [
    (Rol.ADMIN, "Coronel", "admin123", "admin@servicio-militar.bo"),
    (Rol.SUPERVISOR, "Mayor", "super123", "supervisor@servicio-militar.bo"),
    (Rol.REGISTRADOR, "Sargento Primero", "regis123", "registrador@servicio-militar.bo"),
    (Rol.RECEPCIONISTA, "Suboficial Segundo", "recep123", None),
    (Rol.ENTREGADOR, "Sargento Segundo", "entre123", None),
]


def sin_tildes(texto):
    normal = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normal if c.isascii() and (c.isalnum() or c in ".-")).lower()


def elegir_militar(rol, grado):
    """El primer militar del grado que sea de este rol o esté libre."""
    for militar in Militar.objects.filter(rango__nombre=grado).select_related("persona", "rango").order_by("id").iterator():
        dueno = Usuario.objects.filter(militar=militar).first()
        if dueno is None or dueno.role == rol:
            return militar, dueno
    raise CommandError(f"No hay ningún militar libre con grado '{grado}'. ¿Corriste cargar_datos?")


def correo_libre(base, usuario):
    """nombre.apellido@dominio; si ya lo usa otra persona, nombre.apellido2@..."""
    n = 1
    while True:
        local = base if n == 1 else f"{base}{n}"
        email = f"{local}@{DOMINIO}"
        otro = Usuario.objects.filter(email=email).exclude(pk=getattr(usuario, "pk", None))
        if not otro.exists():
            return local, email
        n += 1


class Command(BaseCommand):
    help = "Crea las cuentas iniciales (una por rol) vinculadas a militares reales de content.militar."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reiniciar-claves", action="store_true",
            help="Vuelve a poner la contraseña inicial aunque la cuenta ya exista.",
        )

    @transaction.atomic
    def handle(self, *args, reiniciar_claves, **options):
        if not Militar.objects.exists():
            raise CommandError("content.militar está vacía. Corre antes: python manage.py cargar_datos")

        for rol, grado, clave, correo_antiguo in CUENTAS:
            militar, usuario = elegir_militar(rol, grado)
            persona = militar.persona
            base = sin_tildes(f"{persona.primer_nombre}.{persona.apellido_paterno}")
            if usuario is None:
                # La cuenta ya existía pero quedó sin militar (p. ej. tras cargar_datos --forzar).
                usuario = Usuario.objects.filter(email=f"{base}@{DOMINIO}", militar__isnull=True).first()
            if usuario is None and correo_antiguo:
                # Convierte el usuario demo de antes (conserva su id y su auditoría).
                usuario = Usuario.objects.filter(email=correo_antiguo).first()
            nuevo = usuario is None
            antiguo = None if nuevo else usuario.email

            username, email = correo_libre(base, usuario)
            usuario = usuario or Usuario(role=rol)
            usuario.militar = militar
            usuario.username = username
            usuario.email = email
            usuario.first_name = f"{persona.primer_nombre} {persona.segundo_nombre}".strip()
            usuario.last_name = f"{persona.apellido_paterno} {persona.apellido_materno}".strip()
            usuario.role = rol
            usuario.is_active = True
            if nuevo or reiniciar_claves or antiguo == correo_antiguo:
                usuario.set_password(clave)
                mostrar_clave = clave
            else:
                mostrar_clave = "(sin cambios)"
            usuario.save()

            accion = "Creado" if nuevo else ("Convertido" if antiguo == correo_antiguo else "Actualizado")
            self.stdout.write(
                f"{accion}: {email} / {mostrar_clave}  {rol}  "
                f"{militar.rango.nombre} {usuario.get_full_name()} (militar_id={militar.id})"
            )
