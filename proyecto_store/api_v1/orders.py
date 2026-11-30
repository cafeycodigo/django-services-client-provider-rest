from collections.abc import Mapping
from uuid import UUID

from django.db import IntegrityError
from django.urls import reverse
from django.views.decorators.cache import never_cache
from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.models import Order
from core.orders import OrderError, place_order


def order_data(order):
    items = []
    for line in order.receipt.lines.all():
        items.append({
            "product_id": line.product_id,
            "name": line.product.name,
            "quantity": line.quantity,
            "unit_price": str(line.unit_price),
            "subtotal": str(line.subtotal),
        })

    return {
        "tracking_code": str(order.tracking_code),
        "tracking_url": reverse("api-tracking", kwargs={"tracking_code": order.tracking_code}),
        "status": order.status,
        "status_label": order.get_status_display(),
        "updated_at": order.updated_at.isoformat(),
        "items": items,
        "currency": "CLP",
        "total": str(order.receipt.total),
    }


def read_items(data):
    items = data.get("items") if isinstance(data, Mapping) else None
    if not isinstance(items, list) or not 1 <= len(items) <= 100:
        raise OrderError("Send between 1 and 100 items.", 400)

    quantities = {}
    for item in items:
        if not isinstance(item, Mapping):
            raise OrderError("Each item must contain a product_id and a quantity.", 400)
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if type(product_id) is not int or not 1 <= product_id <= 2**63 - 1:
            raise OrderError("product_id must be a positive integer.", 400)
        if type(quantity) is not int or not 1 <= quantity <= 1000:
            raise OrderError("quantity must be an integer from 1 to 1000.", 400)
        quantities[product_id] = quantities.get(product_id, 0) + quantity
        if quantities[product_id] > 1000:
            raise OrderError("The total quantity per product cannot exceed 1000.", 400)
    return quantities


@api_view(["POST"])
def create_order(request):
    try:
        quantities = read_items(request.data)
    except OrderError as error:
        return Response({"detail": str(error)}, status=error.status)

    checkout_key = None
    key = request.headers.get("Idempotency-Key")
    if key is not None:
        try:
            checkout_key = UUID(key)
        except ValueError:
            return Response({"detail": "Idempotency-Key must be a UUID."}, status=400)

    existing = Order.objects.filter(checkout_key=checkout_key).first() if checkout_key else None
    if existing is None:
        try:
            order = place_order(quantities, checkout_key=checkout_key)
        except (OrderError, IntegrityError) as error:
            # A retry may have found stock already reserved by the first request.
            existing = Order.objects.filter(checkout_key=checkout_key).first() if checkout_key else None
            if existing is None:
                if isinstance(error, OrderError):
                    return Response({"detail": str(error)}, status=error.status)
                raise

    if existing is not None:
        saved = dict(existing.receipt.lines.values_list("product_id", "quantity"))
        if saved != quantities:
            return Response({"detail": "This checkout was already used for different items."}, status=409)
        order = existing

    data = order_data(order)
    return Response(data, status=200 if existing else 201, headers={"Location": data["tracking_url"]})


@never_cache
@api_view(["GET"])
def track_order(request, tracking_code):
    try:
        order = Order.objects.select_related("receipt").prefetch_related(
            "receipt__lines__product"
        ).get(tracking_code=tracking_code)
    except Order.DoesNotExist:
        return Response({"detail": "Tracking code not found."}, status=404)
    return Response(order_data(order))
