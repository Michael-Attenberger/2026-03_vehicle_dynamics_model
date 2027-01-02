# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Messgrößen für die Diagramme: Linien, Werte und runde Achsen."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import ceil, floor, log10

import numpy as np

from modell.einheiten import G, schlupf_prozent, schwimmwinkel, tempo_kmh, umdrehungen, zahl_text

from .gestaltung import Gestaltung


@dataclass(frozen=True)
class Achse:
    """Runde Grenzen und Schrittweite."""
    von: float
    bis: float
    schritt: float

    @classmethod
    def rund(cls, klein, gross, teile=4):
        """Kleinste runde Achse, auf die der Bereich passt."""
        if gross - klein < 1e-6:
            mitte = max(1.0, abs(gross))
            klein, gross = klein - mitte / 2, gross + mitte / 2
        roh = (gross - klein) / teile
        zehner = 10 ** floor(log10(roh))
        schritt = next(f * zehner for f in (1, 2, 2.5, 5, 10) if f * zehner >= roh * 0.999)
        return cls(floor(klein / schritt + 1e-9) * schritt, ceil(gross / schritt - 1e-9) * schritt, schritt)

    @property
    def stellen(self):
        """So viele Nachkommastellen braucht die Beschriftung."""
        return next((n for n in range(4) if abs(round(self.schritt, n) - self.schritt) < 1e-9), 3)

    def striche(self):
        """Werte und Texte der Beschriftung."""
        erster = ceil(self.von / self.schritt - 1e-9)
        werte = [n * self.schritt for n in range(erster, floor(self.bis / self.schritt + 1e-9) + 1)]
        return [(w, zahl_text(w + 0.0, self.stellen).replace("-", "−")) for w in werte]


@dataclass(frozen=True, eq=False)
class Diagrammdaten:
    """Ein Diagramm, fertig zum Zeichnen. Nur Daten."""
    name: str                    # Name der Messgröße
    titel: str                   # Text in der Liste und Überschrift im gespeicherten Bild
    einheit: str
    kurven: tuple                # für Fahrt A und B je eine Liste mit Linien (x, y)
    x: Achse
    y: Achse
    kreis: bool = False          # Reibungskreis: längs über quer statt über der Zeit
    radnamen: tuple = ()         # eine Linie je Rad: wie die Räder heißen
    mit_b: bool = False          # Gibt es eine Fahrt B?

    @property
    def je_rad(self):
        """Eine Linie je Rad statt einer je Fahrt?"""
        return bool(self.radnamen)


@dataclass(frozen=True)
class Ablesung:
    """Werte beider Fahrten zum gezeigten Zeitpunkt. Leer, wenn es die Fahrt nicht gibt."""
    texte: tuple = ((), ())
    punkte: tuple = ((), ())     # nur Reibungskreis: (quer, längs) in g


@dataclass(frozen=True, eq=False)
class Diagrammblatt:
    """Diagramme untereinander, zum Speichern als Bild. Nur Daten."""
    titel: str
    zeit: float
    diagramme: tuple             # je Diagramm (Diagrammdaten, Ablesung)


