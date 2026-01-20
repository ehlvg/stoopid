class Stoopid < Formula
  include Language::Python::Virtualenv

  desc "AI-powered man pages for any question"
  homepage "https://github.com/ehlvg/stoopid"
  url "https://github.com/ehlvg/stoopid/archive/refs/tags/v1.0.0.tar.gz"
  sha256 "" # Will be updated when creating the release
  license "BSD-0-Clause"
  version "1.0.0"

  depends_on "python@3.11"

  resource "rich" do
    url "https://files.pythonhosted.org/packages/rich-13.7.0.tar.gz"
    sha256 "" # Will be filled by brew audit
  end

  resource "click" do
    url "https://files.pythonhosted.org/packages/click-8.1.0.tar.gz"
    sha256 "" # Will be filled by brew audit
  end

  resource "requests" do
    url "https://files.pythonhosted.org/packages/requests-2.31.0.tar.gz"
    sha256 "" # Will be filled by brew audit
  end

  resource "pydantic" do
    url "https://files.pythonhosted.org/packages/pydantic-2.5.0.tar.gz"
    sha256 "" # Will be filled by brew audit
  end

  resource "platformdirs" do
    url "https://files.pythonhosted.org/packages/platformdirs-4.1.0.tar.gz"
    sha256 "" # Will be filled by brew audit
  end

  def install
    virtualenv_install_with_resources
  end

  def caveats
    <<~EOS
      Set your OpenRouter API key:
        export OPENROUTER_API_KEY='your-key-here'

      Add to your shell profile (~/.bashrc, ~/.zshrc, ~/.bash_profile):
        export OPENROUTER_API_KEY='your-key-here'

      Optional: Create example config file:
        stoopid --create-example-config

      Optional: Migrate from bash version:
        stoopid --migrate-config

      Configuration is stored in:
        ~/.config/stoopid/config.toml (Linux/macOS)
    EOS
  end

  test do
    assert_match "stoopid version", shell_output("#{bin}/stoopid --version")
  end
end
