#!/bin/bash
set -euo pipefail
app="$1"
expected="${2%%-*}"
test -d "$app"
test "$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$app/Contents/Info.plist")" = com.syncedco.cell
test "$(/usr/libexec/PlistBuddy -c 'Print CFBundleShortVersionString' "$app/Contents/Info.plist")" = "$expected"
test "$(/usr/libexec/PlistBuddy -c 'Print LSMinimumSystemVersion' "$app/Contents/Info.plist")" = 15.0
test "$(/usr/bin/lipo -archs "$app/Contents/MacOS/Cell")" = arm64
test "$(/usr/bin/lipo -archs "$app/Contents/Helpers/cell-policy")" = arm64
/usr/bin/codesign --verify --deep --strict "$app"
/usr/bin/xcrun stapler validate "$app"
/usr/sbin/spctl --assess --type execute --verbose=4 "$app"
# Inspect the actual signed distribution identity, not any external keychain.
metadata="$(/usr/bin/codesign -dv --verbose=4 "$app" 2>&1)"
printf '%s\n' "$metadata" | grep -q '^Authority=Developer ID Application: SyncedCo Limited (9CAA8F3DLL)$'
printf '%s\n' "$metadata" | grep -q '^TeamIdentifier=9CAA8F3DLL$'
printf '%s\n' "$metadata" | grep -q '^CodeDirectory .*flags=.*(runtime)'
