---
title: "4. Generar una clave secreta para un usuario"
sidebar_position: 5
---

Un cliente automatizado puede recibir su token de un administrador y llamar a la API directamente. La clave de este ejercicio es el token de una cuenta de Django. La configuración `SECRET_KEY` de Django permanece en el servidor y cumple otra función.

## Paso 1. Crear una cuenta para la integración

Con las migraciones y `BearerAuthentication` del capítulo anterior aplicadas, crea una cuenta activa de laboratorio llamada `integracion` desde Django Admin. Una cuenta normal basta para esta API porque el permiso exige que esté autenticada.

## Paso 2. Generar el token de esa cuenta

Desde la carpeta que contiene `manage.py`:

~~~cmd
python manage.py drf_create_token integracion
~~~

Copia el token desde tu terminal sin incluirlo en Git ni en capturas. DRF mantiene un token por cuenta en este esquema. Si llamaras al login con las credenciales de esa misma cuenta, obtendrías el token que ya tiene.

## Paso 3. Ejecutar el cliente con la clave

En la carpeta de `manage.py`, crea `cliente_token.py`. El script pide el token sin mostrarlo y lo entrega a la función que modificaste en el paso 4 del capítulo anterior.

~~~python title="cliente_token.py"
from getpass import getpass

from cliente import ejecutar_crud

token = getpass("Token de integración: ").strip()
ejecutar_crud(token)
~~~

~~~cmd
python cliente_token.py
~~~

En cada operación, `cliente.py` envía este encabezado:

~~~http
Authorization: Bearer <token-del-usuario>
~~~

Aquí el backend cliente ya tiene el token, así que no llama a `/api/login/`. El proveedor verifica la clave recibida y actúa con la identidad de `integracion`.

## Paso 4. Rotar y comprobar

Genera un token nuevo con `manage.py drf_create_token -r integracion`. Conserva el token anterior solo durante esta comprobación local. Con el token anterior la API debe devolver `401`. Con el nuevo vuelve a responder `200` al listar. Los tokens integrados de DRF no expiran automáticamente.

| Flujo | Cómo se obtiene el token | Cómo se llama al CRUD |
| --- | --- | --- |
| Usuario y contraseña | POST a `/api/login/` | `Authorization: Bearer <token>` |
| Clave de integración | Un administrador provisiona el token para una cuenta | El mismo encabezado Bearer |

**Reto final.** Demuestra un GET sin token, un CRUD con el token del login y un CRUD con el token de integración. Entrega las rutas, métodos, estados HTTP y ejemplos de respuesta con las credenciales ocultas. Explica por qué rotar el token afecta las solicitudes sin cambiar la contraseña.
