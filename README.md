# PI Voluntariado · Fundación Apoyo Comunitario (PRO-12)

Plataforma web para la gestión de voluntarios ante emergencias, validación documental, solicitudes de apoyo, selección por ranking, confirmación de participación y control de asistencia.

## Tecnologías
- Python 3.12+ / Django 5.2.7
- **Base de datos relacional:** MySQL 8.0 (datos transaccionales, claves PK/FK e integridad referencial).
- **Base de datos NoSQL:** MongoDB Atlas (colección `auditoria` para trazabilidad de eventos y seguridad).
- **Seguridad:** Cifrado en reposo con Fernet (`cryptography`), RBAC en backend, TLS/HTTPS en producción y variables de entorno.
- **Frontend:** HTML5, Bootstrap 5.

## Puesta en marcha local
1. Clonar el repositorio y entrar a `voluntariado/`.
2. Crear entorno virtual e instalar dependencias:
   `pip install -r requirements.txt`
3. Copiar `.env.example` a `.env` y completar credenciales (`SECRET_KEY`, `FILE_ENCRYPTION_KEY`, `MYSQL_*`, `MONGO_URI`).
4. Aplicar migraciones y cargar datos semilla:
   `python manage.py migrate`
   `python manage.py seed`
5. Levantar servidor:
   `python manage.py runserver`

## Credenciales de prueba por rol (Datos Semilla)
| Rol | Usuario | Contraseña |
|---|---|---|
| Administrador | `admin.sistema` | `Demo2026*` |
| Coordinador | `coordinador.demo` | `Demo2026*` |
| Secretaria | `secretaria.demo` | `Demo2026*` |
| Solicitante | `solicitante.demo` | `Demo2026*` |
| Voluntario 1 | `voluntario.1` | `Demo2026*` |
| Voluntario 2 | `voluntario.2` | `Demo2026*` |

## Pruebas automatizadas
Ejecutar: `python manage.py test`

## Convención de commits
`feat(...)`, `fix(...)`, `chore(...)`, `docs(...)`, `test(...)`.