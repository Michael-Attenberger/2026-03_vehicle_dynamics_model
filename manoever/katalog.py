# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Liste aller Manöver."""
from functools import cache

from .bremsen import Kurvenbremsung, Vollbremsung
from .freie_fahrt import FreieFahrt
from .kreisfahrt import Kreisfahrt
from .lenksprung import Lenksprung
from .spurwechsel import Spurwechsel


class Manoeverkatalog:
    """Liefert zu einem Schlüssel die Klasse des Manövers. Die Reihenfolge ist die in der Oberfläche."""

    def __init__(self, arten=(Kreisfahrt, Lenksprung, Spurwechsel, Vollbremsung, Kurvenbremsung, FreieFahrt)):
        self._arten = {art.schluessel: art for art in arten}

    @classmethod
    @cache
    def standard(cls):
        """Der gemeinsame Katalog des Programms."""
        return cls()

    def anmelden(self, art):
        """Nimmt ein neues Manöver auf."""
        self._arten[art.schluessel] = art

    def abmelden(self, art):
        self._arten.pop(art.schluessel, None)

    def arten(self):
        return list(self._arten.values())

    def hole(self, schluessel):
        if schluessel not in self._arten:
            raise ValueError("Das Manöver ist unbekannt.")
        return self._arten[schluessel]
