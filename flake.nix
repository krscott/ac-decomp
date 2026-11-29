{
  description = "Animal Crossing decompilation development shell";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { nixpkgs, ... }:
    let
      pkgs = import nixpkgs { system = "x86_64-linux"; };

      # Must match config.compilers_tag in configure.py.
      compilersTag = "20250812";

      # The proprietary CodeWarrior bundle. Substitutes are disabled so Nix
      # only fetches it from files.decomp.dev or a copy added to the local store.
      compilersArchive = pkgs.fetchurl {
        name = "compilers_${compilersTag}.zip";
        url = "https://files.decomp.dev/compilers_${compilersTag}.zip";
        hash = "sha256-9/3G9H1h8uFyi6a43SjxOw1RBAWzANKxB+fO3UJC5wY=";
        derivationArgs.allowSubstitutes = false;
      };

      compilers = pkgs.runCommand "codewarrior-compilers-${compilersTag}"
        {
          nativeBuildInputs = [ pkgs.unzip ];
          allowSubstitutes = false;
          preferLocalBuild = true;
        }
        ''
          unzip -q ${compilersArchive} -d $out
          chmod -R a+x $out
        '';
    in
    {
      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = [ pkgs.python3 pkgs.ninja ];
        AC_COMPILERS = compilers;
      };
    };
}
