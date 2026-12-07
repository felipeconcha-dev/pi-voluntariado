from django.contrib import admin

from .models import (
    Asignacion,
    Confirmacion,
    Asistencia
)


@admin.register(Asignacion)
class AsignacionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'solicitud',
        'voluntario',
        'estado',
        'fecha_asignacion'
    )

    list_filter = (
        'estado',
    )


@admin.register(Confirmacion)
class ConfirmacionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'asignacion',
        'respuesta',
        'fecha_envio',
        'fecha_respuesta'
    )

    list_filter = (
        'respuesta',
    )


@admin.register(Asistencia)
class AsistenciaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'asignacion',
        'presente',
        'fecha_registro'
    )

    list_filter = (
        'presente',
    )