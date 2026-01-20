"""Tests for prompt templates."""

from stoopid.prompts.templates import build_messages, get_system_prompt


def test_get_system_prompt_man():
    """Test getting man mode system prompt."""
    prompt = get_system_prompt("man")
    assert "manpage-like article" in prompt
    assert len(prompt) > 0


def test_get_system_prompt_tldr():
    """Test getting tldr mode system prompt."""
    prompt = get_system_prompt("tldr")
    assert "ultra-short" in prompt
    assert len(prompt) > 0


def test_get_system_prompt_code():
    """Test getting code mode system prompt."""
    prompt = get_system_prompt("code")
    assert "code generator" in prompt.lower()
    assert len(prompt) > 0


def test_get_system_prompt_default():
    """Test getting default (man) prompt for unknown mode."""
    prompt = get_system_prompt("unknown")
    assert "manpage-like article" in prompt


def test_build_messages():
    """Test building message list for API."""
    messages = build_messages("test question", "man")

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert messages[1]["content"] == "test question"
    assert len(messages[0]["content"]) > 0


def test_build_messages_different_modes():
    """Test building messages for different modes."""
    man_messages = build_messages("test", "man")
    tldr_messages = build_messages("test", "tldr")
    code_messages = build_messages("test", "code")

    # All should have 2 messages
    assert len(man_messages) == 2
    assert len(tldr_messages) == 2
    assert len(code_messages) == 2

    # System prompts should be different
    assert man_messages[0]["content"] != tldr_messages[0]["content"]
    assert tldr_messages[0]["content"] != code_messages[0]["content"]

    # User messages should be the same
    assert man_messages[1]["content"] == tldr_messages[1]["content"]
    assert tldr_messages[1]["content"] == code_messages[1]["content"]
