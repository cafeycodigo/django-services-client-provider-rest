from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .services import ApiError, call_api


def error_page(request, error):
    return render(request, "core/error.html", {"errors": error.detail}, status=error.status)


@require_GET
def product_list(request):
    try:
        products = call_api("GET", "products/")
    except ApiError as error:
        return error_page(request, error)
    return render(request, "core/list.html", {"products": products})


@require_GET
def view_product(request, product_id):
    try:
        product = call_api("GET", f"products/{product_id}/")
    except ApiError as error:
        return error_page(request, error)
    return render(request, "core/detail.html", {"product": product})


def product_form(request, product_id=None):
    route = "products/" if product_id is None else f"products/{product_id}/"
    title = "Add product" if product_id is None else "Edit product"
    errors = {}
    status = 200
    try:
        categories = call_api("GET", "categories/")
        suppliers = call_api("GET", "suppliers/")
        if request.method == "POST":
            fields = ("sku", "name", "description", "price", "stock", "category", "supplier")
            data = {field: request.POST.get(field, "") for field in fields}
            method = "POST" if product_id is None else "PUT"
            try:
                product = call_api(method, route, data)
                return redirect("product-view", product_id=product["id"])
            except ApiError as error:
                if error.status not in (400, 409):
                    raise
                errors = error.detail
                status = error.status
        elif product_id is not None:
            data = call_api("GET", route)
        else:
            data = {"stock": 0}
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
    try:
        call_api("DELETE", f"products/{product_id}/")
    except ApiError as error:
        return error_page(request, error)
    return redirect("products")
