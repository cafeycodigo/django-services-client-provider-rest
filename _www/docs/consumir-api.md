---
title: "2. Consumir el CRUD desde otro proceso"
sidebar_position: 3
---

Deja Django corriendo en el puerto 8010. Abre otra ventana de CMD en la carpeta de `manage.py` y activa el entorno con `..\venv\Scripts\activate.bat`. El cliente conoce la URL y el formato de los datos. La base de datos queda en el proveedor.

## Ejemplo completo

Crea `cliente.py` junto a `manage.py`. Cada llamada muestra el método, la ruta, los parámetros y qué se hace con la respuesta.

~~~python title="cliente.py"
import requests

def ejecutar_crud():
    # 1. Crear un juego. Django devuelve 201 y asigna el ID.
    datos_nuevos = {"titulo": "Nebulosa", "plataforma": "PC"}
    respuesta = requests.post(
        "http://127.0.0.1:8010/api/juegos/",
        json=datos_nuevos,
        timeout=5,
    )
    respuesta.raise_for_status()
    juego_creado = respuesta.json()
    identificador = juego_creado["id"]
    url_detalle = f"http://127.0.0.1:8010/api/juegos/{identificador}/"
    print("Creado:", juego_creado)

    # 2. Listar todos los juegos. Django devuelve una lista.
    respuesta = requests.get("http://127.0.0.1:8010/api/juegos/", timeout=5)
    respuesta.raise_for_status()
    print("Lista:", respuesta.json())

    # 3. Consultar el juego que acabamos de crear.
    respuesta = requests.get(url_detalle, timeout=5)
    respuesta.raise_for_status()
    print("Detalle:", respuesta.json())

    # 4. Editar ese juego. PUT envía los dos campos editables.
    datos_editados = {"titulo": "Nebulosa", "plataforma": "Consola"}
    respuesta = requests.put(url_detalle, json=datos_editados, timeout=5)
    respuesta.raise_for_status()
    print("Editado:", respuesta.json())

    # 5. Eliminar ese juego. El 204 llega sin cuerpo.
    respuesta = requests.delete(url_detalle, timeout=5)
    respuesta.raise_for_status()
    print("Eliminado:", respuesta.status_code)


if __name__ == "__main__":
    try:
        ejecutar_crud()
    except requests.HTTPError as error:
        print("Error HTTP:", error.response.status_code, error.response.text)
    except requests.RequestException as error:
        print("Falla de conexión o tiempo de espera:", error)
~~~

~~~cmd
python cliente.py
~~~

## Cómo leer el código

1. `requests.post(...)` envía la petición a la URL de colección. `json=datos_nuevos` convierte el diccionario de Python al JSON que recibe Django.
2. `timeout=5` limita la espera de la conexión y de la respuesta. `raise_for_status()` genera una excepción si Django responde con un error HTTP. Después de esa comprobación, `respuesta.json()` lee los datos.
3. Django asigna el `id`. Si devuelve `3`, `url_detalle` queda como `http://127.0.0.1:8010/api/juegos/3/`. Usamos esa misma URL para consultar, editar y eliminar la fila creada por el script.
4. El `PUT` muestra el juego actualizado. El `DELETE` solo imprime el estado `204`, porque esa respuesta llega sin JSON.

Estas llamadas del capítulo se ejecutan directamente desde Python. El capítulo de seguridad agrega el encabezado Bearer.

## CORS si el cliente es un navegador

El script Python habla directamente con Django, así que puede ejecutar el CRUD sin CORS. Si luego usas React u otro frontend servido en un puerto distinto, el navegador sí comprueba CORS. En ese caso, instala el paquete en el **proveedor Django**:

~~~cmd
pip install django-cors-headers
~~~

En `proveedor_juegos/settings.py`, agrega `"corsheaders",` en `INSTALLED_APPS`. Inserta `"corsheaders.middleware.CorsMiddleware",` en `MIDDLEWARE` antes de `django.middleware.common.CommonMiddleware`. Después agrega:

~~~python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
]
~~~

Reinicia Django y usa el origen exacto desde el que abriste el frontend. Si lo abriste en `http://127.0.0.1:5173`, registra esa dirección. CORS autoriza al navegador a leer la respuesta desde ese origen. El token se agrega por separado en el capítulo siguiente. [Configuración de django-cors-headers](https://github.com/adamchainz/django-cors-headers)

## Práctica guiada

Cambia la plataforma enviada en el PUT y predice lo que verás en «Editado». Al finalizar, intenta consultar el ID que imprimió «Detalle». Espera `404` porque el propio script lo elimina.

<details>
<summary>Comprobar la explicación</summary>

`PUT` actualiza la fila del ID que recibió al crear. `DELETE` elimina esa misma fila. El GET posterior encuentra que ese ID ya no existe.

</details>

**Reto.** Envía un título vacío y registra el `400`. Luego detén Django y repite. Explica por qué, en ese segundo caso, el cliente no recibe ningún estado HTTP.
