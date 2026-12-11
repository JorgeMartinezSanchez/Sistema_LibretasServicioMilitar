from django.db import models

from personas.esquema import tabla_content

class Solicitante(models.Model):
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50)
    apellido_paterno = models.CharField(max_length=50)
    apellido_materno = models.CharField(max_length=50)
    grupo_sanguineo = models.CharField(max_length=5)
    estatura = models.CharField(max_length=10)
    edad = models.IntegerField()
    peso = models.FloatField()

    class Meta:
        db_table = tabla_content("solicitante")
        verbose_name = "Solicitante"
        verbose_name_plural = "Solicitantes"

class Militar(models.Model):
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50)
    apellido_paterno = models.CharField(max_length=50)
    apellido_materno = models.CharField(max_length=50)
    rango = models.CharField(max_length=50)

    class Meta:
        db_table = tabla_content("militar")
        verbose_name = "Militar"
        verbose_name_plural = "Militares"