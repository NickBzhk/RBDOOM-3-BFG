#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
echo "Sign in only in the official Steam client with a DOOM 3 BFG Edition license."
echo "In Steam Console, enter each command separately and wait for both downloads to finish."
echo "Allow 8 GiB for the English edition."
echo "download_depot 208200 208202"
echo "download_depot 208200 208203"
echo "Then choose Search again in RBDOOM Launcher."
open 'steam://open/console'
