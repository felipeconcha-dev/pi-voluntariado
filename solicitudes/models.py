from django.db import models

from usuarios.models import Usuario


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

    titulo = models.CharField(
        max_length=150
    )

    descripcion = models.TextField()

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