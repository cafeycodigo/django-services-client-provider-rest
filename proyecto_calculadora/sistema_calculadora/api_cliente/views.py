import requests
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET

def enviar_a_calculadora(request, operacion):
    numero_1 = request.GET.get('numero_1')
    numero_2 = request.GET.get('numero_2')
    try:
        respuesta = requests.get(
            f'{settings.CALCULADORA_URL}/{operacion}/',
            params={'numero_1': numero_1, 'numero_2': numero_2},
            timeout=5,
        )
        return JsonResponse(respuesta.json(), status=respuesta.status_code)
    except (requests.RequestException, ValueError):
        return JsonResponse({'error': 'Proveedor no disponible.'}, status=502)

@require_GET
def suma(request):
    return enviar_a_calculadora(request, 'suma')

@require_GET
def resta(request):
    return enviar_a_calculadora(request, 'resta')

@require_GET
def multiplicacion(request):
    return enviar_a_calculadora(request, 'multiplicacion')

@require_GET
def division(request):
    return enviar_a_calculadora(request, 'division')

@require_GET
def test(request):
    return enviar_a_calculadora(request, 'test')
