# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Steuerung ohne Fenster: Helfer für Tests, läuft ohne Qt, Flet und Dear PyGui."""
import tempfile
from pathlib import Path

from modell import Fahrzeugkatalog
from steuerung import Aufnahme, Aufnahmestand, Steuerung


class Testaufnahme(Aufnahme):
    """Schreibt keine echten Bilder, sondern merkt sich die Aufträge. Je Abfrage wird einer fertig."""

    def __init__(self, fehler=""):
        self.auftraege, self._offen, self._fehler = [], 0, fehler

    def _neu(self, *auftrag):
        self.auftraege.append(auftrag)
        self._offen += 1

    def bild_png(self, pfad, zustand):
        self._neu("bild", pfad, zustand)

    def diagramme_png(self, pfad, blatt):
        self._neu("diagramme", pfad, blatt)

    def video_beginnen(self, pfad, bildrate):
        self.auftraege.append(("video", pfad, bildrate))

    def video_bild(self, zustand):
        self._neu("videobild", zustand)

    def video_abschliessen(self):
        self._neu("ende")

    def video_abbrechen(self):
        self.auftraege.append(("abbruch",))
        self._offen = 0

    def stand(self):
        self._offen = max(0, self._offen - 1)
        fehler, self._fehler = self._fehler, ""
        return Aufnahmestand(self._offen, fehler)

    def namen(self):
        return [a[0] for a in self.auftraege]


class Stand:
    """Eine Steuerung mit eigenem Ordner. Ersetzt Nutzer und Uhr."""

    def __init__(self, test, aufnahme=None):
        ordner = tempfile.TemporaryDirectory()
        test.addCleanup(ordner.cleanup)
        self.ordner = Path(ordner.name)
        self.aufnahme = aufnahme or Testaufnahme()
        self.st = Steuerung(self.aufnahme, self.ordner / "ergebnisse",
                            Fahrzeugkatalog(eigene=self.ordner / "eigene_fahrzeuge.json"))
        self.worte = []
        self.st.geaendert.verbinden(self.worte.append)

    def warten(self, hoechstens=20_000):
        """Takte, bis alles fertig ist."""
        for _ in range(hoechstens):
            if not self.st.beschaeftigt:
                return
            self.st.takt(0.016)
        raise AssertionError("Die Steuerung wird nicht fertig. " + self.st.meldung)

    def manoever(self, name):
        self.st.einstellungen.setzeManoever(self.st.einstellungen.manoever.index(name))

    def rechne(self, welche="A", manoever=None, fahrzeug="Limousine", links="trocken", rechts=None, **parameter):
        """Stellt alles ein und berechnet die Fahrt. Danach steht die Wiedergabe am Anfang."""
        st, e = self.st, self.st.einstellungen
        if manoever:
            self.manoever(manoever)
        e.setzeFahrzeug(fahrzeug)
        e.setzeFahrbahn("links", links)
        e.setzeFahrbahn("rechts", rechts or links)
        for name, wert in parameter.items():
            if not e.setzeParameter(name, str(wert)):
                raise AssertionError(st.meldung)
        st.berechne(welche)
        self.warten()
        if st.fehler:
            raise AssertionError(st.meldung)
        st.wiedergabe.anhalten()
        return getattr(st.fahrten, welche.lower())

    def dateien(self, muster):
        return sorted((self.ordner / "ergebnisse").glob(muster))