class Messgroesse(ABC):
    """Liefert Linien und Werte aus einer `Aufzeichnung`."""
    PUNKTE = 700                 # so viele Punkte je Linie reichen für jeden Bildschirm
    kreis = False
    ab_achsen = 2                # so viele Achsen muss ein Fahrzeug mindestens haben

    def __init__(self, name, einheit, stellen):
        self.name, self.einheit, self._stellen = name, einheit, stellen

    def titel(self, achsen):
        """Text in der Liste, wenn die gezeigten Fahrzeuge so viele Achsen haben."""
        return self.name

    def radnamen(self, aufzeichnung):
        """Namen der Räder, wenn es eine Linie je Rad gibt."""
        return ()

    @abstractmethod
    def linien(self, aufzeichnung):
        """Liste von (x, y), eine Linie oder eine je Rad."""

    def wert_text(self, aufzeichnung):
        """Werte der letzten Zeile als Text, einer je Linie."""
        return tuple(f"{zahl_text(round(float(y[-1]), self._stellen) + 0.0, self._stellen)} {self.einheit}"
                     for _, y in self.linien(aufzeichnung))

    def punkt(self, aufzeichnung):
        """Nur Reibungskreis: der aktuelle Punkt."""
        return ()

    def ablesen(self, zeilen):
        """Werte zu einem Zeitpunkt. `zeilen` ist je Fahrt eine Aufzeichnung mit einer Zeile oder None."""
        return Ablesung(tuple(() if z is None else self.wert_text(z) for z in zeilen),
                        tuple(() if z is None else self.punkt(z) for z in zeilen))

    def diagramm(self, aufzeichnungen):
        """`Diagrammdaten` für die Fahrten A und B. None steht für eine fehlende Fahrt."""
        alle = [[] if a is None else self.linien(a) for a in aufzeichnungen]
        x, y = self._achsen([kurve for linien in alle for kurve in linien] or [(np.zeros(2), np.zeros(2))])
        # Es gelten die Namen des Fahrzeugs mit den meisten Rädern
        groesste = max((a for a in aufzeichnungen if a is not None), key=lambda a: len(a.radnamen), default=None)
        return Diagrammdaten(
            self.name, self.titel(2 if groesste is None else len(groesste.radnamen) // 2), self.einheit,
            tuple([self._verdichten(*k) for k in linien] for linien in alle), x, y, self.kreis,
            () if groesste is None else self.radnamen(groesste), aufzeichnungen[1] is not None)

    def _achsen(self, kurven):
        x0, x1 = min(float(x.min()) for x, _ in kurven), max(float(x.max()) for x, _ in kurven)
        y0, y1 = min(float(y.min()) for _, y in kurven), max(float(y.max()) for _, y in kurven)
        # Die Zeitachse endet genau am Ende der Fahrt, nur die Schrittweite ist rund
        return (Achse(x0, max(x1, x0 + 0.01), Achse.rund(x0, max(x1, x0 + 1), 6).schritt),
                Achse.rund(min(0.0, y0), max(0.0, y1)))

    def _verdichten(self, x, y):
        """Weniger Punkte, aber jede Spitze bleibt: je Abschnitt der kleinste und der größte Wert."""
        n = len(x)
        if n <= self.PUNKTE:
            return x, y
        k = ceil(n / (self.PUNKTE // 2))
        voll = n // k * k
        block = y[:voll].reshape(-1, k)
        start = np.arange(0, voll, k)
        i = np.unique(np.concatenate([start + block.argmin(1), start + block.argmax(1), [0, n - 1]]))
        return x[i], y[i]


class Einzelgroesse(Messgroesse):
    """Eine Linie, zum Beispiel die Gierrate."""

    def __init__(self, name, einheit, stellen, spalten, umrechnung=np.asarray):
        super().__init__(name, einheit, stellen)
        self._spalten, self._umrechnung = spalten, umrechnung

    def linien(self, aufzeichnung):
        return [(aufzeichnung.spalte("t"), self._umrechnung(*(aufzeichnung.spalte(s) for s in self._spalten)))]


class Radgroesse(Messgroesse):
    """Eine Linie je Rad an zwei Achsen, zum Beispiel die Radlasten."""

    def __init__(self, name, einheit, stellen, spalte, umrechnung=np.asarray, erste_achse=1):
        """`erste_achse` ist 1 für Achse 1 und 2 oder 3 für Achse 3 und 4."""
        self._lang = f"{name} Achse {erste_achse} und {erste_achse + 1}"
        super().__init__(name if erste_achse == 1 else self._lang, einheit, stellen)
        self.ersatz = name       # diese Messgröße gibt es bei jedem Fahrzeug
        self.ab_achsen = max(2, erste_achse)
        self._spalte, self._umrechnung = spalte, umrechnung
        self._raeder = slice(2 * erste_achse - 2, 2 * erste_achse + 2)

    def titel(self, achsen):
        return self.name if achsen == 2 else self._lang

    def radnamen(self, aufzeichnung):
        return tuple(Gestaltung.RADNAMEN.get(rad, rad) for rad in aufzeichnung.radnamen[self._raeder])

    def linien(self, aufzeichnung):
        werte = self._umrechnung(aufzeichnung.je_rad(self._spalte)[:, self._raeder])
        return [(aufzeichnung.spalte("t"), y) for y in werte.T]

    def wert_text(self, aufzeichnung):
        texte = super().wert_text(aufzeichnung)
        return texte + ("–",) * (4 - len(texte))     # Räder, die es nur beim anderen Fahrzeug gibt


class Schraeglauf(Radgroesse):
    """Schräglaufwinkel aus dem gespeicherten Tangens."""

    def __init__(self, erste_achse=1):
        super().__init__("Schräglaufwinkel", "Grad", 1, "schraeg", erste_achse=erste_achse)

    def linien(self, aufzeichnung):
        return [(t, np.degrees(np.arctan(y))) for t, y in super().linien(aufzeichnung)]


class Reibungskreis(Messgroesse):
    """Längsbeschleunigung über Querbeschleunigung in g."""
    kreis = True
    PUNKTE = 1500

    def __init__(self):
        super().__init__("Reibungskreis", "g", 2)

    def linien(self, aufzeichnung):
        return [(aufzeichnung.spalte("ay") / G, aufzeichnung.spalte("ax") / G)]

    def punkt(self, aufzeichnung):
        quer, laengs = self.linien(aufzeichnung)[0]
        return float(quer[-1]), float(laengs[-1])

    def wert_text(self, aufzeichnung):
        return (f"{zahl_text(float(np.hypot(*self.punkt(aufzeichnung))), 2)} g",)

    def _achsen(self, kurven):
        groesster = max(float(np.abs(w).max()) for kurve in kurven for w in kurve)
        r = ceil(max(1.0, groesster * 1.05) * 2) / 2
        return Achse(-r, r, 1.0), Achse(-r, r, 0.5)

    def _verdichten(self, x, y):
        je = max(1, len(x) // self.PUNKTE)
        return x[::je], y[::je]


MESSGROESSEN = {g.name: g for g in (
    Einzelgroesse("Geschwindigkeit", "km/h", 1, ("u", "v"), tempo_kmh),
    Einzelgroesse("Längsbeschleunigung", "m/s²", 1, ("ax",)),
    Einzelgroesse("Querbeschleunigung", "m/s²", 1, ("ay",)),
    Einzelgroesse("Gierrate", "Grad/s", 1, ("gierrate",), np.degrees),
    Einzelgroesse("Schwimmwinkel", "Grad", 1, ("u", "v"), schwimmwinkel),
    Einzelgroesse("Wankwinkel", "Grad", 1, ("wank",), np.degrees),
    Einzelgroesse("Nickwinkel", "Grad", 1, ("nick",), np.degrees),
    Einzelgroesse("Lenkradwinkel", "Grad", 0, ("lenkrad",), np.degrees),
    Einzelgroesse("Motordrehzahl", "1/min", 0, ("motordrehzahl",), umdrehungen),
    Einzelgroesse("Leistung", "kW", 1, ("leistung",), lambda watt: watt / 1e3),
    Radgroesse("Radlasten", "N", 0, "last"),
    Radgroesse("Radlasten", "N", 0, "last", erste_achse=3),
    Schraeglauf(),
    Schraeglauf(erste_achse=3),
    Radgroesse("Schlupf", "%", 1, "schlupf", schlupf_prozent),
    Radgroesse("Schlupf", "%", 1, "schlupf", schlupf_prozent, erste_achse=3),
    Reibungskreis(),
)}
