"""
Punto único para escribir en la bitácora. Otras apps llaman a estas
funciones (no crean EventoAuditoria a mano).
"""
from .models import Accion, Entidad, EventoAuditoria
from .reglas import (
    accion_para_cambio_de_usuario, describir_cambio_de_usuario, diferencias, ip_del_request, limpiar_cambios,
)


def registrar(actor, action, entity, entity_id=None, detail="", request=None, cambios=None):
    usuario = actor if getattr(actor, "is_authenticated", False) else None
    return EventoAuditoria.objects.create(
        usuario=usuario,
        actor=getattr(usuario, "username", "") or "",
        action=action,
        entity=entity,
        entity_id=entity_id,
        detail=(detail or "")[:255],
        ip=ip_del_request(request),
        cambios=limpiar_cambios(cambios),
    )


def registrar_login(usuario, request=None, metodo="Correo/contraseña"):
    return registrar(usuario, Accion.LOGIN, Entidad.SESION, detail=metodo, request=request)


def registrar_logout(usuario, request=None):
    return registrar(usuario, Accion.LOGOUT, Entidad.SESION, request=request)


def registrar_creacion_usuario(actor, usuario, request=None):
    return registrar(
        actor, Accion.CREATE, Entidad.USUARIO, usuario.pk, request=request,
        detail=f"Usuario {usuario.email} creado con rol {usuario.role}",
        cambios={"email": {"antes": None, "despues": usuario.email}, "role": {"antes": None, "despues": usuario.role}},
    )


def registrar_edicion_usuario(actor, usuario, antes, despues, request=None):
    """antes/despues: dicts con los campos editables. No registra nada si no cambió nada."""
    cambios = diferencias(antes, despues)
    accion = accion_para_cambio_de_usuario(cambios)
    if accion is None:
        return None
    return registrar(
        actor, accion, Entidad.USUARIO, usuario.pk, request=request,
        detail=describir_cambio_de_usuario(cambios), cambios=cambios,
    )


def registrar_cambio_estado_libreta(actor, libreta, estado_anterior, request=None):
    """Para cuando exista la API de libretas: llamar después de guardar el nuevo estado."""
    Estado = type(libreta).EstadoLibreta
    etiqueta = lambda codigo: Estado(codigo).label.capitalize() if codigo in Estado.values else codigo  # noqa: E731
    return registrar(
        actor, Accion.STATE_CHANGE, Entidad.LIBRETA, libreta.pk, request=request,
        detail=f"{etiqueta(estado_anterior)} → {etiqueta(libreta.estado)}",
        cambios={"estado": {"antes": estado_anterior, "despues": libreta.estado}},
    )
