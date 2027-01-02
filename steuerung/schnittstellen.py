# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Schnittstellen: was eine Oberfläche, eine Bildquelle und eine Aufnahme können müssen.

Die Steuerung kennt nur diese Klassen. Welche Ausführung läuft, entscheidet `main.py`."""
from abc import ABC, abstractmethod
from typing import NamedTuple


class Oberflaeche(ABC):
    """Ein Fenster, das die Steuerung bedient."""
    name = ""

    @abstractmethod
    def starten(self):
        """Zeigt das Fenster und kehrt erst zurück, wenn es geschlossen ist."""

    @abstractmethod
    def beenden(self):
        """Schließt das Fenster."""


class Bild(NamedTuple):
    """Ein fertiges Bild der 3D-Szene."""
    nummer: int                  # steigt mit jedem neuen Bild
    breite: int
    hoehe: int
    punkte: memoryview           # je Punkt vier Bytes: rot, grün, blau, deckend. Gültig bis zum übernächsten Bild.


class Bildquelle(ABC):
    """Liefert fertige Bilder der 3D-Szene an Oberflächen, die selbst kein 3D können."""

    @abstractmethod
    def groesse(self, breite, hoehe, teiler=1.0):
        """Größe der Bilder in Bildpunkten. `teiler` = Bildpunkte je Punkt der Oberfläche, für lesbare Schrift."""

    @abstractmethod
    def zeigen(self, zustand):
        """Dieser `Bildzustand` soll als Nächstes gezeichnet werden. Wartet nicht darauf."""

    @abstractmethod
    def neuestes(self):
        """Das letzte fertige `Bild` oder None."""

    @abstractmethod
    def beenden(self):
        """Gibt alles wieder frei."""


class Aufnahmestand(NamedTuple):
    ausstehend: int = 0          # Aufträge, die noch nicht erledigt sind
    fehler: str = ""             # leer = kein Fehler


class Aufnahme(ABC):
    """Schreibt Bilder und Videos. Kein Aufruf wartet, den Fortschritt liefert `stand()`."""

    @abstractmethod
    def bild_png(self, pfad, zustand):
        """Speichert die 3D-Ansicht."""

    @abstractmethod
    def diagramme_png(self, pfad, blatt):
        """Speichert ein `Diagrammblatt`."""

    @abstractmethod
    def video_beginnen(self, pfad, bildrate):
        """Legt ein neues Video an."""

    @abstractmethod
    def video_bild(self, zustand):
        """Hängt ein Bild an."""

    @abstractmethod
    def video_abschliessen(self):
        """Macht das Video fertig."""

    @abstractmethod
    def video_abbrechen(self):
        """Bricht ab und löscht die angefangene Datei."""

    @abstractmethod
    def stand(self):
        """Ein `Aufnahmestand`: was noch zu tun ist und ob etwas schiefging. Ein Fehler wird nur einmal gemeldet."""
