from urllib.parse import urlsplit

import requests
from django.conf import settings


def api_base_url(request):
    if settings.STORE_API_URL:
        return settings.STORE_API_URL

    # Call the local listener on its actual port, regardless of the browser Host.
    port = int(request.META.get("SERVER_PORT", 8008))
    return f"http://127.0.0.1:{port}/api/v1"


def browser_image_url(request, image_url):
    if not image_url or settings.STORE_API_URL:
        return image_url

    # The local API call uses loopback, but the image loads in the user's browser.
    image = urlsplit(image_url)
    api = urlsplit(api_base_url(request))
    if (image.scheme, image.netloc) != (api.scheme, api.netloc):
        return image_url
    return image._replace(scheme=request.scheme, netloc=request.get_host()).geturl()


class ApiError(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status
        if not isinstance(detail, dict):
            detail = {"detail": detail}
        self.detail = {
            field: value if isinstance(value, list) else [str(value)]
            for field, value in detail.items()
        }


def read_response(response):
    # A successful DELETE returns no JSON body.
    try:
        if response.status_code == 204:
            return None
        payload = response.json()
        if response.status_code in (400, 404, 409):
            raise ApiError(response.status_code, payload)
        response.raise_for_status()
        return payload
    except (requests.RequestException, ValueError) as error:
        raise ApiError(502, {"detail": "The product API could not be reached."}) from error
