import requests
from django.conf import settings


class ApiError(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def call_api(method, route, data=None):
    # The site calls its own API. The browser never talks to the database.
    url = f"{settings.STORE_API_URL}/{route}"
    try:
        response = requests.request(
            method, url, json=data, headers={"Accept": "application/json"}, timeout=5
        )
        if response.status_code == 204:
            return None
        payload = response.json()
        if response.status_code in (400, 404, 409):
            raise ApiError(response.status_code, payload)
        response.raise_for_status()
        return payload
    except (requests.RequestException, ValueError) as error:
        raise ApiError(502, {"detail": "The product API could not be reached."}) from error
