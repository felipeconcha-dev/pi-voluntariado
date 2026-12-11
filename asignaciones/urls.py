from django.urls import path
from . import views

urlpatterns = [
    path('seleccionar_candidatos/<int:solicitud_id>/', views.seleccionar_candidatos, name='seleccionar_candidatos'),
    path('asignar/<int:solicitud_id>/<int:voluntario_id>/', views.asignar_voluntario, name='asignar_voluntario'),
    path('anular/<int:asignacion_id>/', views.anular_asignacion, name='anular_asignacion'),
    path('confirmar_participacion/<int:asignacion_id>/', views.confirmar_participacion, name='confirmar_participacion'),
    path('asistencia/<int:solicitud_id>/', views.asistencia, name='asistencia'),
    path('mis_asignaciones/', views.mis_asignaciones, name='mis_asignaciones'),
]