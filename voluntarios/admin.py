from django.contrib import admin

from .models import (
    Voluntario,
    Habilidad,
    VoluntarioHabilidad
)


@admin.register(Voluntario)
class VoluntarioAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "usuario",
        "zona_geografica",
        "disponibilidad"
    )

    search_fields = (
        "usuario__username",
        "usuario__first_name",
        "usuario__last_name"
    )


@admin.register(Habilidad)
class HabilidadAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "nombre",
        "requiere_validacion"
    )

    search_fields = (
        "nombre",
    )


@admin.register(VoluntarioHabilidad)
class VoluntarioHabilidadAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "voluntario",
        "habilidad",
        "estado_validacion"
    )

    list_filter = (
        "estado_validacion",
    )