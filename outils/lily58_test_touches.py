#!/usr/bin/env python3
"""Test des touches du Lily58 : appuie sur chaque touche, dans n'importe quel ordre.

Une touche qui répond passe en vert, quoi qu'elle écrive.

    sudo python3 ~/lily58_test_touches.py            # les 58 touches
    sudo python3 ~/lily58_test_touches.py gauche     # une seule moitié
    sudo python3 ~/lily58_test_touches.py droite

Le Lily58 est réservé au test : ses touches n'écrivent rien ailleurs.
keyd réserve tous les claviers : il est arrêté pendant le test, puis relancé.
Si besoin : sudo systemctl start keyd

Quand tu as tout pressé : Échap sur le clavier du PC portable.
"""
import fcntl
import glob
import os
import select
import signal
import struct
import subprocess
import sys
import termios
import time
import tty

VID_PID = ("04d8", "eb2d")
SERIES = {"E4631097531227300000000000000000": "gauche", "E4631097533629300000000000000000": "droite"}
RESULTAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lily58_resultat.txt")

EVIOCGRAB = 0x40044590
EVENEMENT = struct.Struct("llHHi")
EV_KEY = 1
REBOND_S = 0.05  # même touche ré-enfoncée moins de 50 ms après son relâchement

# Codes Linux (input-event-codes.h) : ils désignent la position, pas la lettre AZERTY
CODES = {
    "ESC": 1, "1": 2, "2": 3, "3": 4, "4": 5, "5": 6, "6": 7, "7": 8, "8": 9, "9": 10, "0": 11, "-": 12,
    "BSPC": 14, "TAB": 15, "Q": 16, "W": 17, "E": 18, "R": 19, "T": 20, "Y": 21, "U": 22, "I": 23, "O": 24,
    "P": 25, "[": 26, "]": 27, "ENTER": 28, "CTRL": 29, "A": 30, "S": 31, "D": 32, "F": 33, "G": 34, "H": 35,
    "J": 36, "K": 37, "L": 38, ";": 39, "'": 40, "`": 41, "SHIFT": 42, "Z": 44, "X": 45, "C": 46, "V": 47,
    "B": 48, "N": 49, "M": 50, ",": 51, ".": 52, "/": 53, "RSHFT": 54, "ALT": 56, "SPACE": 57,
    "GUI": 125, "RGUI": 126,
}

# Ce que chaque position écrit en Optimot ISO 1.8 (calculé depuis optimot_iso_18_pc.xkb)
OPTIMOT = {
    "1": "«", "2": "»", "3": '"', "4": "-", "5": "+", "6": "*", "7": "/", "8": "=", "9": "(", "0": ")", "`": "$",
    "Q": "à", "W": "J", "E": "O", "R": "é", "T": "B", "Y": "F", "U": "D", "I": "L", "O": "'", "P": "Q", "-": "@",
    "S": "I", "D": "E", "F": "U", "G": ",", "J": "T", "K": "S", "L": "R", ";": "N", "'": "^", "H": "P",
    "Z": "Y", "X": "è", "C": ".", "V": "W", "B": "K", "[": "X",
    "]": "Z", "N": "G", "M": "C", ",": "M", ".": "H", "/": "V",
}


def nom(touche):
    """Nom affiché : la lettre Optimot, ou le nom de la touche de fonction."""
    return OPTIMOT.get(touche, touche)


# LOWER et RAISE n'envoient rien seules : on les reconnaît au code de leur couche.
# LOWER + rangée de TAB = F1 à F12 ; RAISE + T, S, R ou N = flèches.
# Plusieurs codes chacune : une touche en panne ne doit pas faire accuser LOWER ou RAISE.
COUCHES = {**dict.fromkeys([*range(59, 69), 87, 88], "LOWER"), **dict.fromkeys([103, 105, 106, 108], "RAISE")}
TOUCHE = {**{v: k for k, v in CODES.items()}, 86: "B", **COUCHES}  # 86 : K, touche ISO du firmware Vial

GAUCHE = [
    ["ESC", "1", "2", "3", "4", "5"],
    ["TAB", "Q", "W", "E", "R", "T"],
    ["CTRL", "A", "S", "D", "F", "G"],
    ["SHIFT", "Z", "X", "C", "V", "B", "["],
    ["ALT", "GUI", "LOWER", "SPACE"],
]
DROITE = [
    ["6", "7", "8", "9", "0", "`"],
    ["Y", "U", "I", "O", "P", "-"],
    ["H", "J", "K", "L", ";", "'"],
    ["]", "N", "M", ",", ".", "/", "RSHFT"],
    ["ENTER", "RAISE", "BSPC", "RGUI"],
]


class Test:
    """Logique du test, sans matériel ni affichage."""

    def __init__(self, touches):
        self.touches = touches
        self.vues = set()
        self.rebonds = {}
        self.relachee = {}

    @property
    def restantes(self):
        return [t for t in self.touches if t not in self.vues]

    def evenement(self, code, valeur, t):
        if valeur == 0:
            self.relachee[code] = t
        elif valeur == 1 and code in TOUCHE:
            touche = TOUCHE[code]
            self.vues.add(touche)
            if t - self.relachee.get(code, -1e9) < REBOND_S:
                self.rebonds[touche] = self.rebonds.get(touche, 0) + 1

    def bilan(self):
        lignes = [f"Répondent : {len(self.touches) - len(self.restantes)}/{len(self.touches)}"]
        for cote, moitie in (("gauche", GAUCHE), ("droite", DROITE)):
            muettes = [nom(t) for ligne in moitie for t in ligne if t in self.restantes]
            if muettes:
                lignes.append(f"Pas de réponse ({cote}) : " + "  ".join(muettes))
        if self.rebonds:
            lignes.append("Rebonds (double frappe) : " + "  ".join(f"{nom(t)} x{n}" for t, n in self.rebonds.items()))
        if not self.restantes:
            lignes.append("Toutes les touches répondent.")
        return "\n".join(lignes)


