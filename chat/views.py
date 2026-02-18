"""Views for chat pages."""

from django.shortcuts import render


def chat_lobby(request):
    """Lobby page to enter a room name."""
    return render(request, "chat/lobby.html")


def chat_room(request, room_name):
    """Chat room page with WebSocket connection."""
    return render(request, "chat/room.html", {"room_name": room_name})
