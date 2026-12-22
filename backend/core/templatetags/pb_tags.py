"""Template tags/filters porting the React Icon/Avatar/Logo components."""
import hashlib

from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from ..services.public_data import get_file_url

register = template.Library()

PRIMARY = "oklch(62% 0.21 55)"

ICON_PATHS = {
    'food': "M4 3v8a3 3 0 003 3v7M4 3a1 1 0 00-1 1v6a1 1 0 001 1M7 3v8M4 3h3M14 3c-2 2-2 5-2 7 0 2 1 3 2 3v8m0-18c2 2 2 5 2 7 0 2-1 3-2 3",
    'shirt': "M8 3l-5 3 2 4 2-1v11h10V9l2 1 2-4-5-3-2 2h-4l-2-2z",
    'donor': "M12 21s-7-4.35-9.5-8.8C1 9 2.5 5.5 6 5c2-.3 3.5.7 6 3 2.5-2.3 4-3.3 6-3 3.5.5 5 4 3.5 7.2C19 16.65 12 21 12 21z",
    'volunteer': "M17 20a4 4 0 00-10 0M12 12a4 4 0 100-8 4 4 0 000 8zM21 20a3 3 0 00-4-2.83M3 20a3 3 0 014-2.83",
    'trophy': "M8 21h8M12 17v4M7 4h10v4a5 5 0 01-10 0V4zM7 5H3v2a4 4 0 004 4M17 5h4v2a4 4 0 01-4 4",
    'pin': "M12 21s7-6.5 7-12a7 7 0 10-14 0c0 5.5 7 12 7 12z M12 11.5a2.5 2.5 0 100-5 2.5 2.5 0 000 5z",
    'bolt': "M13 2L4 14h6l-1 8 9-12h-6l1-8z",
    'check': "M20 6L9 17l-5-5",
    'x': "M18 6L6 18M6 6l12 12",
    'arrow': "M5 12h14M13 6l6 6-6 6",
    'clock': "M12 8v4l3 3",
    'menu': "M4 6h16M4 12h16M4 18h16",
    'search': "M21 21l-4.35-4.35M17 10a7 7 0 11-14 0 7 7 0 0114 0z",
    'bell': "M18 8a6 6 0 10-12 0c0 7-3 9-3 9h18s-3-2-3-9M13.7 21a2 2 0 01-3.4 0",
    'message': "M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z",
    'settings': "M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 11-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 11-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 11-2.83-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 110-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 112.83 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 110 4h-.09a1.65 1.65 0 00-1.51 1z",
    'logout': "M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9",
    'user': "M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2M12 11a4 4 0 100-8 4 4 0 000 8z",
    'users': "M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2M23 21v-2a4 4 0 00-3-3.87M16 3.13a4 4 0 010 7.75M13 7a4 4 0 11-8 0 4 4 0 018 0z",
    'package': "M16.5 9.4L7.55 4.24M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16zM3.27 6.96L12 12.01l8.73-5.05M12 22.08V12",
    'chart': "M18 20V10M12 20V4M6 20v-6",
    'compass': "M12 22a10 10 0 100-20 10 10 0 000 20zM16.24 7.76l-2.12 6.36-6.36 2.12 2.12-6.36z",
    'history': "M3 3v5h5M3.05 13A9 9 0 106 5.3L3 8M12 7v5l4 2",
    'navigation': "M3 11l19-9-9 19-2-8-9-2z",
    'list': "M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01",
    'heart': "M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z",
    'life': "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z",
    'shield': "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z",
    'siren': "M18 8a6 6 0 10-12 0c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 01-3.46 0",
    'file': "M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8zM14 2v6h6M16 13H8M16 17H8M10 9H8",
    'scroll': "M8 21h12a2 2 0 002-2v-2H10v2a2 2 0 01-2 2zM16 17V5a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2h8a2 2 0 002-2z",
    'headset': "M3 18v-6a9 9 0 0118 0v6M21 19a2 2 0 01-2 2h-1a2 2 0 01-2-2v-3a2 2 0 012-2h3zM3 19a2 2 0 002 2h1a2 2 0 002-2v-3a2 2 0 00-2-2H3z",
    'clipboard': "M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2M12 11h4M12 16h4M8 11h.01M8 16h.01M9 2h6v4H9z",
    'activity': "M22 12h-4l-3 9L9 3l-3 9H2",
    'alert': "M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0zM12 9v4M12 17h.01",
    'home': "M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2zM9 22V12h6v10",
    'calendar': "M19 4H5a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2V6a2 2 0 00-2-2zM16 2v4M8 2v4M3 10h18",
    'phone': "M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72c.13.96.36 1.9.7 2.81a2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0122 16.92z",
    'mail': "M4 4h16a2 2 0 012 2v12a2 2 0 01-2 2H4a2 2 0 01-2-2V6a2 2 0 012-2zM22 6l-10 7L2 6",
    'camera': "M23 19a2 2 0 01-2 2H3a2 2 0 01-2-2V8a2 2 0 012-2h4l2-3h6l2 3h4a2 2 0 012 2zM12 17a4 4 0 100-8 4 4 0 000 8z",
    'star': "M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z",
    'edit': "M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7M18.5 2.5a2.12 2.12 0 013 3L12 15l-4 1 1-4 9.5-9.5z",
    'trash': "M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2M19 6l-1 14a2 2 0 01-2 2H8a2 2 0 01-2-2L5 6M10 11v6M14 11v6",
    'eye': "M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8zM12 15a3 3 0 100-6 3 3 0 000 6z",
    'filter': "M22 3H2l8 9.46V19l4 2v-8.54L22 3z",
    'plus': "M12 5v14M5 12h14",
    'minus': "M5 12h14",
    'send': "M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z",
    'globe': "M12 22a10 10 0 100-20 10 10 0 000 20zM2 12h20M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z",
    'map': "M1 6v16l7-4 8 4 7-4V2l-7 4-8-4-7 4zM8 2v16M16 6v16",
    'drop': "M12 2.69l5.66 5.66a8 8 0 11-11.31 0z",
    'leaf': "M11 20A7 7 0 019.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10zM2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12",
    'hand': "M18 11V6a2 2 0 00-2-2 2 2 0 00-2 2v5M14 10V4a2 2 0 00-2-2 2 2 0 00-2 2v6M10 10.5V6a2 2 0 00-2-2 2 2 0 00-2 2v8M18 8a2 2 0 012 2v6a8 8 0 01-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 012.83-2.82L7 15",
    'info': "M12 22a10 10 0 100-20 10 10 0 000 20zM12 16v-4M12 8h.01",
    'refresh': "M23 4v6h-6M1 20v-6h6M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15",
    'external': "M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6M15 3h6v6M10 14L21 3",
    'layers': "M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5",
    'box': "M21 8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16zM3.27 6.96L12 12.01l8.73-5.05M12 22.08V12",
    'truck': "M1 3h15v13H1zM16 8h4l3 3v5h-7V8zM5.5 21a2.5 2.5 0 100-5 2.5 2.5 0 000 5zM18.5 21a2.5 2.5 0 100-5 2.5 2.5 0 000 5z",
    'message2': "M21 11.5a8.38 8.38 0 01-.9 3.8 8.5 8.5 0 01-7.6 4.7 8.38 8.38 0 01-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 01-.9-3.8 8.5 8.5 0 014.7-7.6 8.38 8.38 0 013.8-.9h.5a8.48 8.48 0 018 8v.5z",
    'quote': "M10 8c-3 1-5 3-5 6v2h5v-6H7c0-2 1-3 3-4V8zm9 0c-3 1-5 3-5 6v2h5v-6h-3c0-2 1-3 3-4V8z",
    'lifebuoy': "M12 22a10 10 0 100-20 10 10 0 000 20zM8 10c1.5-1 4-1 6-1m-6 0a2 2 0 00-2 2m8-2a2 2 0 012 2m-6 5c1.5 1 4 1 6 1m-6 0a2 2 0 01-2-2m8 2a2 2 0 002-2",
    'handheart': "M18 11V6a2 2 0 00-2-2 2 2 0 00-2 2v5M14 10V4a2 2 0 00-2-2 2 2 0 00-2 2v6M10 10.5V6a2 2 0 00-2-2 2 2 0 00-2 2v8M18 8a2 2 0 012 2v6a8 8 0 01-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 012.83-2.82L7 15",
    'dashboard': "M3 3h7v9H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 16h7v5H3z",
    'help': "M12 22a10 10 0 100-20 10 10 0 000 20zM9.09 9a3 3 0 015.83 1c0 2-3 3-3 3M12 17h.01",
}


