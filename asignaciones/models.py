from django.db import models

from voluntarios.models import Voluntario
from solicitudes.models import Solicitud


class Asignacion(models.Model):

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('CONFIRMADA', 'Confirmada'),
        ('RECHAZADA', 'Rechazada'),
        ('COMPLETADA', 'Completada'),
    ]

    solicitud = models.ForeignKey(
        Solicitud,
        on_delete=models.CASCADE,
        related_name='asignaciones'
    )

    voluntario = models.ForeignKey(
        Voluntario,
        on_delete=models.CASCADE,
        related_name='asignaciones'
    )

    fecha_asignacion = models.DateField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    def __str__(self):
        return f"{self.voluntario} - {self.solicitud}"
    
    class Meta:
        unique_together = ('solicitud', 'voluntario')

class Confirmacion(models.Model):

    RESPUESTAS = [
        ('CONFIRMADO', 'Confirmado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    asignacion = models.OneToOneField(
        Asignacion,
        on_delete=models.CASCADE,
        related_name='confirmacion'
    )

    fecha_envio = models.DateField(
        auto_now_add=True
    )

    fecha_respuesta = models.DateField(
        null=True,
        blank=True
    )

    respuesta = models.CharField(
        max_length=20,
        choices=RESPUESTAS,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Confirmación - {self.asignacion}"

class Asistencia(models.Model):

    asignacion = models.OneToOneField(
        Asignacion,
        on_delete=models.CASCADE,
        related_name='asistencia'
    )

    fecha_registro = models.DateField(
        auto_now_add=True
    )

    presente = models.BooleanField(
        default=False
    )

    def __str__(self):
        return f"Asistencia - {self.asignacion}"
