#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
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

dest="$root/RBDOOM Launcher.app"
if [[ -e "$dest" || -L "$dest" ]]; then
  echo "Move the previous launcher out of this folder before rebuilding."
  exit 1
fi
mv "$bundle" "$dest"
open "$dest" --args --settings
