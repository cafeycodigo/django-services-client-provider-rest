# Proyecto Calculadora

## Qué puedes hacer

Ingresa dos números en React, selecciona una operación y consulta el resultado. También puedes probar el cliente HTTP por separado para observar una llamada Django a Django.

| Archivo | Responsabilidad |
| --- | --- |
| `sistema_calculadora/api_proveedor/views.py` | Lee los números, calcula y devuelve una respuesta JSON. |
| `sistema_calculadora/api_cliente/views.py` | Reenvía los parámetros con `requests` al proveedor. |
| `front_calculadora/src/services/APIServiceCalculadora.js` | Construye la URL y consulta al proveedor desde React. |
| `front_calculadora/vite.config.js` | Reenvía la ruta del navegador a Django durante el desarrollo. |

## Arranque local

El backend independiente conserva `/api/proveedor/` (proveedor) y `/api/cliente/` (cliente HTTP). React consulta al proveedor mediante el proxy de Vite. El backend no requiere base de datos.

Desde la raíz, con el entorno virtual preparado:

```powershell
python -m pip install -r proyecto_calculadora/sistema_calculadora/requirements.txt
python proyecto_calculadora/sistema_calculadora/manage.py runserver 8004
```

En otra terminal:

```powershell
cd proyecto_calculadora/front_calculadora
npm install
npm run dev
```

Para probar el cliente HTTP:

```powershell
curl.exe 'http://localhost:8004/api/cliente/suma/?numero_1=10&numero_2=5'
```

El cliente apunta al proveedor del puerto 8004 por defecto. Puedes indicar otro proveedor con la variable de entorno `CALCULADORA_URL`. Si sirves el frontend estático, configura un proxy para `/api/proveedor/` hacia Django.

## Contrato y ejemplos

Las cuatro operaciones son `suma`, `resta`, `multiplicacion` y `division`. Para GET, envía `numero_1` y `numero_2` en la URL.

```powershell
curl.exe -i 'http://localhost:8004/api/proveedor/suma/?numero_1=10&numero_2=5'
curl.exe -i 'http://localhost:8004/api/cliente/suma/?numero_1=10&numero_2=5'
curl.exe -i 'http://localhost:8004/api/proveedor/division/?numero_1=10&numero_2=0'
```

Las dos sumas devuelven HTTP 200 y un JSON con `operacion` igual a `suma` y `resultado` igual a 15. La división por cero devuelve 400. El proveedor también recibe POST JSON para las operaciones. El cliente usa GET.

```powershell
curl.exe -i --json '{"numero_1":10,"numero_2":5}' http://localhost:8004/api/proveedor/suma/
```

## Practica con dos procesos

Mantén el proveedor encendido en 8004. Desde la raíz, abre otra terminal y ejecuta un segundo proceso:

```powershell
$env:CALCULADORA_URL = 'http://127.0.0.1:8004/api/proveedor'
python proyecto_calculadora/sistema_calculadora/manage.py runserver 8005
```

Consulta `http://localhost:8005/api/cliente/suma/?numero_1=10&numero_2=5`. Comprueba que 8005 recibe la solicitud inicial y 8004 registra la consulta del cliente. Detén el proveedor y repite la petición a 8005. Espera HTTP 502 y explica qué tramo dejó de funcionar.
