"""Shared pytest fixtures."""

import pytest

from mantis_cli.client import MantisClient

BASE_URL = "https://mantis.example.com"


@pytest.fixture
def client():
    return MantisClient(BASE_URL, token="test-token")
