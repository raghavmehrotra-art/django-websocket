from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("room_name", "sender_name", "content", "timestamp")
    list_filter = ("room_name",)
