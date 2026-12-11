from functools import wraps
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

from auditoria.services import registrar_evento
from usuarios.models import Rol


def tiene_rol(usuario, nombre_rol: str) -> bool:
    if not usuario or not usuario.is_authenticated:
        return False
    return usuario.roles.filter(nombre=nombre_rol).exists()


def es_admin(usuario) -> bool:
    return bool(usuario and usuario.is_authenticated and (usuario.is_superuser or tiene_rol(usuario, Rol.ADMINISTRADOR)))


def es_coordinador(usuario) -> bool:
    return tiene_rol(usuario, Rol.COORDINADOR)


def es_secretaria(usuario) -> bool:
    return tiene_rol(usuario, Rol.SECRETARIA)


def es_voluntario(usuario) -> bool:
    return tiene_rol(usuario, Rol.VOLUNTARIO)


def es_solicitante(usuario) -> bool:
    return tiene_rol(usuario, Rol.SOLICITANTE)


def rol_requerido(*roles_permitidos):
    """
    Decorador RBAC para vistas Django.
    - Si no está autenticado: redirige a LOGIN_URL.
    - Si es Administrador/superuser o posee alguno de los roles permitidos: deja pasar.
    - Si no tiene permiso: registra ACCESO_DENEGADO en MongoDB y lanza PermissionDenied (HTTP 403).
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            if es_admin(request.user) or request.user.roles.filter(nombre__in=roles_permitidos).exists():
                return view_func(request, *args, **kwargs)

            registrar_evento(
                accion='ACCESO_DENEGADO',
                detalle=f"Intento de acceso sin permiso a {request.path}. Roles requeridos: {', '.join(roles_permitidos)}.",
                request=request,
                entidad='Seguridad',
            )
            raise PermissionDenied('No tienes permisos para acceder a esta sección.')

        return _wrapped_view
    return decorator


def solo_anonimo(view_func):
    """
    Impide que usuarios ya autenticados entren a pantallas públicas como /voluntarios/registro/.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'Ya tienes una sesión iniciada en la plataforma.')
            return redirect('inicio')
        return view_func(request, *args, **kwargs)

    return _wrapped_view


def obtener_voluntario_o_403(request):
    """
    Obtiene el perfil Voluntario del usuario autenticado o lanza 403 controlado
    (evita caídas 500 por RelatedObjectDoesNotExist si otro rol fuerza la URL).
    """
    voluntario = getattr(request.user, 'voluntario', None)
    if voluntario is None:
        registrar_evento(
            accion='ACCESO_DENEGADO',
            detalle=f"Usuario sin perfil de Voluntario intentó acceder a {request.path}.",
            request=request,
            entidad='Voluntario',
        )
        raise PermissionDenied('Tu cuenta no posee un perfil de voluntario asociado.')
    return voluntario


def obtener_solicitante_o_403(request):
    """
    Obtiene el perfil Solicitante del usuario autenticado o lanza 403 controlado.
    """
    solicitante = getattr(request.user, 'solicitante', None)
    if solicitante is None:
        registrar_evento(
            accion='ACCESO_DENEGADO',
            detalle=f"Usuario sin perfil de Solicitante intentó acceder a {request.path}.",
            request=request,
            entidad='Solicitante',
        )
        raise PermissionDenied('Tu cuenta no posee un perfil de solicitante asociado.')
    return solicitante