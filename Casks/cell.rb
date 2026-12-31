cask "cell" do
  version "0.1.0-alpha"
  sha256 "1c2151fc3a7f139c808e8f963ba385dae6367458ba9946eba062fe5129b35dfc"

  url "https://github.com/iDevEngineer/cell/releases/download/v#{version}/Cell-v#{version}-macos-arm64.zip"
  name "Cell"
  desc "AI-native terminal for humans and agents"
  homepage "https://github.com/iDevEngineer/cell"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Cell.app"
end
