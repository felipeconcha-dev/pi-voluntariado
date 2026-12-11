from django.urls import path
from . import views

urlpatterns = [
    path('crear_solicitud/', views.crear_solicitud, name='crear_solicitud'),
    path('mis_solicitudes/', views.mis_solicitudes, name='mis_solicitudes'),
    path('lista/', views.lista_solicitudes, name='lista_solicitudes'),
    path('respaldo/<int:solicitud_id>/', views.ver_respaldo_solicitud, name='ver_respaldo_solicitud'),
]