# Sistema Comunidad

| Carpeta | Función |
| --- | --- |
| `sistema_a` | Django, registro de accesos vehiculares en el puerto 8000 |
| `sistema_b` | Django, padrón de viviendas y vehículos en el puerto 8001 |
| `frontend_a` | React, control de acceso conectado a A |
| `frontend_b` | React, CRUD de viviendas conectado a B |

Desde la raíz del repositorio, con `venv` preparado:

```powershell
python -m pip install -r sistema_comunidad/sistema_a/requirements.txt -r sistema_comunidad/sistema_b/requirements.txt
python sistema_comunidad/sistema_a/manage.py migrate
python sistema_comunidad/sistema_b/manage.py migrate
```

Ejecuta cada backend en una terminal distinta:

```powershell
python sistema_comunidad/sistema_a/manage.py runserver 8000
python sistema_comunidad/sistema_b/manage.py runserver 8001
```

Desde otra terminal, inicia el frontend de viviendas:

```powershell
cd sistema_comunidad/frontend_b
npm install
npm run dev
```

Abre la URL que indique Vite. Para el frontend de accesos, repite desde `sistema_comunidad/frontend_a` y revisa los requisitos de CORS y CSRF de A.

B administra viviendas en `/comunidad/` y ofrece `/api/v2/viviendas/`. A registra accesos y consulta la patente en `GET /api/v1/vehicles/<patente>/` de B. El [taller de API REST](../_www/docs/inicio.md) enseña el patrón proveedor y cliente con un catálogo de juegos.
