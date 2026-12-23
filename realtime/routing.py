from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"^ws/app/?$", consumers.AppConsumer.as_asgi()),
    re_path(r"^ws/public/?$", consumers.PublicConsumer.as_asgi()),
]
