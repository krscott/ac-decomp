set positional-arguments

# Run ninja, configuring first with default options if needed.
build *args:
    #!/usr/bin/env bash
    set -euo pipefail
    if [[ ! -f build.ninja ]]; then
        "{{just_executable()}}" configure
    elif [[ -n "${AC_DECOMP_NIX_SHELL:-}" ]] && grep -q 'build/codewarrior-compilers-' build.ninja; then
        # Restores a deleted link, and catches a compilers version change.
        link=$(tools/nix-compilers.sh)
        if ! grep -qF -- "--compilers $link" build.ninja; then
            printf '%s\n' "The compilers version changed. Re-run \`just configure\` with your configure arguments." >&2
            exit 1
        fi
    fi
    ninja "$@"

# Run configure.py. In the Nix shell, add the Nix-packaged compilers.
configure *args:
    #!/usr/bin/env bash
    set -euo pipefail
    use_nix=${AC_DECOMP_NIX_SHELL:-}
    for arg in "$@"; do
        case $arg in
            # The bundle lacks the f1 builds used by --fast-mwcc.
            -h | --help | --compilers | --compilers=* | --fast*) use_nix= ;;
        esac
    done
    if [[ -n $use_nix ]]; then
        link=$(tools/nix-compilers.sh)
        set -- --compilers "$link" "$@"
    fi
    python configure.py "$@"
