import os
from pathlib import Path
from uuid import uuid4
from cryptography.fernet import Fernet
from django.conf import settings


def _get_fernet() -> Fernet:
    key = settings.FILE_ENCRYPTION_KEY
    if not key:
        raise RuntimeError('FILE_ENCRYPTION_KEY no está configurada en .env')
    return Fernet(key.encode() if isinstance(key, str) else key)


def guardar_archivo_cifrado(archivo_subido, subcarpeta: str) -> str:
    """
    Lee los bytes del archivo subido, los cifra con Fernet (AES-128-CBC + HMAC)
    y los guarda en PRIVATE_STORAGE_ROOT/<subcarpeta>/<uuid>.enc.
    Retorna la ruta relativa guardada en BD.
    """
    carpeta_destino = Path(settings.PRIVATE_STORAGE_ROOT) / subcarpeta
    carpeta_destino.mkdir(parents=True, exist_ok=True)

    nombre_interno = f"{uuid4().hex}.enc"
    ruta_completa = carpeta_destino / nombre_interno

    contenido = archivo_subido.read()
    token_cifrado = _get_fernet().encrypt(contenido)

    with open(ruta_completa, 'wb') as f:
        f.write(token_cifrado)

    return f"{subcarpeta}/{nombre_interno}"


def leer_archivo_descifrado(ruta_relativa: str) -> bytes:
    """
    Lee el archivo cifrado desde PRIVATE_STORAGE_ROOT y retorna sus bytes originales.
    """
    ruta_completa = (Path(settings.PRIVATE_STORAGE_ROOT) / ruta_relativa).resolve()
    raiz = Path(settings.PRIVATE_STORAGE_ROOT).resolve()

    if not str(ruta_completa).startswith(str(raiz)) or not ruta_completa.is_file():
        raise FileNotFoundError('El archivo solicitado no existe o la ruta es inválida.')

    with open(ruta_completa, 'rb') as f:
        token_cifrado = f.read()

    return _get_fernet().decrypt(token_cifrado)


def eliminar_archivo_cifrado(ruta_relativa: str) -> None:
    if not ruta_relativa:
        return
    ruta_completa = (Path(settings.PRIVATE_STORAGE_ROOT) / ruta_relativa).resolve()
    raiz = Path(settings.PRIVATE_STORAGE_ROOT).resolve()
    if str(ruta_completa).startswith(str(raiz)) and ruta_completa.is_file():
        os.remove(ruta_completa)