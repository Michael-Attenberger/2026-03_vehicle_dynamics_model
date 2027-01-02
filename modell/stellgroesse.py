# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Stellgröße: ein Wert, den der Nutzer ändern darf, mit Namen, Einheit und erlaubtem Bereich."""
from dataclasses import dataclass

from .einheiten import zahl_text


@dataclass(frozen=True)
class Stellgroesse:
    """Eine Zahl mit Grenzen."""
    name: str
    einheit: str
    kleinster: float
    groesster: float
    schritt: float
    stellen: int = 0
    startwert: float = 100.0

    def text(self, wert):
        """Der Wert mit Dezimalkomma, ohne Einheit."""
        return zahl_text(wert, self.stellen)

    def pruefe(self, wert):
        """Leerer Text, wenn der Wert erlaubt ist, sonst eine verständliche Meldung."""
        zahl = isinstance(wert, (int, float))
        if zahl and self.kleinster - 1e-9 <= wert <= self.groesster + 1e-9:
            return ""
        bereich = f"{self.text(self.kleinster)} bis {self.text(self.groesster)} {self.einheit}".strip()
        return f"{self.name}: {self.text(wert) if zahl else wert} ist nicht erlaubt. Möglich sind {bereich}."


@dataclass(frozen=True)
class Auswahl:
    """Ein Wert aus einer festen Liste."""
    name: str
    moeglich: tuple

    def pruefe(self, wert):
        """Leerer Text, wenn der Wert erlaubt ist, sonst eine verständliche Meldung."""
        return "" if wert in self.moeglich else f"{self.name}: Erlaubt sind {', '.join(self.moeglich)}."
