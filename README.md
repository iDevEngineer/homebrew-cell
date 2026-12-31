# Cell Homebrew tap

An independent Homebrew tap for [Cell](https://github.com/iDevEngineer/cell), the native AI-friendly terminal for macOS. Cell is currently a public alpha. The cask downloads the exact versioned, Developer ID-signed and Apple-notarised release from the upstream GitHub repository.

## Install

Requires Apple Silicon and macOS 15 (Sequoia) or later.

```sh
brew install --cask idevengineer/cell/cell
```

On Homebrew 6 or later, installing a fully qualified cask grants trust only to that cask, rather than all code in this third-party tap. See [Homebrew Tap Trust](https://docs.brew.sh/Tap-Trust). The equivalent explicit steps are:

```sh
brew tap idevengineer/cell
brew trust --cask idevengineer/cell/cell
brew install --cask idevengineer/cell/cell
```

The cask installs only Cell.app in Applications. It does not create a Homebrew CLI symlink, install privileged services, run post-install scripts or bypass Gatekeeper. You can inspect the small declarative definition in [Casks/cell.rb](Casks/cell.rb).

If a previous manually installed Cell.app already exists, do not force an overwrite. Quit it, back it up somewhere outside Applications and then install the cask. Keep your existing Cell settings and private workspaces.

## Optional Cell CLI

From a normal Applications installation, run Cell's own installer:

```sh
/Applications/Cell.app/Contents/Resources/Cell/scripts/install-cli.py
```

This creates `~/.local/bin/cell` only after checking for a conflicting command. Add that directory to your PATH if needed. See [Cell's distribution instructions](https://github.com/iDevEngineer/cell/blob/main/docs/distribution.md) if migrating an earlier source-based Cell installation.

The terminal itself does not require a source checkout. Agent features use Apple's system Python 3.9+ (Command Line Tools); detached managed sessions additionally require Homebrew tmux and an installed supported client.

## Update and remove

```sh
brew update
brew upgrade --cask idevengineer/cell/cell
```

Quit Cell before upgrading. To remove only the app:

```sh
brew uninstall --cask idevengineer/cell/cell
```

No zap stanza is provided. Ordinary uninstall leaves terminal configuration, workspaces, job history and SSH registry intact. The optional user-created CLI link may become dangling; remove or update it only if it points to Cell's bundled CLI.

## Maintaining the cask

After an upstream release has passed its signing and notarisation checks and the exact archive is published, update the cask with the release checksum:

```sh
./scripts/update-cask.py 0.1.1-alpha SHA256_FROM_VERIFIED_RELEASE
git diff -- Casks/cell.rb
```

The helper downloads only the versioned public GitHub release ZIP over HTTPS, verifies the supplied SHA-256, and atomically updates the local version and digest together. It refuses a downgrade, a different checksum for an existing version, an invalid version, or a cask with uncommitted changes. Re-checking the same version and hash verifies the download without editing the pin. It never commits, pushes, signs or changes Homebrew trust. Do not replace an existing release ZIP or use `sha256 :no_check`. CI validates the pinned HTTPS archive, installs the cask from the exact checked-out revision on a disposable Apple Silicon runner, verifies the installed bundle's signature, notarisation and Gatekeeper status, exercises the bundled CLI with disposable state, tests ordinary uninstall, and validates upgrades from the preceding version when the cask changes.

The workflow uses scoped cask trust, no release or signing credentials and no Homebrew-wide trust bypass. See the [Cask Cookbook](https://docs.brew.sh/Cask-Cookbook).
