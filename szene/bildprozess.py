# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildprozess: liefert Bilder der 3D-Szene und speichert sie, ohne das Hauptprogramm aufzuhalten."""
import multiprocessing
from dataclasses import replace

from steuerung import Aufnahme, Aufnahmestand, Bildquelle

from .bildarbeiter import Bildarbeiter
from .bildspeicher import Bildspeicher


class Bildprozess(Bildquelle, Aufnahme):
    """Die Seite im Hauptprogramm. Der zweite Prozess startet erst, wenn er gebraucht wird.

    Auf dem Mac brauchen Qt und Dear PyGui beide den Hauptthread. Das geht nur in getrennten Prozessen."""
    VORAUS = 2                   # so viele Zustände dürfen ungezeichnet unterwegs sein
    FRIST = 5.0                  # so lange darf der zweite Prozess zum Beenden brauchen, in s
    ABGESTUERZT = "Der Bildprozess wurde unerwartet beendet. Bitte noch einmal versuchen."

    def __init__(self):
        self._prozess = self._leitung = self._speicher = None
        self._bereit = False
        self._masse = None
        self._gezeigt = self._wartend = None
        self._gesendet = 0
        self._buehne, self._spuren = None, None      # was der zweite Prozess schon kennt
        self._ausstehend, self._fehler = 0, ""
        self._video = None                           # Pfad des angefangenen Videos

    # --- Zweiter Prozess ---
    def _starten(self):
        if self._prozess is not None and self._prozess.is_alive():
            return
        self._aufgeben()
        umgebung = multiprocessing.get_context("spawn")
        self._speicher = Bildspeicher()
        self._leitung, dort = umgebung.Pipe()
        self._prozess = umgebung.Process(target=Bildarbeiter.starte, args=(dort, self._speicher.name), daemon=True)
        self._prozess.start()
        dort.close()
        if self._masse:
            self._senden("groesse", *self._masse)

    def _aufgeben(self):
        """Räumt nach dem Ende des zweiten Prozesses auf."""
        if self._leitung is not None:
            self._leitung.close()
            self._speicher.schliessen()
        if self._video is not None:
            self._video.unlink(missing_ok=True)      # keine halbe Datei zurücklassen
        self._prozess = self._leitung = self._speicher = self._video = None
        self._buehne = self._spuren = self._gezeigt = None
        self._bereit, self._gesendet = False, 0

    def _senden(self, name, *werte):
        try:
            self._leitung.send((name, *werte))
        except (BrokenPipeError, ConnectionResetError, OSError):
            self._fehler = self.ABGESTUERZT

    def _empfangen(self):
        """Holt alle Antworten ab."""
        try:
            while self._leitung is not None and self._leitung.poll():
                antwort = self._leitung.recv()
                if antwort == "bereit":
                    self._bereit = True
                else:
                    self._ausstehend = max(0, self._ausstehend - 1)
                    self._fehler = self._fehler or antwort
        except (EOFError, ConnectionResetError, OSError):
            self._fehler = self.ABGESTUERZT if self._ausstehend else ""
            self._ausstehend = 0
            self._aufgeben()

    def _teile(self, zustand):
        """Straße und Spuren sind groß und ändern sich selten. Sie gehen nur mit, wenn sie neu sind."""
        buehne = None if zustand.buehne is self._buehne else zustand.buehne
        spuren = None if zustand.spuren is self._spuren else zustand.spuren
        self._buehne, self._spuren = zustand.buehne, zustand.spuren
        return replace(zustand, buehne=None, spuren=None), buehne, spuren

    # --- Bildquelle ---
    def groesse(self, breite, hoehe, teiler=1.0):
        masse = (*Bildspeicher.passend(breite, hoehe), teiler)
        if masse != self._masse:
            self._masse = masse
            neu = self._prozess is None
            self._starten()
            if not neu:
                self._senden("groesse", *masse)
            self._wartend, self._gezeigt = self._wartend or self._gezeigt, None

    def zeigen(self, zustand):
        if zustand is not self._gezeigt:
            self._wartend = zustand
        self._weitergeben()

    def _weitergeben(self):
        """Schickt den neuesten Zustand, sobald der zweite Prozess nachkommt. Sonst würde sich ein Stau bilden."""
        if self._masse is None or self._wartend is None:
            return
        self._starten()
        self._empfangen()
        if self._bereit and self._gesendet - self._speicher.erledigt < self.VORAUS:
            self._senden("zeigen", *self._teile(self._wartend))
            self._gesendet += 1
            self._gezeigt, self._wartend = self._wartend, None

    def neuestes(self):
        self._weitergeben()
        return None if self._speicher is None else self._speicher.neuestes()

    # --- Aufnahme ---
    def _auftrag(self, name, *werte):
        self._starten()
        self._ausstehend += 1
        self._senden(name, *werte)

    def bild_png(self, pfad, zustand):
        self._starten()
        self._auftrag("bild_png", pfad, *self._teile(zustand))
        self._gezeigt = None                         # danach die Anzeige neu zeichnen

    def diagramme_png(self, pfad, blatt):
        self._auftrag("diagramme_png", pfad, blatt)

    def video_beginnen(self, pfad, bildrate):
        self._starten()
        self._fehler, self._video = "", pfad
        self._senden("video_beginnen", pfad, bildrate)

    def video_bild(self, zustand):
        self._auftrag("video_bild", *self._teile(zustand))

    def video_abschliessen(self):
        self._auftrag("video_abschliessen")

    def video_abbrechen(self):
        if self._leitung is not None:
            self._senden("video_abbrechen")

    def stand(self):
        self._empfangen()
        if self._prozess is not None and not self._prozess.is_alive() and self._ausstehend:
            self._fehler, self._ausstehend = self.ABGESTUERZT, 0
            self._aufgeben()
        fehler, self._fehler = self._fehler, ""
        if self._ausstehend == 0 and not fehler:
            self._video = None                       # fertig, die Datei darf bleiben
        return Aufnahmestand(self._ausstehend, fehler)

    def beenden(self):
        """Beendet den zweiten Prozess und gibt den Speicher frei."""
        if self._prozess is None:
            return
        self._senden("beenden")
        self._prozess.join(self.FRIST)
        if self._prozess.is_alive():
            self._prozess.terminate()
            self._prozess.join()
        self._aufgeben()
