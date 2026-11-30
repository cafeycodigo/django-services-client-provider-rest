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
python manage.py seed_orders
python manage.py runserver 8008
```

Para probar desde otro backend o una terminal, la API local acepta estas peticiones **sin usuario, contraseña ni encabezado `Authorization`**. Guarda el código de seguimiento en privado, porque cualquiera que lo conozca puede consultar ese pedido.

Para ejecutar los ejemplos Python, abre otra ventana de CMD en la raíz, activa `venv\Scripts\activate.bat` y entra en `proyecto_store`. Guarda cada ejemplo en un archivo `.py` y ejecútalo con `python nombre_del_archivo.py`. Deja Django ejecutándose en la primera ventana.

## 2. Compra desde la web

1. Abre [Inventory](http://127.0.0.1:8008/) y pulsa **Add to cart** en un producto.
2. En **Cart**, ajusta las unidades con **Update**, retira productos con **Remove** y revisa el total.
3. Pulsa **Submit order request**. `core/cart.py` envía los IDs y las cantidades a la API con `requests.post()`. Si la API confirma el pedido, la web vacía el carrito y abre el detalle con el código de seguimiento.
4. Abre **Order requests** para consultar los pedidos enviados desde tu sesión. Si inicias sesión como personal en Django Admin, esta pantalla muestra todos los pedidos. **Track order** permite consultar un pedido con su código desde otro navegador.

Si se pierde la respuesta al enviar el carrito, pulsa **Retry order request**. La web repite el POST con el mismo encabezado `Idempotency-Key`. Si el primer intento guardó el pedido, la API devuelve el mismo código de seguimiento con `200` y conserva el stock restante.

## 3. Solicita el catálogo y elige los IDs

```python
import requests

response = requests.get("http://127.0.0.1:8008/api/v1/products/", timeout=5)
response.raise_for_status()

for product in response.json():
    print(product["id"], product["name"], product["price"], product["stock"])
```

Usa el `id` que devuelve la API como `product_id`. El SKU es el código comercial del catálogo. El pedido usa el ID numérico.

## 4. Envía la lista de productos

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

## 5. Consulta el reporte con el código

Abre [Track order](http://127.0.0.1:8008/track/) y pega el código. La vista de `core` hace un `requests.get()` a la API y muestra el reporte en un template. También puedes usar el siguiente bloque de Python con el mismo código.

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

Para practicar sin crear pedidos a mano, ejecuta `python manage.py seed_orders` después de `seed_products`. Crea un pedido de prueba por estado, imprime sus códigos y descuenta una unidad del catálogo por pedido nuevo. Volver a ejecutar el comando conserva los estados actuales y evita duplicar pedidos o descontar el stock nuevamente. Usa estos códigos solo en el laboratorio.

## 6. Actualiza el estado como encargado

Si aún no tienes una cuenta para Django Admin, ejecuta `python manage.py createsuperuser`. En [Django Admin](http://127.0.0.1:8008/admin/), abre **Orders**, busca el código y cambia **Status** a **In transit** o **Delivered**. Guarda y vuelve a ejecutar el GET con el mismo código para ver el cambio. La cuenta del encargado es para Django Admin. El comprador sigue consultando el reporte sin Bearer.

## 7. Sigue el código y comprueba el resultado

1. `api_v1/urls.py` conecta cada URL con su vista mediante `path()`.
2. `api_v1/orders.py` valida los IDs y cantidades recibidos. `core/orders.py` descuenta el stock y guarda la boleta y el pedido dentro de la misma transacción.
3. Al abrir **Track order**, `core/views.py` valida el código y llama directamente a la API con `requests.get()`. El template `core/templates/core/tracking.html` muestra la respuesta.
4. `core/admin.py` permite que el encargado cambie el estado. Consulta el mismo código para verificar el cambio. Repetir el GET de seguimiento no crea otra compra.

**Prueba de error.** Envía dos líneas válidas en formato, pero pide más stock del disponible en la segunda. Espera `409`. Vuelve a consultar el catálogo y verifica que la primera línea tampoco descontó stock.

La [lección de MICRO-STORE en Docusaurus](../_www/docs/micro-store.md) incluye un ejercicio guiado y casos de verificación.
