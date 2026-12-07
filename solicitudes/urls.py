from django.urls import path
from . import views

urlpatterns = [
    path('crear_solicitud/', views.crear_solicitud, name='crear_solicitud'),
]
