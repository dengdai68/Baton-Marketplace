#!/bin/sh
set -eu
cd "$BATON_INSTALL_DIR"
if [ ! -f "$HOME/.config/obscura/identities/baton/identity.json" ]; then
  ./obscura identity add baton >/dev/null || [ -f "$HOME/.config/obscura/identities/baton/identity.json" ]
fi
exec ./obscura mcp --identity baton
