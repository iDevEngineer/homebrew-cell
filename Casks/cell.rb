cask "cell" do
  version "0.1.2-alpha"
  sha256 "b8a04ae8004ca3473e99d57194d400701f2c174320c29d33b13bea83ff55d65b"

  url "https://github.com/iDevEngineer/cell/releases/download/v#{version}/Cell-v#{version}-macos-arm64.zip"
  name "Cell"
  desc "AI-native terminal for humans and agents"
  homepage "https://github.com/iDevEngineer/cell"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Cell.app"
end
