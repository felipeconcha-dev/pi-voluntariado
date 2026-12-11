from django.urls import path
from . import views

urlpatterns = [
    path('documentos/', views.documentos, name='documentos'),
    path('documentos/ver/<int:documento_id>/', views.ver_documento, name='ver_documento'),
]