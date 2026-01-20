"""Output renderers using Rich for beautiful terminal formatting."""

from abc import ABC, abstractmethod
from typing import Optional

from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.tree import Tree

from stoopid.api.models import ChatResponse

console = Console()


class OutputRenderer(ABC):
    """Abstract base class for output renderers."""

    @abstractmethod
    def render(self, response: ChatResponse, from_cache: bool = False) -> None:
        """Render the response.

        Args:
            response: ChatResponse object
            from_cache: Whether response came from cache
        """
        pass

    @abstractmethod
    def render_stream(self, content_stream: iter, final_response: Optional[ChatResponse] = None) -> Optional[ChatResponse]:
        """Render streaming response.

        Args:
            content_stream: Iterator of content chunks
            final_response: Final complete response (optional)

        Returns:
            Final ChatResponse if available
        """
        pass


class ManRenderer(OutputRenderer):
    """Renderer for detailed man-page style output."""

    def render(self, response: ChatResponse, from_cache: bool = False) -> None:
        """Render detailed response in a panel with markdown formatting."""
        # Render main content as markdown
        content_md = Markdown(response.content)

        console.print(
            Panel(
                content_md,
                title="[bold cyan]Stoopid Manual[/bold cyan]",
                border_style="cyan",
                padding=(1, 2),
            )
        )

        # Render metadata
        metadata_parts = [f"[dim]Model: {response.model}[/dim]"]
        if response.usage.total_tokens > 0:
            metadata_parts.append(f"[dim]Tokens: {response.usage.total_tokens}[/dim]")
        if from_cache:
            metadata_parts.append("[dim yellow]⚡ From cache[/dim yellow]")

        console.print(" | ".join(metadata_parts))

    def render_stream(self, content_stream: iter, final_response: Optional[ChatResponse] = None) -> Optional[ChatResponse]:
        """Render streaming response with live markdown updates."""
        with Live(console=console, auto_refresh=True, refresh_per_second=10) as live:
            buffer = ""
            for chunk, final in content_stream:
                if chunk:
                    buffer += chunk
                    content_md = Markdown(buffer)
                    panel = Panel(
                        content_md,
                        title="[bold cyan]Stoopid Manual[/bold cyan]",
                        border_style="cyan",
                        padding=(1, 2),
                    )
                    live.update(panel)

                if final:
                    final_response = final

        # Render metadata after streaming completes
        if final_response:
            metadata_parts = [f"[dim]Model: {final_response.model}[/dim]"]
            if final_response.usage.total_tokens > 0:
                metadata_parts.append(f"[dim]Tokens: {final_response.usage.total_tokens}[/dim]")
            console.print(" | ".join(metadata_parts))

        return final_response


class TldrRenderer(OutputRenderer):
    """Renderer for ultra-short tldr-style output."""

    def render(self, response: ChatResponse, from_cache: bool = False) -> None:
        """Render short response as a tree structure."""
        tree = Tree("📖 [bold cyan]Quick Answer[/bold cyan]")

        # Split content into lines and add to tree
        lines = response.content.strip().split("\n")
        for line in lines:
            if line.strip():
                tree.add(line.strip())

        console.print(tree)
        console.print()

        # Render metadata
        metadata_parts = [f"[dim]Model: {response.model}[/dim]"]
        if from_cache:
            metadata_parts.append("[dim yellow]⚡ From cache[/dim yellow]")
        console.print(" | ".join(metadata_parts))

    def render_stream(self, content_stream: iter, final_response: Optional[ChatResponse] = None) -> Optional[ChatResponse]:
        """Render streaming tldr response."""
        # For tldr, we'll accumulate and render at the end
        buffer = ""
        for chunk, final in content_stream:
            if chunk:
                buffer += chunk
            if final:
                final_response = final

        # Render complete response
        tree = Tree("📖 [bold cyan]Quick Answer[/bold cyan]")
        lines = buffer.strip().split("\n")
        for line in lines:
            if line.strip():
                tree.add(line.strip())

        console.print(tree)
        console.print()

        # Render metadata
        if final_response:
            metadata_parts = [f"[dim]Model: {final_response.model}[/dim]"]
            if final_response.usage.total_tokens > 0:
                metadata_parts.append(f"[dim]Tokens: {final_response.usage.total_tokens}[/dim]")
            console.print(" | ".join(metadata_parts))

        return final_response


