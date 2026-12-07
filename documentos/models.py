from django.db import models
from voluntarios.models import VoluntarioHabilidad


class Documento(models.Model):

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('VALIDADO', 'Validado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    voluntario_habilidad = models.ForeignKey(
        VoluntarioHabilidad,
        on_delete=models.CASCADE,
        related_name='documentos'
    )

    nombre_archivo = models.CharField(
        max_length=255
    )

    fecha_carga = models.DateField(
        auto_now_add=True
    )

    fecha_vencimiento = models.DateField(
        null=True,
        blank=True
    )

    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    observacion = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.nombre_archivo