from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from auditoria.services import registrar_evento
from solicitudes.models import Solicitud
from usuarios.models import Rol
from usuarios.permissions import rol_requerido, obtener_voluntario_o_403
from voluntarios.models import Voluntario
from voluntariado.catalogos import WEEKDAY_A_CODIGO
from .models import Asignacion, Confirmacion, Asistencia


def _evaluar_candidato(voluntario: Voluntario, solicitud: Solicitud) -> dict:
    """
    Calcula compatibilidad objetiva (0 a 100 pts) según CAL-02:
    1. Habilidad requerida validada (50 pts; si la solicitud no requiere habilidad, no penaliza).
    2. Disponibilidad (30 pts: 20 por día coincidente + 10 por horario compatible).
    3. Ubicación (20 pts misma comuna; 10 pts misma región).
    """
    puntaje = 0
    habilidad_req = solicitud.habilidad_requerida

    # 1. Habilidad
    match_habilidad = False
    if habilidad_req is None:
        match_habilidad = True  # Mano de obra general: no exige habilidad específica
    else:
        vh = voluntario.voluntario_habilidades.filter(
            habilidad=habilidad_req,
            estado_validacion='VALIDADA',
        ).first()
        if vh:
            if not habilidad_req.requiere_validacion:
                match_habilidad = True
            else:
                # Si requiere validación documental, comprobar que exista al menos un documento VALIDADO y vigente
                hoy = timezone.localdate()
                tiene_doc_vigente = vh.documentos.filter(estado='VALIDADO').filter(
                    fecha_vencimiento__isnull=True
                ).exists() or vh.documentos.filter(
                    estado='VALIDADO', fecha_vencimiento__gte=hoy
                ).exists()
                match_habilidad = tiene_doc_vigente

        if match_habilidad:
            puntaje += 50

    # 2. Disponibilidad (día de la actividad + horario)
    codigo_dia = WEEKDAY_A_CODIGO[solicitud.fecha_actividad.weekday()]
    match_dia = codigo_dia in (voluntario.dias_disponibles or [])
    match_horario = (
        voluntario.horario_preferencia == solicitud.horario_requerido
        or voluntario.horario_preferencia == 'NINGUNO'
        or solicitud.horario_requerido == 'NINGUNO'
    )
    if match_dia:
        puntaje += 20
    if match_horario:
        puntaje += 10
    match_disponibilidad = match_dia and match_horario

    # 3. Ubicación
    match_comuna = voluntario.comuna == solicitud.comuna
    match_region = voluntario.region == solicitud.region
    if match_comuna:
        puntaje += 20
    elif match_region:
        puntaje += 10

    return {
        'voluntario': voluntario,
        'puntaje': puntaje,
        'match_habilidad': match_habilidad,
        'requiere_habilidad': habilidad_req is not None,
        'match_dia': match_dia,
        'match_horario': match_horario,
        'match_disponibilidad': match_disponibilidad,
        'match_comuna': match_comuna,
        'habilidades_validadas': [
            vh.habilidad.nombre
            for vh in voluntario.voluntario_habilidades.filter(estado_validacion='VALIDADA')
        ],
    }


@rol_requerido(Rol.COORDINADOR)
def seleccionar_candidatos(request, solicitud_id):
    """
    WF-05: Muestra dos listas ordenadas por ranking (Recomendados y Otros voluntarios),
    contador de seleccionados y modal de asignaciones actuales con anulación.
    """
    solicitud = get_object_or_404(Solicitud.objects.select_related('habilidad_requerida', 'categoria'), id=solicitud_id)

    asignaciones = (
        Asignacion.objects.filter(solicitud=solicitud)
        .select_related('voluntario__usuario', 'confirmacion')
        .order_by('-fecha_asignacion', '-id')
    )
    asignaciones_por_vol = {a.voluntario_id: a for a in asignaciones}
    total_seleccionados = asignaciones.exclude(estado='RECHAZADA').count()

    voluntarios = Voluntario.objects.select_related('usuario').prefetch_related(
        'voluntario_habilidades__habilidad',
        'voluntario_habilidades__documentos',
    ).all()

    recomendados = []
    otros = []

    for vol in voluntarios:
        eval_data = _evaluar_candidato(vol, solicitud)
        eval_data['asignacion'] = asignaciones_por_vol.get(vol.id)

        if solicitud.habilidad_requerida is not None:
            es_recomendado = eval_data['match_habilidad'] and eval_data['puntaje'] > 0
        else:
            es_recomendado = eval_data['puntaje'] > 0

        if es_recomendado:
            recomendados.append(eval_data)
        else:
            otros.append(eval_data)

    recomendados.sort(key=lambda x: x['puntaje'], reverse=True)
    otros.sort(key=lambda x: x['puntaje'], reverse=True)

    return render(
        request,
        'asignaciones/seleccionar_candidatos.html',
        {
            'solicitud': solicitud,
            'recomendados': recomendados,
            'otros': otros,
            'asignaciones': asignaciones,
            'total_seleccionados': total_seleccionados,
        },
    )


