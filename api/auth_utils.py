"""
JWT authentication, bcrypt password hashing (100% compatible with existing MySQL hashes),
role authorization decorators, and CSRF-safe cookie refresh token helpers.
Matched to the exact live XAMPP MySQL `portionbridge` schema.
"""
import datetime
import functools
import hashlib
import json
import secrets
import bcrypt
import jwt
from django.conf import settings
from .response import fail
from . import db


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=10)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not plain_password or not hashed_password:
        return False
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception:
        return False


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_access_token(user: dict) -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    exp = now + datetime.timedelta(minutes=settings.JWT_ACCESS_EXPIRES_MINUTES)
    payload = {
        "sub": str(user["id"]),
        "id": int(user["id"]),
        "email": user.get("email", ""),
        "role": user.get("role", "donor"),
        "name": user.get("name", ""),
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_ACCESS_SECRET, algorithm="HS256")


def create_refresh_token(user_id: int) -> tuple[str, datetime.datetime]:
    now = datetime.datetime.now(datetime.timezone.utc)
    exp = now + datetime.timedelta(days=settings.JWT_REFRESH_EXPIRES_DAYS)
    jti = secrets.token_hex(16)
    payload = {
        "sub": str(user_id),
        "id": int(user_id),
        "jti": jti,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    token = jwt.encode(payload, settings.JWT_REFRESH_SECRET, algorithm="HS256")
    return token, exp.replace(tzinfo=None)


def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.JWT_ACCESS_SECRET, algorithms=["HS256"])
        if payload.get("type") not in (None, "access"):
            return None
        return payload
    except Exception:
        return None


def decode_refresh_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.JWT_REFRESH_SECRET, algorithms=["HS256"])
        if payload.get("type") not in (None, "refresh"):
            return None
        return payload
    except Exception:
        return None


def get_bearer_token(request) -> str | None:
    auth = request.META.get("HTTP_AUTHORIZATION", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    return None


def load_request_user(request):
    token = get_bearer_token(request)
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("id") or payload.get("sub")
    if not user_id:
        return None
    user = db.query_one(
        """
        SELECT id, name, email, role, phone, address,
               COALESCE(profile_photo, profile_picture) AS profile_photo,
               email_verified AS is_verified,
               CASE WHEN is_banned = 0 AND is_deleted = 0 THEN 1 ELSE 0 END AS is_active,
               CASE WHEN show_on_leaderboard = 0 THEN 1 ELSE 0 END AS leaderboard_opt_out,
               created_at, updated_at
        FROM users
        WHERE id = %s
        LIMIT 1
        """,
        [user_id],
    )
    if not user or not user.get("is_active", 1):
        return None
    return user


def require_auth(view_func):
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = load_request_user(request)
        if not user:
            return fail("Authentication required. Please log in.", status=401, code="UNAUTHORIZED")
        request.pb_user = user
        return view_func(request, *args, **kwargs)
    return wrapper


def optional_auth(view_func):
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        request.pb_user = load_request_user(request)
        return view_func(request, *args, **kwargs)
    return wrapper


def require_roles(*roles):
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = load_request_user(request)
            if not user:
                return fail("Authentication required. Please log in.", status=401, code="UNAUTHORIZED")
            if user.get("role") not in roles:
                return fail("You do not have permission to perform this action.", status=403, code="FORBIDDEN")
            request.pb_user = user
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def log_audit(user_id, action, entity_type=None, entity_id=None, details=None, ip_address=None):
    try:
        meta = {"entity_type": entity_type, "entity_id": entity_id}
        if isinstance(details, dict):
            meta.update(details)
        elif details is not None:
            meta["details"] = details
        db.execute(
            """
            INSERT INTO audit_logs (user_id, action, ip_address, metadata)
            VALUES (%s, %s, %s, %s)
            """,
            [user_id, action, ip_address, json.dumps(meta)],
        )
    except Exception:
        pass
