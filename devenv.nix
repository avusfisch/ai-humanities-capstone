{ pkgs, ... }:
{
  packages = with pkgs; [
    yt-dlp
    stdenv.cc.cc.lib  # libstdc++ for manylinux wheels (chromadb, torch) on NixOS
    zlib
  ];

  languages.python = {
    enable = true;
    package = pkgs.python313;
    venv.enable = true;
    uv = {
      enable = true;
      sync.enable = true;
    };
  };
}
