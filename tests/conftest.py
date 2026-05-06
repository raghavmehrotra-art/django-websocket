"""
Pytest configuration and shared fixtures for the project test suite.
"""
import django
import os
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings_test")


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
                "rest_framework",
                "rest_framework_simplejwt",
                "accounts",
                "chat",
            ],
            AUTH_USER_MODEL="accounts.User",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            SECRET_KEY="test-secret-key-not-for-production",
            DEBUG=True,
            ROOT_URLCONF="tests.urls_test",
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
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
            MEDIA_ROOT="/tmp/test_media/",
            CHANNEL_LAYERS={
                "default": {
                    "BACKEND": "channels.layers.InMemoryChannelLayer",
                }
            },
            USE_TZ=True,
            TIME_ZONE="UTC",
        )


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create a regular user."""
    from accounts.models import User

    def _create(email="test@example.com", password="testpass123", name="Test User",
                mobile="1234567890", is_verified=True, **kwargs):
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
    return create_user(email="verified@example.com", is_verified=True)


@pytest.fixture
def unverified_user(create_user):
    return create_user(email="unverified@example.com", is_verified=False)


@pytest.fixture
def auth_client(api_client, verified_user):
    """APIClient authenticated with a JWT access token for verified_user."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
