from datetime import date
from django.shortcuts import render
from usuarios.models import Rol
from usuarios.permissions import rol_requerido
from .services import consultar_eventos


ACCIONES_AUDITORIA = [
    'REGISTRO_VOLUNTARIO',
    'CARGA_DOCUMENTO',
    'VALIDAR_DOCUMENTO',
    'RECHAZAR_DOCUMENTO',
    'VER_DOCUMENTO',
    'CREAR_SOLICITUD',
    'ASIGNAR_VOLUNTARIO',
    'ANULAR_ASIGNACION',
    'CONFIRMAR_PARTICIPACION',
    'RECHAZAR_PARTICIPACION',
    'ANULAR_CONFIRMACION',
    'REGISTRAR_ASISTENCIA',
    'ACCESO_DENEGADO',
]


@rol_requerido(Rol.COORDINADOR, Rol.ADMINISTRADOR)
def panel_auditoria(request):
    """
    Panel de consulta de trazabilidad almacenada en MongoDB (colección 'auditoria').
    """
    usuario = request.GET.get('usuario', '').strip()
    accion = request.GET.get('accion', '').strip()
    fecha_desde_str = request.GET.get('fecha_desde', '').strip()
    fecha_hasta_str = request.GET.get('fecha_hasta', '').strip()

    fecha_desde = date.fromisoformat(fecha_desde_str) if fecha_desde_str else None
    fecha_hasta = date.fromisoformat(fecha_hasta_str) if fecha_hasta_str else None

    eventos, error_mongo = consultar_eventos(
        usuario=usuario,
        accion=accion,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
    )

    return render(
        request,
        'auditoria/panel_auditoria.html',
        {
            'eventos': eventos,
            'error_mongo': error_mongo,
            'acciones': ACCIONES_AUDITORIA,
            'filtros': {
                'usuario': usuario,
                'accion': accion,
                'fecha_desde': fecha_desde_str,
                'fecha_hasta': fecha_hasta_str,
            },
        },
    )