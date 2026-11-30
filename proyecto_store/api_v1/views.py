from collections.abc import Mapping

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.templatetags.static import static
from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.models import Category, Product, Supplier


def product_data(request, product):
    image_url = ""
    if product.category.image:
        # Use the scheme, host and port of the request to build the image URL.
        image_path = static(product.category.image)
        image_url = request.build_absolute_uri(image_path)

    return {
        "id": product.id,
        "sku": product.sku,
        "name": product.name,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock,
        "category": product.category_id,
        "category_name": product.category.name,
        "supplier": product.supplier_id,
        "supplier_name": product.supplier.name,
        "image_url": image_url,
    }


def read_product(product, data):
    if not isinstance(data, Mapping):
        return {"detail": ["Send a JSON object."]}

    errors = {}
    for field in ("sku", "name", "description"):
        value = data.get(field, "")
        if not isinstance(value, str):
            errors[field] = ["Enter a text value."]
        else:
            cleaned = value.strip()
            setattr(product, field, cleaned.upper() if field == "sku" else cleaned)

    for field in ("price", "stock", "category", "supplier"):
        value = data.get(field)
        try:
            if type(value) not in (int, str):
                raise ValueError
            number = int(value)
        except ValueError:
            errors[field] = ["Enter a whole number."]
            continue
        attribute = f"{field}_id" if field in ("category", "supplier") else field
        setattr(product, attribute, number)

    if errors:
        return errors
    try:
        product.full_clean()
    except ValidationError as error:
        return error.message_dict
    return {}


@api_view(["GET", "POST"])
def products(request):
    if request.method == "GET":
        inventory = Product.objects.select_related("category", "supplier")
        data = []
        for product in inventory:
            data.append(product_data(request, product))
        return Response(data)

    product = Product()
    errors = read_product(product, request.data)
    if errors:
        return Response(errors, status=400)
    try:
        product.save()  # A product without an ID creates a row.
    except IntegrityError:
        return Response({"detail": ["The SKU or related records changed. Please try again."]}, status=409)
    return Response(product_data(request, product), status=201)


@api_view(["GET", "PUT", "DELETE"])
def product_detail(request, product_id):
    try:
        product = Product.objects.select_related("category", "supplier").get(pk=product_id)
    except Product.DoesNotExist:
        return Response({"detail": "Product not found."}, status=404)

    if request.method == "GET":
        return Response(product_data(request, product))

    if request.method == "PUT":
        errors = read_product(product, request.data)
        if errors:
            return Response(errors, status=400)
        try:
            product.save(update_fields=["sku", "name", "description", "price", "stock", "category", "supplier"])
        except IntegrityError:
            return Response({"detail": ["The SKU or related records changed. Please try again."]}, status=409)
        return Response(product_data(request, product))

    try:
        product.delete()
    except ProtectedError:
        return Response({"detail": "This product is linked to a receipt."}, status=409)
    return Response(status=204)


@api_view(["GET"])
def categories(request):
    return Response(list(Category.objects.values("id", "name")))


@api_view(["GET"])
def suppliers(request):
    return Response(list(Supplier.objects.values("id", "name")))
