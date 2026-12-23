"""
Standardized JSON API response helpers matching the original PortionBridge API contract.
"""
import json
from django.http import JsonResponse


def ok(data=None, message="Success", status=200, meta=None):
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    if meta is not None:
        payload["meta"] = meta
    return JsonResponse(payload, status=status)


def created(data=None, message="Created successfully"):
    return ok(data=data, message=message, status=201)


def fail(message="An error occurred", status=400, code=None, errors=None):
    payload = {"success": False, "message": message}
    if code:
        payload["code"] = code
    if errors is not None:
        payload["errors"] = errors
    return JsonResponse(payload, status=status)


def parse_json_body(request):
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode("utf-8"))
    except Exception:
        return {}


def get_pagination(request, default_limit=20, max_limit=100):
    try:
        page = max(1, int(request.GET.get("page", 1)))
    except (ValueError, TypeError):
        page = 1
    try:
        limit = min(max_limit, max(1, int(request.GET.get("limit", default_limit))))
    except (ValueError, TypeError):
        limit = default_limit
    offset = (page - 1) * limit
    return page, limit, offset


def get_client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "127.0.0.1")
