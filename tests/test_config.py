"""Tests for configuration module."""

import os
from pathlib import Path

import pytest

from stoopid.config import Config


def test_config_defaults(clean_env):
    """Test default configuration values."""
    config = Config.load()

    assert config.general.mode == "man"
    assert config.general.model == "openai/gpt-oss-120b"
    assert config.general.timeout == 30
    assert config.cache.enabled is True
    assert config.cache.ttl_seconds == 3600


def test_config_env_overrides(monkeypatch, clean_env):
    """Test environment variable overrides."""
    monkeypatch.setenv("STOOPID_MODE", "tldr")
    monkeypatch.setenv("STOOPID_MODEL", "test-model")
    monkeypatch.setenv("STOOPID_TIMEOUT", "60")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    config = Config.load()

    assert config.general.mode == "tldr"
    assert config.general.model == "test-model"
    assert config.general.timeout == 60
    assert config.api.key == "test-key"


def test_config_cache_dir(clean_env):
    """Test cache directory creation."""
    config = Config.load()
    cache_dir = config.cache_dir

    assert cache_dir.exists()
    assert cache_dir.is_dir()


def test_config_dir(clean_env):
    """Test config directory creation."""
    config = Config.load()
    config_dir = config.config_dir

    assert config_dir.exists()
    assert config_dir.is_dir()
