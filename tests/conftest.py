"""Shared pytest fixtures for the project test suite."""

import django
import os
import pytest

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
                "django.contrib.admin",
                "django.contrib.sessions",
                "django.contrib.messages",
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
                "ACCESS_TOKEN_LIFETIME": __import__("datetime").timedelta(minutes=5),
                "REFRESH_TOKEN_LIFETIME": __import__("datetime").timedelta(days=1),
            },
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            SECRET_KEY="test-secret-key-not-for-production",
            MEDIA_ROOT="/tmp/test_media/",
            TEMPLATES=[
                {
                    "BACKEND": "django.template.backends.django.DjangoTemplates",
                    "DIRS": [],
                    "APP_DIRS": True,
                    "OPTIONS": {
                        "context_processors": [
                            "django.template.context_processors.debug",
                            "django.template.context_processors.request",
                            "django.contrib.auth.context_processors.auth",
                            "django.contrib.messages.context_processors.messages",
                        ],
                    },
                }
            ],
            USE_TZ=True,
        )


@pytest.fixture
def api_client():
    """Return a DRF APIClient instance."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create a regular (unverified) user."""
    def _create_user(
        email="test@example.com",
        password="password123",
        name="Test User",
        mobile="1234567890",
        is_verified=False,
        **kwargs,
    ):
        from accounts.models import User
        user = User.objects.create_user(
            email=email,
            password=password,
            name=name,
            mobile=mobile,
            is_verified=is_verified,
            **kwargs,
        )
        return user
    return _create_user


@pytest.fixture
def verified_user(create_user):
    """A verified user ready for login."""
    return create_user(
        email="verified@example.com",
        password="securepass1",
        name="Verified User",
        mobile="9876543210",
        is_verified=True,
    )


@pytest.fixture
def unverified_user(create_user):
    """An unverified user (OTP not confirmed)."""
    return create_user(
        email="unverified@example.com",
        password="securepass1",
        name="Unverified User",
        mobile="1112223333",
        is_verified=False,
    )


@pytest.fixture
def auth_client(api_client, verified_user):
    """APIClient authenticated with a verified user's JWT access token."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client
