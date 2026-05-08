"""Shared pytest fixtures and Django settings configuration."""

import django
import os
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")


def pytest_configure(config):
    """Configure Django settings for tests."""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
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
            SECRET_KEY="test-secret-key-for-pytest-only",
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            USE_TZ=True,
            ROOT_URLCONF="tests.urls",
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
                            "django.template.context_processors.debug",
                            "django.template.context_processors.request",
                            "django.contrib.auth.context_processors.auth",
                            "django.contrib.messages.context_processors.messages",
                        ],
                    },
                },
            ],
            CHANNEL_LAYERS={
                "default": {
                    "BACKEND": "channels.layers.InMemoryChannelLayer",
                }
            },
        )


@pytest.fixture
def api_client():
    """Return a DRF APIClient."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create users."""
    def _create(email="test@example.com", password="testpass123", name="Test User",
                mobile="1234567890", is_verified=True, **kwargs):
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
    return _create


@pytest.fixture
def verified_user(create_user):
    """A pre-created verified user."""
    return create_user(email="verified@example.com", password="securepass1", is_verified=True)


@pytest.fixture
def unverified_user(create_user):
    """A pre-created unverified user."""
    return create_user(email="unverified@example.com", password="securepass1", is_verified=False)


@pytest.fixture
def auth_client(api_client, verified_user):
    """APIClient authenticated with JWT for a verified user."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
