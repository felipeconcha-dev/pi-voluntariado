from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse, Http404
from django.shortcuts import render, get_object_or_404

from auditoria.services import registrar_evento
from solicitudes.models import Solicitud, Categoria
from usuarios.models import Rol
from usuarios.permissions import (
    rol_requerido,
    obtener_solicitante_o_403,
    es_coordinador,
    es_admin,
)
from voluntariado.crypto_utils import guardar_archivo_cifrado, leer_archivo_descifrado
from .forms import SolicitudForm


@rol_requerido(Rol.SOLICITANTE)
def crear_solicitud(request):
    """
    WF-04: Permite al solicitante autenticado registrar una solicitud de apoyo.
    """
    solicitante = obtener_solicitante_o_403(request)
    mapa_categorias = {
        c.id: (c.habilidad_sugerida_id or '')
        for c in Categoria.objects.all()
    }

    if request.method == 'POST':
        form = SolicitudForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = form.cleaned_data.get('archivo_respaldo')
            ruta_cifrada = guardar_archivo_cifrado(archivo, 'solicitudes') if archivo else ''

            solicitud = Solicitud.objects.create(
                solicitante=solicitante,
                categoria=form.cleaned_data['categoria'],
                habilidad_requerida=form.cleaned_data.get('habilidad_requerida'),
                titulo=form.cleaned_data['titulo'],
                descripcion=form.cleaned_data['descripcion'],
                region=form.cleaned_data['region'],
                comuna=form.cleaned_data['comuna'],
                fecha_actividad=form.cleaned_data['fecha_actividad'],
                horario_requerido=form.cleaned_data['horario_requerido'],
                cantidad_voluntarios=form.cleaned_data['cantidad_voluntarios'],
                nombre_archivo_respaldo=archivo.name if archivo else '',
                ruta_archivo_cifrado=ruta_cifrada,
                content_type_respaldo=getattr(archivo, 'content_type', '') if archivo else '',
            )

            registrar_evento(
                accion='CREAR_SOLICITUD',
                detalle=f"Solicitud '{solicitud.titulo}' creada en {solicitud.comuna} para {solicitud.cantidad_voluntarios} voluntarios.",
                request=request,
                entidad='Solicitud',
                entidad_id=solicitud.id,
            )

            return render(request, 'solicitudes/solicitud_exitosa.html', {'solicitud': solicitud})
        else:
            messages.error(request, 'Revisa los errores en el formulario antes de enviar la solicitud.')
    else:
        form = SolicitudForm()

    return render(
        request,
        'solicitudes/crear_solicitud.html',
        {'form': form, 'mapa_categorias': mapa_categorias},
    )


@rol_requerido(Rol.SOLICITANTE)
def mis_solicitudes(request):
    solicitante = obtener_solicitante_o_403(request)
    solicitudes = Solicitud.objects.filter(solicitante=solicitante).select_related(
        'categoria', 'habilidad_requerida'
    ).order_by('-fecha_solicitud', '-id')
    return render(request, 'solicitudes/mis_solicitudes.html', {'solicitudes': solicitudes})


@rol_requerido(Rol.COORDINADOR)
def lista_solicitudes(request):
    """
    Bandeja del Coordinador para navegar a Selección de Candidatos o Asistencia sin editar IDs en URL.
    """
    solicitudes = Solicitud.objects.select_related(
        'solicitante__usuario', 'categoria', 'habilidad_requerida'
    ).order_by('-fecha_solicitud', '-id')
    return render(request, 'solicitudes/lista_solicitudes.html', {'solicitudes': solicitudes})


@login_required
def ver_respaldo_solicitud(request, solicitud_id):
    solicitud = get_object_or_404(Solicitud.objects.select_related('solicitante__usuario'), id=solicitud_id)
    es_dueno = solicitud.solicitante.usuario_id == request.user.id

    if not (es_dueno or es_coordinador(request.user) or es_admin(request.user)):
        registrar_evento(
            accion='ACCESO_DENEGADO',
            detalle=f"Intento no autorizado de ver respaldo de solicitud ID {solicitud.id}.",
            request=request,
            entidad='Solicitud',
            entidad_id=solicitud.id,
        )
        raise PermissionDenied('No tienes permisos para acceder a este respaldo.')

    if not solicitud.ruta_archivo_cifrado:
        raise Http404('Esta solicitud no tiene archivo adjunto.')

    contenido = leer_archivo_descifrado(solicitud.ruta_archivo_cifrado)
    response = HttpResponse(contenido, content_type=solicitud.content_type_respaldo or 'application/octet-stream')
    response['Content-Disposition'] = f'inline; filename="{solicitud.nombre_archivo_respaldo}"'
    return response