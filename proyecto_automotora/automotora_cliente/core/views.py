from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .servicio import ErrorProveedor, vehiculos


def mostrar_error(request, error):
    return render(request, "core/error.html", {"error": error.detalle}, status=error.estado)


@require_GET
def listar(request):
    try:
        return render(request, "core/lista.html", {"vehiculos": vehiculos("GET")})
    except ErrorProveedor as error:
        return mostrar_error(request, error)


@require_GET
def detalle(request, identificador):
    try:
        datos = vehiculos("GET", identificador)
        return render(request, "core/detalle.html", {"vehiculo": datos})
    except ErrorProveedor as error:
        return mostrar_error(request, error)


def guardar(request, identificador=None):
    titulo = "Editar vehículo" if identificador is not None else "Nuevo vehículo"
    contexto = {"titulo": titulo, "datos": {"disponible": True}}
    try:
        if request.method == "GET" and identificador is not None:
            contexto["datos"] = vehiculos("GET", identificador)
        if request.method == "POST":
            campos = ("patente", "marca", "modelo", "anio", "precio")
            datos = {campo: request.POST.get(campo, "") for campo in campos}
            datos["disponible"] = "disponible" in request.POST
            contexto["datos"] = datos
            metodo = "PUT" if identificador is not None else "POST"
            guardado = vehiculos(metodo, identificador, datos)
            return redirect("detalle", identificador=guardado["id"])
    except ErrorProveedor as error:
        if error.estado != 400:
            return mostrar_error(request, error)
        contexto["errores"] = error.detalle
        return render(request, "core/formulario.html", contexto, status=400)
    return render(request, "core/formulario.html", contexto)


@require_http_methods(["GET", "POST"])
def crear(request):
    return guardar(request)


@require_http_methods(["GET", "POST"])
def editar(request, identificador):
    return guardar(request, identificador)


@require_POST
def eliminar(request, identificador):
    try:
        vehiculos("DELETE", identificador)
        return redirect("vehiculos")
    except ErrorProveedor as error:
        return mostrar_error(request, error)
