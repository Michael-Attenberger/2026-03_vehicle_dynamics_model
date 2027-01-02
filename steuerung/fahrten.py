# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrten: berechnet Fahrt A und B und hebt sie auf."""
import time
from pathlib import Path
from typing import NamedTuple

from manoever import Auftrag, Lauf
from modell.einheiten import zahl_text

from .messgroesse import MESSGROESSEN, Diagrammblatt


class Fahrttext(NamedTuple):
    """Was unter den Diagrammen steht."""
    kurz: str                    # Einstellungen der Fahrt
    ergebnis: str                # Ergebnis in Worten
    manoever: str


class Fahrten:
    """Rechnet in Stücken, damit das Fenster bedienbar bleibt."""
    RECHENZEIT = 0.02            # so lange wird je Takt gerechnet, in s
    GROESSTE_DATEI = 50_000_000  # in Byte
    LIVE_ZEILEN = 2000           # so viel zeigen die Diagramme beim freien Fahren (20 s)

    def __init__(self, einstellungen, wiedergabe, melden, geaendert):
        self._einstellungen, self._wiedergabe = einstellungen, wiedergabe
        self._melden, self._geaendert = melden, geaendert
        self.a = self.b = None               # Lauf
        self._arbeit = None                  # (Kennung, Lauf) während der Berechnung

    @property
    def rechnet(self):
        return self._arbeit is not None

    # --- Berechnen ---
    def berechne(self, welche):
        """Startet die Berechnung von Fahrt "A" oder "B" mit den aktuellen Einstellungen."""
        auftrag = self._einstellungen.auftrag()
        if welche == "B":
            if self.a is None:
                self._melden("Bitte zuerst Fahrt A berechnen.", True)
                return
            if self.a.auftrag.manoever != auftrag.manoever:
                self._melden(f"Fahrt B braucht dasselbe Manöver wie Fahrt A: {self.a.auftrag.name_manoever}.", True)
                return
            hindernis = auftrag.art.hindernis(self.a.fahrzeug, auftrag.baue_fahrzeug())
            if hindernis:
                self._melden(hindernis, True)
                return
            auftrag.eingaben = list(self.a.auftrag.eingaben)
        self._beginne(welche, auftrag)

    def _beginne(self, welche, auftrag):
        try:
            lauf = Lauf(auftrag)
        except ValueError as e:
            self._melden(str(e), True)
            return
        self._wiedergabe.anhalten()
        self._arbeit = (welche, lauf)
        self._melden(f"Fahrt {welche} wird berechnet …")
        self._geaendert.ausloesen("ablauf")

    def weiterrechnen(self):
        """Rechnet ein Stück weiter. Ist die Fahrt fertig, beginnt die Wiedergabe."""
        welche, lauf = self._arbeit
        ende = time.perf_counter() + self.RECHENZEIT
        while not lauf.fertig and time.perf_counter() < ende:
            lauf.weiter(20)
        if not lauf.fertig:
            self._melden(f"Fahrt {welche} wird berechnet … {zahl_text(lauf.dauer, 1)} s")
            return
        self._arbeit = None
        self.uebernimm(welche, lauf)
        self._melden("")
        self._wiedergabe.umschalten()

    def uebernimm(self, welche, lauf, live=False):
        """Ersetzt Fahrt A oder B. Passt Fahrt B nicht mehr zu A, fällt sie weg."""
        if welche == "A":
            self.a = lauf
            if live or self.b is not None and not self._vergleichbar(lauf, self.b):
                self.b = None
        else:
            self.b = lauf
        self._wiedergabe.zeigeFahrten(self.a, self.b, live)
        self._geaendert.ausloesen("fahrt")

    @staticmethod
    def _vergleichbar(a, b):
        """Dasselbe Manöver auf derselben Strecke?"""
        return a.auftrag.manoever == b.auftrag.manoever and not a.auftrag.art.hindernis(a.fahrzeug, b.fahrzeug)

    def entferneB(self):
        if self.b is not None:
            zeit = self._wiedergabe.zeit
            self.b = None
            self._wiedergabe.zeigeFahrten(self.a, None)
            self._wiedergabe.setzeZeit(zeit)
            self._geaendert.ausloesen("fahrt")
            self._geaendert.ausloesen("ablauf")

    def lade(self, pfad):
        """Wiederholt eine Fahrt aus einer gespeicherten JSON-Datei. Die Datei gilt als unsicher und wird ganz geprüft."""
        try:
            pfad = Path(pfad)
            if pfad.stat().st_size > self.GROESSTE_DATEI:
                raise ValueError("Diese Datei ist zu groß.")
            auftrag = Auftrag.aus_json(pfad.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            self._melden("Die Datei konnte nicht gelesen werden.", True)
            return
        except ValueError as e:
            self._melden(str(e), True)
            return
        self._einstellungen.uebernimm(auftrag)
        self.entferneB()
        self._beginne("A", auftrag)

    # --- Anzeigen ---
    def text(self, welche):
        """`Fahrttext` von Fahrt "A" oder "B", None wenn es sie nicht gibt."""
        lauf = self.a if welche == "A" else self.b
        if lauf is None:
            return None
        return Fahrttext(lauf.auftrag.kurztext, lauf.ergebnis if lauf.fertig else "Freies Fahren läuft",
                         lauf.auftrag.name_manoever)

    @property
    def messgroessen(self):
        """Name jeder wählbaren Messgröße -> ihr Text in der Liste. Ab drei Achsen gibt es mehr Einträge."""
        achsen = self._achsen
        return {name: g.titel(achsen) for name, g in MESSGROESSEN.items() if g.ab_achsen <= achsen}

    @property
    def _achsen(self):
        """Zahl der Achsen, bei zwei Fahrten die größere."""
        return max((len(lauf.fahrzeug.achsen) for lauf in (self.a, self.b) if lauf), default=2)

    def diagramm(self, groesse):
        """`Diagrammdaten` dieser Messgröße für beide Fahrten. Gibt es ihre Achsen nicht mehr, sind es die für Achse 1
        und 2. Wie die gezeigte Messgröße heißt, steht in `name`."""
        g = MESSGROESSEN[groesse]
        return (g if g.ab_achsen <= self._achsen else MESSGROESSEN[g.ersatz]).diagramm(
            [None if lauf is None else lauf.aufzeichnung if lauf.fertig else lauf.aufzeichnung.ausschnitt(self.LIVE_ZEILEN)
             for lauf in (self.a, self.b)])

    def diagrammblatt(self, groessen):
        """Diese Messgrößen als `Diagrammblatt`, mit dem gezeigten Zeitpunkt."""
        a, b = self.text("A"), self.text("B")
        return Diagrammblatt(f"{a.manoever}  ·  A: {a.kurz}" + (f"  ·  B: {b.kurz}" if b else ""), self._wiedergabe.zeit,
                             tuple((self.diagramm(g), self._wiedergabe.ablesen(g)) for g in groessen))
