"""Configuration loading for mantis-cli.

Settings come from (in order of precedence): explicit CLI options, environment
variables, then a local ``.env`` file. Two values are required to talk to a
Mantis instance:

* ``MANTIS_URL``     - base URL of the instance (e.g. https://you.mantishub.io)
* ``MANTIS_API_KEY`` - API token created under "My Account > API Tokens"
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigError(Exception):
    """Raised when required configuration is missing."""


@dataclass(frozen=True)
class Config:
    """Resolved connection settings."""

    url: str
    token: str


def load_config(url: str | None = None, token: str | None = None) -> Config:
    """Resolve configuration from CLI args, environment, and ``.env``.

    ``.env`` is loaded from the current working directory (or any parent) but
    never overrides values already present in the real environment.
    """
    load_dotenv()

    url = url or os.getenv("MANTIS_URL")
    token = token or os.getenv("MANTIS_API_KEY")

    if not url:
        raise ConfigError(
            "Mantis URL is not set. Pass --url or set MANTIS_URL in your "
            "environment or .env file."
        )
    if not token:
        raise ConfigError(
            "Mantis API key is not set. Pass --token or set MANTIS_API_KEY in "
            "your environment or .env file."
        )

    return Config(url=url.rstrip("/"), token=token)
