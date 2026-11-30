from django.urls import include, path

urlpatterns = [
    path("api/pokemon/", include("api_pokemon.urls")),
]
