from uuid import NAMESPACE_URL, uuid5

from django.core.management import BaseCommand, CommandError
from django.db import transaction

from core.models import Order, Product
from core.orders import OrderError, place_order


class Command(BaseCommand):
    help = "Create one demo order per status and print the tracking codes."

    @transaction.atomic
    def handle(self, *args, **options):
        demo_orders = [
            (Order.Status.PREPARING, "MS-001"),
            (Order.Status.IN_TRANSIT, "MS-007"),
            (Order.Status.DELIVERED, "MS-013"),
        ]
        results = []
        for status, sku in demo_orders:
            tracking_code = uuid5(NAMESPACE_URL, f"micro-store/demo-orders/{status}")
            order = Order.objects.filter(tracking_code=tracking_code).first()
            if order is None:
                try:
                    product = Product.objects.get(sku=sku)
                    order = place_order(
                        {product.pk: 1}, tracking_code=tracking_code, status=status
                    )
                except Product.DoesNotExist as error:
                    raise CommandError("Run seed_products before seed_orders.") from error
                except OrderError as error:
                    raise CommandError(str(error)) from error
            results.append(order)

        for order in results:
            self.stdout.write(f"{order.get_status_display()}: {order.tracking_code}")
