"""Cache manager for storing API responses."""

import hashlib
import json
import time
from dataclasses import asdict
from pathlib import Path
from typing import Optional

from rich.console import Console

from stoopid.api.models import ChatResponse, Usage
from stoopid.utils.errors import CacheError

console = Console()


class CacheManager:
    """Manages file-based caching of API responses."""

    def __init__(self, cache_dir: Path, ttl: int = 3600, max_entries: int = 100):
        """Initialize cache manager.

        Args:
            cache_dir: Directory to store cache files
            ttl: Time-to-live in seconds
            max_entries: Maximum number of cache entries to keep
        """
        self.cache_dir = cache_dir
        self.ttl = ttl
        self.max_entries = max_entries

        # Ensure cache directory exists
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get_cache_key(self, question: str, mode: str, model: str) -> str:
        """Generate cache key from question, mode, and model.

        Args:
            question: User's question
            mode: Output mode
            model: Model identifier

        Returns:
            SHA256 hash as hex string
        """
        data = f"{question}|{mode}|{model}"
        return hashlib.sha256(data.encode()).hexdigest()

    def get(self, cache_key: str) -> Optional[ChatResponse]:
        """Get cached response if it exists and hasn't expired.

        Args:
            cache_key: Cache key hash

        Returns:
            ChatResponse if found and valid, None otherwise
        """
        cache_file = self.cache_dir / f"{cache_key}.json"

        # Check if file exists
        if not cache_file.exists():
            return None

        try:
            # Check TTL
            file_age = time.time() - cache_file.stat().st_mtime
            if file_age > self.ttl:
                # Expired, delete it
                cache_file.unlink()
                return None

            # Load and deserialize
            with open(cache_file) as f:
                data = json.load(f)

            # Reconstruct ChatResponse
            usage = Usage(**data.get("usage", {}))
            response = ChatResponse(
                content=data["content"],
                model=data["model"],
                usage=usage,
                raw_response=data.get("raw_response", {}),
            )
            return response

        except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
            # Cache file corrupted, remove it
            if cache_file.exists():
                cache_file.unlink()
            return None
        except Exception as e:
            # Other errors
            console.print(f"[yellow]Warning: Cache read error: {e}[/yellow]")
            return None

    def set(self, cache_key: str, response: ChatResponse) -> None:
        """Save response to cache.

        Args:
            cache_key: Cache key hash
            response: ChatResponse to cache
        """
        try:
            cache_file = self.cache_dir / f"{cache_key}.json"

            # Serialize response
            data = {
                "content": response.content,
                "model": response.model,
                "usage": asdict(response.usage),
                "raw_response": response.raw_response,
                "cached_at": time.time(),
            }

            # Write to cache
            with open(cache_file, "w") as f:
                json.dump(data, f, indent=2)

            # Clean up old entries if needed
            self._cleanup_old_entries()

        except Exception as e:
            # Don't fail the request if caching fails
            console.print(f"[yellow]Warning: Cache write error: {e}[/yellow]")

    def clear(self) -> int:
        """Clear all cache entries.

        Returns:
            Number of entries cleared
        """
        count = 0
        try:
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
                count += 1
            console.print(f"[green]✓ Cleared {count} cache entries[/green]")
        except Exception as e:
            raise CacheError(f"Failed to clear cache: {e}")
        return count

    def _cleanup_old_entries(self) -> None:
        """Remove oldest cache entries if max_entries is exceeded."""
        try:
            cache_files = list(self.cache_dir.glob("*.json"))

            # If under limit, nothing to do
            if len(cache_files) <= self.max_entries:
                return

            # Sort by modification time (oldest first)
            cache_files.sort(key=lambda f: f.stat().st_mtime)

            # Remove oldest entries
            entries_to_remove = len(cache_files) - self.max_entries
            for i in range(entries_to_remove):
                cache_files[i].unlink()

        except Exception as e:
            # Non-critical, just log
            console.print(f"[yellow]Warning: Cache cleanup error: {e}[/yellow]")

    def get_stats(self) -> dict:
        """Get cache statistics.

        Returns:
            Dict with cache stats
        """
        try:
            cache_files = list(self.cache_dir.glob("*.json"))
            total_size = sum(f.stat().st_size for f in cache_files)

            return {
                "entries": len(cache_files),
                "size_bytes": total_size,
                "size_mb": total_size / (1024 * 1024),
                "max_entries": self.max_entries,
                "ttl_seconds": self.ttl,
            }
        except Exception as e:
            return {"error": str(e)}
