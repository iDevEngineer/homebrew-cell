#!/usr/bin/env python3
"""Validate the tap's intentionally minimal declarative cask and print metadata."""
import re
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text(encoding="utf-8")
# Keep this tap declarative: an accidental flight step, binary shim, zap or
# dynamic Ruby expression must fail before CI evaluates it.
pattern = r'''cask "cell" do
  version "([0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9.-]+)?)"
  sha256 "([0-9a-f]{64})"

  url "https://github\.com/iDevEngineer/cell/releases/download/v#\{version\}/Cell-v#\{version\}-macos-arm64\.zip"
  name "Cell"
  desc "AI-native terminal for humans and agents"
  homepage "https://github\.com/iDevEngineer/cell"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Cell\.app"
end
'''
match = re.fullmatch(pattern, source)
if not match:
    raise SystemExit("Unexpected Cell cask contents: review the declarative cask before testing.")
version, checksum = match.groups()
url = f"https://github.com/iDevEngineer/cell/releases/download/v{version}/Cell-v{version}-macos-arm64.zip"
fields = {"version":version, "sha256":checksum, "url":url}
if len(sys.argv) == 3 and sys.argv[2] in fields:
    print(fields[sys.argv[2]])
elif len(sys.argv) == 2:
    for key, value in fields.items():
        print(f"{key}={value}")
else:
    raise SystemExit("Usage: cask-metadata.py CASK [version|sha256|url]")
