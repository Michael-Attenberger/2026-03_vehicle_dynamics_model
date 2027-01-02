# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""AutoZustand: ein Auto zum gezeigten Zeitpunkt."""
from math import degrees

from modell.einheiten import schwimmwinkel, tempo_kmh

from .bildzustand import Autolage
from .instrumente import Tafel


class AutoZustand:
    """Liest die Messwerte einer Fahrt und rechnet sie für die Anzeige um. Winkel in Grad."""

    def __init__(self, welche):
        """`welche` ist "A" oder "B"."""
        self._welche = welche
        self.lauf = None
        self._zeile = self._tafel = None
        self.x = self.y = self.z = self.wank = self.nick = self.gier = self.gier_weich = 0.0
        self.zuschauerplatz = (0.0, -12.0)
        self.bildmass = (4.7, 1.7)       # Länge und Höhe in m, die ins Bild passen müssen, auch die von Fahrt B
        self.lage = None                 # Autolage für die 3D-Szene

    @property
    def fahrzeug(self):
        return self.lauf.fahrzeug

    def setzeLauf(self, lauf):
        """Diese Fahrt zeigen. None = kein Auto."""
        self.lauf, self._zeile, self.lage = lauf, None, None
        if lauf is not None:
            self.zuschauerplatz = lauf.manoever.zuschauerplatz()
            self._tafel = Tafel.fuer(lauf.fahrzeug, f"{self._welche} · {lauf.auftrag.name_fahrzeug}")

    def zeigen(self, zeit):
        """Stellt das Auto auf die Lage zu dieser Zeit."""
        if self.lauf is None:
            return
        aufzeichnung, fz = self.lauf.aufzeichnung, self.fahrzeug
        self._zeile = aufzeichnung.zeile_bei(zeit)
        w = aufzeichnung.als_woerter(self._zeile)
        self.x, self.y, self.z = w["x"], w["y"], w["z"]
        self.wank, self.nick, self.gier = degrees(w["wank"]), degrees(w["nick"]), degrees(w["gier"])
        self.gier_weich = degrees(w["gier_kamera"])
        raeder = zip(fz.radorte, w["hub"], w["drehung"], w["last"], w["laengs"], w["seite"], w["lage"])
        self.lage = Autolage(
            (self.x, self.y, self.z, self.wank, self.nick, self.gier, degrees(w["lenkrad"]) / fz.lenkuebersetzung,
             float(tempo_kmh(w["u"], w["v"])), schwimmwinkel(w["u"], w["v"])),
            tuple((*ort, hub, degrees(drehung) % 360, last, laengs, seite, lage)
                  for ort, hub, drehung, last, laengs, seite, lage in raeder),
            self._tafel.werte(w),
            tuple(weg * fz.radradius for weg in w["drehung"][:2]) if fz.art.raupe else ())

    @property
    def messwerte(self):
        """Aufzeichnung mit genau der gezeigten Zeile, für die Legenden der Diagramme. None = kein Auto."""
        return None if self._zeile is None else self.lauf.aufzeichnung.mit_zeilen([self._zeile])
