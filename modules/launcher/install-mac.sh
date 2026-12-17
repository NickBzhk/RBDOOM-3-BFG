#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
apps=/Applications
[[ -w "$apps" ]] || apps="$HOME/Applications"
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
name=${3-DOOM 3 BFG}
previous=${4-DOOM 3 BFG}
for value in "$name" "$previous"; do
  case "$value" in ""|.*|*/*|*:*|*.[aA][pP][pP]|*[[:cntrl:]]*) exit 12;; esac
done
dest="$apps/$name.app"
old="$apps/$previous.app"
play_id=io.github.nickbzhk.rbdoom-play
if [[ -L "$dest" || -L "$old" ]]; then exit 12; fi
if [[ -e "$dest" && ! "$dest" -ef "$old" ]]; then exit 12; fi
if [[ -e "$old" ]]; then
  id=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$old/Contents/Info.plist" 2>/dev/null || true)
  if [[ "$id" != "$play_id" && ! ( "$previous" == "DOOM 3 BFG" && "$id" == io.github.nickbzhk.rbdoom-launcher ) ]]; then
    if [[ -e "$dest" ]]; then exit 12; fi
    old=""
  fi
fi
stage=$(mktemp -d "$apps/.rbdoom.XXXXXXXX")
cleanup() {
  if [[ -d "$stage/old.app" && ! -e "$dest" ]]; then
    mv "$stage/old.app" "$old" || return 1
  fi
  rm -r "$stage"
}
trap cleanup EXIT
trap 'exit 130' TERM INT
new="$stage/new.app"
ditto "$source_app" "$new"
codesign --verify "$new"
contents="$new/Contents"
info="$contents/Info.plist"
plutil -replace CFBundleIdentifier -string "$play_id" "$info"
plutil -replace CFBundleName -string "$name" "$info"
plutil -replace CFBundleDisplayName -string "$name" "$info"
# Reuse the selected Mac Source Ports icon locally for both Finder and the Dock.
provider=${5-/Applications/RBDoom3BFG.app}
icon="$provider/Contents/Resources/RBDoom3BFG.icns"
if [[ "${provider##*/}" == RBDoom3BFG.app && -f "$icon" && -r "$icon" && ! -L "$icon" ]] &&
    [[ "$(head -c 4 "$icon")" == icns ]]; then
  cp "$icon" "$contents/Resources/Doom3BFG.icns"
fi
# The background session owns Steam callbacks. Only the game needs a Dock tile.
plutil -insert LSUIElement -bool YES "$info"
if [[ -x "$contents/Helpers/RBDoom3BFG" ]]; then
  game="$contents/Helpers/Game.app"
  mkdir -p "$game/Contents/MacOS" "$game/Contents/Resources"
  mv "$contents/Helpers/RBDoom3BFG" "$game/Contents/MacOS/"
  cp "$contents/Resources/Doom3BFG.icns" "$game/Contents/Resources/"
  child="$game/Contents/Info.plist"
  cp "$info" "$child"
  plutil -remove LSUIElement "$child"
  plutil -replace CFBundleExecutable -string RBDoom3BFG "$child"
  plutil -replace CFBundleIdentifier -string io.github.nickbzhk.rbdoom-game "$child"
  codesign --force --sign - "$game"
fi
codesign --force --sign - "$new"
codesign --verify --deep "$new"
if [[ -n "$old" && -e "$old" ]]; then mv "$old" "$stage/old.app"; fi
mv "$new" "$dest"
