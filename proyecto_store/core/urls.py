from django.urls import path

from . import cart, views

urlpatterns = [
    path("", views.product_list, name="products"),
    path("track/", views.track_order, name="order-tracking"),
    path("cart/", cart.show_cart, name="cart"),
    path("cart/add/<int:product_id>/", cart.add_to_cart, name="cart-add"),
    path("cart/edit/<int:product_id>/", cart.edit_cart, name="cart-edit"),
    path("cart/submit/", cart.submit_cart, name="cart-submit"),
    path("requests/", cart.order_requests, name="order-requests"),
    path("requests/<uuid:tracking_code>/", cart.order_request_detail, name="order-request-detail"),
    path("products/new/", views.create_product, name="product-create"),
    path("products/<int:product_id>/", views.view_product, name="product-view"),
    path("products/<int:product_id>/edit/", views.edit_product, name="product-edit"),
    path("products/<int:product_id>/delete/", views.delete_product, name="product-delete"),
]
