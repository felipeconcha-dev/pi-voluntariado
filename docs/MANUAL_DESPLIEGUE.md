# Manual de Despliegue · PRO-12: Sistema de Gestión de Voluntariado ante Emergencias

**Proyecto Integrado** · Fundación Apoyo Comunitario  
**Estudiante:** Felipe Isaac De La Concha Rivera  
**Docente:** Edgar Antonio López Riquelme  
**Sección:** `TIHV43/V-IEI-N4-P3-C6-CICLO2/V`  
**Fecha:** 11 de diciembre de 2026

## Datos de entrega
- **Repositorio GitHub (Público):** https://github.com/felipeconcha-dev/pi-voluntariado
- **Rama:** `main`
- **Tag de entrega:** `v1.0-MVP_Gestion_de_Voluntarios`
- **URL en producción (Railway):** https://pi-voluntariado-production.up.railway.app

---

## 1. Prerrequisitos
- **Git** instalado.
- **Python 3.12+** (o Docker si se desea ejecutar en contenedor).
- **MySQL 8.0** (local o servicio MySQL en Railway).
- **MongoDB:** Cluster **MongoDB Atlas** (M0 o superior) con acceso de red configurado (`0.0.0.0/0` para la nube), o bien una instancia local / Docker de MongoDB.

---

## 2. Variables de entorno (`.env`)
El sistema lee toda su configuración sensible desde un archivo `.env` en la raíz del proyecto (junto a `manage.py`), basado en `.env.example`:

- `SECRET_KEY`: clave secreta de Django. Para generarla:
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"