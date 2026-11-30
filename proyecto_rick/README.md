# Proyecto Rick and Morty

## Qué puedes hacer

Abre el catálogo React para consultar la primera página de personajes. Cada tarjeta muestra imagen, nombre, estado y especie. El laboratorio enseña a representar en React una lista que llega desde un proveedor externo.

| Archivo | Responsabilidad |
| --- | --- |
| `sistema_rick/api_rick/urls.py` | Expone la ruta `characters/`. |
| `sistema_rick/api_rick/views.py` | Consulta al proveedor y traduce sus fallas a HTTP 502. |
| `front_rick/src/services/APIRick.js` | Realiza la consulta HTTP desde el navegador. |
| `front_rick/src/App.jsx` | Carga los datos al abrir la página y renderiza una tarjeta por personaje. |

## Arranque local

React consulta `GET /api/rick/characters/` mediante Vite. El proxy apunta al backend Django en el puerto 8003. Django consulta la API externa y devuelve el JSON con los personajes. El backend funciona sin base de datos.

Desde la raíz del repositorio, con `venv` preparado:

```powershell
python -m pip install -r proyecto_rick/sistema_rick/requirements.txt
python proyecto_rick/sistema_rick/manage.py runserver 8003
```

En otra terminal:

```powershell
cd proyecto_rick/front_rick
npm install
npm run dev
```

Abre la dirección que indique Vite. Puedes probar el backend directamente con `curl.exe -i http://localhost:8003/api/rick/characters/`. Si despliegas el frontend estático, configura un proxy para `/api/rick/` en el alojamiento.

## Prueba la API y sigue la petición

```powershell
curl.exe -i http://localhost:8003/api/rick/characters/
```

Con acceso a Internet desde Django, espera HTTP 200 y un objeto JSON con `results`. Cada entrada incluye `id`, `name`, `image`, `status` y `species`. Si la consulta externa falla, el backend devuelve 502 con un campo `error`.

1. Abre **Red** y recarga la página React.
2. Inspecciona la respuesta de `/api/rick/characters/` y elige un elemento de `results`.
3. Ubica la tarjeta correspondiente y sigue en `App.jsx` cómo se usa el ID como clave y se muestran los demás campos.

**Práctica.** Detén Django y recarga la interfaz para observar el fallo de conexión. Explica por qué este caso es diferente de recibir una respuesta 502 del backend. Como ampliación, utiliza los metadatos de paginación para diseñar botones de página anterior y siguiente.
