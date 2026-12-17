#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
apps=/Applications
[[ -w "$apps" ]] || apps="$HOME/Applications"
dest="$apps/RBDOOM Launcher.app"
if [[ "$1" == engine ]]; then
  work=$(mktemp -d)
  mounted=no
  cleanup() {
    if [[ "$mounted" == yes ]]; then
      hdiutil detach "$work/image" || return 1
    fi
    rm -r "$work"
  }
  trap cleanup EXIT
  trap 'exit 130' TERM INT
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
  [[ -x "/Applications/RBDoom3BFG.app/Contents/MacOS/RBDoom3BFG" || -x "$HOME/Applications/RBDoom3BFG.app/Contents/MacOS/RBDoom3BFG" ]]
  exit
fi
[[ "$1" == launcher ]]
mkdir -p "$apps"
source_app=$2
[[ "$source_app" -ef "$dest" ]] && exit 0
if [[ -L "$dest" || -e "$dest" ]]; then
  [[ ! -L "$dest" && $(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$dest/Contents/Info.plist") == io.github.nickbzhk.rbdoom-launcher ]] || exit 1
fi
stage=$(mktemp -d "$apps/.rbdoom.XXXXXXXX")
cleanup() {
  if [[ -d "$stage/old.app" && ! -e "$dest" ]]; then
    mv "$stage/old.app" "$dest" || return 1
  fi
  rm -r "$stage"
}
trap cleanup EXIT
trap 'exit 130' TERM INT
ditto "$source_app" "$stage/new.app"
codesign --verify "$stage/new.app"
if [[ -e "$dest" ]]; then mv "$dest" "$stage/old.app"; fi
mv "$stage/new.app" "$dest"
