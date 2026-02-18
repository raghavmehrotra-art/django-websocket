"""Main URL configuration."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import render
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/accounts/", include("accounts.urls")),
    path("chat/", include("chat.urls")),
    # HTML pages
    path("signup/", lambda r: render(r, "accounts/signup.html"), name="signup-page"),
    path("login/", lambda r: render(r, "accounts/login.html"), name="login-page"),
    path("users/", lambda r: render(r, "accounts/user_list.html"), name="users-page"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
