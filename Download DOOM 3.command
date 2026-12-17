#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
umask 077
target="$HOME/Library/Application Support/RBDOOM Launcher/Steam/DOOM 3 BFG Edition"
fail() { echo "$1" >&2; exit 1; }
case "$(uname -m)" in
  arm64) arch=arm64; digest=60e80c7c496f3f9a079cd3c62036b35d088c27bc0149baf38f009eb57a52f6a5 ;;
  x86_64) arch=x64; digest=3214b689564d73e9342a8a4aef693de6ad3d293801b0f300a4466f60ec75befb ;;
  *) fail "Unsupported Mac architecture." ;;
esac

echo "DOOM 3 BFG Edition • English game files from Steam (about 7 GiB installed)"
echo "Requires a Steam license and the Steam mobile app."
echo "SteamRE's third-party DepotDownloader will sign in to Steam with a QR code."
echo "Only approve a sign-in you initiated here. Never share the QR code."
echo "Destination: $target"
if [[ ${1:-} != --check ]]; then
  read -r -p "Download or verify the game? [Y/n] " answer
  case "$answer" in ""|y|Y|yes|Yes) ;; *) exit 0 ;; esac
  mkdir -p "$target"
  free=$(df -Pk "$target" | awk 'END {print $4}')
  used=$(du -sk "$target" | awk '{print $1}')
  (( free + used >= 8388608 && free >= 524288 )) || fail "Free up space first. Allow 8 GiB for a new installation."
fi
work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
cd "$work"
echo "Preparing DepotDownloader…"
curl -fLSs --retry 2 "https://github.com/SteamRE/DepotDownloader/releases/download/DepotDownloader_3.4.0/DepotDownloader-macos-$arch.zip" -o tool.zip
echo "$digest  tool.zip" | shasum -a 256 -c -
unzip -q tool.zip
chmod u+x DepotDownloader
export HOME="$work"
export DOTNET_BUNDLE_EXTRACT_BASE_DIR="$work/runtime"
if [[ ${1:-} == --check ]]; then
  ./DepotDownloader -V
  exit
fi
touch "$target/.downloading"
./DepotDownloader -app 208200 -depot 208202 208203 -os windows -language english -dir "$target" -qr -validate || fail "Download incomplete. Run this file again to resume."
for file in _common.resources _ordered.resources _sound_pc.resources _sound_pc_en.resources maps/mars_city1.resources; do
  [[ -s "$target/base/$file" ]] || fail "Missing $file. Run this file again to repair."
done
unlink "$target/.downloading"
echo "Game files are ready. Select Steam in Game files in RBDOOM Launcher."
