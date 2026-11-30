from decimal import Decimal
from uuid import uuid4

import requests
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .models import Order
from .services import ApiError, api_base_url, read_response


def update_cart(request, cart):
    request.session["cart"] = cart
    request.session["checkout_key"] = str(uuid4())


@require_POST
def add_to_cart(request, product_id):
    if request.session.get("checkout_pending"):
        messages.error(request, "Retry the pending order request before changing your cart.")
        return redirect("cart")
    cart = request.session.get("cart", {})
    key = str(product_id)
    if key not in cart and len(cart) >= 100:
        messages.error(request, "Your cart can contain up to 100 different products.")
    elif cart.get(key, 0) >= 1000:
        messages.error(request, "The maximum quantity per product is 1000.")
    else:
        cart[key] = cart.get(key, 0) + 1
        update_cart(request, cart)
        messages.success(request, "Product added to cart.")
    return redirect("cart")


@never_cache
@require_GET
def show_cart(request):
    cart = request.session.get("cart", {})
    context = {
        "lines": [],
        "total": Decimal("0"),
        "can_checkout": bool(cart),
        "retry_checkout": bool(cart and request.session.get("checkout_pending")),
        "checkout_key": request.session.get("checkout_key", ""),
    }
    if cart:
        url = f"{api_base_url(request)}/products/"
        try:
            response = requests.get(url, headers={"Accept": "application/json"}, timeout=5)
            products = read_response(response)
        except (requests.RequestException, ApiError):
            context["errors"] = {"detail": ["The catalog could not be loaded. Try again."]}
            context["can_checkout"] = False
            return render(request, "core/cart.html", context, status=502)

        catalog = {str(product["id"]): product for product in products}
        for product_id, quantity in cart.items():
            product = catalog.get(product_id)
            available = product is not None and product["stock"] >= quantity
            subtotal = Decimal(product["price"]) * quantity if product else Decimal("0")
            context["total"] += subtotal
            context["lines"].append({
                "id": product_id, "quantity": quantity, "product": product,
                "available": available, "subtotal": subtotal,
            })
            if not available:
                context["can_checkout"] = False

    return render(request, "core/cart.html", context)


@require_POST
def edit_cart(request, product_id):
    if request.session.get("checkout_pending"):
        messages.error(request, "Retry the pending order request before changing your cart.")
        return redirect("cart")
    cart = request.session.get("cart", {})
    key = str(product_id)
    if key not in cart:
        return redirect("cart")
    try:
        quantity = 0 if request.POST.get("action") == "remove" else int(request.POST.get("quantity", ""))
        if not 0 <= quantity <= 1000:
            raise ValueError
    except ValueError:
        messages.error(request, "Enter a quantity between 0 and 1000.")
        return redirect("cart")
    if quantity == 0:
        del cart[key]
        update_cart(request, cart)
    elif quantity != cart[key]:
        cart[key] = quantity
        update_cart(request, cart)
    return redirect("cart")


@require_POST
def submit_cart(request):
    cart = request.session.get("cart", {})
    if not cart:
        return redirect("order-requests")
    checkout_key = request.session.get("checkout_key")
    if not checkout_key or request.POST.get("checkout_key") != checkout_key:
        messages.error(request, "The cart changed. Review it before submitting.")
        return redirect("cart")

    items = []
    for product_id, quantity in cart.items():
        items.append({"product_id": int(product_id), "quantity": quantity})
    url = f"{api_base_url(request)}/orders/"
    headers = {"Accept": "application/json", "Idempotency-Key": checkout_key}
    # Keep the same cart and key when the API may have committed the order.
    try:
        response = requests.post(url, json={"items": items}, headers=headers, timeout=5)
        report = read_response(response)
    except requests.RequestException:
        request.session["checkout_pending"] = True
        messages.error(request, "The order service did not respond. Try submitting the same cart again.")
        return redirect("cart")
    except ApiError as error:
        if error.status == 502:
            request.session["checkout_pending"] = True
            messages.error(request, "Could not confirm the order. Try submitting the same cart again.")
        else:
            request.session.pop("checkout_pending", None)
            for feedback in error.detail.values():
                messages.error(request, " ".join(feedback))
        return redirect("cart")

    code = report["tracking_code"]
    codes = request.session.get("order_codes", [])
    if code not in codes:
        request.session["order_codes"] = [*codes, code]
    request.session.pop("cart", None)
    request.session.pop("checkout_key", None)
    request.session.pop("checkout_pending", None)
    messages.success(request, "Order request submitted. Keep your tracking code.")
    return redirect("order-request-detail", tracking_code=code)


@never_cache
@require_GET
def order_requests(request):
    orders = Order.objects.select_related("receipt").order_by("-id")
    if not request.user.is_staff:
        orders = orders.filter(tracking_code__in=request.session.get("order_codes", []))
    return render(request, "core/order_requests.html", {"orders": orders})


@never_cache
@require_GET
def order_request_detail(request, tracking_code):
    if not request.user.is_staff and str(tracking_code) not in request.session.get("order_codes", []):
        raise Http404
    url = f"{api_base_url(request)}/orders/{tracking_code}/"
    try:
        response = requests.get(url, headers={"Accept": "application/json"}, timeout=5)
        report = read_response(response)
    except requests.RequestException:
        report = None
        errors = {"detail": ["The tracking API could not be reached."]}
        status = 502
    except ApiError as error:
        report, errors, status = None, error.detail, error.status
    else:
        errors, status = {}, 200
    return render(request, "core/order_request_detail.html", {
        "report": report, "errors": errors,
    }, status=status)
