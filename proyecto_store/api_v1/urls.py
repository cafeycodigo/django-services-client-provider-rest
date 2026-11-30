from django.urls import path

from . import views
from .orders import create_order, track_order

urlpatterns = [
    path("products/", views.products, name="api-products"),
    path("products/<int:product_id>/", views.product_detail, name="api-product"),
    path("categories/", views.categories, name="api-categories"),
    path("suppliers/", views.suppliers, name="api-suppliers"),
    path("orders/", create_order, name="api-order-create"),
    path("orders/<uuid:tracking_code>/", track_order, name="api-tracking"),
]
