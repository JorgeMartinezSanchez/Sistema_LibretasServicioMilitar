"""
Reglas de negocio de auditoría y métricas, en un solo lugar (igual que
usuarios/reglas.py). Vistas, servicios y serializers solo llaman a estas
funciones.
"""
from datetime import timedelta

from rest_framework.exceptions import ValidationError

from backend.django.usuarios.reglas import puede_ver_panel

# Campos que jamás se copian a la bitácora.
CAMPOS_SENSIBLES = {"password", "contrasena", "token", "access", "refresh"}
DIAS_METRICAS = (7, 30, 90)
DIAS_METRICAS_POR_DEFECTO = 30
MAX_RANGO_AUDITORIA_DIAS = 366


class EventoInmutableError(Exception):
    pass


def puede_ver_auditoria(usuario):
    """RN-A2: la bitácora y las métricas solo las ven ADMIN y SUPERVISOR activos (RN-U2)."""
    return puede_ver_panel(usuario)


def validar_evento_inmutable(evento, borrar=False):
    """RN-A1: un evento de auditoría ya guardado no se puede modificar ni borrar."""
    if borrar or evento.pk is not None:
        raise EventoInmutableError("Los eventos de auditoría no se pueden modificar ni borrar.")


def limpiar_cambios(cambios):
    """RN-A3: nunca se guardan contraseñas ni tokens en el 'antes/después'."""
    return {campo: valor for campo, valor in (cambios or {}).items() if campo.lower() not in CAMPOS_SENSIBLES}


def diferencias(antes, despues):
    """Devuelve solo los campos que cambiaron: {campo: {"antes": a, "despues": d}}."""
    return limpiar_cambios({
        campo: {"antes": antes.get(campo), "despues": valor}
        for campo, valor in despues.items()
        if antes.get(campo) != valor
    })


def accion_para_cambio_de_usuario(cambios):
    """
    RN-A4: si en la edición cambió el rol, el evento es ROLE_CHANGE (se puede
    filtrar aparte en el panel); cualquier otro cambio es UPDATE. Si no cambió
    nada, no se registra evento (None).
    """
    from .models import Accion

    if not cambios:
        return None
    return Accion.ROLE_CHANGE if "role" in cambios else Accion.UPDATE


def describir_cambio_de_usuario(cambios):
    """Texto corto para la columna 'Detalle' del panel."""
    partes = []
    if "role" in cambios:
        partes.append(f"Rol cambiado a {cambios['role']['despues']}")
    if "is_active" in cambios:
        partes.append("Cuenta activada" if cambios["is_active"]["despues"] else "Cuenta desactivada")
    otros = [c for c in cambios if c not in ("role", "is_active")]
    if otros:
        partes.append("Campos: " + ", ".join(otros))
    return "; ".join(partes)[:255]


def validar_dias_metricas(valor):
    """RN-A5: las métricas se piden por 7, 30 o 90 días (lo que ofrece el panel)."""
    if valor in (None, ""):
        return DIAS_METRICAS_POR_DEFECTO
    try:
        dias = int(valor)
    except (TypeError, ValueError):
        dias = None
    if dias not in DIAS_METRICAS:
        raise ValidationError({"days": [f"Debe ser uno de: {', '.join(map(str, DIAS_METRICAS))}."]})
    return dias


def validar_rango_fechas(desde, hasta):
    """
    RN-A6: en la bitácora 'date_from' no puede ser posterior a 'date_to' y el
    rango no puede pasar de un año (evita consultas enormes sobre 100k+ filas).
    """
    if desde and hasta:
        if desde > hasta:
            raise ValidationError({"date_from": ["La fecha inicial no puede ser posterior a la final."]})
        if hasta - desde > timedelta(days=MAX_RANGO_AUDITORIA_DIAS):
            raise ValidationError({"date_to": [f"El rango no puede superar {MAX_RANGO_AUDITORIA_DIAS} días."]})


def ip_del_request(request):
    """
    RN-A7: la IP registrada es la del cliente. Detrás de nginx viene en
    X-Forwarded-For (se toma la primera); si no, REMOTE_ADDR.
    """
    if request is None:
        return None
    reenviada = request.META.get("HTTP_X_FORWARDED_FOR", "")
    ip = reenviada.split(",")[0].strip() if reenviada else request.META.get("REMOTE_ADDR")
    return ip or None

