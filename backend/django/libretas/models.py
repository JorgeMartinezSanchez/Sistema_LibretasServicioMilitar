from django.db import models
from personas.esquema import tabla_content
from personas.models import Solicitante
from django.utils import timezone

class TipoLibreta(models.Model):

    nombre = models.CharField(max_length=100)

    class Meta:
        db_table = tabla_content("tipo_libreta")
        verbose_name = "Tipo de libreta"
        verbose_name_plural = "Tipos de libretas"

class Libreta(models.Model):

    class EstadoLibreta(models.TextChoices):
        REGISTRADO = 'registrado'
        ENVIADO = 'enviado'
        RECIBIDO = 'recibido'
        DEVUELTO_CORRECCION =  'devuelto_para_correccion'
        ENTREGADO = 'entregado'
        REVERTIDO = 'revertido'
        POR_REVERTIR = 'por_revertir'
    
    fecha_de_estado = models.DateField(default=timezone.localdate)

    numero = models.CharField(max_length=5)

    solicitante = models.ForeignKey(
        Solicitante,
        on_delete=models.CASCADE
    )

    tipo_libreta = models.ForeignKey(
        TipoLibreta,
        on_delete=models.CASCADE
    )

    estado = models.CharField(
        max_length=3,
        choices=EstadoLibreta.choices,
        default=EstadoLibreta.REGISTRADO,
    )

    grupo = models.CharField(max_length=5)

    class Meta:
        db_table = tabla_content("libreta")
        verbose_name = "Libreta"
        verbose_name_plural = "Libretas"