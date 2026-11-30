from django.contrib import admin

from .models import Vehiculo


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ("patente", "marca", "modelo", "anio", "precio", "disponible")
    search_fields = ("patente", "marca", "modelo")
    list_filter = ("disponible",)
