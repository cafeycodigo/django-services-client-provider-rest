from django.contrib import admin

from .models import Category, Customer, Product, Receipt, ReceiptDetail, Supplier

admin.site.site_header = "MICRO-STORE Administration"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["sku", "name", "category", "supplier", "price", "stock"]
    list_filter = ["category", "supplier"]
    search_fields = ["name", "sku"]


class ReceiptDetailInline(admin.TabularInline):
    model = ReceiptDetail
    extra = 1


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ["id", "customer", "issued_at", "total"]
    inlines = [ReceiptDetailInline]


admin.site.register([Category, Supplier, Customer])
