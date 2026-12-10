from django.shortcuts import render

from solicitudes.models import (
    Solicitud,
    Solicitante
)

from .forms import SolicitudForm


def crear_solicitud(request):
    """
    Permite registrar solicitudes de ayuda
    para posteriormente asignar voluntarios.
    """

    if request.method == "POST":

        form = SolicitudForm(
            request.POST
        )

        if form.is_valid():

            solicitante = Solicitante.objects.first()

            Solicitud.objects.create(
                solicitante=solicitante,
                categoria=form.cleaned_data[
                    "categoria"
                ],
                titulo=form.cleaned_data[
                    "titulo"
                ],
                descripcion=form.cleaned_data[
                    "descripcion"
                ],
                region=form.cleaned_data[
                    "region"
                ],
                comuna=form.cleaned_data[
                    "comuna"
                ],
                fecha_actividad=form.cleaned_data[
                    "fecha_actividad"
                ],
                cantidad_voluntarios=form.cleaned_data[
                    "cantidad_voluntarios"
                ],
            )

            return render(
                request,
                "solicitudes/solicitud_exitosa.html"
            )

    else:

        form = SolicitudForm()

    return render(
        request,
        "solicitudes/crear_solicitud.html",
        {
            "form": form
        }
    )