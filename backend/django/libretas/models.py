from django.db import models
from personas.esquema import tabla_content
from personas.models import Solicitante, Militar
from django.utils import timezone

class EstadoLibreta(models.TextChoices):
    REGISTRADO = 'registrado', 'Registrado'
    ENVIADO = 'enviado', 'Enviado'
    RECIBIDO = 'recibido', 'Recibido'
    DEVUELTO_PARA_CORRECCION = 'devuelto_para_correccion', 'Devuelto para corrección'
    REVISADO = 'revisado', 'Revisado'
    ENTREGADO = 'entregado', 'Entregado'
    POR_REVERTIR = 'por_revertir', 'Por revertir'
    REVERTIDO = 'revertido', 'Revertido'

class TipoLibreta(models.Model):

    nombre = models.CharField(max_length=100)

    class Meta:
        db_table = tabla_content("tipo_libreta")
        verbose_name = "Tipo de libreta"
        verbose_name_plural = "Tipos de libretas"

class Libreta(models.Model):
    
    fecha_de_estado = models.DateField(default=timezone.localdate)

    numero = models.CharField(max_length=5, blank=True)

    solicitante = models.OneToOneField(
        Solicitante,
        on_delete=models.CASCADE,
        null=False,
        related_name="libreta",
    )

    tipo_libreta = models.ForeignKey(
        TipoLibreta,
        on_delete=models.CASCADE,
        null=False
    )

    estado = models.CharField(
        max_length=100,
        choices=EstadoLibreta.choices,
        default=EstadoLibreta.REGISTRADO,
        null=False,
        blank=False
    )

    grupo = models.CharField(max_length=5, null=False, blank=False)

    militar = models.ForeignKey(
        Militar,
        on_delete=models.CASCADE,
        null=False,
        blank=False,
        related_name="libretas",
    )

    class Meta:
        db_table = tabla_content("libreta")
        verbose_name = "Libreta"
        verbose_name_plural = "Libretas"
