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


@dataclass(frozen=True, eq=False)
class Spurdaten:
    """Reifenspuren einer Fahrt, eine Stützstelle je 0,03 s."""
    JE = 3                       # jede 3. Zeile der Aufzeichnung
    orte: np.ndarray             # (Zeit, Rad, xy) in m
    richtung: np.ndarray         # Gierwinkel je Zeit in rad
    rutscht: np.ndarray          # (Zeit, Rad) von 0 bis 1

    @classmethod
    def aus(cls, aufzeichnung, fahrzeug):
        x, y, gier = (aufzeichnung.spalte(n)[::cls.JE] for n in ("x", "y", "gier"))
        a, b, s = fahrzeug.sp_laengs, fahrzeug.sp_laengs - fahrzeug.radstand, fahrzeug.spurweite / 2
        rx, ry = np.array([a, a, b, b]), np.array([s, -s, s, -s])
        cg, sg = np.cos(gier)[:, None], np.sin(gier)[:, None]
        orte = np.stack([x[:, None] + rx * cg - ry * sg, y[:, None] + rx * sg + ry * cg], 2)
        schlupf = np.hypot(aufzeichnung.je_rad("schlupf")[::cls.JE], aufzeichnung.je_rad("schraeg")[::cls.JE])
        rutscht = np.clip((schlupf - 0.08) / 0.12, 0, 1) * (aufzeichnung.je_rad("last")[::cls.JE] > 0)
        return cls(orte, gier, rutscht)


@dataclass(frozen=True, eq=False)
class Buehne:
    """Was sich während einer Fahrt nicht ändert: Straße, Markierungen, Pylonen und Fahrzeuge."""
    links: str = "trocken"
    rechts: str = "trocken"
    radius: float = 0.0
    linien: tuple = ()           # je Linie x0, y0, x1, y1, …
    pylonen: tuple = ()          # je Pylone x, y
    fahrzeuge: tuple = (None, None)      # Fahrzeug von Fahrt A und B
    fahrbahn: str = "trocken"    # als Text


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
    # Große Teile. Sie ändern sich selten und werden nur dann neu übertragen.
    buehne: Buehne = Buehne()
    spuren: tuple = (None, None)         # Spurdaten von Fahrt A und B
