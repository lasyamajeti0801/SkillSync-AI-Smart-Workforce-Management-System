"""Django Channels WebSocket consumer for real-time user notifications."""

from channels.generic.websocket import AsyncJsonWebsocketConsumer


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    """Subscribes authenticated users to their personal WebSocket notification group."""

    async def connect(self):
        user = self.scope.get("user")
        if user and getattr(user, "is_authenticated", False):
            self.group_name = f"user_{user.id}"
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.accept()
            await self.send_json({"type": "connected", "user_id": str(user.id)})
        else:
            self.group_name = None
            await self.close(code=4001)

    async def disconnect(self, close_code):
        if getattr(self, "group_name", None):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def notification_message(self, event):
        await self.send_json(
            {"type": "notification", "data": event.get("payload", {})}
        )
