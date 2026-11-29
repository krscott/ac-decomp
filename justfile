set positional-arguments

# Run ninja, configuring first with default options if needed.
build *args:
    #!/usr/bin/env bash
    set -euo pipefail
    shopt -s failglob
    if [[ ! -f build.ninja ]]; then
        "{{just_executable()}}" configure
    elif [[ -n "${AC_DECOMP_NIX_SHELL:-}" ]] && grep -qE '^configure_args = --compilers build/compilers( |$)' build.ninja; then
        # Restores a deleted link and follows a compilers change, such as a
        # new version or a nixpkgs update, by reconfiguring when build.ninja
        # names other compilers. This uses the shell's Python, because the
        # one recorded in build.ninja may be gone.
        tools/nix-compilers.sh
        if [[ -L build/compilers ]] && ! grep -qF "$(realpath build/compilers)/" build.ninja; then
            # The recorded command is `"<python>" configure.py <args>`.
            cmd=$(ninja -t commands -s build.ninja)
            if [[ $cmd != \"*\"\ * ]]; then
                printf 'Unexpected configure command in build.ninja: %s\n' "$cmd" >&2
                exit 1
            fi
            sh -c "python ${cmd#\"*\" }"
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
        tools/nix-compilers.sh
        # Not a link if a real directory was left in place.
        if [[ -L build/compilers ]]; then
            set -- --compilers build/compilers "$@"
        fi
    fi
    python configure.py "$@"

# Add a copy of the pinned compilers archive to the Nix store.
add-compilers zip:
    #!/usr/bin/env bash
    set -euo pipefail
    shopt -s failglob
    zip=$1
    if [[ $zip != /* ]]; then
        zip={{quote(invocation_directory())}}/$zip
    fi
    if [[ ! -f $zip || ! -r $zip ]]; then
        printf 'Cannot read %s.\n' "$1" >&2
        exit 1
    fi
    pin=$(nix eval --no-warn-dirty --raw .#compilers.archive \
        --apply 'a: "${a.name} ${a.outputHash}"')
    read -r name hash <<<"$pin"
    actual=$(nix hash file --type sha256 "$zip")
    if [[ $actual != "$hash" ]]; then
        printf '%s\n' \
            "$1 has hash $actual," \
            "but flake.nix pins $hash for $name." \
            "Use an unmodified copy of $name." >&2
        exit 1
    fi
    added=$(nix store add --mode flat --hash-algo sha256 --name "$name" "$zip")
    printf 'Added %s as %s. Enter the Nix shell again.\n' "$1" "$added"
