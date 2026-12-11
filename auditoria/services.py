import logging
from datetime import datetime, time, timezone as dt_timezone
from django.conf import settings
from django.utils import timezone
from pymongo import MongoClient, DESCENDING, ASCENDING
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)

_mongo_client = None
_indices_creados = False


def _obtener_coleccion():
    """
    Retorna la colección 'auditoria' en MongoDB usando una conexión reutilizable.
    Crea los índices la primera vez para optimizar búsquedas por usuario, acción y fecha.
    """
    global _mongo_client, _indices_creados

    if not settings.MONGO_URI:
        return None

    if _mongo_client is None:
        _mongo_client = MongoClient(
            settings.MONGO_URI,
            serverSelectionTimeoutMS=3000,
        )

    db = _mongo_client[settings.MONGO_DB_NAME]
    coleccion = db['auditoria']

    if not _indices_creados:
        coleccion.create_index([('fecha', DESCENDING)])
        coleccion.create_index([('usuario', ASCENDING), ('fecha', DESCENDING)])
        coleccion.create_index([('accion', ASCENDING), ('fecha', DESCENDING)])
        _indices_creados = True

    return coleccion


def _obtener_ip(request) -> str:
    if not request:
        return ''
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def registrar_evento(
    accion: str,
    detalle: str,
    request=None,
    usuario=None,
    entidad: str = '',
    entidad_id=None,
) -> bool:
    """
    Inserta un documento de auditoría en la colección NoSQL 'auditoria'.
    Retorna True si se guardó en MongoDB, False si no estuvo disponible.
    """
    user_obj = usuario or (request.user if request and request.user.is_authenticated else None)

    if user_obj and getattr(user_obj, 'is_authenticated', False):
        nombre_usuario = user_obj.username
        roles = ', '.join(user_obj.nombres_roles()) or ('Administrador' if user_obj.is_superuser else 'Sin rol')
    else:
        nombre_usuario = 'anonimo'
        roles = 'No autenticado'

    documento = {
        'usuario': nombre_usuario,
        'rol': roles,
        'accion': accion,
        'fecha': timezone.now(),
        'detalle': detalle,
        'entidad': entidad,
        'entidad_id': entidad_id,
        'ruta': request.path if request else '',
        'ip': _obtener_ip(request),
    }

    try:
        coleccion = _obtener_coleccion()
        if coleccion is None:
            logger.warning('MONGO_URI no configurada; evento no persistido en NoSQL: %s', documento)
            return False
        coleccion.insert_one(documento)
        return True
    except PyMongoError as exc:
        logger.error('Error al registrar evento en MongoDB: %s', exc)
        return False


def consultar_eventos(
    usuario: str = '',
    accion: str = '',
    fecha_desde=None,
    fecha_hasta=None,
    limite: int = 100,
) -> tuple[list[dict], str | None]:
    """
    Consulta la colección 'auditoria' aplicando filtros por usuario, acción y rango de fechas.
    Retorna (lista_eventos, mensaje_error).
    """
    try:
        coleccion = _obtener_coleccion()
        if coleccion is None:
            return [], 'MONGO_URI no está configurada en las variables de entorno.'

        filtro = {}
        if usuario:
            filtro['usuario'] = {'$regex': usuario.strip(), '$options': 'i'}
        if accion:
            filtro['accion'] = accion.strip()

        rango_fecha = {}
        if fecha_desde:
            dt_inicio = timezone.make_aware(datetime.combine(fecha_desde, time.min))
            rango_fecha['$gte'] = dt_inicio
        if fecha_hasta:
            dt_fin = timezone.make_aware(datetime.combine(fecha_hasta, time.max))
            rango_fecha['$lte'] = dt_fin
        if rango_fecha:
            filtro['fecha'] = rango_fecha

        cursor = coleccion.find(filtro).sort('fecha', DESCENDING).limit(limite)
        eventos = []
        for doc in cursor:
                doc['id'] = str(doc.pop('_id'))
                fecha = doc.get('fecha')
                if isinstance(fecha, datetime):
                    if timezone.is_naive(fecha):
                        fecha = timezone.make_aware(fecha, dt_timezone.utc)
                    doc['fecha'] = timezone.localtime(fecha)
                eventos.append(doc)
        return eventos, None
    except PyMongoError as exc:
        logger.error('Error al consultar MongoDB: %s', exc)
        return [], f'No se pudo conectar con MongoDB: {exc}'