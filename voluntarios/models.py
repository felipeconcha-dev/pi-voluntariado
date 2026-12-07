from django.db import models
from usuarios.models import Usuario


class Voluntario(models.Model):

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name='voluntario'
    )

    fecha_nacimiento = models.DateField()

    zona_geografica = models.CharField(
        max_length=100
    )

    disponibilidad = models.CharField(
        max_length=100
    )

    def __str__(self):
        return str(self.usuario)


class Habilidad(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    requiere_validacion = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.nombre


class VoluntarioHabilidad(models.Model):

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('VALIDADA', 'Validada'),
        ('RECHAZADA', 'Rechazada'),
    ]

    voluntario = models.ForeignKey(
        Voluntario,
        on_delete=models.CASCADE
    )

    habilidad = models.ForeignKey(
        Habilidad,
        on_delete=models.CASCADE
    )

    estado_validacion = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    fecha_registro = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.voluntario} - {self.habilidad}"