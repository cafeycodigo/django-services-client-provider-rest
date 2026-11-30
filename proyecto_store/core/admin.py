from django.contrib import admin

from .models import Category, Customer, Order, Product, Receipt, ReceiptDetail, Supplier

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

    def has_change_permission(self, request, obj=None):
        if obj is not None and hasattr(obj, "order"):
            return False
        return super().has_change_permission(request, obj)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["tracking_code", "status", "receipt", "updated_at"]
    list_filter = ["status"]
    search_fields = ["tracking_code"]
    readonly_fields = ["tracking_code", "receipt", "updated_at"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register([Category, Supplier, Customer])
