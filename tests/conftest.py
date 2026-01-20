"""Test configuration and fixtures."""

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_api_key(monkeypatch):
    """Set a mock API key."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-api-key-12345")


@pytest.fixture
def clean_env(monkeypatch):
    """Clean environment variables."""
    for key in list(os.environ.keys()):
        if key.startswith("STOOPID_") or key == "OPENROUTER_API_KEY":
            monkeypatch.delenv(key, raising=False)
