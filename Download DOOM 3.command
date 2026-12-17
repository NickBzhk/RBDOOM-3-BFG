#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
umask 077
root="$HOME/Library/Application Support/RBDOOM Launcher"
game="$root/Steam/DOOM 3 BFG Edition"
tool="$root/SteamCMD"
mkdir -p "$tool"
cd "$tool"
status() {
  printf '%s\n' "$1" > "$root/status.$$"
  mv "$root/status.$$" "$root/download.status"
}
if [[ -f running ]] && kill -0 "$(cat running)" 2>/dev/null; then
  echo "A Steam download is already open. Return to its Terminal window."
  exit 1
fi
echo "$$" > running
result=failed
cleanup() {
  if [[ -n ${work:-} ]]; then rm -r "$work"; fi
  status "$result"
  unlink running
}
trap cleanup EXIT
trap 'result=cancelled; exit 130' INT TERM HUP
status preparing
echo "RBDOOM Launcher • DOOM 3 BFG Edition"
echo "Preparing Valve's Steam command-line client. This can take a few minutes."
if [[ ! -x steamcmd.sh ]]; then
  work=$(mktemp -d)
  curl -fsSL --retry 2 https://steamcdn-a.akamaihd.net/client/installer/steamcmd_osx.tar.gz -o "$work/client.tgz"
  echo "8ecc17c8988e5acadcc78e631c48490f76150f2dfaa6cf8d7b4b67b097bd753b  $work/client.tgz" | shasum -a 256 -c -
  tar -xzf "$work/client.tgz"
fi
if [[ ${1:-} == --check ]]; then
  ./steamcmd.sh +quit
  result=checked
  exit 0
fi
mkdir -p "$game"
free=$(df -Pk "$game" | awk 'END {print $4}')
used=$(du -sk "$game" | awk '{print $1}')
if (( free + used < 8388608 || free < 524288 )); then
  echo "Allow at least 8 GiB for the game."
  result=space
  exit 1
fi
status signin
echo "Use the Steam account that owns DOOM 3 BFG Edition."
echo "Enter only your account name below. Valve's client will ask for your password if needed."
read -r -p "Steam account name (leave blank to cancel): " account
if [[ -z "$account" ]]; then result=cancelled; exit 0; fi
if [[ ! "$account" =~ ^[a-zA-Z0-9_@.+-]+$ || "$account" == [-+]* ]]; then
  result=signin_failed
  exit 1
fi
touch "$game/.downloading"
result=incomplete
echo "Starting Valve's Steam client now. Follow its prompts here. Press Control-C to stop."
./steamcmd.sh +@ShutdownOnFailedCommand 1 +@sSteamCmdForcePlatformType windows +force_install_dir "$game" +login "$account" +app_update 208200 validate +quit
for file in _common.resources _ordered.resources _sound_pc.resources maps/mars_city1.resources; do
  [[ -s "$game/base/$file" ]] || exit 1
done
unlink "$game/.downloading"
result=ready
echo "Game files are ready. Return to RBDOOM Launcher."
