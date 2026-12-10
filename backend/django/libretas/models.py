from django.db import models
from personas.esquema import tabla_content
from personas.models import Civiles, Militar

class Libreta(models.Model):
    
    fecha_inicio = models.DateField(auto_now_add=True)

    premilitar = models.ForeignKey(
        Civiles,
        on_delete=models.CASCADE
    )

    class EstadoLibreta(models.TextChoices):
        REGISTRADO = 'REG', 'REGISTRADO'
        ENVIADO = 'ENV', 'ENVIADO'
        RECIBIDO = 'REC', 'RECIBIDO'
        DEVUELTO_CORRECCION = 'DEV', 'DEVUELTO PARA CORRECCIÓN'
        ENTREGADO = 'ENT', 'ENTREGADO'
        REVERTIDO = 'REV', 'REVERTIDO'
        SOL_DESARCHIVO = 'SOL', 'SOLICITUD DE DESARCHIVO'
        CONCLUIDO = 'CON', 'CONCLUIDO'

    estado = models.CharField(
        max_length=3,
        choices=EstadoLibreta.choices,
        default=EstadoLibreta.REGISTRADO,
    )

    militar = models.ForeignKey(
        Militar,
        on_delete=models.CASCADE
    )

    grupo = models.CharField(max_length=5)

    class Meta:
        db_table = tabla_content("libreta")
        verbose_name = "Libreta"
        verbose_name_plural = "Libretas"