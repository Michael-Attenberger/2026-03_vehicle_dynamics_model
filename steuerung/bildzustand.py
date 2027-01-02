# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildzustand: alles, was für ein Bild der 3D-Szene nötig ist. Nur Daten, damit sie in einen anderen Prozess passen."""
from dataclasses import dataclass

import numpy as np

from .instrumente import Instrumentenwerte
from .kamera import Kamerabild


@dataclass(frozen=True)
class Autolage:
    """Lage eines Autos zu einem Zeitpunkt, fertig umgerechnet für die Anzeige."""
    werte: tuple                 # x, y, z, wanken, nicken, gieren, lenken, Tempo in km/h, Schwimmwinkel. Winkel in Grad
    raeder: tuple                # je Rad: x, y, Hub, Drehung in Grad, Radlast, Längskraft, Seitenkraft, Zustand
    instrumente: Instrumentenwerte
    baender: tuple = ()          # nur mit Raupen: gefahrener Weg des linken und des rechten Bands in m


@dataclass(frozen=True, eq=False)
class Spurdaten:
    """Reifenspuren einer Fahrt, eine Stützstelle je 0,03 s."""
    JE = 3                       # jede 3. Zeile der Aufzeichnung
    orte: np.ndarray             # (Zeit, Rad, xy) in m
    richtung: np.ndarray         # Gierwinkel je Zeit in rad
    rutscht: np.ndarray          # (Zeit, Rad) von 0 bis 1
    breite: np.ndarray           # Breite der Spur je Rad in m, solange es nicht rutscht

    @classmethod
    def aus(cls, aufzeichnung, fahrzeug):
        x, y, gier = (aufzeichnung.spalte(n)[::cls.JE] for n in ("x", "y", "gier"))
        rx, ry = np.array(fahrzeug.radorte).T
        cg, sg = np.cos(gier)[:, None], np.sin(gier)[:, None]
        orte = np.stack([x[:, None] + rx * cg - ry * sg, y[:, None] + rx * sg + ry * cg], 2)
        schlupf = np.hypot(aufzeichnung.je_rad("schlupf")[::cls.JE], aufzeichnung.je_rad("schraeg")[::cls.JE])
        rutscht = np.clip((schlupf - 0.08) / 0.12, 0, 1) * (aufzeichnung.je_rad("last")[::cls.JE] > 0)
        return cls(orte, gier, rutscht, np.array([cls._breite(achse) for achse in fahrzeug.achsen for _ in "LR"]))

    @staticmethod
    def _breite(achse):
        """Halb so breit wie der Reifen. Zwillingsreifen zeichnen eine gemeinsame Spur."""
        return 0.5 * achse.reifenbreite or 0.10 * max(1.0, achse.radius / 0.36) * (2.2 if achse.zwilling else 1)


@dataclass(frozen=True, eq=False)
class Buehne:
    """Was sich während einer Fahrt nicht ändert: Straße, Markierungen, Pylonen und Fahrzeuge."""
    KRAFT_JE_METER = (5e3, 10e3, 40e3)       # Maßstäbe der Kraftpfeile in N
    LAENGSTER_PFEIL = 1.5                    # so lang darf die Radlast im Stand höchstens sein, in m
    links: str = "trocken"
    rechts: str = "trocken"
    radius: float = 0.0
    linien: tuple = ()           # je Linie x0, y0, x1, y1, …
    pylonen: tuple = ()          # je Pylone x, y
    fahrzeuge: tuple = (None, None)      # Fahrzeug von Fahrt A und B
    fahrbahn: str = "trocken"    # als Text
    radnamen: tuple = ()         # Räder von Fahrt A als Text

    @property
    def kraft_je_meter(self):
        """So viel N bedeutet 1 m Pfeil. Es gilt der kleinste Maßstab, der für alle gezeigten Fahrzeuge passt."""
        last = max((achse.nennlast for fz in self.fahrzeuge if fz for achse in fz.achsen), default=0.0)
        return next((k for k in self.KRAFT_JE_METER if last <= k * self.LAENGSTER_PFEIL), self.KRAFT_JE_METER[-1])


@dataclass(frozen=True, eq=False)
class Bildzustand:
    """Ein Augenblick der Animation. Unveränderlich."""
    zeit: float = 0.0
    autos: tuple = (None, None)          # Autolage von Fahrt A und B
    kameras: tuple[Kamerabild, ...] = ()         # 1 oder 4
    umgefallen: tuple = ()               # je Pylone wahr oder falsch
    spur_bis: float | None = None        # Zeile der Aufzeichnung, None = ganze Spur
    kraefte: bool = True
    schwimmwinkel: bool = True
    spur: bool = True
    verstaerkung: int = 1                # Wanken und Nicken vergrößert zeigen
    instrumente: bool = True
    bordcomputer: bool = False
    momentanpolachse: bool = False
    # Große Teile. Sie ändern sich selten und werden nur dann neu übertragen.
    buehne: Buehne = Buehne()
    spuren: tuple = (None, None)         # Spurdaten von Fahrt A und B
