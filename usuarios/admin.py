from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario, Rol


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'rut',
        'telefono',
        'is_active',
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            'Información adicional',
            {
                'fields': (
                    'rut',
                    'telefono',
                    'roles'
                )
            },
        ),
    )