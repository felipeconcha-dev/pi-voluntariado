from django.shortcuts import render

from django.shortcuts import (render, get_object_or_404, redirect)
from solicitudes.models import Solicitud

from voluntarios.models import (VoluntarioHabilidad, Voluntario)

from .models import Asignacion
from .models import (Asignacion, Confirmacion)

from django.utils import timezone

from .models import (Asignacion, Confirmacion, Asistencia)

from django.contrib.auth.decorators import login_required


def seleccionar_candidatos(
    request,
    solicitud_id
):
    """
    Permite al coordinador visualizar
    candidatos con habilidades validadas
    compatibles con la solicitud.
    """

    solicitud = get_object_or_404(
        Solicitud,
        id=solicitud_id
    )

    candidatos = (
        VoluntarioHabilidad.objects.filter(
            estado_validacion="VALIDADA"
        )
        .select_related(
            "voluntario",
            "habilidad"
        )
    )

    return render(
        request,
        "asignaciones/seleccionar_candidatos.html",
        {
            "solicitud": solicitud,
            "candidatos": candidatos
        }
    )

def asignar_voluntario(
    request,
    solicitud_id,
    voluntario_id
):
    """
    Crea una asignación pendiente
    para el voluntario seleccionado.
    """

    solicitud = get_object_or_404(
        Solicitud,
        id=solicitud_id
    )

    voluntario = get_object_or_404(
        Voluntario,
        id=voluntario_id
    )

    Asignacion.objects.get_or_create(
        solicitud=solicitud,
        voluntario=voluntario
    )

    return redirect(
        "seleccionar_candidatos",
        solicitud_id=solicitud.id
    )

@login_required
def confirmar_participacion(
    request,
    asignacion_id
):
    """
    Permite al voluntario responder
    una asignación recibida.
    """

    asignacion = get_object_or_404(
        Asignacion,
        id=asignacion_id,
        voluntario=request.user.voluntario
    )

    if request.method == "POST":

        accion = request.POST.get(
            "accion"
        )

        confirmacion, _ = (
            Confirmacion.objects.get_or_create(
                asignacion=asignacion
            )
        )

        confirmacion.fecha_respuesta = (
            timezone.now().date()
        )

        if accion == "confirmar":

            confirmacion.respuesta = (
                "CONFIRMADO"
            )

            asignacion.estado = (
                "CONFIRMADA"
            )

        else:

            confirmacion.respuesta = (
                "RECHAZADO"
            )

            asignacion.estado = (
                "RECHAZADA"
            )

        confirmacion.save()
        asignacion.save()

        return redirect(
            "confirmar_participacion",
            asignacion_id=asignacion.id
        )

    return render(
        request,
        "asignaciones/confirmar_participacion.html",
        {
            "asignacion": asignacion
        }
    )

def asistencia(
    request,
    solicitud_id
):
    """
    Registro de asistencia de voluntarios
    previamente confirmados.
    """

    solicitud = get_object_or_404(
        Solicitud,
        id=solicitud_id
    )

    asignaciones = (
        Asignacion.objects.filter(
            solicitud=solicitud,
            estado="CONFIRMADA"
        )
        .select_related(
            "voluntario"
        )
    )

    if request.method == "POST":

        for asignacion in asignaciones:

            presente = (
                request.POST.get(
                    f"asistencia_{asignacion.id}"
                )
                == "on"
            )

            asistencia, _ = (
                Asistencia.objects.get_or_create(
                    asignacion=asignacion
                )
            )

            asistencia.presente = presente
            asistencia.save()

        return redirect(
            "asistencia",
            solicitud_id=solicitud.id
        )

    return render(
        request,
        "asignaciones/asistencia.html",
        {
            "solicitud": solicitud,
            "asignaciones": asignaciones
        }
    )

@login_required
def mis_asignaciones(request):
    """
    Muestra las asignaciones del
    voluntario autenticado.
    """

    asignaciones = Asignacion.objects.filter(
        voluntario=request.user.voluntario
    )

    return render(
        request,
        "asignaciones/mis_asignaciones.html",
        {
            "asignaciones": asignaciones
        }
    )