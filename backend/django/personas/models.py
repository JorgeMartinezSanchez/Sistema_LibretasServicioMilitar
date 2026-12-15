from django.db import models

from personas.esquema import tabla_content

class Grupo(models.Model):
    nombre = models.CharField(max_length=200, null=False, blank=False)

    class Meta:
        db_table = tabla_content("grupo")
        verbose_name = "Grupo"
        verbose_name_plural = "Grupos"

class Solicitante(models.Model):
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

class Rango(models.Model):
    nombre = models.CharField(max_length=50, null=False, blank=False, unique=True)
    class Meta:
        db_table = tabla_content("rango")
        verbose_name = "Rango"
        verbose_name_plural = "Rangos"

class Militar(models.Model):
    rango = models.ForeignKey(
        Rango,
        on_delete=models.CASCADE,
        null=False,
        related_name="militares",
    )

    class Meta:
        db_table = tabla_content("militar")
        verbose_name = "Militar"
        verbose_name_plural = "Militares"

class Persona(models.Model):
    primer_nombre = models.CharField(max_length=50, null=False, blank=False)
    segundo_nombre = models.CharField(max_length=50, null=False, blank=True)
    apellido_paterno = models.CharField(max_length=50, null=False, blank=False)
    apellido_materno = models.CharField(max_length=50, null=False, blank=False)

    solicitante = models.OneToOneField(
        Solicitante,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="persona",
    )

    militar = models.OneToOneField(
        Militar,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="persona",
    )

    class Meta:
        db_table = tabla_content("persona")
        verbose_name = "Persona"
        verbose_name_plural = "Personas"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(solicitante__isnull=False) | models.Q(militar__isnull=False),
                name="persona_asociada_a_solicitante_o_militar",
            ),
        ]
