from django.db import models
from django.contrib.auth.models import AbstractUser


class Rol(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Usuario(AbstractUser):
    rut = models.CharField(
        max_length=12,
        unique=True,
        blank=True,
        null=True
    )

    telefono = models.CharField(
        max_length=20,
        blank=True
    )

    roles = models.ManyToManyField(
        Rol,
        related_name='usuarios'
    )

    def __str__(self):
        nombre_completo = f"{self.first_name} {self.last_name}".strip()
        return nombre_completo or self.username