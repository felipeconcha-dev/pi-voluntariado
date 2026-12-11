from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Rol


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'rut',
        'acepto_tratamiento_datos',
        'is_active',
    )
    list_filter = ('is_active', 'acepto_tratamiento_datos', 'roles')

    fieldsets = UserAdmin.fieldsets + (
        (
            'Información adicional y privacidad',
            {
                'fields': (
                    'rut',
                    'telefono',
                    'roles',
                    'acepto_tratamiento_datos',
                    'fecha_consentimiento',
                    'debe_cambiar_password',
                )
            },
        ),
    )