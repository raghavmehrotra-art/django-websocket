"""Shared fixtures and Django settings configuration for the test suite."""

import django
import pytest
from django.conf import settings


def pytest_configure(config):
    """Configure Django settings for tests."""
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key-for-pytest-only",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.admin",
                "django.contrib.auth",
                "django.contrib.contenttypes",
                "django.contrib.sessions",
                "django.contrib.messages",
                "rest_framework",
                "rest_framework_simplejwt",
                "accounts",
                "chat",
            ],
            AUTH_USER_MODEL="accounts.User",
            ROOT_URLCONF="tests.urls",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            REST_FRAMEWORK={
                "DEFAULT_AUTHENTICATION_CLASSES": (
                    "rest_framework_simplejwt.authentication.JWTAuthentication",
                ),
                "DEFAULT_PERMISSION_CLASSES": (
                    "rest_framework.permissions.IsAuthenticated",
                ),
            },
            SIMPLE_JWT={
                "AUTH_HEADER_TYPES": ("Bearer",),
            },
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            USE_TZ=True,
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
        )
        django.setup()


@pytest.fixture(scope="session")
def django_db_setup():
    """Use the in-memory SQLite database."""
    pass


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture for creating users."""
    from accounts.models import User

    def _create_user(
        email="test@example.com",
        password="TestPass123",
        name="Test User",
        mobile="1234567890",
        is_verified=True,
        **kwargs,
    ):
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
    return create_user(
        email="verified@example.com",
        password="TestPass123",
        name="Verified User",
        mobile="9876543210",
        is_verified=True,
    )


@pytest.fixture
def unverified_user(create_user):
    return create_user(
        email="unverified@example.com",
        password="TestPass123",
        name="Unverified User",
        mobile="9876543211",
        is_verified=False,
    )


@pytest.fixture
def auth_client(api_client, verified_user):
    """API client authenticated with a JWT token."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
