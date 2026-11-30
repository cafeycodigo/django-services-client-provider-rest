from django.urls import path

from .views import pokemon

urlpatterns = [path("<slug:nombre>/", pokemon, name="pokemon-detalle")]
