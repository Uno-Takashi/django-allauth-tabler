import pytest
from demo.data import fill
from django.core.cache import cache
from django.test import Client


@pytest.fixture
def accounts(db, settings):
    """The accounts of the example, and nothing left of earlier rate limits and codes."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
    cache.clear()
    fill()


@pytest.fixture
def visitor() -> Client:
    return Client()
