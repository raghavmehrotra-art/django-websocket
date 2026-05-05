"""
Shared pytest fixtures and Django settings configuration.
"""
import django
import pytest
from django.conf import settings


def pytest_configure(config):
    """Configure Django settings for tests."""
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
            SECRET_KEY="test-secret-key-not-for-production",
            ROOT_URLCONF="tests.urls",
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            MEDIA_ROOT="/tmp/test_media/",
            MEDIA_URL="/media/",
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
            USE_TZ=True,
            CHANNEL_LAYERS={
                "default": {
                    "BACKEND": "channels.layers.InMemoryChannelLayer",
                }
            },
        )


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
        "password": "securepassword123",
        "latitude": 12.9716,
        "longitude": 77.5946,
    }


@pytest.fixture
def create_user(db):
    from accounts.models import User

    def _create_user(email="testuser@example.com", password="securepassword123",
                     name="Test User", mobile="1234567890",
                     is_verified=True, **kwargs):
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
    return create_user(is_verified=True)


@pytest.fixture
def unverified_user(create_user):
    return create_user(email="unverified@example.com", is_verified=False)


@pytest.fixture
def auth_client(api_client, verified_user):
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
