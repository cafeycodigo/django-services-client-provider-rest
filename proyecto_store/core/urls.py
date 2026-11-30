from django.urls import path

from . import views

urlpatterns = [
    path("", views.product_list, name="products"),
    path("products/new/", views.create_product, name="product-create"),
    path("products/<int:product_id>/", views.view_product, name="product-view"),
    path("products/<int:product_id>/edit/", views.edit_product, name="product-edit"),
    path("products/<int:product_id>/delete/", views.delete_product, name="product-delete"),
]
