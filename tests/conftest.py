"""Shared fixtures and Django settings configuration for all tests."""

import django
import os
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")

# ---------------------------------------------------------------------------
# Minimal Django settings used across ALL tests
# ---------------------------------------------------------------------------
from django.conf import settings


def pytest_configure(config):
    if not settings.configured:
        settings.configure(
            SECRET_KEY="test-secret-key-for-pytest-only",
            DEBUG=True,
            ALLOWED_HOSTS=["*"],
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
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            AUTH_USER_MODEL="accounts.User",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            ROOT_URLCONF="accounts.urls",
            REST_FRAMEWORK={
                "DEFAULT_AUTHENTICATION_CLASSES": [
                    "rest_framework_simplejwt.authentication.JWTAuthentication",
                ],
                "DEFAULT_PERMISSION_CLASSES": [
                    "rest_framework.permissions.IsAuthenticated",
                ],
            },
            SIMPLE_JWT={
                "ACCESS_TOKEN_LIFETIME": __import__("datetime").timedelta(minutes=5),
                "REFRESH_TOKEN_LIFETIME": __import__("datetime").timedelta(days=1),
            },
        )


@pytest.fixture(scope="session")
def django_db_setup():
    pass


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def user_data():
    return {
        "email": "testuser@example.com",
        "name": "Test User",
        "mobile": "1234567890",
        "password": "StrongPass123",
        "latitude": 12.9716,
        "longitude": 77.5946,
    }


@pytest.fixture
@pytest.mark.django_db
def create_user(db):
    from accounts.models import User

    def _create(email="user@example.com", password="pass1234", name="User",
                mobile="9876543210", is_verified=True, **kwargs):
        user = User.objects.create_user(
            email=email,
            password=password,
            name=name,
            mobile=mobile,
            **kwargs,
        )
        user.is_verified = is_verified
        user.save(update_fields=["is_verified"])
        return user

    return _create
