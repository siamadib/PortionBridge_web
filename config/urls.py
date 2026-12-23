"""
Root URL configuration for PortionBridge.
Serves:
- /api/v1/* -> Django REST API
- /uploads/* -> User-uploaded donation & profile images
- /static/* -> CSS, Tailwind, JS, SVG assets
- /* -> HTML/CSS/Tailwind/JS frontend (exact SPA routes matching original app!)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include, re_path
from django.shortcuts import render


def serve_spa(request):
    return render(request, "index.html")


urlpatterns = [
    path("api/v1/", include("api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

# Catch-all route serves our HTML/Tailwind/JS frontend app shell
urlpatterns += [
    re_path(r"^(?!api/|static/|uploads/|ws/).*$", serve_spa),
]
