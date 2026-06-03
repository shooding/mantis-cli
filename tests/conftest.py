"""Shared pytest fixtures."""

import pytest

from mantis_cli.client import MantisClient

BASE_URL = "https://mantis.example.com"


@pytest.fixture(autouse=True)
def _no_dotenv(monkeypatch):
    """Keep tests hermetic: never read a developer's local .env file."""
    monkeypatch.setattr("mantis_cli.config.load_dotenv", lambda *a, **k: False)


@pytest.fixture
def client():
    return MantisClient(BASE_URL, token="test-token")
