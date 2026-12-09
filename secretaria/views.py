from django.shortcuts import render

from django.contrib.auth.decorators import login_required

from usuarios.permissions import requiere_secretaria
from documentos.models import Documento
from django.shortcuts import (render, redirect, get_object_or_404)
from documentos.models import Documento


@login_required
def validar_documentos(request):

    requiere_secretaria(request)

    documentos = Documento.objects.all()

    return render(
        request,
        'secretaria/validar_documentos.html',
        {
            'documentos': documentos
        }
    )

@login_required
def aprobar_documento(request, documento_id):

    requiere_secretaria(request)

    documento = get_object_or_404(
        Documento,
        id=documento_id
    )

    documento.estado = "VALIDADO"
    documento.save()

    voluntario_habilidad = (
        documento.voluntario_habilidad
    )

    voluntario_habilidad.estado_validacion = (
        "VALIDADA"
    )

    voluntario_habilidad.save()

    return redirect(
        'validar_documentos'
    )


@login_required
def rechazar_documento(request, documento_id):

    requiere_secretaria(request)

    documento = get_object_or_404(
        Documento,
        id=documento_id
    )

    documento.estado = "RECHAZADO"
    documento.save()

    voluntario_habilidad = (
        documento.voluntario_habilidad
    )

    voluntario_habilidad.estado_validacion = (
        "RECHAZADA"
    )

    voluntario_habilidad.save()

    return redirect(
        'validar_documentos'
    )