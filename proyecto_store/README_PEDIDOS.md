# MICRO-STORE · Comprar y seguir un pedido

Este flujo usa tres peticiones HTTP. La API valida el inventario, registra la boleta y entrega un código de seguimiento. El ejercicio registra el pedido y su estado. No procesa pagos.

| Paso | Petición | Resultado |
| --- | --- | --- |
| 1. Elegir productos | `GET /api/v1/products/` | `200` con los IDs y el stock |
| 2. Enviar la compra | `POST /api/v1/orders/` | `201` con el código y la ruta de seguimiento |
| 3. Consultar el envío | `GET /api/v1/orders/{tracking_code}/` | `200` con el estado, los productos y el total |

## 1. Levanta MICRO-STORE

Desde la raíz del repositorio, en CMD:

```cmd
venv\Scripts\activate.bat
cd proyecto_store
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver 8008
```

Para probar desde otro backend o una terminal, la API local acepta estas peticiones **sin usuario, contraseña ni encabezado `Authorization`**. Guarda el código de seguimiento en privado, porque cualquiera que lo conozca puede consultar ese pedido.

## 2. Solicita el catálogo y elige los IDs

```python
import requests

response = requests.get("http://127.0.0.1:8008/api/v1/products/", timeout=5)
response.raise_for_status()

for product in response.json():
    print(product["id"], product["name"], product["price"], product["stock"])
```

Usa el `id` que devuelve la API como `product_id`. El SKU es el código comercial del catálogo. El pedido usa el ID numérico.

## 3. Envía la lista de productos

Reemplaza `1` y `2` con los IDs que viste en el catálogo y elige cantidades disponibles.

```python
import requests

order = {
    "items": [
        {"product_id": 1, "quantity": 1},
        {"product_id": 2, "quantity": 2},
    ]
}

response = requests.post(
    "http://127.0.0.1:8008/api/v1/orders/",
    json=order,
    timeout=5,
)
response.raise_for_status()
result = response.json()
print(result["tracking_code"])
print(result["tracking_url"])
print(result["status"])
```

Una compra exitosa responde `201 Created` y empieza en `preparing`. El servidor toma el precio de cada producto del catálogo y lo guarda en el detalle de la boleta. Si falla una línea, se deshace el pedido completo y se conserva el stock.

| Código | Qué revisar |
| --- | --- |
| `400` | La lista está vacía o algún ID o cantidad no es un entero válido. |
| `404` | Algún producto solicitado no existe. |
| `409` | Algún producto tiene menos stock que la cantidad solicitada. |

## 4. Consulta el reporte con el código

Ejecuta el siguiente bloque en otro momento. Ingresa el código que recibiste en el paso anterior.

```python
import requests

tracking_code = input("Tracking code: ").strip()
response = requests.get(
    f"http://127.0.0.1:8008/api/v1/orders/{tracking_code}/",
    timeout=5,
)
response.raise_for_status()

report = response.json()
print(report["status_label"], report["updated_at"])
print(report["items"])
print(report["currency"], report["total"])
```

| Estado API | Qué significa |
| --- | --- |
| `preparing` | Pedido recibido y en preparación. |
| `in_transit` | El pedido va en camino. |
| `delivered` | El pedido ya fue entregado. |

## 5. Actualiza el estado como encargado

Si aún no tienes una cuenta para Django Admin, ejecuta `python manage.py createsuperuser`. En [Django Admin](http://127.0.0.1:8008/admin/), abre **Orders**, busca el código y cambia **Status** a **In transit** o **Delivered**. Guarda y vuelve a ejecutar el GET con el mismo código para ver el cambio. La cuenta del encargado es para Django Admin. El comprador sigue consultando el reporte sin Bearer.
