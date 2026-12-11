---

### 2. Para tu archivo de usuario en `docs/` (ej. `docs/manual_usuario.md`)

```markdown
# Manual de Usuario · PRO-12: Sistema de Gestión de Voluntariado ante Emergencias

**Proyecto Integrado** · Fundación Apoyo Comunitario  
**Estudiante:** Felipe Isaac De La Concha Rivera  
**Docente:** Edgar Antonio López Riquelme  
**Sección:** `TIHV43/V-IEI-N4-P3-C6-CICLO2/V`  
**Fecha:** 11 de diciembre de 2026

> Las capturas de pantalla detalladas paso a paso se encuentran en el documento **Manual de Usuario (PDF)** entregado en la plataforma.

---

## 1. Rol Voluntario

### Registrarse (WF-01)
1. Desde la pantalla de inicio, selecciona **Quiero ser Voluntario** o haz clic en **Ser Voluntario** en la barra superior.
2. Ingresa tus datos de registro, selecciona tus habilidades y disponibilidad:
   - Respetar formato de RUT chileno (sin puntos y con guion, ej: `20146025-5`).
   - El sistema no acepta un correo electrónico ya registrado.
   - Algunas habilidades requerirán respaldo documental.
3. Crea tu contraseña, lee y acepta la política de tratamiento de datos para completar el registro.
4. Anota el nombre de usuario asignado automáticamente (formato `voluntario.<id>`) para iniciar sesión.

### Subir documento cifrado (WF-02)
1. Ve a **Iniciar Sesión** e ingresa con tu usuario asignado y contraseña.
2. Selecciona **Mis Documentos** en la barra de navegación superior.
3. En la sección **Adjuntar Documentación de Respaldo**, selecciona la habilidad, tipo de documento, fecha de vencimiento y sube el archivo:
   - No puedes subir un documento que ya se encuentre vencido.
   - El archivo debe ser PDF, JPG o PNG y no superar los **10 MB** (se almacena cifrado en el servidor).
4. Al presionar **Subir Documento**, aparecerá un mensaje de confirmación y el archivo quedará en estado **Pendiente**.
5. En **Mis Documentos Registrados** podrás consultar su estado y observaciones.

### Confirmar o rechazar convocatoria en plazo de 3 días (WF-06)
1. Inicia sesión y entra a **Mis Asignaciones** en la barra superior.
2. Haz clic en **Ver / Responder** en la actividad a la que fuiste convocado.
3. Revisa los detalles y presiona **Confirmar Participación** o **Rechazar Participación** dentro del plazo máximo de **3 días** desde la asignación.
4. El sistema mostrará un mensaje confirmando tu decisión, la cual también podrás anular si cambias de opinión dentro del plazo.

---

## 2. Rol Solicitante

### Crear solicitud con o sin habilidad y respaldo (WF-04)
1. Inicia sesión y entra a **Nueva Solicitud** en la barra superior.
2. Completa los datos de la actividad, selecciona la categoría, ubicación, horario, cupos y opcionalmente la habilidad principal requerida y un archivo de respaldo (PDF/JPG/PNG hasta 10 MB).
3. Presiona **Crear Solicitud** para registrarla.

### Consultar mis solicitudes
1. Selecciona **Mis Solicitudes** en la barra superior (o desde el mensaje de confirmación).
2. Visualiza el listado de tus solicitudes con su categoría, habilidad, fecha, cupos, estado y respaldo.

---

## 3. Rol Secretaria

### Filtrar documentos pendientes y ver documento descifrado
1. Inicia sesión y entra a **Validar Documentos** en la barra superior.
2. Usa los filtros superiores derechos (**Pendientes**, **Validados**, **Rechazados**, **Todos**).
3. Haz clic en **Ver Documento** para descifrar y visualizar el archivo subido por el voluntario.

### Aprobar o rechazar con observación obligatoria (WF-03)
1. Presiona **Aprobar** y confirma la acción para validar el documento del voluntario.
2. Presiona **Rechazar** para abrir el cuadro de motivo del rechazo, escribe la observación obligatoria y haz clic en **Confirmar Rechazo**.
3. Si necesitas volver a revisar el archivo posteriormente, utiliza los filtros superiores según su estado.

---

## 4. Rol Coordinador

### Seleccionar candidatos por ranking (WF-05)
1. Inicia sesión y entra a **Coordinar Solicitudes** en la barra superior.
2. Haz clic en **Seleccionar Candidatos** en la solicitud que deseas gestionar.
3. Revisa las dos listas ordenadas de mayor a menor puntaje según los criterios del negocio (**Habilidad: 50 pts**, **Disponibilidad: 30 pts**, **Ubicación: 20 pts**):
   - **Candidatos Recomendados** (cumplen habilidad requerida).
   - **Otros Voluntarios** (coincidencia parcial o sin puntaje).
4. Haz clic en **Seleccionar** en la columna **Acción** para asignar al voluntario.

### Ver y anular seleccionados
1. En la misma vista de selección, haz clic en **Ver seleccionados** en la esquina superior derecha.
2. En el recuadro emergente puedes revisar el estado de los asignados y presionar **Anular** si necesitas liberar el cupo.

### Registrar asistencia de confirmados (WF-07)
1. En **Coordinar Solicitudes**, haz clic en **Asistencia** en la actividad correspondiente.
2. Marca la casilla **Presente** para los voluntarios con estado **Confirmada** que asistieron.
3. Haz clic en **Guardar Asistencia** para registrar los presentes.

### Revisar bitácora de auditoría en MongoDB
1. Inicia sesión como Coordinador y entra a **Auditoría** en la barra superior.
2. Consulta el registro de trazabilidad almacenado en MongoDB y utiliza los filtros por **Usuario**, **Acción** o rango de fechas (**Desde** / **Hasta**).

---

## 5. Rol Administrador (`/admin/`)
1. Ingresar a la ruta `/admin/` con una cuenta de administrador.
2. Desde el menú principal se pueden consultar y editar usuarios, perfiles de voluntarios, documentos, solicitudes y asignaciones.
3. En los catálogos del sistema es posible agregar nuevas habilidades o categorías para que aparezcan disponibles en los formularios.

---

## 6. Errores comunes y cómo resolverlos
- **"RUT inválido" o error de formato al registrarse:** Ingresar el RUT chileno sin puntos y con guion (ejemplo: `20146025-5`) y verificar que el dígito verificador sea correcto.
- **"El correo electrónico ya está registrado":** Cada cuenta de voluntario debe usar un correo único. Si ya te registraste antes, inicia sesión con tu usuario asignado (`voluntario.<id>`).
- **El sistema rechaza el documento al intentar subirlo:** Revisar que el formato sea PDF, JPG o PNG, que el archivo no supere los 10 MB y que la fecha de vencimiento no sea anterior al día actual.
- **La Secretaría no puede rechazar un documento:** Al presionar **Rechazar**, es obligatorio escribir un motivo/observación antes de confirmar el rechazo.
- **El voluntario no puede confirmar su convocatoria:** Verificar el plazo de respuesta: la confirmación solo está permitida dentro de los primeros **3 días** desde que fue asignado por el coordinador.
- **Aparece la pantalla `403 · Acceso Denegado`:** Ocurre cuando intentas entrar a una sección exclusiva de otro rol (por ejemplo, un Voluntario entrando a Validar Documentos) o a una asignación de otro usuario. El intento queda registrado en la bitácora de auditoría.