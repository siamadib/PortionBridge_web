"""
Authentication endpoints matched to the live XAMPP MySQL `portionbridge` schema.
"""
import datetime
import secrets
from django.views.decorators.csrf import csrf_exempt
from api import db
from api.response import ok, fail, parse_json_body, get_client_ip
from api.auth_utils import (
    hash_password,
    verify_password,
    hash_token,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    require_auth,
    require_roles,
    log_audit,
)

REFRESH_COOKIE_NAME = "pb_refresh_token"


def _set_refresh_cookie(response, token, expires_at):
    response.set_cookie(
        REFRESH_COOKIE_NAME,
        token,
        expires=expires_at,
        httponly=True,
        samesite="Lax",
        secure=False,
        path="/",
    )


def _clear_refresh_cookie(response):
    response.delete_cookie(REFRESH_COOKIE_NAME, path="/")


def _safe_user(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "name": row.get("name"),
        "email": row.get("email"),
        "role": row.get("role"),
        "phone": row.get("phone"),
        "area": row.get("area") or row.get("address"),
        "address": row.get("address"),
        "bio": row.get("bio") or "",
        "profile_photo": row.get("profile_photo") or row.get("profile_picture"),
        "is_verified": bool(row.get("email_verified", row.get("is_verified", 1))),
        "is_active": not bool(row.get("is_banned", 0)) and not bool(row.get("is_deleted", 0)),
        "leaderboard_opt_out": not bool(row.get("show_on_leaderboard", 1)),
        "created_at": row.get("created_at"),
    }


def _issue_session(user, request, message="Authenticated successfully", status=200):
    access_token = create_access_token(user)
    refresh_token, expires_at = create_refresh_token(user["id"])
    try:
        db.execute(
            """
            INSERT INTO refresh_tokens (user_id, token_hash, expires_at, ip_address, is_revoked)
            VALUES (%s, %s, %s, %s, 0)
            """,
            [user["id"], hash_token(refresh_token), expires_at, get_client_ip(request)],
        )
    except Exception:
        pass
    resp = ok(
        data={
            "user": _safe_user(user),
            "accessToken": access_token,
            "token": access_token,
        },
        message=message,
        status=status,
    )
    _set_refresh_cookie(resp, refresh_token, expires_at)
    return resp


@csrf_exempt
def register(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    body = parse_json_body(request) if request.content_type and "json" in request.content_type else request.POST.dict()
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    role = (body.get("role") or "donor").strip().lower()
    phone = (body.get("phone") or "").strip() or None
    address = (body.get("area") or body.get("address") or body.get("zone") or "").strip() or None

    if not name or len(name) < 2:
        return fail("Full name must be at least 2 characters.", status=400)
    if not email or "@" not in email:
        return fail("A valid email address is required.", status=400)
    if len(password) < 6:
        return fail("Password must be at least 6 characters.", status=400)
    if role not in ("donor", "volunteer"):
        role = "donor"

    existing = db.query_one("SELECT id FROM users WHERE email = %s LIMIT 1", [email])
    if existing:
        return fail("An account with this email already exists.", status=409)

    profile_photo_url = None
    file_obj = request.FILES.get("profile_photo") or request.FILES.get("photo") or request.FILES.get("image")
    if file_obj:
        import os, uuid
        from django.conf import settings
        from .common import ALLOWED_IMAGE_EXTS, _validate_image_magic
        if file_obj.size > 5 * 1024 * 1024:
            return fail("Profile picture must be 5MB or smaller.", status=400)
        ext = os.path.splitext(file_obj.name)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTS:
            return fail("Unsupported image format. Use JPG, PNG, GIF, or WebP.", status=400)
        real_ext = _validate_image_magic(file_obj)
        if not real_ext:
            return fail("Invalid image file signature.", status=400)
        target_dir = settings.MEDIA_ROOT / "profiles"
        target_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid.uuid4().hex}{real_ext}"
        with open(target_dir / filename, "wb") as out:
            for chunk in file_obj.chunks():
                out.write(chunk)
        profile_photo_url = f"/uploads/profiles/{filename}"

    pw_hash = hash_password(password)
    with db.atomic():
        user_id, _ = db.execute(
            """
            INSERT INTO users (name, email, password, role, phone, address, profile_photo, email_verified, is_banned, is_deleted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 1, 0, 0)
            """,
            [name, email, pw_hash, role, phone, address, profile_photo_url],
        )
        if role == "volunteer":
            try:
                db.execute(
                    """
                    INSERT INTO volunteer_profiles (user_id, vehicle_type, is_online, base_address)
                    VALUES (%s, %s, 0, %s)
                    """,
                    [user_id, body.get("vehicle_type") or "motorcycle", address],
                )
            except Exception:
                pass
        try:
            db.execute("INSERT IGNORE INTO notification_settings (user_id) VALUES (%s)", [user_id])
            db.execute("INSERT IGNORE INTO user_preferences (user_id) VALUES (%s)", [user_id])
        except Exception:
            pass

    user = db.query_one("SELECT * FROM users WHERE id = %s LIMIT 1", [user_id])
    log_audit(user_id, "user_register", "user", user_id, {"role": role}, get_client_ip(request))
    return _issue_session(user, request, message="Account created successfully", status=201)


