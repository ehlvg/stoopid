"""Tests for cache manager."""

import time

import pytest

from stoopid.api.models import ChatResponse, Usage
from stoopid.cache.manager import CacheManager


@pytest.fixture
def cache_manager(temp_dir):
    """Create a cache manager with temporary directory."""
    return CacheManager(temp_dir, ttl=3600, max_entries=100)


@pytest.fixture
def sample_response():
    """Create a sample ChatResponse."""
    return ChatResponse(
        content="Test response content",
        model="test-model",
        usage=Usage(prompt_tokens=10, completion_tokens=20, total_tokens=30),
        raw_response={"test": "data"},
    )


def test_cache_key_generation(cache_manager):
    """Test cache key generation."""
    key1 = cache_manager.get_cache_key("question", "man", "model")
    key2 = cache_manager.get_cache_key("question", "man", "model")
    key3 = cache_manager.get_cache_key("different", "man", "model")

    # Same inputs produce same key
    assert key1 == key2

    # Different inputs produce different keys
    assert key1 != key3

    # Keys are SHA256 hashes (64 hex chars)
    assert len(key1) == 64
    assert all(c in "0123456789abcdef" for c in key1)


def test_cache_set_and_get(cache_manager, sample_response):
    """Test setting and getting cached responses."""
    cache_key = "test_key_123"

    # Set cache
    cache_manager.set(cache_key, sample_response)

    # Get from cache
    cached = cache_manager.get(cache_key)

    assert cached is not None
    assert cached.content == sample_response.content
    assert cached.model == sample_response.model
    assert cached.usage.total_tokens == sample_response.usage.total_tokens


def test_cache_miss(cache_manager):
    """Test cache miss for non-existent key."""
    result = cache_manager.get("nonexistent_key")
    assert result is None


def test_cache_expiration(temp_dir, sample_response):
    """Test cache TTL expiration."""
    # Create cache manager with 1 second TTL
    cache_manager = CacheManager(temp_dir, ttl=1, max_entries=100)
    cache_key = "test_key_expiry"

    # Set cache
    cache_manager.set(cache_key, sample_response)

    # Should be available immediately
    cached = cache_manager.get(cache_key)
    assert cached is not None

    # Wait for expiration
    time.sleep(1.5)

    # Should be expired
    cached = cache_manager.get(cache_key)
    assert cached is None


def test_cache_clear(cache_manager, sample_response):
    """Test clearing all cache entries."""
    # Add multiple entries
    for i in range(5):
        cache_manager.set(f"key_{i}", sample_response)

    # Clear cache
    count = cache_manager.clear()

    assert count == 5

    # Verify all entries are gone
    for i in range(5):
        assert cache_manager.get(f"key_{i}") is None


def test_cache_stats(cache_manager, sample_response):
    """Test cache statistics."""
    # Add some entries
    for i in range(3):
        cache_manager.set(f"key_{i}", sample_response)

    stats = cache_manager.get_stats()

    assert stats["entries"] == 3
    assert stats["max_entries"] == 100
    assert stats["ttl_seconds"] == 3600
    assert stats["size_bytes"] > 0
    assert "size_mb" in stats


def test_cache_max_entries_cleanup(temp_dir, sample_response):
    """Test automatic cleanup when max entries is exceeded."""
    # Create cache with max 3 entries
    cache_manager = CacheManager(temp_dir, ttl=3600, max_entries=3)

    # Add 5 entries
    for i in range(5):
        cache_manager.set(f"key_{i}", sample_response)
        time.sleep(0.1)  # Small delay to ensure different mtimes

    # Should only have 3 entries (oldest 2 removed)
    stats = cache_manager.get_stats()
    assert stats["entries"] == 3
