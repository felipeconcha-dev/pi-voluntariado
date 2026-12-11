from django.contrib import messages
from django.db import transaction
from django.shortcuts import render
from django.utils import timezone

from auditoria.services import registrar_evento
from usuarios.models import Usuario, Rol
from usuarios.permissions import solo_anonimo
from voluntarios.models import Voluntario, VoluntarioHabilidad
from .forms import RegistroVoluntarioForm


@solo_anonimo
def registro(request):
    """
    WF-01: Registro de voluntarios con usuario 'voluntario.<id>',
    disponibilidad estructurada, consentimiento informado y auditoría NoSQL.
    """
    if request.method == 'POST':
        form = RegistroVoluntarioForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                nombre_completo = ' '.join(form.cleaned_data['nombre_completo'].split())
                partes = nombre_completo.split(' ', 1)
                first_name = partes[0]
                last_name = partes[1] if len(partes) > 1 else ''

                correo = form.cleaned_data['correo']
                # Username temporal único antes de asignar voluntario.<id>
                usuario = Usuario.objects.create_user(
                    username=f"tmp_{correo}",
                    email=correo,
                    password=form.cleaned_data['password1'],
                    first_name=first_name,
                    last_name=last_name,
                    rut=form.cleaned_data['rut'],
                    telefono=form.cleaned_data['telefono'],
                    acepto_tratamiento_datos=True,
                    fecha_consentimiento=timezone.now(),
                )

                rol_voluntario, _ = Rol.objects.get_or_create(nombre=Rol.VOLUNTARIO)
                usuario.roles.add(rol_voluntario)

                voluntario = Voluntario.objects.create(
                    usuario=usuario,
                    fecha_nacimiento=form.cleaned_data['fecha_nacimiento'],
                    region=form.cleaned_data['region'],
                    comuna=form.cleaned_data['comuna'],
                    dias_disponibles=form.cleaned_data['dias_disponibles'],
                    horario_preferencia=form.cleaned_data['horario_preferencia'],
                )

                # Asignar username estándar voluntario.<id>
                usuario.username = f"voluntario.{voluntario.id}"
                usuario.save(update_fields=['username'])

                for habilidad in form.cleaned_data['habilidades']:
                    # Si la habilidad no requiere respaldo documental, queda validada de inmediato
                    estado_inicial = 'PENDIENTE' if habilidad.requiere_validacion else 'VALIDADA'
                    VoluntarioHabilidad.objects.create(
                        voluntario=voluntario,
                        habilidad=habilidad,
                        estado_validacion=estado_inicial,
                    )

            registrar_evento(
                accion='REGISTRO_VOLUNTARIO',
                detalle=f"Voluntario registrado: {usuario.username} ({voluntario.comuna}).",
                request=request,
                usuario=usuario,
                entidad='Voluntario',
                entidad_id=voluntario.id,
            )

            return render(
                request,
                'voluntarios/registro_exitoso.html',
                {'username_asignado': usuario.username, 'nombre': nombre_completo},
            )
        else:
            messages.error(request, 'Revisa los campos obligatorios marcados antes de continuar.')
    else:
        form = RegistroVoluntarioForm()

    return render(request, 'voluntarios/registro.html', {'form': form})