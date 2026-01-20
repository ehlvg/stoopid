# Legacy Bash Version

This directory contains the **original bash implementation** of Stoopid (v0.1.0).

**⚠️ Note:** This version is no longer maintained. Please use the modern [Python version](../) instead.

## What's Here

### Files

- **`stoopid-legacy`** - Original bash script
- **`install.sh`** - Bash installation script
- **`.stoopidrc.example`** - Example configuration file
- **`README`** - Original documentation

### Why Keep This?

This legacy version is preserved for:
- **Historical reference** - Understanding the project's evolution
- **Compatibility** - Users who prefer bash or can't use Python
- **Learning** - Comparing the bash and Python implementations

## Using the Legacy Version

### Requirements

- Bash 4.0+
- `jq` (JSON processor)
- `curl`
- OpenRouter API key

### Installation

```bash
# From this directory
chmod +x stoopid-legacy
cp stoopid-legacy /usr/local/bin/stoopid-legacy

# Or use the install script
./install.sh
```

### Configuration

```bash
# Copy example config
cp .stoopidrc.example ~/.stoopidrc

# Edit with your preferences
vim ~/.stoopidrc

# Set API key
export OPENROUTER_API_KEY='your-key-here'
```

### Usage

```bash
# Basic usage
stoopid-legacy "how to use git"

# TLDR mode
stoopid-legacy -t "docker basics"

# Code mode
stoopid-legacy -c "python hello world"
```

## Limitations

The bash version has several limitations compared to the Python version:

| Feature | Bash (v0.1.0) | Python (v1.0.0) |
|---------|---------------|-----------------|
| Beautiful output | ❌ Plain text | ✅ Rich formatting |
| Streaming | ❌ No | ✅ Yes |
| Caching | ❌ No | ✅ Yes |
| Config format | Shell variables | TOML |
| Error handling | Basic | Comprehensive |
| Type safety | ❌ No | ✅ Yes |
| Tests | ❌ No | ✅ 22+ tests |
| Startup time | ~0.2s | ~0.5s |
| Dependencies | jq, curl | Python 3.11+ |

## Migration

To migrate from bash to Python version:

```bash
# Install Python version
pip install stoopid

# Migrate your config
stoopid --migrate-config

# Your old .stoopidrc will be automatically converted
```

## Version History

### v0.1.0 (Original Release)
- Basic man/tldr/code modes
- OpenRouter API integration
- Simple configuration
- Shell-based implementation

## Credits

Original bash implementation by the Stoopid contributors.

---

**For the current version, see the [main README](../README.md).**
