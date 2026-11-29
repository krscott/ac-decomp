{
  description = "Animal Crossing decompilation development shell and compilers";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { nixpkgs, ... }:
    let
      pkgs = import nixpkgs { system = "x86_64-linux"; };

      # Read from configure.py so an upstream bump fails the hash check below
      # instead of silently keeping the old bundle. The README archive name
      # must match it.
      compilersTagMatch = builtins.match
        ".*\nconfig\\.compilers_tag = \"([^\"]+)\"\n.*"
        (builtins.readFile ./configure.py);
      compilersTag =
        if compilersTagMatch == null
        then throw "flake.nix: no `config.compilers_tag = \"...\"` line found in configure.py"
        else builtins.head compilersTagMatch;

      # The proprietary CodeWarrior bundle. `just add-compilers` adds a local
      # copy to the store under this name when files.decomp.dev is unreachable.
      compilersArchive = pkgs.fetchurl {
        name = "compilers_${compilersTag}.zip";
        url = "https://files.decomp.dev/compilers_${compilersTag}.zip";
        hash = "sha256-9/3G9H1h8uFyi6a43SjxOw1RBAWzANKxB+fO3UJC5wY=";
      };

      compilers = pkgs.runCommand "codewarrior-compilers-${compilersTag}"
        {
          nativeBuildInputs = [ pkgs.unzip ];
          preferLocalBuild = true;
          passthru.archive = compilersArchive;
        }
        ''
          unzip -q ${compilersArchive} -d $out
          chmod -R a+x $out
        '';
    in
    {
      packages.x86_64-linux.compilers = compilers;

      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = [ pkgs.python3 pkgs.ninja pkgs.just ];
        # Tells the justfile to use the flake's compilers.
        AC_DECOMP_NIX_SHELL = "1";
        # Provide the compilers now, so that a failed download stops shell
        # entry instead of a later build.
        shellHook = ''
          ac_decomp_root=$PWD
          while [[ ! -x $ac_decomp_root/tools/nix-compilers.sh ]]; do
            if [[ $ac_decomp_root == / ]]; then
              echo "Enter the Nix shell from inside the ac-decomp checkout." >&2
              exit 1
            fi
            ac_decomp_root=$(dirname "$ac_decomp_root")
          done
          "$ac_decomp_root/tools/nix-compilers.sh" >/dev/null || exit 1
          unset ac_decomp_root
        '';
      };
    };
}
