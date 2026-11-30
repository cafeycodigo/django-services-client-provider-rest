---
title: "Taller de API REST con Django"
sidebar_position: 1
slug: /
---

Construiremos un catálogo de videojuegos. Un servidor Django guarda los juegos en SQLite y un cliente Python los administra por HTTP. Al final, el servidor exigirá un token Bearer.

| Paso | Lo que vas a comprobar |
| --- | --- |
| [1. Crear la API](./crear-api.md) | Django recibe JSON, guarda un juego y responde con su ID. |
| [2. Consumir con requests](./consumir-api.md) | Otro proceso puede listar, crear, consultar, editar y eliminar. |
| [3. Usuario y contraseña](./login-bearer.md) | El usuario inicia sesión por HTTP y recibe un token Bearer. |
| [4. Token generado para un usuario](./token-usuario.md) | Un administrador provisiona una clave para un cliente que trabaja sin login interactivo. |
| [Práctica con MICRO-STORE](./micro-store.md) | Solicitar el catálogo, crear un pedido y consultar su estado sin Bearer token. |

## Antes de empezar

Necesitas Python, saber usar una terminal y reconocer un diccionario de Python. Aprende primero el CRUD en local. Después añade autenticación y vuelve a probar las mismas rutas.

Una API REST expone recursos por URL. En el taller, `/api/juegos/` identifica la colección y `/api/juegos/3/` identifica un juego. El método HTTP indica qué hacer. El estado HTTP indica el resultado y JSON transporta los datos.

## Paquetes instalados con pip

La primera columna indica el nombre que se escribe en `pip install`. En algunos casos el nombre que Python usa para importar el paquete es diferente.

| Paquete para `pip install` | ¿Qué es? | ¿Para qué lo usamos? |
| --- | --- | --- |
| `django` | Framework web de Python. | Crea el proyecto, conecta las URLs con las vistas y guarda los juegos en SQLite mediante los modelos y las migraciones. |
| `djangorestframework` | Biblioteca para crear APIs REST sobre Django. En el código aparece como `rest_framework`. | `@api_view` declara los métodos aceptados, `request.data` permite leer el JSON recibido y `Response` devuelve los datos y el estado HTTP. También incluye el módulo de tokens del taller. |
| `requests` | Cliente HTTP para Python. | En `cliente.py` usamos `requests.get()`, `post()`, `put()` y `delete()` para consultar y cambiar juegos desde otro proceso. |
| `django-cors-headers` | Extensión de Django que configura los encabezados CORS. Se registra como `corsheaders`. | Permite que un navegador lea la respuesta cuando React y Django se ejecutan en orígenes distintos. Es opcional en el taller con Python. |
| `Faker` | Biblioteca que genera datos ficticios. En Python se importa como `faker`. | Los comandos `seed_data` de Sistema Comunidad la usan para poblar datos de prueba. El CRUD de juegos no la necesita. |
| `mysql-connector-python` | Conector para MySQL que incluye su propio motor para Django. | Es opcional si quieres guardar los juegos en MySQL. Instálalo con `pip install mysql-connector-python` y configura `DATABASES["default"]["ENGINE"] = "mysql.connector.django"`. |

Los tres primeros paquetes se instalan al [crear el proyecto](./crear-api.md). `rest_framework.authtoken` viene incluido en `djangorestframework`. Para usarlo se agrega a `INSTALLED_APPS` y se ejecutan las migraciones del [capítulo de seguridad](./login-bearer.md).

Si eliges MySQL, necesitas un servidor MySQL en ejecución, una base creada y un usuario con permisos sobre ella. Comprueba que tu versión de Django sea compatible con el conector. Una vez configurada la conexión, ejecuta `python manage.py migrate` para crear las tablas en MySQL. [Configuración de Connector/Python para Django](https://dev.mysql.com/doc/connector-python/en/connector-python-django-backend.html)

**Para clase.** Reserva 10 minutos para mostrar un alta, 15 para completar juntos una edición y 20 para que cada estudiante ejecute el CRUD y pruebe sus credenciales. Usa los últimos 5 minutos para comparar `400`, `401` y `404`.
