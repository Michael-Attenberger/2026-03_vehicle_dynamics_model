# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Tastatur: was die Tasten tun. Gilt für jede Oberfläche, die nur noch ihre Tastennamen übersetzt."""
from .gestaltung import Gestaltung


class Tastatur:
    """Tastennamen: "1" bis "9", "A" bis "Z", "Left", "Right", "Up", "Down", "Space" und "Esc"."""
    FAHREN = {taste: wirkung for wirkung, tasten in Gestaltung.FAHRTASTEN.items() for taste in tasten}

    def __init__(self, steuerung):
        self._steuerung = steuerung

    def taste(self, name, unten=True):
        """Taste gedrückt oder losgelassen. Ergebnis: Hat sie etwas bewirkt?"""
        st = self._steuerung
        if st.live.laeuft and self._fahren(name, unten):
            return True
        if not unten:
            return False
        if name.isdecimal() and 1 <= int(name) <= len(st.anzeige.kameras):
            st.anzeige.kameraTaste(int(name) - 1)
        elif name == "I":
            st.anzeige.setzeInstrumente(not st.anzeige.instrumente)
        elif name == "B":
            st.anzeige.setzeBordcomputer(not st.anzeige.bordcomputer)
        elif name == "M":
            st.anzeige.setzeMomentanpolachse(not st.anzeige.momentanpolachse)
        elif st.live.laeuft:
            return False
        elif name == "Space":
            st.umschalten()
        elif name in ("Left", "Right"):
            st.einzelbild(1 if name == "Right" else -1)
        else:
            return False
        return True

    def _fahren(self, name, unten):
        live = self._steuerung.live
        if name in self.FAHREN:
            live.taste(self.FAHREN[name], unten)
        elif name == "R" and unten:
            live.neu()
        elif name == "Esc" and unten:
            live.beenden()
        else:
            return False
        return True
