from django.db import models
from django.utils import timezone
from usuarios.models import Usuario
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
        related_name='asignaciones',
    )
    voluntario = models.ForeignKey(
        Voluntario,
        on_delete=models.CASCADE,
        related_name='asignaciones',
    )
    fecha_asignacion = models.DateField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='PENDIENTE')

    class Meta:
        unique_together = ('solicitud', 'voluntario')

    def __str__(self):
        return f"{self.voluntario} - {self.solicitud}"


class Confirmacion(models.Model):
    RESPUESTAS = [
        ('CONFIRMADO', 'Confirmado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    asignacion = models.OneToOneField(
        Asignacion,
        on_delete=models.CASCADE,
        related_name='confirmacion',
    )
    fecha_envio = models.DateField(auto_now_add=True)
    fecha_respuesta = models.DateField(null=True, blank=True)
    respuesta = models.CharField(max_length=20, choices=RESPUESTAS, null=True, blank=True)
    comentario = models.TextField(blank=True)

    def dias_transcurridos(self) -> int:
        return (timezone.localdate() - self.fecha_envio).days

    def esta_en_plazo(self) -> bool:
        return self.dias_transcurridos() <= 3

    def __str__(self):
        return f"Confirmación - {self.asignacion}"


class Asistencia(models.Model):
    asignacion = models.OneToOneField(
        Asignacion,
        on_delete=models.CASCADE,
        related_name='asistencia',
    )
    fecha_registro = models.DateField(auto_now_add=True)
    presente = models.BooleanField(default=False)
    registrado_por = models.ForeignKey(
        Usuario,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='asistencias_registradas',
    )

    def __str__(self):
        return f"Asistencia - {self.asignacion}"