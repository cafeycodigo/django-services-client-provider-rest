from django.urls import include, path

urlpatterns = [
    path("api/rick/", include("api_rick.urls")),
]
