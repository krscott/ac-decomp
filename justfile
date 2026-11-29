set positional-arguments

# Run ninja, configuring first with default options if needed.
build *args:
    #!/usr/bin/env bash
    set -euo pipefail
    shopt -s failglob
    if [[ ! -f build.ninja ]]; then
        "{{just_executable()}}" configure
    elif [[ -n "${AC_DECOMP_NIX_SHELL:-}" ]] && grep -q '^configure_args = --compilers build/nix/' build.ninja; then
        # Restores a deleted link, and catches a compilers version change.
        link=$(tools/nix-compilers.sh)
        if ! grep -qE "^configure_args = --compilers $link( |\$)" build.ninja; then
            printf '%s\n' "The compilers version changed. Re-run \`just configure\` with your configure arguments." >&2
            exit 1
        fi
    fi
    ninja "$@"

# Run configure.py. In the Nix shell, add the Nix-packaged compilers.
configure *args:
    #!/usr/bin/env bash
    set -euo pipefail
    shopt -s failglob
    use_nix=${AC_DECOMP_NIX_SHELL:-}
    for arg in "$@"; do
        opt=${arg%%=*}
        if [[ $opt == -h ]]; then
            use_nix=
        fi
        # configure.py accepts unambiguous prefixes of long options. The
        # bundle lacks the f1 builds used by --fast-mwcc.
        for skip in --help --compilers --fast-mwcc; do
            if [[ $opt == --?* && $skip == "$opt"* ]]; then
                use_nix=
            fi
        done
    done
    if [[ -n $use_nix ]]; then
        link=$(tools/nix-compilers.sh)
        set -- --compilers "$link" "$@"
    fi
    python configure.py "$@"
