#!/usr/bin/env bash
# Link the flake's compilers into build/ and print the link path. The link is
# a GC root, and its name carries the compilers version so that a version
# change alters every compile command and Ninja rebuilds.
set -euo pipefail
shopt -s failglob

out=$(nix build .#compilers --no-link --print-out-paths)
name=$(basename "$out")
name=${name#*-}
nix-store --add-root "build/$name" --realise "$out" >/dev/null
# Links to other versions would keep old bundles from being garbage collected.
find build -maxdepth 1 -type l -name 'codewarrior-compilers-*' ! -name "$name" -delete
printf '%s\n' "build/$name"
