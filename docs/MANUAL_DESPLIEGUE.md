# Manual de Despliegue · Sistema de Voluntariado (PRO-12)

## 1. Prerrequisitos
- Python 3.12+ (o Docker)
- MySQL 8.0 (o servicio MySQL en Railway)
- Cluster MongoDB Atlas (M0 o superior) con acceso de red configurado (`0.0.0.0/0` para nube)
- Git

## 2. Variables de entorno (.env)
Basarse en `.env.example`:
- `SECRET_KEY`: clave secreta Django.
- `DEBUG`: `False` en producción, `True` en local.
- `ALLOWED_HOSTS`: dominio asignado (ej: `tu-app.up.railway.app`).
- `CSRF_TRUSTED_ORIGINS`: URL con HTTPS (ej: `https://tu-app.up.railway.app`).
- `FILE_ENCRYPTION_KEY`: clave Fernet de 32 bytes base64 (`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`).
- `MYSQL_DB`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT`.
- `MONGO_URI`, `MONGO_DB_NAME`.

## 3. Despliegue paso a paso desde cero (Local)
1. `git clone <URL_REPOSITORIO>`
2. `cd voluntariado`
3. `python -m venv .venv` y activar entorno virtual.
4. `pip install -r requirements.txt`
5. Crear base de datos en MySQL: `CREATE DATABASE voluntariado_db CHARACTER SET utf8mb4;`
6. Configurar `.env` a partir de `.env.example`.
7. `python manage.py migrate`
8. `python manage.py seed`
9. `python manage.py collectstatic --noinput`
10. `python manage.py runserver`

## 4. Despliegue en Railway (Producción)
1. Crear proyecto en Railway y agregar un servicio **MySQL**.
2. Conectar el repositorio GitHub (carpeta raíz `voluntariado`).
3. Cargar las variables de entorno en **Variables** de Railway enlazando `MYSQL_*` al servicio MySQL y agregando `MONGO_URI`, `SECRET_KEY`, `FILE_ENCRYPTION_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`.
4. Railway construirá usando `Dockerfile` / `Procfile`, ejecutará `migrate`, `seed`, `collectstatic` e iniciará `gunicorn`.

## 5. Verificación posterior
1. Abrir la URL pública HTTPS.
2. Iniciar sesión con `coordinador.demo` / `Demo2026*`.
3. Entrar a `/auditoria/` para confirmar lectura/escritura en MongoDB Atlas.
4. Ejecutar `python manage.py test` en local para validar la suite CP-01 a CP-09.

## 6. Qué hacer si falla
- **Error de conexión MySQL:** Verificar `MYSQL_HOST`, puerto `3306` y que la base exista.
- **Error 400 / CSRF en Railway:** Revisar que `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` incluyan el dominio `.up.railway.app` con `https://`.
- **Error de conexión MongoDB:** Confirmar IP `0.0.0.0/0` en Network Access de Atlas y contraseña codificada sin caracteres especiales sin escapar.
- **Error de archivos cifrados:** Confirmar que `FILE_ENCRYPTION_KEY` esté definida y sea la misma con la que se cifraron los documentos.