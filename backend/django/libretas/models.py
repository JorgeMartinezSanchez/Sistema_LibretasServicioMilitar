from django.db import models
from ..personas.models import Premilitar, Militar

class Libreta(models.Model):
    
    fecha_inicio = models.DateField()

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

    premilitar = models.ForeignKey(
        Premilitar,
        on_delete=models.CASCADE
    )

    militar = models.ForeignKey(
        Militar,
        on_delete=models.CASCADE
    )

    grupo = models.CharField(max_length=5)