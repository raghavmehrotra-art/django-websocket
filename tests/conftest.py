"""
Shared pytest fixtures and Django settings configuration.
"""
import django
import os
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings_test")


def pytest_configure(config):
    """Configure Django settings before tests run."""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key-not-for-production",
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
                "AUTH_HEADER_TYPES": ("Bearer",),
            },
            ROOT_URLCONF="tests.urls_test",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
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


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture for creating test users."""
    from accounts.models import User

    def _create(email="test@example.com", password="password123",
                name="Test User", mobile="1234567890",
                is_verified=True, **kwargs):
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


@pytest.fixture
def verified_user(create_user):
    return create_user(email="verified@example.com", is_verified=True)


@pytest.fixture
def unverified_user(create_user):
    return create_user(email="unverified@example.com", is_verified=False)


@pytest.fixture
def auth_client(api_client, verified_user):
    """APIClient with JWT auth header set for a verified user."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
