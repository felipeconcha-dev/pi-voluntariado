from django.shortcuts import render

def crear_solicitud(request):
    return render(request, 'solicitudes/crear_solicitud.html')