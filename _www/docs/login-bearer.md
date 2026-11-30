---
title: "3. Usuario y contraseña para obtener un Bearer"
sidebar_position: 4
---

Autenticar significa identificar la cuenta que hace la petición. En este ejercicio, el cliente envía usuario y contraseña una vez. Django los verifica y devuelve un token. En las operaciones siguientes, el cliente presenta ese token en el encabezado `Authorization`.

## Paso 1. Activar el almacenamiento de tokens

Agrega `"rest_framework.authtoken",` a `INSTALLED_APPS` en `proveedor_juegos/settings.py`. Luego crea las tablas y una cuenta de laboratorio:

~~~cmd
python manage.py migrate
python manage.py createsuperuser --username estudiante
~~~

## Paso 2. Aceptar el prefijo Bearer

~~~python title="core/autenticacion.py"
from rest_framework.authentication import TokenAuthentication


class BearerAuthentication(TokenAuthentication):
    keyword = "Bearer"
~~~

Al final de `proveedor_juegos/settings.py`, agrega:

~~~python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "core.autenticacion.BearerAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}
~~~

La autenticación busca el token en la base y obtiene su usuario. El permiso exige una cuenta autenticada para leer y modificar el catálogo. En este ejercicio, los usuarios autenticados comparten el inventario.

## Paso 3. Exponer el login

DRF trae una vista que recibe `username` y `password`. Django comprueba las credenciales y DRF obtiene o crea el token asociado al usuario. Agrega estos cambios a `proveedor_juegos/urls.py`:

~~~python
from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/login/", obtain_auth_token),
    path("api/", include("core.urls")),
]
~~~

## Paso 4. Ejecutar el login desde Python

Ahora modifica `cliente.py`. Cambia la firma de `ejecutar_crud` y construye el encabezado al principio de la función.

~~~python
def ejecutar_crud(token=None):
    encabezados = {}
    if token:
        encabezados["Authorization"] = f"Bearer {token}"
~~~

Mantén las cinco operaciones debajo de ese bloque, con la misma indentación que `encabezados = {}`. En **cada** llamada a `requests` agrega `headers=encabezados`. La primera queda así:

~~~python
respuesta = requests.post(
    "http://127.0.0.1:8010/api/juegos/",
    json=datos_nuevos,
    headers=encabezados,
    timeout=5,
)
~~~

Repite el mismo cambio en los dos GET, el PUT y el DELETE. El parámetro lleva el token que obtuvo el cliente. Desde ahora la API protegida exige ese encabezado. Reinicia Django y guarda el siguiente archivo junto a `cliente.py`. `getpass()` pide la contraseña sin mostrarla en la consola.

~~~python title="cliente_login.py"
from getpass import getpass

import requests

from cliente import ejecutar_crud

respuesta = requests.post(
    "http://127.0.0.1:8010/api/login/",
    json={"username": "estudiante", "password": getpass("Contraseña: ")},
    timeout=5,
)
respuesta.raise_for_status()

# El login devuelve {"token": "..."}.
token = respuesta.json()["token"]
ejecutar_crud(token)
~~~

Ejecuta `python cliente_login.py`. El CRUD envía `Authorization: Bearer <token>`. Después prueba el GET sin encabezado. Debe responder `401`. El login con una contraseña incorrecta devuelve `400` con el error de credenciales.

Usamos el token opaco de DRF. El prefijo Bearer indica cómo presentarlo en HTTP. Para usar esta práctica fuera de localhost, configura HTTPS y limita los intentos de login. [Autenticación por token de DRF](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
