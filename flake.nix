{
  description = "Animal Crossing decompilation development shell and compilers";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { nixpkgs, ... }:
    let
      pkgs = import nixpkgs { system = "x86_64-linux"; };

      # Must match config.compilers_tag in configure.py and the README.
      compilersTag = "20250812";

      # The proprietary CodeWarrior bundle. The README documents seeding the
      # store with this file name when files.decomp.dev is unreachable.
      compilersArchive = pkgs.fetchurl {
        name = "compilers_${compilersTag}.zip";
        url = "https://files.decomp.dev/compilers_${compilersTag}.zip";
        hash = "sha256-9/3G9H1h8uFyi6a43SjxOw1RBAWzANKxB+fO3UJC5wY=";
      };

      compilers = pkgs.runCommand "codewarrior-compilers-${compilersTag}"
        {
          nativeBuildInputs = [ pkgs.unzip ];
          preferLocalBuild = true;
        }
        ''
          unzip -q ${compilersArchive} -d $out
          chmod -R a+x $out
        '';
    in
    {
      packages.x86_64-linux.compilers = compilers;

      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = [ pkgs.python3 pkgs.ninja ];
      };
    };
}
