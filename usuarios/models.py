from django.contrib.auth.models import AbstractUser
from django.db import models


class Rol(models.Model):
    ADMINISTRADOR = 'Administrador'
    COORDINADOR = 'Coordinador'
    SECRETARIA = 'Secretaria'
    VOLUNTARIO = 'Voluntario'
    SOLICITANTE = 'Solicitante'

    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Usuario(AbstractUser):
    rut = models.CharField(max_length=12, unique=True, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True)
    roles = models.ManyToManyField(Rol, related_name='usuarios')

    # Consentimiento informado (C-05 / WF-01)
    acepto_tratamiento_datos = models.BooleanField(default=False)
    fecha_consentimiento = models.DateTimeField(null=True, blank=True)

    # Para cuentas creadas excepcionalmente por Secretaría
    debe_cambiar_password = models.BooleanField(default=False)

    def tiene_rol(self, nombre_rol: str) -> bool:
        return self.roles.filter(nombre=nombre_rol).exists()

    def nombres_roles(self) -> list[str]:
        return list(self.roles.values_list('nombre', flat=True))

    def __str__(self):
        nombre_completo = f"{self.first_name} {self.last_name}".strip()
        return nombre_completo or self.username