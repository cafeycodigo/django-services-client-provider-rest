import requests
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def pokemon(request, nombre):
    try:
        respuesta = requests.get(
            f"https://pokeapi.co/api/v2/pokemon/{nombre.lower()}/",
            timeout=5,
        )
        if respuesta.status_code == 404:
            return JsonResponse({"error": "Pokémon no encontrado."}, status=404)
        respuesta.raise_for_status()
        return JsonResponse(respuesta.json())
    except (requests.RequestException, ValueError):
        return JsonResponse({"error": "No se pudo consultar PokéAPI."}, status=502)
