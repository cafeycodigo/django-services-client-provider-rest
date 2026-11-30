import requests
from django.conf import settings


class ErrorProveedor(Exception):
    def __init__(self, estado, detalle):
        super().__init__(detalle)
        self.estado = estado
        self.detalle = detalle


def vehiculos(metodo, identificador=None, datos=None):
    ruta = "vehiculos/" if identificador is None else f"vehiculos/{identificador}/"
    try:
        respuesta = requests.request(
            metodo, f"{settings.PROVEEDOR_URL}/{ruta}", json=datos, timeout=5
        )
        if respuesta.status_code == 204:
            return None
        if respuesta.status_code == 404:
            raise ErrorProveedor(404, "Vehículo no encontrado.")
        if respuesta.status_code == 400:
            raise ErrorProveedor(400, respuesta.json())
        respuesta.raise_for_status()
        return respuesta.json()
    except (requests.RequestException, ValueError) as error:
        raise ErrorProveedor(502, "No se pudo consultar al proveedor.") from error
