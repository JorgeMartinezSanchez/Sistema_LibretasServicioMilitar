from django.conf import settings
from django.db import models
from django.utils import timezone


class Accion(models.TextChoices):
    LOGIN = "LOGIN", "Inicio de sesión"
    LOGOUT = "LOGOUT", "Cierre de sesión"
    CREATE = "CREATE", "Creación"
    UPDATE = "UPDATE", "Modificación"
    DELETE = "DELETE", "Eliminación"
    STATE_CHANGE = "STATE_CHANGE", "Cambio de estado"
    ROLE_CHANGE = "ROLE_CHANGE", "Cambio de rol"


class Entidad(models.TextChoices):
    """Mismos valores que el filtro "Entidad" del panel (AUDIT_ENTITY_OPTIONS)."""

    LIBRETA = "Libreta", "Libreta"
    USUARIO = "Usuario", "Usuario"
    CIVIL = "Premilitar", "Premilitar"
    MILITAR = "Militar", "Militar"
    SESION = "Sesion", "Sesión"


class EventoAuditoria(models.Model):
    """
    Bitácora: quién hizo qué, cuándo, desde dónde y sobre qué objeto.
    Es solo de escritura (RN-A1): un evento guardado no se edita ni se borra.
    """

    timestamp = models.DateTimeField("fecha y hora", default=timezone.now, editable=False, db_index=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="usuario", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="eventos_auditoria",
    )
    # Copia del nombre de usuario: el evento se sigue leyendo aunque el usuario cambie.
    actor = models.CharField("actor", max_length=150, blank=True)
    action = models.CharField("acción", max_length=20, choices=Accion.choices, db_index=True)
    entity = models.CharField("entidad", max_length=20, choices=Entidad.choices, db_index=True)
    entity_id = models.PositiveBigIntegerField("id del objeto", null=True, blank=True)
    detail = models.CharField("detalle", max_length=255, blank=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    # {"campo": {"antes": x, "despues": y}}
    cambios = models.JSONField("antes/después", default=dict, blank=True)

    class Meta:
        verbose_name = "evento de auditoría"
        verbose_name_plural = "eventos de auditoría"
        ordering = ["-timestamp", "-id"]
        indexes = [models.Index(fields=["entity", "entity_id"])]

    def __str__(self):
        return f"{self.timestamp:%Y-%m-%d %H:%M} {self.actor} {self.action} {self.entity}#{self.entity_id or ''}"

    def save(self, *args, **kwargs):
        from .reglas import validar_evento_inmutable

        validar_evento_inmutable(self)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        from .reglas import validar_evento_inmutable

        validar_evento_inmutable(self, borrar=True)
