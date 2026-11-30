from django.db import transaction
from django.db.models import F

from .models import Order, Product, Receipt, ReceiptDetail


class OrderError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


@transaction.atomic
def place_order(quantities, **order_fields):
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
    return Order.objects.create(receipt=receipt, **order_fields)
