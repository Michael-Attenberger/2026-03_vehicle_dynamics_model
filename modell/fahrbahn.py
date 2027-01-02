# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrbahn: Reibwert links und rechts, auch verschieden (µ-Split)."""
from dataclasses import dataclass
from math import hypot
from typing import ClassVar


@dataclass(frozen=True)
class Fahrbahn:
    """Bei gerader Strecke liegt die Grenze auf der x-Achse. Bei einer Kreisfahrt
    nach links ist sie der Sollkreis: innen gilt die linke, außen die rechte Seite."""
    FAKTOREN: ClassVar = {"trocken": 1.0, "nass": 0.6, "Schnee": 0.25, "Eis": 0.1}

    links: str = "trocken"
    rechts: str = "trocken"
    radius: float = 0.0          # 0 = gerade Strecke

    def faktor(self, x, y):
        """Faktor auf den Reibwert am Punkt (x, y)."""
        if self.links == self.rechts:
            return self.FAKTOREN[self.links]
        innen = hypot(x, y - self.radius) < self.radius if self.radius else y > 0
        return self.FAKTOREN[self.links if innen else self.rechts]

    @property
    def kleinster(self):
        return min(self.FAKTOREN[self.links], self.FAKTOREN[self.rechts])

    @property
    def text(self):
        if self.links == self.rechts:
            return self.links
        seiten = ("innen", "außen") if self.radius else ("links", "rechts")
        return f"{seiten[0]} {self.links}, {seiten[1]} {self.rechts}"
