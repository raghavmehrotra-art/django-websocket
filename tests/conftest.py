"""Shared pytest fixtures and Django settings configuration."""

import django
import os
import pytest

# ---------------------------------------------------------------------------
# Minimal Django settings so tests can run without a full project setup
# ---------------------------------------------------------------------------
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings_test")

def pytest_configure(config):
    """Configure Django settings before any tests run."""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY="test-secret-key-for-pytest-only",
            DEBUG=True,
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "django.contrib.admin",
                "django.contrib.sessions",
                "django.contrib.messages",
                "rest_framework",
                "rest_framework_simplejwt",
                "accounts",
                "chat",
            ],
            AUTH_USER_MODEL="accounts.User",
            REST_FRAMEWORK={
                "DEFAULT_AUTHENTICATION_CLASSES": [
                    "rest_framework_simplejwt.authentication.JWTAuthentication",
                ],
                "DEFAULT_PERMISSION_CLASSES": [
                    "rest_framework.permissions.IsAuthenticated",
                ],
            },
            SIMPLE_JWT={
                "ACCESS_TOKEN_LIFETIME": __import__("datetime").timedelta(minutes=60),
                "REFRESH_TOKEN_LIFETIME": __import__("datetime").timedelta(days=1),
            },
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            USE_TZ=True,
            ROOT_URLCONF="tests.urls_test",
            MIDDLEWARE=[
                "django.middleware.security.SecurityMiddleware",
                "django.contrib.sessions.middleware.SessionMiddleware",
                "django.middleware.common.CommonMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware",
                "django.contrib.messages.middleware.MessageMiddleware",
            ],
            TEMPLATES=[
                {
                    "BACKEND": "django.template.backends.django.DjangoTemplates",
                    "DIRS": [],
                    "APP_DIRS": True,
                    "OPTIONS": {
                        "context_processors": [
                            "django.template.context_processors.request",
                            "django.contrib.auth.context_processors.auth",
                            "django.contrib.messages.context_processors.messages",
                        ]
                    },
                }
            ],
        )
        django.setup()
