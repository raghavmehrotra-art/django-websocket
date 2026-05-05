"""Shared fixtures and Django settings configuration for all tests."""

import django
import os
import pytest

# Configure Django settings before any imports
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings_test")


def pytest_configure(config):
    """Configure Django settings for tests."""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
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
                "rest_framework",
                "rest_framework_simplejwt",
                "accounts",
                "chat",
            ],
            AUTH_USER_MODEL="accounts.User",
            ROOT_URLCONF="tests.urls_test",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            REST_FRAMEWORK={
                "DEFAULT_AUTHENTICATION_CLASSES": [
                    "rest_framework_simplejwt.authentication.JWTAuthentication",
                ],
                "DEFAULT_PERMISSION_CLASSES": [
                    "rest_framework.permissions.IsAuthenticated",
                ],
            },
            SIMPLE_JWT={
                "AUTH_HEADER_TYPES": ("Bearer",),
            },
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            DEFAULT_FROM_EMAIL="noreply@techquadra.com",
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            SECRET_KEY="test-secret-key-not-for-production",
            USE_TZ=True,
        )
