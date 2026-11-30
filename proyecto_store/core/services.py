import requests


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
