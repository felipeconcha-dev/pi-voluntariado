from django.shortcuts import render

from django.contrib.auth.decorators import login_required

from usuarios.permissions import requiere_secretaria


@login_required
def validar_documentos(request):

    requiere_secretaria(request)

    return render(
        request,
        'secretaria/validar_documentos.html'
    )