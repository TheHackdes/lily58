#pragma once

// Maître = la moitié qui énumère en USB (pas de broche VBUS sur sparkfun_pm2040)
#define SPLIT_USB_DETECT
#define SPLIT_USB_TIMEOUT 2500

// Gauche/droite stocké en EEPROM : flasher avec uf2-split-left / uf2-split-right
#define EE_HANDS

// Redémarre l'esclave s'il ne parle pas au maître
#define SPLIT_WATCHDOG_ENABLE
#define SPLIT_WATCHDOG_TIMEOUT 3000
