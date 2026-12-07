from django.urls import path
from . import views

urlpatterns = [
    path('seleccionar_candidatos/', views.seleccionar_candidatos, name='seleccionar_candidatos'),
    path('confirmar_participacion/', views.confirmar_participacion, name='confirmar_participacion'),
    path('asistencia/', views.asistencia, name='asistencia'),
]
