class Stoopid < Formula
  desc "AI-powered man pages for any question"
  homepage "https://github.com/ehlvg/stoopid"
  url "https://github.com/ehlvg/stoopid/archive/refs/tags/v0.1.0.tar.gz"
  sha256 "0e2ab09918732dd72feaadcb5334e1de12280c15e9ea2c10a4fc3d85e9858022" # Will be updated when creating the release
  license "BSD-0-Clause"
  version "0.1.0"

  depends_on "jq"

  def install
    bin.install "stoopid"
    doc.install "README"
    doc.install ".stoopidrc.example"
  end

  def caveats
    <<~EOS
      Set your OpenRouter API key:
        export OPENROUTER_API_KEY='your-key-here'

      Add to your shell profile (~/.bashrc, ~/.zshrc, ~/.bash_profile):
        export OPENROUTER_API_KEY='your-key-here'

      Optional: Copy example config to your home directory:
        cp #{doc}/.stoopidrc.example ~/.stoopidrc
    EOS
  end

  test do
    assert_match "stoopid version", shell_output("#{bin}/stoopid --version")
  end
end
