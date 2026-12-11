from django.core.validators import MinValueValidator
from django.db import models
from usuarios.models import Usuario
from voluntarios.models import Habilidad
from voluntariado.catalogos import REGIONES, COMUNAS, HORARIOS


class Solicitante(models.Model):
    TIPOS = [
        ('PERSONA', 'Persona'),
        ('INSTITUCION', 'Institución'),
    ]

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name='solicitante',
    )
    tipo_solicitante = models.CharField(max_length=20, choices=TIPOS)

    def __str__(self):
        return str(self.usuario)


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    habilidad_sugerida = models.ForeignKey(
        Habilidad,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='categorias',
    )

    def __str__(self):
        return self.nombre


class Solicitud(models.Model):
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('EN_PROCESO', 'En Proceso'),
        ('COMPLETADA', 'Completada'),
        ('CANCELADA', 'Cancelada'),
    ]

    solicitante = models.ForeignKey(
        Solicitante,
        on_delete=models.PROTECT,
        related_name='solicitudes',
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='solicitudes',
    )
    # Opcional: si es mano de obra general, puede quedar en None
    habilidad_requerida = models.ForeignKey(
        Habilidad,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name='solicitudes',
    )

    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    region = models.CharField(max_length=100, choices=REGIONES, default='Metropolitana')
    comuna = models.CharField(max_length=100, choices=COMUNAS)
    fecha_actividad = models.DateField()
    horario_requerido = models.CharField(
        max_length=20,
        choices=HORARIOS,
        default='NINGUNO',
    )
    cantidad_voluntarios = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    # Archivo o fotografía de respaldo opcional (WF-04)
    nombre_archivo_respaldo = models.CharField(max_length=255, blank=True)
    ruta_archivo_cifrado = models.CharField(max_length=500, blank=True)
    content_type_respaldo = models.CharField(max_length=100, blank=True)

    fecha_solicitud = models.DateField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='PENDIENTE')

    def __str__(self):
        return self.titulo