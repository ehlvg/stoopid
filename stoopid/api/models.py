"""Data models for API responses."""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class Usage:
    """Token usage information."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> "Usage":
        """Create Usage from API response dict."""
        if not data:
            return cls()
        return cls(
            prompt_tokens=data.get("prompt_tokens", 0),
            completion_tokens=data.get("completion_tokens", 0),
            total_tokens=data.get("total_tokens", 0),
        )


@dataclass
class ChatResponse:
    """Response from chat completion API."""

    content: str
    model: str
    usage: Usage
    raw_response: Dict[str, Any]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChatResponse":
        """Create ChatResponse from API response dict."""
        content = ""
        model = data.get("model", "unknown")

        if "choices" in data and len(data["choices"]) > 0:
            choice = data["choices"][0]
            if "message" in choice:
                content = choice["message"].get("content", "")
            elif "delta" in choice:
                content = choice["delta"].get("content", "")

        usage = Usage.from_dict(data.get("usage"))

        return cls(content=content, model=model, usage=usage, raw_response=data)
