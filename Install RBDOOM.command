#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
apps=/Applications
[[ -w "$apps" ]] || apps="$HOME/Applications"
dest="$apps/RBDOOM Launcher.app"
if [[ ${1:-} != --check ]]; then
  echo "RBDOOM Setup • macOS"
  echo "Build the launcher and install the Mac Source Ports engine if missing."
  read -r -p "Install the launcher in $apps? [Y/n] " answer
  case "$answer" in n|N|no|No) dest="$root/RBDOOM Launcher.app" ;; esac
  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ -L "$dest" || $(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$dest/Contents/Info.plist") != io.github.nickbzhk.rbdoom-launcher ]]; then
      echo "Another app already exists at $dest. Move it first."
      exit 1
    fi
    if pgrep -x 'RBDOOM Launcher' >/dev/null; then
      echo "Quit RBDOOM Launcher before updating."
      exit 1
    fi
  fi
fi
work=$(mktemp -d)
mounted=no
cleanup() {
  if [[ -d "$work/previous.app" && ! -d "$dest" ]]; then
    mv "$work/previous.app" "$dest" || { echo "Previous launcher retained in $work"; return 1; }
  fi
  if [[ "$mounted" == yes ]]; then
    hdiutil detach "$work/image" || return 1
  fi
  rm -r "$work"
}
trap cleanup EXIT
echo "Preparing the launcher…"
uv=$(command -v uv || true)
if [[ -z "$uv" && -x "$HOME/.local/bin/uv" ]]; then uv="$HOME/.local/bin/uv"; fi
if [[ -z "$uv" ]]; then
  case "$(uname -m)" in
    arm64) arch=aarch64; digest=03a5d9ec7f7d588446b2ec226d13ff6300055e55365eca8f3fab39f342b0e805 ;;
    x86_64) arch=x86_64; digest=ce069bf750567e9a4a31d6e285d1eae75d444d8a281409b641235903943b7681 ;;
    *) echo "Unsupported Mac architecture."; exit 1 ;;
  esac
  curl -fLSs --retry 2 "https://github.com/astral-sh/uv/releases/download/0.9.30/uv-$arch-apple-darwin.tar.gz" -o "$work/uv.tar.gz"
  echo "$digest  $work/uv.tar.gz" | shasum -a 256 -c -
  tar -xzf "$work/uv.tar.gz" -C "$work"
  uv="$work/uv-$arch-apple-darwin/uv"
fi
cd modules/launcher
"$uv" venv --python 3.11 "$work/env"
"$uv" pip install --python "$work/env/bin/python" -r requirements.txt
export RBDOOM_BUILD="$work/build"
"$work/env/bin/python" package.py
bundle="$work/build/dist/RBDOOM Launcher.app"
codesign --verify "$bundle"
if [[ ${1:-} == --check ]]; then echo "Launcher build verified."; exit 0; fi

mkdir -p "$apps"
if [[ ! -d /Applications/RBDoom3BFG.app && ! -d "$HOME/Applications/RBDoom3BFG.app" ]]; then
  echo "Downloading RBDoom3BFG from Mac Source Ports…"
  curl -fL --retry 2 "https://github.com/MacSourcePorts/MSPBuildSystem/releases/download/RBDOOM-3-BFG_1.6.0-2025-05-16/RBDoom3BFG-1.6.0.dmg" -o "$work/engine.dmg"
  mkdir "$work/image"
  hdiutil attach -readonly -nobrowse -mountpoint "$work/image" "$work/engine.dmg"
  mounted=yes
  engine="$work/image/RBDoom3BFG.app"
  codesign --verify -R='anchor apple generic and identifier "com.macsourceports.RBDoom3BFG" and certificate leaf[subject.OU] = "9UY8SFDNQ8"' "$engine"
  ditto "$engine" "$work/RBDoom3BFG.app"
  mv "$work/RBDoom3BFG.app" "$apps/"
  hdiutil detach "$work/image"
  mounted=no
  unlink "$work/engine.dmg"
fi
if [[ -e "$dest" ]]; then mv "$dest" "$work/previous.app"; fi
if ! mv "$bundle" "$dest"; then
  if [[ -d "$work/previous.app" ]]; then mv "$work/previous.app" "$dest"; fi
  exit 1
fi
echo "Installed $dest"
cd "$root"
cleanup
trap - EXIT
read -r -p "Download game files from Steam? Choose No to use existing files. [y/N] " answer
case "$answer" in
  y|Y|yes|Yes) /bin/bash "$root/Download DOOM 3.command" || echo "You can retry the download later." ;;
esac
open "$dest" --args --settings
