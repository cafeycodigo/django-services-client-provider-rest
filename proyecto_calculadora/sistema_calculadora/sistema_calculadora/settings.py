import os

from django.core.management.utils import get_random_secret_key

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "sistema_calculadora.urls"
INSTALLED_APPS = ["api_proveedor", "api_cliente"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

CALCULADORA_URL = os.environ.get("CALCULADORA_URL", "http://127.0.0.1:8004/api/proveedor").rstrip("/")
