#!/bin/sh
# Invoked by Baton with a private, empty installation directory.
set -eu
[ "$BATON_OS/$BATON_ARCH" = darwin/arm64 ] || exit 10
cd "$BATON_INSTALL_DIR"
archive=obscura-aarch64-macos.tar.gz
trap 'rm -f "$archive"' EXIT
curl -q --proto '=https' --proto-redir '=https' --fail --silent --location --max-redirs 5 \
  --max-filesize 70000000 --connect-timeout 15 --max-time 420 \
  "https://github.com/h4ckf0r0day/obscura/releases/download/v0.3.0/$archive" -o "$archive" || exit 11
echo "74a613f48712f0d2668599d71819db5087e86e23617b4f4c4fbb498d71d606c8  $archive" | shasum -a 256 -c - >/dev/null || exit 12
tar -xzf "$archive" obscura obscura-worker || exit 13
for binary in obscura obscura-worker; do
  codesign --verify --strict "./$binary" || exit 14
done
cat "$BATON_PACKAGE_DIR/mcp.json"
