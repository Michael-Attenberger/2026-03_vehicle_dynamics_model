# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Instrumente: was Tacho, zweites Rundinstrument und Bordcomputer zeigen. Gezeichnet wird in der 3D-Szene."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import ceil, inf, isnan

from modell import Elektrodaten, Variodaten, Verbrennerdaten
from modell.einheiten import KMH, kilowattstunden, tempo_kmh, umdrehungen, zahl_text


@dataclass(frozen=True)
class Zeigerskala:
    """Skala eines Rundinstruments."""
    einheit: str
    von: float
    bis: float
    strich: float                # Abstand der Striche
    teiler: float = 1.0          # durch ihn werden die Zahlen auf der Skala geteilt
    rot_ab: float = inf
    gruen_bis: float = -inf      # Hier lädt der Motor die Batterie


@dataclass(frozen=True)
class Instrumentenwerte:
    """Anzeige eines Autos zu einem Zeitpunkt. Nur Daten."""
    tempo: float                 # in km/h
    zweiter: float               # Motordrehzahl in 1/min oder Leistung in kW
    text: str                    # derselbe Wert als Text
    zusatz: str                  # "Gang 3", "stufenlos" oder "lädt"
    skala: Zeigerskala
    titel: str                   # Überschrift des Bordcomputers
    zeilen: tuple                # Zeilen des Bordcomputers: Name und Wert
    tacho: Zeigerskala = Zeigerskala("km/h", 0.0, 260.0, 20.0)


class Tafel(ABC):
    """Weiß, was ein Auto mit dieser Art von Antrieb anzeigt."""
    DATEN = ()                   # Antriebsdaten, zu denen die Tafel passt
    # Höchsttempo in km/h, bis zu dem eine Skala gilt, dann ihr Ende und der Abstand der Striche
    TACHOS = ((60.0, 80.0, 10.0), (100.0, 120.0, 10.0), (inf, 260.0, 20.0))

    def __init__(self, fahrzeug, titel):
        self._titel, self._skala = titel, self._baue_skala(fahrzeug)
        hoechstens = round(fahrzeug.hoechsttempo / KMH, 6)
        self._tacho = Zeigerskala("km/h", 0.0, *next(t[1:] for t in self.TACHOS if hoechstens <= t[0]))

    @classmethod
    def fuer(cls, fahrzeug, titel):
        """Die passende Tafel für dieses Fahrzeug."""
        return next(art for art in cls.__subclasses__() if isinstance(fahrzeug.antriebsdaten, art.DATEN))(fahrzeug, titel)

    def werte(self, zeile):
        """`Instrumentenwerte` aus einer Zeile der Aufzeichnung als Wörterbuch."""
        tempo, zeit, weg = float(tempo_kmh(zeile["u"], zeile["v"])), zeile["t"], zeile["weg"]
        mittel = 3.6 * weg / zeit if zeit > 0 else tempo
        fahrt = (("Strecke", self._mit_vorsatz(weg, "m")), ("Fahrzeit", f"{zahl_text(zeit, 1)} s"),
                 ("Ø Tempo", f"{mittel:.0f} km/h"))
        return Instrumentenwerte(tempo, *self._zweites(zeile), self._skala, self._titel, fahrt + self._zeilen(zeile),
                                 self._tacho)

    @staticmethod
    def _mit_vorsatz(wert, einheit):
        """Ab 1000 mit „k“, zum Beispiel 1,25 km."""
        return f"{wert:.0f} {einheit}" if wert < 999.5 else f"{zahl_text(wert / 1000, 2)} k{einheit}"

    @abstractmethod
    def _baue_skala(self, fahrzeug):
        """`Zeigerskala` des zweiten Instruments."""

    @abstractmethod
    def _zweites(self, zeile):
        """Wert des zweiten Instruments, derselbe als Text und ein Zusatz."""

    @abstractmethod
    def _zeilen(self, zeile):
        """Zeilen des Bordcomputers, die nur dieser Antrieb hat."""


class Verbrennertafel(Tafel):
    """Motordrehzahl, Gang und Leistung."""
    DATEN = (Verbrennerdaten, Variodaten)
    SKALEN = ((3000.0, 250.0), (5000.0, 500.0), (7000.0, 500.0))     # Ende und Abstand der Striche in 1/min

    def _baue_skala(self, fahrzeug):
        rot = umdrehungen(fahrzeug.antriebsdaten.hoechstdrehzahl)
        ende, strich = next((s for s in self.SKALEN if s[0] >= rot + 500), self.SKALEN[-1])
        return Zeigerskala("1/min", 0.0, ende, strich, 1000.0, rot_ab=rot)

    def _zweites(self, zeile):
        drehzahl = umdrehungen(zeile["motordrehzahl"])
        return drehzahl, str(round(drehzahl / 10) * 10), " ".join(self._gang(zeile)).strip()

    def _zeilen(self, zeile):
        name, wert = self._gang(zeile)
        return (name or "Getriebe", wert), ("Leistung", f"{zeile['leistung'] / 1e3:.0f} kW")

    @staticmethod
    def _gang(zeile):
        """„Gang“ und seine Nummer. Ein Getriebe ohne Gänge ist stufenlos."""
        return ("", "stufenlos") if isnan(zeile["gang"]) else ("Gang", f"{zeile['gang']:.0f}")


class Elektrotafel(Tafel):
    """Leistung, Ladezustand und Energie."""
    DATEN = (Elektrodaten,)

    def _baue_skala(self, fahrzeug):
        laden = 50.0 * ceil(fahrzeug.antriebsdaten.ladeleistung / 50e3)
        return Zeigerskala("kW", -laden, 50.0 * ceil(fahrzeug.leistung / 50e3), 25.0, gruen_bis=0.0)

    def _zweites(self, zeile):
        leistung = zeile["leistung"] / 1e3
        rund = round(leistung)
        return leistung, str(rund).replace("-", "−"), "lädt" if rund < 0 else ""

    def _zeilen(self, zeile):
        wh = {n: 1000 * kilowattstunden(zeile[n]) for n in ("verbraucht", "zurueckgewonnen")}
        return (("Ladezustand", f"{zahl_text(100 * zeile['ladezustand'], 1)} %"),
                ("Verbraucht", self._mit_vorsatz(wh["verbraucht"], "Wh")),
                ("Zurückgewonnen", self._mit_vorsatz(wh["zurueckgewonnen"], "Wh")))
