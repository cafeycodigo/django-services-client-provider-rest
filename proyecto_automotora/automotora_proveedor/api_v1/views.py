"""Vistas del contrato que consume el cliente Django."""

from rest_framework.decorators import api_view
from rest_framework.response import Response

from automotora_proveedor.validacion import aplicar_datos, vehiculo_a_diccionario
from api.models import Vehiculo


@api_view(["GET", "POST"])
def vehiculos(request):
    if request.method == "GET":
        inventario = Vehiculo.objects.all()
        data = []

        for vehiculo in inventario:
            datos_vehiculo = vehiculo_a_diccionario(vehiculo)
            data.append(datos_vehiculo)

        return Response(data)

    vehiculo = Vehiculo()
    errores = aplicar_datos(vehiculo, request.data)
    if errores:
        return Response(errores, status=400)
    vehiculo.save()
    return Response(vehiculo_a_diccionario(vehiculo), status=201)


@api_view(["GET", "PUT", "DELETE"])
def detalle_vehiculo(request, identificador):
    try:
        vehiculo = Vehiculo.objects.get(pk=identificador)
    except Vehiculo.DoesNotExist:
        return Response({"detail": "Vehículo no encontrado."}, status=404)

    if request.method == "GET":
        return Response(vehiculo_a_diccionario(vehiculo))

    if request.method == "PUT":
        # Estos cambios están en memoria hasta llamar a save().
        errores = aplicar_datos(vehiculo, request.data)
        if errores:
            return Response(errores, status=400)

        # El vehículo ya tiene ID. save() actualiza su fila en la base de datos.
        vehiculo.save()
        return Response(vehiculo_a_diccionario(vehiculo), status=200)

    # El único método restante es DELETE.
    vehiculo.delete()
    return Response(status=204)
