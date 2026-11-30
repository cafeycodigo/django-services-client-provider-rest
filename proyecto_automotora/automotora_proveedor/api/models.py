from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Vehiculo(models.Model):
    patente = models.CharField(max_length=12, unique=True)
    marca = models.CharField(max_length=60)
    modelo = models.CharField(max_length=80)
    anio = models.PositiveIntegerField(
        validators=[MinValueValidator(1886), MaxValueValidator(2100)]
    )
    precio = models.PositiveIntegerField()
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ["patente"]

    def __str__(self):
        return f"{self.patente} · {self.marca} {self.modelo}"
