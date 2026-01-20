.PHONY: install uninstall dev test clean lint format

# Installation
install:
	@echo "Installing stoopid..."
	pip install .
	@echo ""
	@echo "Installation complete!"
	@echo ""
	@echo "Set your OpenRouter API key:"
	@echo "  export OPENROUTER_API_KEY='your-key-here'"
	@echo ""
	@echo "Create example config:"
	@echo "  stoopid --create-example-config"
	@echo ""
	@echo "Try: stoopid 'how to use git'"

uninstall:
	@echo "Uninstalling stoopid..."
	pip uninstall -y stoopid
	@echo "Uninstallation complete!"

# Development
dev:
	@echo "Installing stoopid in development mode..."
	pip install -e ".[dev]"
	@echo "Development installation complete!"

# Testing
test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=stoopid --cov-report=term-missing

# Code quality
lint:
	ruff check stoopid tests

format:
	black stoopid tests

typecheck:
	mypy stoopid

# Cleanup
clean:
	@echo "Cleaning up..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "Cleanup complete!"

# Build
build:
	python3 -m build

# Legacy bash version
install-legacy:
	@echo "Installing legacy bash version to $(PREFIX)/bin..."
	@mkdir -p $(PREFIX)/bin
	@install -m 755 stoopid-legacy $(PREFIX)/bin/stoopid-legacy
	@echo "Legacy version installed as 'stoopid-legacy'"
