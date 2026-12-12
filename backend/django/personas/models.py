from django.db import models

from personas.esquema import tabla_content


class Grupo(models.Model):
    nombre = models.CharField(max_length=3, null=False, blank=False)

    class Meta:
        db_table = tabla_content("grupo")
        verbose_name = "Grupo"
        verbose_name_plural = "Grupos"

class Solicitante(models.Model):
    primer_nombre = models.CharField(max_length=50, null=False, blank=False)
    segundo_nombre = models.CharField(max_length=50, null=False, blank=True)
    apellido_paterno = models.CharField(max_length=50, null=False, blank=False)
    apellido_materno = models.CharField(max_length=50, null=False, blank=False)
    grupo_sanguineo = models.CharField(max_length=5, null=False, blank=False)
    estatura = models.CharField(max_length=10, null=False, blank=False)
    edad = models.IntegerField()
    peso = models.FloatField()
    grupo = models.ForeignKey(
        Grupo,
        on_delete=models.CASCADE,
        null=False,
        related_name="solicitantes",
    )

    class Meta:
        db_table = tabla_content("solicitante")
        verbose_name = "Solicitante"
        verbose_name_plural = "Solicitantes"

class Militar(models.Model):
    primer_nombre = models.CharField(max_length=50, null=False, blank=False)
    segundo_nombre = models.CharField(max_length=50, null=False, blank=True)
    apellido_paterno = models.CharField(max_length=50, null=False, blank=False)
    apellido_materno = models.CharField(max_length=50, null=False, blank=False)
    rango = models.CharField(max_length=50, null=False, blank=False)

    class Meta:
        db_table = tabla_content("militar")
        verbose_name = "Militar"
        verbose_name_plural = "Militares"
