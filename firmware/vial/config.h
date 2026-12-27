#pragma once

#define VIAL_KEYBOARD_UID {0xE0, 0x0E, 0xDC, 0xCC, 0x0D, 0xCF, 0xBA, 0x76}

// Déverrouillage Vial : ESPACE + ENTRÉE
#define VIAL_UNLOCK_COMBO_ROWS {4, 9}
#define VIAL_UNLOCK_COMBO_COLS {4, 4}

// 4 couches utilisées, 2 libres
#define DYNAMIC_KEYMAP_LAYER_COUNT 6

// Maître = la moitié qui énumère en USB (pas de broche VBUS sur sparkfun_pm2040)
#define SPLIT_USB_DETECT
#define SPLIT_USB_TIMEOUT 2500

// Gauche/droite stocké en EEPROM : flasher avec uf2-split-left / uf2-split-right
#define EE_HANDS

// Redémarre l'esclave s'il ne parle pas au maître
#define SPLIT_WATCHDOG_ENABLE
#define SPLIT_WATCHDOG_TIMEOUT 3000
