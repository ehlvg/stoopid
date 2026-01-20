"""Tests for API client and models."""

import pytest

from stoopid.api.models import ChatResponse, Usage


def test_usage_from_dict():
    """Test Usage creation from dict."""
    data = {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}

    usage = Usage.from_dict(data)

    assert usage.prompt_tokens == 10
    assert usage.completion_tokens == 20
    assert usage.total_tokens == 30


def test_usage_from_dict_empty():
    """Test Usage creation from empty dict."""
    usage = Usage.from_dict(None)

    assert usage.prompt_tokens == 0
    assert usage.completion_tokens == 0
    assert usage.total_tokens == 0


def test_chat_response_from_dict():
    """Test ChatResponse creation from API response dict."""
    data = {
        "model": "test-model",
        "choices": [{"message": {"content": "Test response"}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
    }

    response = ChatResponse.from_dict(data)

    assert response.content == "Test response"
    assert response.model == "test-model"
    assert response.usage.total_tokens == 30
    assert response.raw_response == data


def test_chat_response_from_dict_with_delta():
    """Test ChatResponse creation with delta (streaming)."""
    data = {
        "model": "test-model",
        "choices": [{"delta": {"content": "Streamed content"}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 10, "total_tokens": 15},
    }

    response = ChatResponse.from_dict(data)

    assert response.content == "Streamed content"
    assert response.model == "test-model"


def test_chat_response_from_dict_empty_choices():
    """Test ChatResponse creation with empty choices."""
    data = {"model": "test-model", "choices": []}

    response = ChatResponse.from_dict(data)

    assert response.content == ""
    assert response.model == "test-model"
