from django.http import HttpResponse


def inicio(request):
    return HttpResponse(
        """
        <h1>Sistema de Gestión de Voluntariado</h1>
        <p>Inicio del sistema.</p>
        """
    )