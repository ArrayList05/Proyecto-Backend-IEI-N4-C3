# Proyecto: Sistema de Gestión de Veterinaria
Proyecto de backend para la centralizacion y seguimiento de historial
de pacientes, dueños y atenciones medicas veterinarias.

## Requisitos e instalación
1. clonar el repositorio
2. crear y activar el ambiente virtual:
```bash
python -m venv ambiente1
.\ambiente1\Scripts\activate
```

3. instalar dependencias
```bash
pip install -r requirements.txt
```

4. copiar la plantilla de variables de entorno y completar los valores reales:
```bash
copy .env.example .env
```

5. aplicar las migraciones
```bash
python manage.py migrate
```

6. crear un usuario administrador
```bash
python manage.py createsuperuser
```

7. iniciar el servidor
```bash
python manage.py runserver
```

## Documentación de la API
Con el servidor en ejecución, consulta la documentación en:

- Swagger UI: `http://127.0.0.1:8000/swagger/`
- ReDoc: `http://127.0.0.1:8000/redoc/`
- Esquema JSON: `http://127.0.0.1:8000/api/schema.json/`
- Esquema YAML: `http://127.0.0.1:8000/api/schema.yaml/`

También están disponibles las interfaces bajo `/api/docs/` y `/api/redoc/`.
La documentación es pública; los endpoints mantienen sus propios permisos de acceso.