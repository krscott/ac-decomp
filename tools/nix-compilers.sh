#!/usr/bin/env bash
# Link build/compilers to the flake's compilers and print their store path. The
# link is a GC root. A build/compilers that is not a symlink is left in place.
set -euo pipefail
shopt -s failglob
cd "$(dirname "$0")/.."

link=(--out-link build/compilers)
if [[ -e build/compilers && ! -L build/compilers ]]; then
    printf '%s\n' "build/compilers is not a symlink, so it was left in place. Remove it to use the Nix compilers." >&2
    link=(--no-link)
elif [[ -L build/compilers && $(readlink build/compilers) != /nix/store/* ]]; then
    # nix build only replaces a link into the store.
    rm build/compilers
fi
mkdir -p build
if ! out=$(nix build --no-warn-dirty .#compilers "${link[@]}" --print-out-paths); then
    name=$(nix eval --no-warn-dirty --raw .#compilers.archive.name)
    printf '%s\n' \
        "Could not get the pinned CodeWarrior compilers ($name)." \
        "If the download failed and you have a copy of $name, add it to the" \
        "Nix store from this checkout, outside the Nix shell, then retry:" \
        "" \
        "    nix run --inputs-from . nixpkgs#just -- add-compilers <zip-path>" >&2
    exit 1
fi
printf '%s\n' "$out"