@register.simple_tag
def icon(name, css_class=''):
    path = ICON_PATHS.get(name, '')
    return format_html(
        '<svg viewBox="0 0 24 24" class="{}" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="{}"/></svg>',
        css_class, path,
    )


@register.simple_tag
def logo(css_class='w-7 h-7'):
    return format_html(
        '<svg viewBox="0 0 100 100" class="{}">'
        '<rect width="100" height="100" rx="20" fill="{}"/>'
        '<path d="M22 42 C22 24 34 14 50 14 C66 14 78 24 78 42" stroke="white" stroke-width="7" fill="none" stroke-linecap="round"/>'
        '<line x1="38" y1="34" x2="38" y2="82" stroke="white" stroke-width="7" stroke-linecap="round"/>'
        '<line x1="50" y1="34" x2="50" y2="82" stroke="white" stroke-width="7" stroke-linecap="round"/>'
        '<line x1="62" y1="34" x2="62" y2="82" stroke="white" stroke-width="7" stroke-linecap="round"/>'
        '</svg>',
        css_class, PRIMARY,
    )


_AVATAR_COLORS = ['#ea580c', '#fb923c', '#c2410c', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444']


def _initials(name):
    parts = (name or '?').split()
    return ''.join(p[0] for p in parts[:2]).upper() or '?'


def _avatar_color(name):
    h = int(hashlib.md5((name or '').encode()).hexdigest(), 16)
    return _AVATAR_COLORS[h % len(_AVATAR_COLORS)]


@register.simple_tag
def avatar(item=None, user=None, css_class='w-8 h-8 text-xs', tone=''):
    """item/user: object with .name and optional .profile_photo/.photo/.profile_picture."""
    obj = item or user
    name = getattr(obj, 'name', None) or (obj.get('name') if isinstance(obj, dict) else None) or 'User'
    photo = None
    if obj is not None:
        for attr in ('profile_photo', 'photo', 'profile_picture'):
            v = obj.get(attr) if isinstance(obj, dict) else getattr(obj, attr, None)
            if v:
                photo = get_file_url(v)
                break
    initials = _initials(name)
    bg = _avatar_color(name)
    base = f'inline-flex items-center justify-center rounded-full font-bold text-white shrink-0 overflow-hidden {css_class}'
    if photo:
        return format_html(
            '<span class="{}" style="background:{}"><img src="{}" alt="{}" class="w-full h-full object-cover"/></span>',
            base, bg, photo, initials,
        )
    return format_html('<span class="{}" style="background:{}">{}</span>', base, bg, initials)


@register.filter
def file_url(path):
    return get_file_url(path)


@register.filter
def get_item(obj, key):
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj.get(key)
    return getattr(obj, key, None)
