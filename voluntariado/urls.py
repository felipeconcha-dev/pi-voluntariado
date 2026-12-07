from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('voluntarios/', include('voluntarios.urls')),
    path('voluntarios/', include('documentos.urls')),
    path('secretaria/', include('secretaria.urls')),
    path('solicitudes/', include('solicitudes.urls')),
    path('asignaciones/', include('asignaciones.urls')),
]