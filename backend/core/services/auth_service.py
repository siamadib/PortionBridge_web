"""Authentication service — ported from portionbridge/server/services/auth.service.js.

Session-based auth (Django sessions) replaces the JWT access/refresh pair —
the frontend is server-rendered so cookies+CSRF are the correct mechanism.
"""
from datetime import timedelta

from django.contrib.auth import login as django_login, logout as django_logout
from django.db import transaction
from django.utils import timezone

from .. import constants as C
from ..models import (
    AuditLogs, EmailVerifications, PasswordHistory, PasswordResets,
    User, VolunteerProfiles,
)
from ..utils import (
    client_ip, generate_opaque_token, hash_token, validate_password_policy,
)


class AuthError(Exception):
    def __init__(self, message, status=400, code=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code


def _audit(action, request=None, user=None, metadata=None):
    try:
        AuditLogs.objects.create(
            user=user,
            action=action,
            ip_address=client_ip(request) if request else None,
            user_agent=(request.META.get('HTTP_USER_AGENT') or '')[:255] if request else None,
            metadata=str(metadata)[:5000] if metadata else None,
        )
    except Exception:
        pass


def _add_password_history(user, hashed):
    PasswordHistory.objects.create(user=user, password_hash=hashed)
    # keep only last N
    ids = list(
        PasswordHistory.objects.filter(user=user)
        .order_by('-created_at').values_list('id', flat=True)[C.AUTH['PASSWORD_HISTORY_LIMIT']:]
    )
    if ids:
        PasswordHistory.objects.filter(id__in=ids).delete()


def register(request, name, email, password, role, phone=None, address=None):
    email = (email or '').strip().lower()
    if User.objects.filter(email=email).exists():
        raise AuthError('An account with this email already exists.', 409)
    if role not in C.PUBLIC_REGISTERABLE_ROLES:
        raise AuthError('Invalid role selected.')

    ok, msg = validate_password_policy(password)
    if not ok:
        raise AuthError(msg)

    with transaction.atomic():
        user = User.objects.create_user(
            email=email,
            password=password,  # User.set_password stores bcrypt $2b$
            name=name.strip(),
            role=role,
            phone=phone or None,
            address=address or None,
            email_verified=False,
            phone_verified=True,  # dev convenience — no OTP system exists
            provider=None,
        )
        _add_password_history(user, user.password)
        if role == 'volunteer':
            VolunteerProfiles.objects.create(user=user, total_pickups=0, is_online=0)

        raw_token = generate_opaque_token(32)
        EmailVerifications.objects.create(
            user=user,
            token_hash=hash_token(raw_token),
            expires_at=timezone.now() + timedelta(hours=C.AUTH['EMAIL_VERIFICATION_EXPIRES_HOURS']),
            is_used=0,
        )

    _audit('register', request, user, {'email': email, 'role': role})
    return user, raw_token


def verify_email(token):
    token_hash = hash_token(token)
    record = (
        EmailVerifications.objects.select_related('user')
        .filter(token_hash=token_hash, is_used=0)
        .first()
    )
    if not record or record.expires_at < timezone.now():
        raise AuthError('Invalid or expired verification link.', 400)
    user = record.user
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    record.is_used = 1
    record.save(update_fields=['is_used'])
    _audit('email_verified', user=user)
    return user


def resend_verification(email):
    email = (email or '').strip().lower()
    user = User.objects.filter(email=email, is_deleted=0).first()
    # Generic response regardless (same as Node implementation)
    if not user:
        return None
    if user.email_verified:
        return user
    raw_token = generate_opaque_token(32)
    EmailVerifications.objects.create(
        user=user,
        token_hash=hash_token(raw_token),
        expires_at=timezone.now() + timedelta(hours=C.AUTH['EMAIL_VERIFICATION_EXPIRES_HOURS']),
        is_used=0,
    )
    _audit('email_verification_resent', user=user)
    return raw_token


def login_user(request, email, password, role=None):
    email = (email or '').strip().lower()
    user = User.objects.filter(email=email, is_deleted=0).first()

    if not user or (role and user.role != role):
        _audit('login_failed', request, None, {'email': email, 'reason': 'no_such_account'})
        raise AuthError('Invalid email or password.', 401)

    if user.is_banned:
        _audit('login_failed', request, user, {'reason': 'banned'})
        raise AuthError('Your account has been banned. Contact support for assistance.', 403, 'ACCOUNT_BANNED')

    now = timezone.now()
    if user.lock_until and user.lock_until > now:
        minutes_left = max(1, int((user.lock_until - now).total_seconds() // 60) + 1)
        _audit('login_failed', request, user, {'reason': 'account_locked'})
        raise AuthError(
            f'Account temporarily locked due to repeated failed login attempts. Try again in {minutes_left} minute(s).',
            403,
        )

    if not user.check_password(password):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        just_locked = False
        if user.failed_login_attempts >= C.AUTH['ACCOUNT_LOCK_MAX_ATTEMPTS']:
            user.lock_until = now + timedelta(minutes=C.AUTH['ACCOUNT_LOCK_DURATION_MINUTES'])
            user.failed_login_attempts = 0
            just_locked = True
        user.save(update_fields=['failed_login_attempts', 'lock_until'])
        _audit('login_failed', request, user, {'reason': 'bad_password', 'attempts': user.failed_login_attempts})
        if just_locked:
            _audit('account_locked', request, user, {})
            raise AuthError(
                f"Too many failed login attempts. Your account has been locked for {C.AUTH['ACCOUNT_LOCK_DURATION_MINUTES']} minutes.",
                403,
            )
        raise AuthError('Invalid email or password.', 401)

    if not user.email_verified:
        raise AuthError(
            'Please verify your email address before logging in. Check your inbox for the verification link.',
            403, 'EMAIL_NOT_VERIFIED',
        )

    user.failed_login_attempts = 0
    user.lock_until = None
    user.last_login = now
    user.last_login_ip = client_ip(request)
    user.last_user_agent = (request.META.get('HTTP_USER_AGENT') or '')[:255]
    user.save(update_fields=['failed_login_attempts', 'lock_until', 'last_login',
                             'last_login_ip', 'last_user_agent'])

    django_login(request, user)
    _audit('login_success', request, user)
    return user


def logout_user(request):
    if request.user.is_authenticated:
        _audit('logout', request, request.user)
    django_logout(request)


def forgot_password(request, email):
    """Always returns silently — same generic-message behavior as Node."""
    email = (email or '').strip().lower()
    user = User.objects.filter(email=email, is_deleted=0).first()
    if user:
        PasswordResets.objects.filter(user=user, is_used=0).update(is_used=1)
        raw_token = generate_opaque_token(32)
        PasswordResets.objects.create(
            user=user,
            token=hash_token(raw_token),
            expires_at=timezone.now() + timedelta(minutes=C.AUTH['RESET_TOKEN_EXPIRES_MINUTES']),
            is_used=0,
        )
        _audit('password_reset_requested', request, user)
        return raw_token
    return None


def reset_password(request, token, new_password):
    ok, msg = validate_password_policy(new_password)
    if not ok:
        raise AuthError(msg)

    record = PasswordResets.objects.select_related('user').filter(
        token=hash_token(token), is_used=0
    ).first()
    if not record or record.expires_at < timezone.now():
        raise AuthError('Invalid or expired password reset token.', 400)

    user = record.user
    # password reuse prevention: last N hashes
    recent = list(
        PasswordHistory.objects.filter(user=user)
        .order_by('-created_at').values_list('password_hash', flat=True)[:C.AUTH['PASSWORD_HISTORY_LIMIT']]
    )
    import bcrypt
    for old in recent:
        try:
            if bcrypt.checkpw(new_password.encode(), old.encode()):
                raise AuthError('You cannot reuse any of your last 5 passwords.', 400)
        except AuthError:
            raise
        except Exception:
            pass

    with transaction.atomic():
        user.set_password(new_password)
        user.save(update_fields=['password'])
        _add_password_history(user, user.password)
        record.is_used = 1
        record.save(update_fields=['is_used'])
        # revoke all sessions
        from django.contrib.sessions.models import Session
        for sess in Session.objects.iterator():
            try:
                data = sess.get_decoded()
                if str(data.get('_auth_user_id')) == str(user.id):
                    sess.delete()
            except Exception:
                pass
    _audit('password_reset_success', request, user)
    return user


def change_password(user, current_password, new_password):
    """Change password for an authenticated user. Returns (ok, error_message)."""
    if not user.check_password(current_password):
        return False, 'Current password is incorrect.'
    ok, msg = validate_password_policy(new_password)
    if not ok:
        return False, msg
    import bcrypt
    recent = list(
        PasswordHistory.objects.filter(user=user)
        .order_by('-created_at').values_list('password_hash', flat=True)[:C.AUTH['PASSWORD_HISTORY_LIMIT']]
    )
    for old in recent:
        try:
            if bcrypt.checkpw(new_password.encode(), old.encode()):
                return False, 'You cannot reuse any of your last 5 passwords.'
        except Exception:
            pass
    with transaction.atomic():
        user.set_password(new_password)
        user.save(update_fields=['password'])
        _add_password_history(user, user.password)
    _audit('password_changed', user=user, metadata={'user_id': user.id})
    return True, None
