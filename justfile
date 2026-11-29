set positional-arguments

# Build, configuring first with default options if needed.
build *args:
    #!/usr/bin/env bash
    set -euo pipefail
    [[ -f build.ninja ]] || just configure
    ninja "$@"

# Run configure.py. In the Nix shell, use the Nix-packaged compilers.
configure *args:
    #!/usr/bin/env bash
    set -euo pipefail
    compilers=()
    # The bundle lacks the f1 builds used by --fast-mwcc.
    if [[ -n "${IN_NIX_SHELL:-}" && " $* " != *" --fast-mwcc "* ]]; then
        out=$(nix build .#compilers --no-link --print-out-paths)
        # The link name carries the compilers version, so a version change
        # alters every compile command and Ninja rebuilds.
        name=$(basename "$out")
        link="build/${name#*-}"
        nix-store --add-root "$link" --realise "$out" >/dev/null
        compilers=(--compilers "$link")
    fi
    python configure.py "${compilers[@]}" "$@"
