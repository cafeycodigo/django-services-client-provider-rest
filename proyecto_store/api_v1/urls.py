from django.urls import path

from . import views

urlpatterns = [
    path("products/", views.products, name="api-products"),
    path("products/<int:product_id>/", views.product_detail, name="api-product"),
    path("categories/", views.categories, name="api-categories"),
    path("suppliers/", views.suppliers, name="api-suppliers"),
]
