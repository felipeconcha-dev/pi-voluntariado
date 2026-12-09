from django.shortcuts import render

from usuarios.models import (
    Usuario,
    Rol
)

from voluntarios.models import (
    Voluntario,
    VoluntarioHabilidad
)

from .forms import RegistroVoluntarioForm


def registro(request):
    """
    Registro de voluntarios.

    Crea:
    - Usuario
    - Rol Voluntario
    - Voluntario
    - Habilidades declaradas
    """

    if request.method == "POST":

        form = RegistroVoluntarioForm(
            request.POST
        )

        if form.is_valid():

            nombre_completo = form.cleaned_data[
                "nombre_completo"
            ]

            partes = nombre_completo.split()

            first_name = partes[0]

            last_name = " ".join(
                partes[1:]
            )

            correo = form.cleaned_data[
                "correo"
            ]

            usuario = Usuario.objects.create_user(
                username=correo,
                email=correo,
                password="Temporal123*",
                first_name=first_name,
                last_name=last_name,
                rut=form.cleaned_data["rut"],
                telefono=form.cleaned_data["telefono"],
            )

            rol_voluntario = Rol.objects.get(
                nombre="Voluntario"
            )

            usuario.roles.add(
                rol_voluntario
            )

            voluntario = Voluntario.objects.create(
                usuario=usuario,
                fecha_nacimiento=form.cleaned_data[
                    "fecha_nacimiento"
                ],
                zona_geografica=form.cleaned_data[
                    "zona_geografica"
                ],
                disponibilidad=form.cleaned_data[
                    "disponibilidad"
                ],
            )

            for habilidad in form.cleaned_data[
                "habilidades"
            ]:

                VoluntarioHabilidad.objects.create(
                    voluntario=voluntario,
                    habilidad=habilidad,
                    estado_validacion="PENDIENTE"
                )

            return render(
                request,
                "voluntarios/registro_exitoso.html"
            )

    else:

        form = RegistroVoluntarioForm()

    return render(
        request,
        "voluntarios/registro.html",
        {
            "form": form
        }
    )