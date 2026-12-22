"""Shared helpers — ported from portionbridge/server/utils/."""
import hashlib
import re
import secrets
from decimal import Decimal

from django.utils import timezone

PASSWORD_RULES = {
    'MIN_LENGTH': 8,
    'MAX_LENGTH': 64,
}

_COMMON_PASSWORDS = {
    'password', 'password1', 'password123', '12345678', '123456789', 'qwerty123',
    'letmein', 'welcome1', 'admin123', 'iloveyou', 'monkey123', 'dragon123',
    'football', 'baseball', 'abc12345', 'passw0rd', 'p@ssw0rd', 'portion123',
}


def validate_password_policy(password):
    """Returns (valid: bool, message: str). Mirrors the Node validator."""
    if not password or not isinstance(password, str):
        return False, 'Password is required.'
    if password != password.strip():
        return False, 'Password must not contain leading or trailing spaces.'
    if len(password) < PASSWORD_RULES['MIN_LENGTH']:
        return False, f"Password must be at least {PASSWORD_RULES['MIN_LENGTH']} characters long."
    if len(password) > PASSWORD_RULES['MAX_LENGTH']:
        return False, f"Password must not exceed {PASSWORD_RULES['MAX_LENGTH']} characters."
    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter.'
    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter.'
    if not re.search(r'[0-9]', password):
        return False, 'Password must contain at least one number.'
    if password.lower() in _COMMON_PASSWORDS:
        return False, 'This password is too common and easily guessed. Please choose a stronger password.'
    return True, ''


def generate_opaque_token(nbytes=32):
    return secrets.token_hex(nbytes)


def hash_token(raw_token):
    return hashlib.sha256(raw_token.encode()).hexdigest()


def client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()[:45]
    return (request.META.get('REMOTE_ADDR') or '')[:45]


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km."""
    from math import asin, cos, radians, sin, sqrt
    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


def to_milli(value):
    """Decimal quantity -> integer milli-units (DECIMAL(12,3) scale)."""
    return int((Decimal(str(value)) * 1000).to_integral_value())


def from_milli(value):
    return Decimal(value) / 1000


def now():
    return timezone.now()
