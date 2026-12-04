#!/usr/bin/env bash
# Select the pinned Node version without installing or upgrading dependencies.
set -e

# NVM is a shell function, so initialize it without loading personal shell files.
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
pinned_version=$(cat "$(dirname "$0")/../.nvmrc")

if [ -s "$NVM_DIR/nvm.sh" ]; then
    # Avoid selecting the user's default Node version before selecting ours.
    . "$NVM_DIR/nvm.sh" --no-use
    if ! nvm use "$pinned_version"; then
        printf 'Node %s is required; run nvm install %s separately.\n' \
            "$pinned_version" "$pinned_version" >&2
        exit 1
    fi
fi

# Support non-NVM installations only when they already match the pin.
if ! command -v node >/dev/null 2>&1 || [ "$(node --version)" != "v$pinned_version" ]; then
    printf 'Node %s is required. Select or install it before running make.\n' \
        "$pinned_version" >&2
    exit 1
fi

exec "$@"
