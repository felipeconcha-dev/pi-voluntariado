import tempfile
import time
from datetime import date, timedelta
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from usuarios.models import Rol, Usuario
from voluntarios.models import Habilidad, Voluntario, VoluntarioHabilidad
from documentos.models import Documento
from solicitudes.models import Categoria, Solicitante, Solicitud
from asignaciones.models import Asignacion, Confirmacion, Asistencia


@override_settings(
    PRIVATE_STORAGE_ROOT=tempfile.mkdtemp(),
    FILE_ENCRYPTION_KEY=b'ZmDfcTF7_60GrrY167zsiPd67pEvs0aGOv2oasOM1Pg=',
)
class FlujoMVPTestCase(TestCase):
    def setUp(self):
        self.rol_vol = Rol.objects.create(nombre=Rol.VOLUNTARIO)
        self.rol_sec = Rol.objects.create(nombre=Rol.SECRETARIA)
        self.rol_coord = Rol.objects.create(nombre=Rol.COORDINADOR)
        self.rol_sol = Rol.objects.create(nombre=Rol.SOLICITANTE)

        self.hab_pa = Habilidad.objects.create(nombre='Primeros Auxilios', requiere_validacion=True)
        self.cat_med = Categoria.objects.create(nombre='Emergencia Médica', habilidad_sugerida=self.hab_pa)

        self.pwd = 'ClaveSegura2026*'

        # Secretaría
        self.u_sec = Usuario.objects.create_user(username='sec.test', password=self.pwd)
        self.u_sec.roles.add(self.rol_sec)

        # Coordinador
        self.u_coord = Usuario.objects.create_user(username='coord.test', password=self.pwd)
        self.u_coord.roles.add(self.rol_coord)

        # Solicitante
        self.u_sol = Usuario.objects.create_user(username='sol.test', password=self.pwd)
        self.u_sol.roles.add(self.rol_sol)
        self.solicitante = Solicitante.objects.create(usuario=self.u_sol, tipo_solicitante='INSTITUCION')

        # Voluntario 1 y Voluntario 2
        self.u_vol1 = Usuario.objects.create_user(username='vol.1', password=self.pwd, rut='19456789-2')
        self.u_vol1.roles.add(self.rol_vol)
        self.vol1 = Voluntario.objects.create(
            usuario=self.u_vol1,
            fecha_nacimiento=date(1998, 5, 14),
            region='Metropolitana',
            comuna='Quilicura',
            dias_disponibles=['LUN', 'MAR', 'MIE', 'JUE', 'VIE', 'SAB', 'DOM'],
            horario_preferencia='MANANA',
        )
        self.vh1 = VoluntarioHabilidad.objects.create(
            voluntario=self.vol1, habilidad=self.hab_pa, estado_validacion='PENDIENTE'
        )

        self.u_vol2 = Usuario.objects.create_user(username='vol.2', password=self.pwd, rut='20567890-K')
        self.u_vol2.roles.add(self.rol_vol)
        self.vol2 = Voluntario.objects.create(
            usuario=self.u_vol2,
            fecha_nacimiento=date(2000, 1, 10),
            region='Metropolitana',
            comuna='Maipú',
            dias_disponibles=['DOM'],
            horario_preferencia='NOCHE',
        )

    @patch('auditoria.services.registrar_evento', return_value=True)
    def test_cp01_registro_voluntario_rut_invalido_y_valido(self, _mock_audit):
        # Caso negativo: RUT con puntos o dígito verificador incorrecto
        resp_bad = self.client.post(reverse('registro'), {
            'nombre_completo': 'Pedro Soto',
            'rut': '12.345.678-9',
            'fecha_nacimiento': '1999-03-10',
            'correo': 'pedro@ejemplo.cl',
            'telefono': '+56912345678',
            'region': 'Metropolitana',
            'comuna': 'Quilicura',
            'dias_disponibles': ['SAB'],
            'horario_preferencia': 'MANANA',
            'password1': self.pwd,
            'password2': self.pwd,
            'acepta_condiciones': True,
        })
        self.assertEqual(resp_bad.status_code, 200)
        self.assertFalse(Usuario.objects.filter(email='pedro@ejemplo.cl').exists())

        # Caso válido (RUT 11111111-1 es válido módulo 11)
        resp_ok = self.client.post(reverse('registro'), {
            'nombre_completo': 'Pedro Soto',
            'rut': '11111111-1',
            'fecha_nacimiento': '1999-03-10',
            'correo': 'pedro@ejemplo.cl',
            'telefono': '+56912345678',
            'region': 'Metropolitana',
            'comuna': 'Quilicura',
            'dias_disponibles': ['SAB'],
            'horario_preferencia': 'MANANA',
            'password1': self.pwd,
            'password2': self.pwd,
            'acepta_condiciones': True,
        })
        self.assertEqual(resp_ok.status_code, 200)
        self.assertTrue(Usuario.objects.filter(email='pedro@ejemplo.cl', acepto_tratamiento_datos=True).exists())

    @patch('auditoria.services.registrar_evento', return_value=True)
    def test_cp02_rnf06_carga_documento_y_limite_10mb(self, _mock_audit):
        self.client.login(username='vol.1', password=self.pwd)

        # RNF-06: archivo > 10 MB debe ser rechazado
        archivo_grande = SimpleUploadedFile('grande.pdf', b'x' * (10 * 1024 * 1024 + 1), content_type='application/pdf')
        resp_big = self.client.post(reverse('documentos'), {
            'habilidad': self.vh1.id,
            'tipo_documento': 'CERTIFICADO',
            'archivo': archivo_grande,
        })
        self.assertEqual(resp_big.status_code, 200)
        self.assertEqual(Documento.objects.count(), 0)

        # Carga válida cifrada
        archivo_ok = SimpleUploadedFile('cert.pdf', b'%PDF-1.4 contenido real', content_type='application/pdf')
        resp_ok = self.client.post(reverse('documentos'), {
            'habilidad': self.vh1.id,
            'tipo_documento': 'CERTIFICADO',
            'fecha_vencimiento': (date.today() + timedelta(days=90)).isoformat(),
            'archivo': archivo_ok,
        })
        self.assertEqual(resp_ok.status_code, 302)
        doc = Documento.objects.first()
        self.assertEqual(doc.estado, 'PENDIENTE')
        self.assertTrue(doc.ruta_archivo_cifrado.endswith('.enc'))

    @patch('auditoria.services.registrar_evento', return_value=True)
    def test_cp03_y_cp08_validacion_y_acceso_denegado(self, _mock_audit):
        doc = Documento.objects.create(
            voluntario_habilidad=self.vh1,
            nombre_archivo='cert.pdf',
            estado='PENDIENTE',
        )

        # CP-08: vol.2 intenta ver documento de vol.1 -> 403
        self.client.login(username='vol.2', password=self.pwd)
        resp_forb = self.client.get(reverse('ver_documento', args=[doc.id]))
        self.assertEqual(resp_forb.status_code, 403)

        # vol.1 intenta aprobar su propio documento -> 403
        resp_aprobar_vol = self.client.post(reverse('aprobar_documento', args=[doc.id]))
        self.assertEqual(resp_aprobar_vol.status_code, 403)

        # CP-03: Secretaría aprueba documento
        self.client.login(username='sec.test', password=self.pwd)
        resp_sec = self.client.post(reverse('aprobar_documento', args=[doc.id]))
        self.assertEqual(resp_sec.status_code, 302)
        doc.refresh_from_db()
        self.vh1.refresh_from_db()
        self.assertEqual(doc.estado, 'VALIDADO')
        self.assertEqual(self.vh1.estado_validacion, 'VALIDADA')

    @patch('auditoria.services.registrar_evento', return_value=True)
    def test_cp04_cp05_cp06_cp07_cp09_flujo_completo_y_rnf03(self, _mock_audit):
        # Validar habilidad de vol1
        self.vh1.estado_validacion = 'VALIDADA'
        self.vh1.save()
        Documento.objects.create(
            voluntario_habilidad=self.vh1,
            nombre_archivo='cert_ok.pdf',
            estado='VALIDADO',
            fecha_vencimiento=date.today() + timedelta(days=30),
        )

        # CP-04: Solicitante crea solicitud
        self.client.login(username='sol.test', password=self.pwd)
        fecha_act = date.today() + timedelta(days=2)
        resp_sol = self.client.post(reverse('crear_solicitud'), {
            'titulo': 'Operativo Test',
            'categoria': self.cat_med.id,
            'habilidad_requerida': self.hab_pa.id,
            'region': 'Metropolitana',
            'comuna': 'Quilicura',
            'fecha_actividad': fecha_act.isoformat(),
            'horario_requerido': 'MANANA',
            'cantidad_voluntarios': 2,
            'descripcion': 'Apoyo comunitario',
        })
        self.assertEqual(resp_sol.status_code, 200)
        solicitud = Solicitud.objects.get(titulo='Operativo Test')

        # CP-05 + RNF-03: Coordinador consulta candidatos en <= 3 segundos
        self.client.login(username='coord.test', password=self.pwd)
        t0 = time.monotonic()
        resp_cand = self.client.get(reverse('seleccionar_candidatos', args=[solicitud.id]))
        duracion = time.monotonic() - t0
        self.assertEqual(resp_cand.status_code, 200)
        self.assertLessEqual(duracion, 3.0)
        self.assertEqual(len(resp_cand.context['recomendados']), 1)
        self.assertEqual(resp_cand.context['recomendados'][0]['voluntario'], self.vol1)

        # Asignar vol1
        self.client.post(reverse('asignar_voluntario', args=[solicitud.id, self.vol1.id]))
        asig1 = Asignacion.objects.get(solicitud=solicitud, voluntario=self.vol1)

        # CP-08: vol2 intenta acceder a confirmación de vol1 -> 403
        self.client.login(username='vol.2', password=self.pwd)
        self.assertEqual(self.client.get(reverse('confirmar_participacion', args=[asig1.id])).status_code, 403)

        # CP-06: vol1 confirma dentro de plazo (<= 3 días)
        self.client.login(username='vol.1', password=self.pwd)
        self.client.post(reverse('confirmar_participacion', args=[asig1.id]), {'accion': 'confirmar'})
        asig1.refresh_from_db()
        self.assertEqual(asig1.estado, 'CONFIRMADA')

        # CP-07: Coordinador registra asistencia de vol1
        self.client.login(username='coord.test', password=self.pwd)
        self.client.post(reverse('asistencia', args=[solicitud.id]), {f'asistencia_{asig1.id}': 'on'})
        self.assertTrue(Asistencia.objects.get(asignacion=asig1).presente)

        # CP-09: Asignación a vol2 con fecha_envio > 3 días debe rechazarse
        asig2 = Asignacion.objects.create(solicitud=solicitud, voluntario=self.vol2, estado='PENDIENTE')
        conf2 = Confirmacion.objects.create(asignacion=asig2)
        Confirmacion.objects.filter(id=conf2.id).update(fecha_envio=timezone.localdate() - timedelta(days=4))

        self.client.login(username='vol.2', password=self.pwd)
        self.client.post(reverse('confirmar_participacion', args=[asig2.id]), {'accion': 'confirmar'})
        asig2.refresh_from_db()
        self.assertEqual(asig2.estado, 'PENDIENTE')