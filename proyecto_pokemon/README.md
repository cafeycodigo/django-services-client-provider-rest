# Proyecto Pokémon

## Qué puedes hacer

Busca un Pokémon por nombre en React y consulta su imagen, altura, peso y tipos. Este laboratorio muestra cómo un backend propio consume una API externa y entrega los datos a un navegador.

| Archivo | Responsabilidad |
| --- | --- |
| `sistema_pokemon/api_pokemon/urls.py` | Captura el nombre que llega en la URL. |
| `sistema_pokemon/api_pokemon/views.py` | Consulta PokéAPI mediante `requests` y devuelve JSON. |
| `front_pokemon/src/services/APIPokemon.js` | Normaliza el nombre y realiza el `fetch`. |
| `front_pokemon/src/App.jsx` | Presenta el buscador y los datos recibidos. |

## Arranque local

El frontend React consulta `GET /api/pokemon/pikachu/`. Vite reenvía esa ruta al backend Django en el puerto 8002. Django consulta PokéAPI y devuelve JSON. El backend funciona sin base de datos.

Desde la raíz del repositorio, con el entorno virtual `venv` preparado, inicia Django:

```powershell
python -m pip install -r proyecto_pokemon/sistema_pokemon/requirements.txt
python proyecto_pokemon/sistema_pokemon/manage.py runserver 8002
```

En otra terminal inicia React:

```powershell
cd proyecto_pokemon/front_pokemon
npm install
npm run dev
```

Abre la dirección que indique Vite y busca `pikachu`. También puedes consultar directamente `http://localhost:8002/api/pokemon/pikachu/`. Un Pokémon inexistente devuelve 404. Si PokéAPI no responde, Django devuelve 502.

Para un despliegue estático del frontend, configura el alojamiento para reenviar `/api/pokemon/` al backend. El proxy de Vite cubre desarrollo y vista previa.

## Prueba la API y sigue la petición

```powershell
curl.exe -i http://localhost:8002/api/pokemon/pikachu/
curl.exe -i http://localhost:8002/api/pokemon/nombre-inexistente/
```

| Estado | Qué observar |
| --- | --- |
| 200 | El JSON incluye `name`, `sprites.front_default`, `height`, `weight` y `types`. |
| 404 | El nombre no corresponde a un Pokémon. |
| 502 | Django recibió un fallo del proveedor o no pudo interpretar su respuesta. |

Abre **Red** en las herramientas del navegador y busca `Pikachu` desde React. Identifica el GET a `/api/pokemon/pikachu/`, luego sigue el mismo nombre en la vista Django. Compara el JSON con los datos que se muestran en pantalla.

**Práctica.** Busca un nombre inventado y comprueba que la interfaz informa el error. Explica por qué el navegador consulta a Vite y Django es quien se conecta a PokéAPI. Esta prueba requiere acceso a Internet desde Django.
