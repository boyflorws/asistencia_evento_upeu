# Asistencia (Evento) – Django 5.2 (MySQL 3307)

- Proyecto: `asistencia`
- App: `asistencia_evento`
- DB: MySQL (XAMPP) puerto **3307**

## Setup rápido
```bash
python -m venv .venv
# Win: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Configura tus credenciales en `.env` (ya viene prellenado para root/3307).
Entra a `/admin` para crear un **Evento** y **cargar estudiantes** con Import/Export.
La toma de asistencia está en `/`.

## Notas
- Constraint única evita duplicar asistencia por evento.
- DNIs no registrados se guardan en `RecoveryDNI`.
- Zona horaria: America/Lima | Idioma: es
