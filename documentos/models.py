from django.db import models
from django.utils import timezone
from usuarios.models import Usuario
from voluntarios.models import VoluntarioHabilidad


class Documento(models.Model):
    TIPOS = [
        ('CERTIFICADO', 'Certificado / Curso'),
        ('TITULO', 'Título o Licencia'),
        ('EXPERIENCIA', 'Constancia de Experiencia'),
        ('OTRO', 'Otro respaldo'),
    ]

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('VALIDADO', 'Validado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    voluntario_habilidad = models.ForeignKey(
        VoluntarioHabilidad,
        on_delete=models.CASCADE,
        related_name='documentos',
    )
    tipo_documento = models.CharField(
        max_length=30,
        choices=TIPOS,
        default='CERTIFICADO',
    )
    nombre_archivo = models.CharField(max_length=255)
    ruta_archivo_cifrado = models.CharField(max_length=500, blank=True)
    content_type = models.CharField(max_length=100, blank=True)
    tamano_bytes = models.PositiveIntegerField(default=0)

    fecha_carga = models.DateField(auto_now_add=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='PENDIENTE',
    )
    observacion = models.TextField(blank=True)

    validado_por = models.ForeignKey(
        Usuario,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='documentos_validados',
    )
    fecha_validacion = models.DateTimeField(null=True, blank=True)

    def esta_vigente(self) -> bool:
        if self.fecha_vencimiento is None:
            return True
        return self.fecha_vencimiento >= timezone.localdate()

    def __str__(self):
        return f"{self.nombre_archivo} ({self.estado})"