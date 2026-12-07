from django.contrib import admin

from .models import (
    Categoria,
    Solicitante,
    Solicitud
)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'nombre',
    )


@admin.register(Solicitante)
class SolicitanteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'usuario',
        'tipo_solicitante'
    )


@admin.register(Solicitud)
class SolicitudAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'titulo',
        'categoria',
        'estado',
        'fecha_solicitud'
    )

    list_filter = (
        'estado',
        'categoria'
    )