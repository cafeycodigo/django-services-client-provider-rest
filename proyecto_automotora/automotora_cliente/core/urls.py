from django.urls import path

from . import views

urlpatterns = [
    path("", views.listar, name="vehiculos"),
    path("vehiculos/nuevo/", views.crear, name="crear"),
    path("vehiculos/<int:identificador>/", views.detalle, name="detalle"),
    path("vehiculos/<int:identificador>/editar/", views.editar, name="editar"),
    path("vehiculos/<int:identificador>/eliminar/", views.eliminar, name="eliminar"),
]
