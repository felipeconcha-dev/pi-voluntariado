from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404

from auditoria.services import registrar_evento
from documentos.models import Documento
from usuarios.models import Rol
from usuarios.permissions import (
    rol_requerido,
    obtener_voluntario_o_403,
    es_secretaria,
    es_admin,
)
from voluntariado.crypto_utils import guardar_archivo_cifrado, leer_archivo_descifrado
from .forms import DocumentoForm


@rol_requerido(Rol.VOLUNTARIO)
def documentos(request):
    """
    WF-02: Carga segura de documentación de respaldo cifrada en reposo.
    """
    voluntario = obtener_voluntario_o_403(request)
    qs_habilidades = voluntario.voluntario_habilidades.select_related('habilidad').all()

    if request.method == 'POST':
        form = DocumentoForm(request.POST, request.FILES)
        form.fields['habilidad'].queryset = qs_habilidades

        if form.is_valid():
            archivo_subido = form.cleaned_data['archivo']
            ruta_cifrada = guardar_archivo_cifrado(archivo_subido, 'documentos')

            doc = Documento.objects.create(
                voluntario_habilidad=form.cleaned_data['habilidad'],
                tipo_documento=form.cleaned_data['tipo_documento'],
                nombre_archivo=archivo_subido.name,
                ruta_archivo_cifrado=ruta_cifrada,
                content_type=getattr(archivo_subido, 'content_type', 'application/octet-stream'),
                tamano_bytes=archivo_subido.size,
                fecha_vencimiento=form.cleaned_data['fecha_vencimiento'],
                estado='PENDIENTE',
            )

            registrar_evento(
                accion='CARGA_DOCUMENTO',
                detalle=f"Documento '{doc.nombre_archivo}' ({doc.tamano_bytes} bytes) cargado para {doc.voluntario_habilidad.habilidad.nombre}.",
                request=request,
                entidad='Documento',
                entidad_id=doc.id,
            )

            messages.success(request, 'Documento cargado y cifrado correctamente. Quedó en estado Pendiente.')
            return redirect('documentos')
        else:
            messages.error(request, 'No se pudo cargar el documento. Verifica el archivo o los campos ingresados.')
    else:
        form = DocumentoForm()
        form.fields['habilidad'].queryset = qs_habilidades

    documentos_registrados = (
        Documento.objects.filter(voluntario_habilidad__voluntario=voluntario)
        .select_related('voluntario_habilidad__habilidad')
        .order_by('-fecha_carga', '-id')
    )

    return render(
        request,
        'voluntarios/documentos.html',
        {
            'form': form,
            'documentos_registrados': documentos_registrados,
        },
    )


@login_required
def ver_documento(request, documento_id):
    """
    Visor/descarga segura de documentos cifrados.
    Solo permite acceso al voluntario dueño del documento, a Secretaría o al Administrador (CP-08).
    """
    documento = get_object_or_404(
        Documento.objects.select_related('voluntario_habilidad__voluntario__usuario'),
        id=documento_id,
    )

    es_dueno = documento.voluntario_habilidad.voluntario.usuario_id == request.user.id
    if not (es_dueno or es_secretaria(request.user) or es_admin(request.user)):
        registrar_evento(
            accion='ACCESO_DENEGADO',
            detalle=f"Intento no autorizado de acceder al documento ID {documento.id} ({documento.nombre_archivo}).",
            request=request,
            entidad='Documento',
            entidad_id=documento.id,
        )
        raise PermissionDenied('No tienes permiso para ver este documento.')

    if not documento.ruta_archivo_cifrado:
        raise Http404('Este registro demo no posee archivo físico adjunto.')

    try:
        contenido = leer_archivo_descifrado(documento.ruta_archivo_cifrado)
    except FileNotFoundError:
        raise Http404('El archivo cifrado no se encuentra en almacenamiento.')

    registrar_evento(
        accion='VER_DOCUMENTO',
        detalle=f"Visualización de documento '{documento.nombre_archivo}' (ID {documento.id}).",
        request=request,
        entidad='Documento',
        entidad_id=documento.id,
    )

    response = HttpResponse(
        contenido,
        content_type=documento.content_type or 'application/octet-stream',
    )
    response['Content-Disposition'] = f'inline; filename="{documento.nombre_archivo}"'
    return response