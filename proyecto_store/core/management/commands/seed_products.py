from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker

from core.models import Category, Customer, Product, Supplier


CATALOG = [
    ("Celulares", "phones", [
        ("Samsung", "Galaxy A55"), ("Motorola", "Moto G84"),
        ("Xiaomi", "Redmi Note 13"), ("Apple", "iPhone 15"),
        ("Google", "Pixel 8"), ("Samsung", "Galaxy S24"),
    ]),
    ("Audio", "audio", [
        ("JBL", "Audífonos Tune 520BT"), ("Sony", "Audífonos WH-CH520"),
        ("Samsung", "Audífonos Galaxy Buds FE"), ("Xiaomi", "Audífonos Redmi Buds 5"),
        ("JBL", "Parlante portátil Go 4"), ("Sony", "Audífonos WF-C700N"),
    ]),
    ("Carga y cables", "charging", [
        ("Anker", "Cargador USB-C 30 W"), ("Samsung", "Cargador USB-C 25 W"),
        ("Belkin", "Cable USB-C trenzado"), ("Anker", "Batería portátil 10.000 mAh"),
        ("Xiaomi", "Batería portátil 20.000 mAh"), ("Belkin", "Cargador inalámbrico 15 W"),
    ]),
    ("Accesorios móviles", "accessories", [
        ("Spigen", "Funda transparente para Galaxy"), ("Spigen", "Protector de pantalla para iPhone"),
        ("Belkin", "Soporte magnético para auto"), ("Logitech", "Teclado Bluetooth compacto"),
        ("Anker", "Adaptador USB-C multipuerto"), ("Xiaomi", "Soporte para celular"),
    ]),
    ("Relojes y pulseras", "wearables", [
        ("Xiaomi", "Pulsera Smart Band 9"), ("Samsung", "Reloj Galaxy Watch6"),
        ("Apple", "Reloj Watch SE"), ("Garmin", "Reloj Forerunner 55"),
        ("Huawei", "Pulsera Band 9"), ("Amazfit", "Reloj Bip 5"),
    ]),
]


class Command(BaseCommand):
    help = "Load 30 demo products and sample Chilean customer data."

    @transaction.atomic
    def handle(self, *args, **options):
        fake = Faker("es_CL")
        fake.seed_instance(2026)
        count = 0
        for category_name, image_name, entries in CATALOG:
            category, _ = Category.objects.get_or_create(
                name=category_name, defaults={"image": f"core/images/{image_name}.png"}
            )
            for manufacturer, model in entries:
                count += 1
                supplier, _ = Supplier.objects.get_or_create(name=manufacturer)
                minimum, maximum = (140, 950) if image_name == "phones" else (8, 199)
                Product.objects.get_or_create(
                    sku=f"MS-{count:03}",
                    defaults={
                        "name": f"{manufacturer} {model}",
                        "description": f"{model}. {fake.sentence(nb_words=8)}",
                        "price": Decimal(fake.random_int(min=minimum, max=maximum) * 1000),
                        "stock": fake.random_int(min=5, max=80),
                        "category": category,
                        "supplier": supplier,
                    },
                )
        for index in range(1, 4):
            Customer.objects.get_or_create(
                email=f"demo{index}@example.test", defaults={"name": fake.name()}
            )
        self.stdout.write(self.style.SUCCESS(f"{count} demo products are ready."))