@rol_requerido(Rol.COORDINADOR)
@require_POST
@transaction.atomic
def asignar_voluntario(request, solicitud_id, voluntario_id):
    """
    Asigna al voluntario por POST y crea su registro de Confirmacion (iniciando el plazo de 3 días).
    """
    solicitud = get_object_or_404(Solicitud, id=solicitud_id)
    voluntario = get_object_or_404(Voluntario, id=voluntario_id)

    asignacion, creada = Asignacion.objects.get_or_create(
        solicitud=solicitud,
        voluntario=voluntario,
        defaults={'estado': 'PENDIENTE'},
    )
    Confirmacion.objects.get_or_create(asignacion=asignacion)

    if solicitud.estado == 'PENDIENTE':
        solicitud.estado = 'EN_PROCESO'
        solicitud.save(update_fields=['estado'])

    if creada:
        registrar_evento(
            accion='ASIGNAR_VOLUNTARIO',
            detalle=f"Voluntario {voluntario} asignado a solicitud '{solicitud.titulo}'.",
            request=request,
            entidad='Asignacion',
            entidad_id=asignacion.id,
        )
        messages.success(request, f"✅ {voluntario} fue seleccionado para la actividad.")
    else:
        messages.info(request, f"{voluntario} ya se encontraba asignado a esta solicitud.")

    return redirect('seleccionar_candidatos', solicitud_id=solicitud.id)


@rol_requerido(Rol.COORDINADOR)
@require_POST
@transaction.atomic
def anular_asignacion(request, asignacion_id):
    asignacion = get_object_or_404(Asignacion, id=asignacion_id)
    solicitud_id = asignacion.solicitud_id

    if hasattr(asignacion, 'asistencia'):
        messages.error(request, 'No se puede anular una asignación que ya tiene asistencia registrada.')
        return redirect('seleccionar_candidatos', solicitud_id=solicitud_id)

    voluntario_nombre = str(asignacion.voluntario)
    asignacion.delete()

    registrar_evento(
        accion='ANULAR_ASIGNACION',
        detalle=f"Asignación #{asignacion_id} de {voluntario_nombre} anulada por coordinador.",
        request=request,
        entidad='Asignacion',
        entidad_id=asignacion_id,
    )

    messages.warning(request, f"Asignación de {voluntario_nombre} anulada.")
    return redirect('seleccionar_candidatos', solicitud_id=solicitud_id)


