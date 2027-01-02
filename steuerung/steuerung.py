# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Steuerung: das einzige Objekt, das eine Oberfläche kennen muss."""
from .anzeige import Anzeige
from .einstellungen import Einstellungen
from .ereignis import Ereignis
from .export import Export
from .fahrten import Fahrten
from .live_fahrt import LiveFahrt
from .tastatur import Tastatur
from .wiedergabe import Wiedergabe


class Steuerung:
    """Verbindet Einstellungen, Fahrten, Wiedergabe, freies Fahren und Export.

    Die Oberfläche ruft bei jedem Bild `takt(dt)` auf. Jede Änderung meldet das Ereignis `geaendert` mit einem
    dieser Wörter: einstellung, manoever, fahrt, ablauf, zeit, meldung, export, diagramm, anzeige."""

    def __init__(self, aufnahme=None, ordner=None, fahrzeuge=None):
        self.meldung, self.fehler = "", False
        self.geaendert = Ereignis()
        self.einstellungen = Einstellungen(self.melden, self.geaendert, fahrzeuge)
        self.anzeige = Anzeige(self.geaendert)
        self.wiedergabe = Wiedergabe(self.anzeige, self.geaendert)
        self.fahrten = Fahrten(self.einstellungen, self.wiedergabe, self.melden, self.geaendert)
        self.live = LiveFahrt(self.fahrten, self.wiedergabe, self.melden, self.geaendert)
        self.tastatur = Tastatur(self)
        self.export = Export(self.fahrten, self.wiedergabe, aufnahme, ordner, self.melden, self.geaendert)

    def melden(self, text, fehler=False):
        """Zeigt dem Nutzer einen Satz. Leerer Text löscht die Meldung."""
        self.meldung, self.fehler = text, fehler
        self.geaendert.ausloesen("meldung")

    @property
    def beschaeftigt(self):
        """Läuft eine Berechnung, eine freie Fahrt oder ein Export? Dann sind neue Aufträge gesperrt."""
        return self.fahrten.rechnet or self.live.laeuft or self.export.laeuft

    @property
    def braucht_takt(self):
        """Muss `takt` auch laufen, wenn das Fenster nicht gezeichnet wird?"""
        return self.fahrten.rechnet or self.export.laeuft

    @property
    def text_a(self):
        """Beschriftung des Hauptknopfs."""
        if self.live.laeuft:
            return "Fahrt beenden (Esc)"
        return "Freie Fahrt starten" if self.einstellungen.art.live else "Fahrt A berechnen"

    @property
    def text_b(self):
        return "Als Fahrt B wiederholen" if self.einstellungen.art.live else "Fahrt B berechnen"

    def hauptknopf(self):
        """Der Hauptknopf: Fahrt A berechnen oder die freie Fahrt starten und beenden."""
        if self.live.laeuft:
            self.live.beenden()
        else:
            self.berechne("A")

    def berechne(self, welche):
        """Startet Fahrt "A" oder "B". Beim freien Fahren fährt der Nutzer Fahrt A selbst."""
        if self.beschaeftigt:
            return
        if welche == "A" and self.einstellungen.art.live:
            self.live.starten(self.einstellungen.auftrag())
        else:
            self.fahrten.berechne(welche)

    def lade(self, pfad):
        """Öffnet eine gespeicherte Fahrt."""
        if not self.beschaeftigt:
            self.fahrten.lade(pfad)

    def takt(self, dt):
        """Ein Schritt für alles. `dt` ist die Zeit seit dem letzten Aufruf in s. Ergebnis: der gezeigte `Bildzustand`."""
        if self.live.laeuft:
            return self.live.bild(dt)
        if self.fahrten.rechnet:
            self.fahrten.weiterrechnen()
        elif self.export.laeuft:
            self.export.weiter()
        else:
            return self.wiedergabe.bild(dt)
        return self.wiedergabe.zustand

    def umschalten(self):
        """Start oder Pause, außer es wird gerade gerechnet oder gespeichert."""
        if not self.beschaeftigt:
            self.wiedergabe.umschalten()

    def setzeZeit(self, t):
        """Springt zu einem Zeitpunkt, außer es wird gerade gespeichert."""
        if not self.export.laeuft:
            self.wiedergabe.setzeZeit(t)

    def einzelbild(self, richtung):
        if not self.beschaeftigt:
            self.wiedergabe.einzelbild(richtung)

    def aufraeumen(self):
        """Beim Beenden: laufenden Export abbrechen und keine halbe Datei zurücklassen."""
        self.export.abbrechen()
