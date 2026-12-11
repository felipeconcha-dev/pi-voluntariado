from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from .views import inicio

urlpatterns = [
    path('', inicio, name='inicio'),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('voluntarios/', include('voluntarios.urls')),
    path('voluntarios/', include('documentos.urls')),
    path('secretaria/', include('secretaria.urls')),
    path('solicitudes/', include('solicitudes.urls')),
    path('asignaciones/', include('asignaciones.urls')),
    path('auditoria/', include('auditoria.urls')),
]