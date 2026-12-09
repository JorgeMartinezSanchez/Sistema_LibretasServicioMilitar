from django.db import models

class Civiles(models.Model):
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50)
    apellido_paterno = models.CharField(max_length=50)
    apellido_materno = models.CharField(max_length=50)
    grupo_sanguineo = models.CharField(max_length=5)
    estatura = models.CharField(max_length=10)
    edad = models.IntegerField()
    peso = models.FloatField()

    class Meta:
        db_table = 'content"."civiles'
        verbose_name = "Civil"
        verbose_name_plural = "Civiles"

class Militar(models.Model):
    primer_nombre = models.CharField(max_length=50)
    segundo_nombre = models.CharField(max_length=50)
    apellido_paterno = models.CharField(max_length=50)
    apellido_materno = models.CharField(max_length=50)
    rango = models.CharField(max_length=50)

    class Meta:
        db_table = 'content"."militar'
        verbose_name = "Militar"
        verbose_name_plural = "Militares"