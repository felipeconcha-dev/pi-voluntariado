from django.urls import path
from . import views

urlpatterns = [
    path('validar_documentos/', views.validar_documentos, name='validar_documentos'),
]
