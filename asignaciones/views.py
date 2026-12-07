from django.shortcuts import render

def seleccionar_candidatos(request):
    return render(request, 'asignaciones/seleccionar_candidatos.html')

def confirmar_participacion(request):
    return render(request, 'asignaciones/confirmar_participacion.html')

def asistencia(request):
    return render(request, 'asignaciones/asistencia.html')