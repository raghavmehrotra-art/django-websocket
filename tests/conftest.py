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
            DEBUG=True,
            SECRET_KEY="test-secret-key-for-pytest-do-not-use-in-production",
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
                "AUTH_HEADER_TYPES": ("Bearer",),
            },
            EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
            DEFAULT_FROM_EMAIL="noreply@techquadra.com",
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
                }
            ],
            MEDIA_URL="/media/",
            MEDIA_ROOT="/tmp/test_media/",
            USE_TZ=True,
        )


@pytest.fixture(scope="session")
def django_db_setup():
    """Session-scoped DB setup."""
    pass


@pytest.fixture
def api_client():
    """Return a DRF APIClient."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create users."""
    from accounts.models import User

    def _create_user(
        email="testuser@example.com",
        password="testpassword123",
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
    """A verified regular user."""
    return create_user(
        email="verified@example.com",
        password="securepass123",
        name="Verified User",
        mobile="9876543210",
        is_verified=True,
    )


@pytest.fixture
def unverified_user(create_user):
    """An unverified regular user."""
    return create_user(
        email="unverified@example.com",
        password="securepass123",
        name="Unverified User",
        mobile="9876543211",
        is_verified=False,
    )


@pytest.fixture
def superuser(db):
    """A superuser instance."""
    from accounts.models import User
    return User.objects.create_superuser(
        email="admin@techquadra.com",
        password="admin123",
        name="Admin",
        mobile="",
    )


@pytest.fixture
def auth_client(api_client, verified_user):
    """APIClient authenticated with a valid JWT for verified_user."""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(verified_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client, verified_user
