from django.urls import path

from . import views

urlpatterns = [
    path("vehiculos/", views.vehiculos, name="vehiculo-v1-list"),
    path("vehiculos/<int:identificador>/", views.detalle_vehiculo, name="vehiculo-v1-detail"),
]
