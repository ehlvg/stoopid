"""OpenRouter API client."""

import json
from typing import Iterator, Optional

import requests
from requests.adapters import HTTPAdapter

from stoopid.api.models import ChatResponse
from stoopid.utils.errors import APIError, AuthenticationError, NetworkError, RateLimitError


class OpenRouterClient:
    """Client for interacting with OpenRouter API."""

    def __init__(self, api_key: str, base_url: str = "https://openrouter.ai/api/v1", timeout: int = 30):
        """Initialize the OpenRouter client.

        Args:
            api_key: OpenRouter API key
            base_url: Base URL for the API
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        # Setup session with connection pooling
        self.session = requests.Session()
        adapter = HTTPAdapter(pool_connections=10, pool_maxsize=20)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        # Set default headers
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
        )

    def chat_completion(self, messages: list[dict], model: str) -> ChatResponse:
        """Send a chat completion request.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model identifier

        Returns:
            ChatResponse object

        Raises:
            AuthenticationError: If API key is invalid
            RateLimitError: If rate limit is exceeded
            NetworkError: If network connection fails
            APIError: For other API errors
        """
        payload = {"model": model, "messages": messages}

        try:
            response = self.session.post(
                f"{self.base_url}/chat/completions", json=payload, timeout=self.timeout
            )
        except requests.exceptions.Timeout:
            raise NetworkError("Request timed out")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Connection failed: {e}")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Request failed: {e}")

        # Handle HTTP errors
        if response.status_code == 401:
            raise AuthenticationError(
                "Authentication failed. Check your OPENROUTER_API_KEY.\n"
                "Get your API key at: https://openrouter.ai/keys"
            )
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded. Please try again later.")
        elif response.status_code >= 500:
            raise APIError(f"Server error (HTTP {response.status_code})")
        elif response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Unknown error")
            except Exception:
                error_msg = response.text or "Unknown error"
            raise APIError(f"API request failed (HTTP {response.status_code}): {error_msg}")

        # Parse response
        try:
            data = response.json()
        except json.JSONDecodeError:
            raise APIError("Invalid JSON response from API")

        return ChatResponse.from_dict(data)

    def stream_completion(
        self, messages: list[dict], model: str
    ) -> Iterator[tuple[str, Optional[ChatResponse]]]:
        """Stream a chat completion response.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model identifier

        Yields:
            Tuples of (content_chunk, final_response)
            - During streaming: (chunk, None)
            - Final yield: ("", complete_response)

        Raises:
            Same exceptions as chat_completion
        """
        payload = {"model": model, "messages": messages, "stream": True}

        try:
            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout,
                stream=True,
            )
        except requests.exceptions.Timeout:
            raise NetworkError("Request timed out")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Connection failed: {e}")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Request failed: {e}")

        # Handle HTTP errors (same as non-streaming)
        if response.status_code == 401:
            raise AuthenticationError(
                "Authentication failed. Check your OPENROUTER_API_KEY.\n"
                "Get your API key at: https://openrouter.ai/keys"
            )
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded. Please try again later.")
        elif response.status_code >= 500:
            raise APIError(f"Server error (HTTP {response.status_code})")
        elif response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Unknown error")
            except Exception:
                error_msg = response.text or "Unknown error"
            raise APIError(f"API request failed (HTTP {response.status_code}): {error_msg}")

        # Process streaming response
        full_content = ""
        final_data = {}

        for line in response.iter_lines():
            if not line:
                continue

            line = line.decode("utf-8")

            # Skip empty data lines
            if line.strip() == "data: [DONE]":
                break

            # Parse SSE format
            if line.startswith("data: "):
                try:
                    chunk_data = json.loads(line[6:])
                    final_data = chunk_data  # Keep last chunk for metadata

                    if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                        delta = chunk_data["choices"][0].get("delta", {})
                        if "content" in delta:
                            content = delta["content"]
                            full_content += content
                            yield (content, None)
                except json.JSONDecodeError:
                    continue

        # Yield final response with complete content
        if final_data:
            # Reconstruct complete response
            if "choices" in final_data:
                final_data["choices"][0]["message"] = {"content": full_content, "role": "assistant"}
            final_response = ChatResponse.from_dict(final_data)
            final_response.content = full_content  # Ensure full content is set
            yield ("", final_response)

    def close(self) -> None:
        """Close the HTTP session."""
        self.session.close()
