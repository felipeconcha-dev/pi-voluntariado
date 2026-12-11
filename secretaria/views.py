from django.contrib import messages
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from auditoria.services import registrar_evento
from documentos.models import Documento
from usuarios.models import Rol
from usuarios.permissions import rol_requerido


@rol_requerido(Rol.SECRETARIA)
def validar_documentos(request):
    """
    WF-03: Panel de Secretaría para revisar, ver, aprobar o rechazar documentación de voluntarios.
    """
    estado_filtro = request.GET.get('estado', 'PENDIENTE')
    qs = Documento.objects.select_related(
        'voluntario_habilidad__voluntario__usuario',
        'voluntario_habilidad__habilidad',
    ).order_by('-fecha_carga', '-id')

    if estado_filtro in ('PENDIENTE', 'VALIDADO', 'RECHAZADO'):
        qs = qs.filter(estado=estado_filtro)

    return render(
        request,
        'secretaria/validar_documentos.html',
        {
            'documentos': qs,
            'estado_filtro': estado_filtro,
        },
    )


@rol_requerido(Rol.SECRETARIA)
@require_POST
@transaction.atomic
def aprobar_documento(request, documento_id):
    documento = get_object_or_404(Documento, id=documento_id)

    if not documento.esta_vigente():
        messages.error(request, 'No se puede aprobar un documento que se encuentra vencido.')
        return redirect('validar_documentos')

    documento.estado = 'VALIDADO'
    documento.observacion = request.POST.get('observacion', '').strip()
    documento.validado_por = request.user
    documento.fecha_validacion = timezone.now()
    documento.save()

    vh = documento.voluntario_habilidad
    vh.estado_validacion = 'VALIDADA'
    vh.save(update_fields=['estado_validacion'])

    registrar_evento(
        accion='VALIDAR_DOCUMENTO',
        detalle=f"Documento '{documento.nombre_archivo}' de {vh.voluntario} aprobado para {vh.habilidad.nombre}.",
        request=request,
        entidad='Documento',
        entidad_id=documento.id,
    )

    messages.success(request, f"✅ Documento '{documento.nombre_archivo}' validado correctamente.")
    return redirect('validar_documentos')


@rol_requerido(Rol.SECRETARIA)
@require_POST
@transaction.atomic
def rechazar_documento(request, documento_id):
    documento = get_object_or_404(Documento, id=documento_id)
    motivo = request.POST.get('observacion', '').strip()

    if not motivo:
        messages.error(request, 'Debes indicar un motivo de rechazo para notificar al voluntario.')
        return redirect('validar_documentos')

    documento.estado = 'RECHAZADO'
    documento.observacion = motivo
    documento.validado_por = request.user
    documento.fecha_validacion = timezone.now()
    documento.save()

    vh = documento.voluntario_habilidad
    vh.estado_validacion = 'RECHAZADA'
    vh.save(update_fields=['estado_validacion'])

    registrar_evento(
        accion='RECHAZAR_DOCUMENTO',
        detalle=f"Documento '{documento.nombre_archivo}' de {vh.voluntario} rechazado. Motivo: {motivo}",
        request=request,
        entidad='Documento',
        entidad_id=documento.id,
    )

    messages.warning(request, f"Documento '{documento.nombre_archivo}' rechazado.")
    return redirect('validar_documentos')