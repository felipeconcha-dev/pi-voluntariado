from django.shortcuts import render

def validar_documentos(request):
    return render(request, 'secretaria/validar_documentos.html')