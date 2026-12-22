def unread_notifications(request):
    count = 0
    if request.user.is_authenticated:
        try:
            from .models import Notifications
            count = Notifications.objects.filter(
                user_id=request.user.id, is_read=False
            ).count()
        except Exception:
            count = 0
    return {'unread_notifications': count}
