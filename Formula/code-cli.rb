class CodeCli < Formula
  desc "Clone repositories and open projects in an IDE, terminal or browser"
  homepage "https://github.com/Mmx233/CodeCli"
  license "AGPL-3.0-only"

  livecheck do
    url :stable
    strategy :github_latest
  end

  depends_on "git"

  on_macos do
    depends_on macos: :ventura

    on_arm do
      url "https://github.com/Mmx233/CodeCli/releases/download/v2.0.2/code_darwin_arm64.tar.gz"
      sha256 "320a745cb06a7f93adf08664eea1ebb227a2f0a6d5f9f32da9875f38c4a402f2"
    end

    on_intel do
      url "https://github.com/Mmx233/CodeCli/releases/download/v2.0.2/code_darwin_amd64.tar.gz"
      sha256 "e4dc0ba238229c42238fcd54969174f283b45d093ed910b00ce1794b481d1472"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/Mmx233/CodeCli/releases/download/v2.0.2/code_linux_arm64.tar.gz"
      sha256 "1988cc759c1f1a0ae4c251c995447b141f88754ea2742a9b0369004a2ab8f233"
    end

    on_intel do
      url "https://github.com/Mmx233/CodeCli/releases/download/v2.0.2/code_linux_amd64.tar.gz"
      sha256 "092aecc6f4a93ce948abffc6e9428d5e8deb70b7e3224f4ac8138bc1f90c6eb3"
    end
  end

  def install
    bin.install "code"
  end

  def caveats
    <<~EOS
      This installs a code executable, which shares its name with the VS Code launcher.
      Existing code links are not overwritten automatically.
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/code --version")
    assert_equal testpath.to_s, shell_output("#{bin}/code pwd").strip
  end
end
