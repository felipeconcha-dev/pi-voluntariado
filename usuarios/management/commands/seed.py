from django.core.management.base import BaseCommand
from usuarios.models import Rol, Usuario
from voluntarios.models import (Habilidad, Voluntario)
from solicitudes.models import (Categoria, Solicitante)


class Command(BaseCommand):

    help = "Carga datos iniciales del sistema"

    def handle(self, *args, **kwargs):

        roles = [
            "Administrador",
            "Coordinador",
            "Secretaria",
            "Voluntario",
            "Solicitante",
        ]

        for nombre in roles:

            Rol.objects.get_or_create(
                nombre=nombre
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Roles creados correctamente."
            )
        )

        habilidades = [
            ("Primeros Auxilios", True),
            ("Construcción", True),
            ("Logística", False),
            ("Conducción", True),
        ]

        for nombre, requiere_validacion in habilidades:

            Habilidad.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "requiere_validacion": requiere_validacion
                }
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Habilidades creadas correctamente."
            )
        )

        categorias = [
            "Primeros Auxilios",
            "Emergencias",
            "Construcción",
            "Apoyo Comunitario",
        ]

        for nombre in categorias:

            Categoria.objects.get_or_create(
                nombre=nombre
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Categorías creadas correctamente."
            )
        )

        usuarios_prueba = [
            {
                "username": "admin",
                "password": "Admin123*",
                "email": "admin@voluntariado.cl",
                "rol": "Administrador",
            },
            {
                "username": "secretaria",
                "password": "Admin123*",
                "email": "secretaria@voluntariado.cl",
                "rol": "Secretaria",
            },
            {
                "username": "coordinador",
                "password": "Admin123*",
                "email": "coordinador@voluntariado.cl",
                "rol": "Coordinador",
            },
            {
                "username": "voluntario1",
                "password": "Admin123*",
                "email": "voluntario1@voluntariado.cl",
                "rol": "Voluntario",
            },
            {
                "username": "solicitante1",
                "password": "Admin123*",
                "email": "solicitante1@voluntariado.cl",
                "rol": "Solicitante",
            },
        ]

# Crear usuarios y asignar roles
        for datos in usuarios_prueba:

            usuario, creado = Usuario.objects.get_or_create(
                username=datos["username"],
                defaults={
                    "email": datos["email"]
                }
            )

            if creado:
                usuario.set_password(
                    datos["password"]
                )
                usuario.save()

            rol = Rol.objects.get(
                nombre=datos["rol"]
            )

            usuario.roles.add(rol)

# Crear Voluntario
        usuario_voluntario = Usuario.objects.get(
            username="voluntario1"
        )

        Voluntario.objects.get_or_create(
            usuario=usuario_voluntario,
            defaults={
                "fecha_nacimiento": "1995-01-01",
                "zona_geografica": "Quilicura",
                "disponibilidad": "Fines de semana",
            }
        )

# Crear Solicitante
        usuario_solicitante = Usuario.objects.get(
            username="solicitante1"
        )

        Solicitante.objects.get_or_create(
            usuario=usuario_solicitante,
            defaults={
                "tipo_solicitante": "PERSONA"
            }
        )

# Mostrar credenciales
        self.stdout.write(
            self.style.SUCCESS(
                "\n=============================="
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "USUARIOS DE PRUEBA"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "=============================="
            )
        )

        for usuario in usuarios_prueba:

            self.stdout.write(
                f"{usuario['username']} / Admin123*"
            )

        self.stdout.write(
            self.style.SUCCESS(
                "========*=====================\n"
            )
        )