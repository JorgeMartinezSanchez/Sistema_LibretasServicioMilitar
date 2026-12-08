"""
Reglas de negocio de usuarios, en un solo lugar (requisito: reglas
centralizadas y con tests). Las vistas y serializers solo llaman a estas
funciones; no repiten la lógica.
"""
from rest_framework.exceptions import ValidationError

from .models import Rol

ROLES_PANEL_ADMIN = (Rol.ADMIN, Rol.SUPERVISOR)


def puede_gestionar_usuarios(usuario):
    """RN-U1: solo un ADMIN activo puede listar, crear o editar usuarios."""
    return bool(usuario and usuario.is_authenticated and usuario.is_active and usuario.role == Rol.ADMIN)


def puede_ver_panel(usuario):
    """RN-U2: ADMIN y SUPERVISOR pueden entrar al panel (métricas y auditoría)."""
    return bool(usuario and usuario.is_authenticated and usuario.is_active and usuario.role in ROLES_PANEL_ADMIN)


def validar_cambio_de_usuario(actor, usuario, cambios):
    """
    RN-U3: un administrador no puede quitarse su propio rol de ADMIN ni
    desactivar su propia cuenta (evita quedarse fuera del sistema).
    RN-U4: no se puede dejar al sistema sin ningún ADMIN activo.
    """
    nuevo_rol = cambios.get("role", usuario.role)
    nuevo_activo = cambios.get("is_active", usuario.is_active)

    if actor.pk == usuario.pk and (nuevo_rol != Rol.ADMIN or not nuevo_activo):
        raise ValidationError("No puedes quitarte el rol de administrador ni desactivar tu propia cuenta.")

    deja_de_ser_admin_activo = usuario.role == Rol.ADMIN and usuario.is_active and (
        nuevo_rol != Rol.ADMIN or not nuevo_activo
    )
    if deja_de_ser_admin_activo:
        quedan = type(usuario).objects.filter(role=Rol.ADMIN, is_active=True).exclude(pk=usuario.pk).exists()
        if not quedan:
            raise ValidationError("Debe quedar al menos un administrador activo.")
