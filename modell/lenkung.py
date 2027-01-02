# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Lenkung: führt das Lenkrad nach."""
from math import radians


class Lenkung:
    """Das Lenkrad dreht sich höchstens mit 600 Grad pro Sekunde."""
    RATE = radians(600)

    def __init__(self, uebersetzung, groesster_winkel, radwinkel, schritt):
        """Winkel gelten an den Rädern der ersten Achse, in rad. `radwinkel` ist der Winkel am Anfang der Fahrt."""
        self._uebersetzung, self._weg = uebersetzung, self.RATE * schritt
        self._grenze = groesster_winkel * uebersetzung
        self.lenkrad = radwinkel * uebersetzung

    def nachfuehren(self, ziel):
        """Dreht das Lenkrad einen Schritt weiter. Ergebnis: Winkel der Räder an der ersten Achse in rad."""
        ziel = max(-self._grenze, min(self._grenze, ziel))
        self.lenkrad += max(-self._weg, min(self._weg, ziel - self.lenkrad))
        return self.lenkrad / self._uebersetzung
