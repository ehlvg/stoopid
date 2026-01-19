#!/usr/bin/env bash
# Simple installation script for stoopid

set -e

PREFIX="${PREFIX:-/usr/local}"
BINDIR="$PREFIX/bin"

echo "Installing stoopid to $BINDIR..."
mkdir -p "$BINDIR"
cp stoopid "$BINDIR/stoopid"
chmod +x "$BINDIR/stoopid"

echo "Installation complete!"
echo ""
echo "Set your OpenRouter API key:"
echo "  export OPENROUTER_API_KEY='your-key-here'"
echo ""
echo "Add to your shell profile (~/.bashrc, ~/.zshrc, ~/.bash_profile):"
echo "  export OPENROUTER_API_KEY='your-key-here'"
echo ""
echo "Optional: Copy example config to your home directory:"
echo "  cp .stoopidrc.example ~/.stoopidrc"
echo ""
echo "Try: stoopid 'how to use git'"
