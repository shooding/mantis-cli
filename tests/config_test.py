"""Tests for configuration loading."""

import pytest

from mantis_cli.config import ConfigError, load_config


def test_explicit_args_take_precedence(monkeypatch):
    monkeypatch.delenv("MANTIS_URL", raising=False)
    monkeypatch.delenv("MANTIS_API_KEY", raising=False)
    cfg = load_config(url="https://x.example.com/", token="abc")
    assert cfg.url == "https://x.example.com"  # trailing slash stripped
    assert cfg.token == "abc"


def test_reads_environment(monkeypatch):
    monkeypatch.setenv("MANTIS_URL", "https://env.example.com")
    monkeypatch.setenv("MANTIS_API_KEY", "envtoken")
    cfg = load_config()
    assert cfg.url == "https://env.example.com"
    assert cfg.token == "envtoken"


def test_missing_url_raises(monkeypatch):
    monkeypatch.delenv("MANTIS_URL", raising=False)
    monkeypatch.setenv("MANTIS_API_KEY", "t")
    with pytest.raises(ConfigError, match="URL"):
        load_config()


def test_missing_token_raises(monkeypatch):
    monkeypatch.setenv("MANTIS_URL", "https://env.example.com")
    monkeypatch.delenv("MANTIS_API_KEY", raising=False)
    with pytest.raises(ConfigError, match="API key"):
        load_config()
