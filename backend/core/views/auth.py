"""Auth views — server-rendered equivalents of the Node /auth endpoints."""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from ..services import auth_service
from ..services.auth_service import AuthError


def _err(request, exc, template, ctx):
    messages.error(request, exc.message if isinstance(exc, AuthError) else str(exc))
    return render(request, template, ctx, status=exc.status if isinstance(exc, AuthError) else 400)


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.user.is_authenticated:
        return redirect('landing')
    ctx = {'roles': ['donor', 'volunteer']}
    if request.method == 'POST':
        try:
            user, raw_token = auth_service.register(
                request,
                name=request.POST.get('name', ''),
                email=request.POST.get('email', ''),
                password=request.POST.get('password', ''),
                role=request.POST.get('role', ''),
                phone=request.POST.get('phone') or None,
                address=request.POST.get('address') or None,
            )
            request.session['pending_verify_user_id'] = user.id
            request.session['dev_verify_token'] = raw_token  # dev convenience
            return redirect('verify_email_pending')
        except AuthError as e:
            return _err(request, e, 'auth/register.html', ctx)
    return render(request, 'auth/register.html', ctx)


@require_http_methods(['GET'])
def verify_email_pending(request):
    user_id = request.session.get('pending_verify_user_id')
    token = request.session.get('dev_verify_token')
    if not user_id:
        return redirect('login')
    return render(request, 'auth/verify_pending.html', {
        'dev_verify_url': f'/verify-email/{token}/' if token else None,
    })


@require_http_methods(['GET', 'POST'])
def verify_email(request, token):
    try:
        auth_service.verify_email(token)
        messages.success(request, 'Email verified! You can now log in.')
    except AuthError as e:
        messages.error(request, e.message)
    request.session.pop('pending_verify_user_id', None)
    request.session.pop('dev_verify_token', None)
    return redirect('login')


@require_http_methods(['GET', 'POST'])
def resend_verification(request):
    if request.method == 'POST':
        raw_token = auth_service.resend_verification(request.POST.get('email', ''))
        # Generic message — don't reveal whether the account exists
        if raw_token:
            messages.info(request, 'If an account with that email exists, a new verification link has been sent.')
        else:
            messages.info(request, 'If an account with that email exists, a new verification link has been sent.')
    return render(request, 'auth/resend.html')


@require_http_methods(['GET', 'POST'])
def login(request):
    if request.user.is_authenticated:
        return redirect('landing')
    ctx = {}
    if request.method == 'POST':
        try:
            user = auth_service.login_user(
                request,
                email=request.POST.get('email', ''),
                password=request.POST.get('password', ''),
                role=request.POST.get('role') or None,
            )
            role_dash = {'donor': 'donor_dashboard', 'volunteer': 'volunteer_dashboard', 'admin': 'admin_dashboard'}
            return redirect(role_dash.get(user.role, 'landing'))
        except AuthError as e:
            return _err(request, e, 'auth/login.html', ctx)
    return render(request, 'auth/login.html', ctx)


@require_http_methods(['POST'])
def logout(request):
    auth_service.logout_user(request)
    return redirect('landing')


@require_http_methods(['GET', 'POST'])
def forgot_password(request):
    if request.method == 'POST':
        raw_token = auth_service.forgot_password(request, request.POST.get('email', ''))
        messages.info(request, 'If an account with that email exists, a password reset link has been sent.')
        if raw_token:
            request.session['dev_reset_token'] = raw_token
            return redirect('forgot_password_pending')
    return render(request, 'auth/forgot_password.html')


@require_http_methods(['GET'])
def forgot_password_pending(request):
    token = request.session.get('dev_reset_token')
    return render(request, 'auth/reset_pending.html', {
        'dev_reset_url': f'/reset-password/{token}/' if token else None,
    })


@require_http_methods(['GET', 'POST'])
def reset_password(request, token):
    ctx = {'token': token}
    if request.method == 'POST':
        try:
            auth_service.reset_password(request, token, request.POST.get('new_password', ''))
            messages.success(request, 'Password updated. Please log in.')
            return redirect('login')
        except AuthError as e:
            return _err(request, e, 'auth/reset_password.html', ctx)
    return render(request, 'auth/reset_password.html', ctx)
