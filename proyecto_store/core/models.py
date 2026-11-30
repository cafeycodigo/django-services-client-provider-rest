from decimal import Decimal
from uuid import uuid4

from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    image = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    sku = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=0, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name


class Customer(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.name


class Receipt(models.Model):
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL)
    issued_at = models.DateTimeField(auto_now_add=True)

    @property
    def total(self):
        return sum((line.subtotal for line in self.lines.all()), Decimal("0"))

    def __str__(self):
        return f"Receipt #{self.pk}"


class ReceiptDetail(models.Model):
    receipt = models.ForeignKey(Receipt, related_name="lines", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        max_digits=12, decimal_places=0, validators=[MinValueValidator(0)]
    )

    @property
    def subtotal(self):
        return self.quantity * self.unit_price


class Order(models.Model):
    class Status(models.TextChoices):
        PREPARING = "preparing", "Preparing"
        IN_TRANSIT = "in_transit", "In transit"
        DELIVERED = "delivered", "Delivered"

    tracking_code = models.UUIDField(default=uuid4, unique=True, editable=False)
    checkout_key = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    receipt = models.OneToOneField(Receipt, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PREPARING)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.tracking_code)
