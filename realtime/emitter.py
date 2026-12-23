"""
Helper functions to push real-time events (notifications, chat, tracking, stats)
from synchronous Django views to connected WebSocket clients via Django Channels.
"""
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def _send_group(group_name: str, event_type: str, payload: dict):
    try:
        layer = get_channel_layer()
        if not layer:
            return
        async_to_sync(layer.group_send)(
            group_name,
            {"type": "pb_event", "event": event_type, "data": payload},
        )
    except Exception:
        # Never break an HTTP API call if WebSocket broadcast fails
        pass


def push_notification(user_id: int, notification: dict):
    _send_group(f"user_{user_id}", "notification", notification)


def push_to_user(user_id: int, event_type: str, payload: dict):
    _send_group(f"user_{user_id}", event_type, payload)


def push_donation_event(donation_id: int, event_type: str, payload: dict):
    _send_group(f"donation_{donation_id}", event_type, payload)


def push_team_event(team_id: int, event_type: str, payload: dict):
    _send_group(f"team_{team_id}", event_type, payload)


def push_public_stats(stats: dict):
    _send_group("public_feed", "stats_updated", stats)


def push_public_activity(activity: dict):
    _send_group("public_feed", "activity_updated", activity)
