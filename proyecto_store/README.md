# MICRO-STORE

One Django project serves an English-language product inventory. The template views in `core` call `api_v1` over HTTP using `requests`. The API reads and writes SQLite. Sample product descriptions and customer names are in Spanish.

## Start locally

From the repository root in CMD, activate the shared virtual environment:

```cmd
venv\Scripts\activate.bat
cd proyecto_store
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py seed_orders
python manage.py runserver 8008
```

Open [the inventory](http://127.0.0.1:8008/) or [the JSON API](http://127.0.0.1:8008/api/v1/products/). Keep the development server threaded so it can handle the page request and the API request at the same time. MICRO-STORE calls `127.0.0.1` on Django's listening port. For example, `python manage.py runserver 0.0.0.0:5001` calls the API on port 5001. Set `STORE_API_URL` only if the API listens at a different address. The value must end in `/api/v1`.

`django-cors-headers` is included in `requirements.txt`. For browser clients, `/api/v1/` accepts origins `http://localhost:5173` and `http://127.0.0.1:5173`. Set `STORE_CORS_ORIGINS` to a comma-separated list of exact origins if your frontend uses another port.

Para consultar un pedido, abre [Track order](http://127.0.0.1:8008/track/) y pega uno de los códigos impresos por `seed_orders`. La [guía de pedidos y seguimiento](README_PEDIDOS.md) muestra el flujo del comprador sin Bearer token.

## Follow the CRUD

| Route | Methods | Role |
| --- | --- | --- |
| `/api/v1/products/` | GET, POST | List and create products |
| `/api/v1/products/{id}/` | GET, PUT, DELETE | Read, update and delete one product |
| `/api/v1/categories/` | GET | Category options for the form |
| `/api/v1/suppliers/` | GET | Manufacturer options for the form |

1. Open **Add product** and select a category and manufacturer. `core/views.py` reads the HTML form.
2. `core/views.py` builds the URL and calls `requests.post(..., json=data, timeout=5)` directly. `core/services.py` reads the response. `api_v1/views.py` validates the fields and calls `save()`.
3. From the detail page, choose **Edit product**. The browser sends a form POST and Django translates it to an API PUT. Confirm the price or stock changed.
4. From the detail page, confirm deletion. Django sends DELETE and handles the empty 204 response.

The seeder adds 30 catalog products in five categories with generic local illustrations. Running it again preserves edits to existing demo SKUs.

## Record a receipt in Django Admin

Run `python manage.py createsuperuser` and open [Admin](http://127.0.0.1:8008/admin/). Create a receipt and add its lines on the same screen. A customer can be left blank for a walk-in sale. Each line stores its own unit price in CLP, so changes to the catalog price do not change the receipt total. Products linked to a receipt are protected from deletion. Receipts are data records for this exercise. The inventory UI handles product CRUD and sales are entered in Admin.

Tables are named in English through Django's `core` app, including `core_product`, `core_category`, `core_supplier`, `core_customer`, `core_receipt` and `core_receiptdetail`.
