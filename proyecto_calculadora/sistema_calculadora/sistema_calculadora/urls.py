from django.urls import include, path

urlpatterns = [
    path("api/proveedor/", include("api_proveedor.urls")),
    path("api/cliente/", include("api_cliente.urls")),
]
