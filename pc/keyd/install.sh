#!/bin/sh
# Installe keyd + "s maintenu = Maj". Annuler : sudo systemctl disable --now keyd
set -e
[ "$(id -u)" = 0 ] || { echo "lance avec sudo"; exit 1; }
SRC="$(dirname "$(readlink -f "$0")")/default.conf"
pacman -S --needed keyd
keyd check "$SRC"
mkdir -p /etc/keyd
if [ -f /etc/keyd/default.conf ] && ! cmp -s "$SRC" /etc/keyd/default.conf; then
  cp /etc/keyd/default.conf /etc/keyd/default.conf.bak
fi
install -m644 "$SRC" /etc/keyd/default.conf
systemctl enable keyd
systemctl restart keyd
sleep 1
systemctl is-active keyd
