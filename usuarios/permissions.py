def tiene_rol(usuario, nombre_rol):
    return usuario.roles.filter(
        nombre=nombre_rol
    ).exists()


def es_admin(usuario):
    return tiene_rol(usuario, "Administrador")


def es_coordinador(usuario):
    return tiene_rol(usuario, "Coordinador")

def es_secretaria(usuario):
    return tiene_rol(usuario, "Secretaria")


def es_voluntario(usuario):
    return tiene_rol(usuario, "Voluntario")


def es_solicitante(usuario):
    return tiene_rol(usuario, "Solicitante")



from django.core.exceptions import PermissionDenied


def requiere_secretaria(request):
    if not es_secretaria(request.user):
        raise PermissionDenied

