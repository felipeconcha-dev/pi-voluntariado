from django.contrib import admin
from .models import Voluntario, Habilidad, VoluntarioHabilidad


@admin.register(Voluntario)
class VoluntarioAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'usuario',
        'region',
        'comuna',
        'horario_preferencia',
        'habilidades_declaradas',
    )
    list_filter = ('region', 'comuna', 'horario_preferencia')
    search_fields = (
        'usuario__username',
        'usuario__first_name',
        'usuario__last_name',
        'usuario__rut',
    )

    @admin.display(description='Habilidades declaradas')
    def habilidades_declaradas(self, obj):
        """Muestra en una línea las habilidades y su estado de validación."""
        items = obj.voluntario_habilidades.select_related('habilidad').all()
        if not items:
            return 'Sin habilidades'
        return ', '.join(f"{vh.habilidad.nombre} ({vh.estado_validacion})" for vh in items)


@admin.register(Habilidad)
class HabilidadAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'requiere_validacion')
    list_filter = ('requiere_validacion',)
    search_fields = ('nombre',)


@admin.register(VoluntarioHabilidad)
class VoluntarioHabilidadAdmin(admin.ModelAdmin):
    list_display = ('id', 'voluntario', 'habilidad', 'estado_validacion', 'fecha_registro')
    list_filter = ('estado_validacion', 'habilidad')
    search_fields = ('voluntario__usuario__username', 'habilidad__nombre')