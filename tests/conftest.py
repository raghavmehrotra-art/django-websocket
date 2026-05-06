"""Shared pytest fixtures for the project test suite."""

import django
import os
import pytest

# ---------------------------------------------------------------------------
# Django settings MUST be configured before any Django imports happen.
# We define a minimal inline settings module so tests are fully self-contained.
# ---------------------------------------------------------------------------

def pytest_configure(config):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings_test")


# tests/settings_test.py is imported by Django; we create it alongside conftest.
