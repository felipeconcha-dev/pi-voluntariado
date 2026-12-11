from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from usuarios.models import Rol, Usuario
from voluntarios.models import Habilidad, Voluntario, VoluntarioHabilidad
from documentos.models import Documento
from solicitudes.models import Solicitante, Categoria, Solicitud
from asignaciones.models import Asignacion, Confirmacion


class Command(BaseCommand):
    help = 'Carga roles, habilidades, categorías, usuarios de prueba por rol y datos semilla del MVP.'

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Roles
        roles_nombres = [
            (Rol.ADMINISTRADOR, 'Gestión global de usuarios, roles y catálogos'),
            (Rol.COORDINADOR, 'Selección de candidatos, asignaciones y asistencia'),
            (Rol.SECRETARIA, 'Validación documental y apoyo administrativo'),
            (Rol.VOLUNTARIO, 'Participación en actividades comunitarias'),
            (Rol.SOLICITANTE, 'Ingreso de solicitudes de apoyo'),
        ]
        roles = {}
        for nombre, desc in roles_nombres:
            rol, _ = Rol.objects.get_or_create(nombre=nombre, defaults={'descripcion': desc})
            roles[nombre] = rol

        # 2. Habilidades
        habilidades_data = [
            ('Primeros Auxilios', True),
            ('Rescate y Evacuación', True),
            ('Manipulación de Alimentos', True),
            ('Construcción', False),
            ('Apoyo Logístico', False),
        ]
        habilidades = {}
        for nombre, req_val in habilidades_data:
            hab, _ = Habilidad.objects.get_or_create(
                nombre=nombre,
                defaults={'requiere_validacion': req_val},
            )
            habilidades[nombre] = hab

        # 3. Categorías (algunas requieren habilidad, otras son apoyo general sin habilidad obligatoria)
        categorias_data = [
            ('Emergencia Médica', habilidades['Primeros Auxilios']),
            ('Incendios y Rescate', habilidades['Rescate y Evacuación']),
            ('Distribución de Ayuda', habilidades['Apoyo Logístico']),
            ('Remoción de Escombros (General)', None),
        ]
        categorias = {}
        for nombre, hab in categorias_data:
            cat, _ = Categoria.objects.get_or_create(
                nombre=nombre,
                defaults={'habilidad_sugerida': hab},
            )
            categorias[nombre] = cat

        # 4. Usuarios base por rol (contraseña demo: Demo2026*)
        password_demo = 'Demo2026*'

        admin_u, created = Usuario.objects.get_or_create(
            username='admin.sistema',
            defaults={
                'email': 'admin@apoyocomunitario.cl',
                'first_name': 'Admin',
                'last_name': 'Sistema',
                'is_staff': True,
                'is_superuser': True,
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            admin_u.set_password(password_demo)
            admin_u.save()
        admin_u.roles.add(roles[Rol.ADMINISTRADOR])

        coord_u, created = Usuario.objects.get_or_create(
            username='coordinador.demo',
            defaults={
                'email': 'coordinador@apoyocomunitario.cl',
                'first_name': 'Carlos',
                'last_name': 'Mendoza',
                'rut': '15234567-8',
                'telefono': '+56981112233',
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            coord_u.set_password(password_demo)
            coord_u.save()
        coord_u.roles.add(roles[Rol.COORDINADOR])

        sec_u, created = Usuario.objects.get_or_create(
            username='secretaria.demo',
            defaults={
                'email': 'secretaria@apoyocomunitario.cl',
                'first_name': 'María',
                'last_name': 'Rojas',
                'rut': '16345678-9',
                'telefono': '+56982223344',
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            sec_u.set_password(password_demo)
            sec_u.save()
        sec_u.roles.add(roles[Rol.SECRETARIA])

        sol_u, created = Usuario.objects.get_or_create(
            username='solicitante.demo',
            defaults={
                'email': 'contacto@juntavecinos.cl',
                'first_name': 'Junta de Vecinos',
                'last_name': 'Quilicura',
                'rut': '65123456-7',
                'telefono': '+56983334455',
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            sol_u.set_password(password_demo)
            sol_u.save()
        sol_u.roles.add(roles[Rol.SOLICITANTE])

        solicitante_obj, _ = Solicitante.objects.get_or_create(
            usuario=sol_u,
            defaults={'tipo_solicitante': 'INSTITUCION'},
        )

        # 5. Voluntarios de prueba
        vol_1_u, created = Usuario.objects.get_or_create(
            username='voluntario.1',
            defaults={
                'email': 'juan.perez@ejemplo.cl',
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'rut': '19456789-2',
                'telefono': '+56991112233',
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            vol_1_u.set_password(password_demo)
            vol_1_u.save()
        vol_1_u.roles.add(roles[Rol.VOLUNTARIO])

        vol_1, _ = Voluntario.objects.get_or_create(
            usuario=vol_1_u,
            defaults={
                'fecha_nacimiento': date(1998, 5, 14),
                'region': 'Metropolitana',
                'comuna': 'Quilicura',
                'dias_disponibles': ['LUN', 'MIE', 'SAB', 'DOM'],
                'horario_preferencia': 'MANANA',
            },
        )
        vh1, _ = VoluntarioHabilidad.objects.get_or_create(
            voluntario=vol_1,
            habilidad=habilidades['Primeros Auxilios'],
            defaults={'estado_validacion': 'VALIDADA'},
        )
        Documento.objects.get_or_create(
            voluntario_habilidad=vh1,
            nombre_archivo='certificado_primeros_auxilios_demo.pdf',
            defaults={
                'tipo_documento': 'CERTIFICADO',
                'estado': 'VALIDADO',
                'fecha_vencimiento': date.today() + timedelta(days=365),
                'validado_por': sec_u,
                'fecha_validacion': timezone.now(),
            },
        )

        vol_2_u, created = Usuario.objects.get_or_create(
            username='voluntario.2',
            defaults={
                'email': 'ana.silva@ejemplo.cl',
                'first_name': 'Ana',
                'last_name': 'Silva',
                'rut': '20567890-K',
                'telefono': '+56992223344',
                'acepto_tratamiento_datos': True,
                'fecha_consentimiento': timezone.now(),
            },
        )
        if created:
            vol_2_u.set_password(password_demo)
            vol_2_u.save()
        vol_2_u.roles.add(roles[Rol.VOLUNTARIO])

        vol_2, _ = Voluntario.objects.get_or_create(
            usuario=vol_2_u,
            defaults={
                'fecha_nacimiento': date(2000, 9, 20),
                'region': 'Metropolitana',
                'comuna': 'Santiago Centro',
                'dias_disponibles': ['SAB', 'DOM'],
                'horario_preferencia': 'TARDE',
            },
        )
        VoluntarioHabilidad.objects.get_or_create(
            voluntario=vol_2,
            habilidad=habilidades['Apoyo Logístico'],
            defaults={'estado_validacion': 'VALIDADA'},
        )

        # 6. Solicitud de prueba + asignación vencida (para probar CP-09 si se requiere)
        fecha_proxima = date.today() + timedelta(days=5)
        sol_1, _ = Solicitud.objects.get_or_create(
            titulo='Operativo Primeros Auxilios Quilicura',
            solicitante=solicitante_obj,
            defaults={
                'categoria': categorias['Emergencia Médica'],
                'habilidad_requerida': habilidades['Primeros Auxilios'],
                'descripcion': 'Apoyo comunitario en jornada preventiva ante ola de calor.',
                'region': 'Metropolitana',
                'comuna': 'Quilicura',
                'fecha_actividad': fecha_proxima,
                'horario_requerido': 'MANANA',
                'cantidad_voluntarios': 3,
                'estado': 'EN_PROCESO',
            },
        )

        # Asignación pendiente dentro de plazo para voluntario.1
        asig_1, _ = Asignacion.objects.get_or_create(
            solicitud=sol_1,
            voluntario=vol_1,
            defaults={'estado': 'PENDIENTE'},
        )
        Confirmacion.objects.get_or_create(asignacion=asig_1)

        self.stdout.write(self.style.SUCCESS('Datos semilla cargados correctamente.'))