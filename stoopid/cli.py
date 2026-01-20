"""Command-line interface for Stoopid."""

import sys

import click
from rich.console import Console
from rich.panel import Panel

from stoopid import __version__
from stoopid.api.client import OpenRouterClient
from stoopid.cache.manager import CacheManager
from stoopid.config import Config, create_example_config, migrate_config
from stoopid.output.renderers import OutputFormatter
from stoopid.prompts.templates import build_messages
from stoopid.utils.errors import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    NetworkError,
    RateLimitError,
    StoopidError,
)

console = Console()


def handle_error(error: Exception) -> None:
    """Display formatted error messages.

    Args:
        error: Exception to handle
    """
    if isinstance(error, AuthenticationError):
        console.print(
            Panel(
                "[bold red]Authentication Failed[/bold red]\n\n"
                "Your API key is invalid or not set.\n"
                "Get a new key at: https://openrouter.ai/keys\n\n"
                "[cyan]export OPENROUTER_API_KEY='sk-...'[/cyan]",
                border_style="red",
                title="❌ Error",
            )
        )
    elif isinstance(error, RateLimitError):
        console.print(
            Panel(
                "[bold red]Rate Limit Exceeded[/bold red]\n\n"
                "You've hit the API rate limit.\n"
                "Please wait a moment and try again.",
                border_style="red",
                title="❌ Error",
            )
        )
    elif isinstance(error, NetworkError):
        console.print(
            Panel(
                f"[bold red]Network Error[/bold red]\n\n"
                f"{error}\n\n"
                "Check your internet connection.",
                border_style="red",
                title="❌ Error",
            )
        )
    elif isinstance(error, ConfigurationError):
        console.print(
            Panel(
                f"[bold red]Configuration Error[/bold red]\n\n{error}",
                border_style="red",
                title="❌ Error",
            )
        )
    elif isinstance(error, APIError):
        console.print(
            Panel(
                f"[bold red]API Error[/bold red]\n\n{error}",
                border_style="red",
                title="❌ Error",
            )
        )
    elif isinstance(error, StoopidError):
        console.print(
            Panel(
                f"[bold red]Error[/bold red]\n\n{error}",
                border_style="red",
                title="❌ Error",
            )
        )
    else:
        # Unknown error, show full traceback
        console.print(
            Panel(
                "[bold red]Unexpected Error[/bold red]\n\n"
                "An unexpected error occurred. Please report this issue.\n\n"
                f"[dim]{type(error).__name__}: {error}[/dim]",
                border_style="red",
                title="❌ Error",
            )
        )


@click.command(context_settings=dict(help_option_names=["-h", "--help"]))
@click.argument("question", required=False)
@click.option(
    "-m",
    "--man",
    "mode",
    flag_value="man",
    help="Detailed manpage-style answer (default)",
)
@click.option(
    "-t",
    "--tldr",
    "mode",
    flag_value="tldr",
    help="Ultra-short tldr-style answer",
)
@click.option(
    "-c",
    "--code",
    "mode",
    flag_value="code",
    help="Output only executable code/commands",
)
@click.option(
    "-M",
    "--model",
    help="OpenRouter model to use",
)
@click.option(
    "-d",
    "--show-config",
    is_flag=True,
    help="Show current configuration and exit",
)
@click.option(
    "-v",
    "--version",
    is_flag=True,
    help="Show version and exit",
)
@click.option(
    "--stream/--no-stream",
    default=True,
    help="Stream response in real-time (default: enabled)",
)
@click.option(
    "--cache/--no-cache",
    default=None,
    help="Enable/disable response caching",
)
@click.option(
    "--clear-cache",
    is_flag=True,
    help="Clear all cached responses and exit",
)
@click.option(
    "--migrate-config",
    is_flag=True,
    help="Migrate config from ~/.stoopidrc to new format",
)
@click.option(
    "--create-example-config",
    is_flag=True,
    help="Create example config file",
)
def cli(
    question: str,
    mode: str,
    model: str,
    show_config: bool,
    version: bool,
    stream: bool,
    cache: bool,
    clear_cache: bool,
    migrate_config: bool,
    create_example_config: bool,
) -> None:
    """Stoopid - AI-powered man pages for any question.

    Examples:
      stoopid "how to find files"
      stoopid -t "git reset explanation"
      stoopid -c "script to rename files"
      stoopid -M "anthropic/claude-3.5-sonnet" "explain docker"
    """
    try:
        # Handle version flag
        if version:
            console.print(f"stoopid version {__version__}")
            sys.exit(0)

        # Handle config migration
        if migrate_config:
            from stoopid.config import migrate_config as do_migrate
            do_migrate()
            sys.exit(0)

        # Handle example config creation
        if create_example_config:
            create_example_config()
            sys.exit(0)

        # Load configuration
        config = Config.load()

        # Handle clear cache
        if clear_cache:
            cache_mgr = CacheManager(config.cache_dir, config.cache.ttl_seconds, config.cache.max_entries)
            cache_mgr.clear()
            sys.exit(0)

        # Handle show config
        if show_config:
            config.show_config()
            sys.exit(0)

        # Check if question is provided
        if not question:
            ctx = click.get_current_context()
            click.echo(ctx.get_help())
            sys.exit(1)

        # Apply CLI overrides to config
        if mode:
            config.general.mode = mode
        if model:
            config.general.model = model
        if cache is not None:
            config.cache.enabled = cache

        # Check API key
        if not config.api.key:
            raise ConfigurationError(
                "OPENROUTER_API_KEY environment variable is not set.\n"
                "Get your API key at: https://openrouter.ai/keys"
            )

        # Initialize components
        client = OpenRouterClient(config.api.key, config.api.base_url, config.general.timeout)
        formatter = OutputFormatter(config.general.mode)
        cache_mgr = CacheManager(config.cache_dir, config.cache.ttl_seconds, config.cache.max_entries)

        # Build messages
        messages = build_messages(question, config.general.mode)

        # Try cache first
        if config.cache.enabled:
            cache_key = cache_mgr.get_cache_key(question, config.general.mode, config.general.model)
            cached_response = cache_mgr.get(cache_key)

            if cached_response:
                console.print("[dim yellow]⚡ From cache[/dim yellow]\n")
                formatter.render(cached_response, from_cache=True)
                return

        # Make API request
        if stream:
            # Streaming response
            response_stream = client.stream_completion(messages, config.general.model)
            final_response = formatter.render_stream(response_stream)

            # Cache the final response if enabled
            if config.cache.enabled and final_response:
                cache_mgr.set(cache_key, final_response)
        else:
            # Non-streaming response
            response = client.chat_completion(messages, config.general.model)

            # Cache response if enabled
            if config.cache.enabled:
                cache_mgr.set(cache_key, response)

            formatter.render(response)

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    except StoopidError as e:
        handle_error(e)
        sys.exit(1)
    except Exception as e:
        handle_error(e)
        sys.exit(1)
