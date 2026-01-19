PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin

install:
	@echo "Installing stoopid to $(BINDIR)..."
	@mkdir -p $(BINDIR)
	@install -m 755 stoopid $(BINDIR)/stoopid
	@echo "Installation complete!"
	@echo ""
	@echo "Set your OpenRouter API key:"
	@echo "  export OPENROUTER_API_KEY='your-key-here'"
	@echo ""
	@echo "Optional: Copy example config to your home directory:"
	@echo "  cp .stoopidrc.example ~/.stoopidrc"
	@echo ""
	@echo "Try: stoopid 'how to use git'"

uninstall:
	@echo "Removing stoopid from $(BINDIR)..."
	@rm -f $(BINDIR)/stoopid
	@echo "Uninstallation complete!"

.PHONY: install uninstall
