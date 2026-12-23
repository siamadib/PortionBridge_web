"""
Django Channels WebSocket consumers for PortionBridge:
- AppConsumer (/ws/app?token=<JWT>): authenticated real-time notifications, chat, team & live tracking
- PublicConsumer (/ws/public): unauthenticated landing page live stats & ticker updates
"""
import json
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from api.auth_utils import decode_access_token
from api import db


@database_sync_to_async
def _save_chat_message(donation_id: int, sender_id: int, message: str):
    last_id, _ = db.execute(
        """
        INSERT INTO chat_messages (donation_request_id, sender_id, message, is_read)
        VALUES (%s, %s, %s, 0)
        """,
        [donation_id, sender_id, message],
    )
    return db.query_one(
        """
        SELECT cm.id, cm.donation_request_id AS donation_id, cm.sender_id, cm.message, cm.is_read, cm.created_at,
               u.name AS sender_name, u.role AS sender_role,
               COALESCE(u.profile_photo, u.profile_picture) AS sender_photo
        FROM chat_messages cm
        JOIN users u ON u.id = cm.sender_id
        WHERE cm.id = %s
        """,
        [last_id],
    )


@database_sync_to_async
def _set_volunteer_online(user_id: int, is_online: bool):
    try:
        db.execute(
            "UPDATE volunteer_profiles SET is_online = %s WHERE user_id = %s",
            [1 if is_online else 0, user_id],
        )
    except Exception:
        pass


@database_sync_to_async
def _mark_notification_read(user_id: int, notification_id: int):
    try:
        db.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = %s AND user_id = %s",
            [notification_id, user_id],
        )
    except Exception:
        pass


class AppConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        qs = parse_qs(self.scope.get("query_string", b"").decode("utf-8"))
        token = (qs.get("token") or [None])[0]
        payload = decode_access_token(token) if token else None
        if not payload:
            await self.close(code=4001)
            return

        self.user_id = int(payload.get("id") or payload.get("sub"))
        self.user_role = payload.get("role", "donor")
        self.user_name = payload.get("name", "User")
        self.joined_groups = [f"user_{self.user_id}"]

        await self.channel_layer.group_add(f"user_{self.user_id}", self.channel_name)
        if self.user_role == "admin":
            await self.channel_layer.group_add("admin_ops", self.channel_name)
            self.joined_groups.append("admin_ops")

        await self.accept()

        if self.user_role == "volunteer":
            await _set_volunteer_online(self.user_id, True)

        await self.send(
            text_data=json.dumps(
                {
                    "event": "connected",
                    "data": {"userId": self.user_id, "role": self.user_role},
                }
            )
        )

    async def disconnect(self, close_code):
        if hasattr(self, "user_id") and self.user_role == "volunteer":
            await _set_volunteer_online(self.user_id, False)
        for grp in getattr(self, "joined_groups", []):
            await self.channel_layer.group_discard(grp, self.channel_name)

    async def receive(self, text_data):
        try:
            msg = json.loads(text_data or "{}")
        except Exception:
            return
        event = msg.get("event")
        data = msg.get("data") or {}

        if event == "ping":
            await self.send(text_data=json.dumps({"event": "pong", "data": {}}))

        elif event == "join_donation":
            donation_id = data.get("donationId")
            if donation_id:
                grp = f"donation_{int(donation_id)}"
                if grp not in self.joined_groups:
                    await self.channel_layer.group_add(grp, self.channel_name)
                    self.joined_groups.append(grp)

        elif event == "leave_donation":
            donation_id = data.get("donationId")
            if donation_id:
                grp = f"donation_{int(donation_id)}"
                if grp in self.joined_groups:
                    await self.channel_layer.group_discard(grp, self.channel_name)
                    self.joined_groups.remove(grp)

        elif event == "send_message":
            donation_id = data.get("donationId")
            text = (data.get("message") or "").strip()
            if donation_id and text:
                saved = await _save_chat_message(int(donation_id), self.user_id, text)
                if saved:
                    await self.channel_layer.group_send(
                        f"donation_{int(donation_id)}",
                        {"type": "pb_event", "event": "new_message", "data": saved},
                    )

        elif event == "typing":
            donation_id = data.get("donationId")
            if donation_id:
                await self.channel_layer.group_send(
                    f"donation_{int(donation_id)}",
                    {
                        "type": "pb_event",
                        "event": "user_typing",
                        "data": {
                            "donationId": int(donation_id),
                            "userId": self.user_id,
                            "name": self.user_name,
                        },
                    },
                )

        elif event == "location_update":
            donation_id = data.get("donationId")
            lat = data.get("latitude")
            lng = data.get("longitude")
            if donation_id and lat is not None and lng is not None:
                await self.channel_layer.group_send(
                    f"donation_{int(donation_id)}",
                    {
                        "type": "pb_event",
                        "event": "volunteer_location",
                        "data": {
                            "donationId": int(donation_id),
                            "volunteerId": self.user_id,
                            "latitude": lat,
                            "longitude": lng,
                        },
                    },
                )

        elif event == "mark_notification_read":
            notif_id = data.get("notificationId")
            if notif_id:
                await _mark_notification_read(self.user_id, int(notif_id))

    async def pb_event(self, event):
        await self.send(
            text_data=json.dumps(
                {"event": event.get("event"), "data": event.get("data", {})}
            )
        )


class PublicConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("public_feed", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("public_feed", self.channel_name)

    async def receive(self, text_data):
        try:
            msg = json.loads(text_data or "{}")
            if msg.get("event") == "ping":
                await self.send(text_data=json.dumps({"event": "pong", "data": {}}))
        except Exception:
            pass

    async def pb_event(self, event):
        await self.send(
            text_data=json.dumps(
                {"event": event.get("event"), "data": event.get("data", {})}
            )
        )
