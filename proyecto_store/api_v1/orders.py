from collections.abc import Mapping

from django.db import transaction
from django.db.models import F
from django.urls import reverse
from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.models import Order, Product, Receipt, ReceiptDetail


class OrderError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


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
        with transaction.atomic():
            receipt = Receipt.objects.create()
            for product_id in sorted(quantities):
                quantity = quantities[product_id]
                # Reserve stock only if the requested quantity is still available.
                updated = Product.objects.filter(pk=product_id, stock__gte=quantity).update(
                    stock=F("stock") - quantity
                )
                if not updated:
                    if not Product.objects.filter(pk=product_id).exists():
                        raise OrderError(f"Product {product_id} was not found.", 404)
                    raise OrderError(f"Not enough stock for product {product_id}.", 409)

                product = Product.objects.get(pk=product_id)
                ReceiptDetail.objects.create(
                    receipt=receipt, product=product, quantity=quantity, unit_price=product.price
                )
            order = Order.objects.create(receipt=receipt)
    except OrderError as error:
        return Response({"detail": str(error)}, status=error.status)

    data = order_data(order)
    return Response(data, status=201, headers={"Location": data["tracking_url"]})


@api_view(["GET"])
def track_order(request, tracking_code):
    try:
        order = Order.objects.select_related("receipt").prefetch_related(
            "receipt__lines__product"
        ).get(tracking_code=tracking_code)
    except Order.DoesNotExist:
        return Response({"detail": "Tracking code not found."}, status=404)
    return Response(order_data(order))
