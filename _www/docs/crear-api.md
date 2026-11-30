---
title: "1. Crear la API con Django REST Framework"
sidebar_position: 2
---

Al terminar podrás seguir una petición desde `path()` hasta la base de datos. Usaremos funciones, un `for` sencillo y diccionarios para que cada paso quede visible.

## Paso 1. Crear el proyecto

Abre el Símbolo del sistema (CMD) en una carpeta nueva. Primero crea y activa el entorno virtual para instalar ahí las dependencias.

~~~cmd
python -m venv venv
venv\Scripts\activate.bat
~~~

Luego crea el proyecto y, dentro de su carpeta, crea la app `core`.

~~~cmd
pip install django djangorestframework requests
django startproject proveedor_juegos
cd proveedor_juegos
python manage.py startapp core
~~~

`startproject` crea el proyecto y su configuración. `startapp core` crea la aplicación al lado de `manage.py`.

~~~text
proveedor_juegos/
├── manage.py
├── proveedor_juegos/
│   ├── settings.py
│   └── urls.py
└── core/
    ├── models.py
    └── views.py
~~~

En `proveedor_juegos/settings.py`, agrega estas entradas **dentro de la lista existente** `INSTALLED_APPS`:

~~~python
"rest_framework",
"core",
~~~

## Paso 2. Definir qué guarda cada juego

~~~python title="core/models.py"
from django.db import models


class Juego(models.Model):
    titulo = models.CharField(max_length=120)
    plataforma = models.CharField(max_length=60)
~~~

Django agrega un ID automáticamente. Ejecuta `makemigrations` para crear la descripción de la tabla y `migrate` para aplicarla a SQLite.

~~~cmd
python manage.py makemigrations
python manage.py migrate
~~~

## Paso 3. Escribir las operaciones HTTP

La colección permite listar y crear. El detalle trabaja sobre un ID y permite consultar, editar o eliminar. Sigue la llamada a `save()`: es el punto en que los datos pasan de la instancia en memoria a la base de datos.

~~~python title="core/views.py"
from collections.abc import Mapping

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Juego


def juego_a_diccionario(juego):
    return {
        "id": juego.id,
        "titulo": juego.titulo,
        "plataforma": juego.plataforma,
    }


def leer_datos(datos):
    if not isinstance(datos, Mapping):
        return None
    titulo = datos.get("titulo")
    plataforma = datos.get("plataforma")
    if not isinstance(titulo, str) or not isinstance(plataforma, str):
        return None
    titulo = titulo.strip()
    plataforma = plataforma.strip()
    if not 1 <= len(titulo) <= 120 or not 1 <= len(plataforma) <= 60:
        return None
    return {"titulo": titulo, "plataforma": plataforma}


@api_view(["GET", "POST"])
def juegos(request):
    if request.method == "GET":
        inventario = Juego.objects.order_by("id")
        data = []
        for juego in inventario:
            data.append(juego_a_diccionario(juego))
        return Response(data)

    datos = leer_datos(request.data)
    if datos is None:
        return Response({"error": "Revisa el título y la plataforma."}, status=400)

    juego = Juego(titulo=datos["titulo"], plataforma=datos["plataforma"])
    juego.save()  # Sin ID previo, crea la fila.
    return Response(juego_a_diccionario(juego), status=201)


@api_view(["GET", "PUT", "DELETE"])
def detalle_juego(request, identificador):
    try:
        juego = Juego.objects.get(pk=identificador)
    except Juego.DoesNotExist:
        return Response({"error": "Juego no encontrado."}, status=404)

    if request.method == "GET":
        return Response(juego_a_diccionario(juego))

    if request.method == "PUT":
        datos = leer_datos(request.data)
        if datos is None:
            return Response({"error": "Revisa el título y la plataforma."}, status=400)
        juego.titulo = datos["titulo"]
        juego.plataforma = datos["plataforma"]
        juego.save()  # Con el ID existente, actualiza la fila.
        return Response(juego_a_diccionario(juego), status=200)

    juego.delete()
    return Response(status=204)
~~~

**Qué hace el listado.** Se prepara una consulta, se crea una lista vacía y se agrega un diccionario por fila. `return Response(data)` está fuera del bucle para devolver la lista completa. Si la tabla está vacía, devuelve `[]`.

**Comprueba antes de seguir.** ¿Qué ocurre si falta `plataforma`? `leer_datos` devuelve `None`, la vista responde `400` y sale antes de guardar.

## Paso 4. Conectar las URLs

~~~python title="core/urls.py"
from django.urls import path

from . import views

urlpatterns = [
    path("juegos/", views.juegos, name="juegos"),
    path("juegos/<int:identificador>/", views.detalle_juego, name="detalle-juego"),
]
~~~

~~~python title="proveedor_juegos/urls.py"
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
]
~~~

Django combina el prefijo `api/` con las rutas de la app `core`. Arranca el servidor con `python manage.py runserver 8010`.

En otra ventana de CMD, prueba la API.

~~~cmd
curl.exe -i --json "{\"titulo\":\"Orbita\",\"plataforma\":\"PC\"}" http://127.0.0.1:8010/api/juegos/
~~~

Espera `201 Created` y un JSON con un ID. Haz un GET a esa URL de colección para ver el juego. En el próximo capítulo harás el mismo recorrido desde Python. [Vistas basadas en funciones de DRF](https://www.django-rest-framework.org/api-guide/views/)
