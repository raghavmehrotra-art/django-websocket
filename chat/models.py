"""Chat message model."""

from django.conf import settings
from django.db import models


class Message(models.Model):
    """Stores chat messages for persistence."""

    room_name = models.CharField(max_length=100, db_index=True)
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    sender_name = models.CharField(max_length=150, default="Anonymous")
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["timestamp"]

    def __str__(self):
        return f"{self.sender_name}: {self.content[:50]}"