@rol_requerido(Rol.VOLUNTARIO)
def confirmar_participacion(request, asignacion_id):
    """
    WF-06 / CP-06 / CP-09:
    - Solo el voluntario dueño de la asignación puede verla o responder (si cambia el ID -> 403 + Auditoría).
    - Valida estrictamente el plazo máximo de 3 días desde fecha_envio.
    - Permite anular respuesta dentro del plazo y lista confirmadas/rechazadas abajo.
    """
    voluntario = obtener_voluntario_o_403(request)
    asignacion = get_object_or_404(
        Asignacion.objects.select_related('solicitud', 'voluntario'),
        id=asignacion_id,
    )

    if asignacion.voluntario_id != voluntario.id:
        registrar_evento(
            accion='ACCESO_DENEGADO',
            detalle=f"Voluntario {voluntario} intentó acceder a la asignación ajena ID {asignacion_id}.",
            request=request,
            entidad='Asignacion',
            entidad_id=asignacion_id,
        )
        raise PermissionDenied('No puedes ver ni gestionar asignaciones de otro voluntario.')

    confirmacion, _ = Confirmacion.objects.get_or_create(asignacion=asignacion)
    en_plazo = confirmacion.esta_en_plazo()
    respondida_exito = False

    if request.method == 'POST':
        accion = request.POST.get('accion', '').strip()
        comentario = request.POST.get('comentario', '').strip()

        if accion not in ('confirmar', 'rechazar', 'anular'):
            messages.error(request, 'Acción no válida.')
            return redirect('confirmar_participacion', asignacion_id=asignacion.id)

        if not en_plazo:
            messages.error(request, 'El plazo máximo de 3 días para responder esta convocatoria ha expirado (RF-18).')
            return redirect('confirmar_participacion', asignacion_id=asignacion.id)

        if accion == 'anular':
            if hasattr(asignacion, 'asistencia'):
                messages.error(request, 'No puedes anular porque ya tienes asistencia registrada.')
            else:
                confirmacion.respuesta = None
                confirmacion.fecha_respuesta = None
                confirmacion.comentario = comentario
                confirmacion.save()
                asignacion.estado = 'PENDIENTE'
                asignacion.save(update_fields=['estado'])
                registrar_evento(
                    accion='ANULAR_CONFIRMACION',
                    detalle=f"Voluntario {voluntario} anuló su respuesta en asignación #{asignacion.id}.",
                    request=request,
                    entidad='Asignacion',
                    entidad_id=asignacion.id,
                )
                messages.warning(request, 'Tu respuesta anterior fue anulada; la convocatoria volvió a Pendiente.')
                return redirect('confirmar_participacion', asignacion_id=asignacion.id)
        else:
            confirmacion.fecha_respuesta = timezone.localdate()
            confirmacion.comentario = comentario
            if accion == 'confirmar':
                confirmacion.respuesta = 'CONFIRMADO'
                asignacion.estado = 'CONFIRMADA'
                accion_audit = 'CONFIRMAR_PARTICIPACION'
                messages.success(request, '✅ ¡Participación confirmada con éxito!')
            else:
                confirmacion.respuesta = 'RECHAZADO'
                asignacion.estado = 'RECHAZADA'
                accion_audit = 'RECHAZAR_PARTICIPACION'
                messages.info(request, 'Has rechazado esta convocatoria.')

            confirmacion.save()
            asignacion.save(update_fields=['estado'])
            respondida_exito = True

            registrar_evento(
                accion=accion_audit,
                detalle=f"Voluntario {voluntario} marcó {confirmacion.respuesta} en '{asignacion.solicitud.titulo}'.",
                request=request,
                entidad='Asignacion',
                entidad_id=asignacion.id,
            )

    otras_confirmadas = Asignacion.objects.filter(
        voluntario=voluntario, estado='CONFIRMADA'
    ).select_related('solicitud', 'confirmacion')
    otras_rechazadas = Asignacion.objects.filter(
        voluntario=voluntario, estado='RECHAZADA'
    ).select_related('solicitud', 'confirmacion')

    return render(
        request,
        'asignaciones/confirmar_participacion.html',
        {
            'asignacion': asignacion,
            'confirmacion': confirmacion,
            'en_plazo': en_plazo,
            'dias_restantes': max(0, 3 - confirmacion.dias_transcurridos()),
            'respondida_exito': respondida_exito,
            'otras_confirmadas': otras_confirmadas,
            'otras_rechazadas': otras_rechazadas,
        },
    )


@rol_requerido(Rol.VOLUNTARIO)
def mis_asignaciones(request):
    voluntario = obtener_voluntario_o_403(request)
    asignaciones = (
        Asignacion.objects.filter(voluntario=voluntario)
        .select_related('solicitud', 'confirmacion')
        .order_by('-fecha_asignacion', '-id')
    )
    return render(request, 'asignaciones/mis_asignaciones.html', {'asignaciones': asignaciones})


@rol_requerido(Rol.COORDINADOR)
def asistencia(request, solicitud_id):
    """
    WF-07 / CP-07: Registro de asistencia exclusivo para voluntarios confirmados.
    """
    solicitud = get_object_or_404(Solicitud, id=solicitud_id)
    asignaciones = (
        Asignacion.objects.filter(solicitud=solicitud, estado='CONFIRMADA')
        .select_related('voluntario__usuario')
    )

    if request.method == 'POST':
        if not asignaciones.exists():
            messages.warning(request, 'No hay voluntarios confirmados para registrar asistencia.')
            return redirect('asistencia', solicitud_id=solicitud.id)

        presentes_count = 0
        for asig in asignaciones:
            presente = request.POST.get(f'asistencia_{asig.id}') == 'on'
            if presente:
                presentes_count += 1
            asist, _ = Asistencia.objects.get_or_create(asignacion=asig)
            asist.presente = presente
            asist.registrado_por = request.user
            asist.save()

        registrar_evento(
            accion='REGISTRAR_ASISTENCIA',
            detalle=f"Asistencia registrada en '{solicitud.titulo}': {presentes_count}/{asignaciones.count()} presentes.",
            request=request,
            entidad='Solicitud',
            entidad_id=solicitud.id,
        )

        messages.success(request, f'Asistencia guardada ({presentes_count} presentes de {asignaciones.count()} confirmados).')
        return redirect('asistencia', solicitud_id=solicitud.id)

    return render(
        request,
        'asignaciones/asistencia.html',
        {'solicitud': solicitud, 'asignaciones': asignaciones},
    )