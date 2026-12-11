from django.shortcuts import render

from documentos.models import Documento

from .forms import DocumentoForm

from django.contrib.auth.decorators import login_required


@login_required
def documentos(request):
    """
    Registro de documentación de respaldo.

    Permite asociar documentación a una
    habilidad declarada por un voluntario.
    """

    if request.method == "POST":

        form = DocumentoForm(
            request.POST
        )

        form.fields["habilidad"].queryset = (
            request.user.voluntario
            .voluntariohabilidad_set
            .all()
        )

        if form.is_valid():

            Documento.objects.create(
                voluntario_habilidad=form.cleaned_data[
                    "habilidad"
                ],
                nombre_archivo=form.cleaned_data[
                    "nombre_archivo"
                ],
                fecha_vencimiento=form.cleaned_data[
                    "fecha_vencimiento"
                ],
                estado="PENDIENTE"
            )

    form = DocumentoForm()

    form.fields["habilidad"].queryset = (
        request.user.voluntario
        .voluntariohabilidad_set
        .all()
    )

    documentos_registrados = Documento.objects.filter(
        voluntario_habilidad__voluntario=
        request.user.voluntario
    )

    return render(
        request,
        'voluntarios/documentos.html',
        {
            'form': form,
            'documentos_registrados':
                documentos_registrados,
        }
    )