import requests
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def personajes(request):
    try:
        respuesta = requests.get("https://rickandmortyapi.com/api/character", timeout=5)
        respuesta.raise_for_status()
        return JsonResponse(respuesta.json())
    except (requests.RequestException, ValueError):
        return JsonResponse({"error": "No se pudo consultar Rick and Morty."}, status=502)
