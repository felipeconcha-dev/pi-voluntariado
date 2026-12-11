from django.db import models
from usuarios.models import Usuario
from voluntariado.catalogos import REGIONES, COMUNAS, HORARIOS


class Voluntario(models.Model):
    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name='voluntario',
    )
    fecha_nacimiento = models.DateField()
    region = models.CharField(
        max_length=100,
        choices=REGIONES,
        default='Metropolitana',
    )
    comuna = models.CharField(
        max_length=100,
        choices=COMUNAS,
        default='Santiago Centro',
    )
    dias_disponibles = models.JSONField(default=list)
    horario_preferencia = models.CharField(
        max_length=20,
        choices=HORARIOS,
        default='NINGUNO',
    )

    def __str__(self):
        return str(self.usuario)


class Habilidad(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    requiere_validacion = models.BooleanField(default=False)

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
        on_delete=models.CASCADE,
        related_name='voluntario_habilidades',
    )
    habilidad = models.ForeignKey(
        Habilidad,
        on_delete=models.CASCADE,
        related_name='habilidad_voluntarios',
    )
    estado_validacion = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='PENDIENTE',
    )
    fecha_registro = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('voluntario', 'habilidad')

    def __str__(self):
        return f"{self.voluntario} - {self.habilidad.nombre} ({self.estado_validacion})"