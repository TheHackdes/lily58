// Testeur de contact : relier un point du clavier à GND avec un fil.
// La console nomme la broche touchée ; LED bleue rapide = contact, lente = rien.
#include QMK_KEYBOARD_H
#include "print.h"

#define LED_PIN 17U

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {LAYOUT_ortho_1x1(KC_NO)};

// Colonne 2 = côté TX/RX, colonne 1 = côté RAW/3V3, ligne 1 = côté USB.
// GP28/GP29 sont prises par la matrice de onekey, donc non surveillées.
typedef struct {
    uint8_t gp, col, ligne;
} broche_t;
static const broche_t broches[] = {
    {0, 2, 1}, {1, 2, 2}, {2, 2, 5}, {3, 2, 6}, {4, 2, 7}, {5, 2, 8}, {6, 2, 9}, {7, 2, 10}, {8, 2, 11}, {9, 2, 12},
    {27, 1, 7}, {26, 1, 8}, {22, 1, 9}, {20, 1, 10}, {23, 1, 11}, {21, 1, 12},
};
#define NB (sizeof(broches) / sizeof(broches[0]))

static uint32_t etat, candidat, depuis, dernier;

void keyboard_post_init_user(void) {
    gpio_set_pin_output(LED_PIN);
    for (uint8_t i = 0; i < NB; i++) gpio_set_pin_input_high((pin_t)broches[i].gp);
}

static void boucle(void) {
    uint32_t lu = 0;
    for (uint8_t i = 0; i < NB; i++) {
        if (!gpio_read_pin((pin_t)broches[i].gp)) lu |= 1UL << i;
    }
    if (lu != candidat) {
        candidat = lu;
        depuis   = timer_read32();
    }
    bool change = candidat != etat && timer_elapsed32(depuis) > 30;
    if (change) etat = candidat;
    if (change || timer_elapsed32(dernier) > 3000) {
        dernier = timer_read32();
        if (!etat) uprintf("rien\n");
        for (uint8_t i = 0; i < NB; i++) {
            if (etat & (1UL << i)) uprintf("CONTACT GP%u colonne %u ligne %u\n", broches[i].gp, broches[i].col, broches[i].ligne);
        }
    }
    gpio_write_pin(LED_PIN, (timer_read32() / (etat ? 60 : 1000)) % 2);
}

void housekeeping_task_user(void) { boucle(); }
void suspend_power_down_user(void) { boucle(); }
