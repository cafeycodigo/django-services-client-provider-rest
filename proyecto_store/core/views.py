from uuid import UUID

import requests
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .services import ApiError, api_base_url, browser_image_url, read_response

JSON_HEADERS = {"Accept": "application/json"}


def error_page(request, error):
    return render(request, "core/error.html", {"errors": error.detail}, status=error.status)


def connection_error(request):
    return error_page(request, ApiError(502, {"detail": "The product API could not be reached."}))


@require_GET
def product_list(request):
    url = f"{api_base_url(request)}/products/"
    try:
        response = requests.get(url, headers=JSON_HEADERS, timeout=5)
        products = read_response(response)
    except requests.RequestException:
        return connection_error(request)
    except ApiError as error:
        return error_page(request, error)
    for product in products:
        product["image_url"] = browser_image_url(request, product["image_url"])
    return render(request, "core/list.html", {"products": products})


@require_GET
def view_product(request, product_id):
    url = f"{api_base_url(request)}/products/{product_id}/"
    try:
        response = requests.get(url, headers=JSON_HEADERS, timeout=5)
        product = read_response(response)
    except requests.RequestException:
        return connection_error(request)
    except ApiError as error:
        return error_page(request, error)
    product["image_url"] = browser_image_url(request, product["image_url"])
    return render(request, "core/detail.html", {"product": product})


def product_form(request, product_id=None):
    url = f"{api_base_url(request)}/products/"
    if product_id is not None:
        url = f"{url}{product_id}/"
    title = "Add product" if product_id is None else "Edit product"
    errors = {}
    status = 200
    try:
        category_response = requests.get(
            f"{api_base_url(request)}/categories/", headers=JSON_HEADERS, timeout=5
        )
        categories = read_response(category_response)
        supplier_response = requests.get(
            f"{api_base_url(request)}/suppliers/", headers=JSON_HEADERS, timeout=5
        )
        suppliers = read_response(supplier_response)
        if request.method == "POST":
            fields = ("sku", "name", "description", "price", "stock", "category", "supplier")
            data = {field: request.POST.get(field, "") for field in fields}
            try:
                if product_id is None:
                    response = requests.post(url, json=data, headers=JSON_HEADERS, timeout=5)
                else:
                    response = requests.put(url, json=data, headers=JSON_HEADERS, timeout=5)
                product = read_response(response)
                return redirect("product-view", product_id=product["id"])
            except ApiError as error:
                if error.status not in (400, 409):
                    raise
                errors = error.detail
                status = error.status
        elif product_id is not None:
            response = requests.get(url, headers=JSON_HEADERS, timeout=5)
            data = read_response(response)
        else:
            data = {"stock": 0}
    except requests.RequestException:
        return connection_error(request)
    except ApiError as error:
        return error_page(request, error)

    return render(request, "core/form.html", {
        "title": title, "data": data, "errors": errors,
        "categories": categories, "suppliers": suppliers,
    }, status=status)


@require_http_methods(["GET", "POST"])
def create_product(request):
    return product_form(request)


@require_http_methods(["GET", "POST"])
def edit_product(request, product_id):
    return product_form(request, product_id)


@require_POST
def delete_product(request, product_id):
    url = f"{api_base_url(request)}/products/{product_id}/"
    try:
        response = requests.delete(url, headers=JSON_HEADERS, timeout=5)
        read_response(response)
    except requests.RequestException:
        return connection_error(request)
    except ApiError as error:
        return error_page(request, error)
    return redirect("products")


@never_cache
@require_GET
def track_order(request):
    code = request.GET.get("code", "").strip()
    context = {"code": code}
    status = 200

    if "code" in request.GET:
        try:
            # Normalize the code before inserting it into the API URL.
            tracking_code = UUID(code)
        except ValueError:
            context["errors"] = {"code": ["Enter a valid tracking code."]}
            return render(request, "core/tracking.html", context, status=400)

        url = f"{api_base_url(request)}/orders/{tracking_code}/"
        try:
            response = requests.get(url, headers=JSON_HEADERS, timeout=5)
            context["report"] = read_response(response)
        except requests.RequestException:
            context["errors"] = {"detail": ["The tracking API could not be reached."]}
            status = 502
        except ApiError as error:
            context["errors"] = error.detail
            status = error.status

    return render(request, "core/tracking.html", context, status=status)
