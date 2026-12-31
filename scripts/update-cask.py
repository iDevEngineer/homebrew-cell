#!/usr/bin/env python3
"""Verify a public Cell release archive, then update the local cask atomically."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})(?:-([a-z0-9-]+(?:\.[a-z0-9-]+)*))?")
CHECKSUM = re.compile(r"[0-9a-fA-F]{64}")


def version_key(value):
    if len(value) > 80:
        raise ValueError("Release version is too long")
    match = VERSION.fullmatch(value)
    if not match:
        raise ValueError("Expected a release version such as 0.1.1-alpha (without v)")
    major, minor, patch, prerelease = match.groups()
    parts = []
    for part in prerelease.split(".") if prerelease else ():
        if part.isdigit():
            if len(part) > 1 and part.startswith("0"):
                raise ValueError("Numeric prerelease identifiers cannot have leading zeroes")
            parts.append((0, int(part)))
        else:
            parts.append((1, part))
    # Stable version sorts after its prereleases; numeric identifiers sort
    # numerically and before non-numeric identifiers, following SemVer.
    return int(major), int(minor), int(patch), prerelease is None, tuple(parts)


def metadata(path):
    result = subprocess.run([sys.executable, ROOT/"scripts/cask-metadata.py", path],
                            check=True, text=True, capture_output=True)
    return dict(line.split("=", 1) for line in result.stdout.splitlines())


def verify_download(url, expected):
    # No ambient curl configuration, credentials, insecure redirect or user URL.
    # Only public, versioned release assets reach this function.
    with tempfile.TemporaryDirectory(prefix="cell-cask-check-") as directory:
        archive = Path(directory)/"Cell.zip"
        subprocess.run(["/usr/bin/curl", "-q", "--fail", "--silent", "--show-error", "--location",
                        "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "5",
                        "--connect-timeout", "15", "--max-time", "120", "--max-filesize", "200000000",
                        "--output", str(archive), url], check=True)
        digest = hashlib.sha256()
        with archive.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError("Downloaded archive checksum differs; cask unchanged")


def clean_cask(root):
    path = root/"Casks/cell.rb"
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError("Cask must be a regular tracked file")
    status = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", "Casks/cell.rb"],
                            check=True, text=True, capture_output=True).stdout
    if status:
        raise ValueError("Cask has existing changes; commit or review them first")
    subprocess.run(["git", "-C", root, "ls-files", "--error-unmatch", "Casks/cell.rb"],
                   check=True, capture_output=True)
    return path


def update(root, version, checksum, fetch=verify_download):
    new_key = version_key(version)
    if not CHECKSUM.fullmatch(checksum):
        raise ValueError("Expected exactly 64 hexadecimal SHA-256 characters")
    checksum = checksum.lower()
    path = clean_cask(root)
    original = path.read_bytes()
    current = metadata(path)
    old_version, old_sha = current["version"], current["sha256"]
    old_key = version_key(old_version)
    if new_key < old_key:
        raise ValueError("Refusing a release downgrade")
    if new_key == old_key and (version != old_version or checksum != old_sha):
        raise ValueError("Refusing to replace an existing release's version or checksum")
    url = f"https://github.com/iDevEngineer/cell/releases/download/v{version}/Cell-v{version}-macos-arm64.zip"
    # Verify before writing even when checking the currently pinned release.
    fetch(url, checksum)
    if new_key == old_key:
        print(f"Verified the existing pin {version}; no changes.")
        return
    text = original.decode("utf-8")
    text = text.replace(f'  version "{old_version}"\n', f'  version "{version}"\n', 1)
    text = text.replace(f'  sha256 "{old_sha}"\n', f'  sha256 "{checksum}"\n', 1)
    # Reuse the exact declarative cask validator; never evaluate Ruby here.
    # Write to a private temporary file in the same directory for atomic replace.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".cell-update-",
                                     mode="w", encoding="utf-8", delete=False) as staged:
        temp = Path(staged.name)
        staged.write(text)
    try:
        candidate = metadata(temp)
        if candidate != {"version":version, "sha256":checksum, "url":url}:
            raise ValueError("Candidate cask metadata failed validation")
        if path.is_symlink() or path.read_bytes() != original or clean_cask(root) != path:
            raise ValueError("Cask changed during download; refusing overwrite")
        # Preserve original file mode; new file remains local until reviewed.
        temp.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    print(f"Verified {url}\nSHA-256 {checksum}\nUpdated local cask {old_version} -> {version}; review git diff before committing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="Exact upstream release version without leading v")
    parser.add_argument("sha256", help="SHA-256 from the verified release artifact")
    args = parser.parse_args()
    try:
        update(ROOT, args.version, args.sha256)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        if isinstance(exc, subprocess.CalledProcessError):
            print(f"Verification command failed (exit {exc.returncode}); cask unchanged.", file=sys.stderr)
        else:
            print(str(exc), file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
