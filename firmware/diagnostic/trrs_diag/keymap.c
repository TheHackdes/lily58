// Mesure de la liaison TRRS du Lily58. Même firmware sur les deux moitiés.
// Moitié en USB : mesure GP0..GP3 et affiche le résultat (qmk console).
// Autre moitié  : bascule GP1 toutes les 100 ms et GP2 toutes les 250 ms.
#include QMK_KEYBOARD_H
#include "print.h"
#include "usb_util.h"

#define LED_PIN 17U
#define NB_PINS 4
#define FENETRE_MS 2000

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {LAYOUT_ortho_1x1(KC_NO)};

static const pin_t pins[NB_PINS] = {0U, 1U, 2U, 3U};
static bool        prec[NB_PINS];
static uint16_t    fronts[NB_PINS];
static uint32_t    debut;
static int8_t      role = -1; // -1 inconnu, 0 émetteur, 1 mesureur

static void toutes_en_entree(void) {
    for (uint8_t i = 0; i < NB_PINS; i++) gpio_set_pin_input_low(pins[i]);
    wait_us(50);
    for (uint8_t i = 0; i < NB_PINS; i++) prec[i] = gpio_read_pin(pins[i]);
}

static void mesure_locale(uint8_t i) {
    pin_t p = pins[i];
    gpio_set_pin_input_high(p);
    wait_us(50);
    bool haut = gpio_read_pin(p);
    gpio_set_pin_input_low(p);
    wait_us(50);
    bool bas = gpio_read_pin(p);

    // Impulsions de 20 us : sans danger même sur un court-circuit
    gpio_write_pin_low(p);
    gpio_set_pin_output(p);
    wait_us(20);
    bool force0 = gpio_read_pin(p);
    gpio_write_pin_high(p);
    wait_us(20);
    bool    force1 = gpio_read_pin(p);
    uint8_t voisins = 0;
    for (uint8_t j = 0; j < NB_PINS; j++) {
        if (j != i && gpio_read_pin(pins[j])) voisins |= (1 << j);
    }
    gpio_write_pin_low(p);
    gpio_set_pin_input_low(p);
    uprintf("  GP%u pullup=%u pulldown=%u force0=%u force1=%u voisins=%u fronts=%u\n", i, haut, bas, force0, force1, voisins, fronts[i]);
}

static void mesureur(void) {
    for (uint8_t i = 0; i < NB_PINS; i++) {
        bool v = gpio_read_pin(pins[i]);
        if (v != prec[i]) {
            prec[i] = v;
            fronts[i]++;
        }
    }
    gpio_write_pin(LED_PIN, prec[1]);
    if (timer_elapsed32(debut) < FENETRE_MS) return;
    uprintf("--- TRRS (2 s) ---\n");
    for (uint8_t i = 0; i < NB_PINS; i++) mesure_locale(i);
    toutes_en_entree();
    for (uint8_t i = 0; i < NB_PINS; i++) fronts[i] = 0;
    debut = timer_read32();
}

static void emetteur(void) {
    uint32_t t = timer_read32();
    gpio_write_pin(pins[1], (t / 100) % 2);
    gpio_write_pin(pins[2], (t / 250) % 2);
    gpio_write_pin(LED_PIN, (t / 500) % 2);
}

void keyboard_post_init_user(void) {
    gpio_set_pin_output(LED_PIN);
    toutes_en_entree();
}

static void boucle(void) {
    if (usb_connected_state()) {
        if (role != 1) {
            role = 1;
            toutes_en_entree();
            debut = timer_read32();
        }
        mesureur();
    } else if (timer_read32() > 4000) { // laisse le temps à l'USB de se connecter
        if (role != 0) {
            role = 0;
            gpio_set_pin_output(pins[1]);
            gpio_set_pin_output(pins[2]);
        }
        emetteur();
    }
}

void housekeeping_task_user(void) { boucle(); }
void suspend_power_down_user(void) { boucle(); }
