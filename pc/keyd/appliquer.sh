#!/bin/sh
# Regenere, verifie et active la config keyd (demande sudo a la fin)
set -e
D="$(dirname "$(readlink -f "$0")")"
python3 "$D/build.py"
keyd check "$D/default.conf"
sudo -S -p '' install -m644 "$D/default.conf" /etc/keyd/default.conf
sudo -S -p '' keyd reload
echo "Active."
