"""WebSocket consumer for real-time chat."""

import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from .models import Message


class ChatConsumer(AsyncWebsocketConsumer):
    """Handles WebSocket connections for a chat room."""

    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"

        # Join room group
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        # Send chat history
        messages = await self.get_history()
        for msg in messages:
            await self.send(text_data=json.dumps(msg))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message", "")
        sender_name = data.get("sender", "Anonymous")

        if not message.strip():
            return

        # Save to database
        await self.save_message(sender_name, message)

        # Broadcast to room
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": sender_name,
            },
        )

    async def chat_message(self, event):
        """Send message to WebSocket."""
        await self.send(
            text_data=json.dumps(
                {
                    "message": event["message"],
                    "sender": event["sender"],
                }
            )
        )

    @database_sync_to_async
    def save_message(self, sender_name, content):
        Message.objects.create(
            room_name=self.room_name,
            sender_name=sender_name,
            content=content,
        )

    @database_sync_to_async
    def get_history(self):
        messages = Message.objects.filter(room_name=self.room_name).order_by("timestamp")[:50]
        return [
            {"message": msg.content, "sender": msg.sender_name}
            for msg in messages
        ]
