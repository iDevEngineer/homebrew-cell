cask "cell" do
  version "0.1.1-alpha"
  sha256 "5f90230aa3aa91f47f0a9dd272a0e1cc6d66e511cd0dd52650f4f3f688204017"

  url "https://github.com/iDevEngineer/cell/releases/download/v#{version}/Cell-v#{version}-macos-arm64.zip"
  name "Cell"
  desc "AI-native terminal for humans and agents"
  homepage "https://github.com/iDevEngineer/cell"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Cell.app"
end
