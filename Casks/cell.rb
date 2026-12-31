cask "cell" do
  version "0.1.3-alpha"
  sha256 "30151939cea1c66d2ff1d5b69a2b03850ac739a4f26147520d85b8564f3def6e"

  url "https://github.com/iDevEngineer/cell/releases/download/v#{version}/Cell-v#{version}-macos-arm64.zip"
  name "Cell"
  desc "AI-native terminal for humans and agents"
  homepage "https://github.com/iDevEngineer/cell"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Cell.app"
end
