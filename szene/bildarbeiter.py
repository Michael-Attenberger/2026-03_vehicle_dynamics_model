# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Bildarbeiter: das Programm im zweiten Prozess. Nimmt Aufträge an, zeichnet und speichert."""
import logging
import sys
import time

from PySide6.QtCore import QCoreApplication, QLocale, Qt
from PySide6.QtGui import QGuiApplication, QSurfaceFormat
from PySide6.QtQml import QQmlEngine
from PySide6.QtQuick3D import QQuick3D

from . import boden, karosserie, nutzfahrzeug, raupenband, spur, traktorform  # noqa: F401  (meldet die 3D-Formen bei QML an)
from .bildspeicher import Bildspeicher
from .diagrammbruecke import DiagrammBruecke
from .szenenbruecke import SzenenBruecke
from .video_schreiber import VideoSchreiber
from .zeichner import Zeichner


class Bildarbeiter:
    """Wartet auf Nachrichten (Name, Werte). Jeder Auftrag zum Speichern bekommt genau eine Antwort: einen Fehlertext
    oder einen leeren Text."""
    AUFNAHME = (1920, 1080)      # Bildpunkte von Bild und Video
    TEILER = 1.5                 # Schriftgröße im gespeicherten Bild
    BLATT = (2000, 1280)         # Bildpunkte des Diagrammblatts

    def __init__(self, leitung, speichername):
        self._leitung = leitung
        self._speicher = Bildspeicher(speichername)
        QSurfaceFormat.setDefaultFormat(QQuick3D.idealSurfaceFormat(4))
        self._app = QGuiApplication(sys.argv[:1])
        # Bilder für Folien sind immer hell, auch wenn der Computer im Dunkelmodus läuft
        self._app.styleHints().setColorScheme(Qt.ColorScheme.Light)
        QLocale.setDefault(QLocale(QLocale.Language.German, QLocale.Country.Germany))
        self._engine = QQmlEngine()
        self._bruecke = SzenenBruecke()
        self._bruecke.einrichten(self._engine)
        self._flaeche = Zeichner(self._engine, SzenenBruecke.QML / "Fahrszene" / "Bildflaeche.qml")
        self._masse = None                   # Größe der Anzeige: Breite, Höhe, Teiler
        self._buehne, self._spuren = None, (None, None)
        self._zustand = None                 # was als Nächstes zu zeichnen ist
        self._abgeholt = 0
        self._video = None
        self._laeuft = True

    @classmethod
    def starte(cls, leitung, speichername):
        """Einstieg des zweiten Prozesses."""
        try:
            cls(leitung, speichername).laufen()
        except (EOFError, BrokenPipeError, KeyboardInterrupt):
            pass                             # das Hauptprogramm ist weg
        except Exception:
            logging.getLogger(__name__).exception("Der Bildprozess ist abgebrochen.")
            raise

    def laufen(self):
        try:
            self._leitung.send("bereit")
            self._schleife()
        finally:
            if self._video:
                self._video.abbrechen()
            self._speicher.schliessen()

    def _schleife(self):
        while self._laeuft:
            # Beim Video kurz warten, damit Qt die Bilder weiterreichen kann
            if self._leitung.poll(0.001 if self._video else 0.02):
                while self._laeuft and self._leitung.poll():
                    name, *werte = self._leitung.recv()
                    getattr(self, name)(*werte)
            QCoreApplication.processEvents()
            if self._zustand is not None and self._masse and not self._video:
                self._zeige()

    # --- Zustände ---
    def _ganz(self, zustand, buehne, spuren):
        """Setzt die großen Teile wieder ein, die nur bei einer Änderung mitkommen."""
        if buehne is not None:
            self._buehne = buehne
        if spuren is not None:
            self._spuren = spuren
        object.__setattr__(zustand, "buehne", self._buehne)
        object.__setattr__(zustand, "spuren", self._spuren)
        return zustand

    def zeigen(self, *teile):
        """Nur der neueste Zustand zählt, ältere werden übersprungen."""
        self._zustand = self._ganz(*teile)
        self._abgeholt += 1

    def groesse(self, *masse):
        self._masse = masse

    def _zeige(self):
        anfang, zustand = time.perf_counter(), self._zustand
        self._zustand = None
        self._bruecke.setzen(zustand)
        self._flaeche.groesse(*self._masse)
        self._speicher.ablegen(*self._masse[:2], self._flaeche.zeichnen(fertig_aufgebaut=False))
        self._speicher.melde_erledigt(self._abgeholt)
        self._bruecke.melde_bildzeit(time.perf_counter() - anfang)

    # --- Aufnahme ---
    def _antworte(self, fehler=""):
        self._leitung.send(fehler)

    def _aufnehmen(self, teile):
        """Zeichnet einen Zustand in voller Güte und Größe."""
        self._bruecke.setzeGuete(2)
        self._bruecke.setzen(self._ganz(*teile))
        self._flaeche.groesse(*self.AUFNAHME, self.TEILER)
        return self._flaeche.als_bild()

    def bild_png(self, pfad, *teile):
        self._antworte("" if self._aufnehmen(teile).save(str(pfad)) else "Das Bild konnte nicht gespeichert werden.")

    def diagramme_png(self, pfad, blatt):
        daten = {d.name: (d, ablesung) for d, ablesung in blatt.diagramme}
        quelle = DiagrammBruecke(lambda g: daten[g][0], lambda g: daten[g][1])
        quelle.setzeZeit(blatt.zeit)
        zeichner = Zeichner(self._engine, SzenenBruecke.QML / "Fahrszene" / "Diagrammblatt.qml",
                            quelle=quelle, titel=blatt.titel, groessen=list(daten))
        zeichner.groesse(*self.BLATT, 2.0)
        gespeichert = zeichner.als_bild().save(str(pfad))
        zeichner.schliessen()
        self._antworte("" if gespeichert else "Die Diagramme konnten nicht gespeichert werden.")

    def video_beginnen(self, pfad, bildrate):
        self._video = VideoSchreiber(pfad, bildrate, self.AUFNAHME)
        self._video.angenommen.connect(self._antworte)
        self._video.fertig.connect(self._video_fertig)

    def video_bild(self, *teile):
        if self._video is None:
            self._ganz(*teile)
            self._antworte()                 # nach einem Abbruch kommen noch Bilder an
        else:
            self._video.bild(self._aufnehmen(teile))

    def video_abschliessen(self):
        if self._video is not None:
            self._video.abschliessen()

    def _video_fertig(self, fehler):
        video, self._video = self._video, None
        if fehler:
            video.abbrechen()
        video.deleteLater()
        self._antworte(fehler)

    def video_abbrechen(self):
        if self._video is not None:
            self._video.abbrechen()
            self._video.deleteLater()
            self._video = None

    def beenden(self):
        self._laeuft = False