def case(t, test):
    texte = f"{nom(t):^7}"
    if t in test.vues:
        return f"\033[30;42m{texte}\033[0m"
    if t in test.touches:
        return f"\033[7m{texte}\033[0m"
    return f"\033[2m{texte}\033[0m"


def dessin(test):
    lignes = []
    for n, (g, d) in enumerate(zip(GAUCHE, DROITE)):
        # Les pouces sont calés vers le centre ; [ et ] sont les touches intérieures
        vide_g = 7 - len(g) if n == 4 else 0
        bloc_g = " " * 8 * vide_g + " ".join(case(t, test) for t in g) + " " * 8 * (7 - vide_g - len(g))
        vide_d = 1 if len(d) == 6 else 0
        lignes.append("  " + bloc_g + "   |  " + " " * 8 * vide_d + " ".join(case(t, test) for t in d))
    return "\n\n".join(lignes)


def afficher(test, usb):
    sys.stdout.write("\033[2J\033[H")
    print(f"Test Lily58 - USB sur la moitié {usb} - {len(test.touches) - len(test.restantes)}/{len(test.touches)}\n")
    print(dessin(test) + "\n")
    print("  Appuie sur toutes les touches, dans l'ordre que tu veux. Vert = répond.")
    if "LOWER" in test.restantes:
        print("  LOWER : maintiens-la et appuie sur TAB, à, J ou O")
    if "RAISE" in test.restantes:
        print("  RAISE : maintiens-la et appuie sur T, S, R ou N")
    print("\n  Terminé : Échap sur le clavier du portable")
    sys.stdout.flush()


def trouver():
    for chemin in sorted(glob.glob("/sys/class/input/event*")):
        def lire(f):
            with open(os.path.join(chemin, "device", f)) as h:
                return h.read().strip()
        # le firmware Vial crée aussi un clavier multimédia : garder celui qui a la touche A
        if (lire("id/vendor"), lire("id/product")) == VID_PID and int(lire("capabilities/key").split()[-1], 16) >> CODES["A"] & 1:
            return "/dev/input/" + os.path.basename(chemin), SERIES.get(lire("uniq"), "non identifiée")
    return None, None


def keyd(action):
    return subprocess.run(["systemctl", action, "keyd"], capture_output=True).returncode == 0


def reserver(fd):
    """Réserve le clavier ; laisse 2 s à keyd pour le libérer."""
    for essai in range(20):
        try:
            fcntl.ioctl(fd, EVIOCGRAB, 1)
            return
        except OSError:
            if essai == 19:
                raise SystemExit("Le Lily58 est réservé par un autre programme que keyd.")
            time.sleep(0.1)


def arret(*_):
    raise KeyboardInterrupt


def main():
    choix = sys.argv[1] if len(sys.argv) > 1 else "tout"
    moities = {"gauche": GAUCHE, "droite": DROITE, "tout": GAUCHE + DROITE}
    if choix not in moities:
        sys.exit(__doc__)
    if not sys.stdin.isatty():
        sys.exit("À lancer dans un terminal.")
    noeud, usb = trouver()
    if not noeud:
        sys.exit("Lily58 introuvable : branche-le en USB, puis relance.")
    try:
        fd = os.open(noeud, os.O_RDONLY | os.O_NONBLOCK)
    except PermissionError:
        sys.exit(f"Accès refusé. Lance : sudo python3 {os.path.abspath(__file__)}")

    test = Test([t for ligne in moities[choix] for t in ligne])
    stdin = sys.stdin.fileno()
    ancien = termios.tcgetattr(stdin)
    fin = ""
    for s in (signal.SIGTERM, signal.SIGHUP):  # fermeture du terminal : keyd doit repartir
        signal.signal(s, arret)
    keyd_actif = keyd("is-active")
    try:
        time.sleep(0.4)  # laisse relâcher Entrée avant de réserver le clavier
        if keyd_actif:
            keyd("stop")
        reserver(fd)
        tty.setcbreak(stdin)
        termios.tcflush(stdin, termios.TCIFLUSH)
        afficher(test, usb)
        while test.restantes:
            prets, _, _ = select.select([fd, stdin], [], [])
            if fd in prets:
                donnees = os.read(fd, EVENEMENT.size * 64)
                for sec, usec, genre, code, valeur in EVENEMENT.iter_unpack(donnees):
                    if genre == EV_KEY:
                        test.evenement(code, valeur, sec + usec / 1e6)
            if stdin in prets:
                if os.read(stdin, 32) == b"\x1b":
                    break
            afficher(test, usb)
    except KeyboardInterrupt:
        pass
    except OSError as e:
        fin = f"\nLe Lily58 s'est déconnecté ({e.strerror})."
    finally:
        os.close(fd)
        if keyd_actif and not keyd("start"):
            fin += "\nkeyd n'a pas redémarré. Lance : sudo systemctl start keyd"
        try:
            termios.tcsetattr(stdin, termios.TCSANOW, ancien)
        except termios.error:
            pass  # terminal déjà fermé

    bilan = f"USB sur la moitié {usb}\n{test.bilan()}{fin}"
    print("\n" + bilan)
    with open(RESULTAT, "w") as f:
        f.write(bilan + "\n")
    print(f"\nRésultat enregistré : {RESULTAT}")


if __name__ == "__main__":
    main()
