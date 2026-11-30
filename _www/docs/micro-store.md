---
title: "Práctica: pedidos y seguimiento en MICRO-STORE"
sidebar_position: 6
---

**Meta.** Crea un pedido con productos del catálogo y demuestra que el mismo código de seguimiento muestra los cambios hechos por el encargado.

MICRO-STORE usa un solo proyecto Django. `api_v1` recibe las peticiones HTTP y trabaja con la base de datos. `core` muestra páginas HTML. Para consultar el seguimiento, la vista de `core` llama a la API del propio proyecto con `requests.get()`.

El comprador usa el catálogo, el alta de pedidos y el seguimiento sin Bearer token ni encabezado `Authorization`. El encargado inicia sesión en Django Admin para cambiar estados. El ejercicio registra pedidos y boletas, con pagos fuera del alcance del laboratorio.

## Paso 1. Levanta un entorno de prueba

Desde la raíz del repositorio, activa el entorno en CMD. Si aún no existe la carpeta `venv`, créala primero con `python -m venv venv`.

~~~cmd
venv\Scripts\activate.bat
cd proyecto_store
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py seed_orders
python manage.py runserver 8008
~~~

`seed_products` agrega 30 productos de electrónica. `seed_orders` crea un pedido por estado e imprime los códigos. Puedes usar uno de esos códigos para probar el seguimiento antes de crear tu propio pedido. Mantén la terminal del servidor abierta porque las páginas HTML llaman a la API por HTTP.

## Paso 2. Lee el catálogo y elige un producto

Abre otra ventana de CMD, activa el mismo entorno virtual y entra en `proyecto_store`. Copia el siguiente ejemplo en `cliente_pedido.py`, junto a `manage.py`. Luego añadirás los siguientes bloques al mismo archivo.

~~~python title="cliente_pedido.py · leer el catálogo"
import requests

response = requests.get("http://127.0.0.1:8008/api/v1/products/", timeout=5)
response.raise_for_status()
products = response.json()

for product in products:
    print(product["id"], product["name"], product["price"], product["stock"])
~~~

Ejecuta `python cliente_pedido.py`. Espera una lista de productos. Elige un `id` con stock mayor a cero. El `id` indica qué fila debe buscar Django al registrar la compra. El SKU que ves en el inventario es otra referencia.

## Paso 3. Envía la compra

Agrega este bloque debajo del anterior. El ejemplo pide un producto y compra una unidad. Obtén el ID del catálogo. La cantidad se envía como entero, igual que el ID.

~~~python title="cliente_pedido.py · crear el pedido"
product_id = int(input("Product ID: "))
order_data = {"items": [{"product_id": product_id, "quantity": 1}]}

response = requests.post(
    "http://127.0.0.1:8008/api/v1/orders/",
    json=order_data,
    timeout=5,
)
response.raise_for_status()
order = response.json()
tracking_code = order["tracking_code"]
print("Tracking code:", tracking_code)
print("Initial status:", order["status_label"])
~~~

El POST responde `201` y el estado inicial es `Preparing`. El cliente envía IDs y cantidades. El proveedor busca los precios en su catálogo, descuenta el stock y guarda la boleta junto con el pedido. Si una línea falla, la transacción deshace todos los cambios de esa compra.

**Comprueba antes de seguir.** ¿Por qué guardamos el precio unitario en la boleta? Porque una edición posterior del precio del catálogo no debe cambiar el total ya registrado.

## Paso 4. Sigue el pedido con el mismo código

Abre [Track order](http://127.0.0.1:8008/track/) y pega el código. La página muestra el estado, la última actualización, los productos y el total. `core/views.py` valida el formato del código y lo inserta en la URL de la API.

Para consultar el estado desde otra sesión de Python, guarda este ejemplo como `consultar_pedido.py`. Puedes repetirlo sin provocar otra compra.

~~~python title="consultar_pedido.py"
import requests

tracking_code = input("Tracking code: ").strip()
url = f"http://127.0.0.1:8008/api/v1/orders/{tracking_code}/"
response = requests.get(url, timeout=5)
response.raise_for_status()
report = response.json()
print(report["status_label"])
print(report["items"])
print(report["currency"], report["total"])
~~~

## Paso 5. Actualiza el estado desde Admin

En una segunda terminal, ejecuta `python manage.py createsuperuser` si todavía no tienes cuenta de administración. Entra en [Django Admin](http://127.0.0.1:8008/admin/) y abre **Orders**. Busca el código que devolvió el POST, selecciona **In transit** en **Status** y guarda. Repite el GET o vuelve a consultar el código en **Track order**. Espera `In transit`. Repite el procedimiento con **Delivered**.

| Archivo dentro de `proyecto_store/` | Qué buscar |
| --- | --- |
| `api_v1/urls.py` | Los `path()` de productos, alta de pedidos y seguimiento |
| `api_v1/orders.py` | Lectura del JSON y respuesta con el código |
| `core/orders.py` | Reserva de stock y creación de la boleta dentro de la transacción |
| `core/views.py` y `core/templates/core/tracking.html` | Llamada directa con `requests.get()` y visualización del reporte |
| `core/admin.py` | El campo de estado que edita el encargado |

## Práctica guiada

Agrega un segundo producto en `items` y predice el total a partir del catálogo. Verifica el resultado con el reporte y comprueba que el stock bajó según las cantidades enviadas. Para seguir practicando con el mismo pedido, usa el script de seguimiento. Cada ejecución del script de compra hace un POST nuevo.

## Reto de verificación

| Prueba | Resultado esperado |
| --- | --- |
| Envía una lista de compra vacía | `400` |
| Envía un ID que no existe | `404` |
| Envía una cantidad mayor al stock | `409` y el stock se conserva |
| Consulta un código UUID desconocido | `404` |
| Consulta después de guardar **Delivered** | `200` y estado `delivered` |

Entrega el JSON que enviaste, el código que recibió, el estado de cada petición y una explicación de por qué el GET de seguimiento puede repetirse sin crear otro pedido.
