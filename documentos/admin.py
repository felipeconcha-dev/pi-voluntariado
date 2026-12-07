from django.contrib import admin

from .models import Documento


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "nombre_archivo",
        "estado",
        "fecha_carga"
    )

    list_filter = (
        "estado",
    )