from django.urls import path
from . import views

urlpatterns = [
    path('validar_documentos/', views.validar_documentos, name='validar_documentos'),
    path('aprobar_documento/<int:documento_id>/', views.aprobar_documento, name='aprobar_documento' ),
    path('rechazar_documento/<int:documento_id>/', views.rechazar_documento, name='rechazar_documento'),
]
