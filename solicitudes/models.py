from django.db import models

from usuarios.models import Usuario
from voluntarios.models import Habilidad


class Solicitante(models.Model):

    TIPOS = [
        ('PERSONA', 'Persona'),
        ('INSTITUCION', 'Institución'),
    ]

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name='solicitante'
    )

    tipo_solicitante = models.CharField(
        max_length=20,
        choices=TIPOS
    )

    def __str__(self):
        return str(self.usuario)


class Categoria(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    def __str__(self):
        return self.nombre


class Solicitud(models.Model):
    """
    Solicitud de ayuda o actividad que requiere voluntarios.

    Para el MVP se utilizan listas acotadas de regiones y comunas
    pertenecientes al área de cobertura inicial del proyecto.

    Esta decisión simplifica la validación de datos, evita errores
    de escritura y permite aplicar filtros de ubicación durante
    la selección de voluntarios (WF-05).

    La solución puede ampliarse posteriormente mediante tablas
    parametrizables o catálogos nacionales de regiones y comunas.
    """

    REGIONES = [
        ("Metropolitana", "Metropolitana"),
    ]

    COMUNAS = [
        ("Quilicura", "Quilicura"),
        ("Santiago Centro", "Santiago Centro"),
        ("Maipú", "Maipú"),
        ("Pudahuel", "Pudahuel"),
    ]

    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('EN_PROCESO', 'En Proceso'),
        ('COMPLETADA', 'Completada'),
        ('CANCELADA', 'Cancelada'),
    ]

    solicitante = models.ForeignKey(
        Solicitante,
        on_delete=models.PROTECT,
        related_name='solicitudes'
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT
    )

    # Habilidad principal requerida para la actividad.
    # Se utiliza posteriormente en WF-05 para filtrar
    # y proponer voluntarios con habilidades validadas.
    habilidad_requerida = models.ForeignKey(
        Habilidad,
        on_delete=models.PROTECT,
        related_name='solicitudes'
    )
    """
    Para el MVP se considera que cada categoría
    representa la habilidad principal requerida
    por la solicitud.

    Esta decisión simplifica el proceso de
    selección de candidatos en WF-05.

    En futuras versiones una solicitud podrá
    requerir múltiples habilidades específicas.
    """

    titulo = models.CharField(
        max_length=150
    )

    descripcion = models.TextField()

    region = models.CharField(
        max_length=100,
        choices=REGIONES
    )

    comuna = models.CharField(
        max_length=100,
        choices=COMUNAS
    )

    fecha_actividad = models.DateField()

    cantidad_voluntarios = models.PositiveIntegerField()

    fecha_solicitud = models.DateField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE'
    )

    def __str__(self):
        return self.titulo