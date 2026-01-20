"""Configuration management for Stoopid."""

import os
import shutil
import tomllib
from pathlib import Path
from typing import Optional

from platformdirs import user_config_dir
from pydantic import BaseModel, Field
from rich.console import Console

console = Console()


class GeneralConfig(BaseModel):
    """General configuration settings."""

    mode: str = Field(default="man", pattern="^(man|tldr|code)$")
    model: str = Field(default="openai/gpt-oss-120b")
    timeout: int = Field(default=30, ge=1, le=300)


class APIConfig(BaseModel):
    """API configuration settings."""

    base_url: str = Field(default="https://openrouter.ai/api/v1")
    key: Optional[str] = Field(default=None)


class CacheConfig(BaseModel):
    """Cache configuration settings."""

    enabled: bool = Field(default=True)
    ttl_seconds: int = Field(default=3600, ge=0)
    max_entries: int = Field(default=100, ge=0)


class OutputConfig(BaseModel):
    """Output formatting configuration."""

    theme: str = Field(default="default")
    pager: str = Field(default="auto")
    syntax_theme: str = Field(default="monokai")


class Config(BaseModel):
    """Main configuration class."""

    general: GeneralConfig = Field(default_factory=GeneralConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)

    @classmethod
    def load(cls) -> "Config":
        """Load configuration from file and environment variables.

        Priority: Environment variables > TOML file > Defaults
        """
        config_dir = Path(user_config_dir("stoopid"))
        config_file = config_dir / "config.toml"

        # Start with defaults
        config_data = {}

        # Load from TOML if exists
        if config_file.exists():
            with open(config_file, "rb") as f:
                config_data = tomllib.load(f)

        # Override with environment variables
        config_data = cls._apply_env_overrides(config_data)

        # Create config object
        config = cls(**config_data)

        # Load API key from environment (required)
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if api_key:
            config.api.key = api_key

        return config

    @classmethod
    def _apply_env_overrides(cls, config_data: dict) -> dict:
        """Apply environment variable overrides to config data."""
        # General settings
        if mode := os.environ.get("STOOPID_MODE"):
            if "general" not in config_data:
                config_data["general"] = {}
            config_data["general"]["mode"] = mode

        if model := os.environ.get("STOOPID_MODEL"):
            if "general" not in config_data:
                config_data["general"] = {}
            config_data["general"]["model"] = model

        if timeout := os.environ.get("STOOPID_TIMEOUT"):
            if "general" not in config_data:
                config_data["general"] = {}
            try:
                config_data["general"]["timeout"] = int(timeout)
            except ValueError:
                pass

        # Cache settings
        if cache_enabled := os.environ.get("STOOPID_CACHE"):
            if "cache" not in config_data:
                config_data["cache"] = {}
            config_data["cache"]["enabled"] = cache_enabled.lower() in ("true", "1", "yes")

        return config_data

    @property
    def cache_dir(self) -> Path:
        """Get cache directory path."""
        cache_dir = Path(user_config_dir("stoopid")) / "cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir

    @property
    def config_dir(self) -> Path:
        """Get configuration directory path."""
        config_dir = Path(user_config_dir("stoopid"))
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir

    def show_config(self) -> None:
        """Display current configuration."""
        api_key_status = "Not set"
        if self.api.key:
            api_key_status = f"Set ({self.api.key[:10]}...)"

        console.print("\n[bold cyan]Current Configuration:[/bold cyan]")
        console.print("=" * 50)
        console.print()
        console.print(f"[bold]Mode:[/bold]  {self.general.mode}")
        console.print(f"[bold]Model:[/bold] {self.general.model}")
        console.print(f"[bold]Timeout:[/bold] {self.general.timeout}s")
        console.print()
        console.print(f"[bold]API Key:[/bold] {api_key_status}")
        console.print(f"[bold]API Base URL:[/bold] {self.api.base_url}")
        console.print()
        console.print(f"[bold]Cache Enabled:[/bold] {self.cache.enabled}")
        console.print(f"[bold]Cache TTL:[/bold] {self.cache.ttl_seconds}s")
        console.print(f"[bold]Cache Directory:[/bold] {self.cache_dir}")
        console.print()
        console.print(f"[bold]Config file:[/bold] {self.config_dir / 'config.toml'}")
        console.print()
        console.print("[dim]Priority: Environment variables > TOML file > Defaults[/dim]")
        console.print()


def migrate_config() -> None:
    """Migrate configuration from old bash format to new TOML format."""
    old_config = Path.home() / ".stoopidrc"
    config_dir = Path(user_config_dir("stoopid"))
    new_config = config_dir / "config.toml"

    # Only migrate if old config exists and new doesn't
    if not old_config.exists() or new_config.exists():
        return

    console.print("[yellow]⚠  Migrating configuration from ~/.stoopidrc...[/yellow]")

    # Parse bash config
    config_data = {}
    try:
        with open(old_config) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, value = line.split("=", 1)
                    # Remove quotes
                    value = value.strip().strip('"').strip("'")
                    config_data[key.strip()] = value
    except Exception as e:
        console.print(f"[red]Error reading old config: {e}[/red]")
        return

    # Convert to TOML structure
    toml_lines = []
    toml_lines.append("# Stoopid configuration (migrated from ~/.stoopidrc)")
    toml_lines.append("")

    if any(k in config_data for k in ["STOOPID_MODE", "STOOPID_MODEL"]):
        toml_lines.append("[general]")
        if "STOOPID_MODE" in config_data:
            toml_lines.append(f'mode = "{config_data["STOOPID_MODE"]}"')
        if "STOOPID_MODEL" in config_data:
            toml_lines.append(f'model = "{config_data["STOOPID_MODEL"]}"')
        toml_lines.append("")

    # Write new config
    config_dir.mkdir(parents=True, exist_ok=True)
    with open(new_config, "w") as f:
        f.write("\n".join(toml_lines))

    # Backup old config
    backup_path = old_config.parent / f"{old_config.name}.backup"
    shutil.copy(old_config, backup_path)

    console.print("[green]✓ Configuration migrated successfully![/green]")
    console.print(f"[dim]New config: {new_config}[/dim]")
    console.print(f"[dim]Backup: {backup_path}[/dim]")
    console.print()


def create_example_config() -> None:
    """Create an example configuration file."""
    config_dir = Path(user_config_dir("stoopid"))
    example_file = config_dir / "config.toml.example"

    example_content = """# Stoopid Configuration File
# Copy to config.toml and customize

[general]
# Default output mode: man, tldr, or code
mode = "man"

# Default OpenRouter model
model = "openai/gpt-oss-120b"

# Request timeout in seconds
timeout = 30

[api]
# OpenRouter API base URL
base_url = "https://openrouter.ai/api/v1"

# Note: Set OPENROUTER_API_KEY environment variable instead of storing it here

[cache]
# Enable response caching
enabled = true

# Cache time-to-live in seconds
ttl_seconds = 3600

# Maximum number of cache entries
max_entries = 100

[output]
# Output theme
theme = "default"

# Pager mode: auto, always, never
pager = "auto"

# Syntax highlighting theme for code blocks
syntax_theme = "monokai"
"""

    config_dir.mkdir(parents=True, exist_ok=True)
    with open(example_file, "w") as f:
        f.write(example_content)

    console.print(f"[green]✓ Example config created at {example_file}[/green]")
