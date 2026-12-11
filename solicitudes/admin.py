from django.contrib import admin
from .models import Categoria, Solicitante, Solicitud


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'habilidad_sugerida')
    search_fields = ('nombre',)


@admin.register(Solicitante)
class SolicitanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'tipo_solicitante')
    list_filter = ('tipo_solicitante',)


@admin.register(Solicitud)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'titulo',
        'categoria',
        'habilidad_requerida',
        'comuna',
        'fecha_actividad',
        'estado',
    )
    list_filter = ('estado', 'categoria', 'comuna', 'horario_requerido')
    search_fields = ('titulo', 'descripcion')