# Stoopid

> AI-powered man pages for any question

**Stoopid** is a modern CLI tool that generates beautiful, terminal-native documentation for any question using AI. Get instant manuals, quick references, or executable code - all in your terminal.

## Features

- 🎨 **Beautiful Terminal Output** - Rich formatting with colors, panels, and syntax highlighting
- ⚡ **Smart Caching** - Instant responses for repeated queries
- 🚀 **Streaming Responses** - See answers as they're generated
- 📖 **Three Output Modes**:
  - `man` - Detailed manpage-style articles
  - `tldr` - Ultra-short quick references
  - `code` - Ready-to-execute code snippets
- 🔧 **Flexible Configuration** - TOML config files + environment variables
- 💾 **Local Caching** - Save API calls and get instant responses

## Installation

### Homebrew (macOS/Linux)

```bash
brew tap ehlvg/stoopid
brew install stoopid
```

### pip

```bash
pip install stoopid
```

### From Source

```bash
git clone https://github.com/ehlvg/stoopid
cd stoopid
pip install -e .
```

## Quick Start

1. Get your API key from [OpenRouter](https://openrouter.ai/keys)

2. Set your API key:
```bash
export OPENROUTER_API_KEY='your-key-here'
```

3. Ask anything:
```bash
stoopid "how to find files in linux"
```

## Usage

### Basic Examples

```bash
# Detailed explanation (default)
stoopid "how to use docker"

# Quick tldr-style reference
stoopid -t "git reset explanation"

# Get executable code
stoopid -c "bash script to backup directory"

# Use a specific model
stoopid -M "anthropic/claude-3.5-sonnet" "explain quantum computing"
```

### Command-Line Options

```
Options:
  -m, --man              Detailed manpage-style answer (default)
  -t, --tldr             Ultra-short tldr-style answer
  -c, --code             Output only executable code/commands
  -M, --model MODEL      OpenRouter model to use
  -d, --show-config      Show current configuration
  -v, --version          Show version
  --stream/--no-stream   Stream response in real-time (default: enabled)
  --cache/--no-cache     Enable/disable caching
  --clear-cache          Clear all cached responses
  --migrate-config       Migrate from bash version config
  --create-example-config Create example config file
  -h, --help             Show help message
```

## Configuration

### Configuration File

Create `~/.config/stoopid/config.toml`:

```toml
[general]
mode = "man"                      # man, tldr, or code
model = "openai/gpt-oss-120b"    # Default model
timeout = 30                      # Request timeout in seconds

[cache]
enabled = true                    # Enable caching
ttl_seconds = 3600               # Cache TTL (1 hour)
max_entries = 100                # Max cache entries

[output]
theme = "default"                # Output theme
syntax_theme = "monokai"         # Syntax highlighting theme
```

Generate example config:
```bash
stoopid --create-example-config
```

### Environment Variables

- `OPENROUTER_API_KEY` - Your API key (required)
- `STOOPID_MODE` - Default mode (man/tldr/code)
- `STOOPID_MODEL` - Default model
- `STOOPID_CACHE` - Enable caching (true/false)

Priority: CLI flags > Environment variables > Config file > Defaults

## Models

Recommended models:

| Model | Description | Speed | Cost |
|-------|-------------|-------|------|
| `openai/gpt-oss-120b` | Free tier (default) | Fast | Free |
| `google/gemini-2.0-flash-lite` | Very fast | Very Fast | Low |
| `anthropic/claude-3.5-sonnet` | High quality | Medium | Medium |
| `qwen/qwen-2.5-72b-instruct` | Balanced | Fast | Low |

Use `-M` flag to specify a model:
```bash
stoopid -M "anthropic/claude-3.5-sonnet" "your question"
```

## Caching

Stoopid caches responses to save API calls and provide instant results:

```bash
# First request hits the API
stoopid "how to use git"

# Subsequent identical requests are instant
stoopid "how to use git"  # ⚡ From cache

# Clear cache when needed
stoopid --clear-cache
```

Cache location: `~/.config/stoopid/cache/`

## Migration from Bash Version

If you're upgrading from the bash version:

```bash
# Migrate your config automatically
stoopid --migrate-config

# The bash script is preserved as stoopid-legacy
stoopid-legacy "question"  # Use old version if needed
```

Your old `~/.stoopidrc` will be backed up to `~/.stoopidrc.backup`.

## Development

### Setup

```bash
# Clone repo
git clone https://github.com/ehlvg/stoopid
cd stoopid

# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=stoopid --cov-report=term-missing

# Format code
black stoopid tests

# Lint
ruff check stoopid tests

# Type check
mypy stoopid
```

### Project Structure

```
stoopid/
├── stoopid/              # Main package
│   ├── api/             # OpenRouter API client
│   ├── cache/           # Response caching
│   ├── output/          # Rich formatters & renderers
│   ├── prompts/         # System prompts
│   ├── utils/           # Utilities & errors
│   ├── cli.py           # CLI interface
│   ├── config.py        # Configuration management
│   └── __main__.py      # Entry point
├── tests/               # Test suite
├── Formula/             # Homebrew formula
└── pyproject.toml       # Project configuration
```

## Architecture

- **Config Management**: Pydantic models with TOML support
- **API Client**: Streaming & non-streaming OpenRouter client
- **Output Rendering**: Strategy pattern with Rich-based renderers
- **Caching**: File-based SHA256-keyed cache with TTL
- **CLI**: Click-based declarative interface

## FAQ

**Q: Why is the first request slow but subsequent ones instant?**
A: Stoopid caches responses. The first request hits the API, but identical questions are served from cache instantly.

**Q: Can I use it without internet?**
A: No, Stoopid requires internet to query the OpenRouter API. However, cached responses work offline.

**Q: How much does it cost?**
A: The default model (`openai/gpt-oss-120b`) is free. Premium models have varying costs on OpenRouter.

**Q: How do I disable streaming?**
A: Use the `--no-stream` flag: `stoopid --no-stream "question"`

**Q: Where is my config stored?**
A: `~/.config/stoopid/config.toml` on Linux/macOS

## License

BSD-0-Clause (Free for any use)

## Credits

Created for answering stupid questions intelligently.

Powered by [OpenRouter](https://openrouter.ai) and [Rich](https://github.com/Textualize/rich).

## Links

- [GitHub Repository](https://github.com/ehlvg/stoopid)
- [OpenRouter API](https://openrouter.ai)
- [Report Issues](https://github.com/ehlvg/stoopid/issues)
