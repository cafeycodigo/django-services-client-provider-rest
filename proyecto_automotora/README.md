# Proyecto Automotora

Dos interfaces administran el mismo inventario. React consume la API del proveedor mediante `fetch`. El cliente Django consume la API versionada mediante `requests` y renderiza sus propios templates.

| Componente | Responsabilidad |
| --- | --- |
| `automotora_proveedor/api` | Modelo Vehiculo y CRUD en `/api/vehiculos/` para React |
| `automotora_proveedor/api_v1` | CRUD en `/api/v1/vehiculos/` para el cliente Django |
| `automotora_cliente/core` | Listado, detalle, alta, edición y eliminación mediante templates |
| `front_automotora` | Inventario editable en React |

## Arranque

Cada backend tiene `manage.py` en su raíz y un paquete de configuración con el mismo nombre que el proyecto. Ese paquete contiene `settings.py`, `urls.py`, `asgi.py` y `wsgi.py`. En el proveedor, `api/migrations/` define el esquema del inventario. En el cliente, `core/templates/core/` contiene las páginas y `core/servicio.py` centraliza las peticiones HTTP.

Desde la raíz, crea el entorno con `python -m venv venv` si hace falta. Ejecuta desde la raíz en PowerShell:

```powershell
python -m pip install -r proyecto_automotora/automotora_proveedor/requirements.txt -r proyecto_automotora/automotora_cliente/requirements.txt
python proyecto_automotora/automotora_proveedor/manage.py migrate
python proyecto_automotora/automotora_proveedor/manage.py runserver 8006
```

En otra terminal, desde la raíz:

```powershell
python proyecto_automotora/automotora_cliente/manage.py runserver 8007
```

Abre [el cliente Django](http://localhost:8007/). Para iniciar React abre una tercera terminal desde la raíz:

```powershell
cd proyecto_automotora/front_automotora
npm install
npm run dev
```

Abre la dirección que indique Vite. Su proxy reenvía `/api/` a 8006. En un despliegue del frontend estático, esa ruta debe llegar al proveedor por medio del servidor de alojamiento.

## Django Admin del proveedor

Para gestionar el mismo inventario desde Django Admin, crea una cuenta en la base del proveedor:

```powershell
python proyecto_automotora/automotora_proveedor/manage.py createsuperuser
```

Después entra en [el admin del proveedor](http://localhost:8006/admin/) y abre **Vehículos**.

## Contrato de vehículos

Cada app tiene sus propios archivos `urls.py` y `views.py`. Ambas trabajan con el mismo modelo `Vehiculo` y usan `automotora_proveedor/validacion.py` para validar los campos y construir el diccionario de respuesta. Sigue `api/views.py` en este orden:

1. `@api_view` declara qué métodos HTTP acepta cada vista. DRF convierte el JSON recibido en `request.data`.
2. `aplicar_datos` lee los campos, convierte año y precio a enteros y valida contra el modelo con `full_clean()`.
3. La vista usa el ORM para buscar, guardar o eliminar.
4. `vehiculo_a_diccionario` construye explícitamente los datos de salida y `Response` los devuelve junto al estado HTTP.

Ambas APIs implementan el mismo contrato sobre la base SQLite del proveedor. El precio se expresa como pesos chilenos enteros.

| URL relativa al prefijo | Métodos |
| --- | --- |
| `vehiculos/` | GET para listar, POST para crear |
| `vehiculos/{id}/` | GET para consultar, PUT para actualizar, DELETE para eliminar |

Al editar, la rama `if request.method == "PUT"` valida los datos antes de llamar a `vehiculo.save()`. Esa llamada actualiza la fila existente. Si la validación falla, la vista devuelve 400 antes de guardar.

```json
{
  "patente": "LABA12",
  "marca": "Toyota",
  "modelo": "Yaris",
  "anio": 2022,
  "precio": 7500000,
  "disponible": true
}
```

```powershell
curl.exe -i --json '{"patente":"LABA12","marca":"Toyota","modelo":"Yaris","anio":2022,"precio":7500000,"disponible":true}' http://localhost:8006/api/v1/vehiculos/
curl.exe -i http://localhost:8006/api/vehiculos/
```

El primer comando responde 201 y entrega el ID. El segundo muestra el mismo vehículo. Un dato inválido o una patente duplicada produce 400. Un ID inexistente produce 404. Eliminar devuelve 204.

## Recorrido para el estudiante

1. Crea un vehículo desde React. En DevTools identifica el POST a `/api/vehiculos/`.
2. Abre el cliente Django y edítalo. Localiza en `core/views.py` cómo el POST del formulario, protegido con CSRF, provoca un PUT a través de `core/servicio.py`.
3. Recarga React y comprueba el cambio. Borra el vehículo desde el cliente Django y verifica que desapareció del inventario.
4. Detén el proveedor y recarga el cliente. Debe informar una falla de conexión con HTTP 502.

El cliente obtiene sus datos del proveedor en cada operación. Puedes configurar otra URL base con `AUTOMOTORA_PROVEEDOR_URL`, incluido el prefijo `/api/v1`. Las APIs de esta práctica están configuradas para uso local sin autenticación. Si amplías el laboratorio para protegerlas, aplica permisos a ambos contratos.