class CodeRenderer(OutputRenderer):
    """Renderer for executable code output."""

    def render(self, response: ChatResponse, from_cache: bool = False) -> None:
        """Render code with syntax highlighting."""
        # Detect language (simple heuristic)
        language = self._detect_language(response.content)

        syntax = Syntax(
            response.content,
            language,
            theme="monokai",
            line_numbers=True,
            background_color="default",
        )

        console.print(
            Panel(
                syntax,
                title="[bold green]Ready to Execute[/bold green]",
                border_style="green",
                padding=(1, 1),
            )
        )

        # Render metadata
        metadata_parts = [f"[dim]Model: {response.model}[/dim]", f"[dim]Language: {language}[/dim]"]
        if from_cache:
            metadata_parts.append("[dim yellow]⚡ From cache[/dim yellow]")
        console.print(" | ".join(metadata_parts))

    def render_stream(self, content_stream: iter, final_response: Optional[ChatResponse] = None) -> Optional[ChatResponse]:
        """Render streaming code response."""
        buffer = ""
        for chunk, final in content_stream:
            if chunk:
                buffer += chunk
            if final:
                final_response = final

        # Detect language and render complete code
        language = self._detect_language(buffer)
        syntax = Syntax(
            buffer,
            language,
            theme="monokai",
            line_numbers=True,
            background_color="default",
        )

        console.print(
            Panel(
                syntax,
                title="[bold green]Ready to Execute[/bold green]",
                border_style="green",
                padding=(1, 1),
            )
        )

        # Render metadata
        if final_response:
            metadata_parts = [
                f"[dim]Model: {final_response.model}[/dim]",
                f"[dim]Language: {language}[/dim]",
            ]
            if final_response.usage.total_tokens > 0:
                metadata_parts.append(f"[dim]Tokens: {final_response.usage.total_tokens}[/dim]")
            console.print(" | ".join(metadata_parts))

        return final_response

    def _detect_language(self, code: str) -> str:
        """Detect programming language from code content.

        Args:
            code: Code string

        Returns:
            Language name for syntax highlighting
        """
        code_lower = code.lower().strip()

        # Simple heuristics for language detection
        if code.startswith("#!/bin/bash") or code.startswith("#!/bin/sh"):
            return "bash"
        elif "def " in code and ("import " in code or "from " in code):
            return "python"
        elif "function " in code or "const " in code or "let " in code:
            return "javascript"
        elif "package main" in code or "func " in code:
            return "go"
        elif "#include" in code:
            return "c"
        elif "public class" in code or "public static void" in code:
            return "java"
        elif "fn " in code and ("let " in code or "use " in code):
            return "rust"
        # Default to bash for shell commands
        elif any(cmd in code_lower for cmd in ["ls ", "cd ", "mkdir ", "rm ", "cp ", "mv ", "chmod "]):
            return "bash"
        else:
            return "bash"  # Default fallback


class OutputFormatter:
    """Orchestrator for output formatting."""

    def __init__(self, mode: str):
        """Initialize formatter with mode.

        Args:
            mode: Output mode (man, tldr, code)
        """
        self.renderer = self._get_renderer(mode)

    def _get_renderer(self, mode: str) -> OutputRenderer:
        """Get appropriate renderer for mode."""
        renderers = {
            "man": ManRenderer(),
            "tldr": TldrRenderer(),
            "code": CodeRenderer(),
        }
        return renderers.get(mode, ManRenderer())

    def render(self, response: ChatResponse, from_cache: bool = False) -> None:
        """Render a complete response."""
        self.renderer.render(response, from_cache)

    def render_stream(self, content_stream: iter, final_response: Optional[ChatResponse] = None) -> Optional[ChatResponse]:
        """Render a streaming response."""
        return self.renderer.render_stream(content_stream, final_response)
