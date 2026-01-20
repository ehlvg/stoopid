# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-01-20

### Major Refactoring: Bash → Python

This release represents a complete rewrite of Stoopid from Bash to Python with Rich, bringing modern features and beautiful terminal output.

### Added

#### Core Features
- ✨ **Beautiful Terminal Output** with Rich library
  - Colored panels and borders for man mode
  - Tree-based formatting for tldr mode
  - Syntax-highlighted code blocks for code mode
  - Live streaming updates with smooth rendering

- ⚡ **Smart Caching System**
  - File-based cache with SHA256 key generation
  - Configurable TTL (default: 1 hour)
  - Automatic cleanup of old entries
  - Instant responses for repeated queries
  - `--cache/--no-cache` flags for control
  - `--clear-cache` command to reset cache

- 🚀 **Response Streaming**
  - Real-time response display as AI generates content
  - Live markdown rendering for man mode
  - Configurable with `--stream/--no-stream` flags
  - Enabled by default for better UX

- 🔧 **Modern Configuration System**
  - TOML-based config files (`~/.config/stoopid/config.toml`)
  - Environment variable support (backward compatible)
  - Priority: CLI flags > Env vars > Config file > Defaults
  - `--show-config` command for debugging
  - `--create-example-config` to generate template

- 📦 **Professional Packaging**
  - PyPI-ready package structure
  - setuptools-based build system
  - Virtual environment support
  - Updated Homebrew formula for Python version

#### Architecture Improvements
- **Modular Design**
  - Separate modules for API, cache, config, output, prompts
  - Strategy pattern for output renderers
  - Clean separation of concerns
  - Easy to extend and test

- **Type Safety**
  - Type hints throughout the codebase
  - Pydantic models for configuration validation
  - Dataclasses for API responses

- **Error Handling**
  - Custom exception hierarchy
  - Rich-formatted error messages
  - Helpful error panels with actionable advice
  - Proper HTTP status code handling

#### Developer Experience
- **Testing**
  - pytest-based test suite
  - 22 passing tests covering core functionality
  - Test fixtures for common scenarios
  - Coverage reporting with pytest-cov

- **Code Quality Tools**
  - Black for code formatting
  - Ruff for linting
  - mypy for type checking
  - Comprehensive Makefile with dev commands

#### Migration Support
- **Automatic Config Migration**
  - `--migrate-config` command to convert old `~/.stoopidrc`
  - Automatic backup of old config
  - Preserves settings during upgrade
  - Helpful migration messages

- **Backward Compatibility**
  - Original bash script preserved as `stoopid-legacy`
  - Same command-line interface
  - Environment variables still work
  - All original modes (man, tldr, code) supported

### Changed

- **From Bash to Python 3.11+**
  - Modern language with better error handling
  - Rich ecosystem of libraries
  - Easier to maintain and extend

- **Improved Output Formatting**
  - Man mode: Beautiful panels with markdown rendering
  - TLDR mode: Tree structure with emoji icons
  - Code mode: Syntax highlighting with line numbers
  - Better readability and visual hierarchy

- **Configuration Location**
  - Old: `~/.stoopidrc` (bash-style)
  - New: `~/.config/stoopid/config.toml` (XDG Base Directory)
  - Migration tool handles conversion automatically

### Technical Details

#### New Dependencies
- `rich>=13.7` - Terminal formatting and rendering
- `click>=8.1` - CLI framework
- `requests>=2.31` - HTTP client
- `pydantic>=2.5` - Configuration validation
- `platformdirs>=4.1` - Cross-platform paths

#### Project Structure
```
stoopid/
├── stoopid/              # Main package
│   ├── api/             # OpenRouter API client
│   │   ├── client.py    # HTTP client with streaming
│   │   └── models.py    # Response data models
│   ├── cache/           # Caching system
│   │   └── manager.py   # File-based cache with TTL
│   ├── output/          # Rich renderers
│   │   └── renderers.py # Man/TLDR/Code formatters
│   ├── prompts/         # System prompts
│   │   └── templates.py # Mode-specific prompts
│   ├── utils/           # Utilities
│   │   └── errors.py    # Custom exceptions
│   ├── cli.py           # Click-based CLI
│   ├── config.py        # TOML config management
│   └── __main__.py      # Entry point
├── tests/               # Test suite
├── Formula/             # Homebrew formula
├── pyproject.toml       # Python package config
├── Makefile            # Build and dev commands
└── README.md           # Documentation
```

#### Performance
- Startup time: <0.5s
- First request: ~2-5s (API call)
- Cached request: <100ms (instant)
- Streaming: Real-time display with <100ms latency

### Removed
- Dependencies on `jq` and `curl` (replaced by Python libraries)
- Bash-specific shell scripting patterns
- Manual JSON parsing with jq

### Migration Guide

For users upgrading from the bash version:

1. **Install the new version:**
   ```bash
   brew upgrade stoopid
   # or
   pip install --upgrade stoopid
   ```

2. **Migrate your config:**
   ```bash
   stoopid --migrate-config
   ```

3. **Test it out:**
   ```bash
   stoopid "test question"
   ```

4. **Optional: Keep the old version**
   ```bash
   stoopid-legacy "question"  # Run bash version
   ```

### Credits

Built with:
- [Rich](https://github.com/Textualize/rich) for beautiful terminal output
- [Click](https://click.palletsprojects.com/) for CLI framework
- [Pydantic](https://docs.pydantic.dev/) for configuration validation
- [OpenRouter](https://openrouter.ai) for AI API access

---

## [0.1.0] - Previous

Initial bash implementation with basic man/tldr/code modes.