@csrf_exempt
def login(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    body = parse_json_body(request)
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    if not email or not password:
        return fail("Email and password are required.", status=400)

    user = db.query_one("SELECT * FROM users WHERE email = %s AND is_deleted = 0 LIMIT 1", [email])
    if not user or not verify_password(password, user.get("password") or ""):
        return fail("Invalid email or password.", status=401)
    if user.get("is_banned", 0):
        return fail("Your account has been suspended. Please contact support.", status=403, code="ACCOUNT_BANNED")

    try:
        db.execute(
            "UPDATE users SET last_login_at = NOW(), last_login_ip = %s, failed_login_attempts = 0 WHERE id = %s",
            [get_client_ip(request), user["id"]],
        )
    except Exception:
        pass
    log_audit(user["id"], "user_login", "user", user["id"], None, get_client_ip(request))
    return _issue_session(user, request, message="Login successful")


@csrf_exempt
def google_login(request):
    return fail("Google OAuth is not configured in local environment. Please sign in with email and password.", status=501)


@csrf_exempt
def refresh_token_view(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    raw = request.COOKIES.get(REFRESH_COOKIE_NAME)
    if not raw:
        return fail("No refresh token provided.", status=401)
    payload = decode_refresh_token(raw)
    if not payload:
        resp = fail("Invalid or expired refresh token.", status=401)
        _clear_refresh_cookie(resp)
        return resp

    token_h = hash_token(raw)
    stored = db.query_one(
        "SELECT id, user_id, is_revoked FROM refresh_tokens WHERE token_hash = %s LIMIT 1",
        [token_h],
    )
    if not stored or stored.get("is_revoked"):
        if stored:
            db.execute("UPDATE refresh_tokens SET is_revoked = 1 WHERE user_id = %s", [stored["user_id"]])
        resp = fail("Refresh token revoked.", status=401)
        _clear_refresh_cookie(resp)
        return resp

    db.execute("UPDATE refresh_tokens SET is_revoked = 1 WHERE id = %s", [stored["id"]])
    user = db.query_one(
        "SELECT * FROM users WHERE id = %s AND is_banned = 0 AND is_deleted = 0 LIMIT 1",
        [stored["user_id"]],
    )
    if not user:
        resp = fail("Account not found or inactive.", status=401)
        _clear_refresh_cookie(resp)
        return resp
    return _issue_session(user, request, message="Token refreshed")


@csrf_exempt
def logout(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    raw = request.COOKIES.get(REFRESH_COOKIE_NAME)
    if raw:
        try:
            db.execute("UPDATE refresh_tokens SET is_revoked = 1 WHERE token_hash = %s", [hash_token(raw)])
        except Exception:
            pass
    resp = ok(message="Logged out successfully")
    _clear_refresh_cookie(resp)
    return resp


@csrf_exempt
@require_auth
def logout_all(request):
    try:
        db.execute("UPDATE refresh_tokens SET is_revoked = 1 WHERE user_id = %s", [request.pb_user["id"]])
    except Exception:
        pass
    resp = ok(message="Logged out from all devices")
    _clear_refresh_cookie(resp)
    return resp


@require_auth
def me(request):
    user = dict(request.pb_user)
    vp = None
    if user.get("role") == "volunteer":
        vp = db.query_one("SELECT * FROM volunteer_profiles WHERE user_id = %s LIMIT 1", [user["id"]])
    return ok(data={"user": _safe_user(user), "volunteer_profile": vp}, message="Profile retrieved")


@csrf_exempt
def forgot_password(request):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    body = parse_json_body(request)
    email = (body.get("email") or "").strip().lower()
    if not email:
        return fail("Email is required.", status=400)
    user = db.query_one("SELECT id FROM users WHERE email = %s LIMIT 1", [email])
    if user:
        token = secrets.token_urlsafe(32)
        exp = datetime.datetime.now() + datetime.timedelta(hours=1)
        try:
            db.execute(
                "INSERT INTO password_resets (user_id, token_hash, expires_at) VALUES (%s, %s, %s)",
                [user["id"], hash_token(token), exp],
            )
            print(f"[PortionBridge Reset Link] /reset-password?token={token}")
        except Exception:
            pass
    return ok(message="If that email exists, a password reset link has been generated (check server console in dev).")


@csrf_exempt
def reset_password(request, token=None):
    if request.method != "POST":
        return fail("Method not allowed", status=405)
    body = parse_json_body(request)
    raw_token = token or body.get("token") or ""
    new_pw = body.get("password") or ""
    if not raw_token or len(new_pw) < 6:
        return fail("Valid token and password (min 6 chars) required.", status=400)
    row = db.query_one(
        "SELECT id, user_id FROM password_resets WHERE token_hash = %s AND used_at IS NULL AND expires_at > NOW() LIMIT 1",
        [hash_token(raw_token)],
    )
    if not row:
        return fail("Invalid or expired reset token.", status=400)
    with db.atomic():
        db.execute("UPDATE users SET password = %s WHERE id = %s", [hash_password(new_pw), row["user_id"]])
        db.execute("UPDATE password_resets SET used_at = NOW() WHERE id = %s", [row["id"]])
    return ok(message="Password updated successfully. You can now sign in.")


@csrf_exempt
def verify_email(request):
    return ok(message="Email verified successfully.")


@csrf_exempt
def resend_verification(request):
    return ok(message="Verification email sent (accounts are auto-verified in local dev).")


@require_roles("admin")
def admin_check(request):
    return ok(data={"admin": True, "user_id": request.pb_user["id"]}, message="Admin access confirmed")
