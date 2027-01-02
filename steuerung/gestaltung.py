# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Gestaltung: Farben, Texte und Tasten für alle Oberflächen an einer Stelle."""
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Farben:
    """Ein Farbschema. Fahrten, Räder und Kräfte haben in jeder Oberfläche dieselbe Farbe (Regel G8)."""
    dunkel: bool = False
    grund: str = "#f3f3f3"
    flaeche: str = "#fdfdfd"
    rand: str = "#e4e4e4"
    gitter: str = "#e9e9e9"
    text: str = "#1b1b1b"
    text_leise: str = "#5f5f5f"
    akzent: str = "#1668c1"
    auf_akzent: str = "#ffffff"
    fehler: str = "#b3261e"
    fahrt_a: str = "#257de0"
    fahrt_b: str = "#f47230"
    radlast: str = "#00b894"
    laengskraft: str = "#f2a600"
    seitenkraft: str = "#e0348b"
    fahrzeugachse: str = "#8a9099"
    fahrtrichtung: str = "#6a4ce2"
    momentanpolachse: str = "#e01b1b"
    raeder: tuple = ("#257de0", "#f47230", "#00b894", "#f2a600")     # vorn links, vorn rechts, hinten links, hinten rechts


class Gestaltung:
    """Alles, was in den drei Oberflächen gleich aussieht oder gleich heißt."""
    HELL = Farben()
    DUNKEL = replace(HELL, dunkel=True, grund="#202020", flaeche="#2c2c2c", rand="#3b3b3b", gitter="#3a3a3a",
                     text="#ffffff", text_leise="#c8c8c8", akzent="#60a8f5", auf_akzent="#000000", fehler="#ff99a4",
                     fahrt_a="#4f9df0", raeder=("#4f9df0", "#f47230", "#00b894", "#f2a600"))
    SCHRIFT_KLEIN, SCHRIFT, SCHRIFT_GROSS = 11, 13, 15       # in Punkt

    TITEL = "Fahrdynamik-Modell"
    # Räder bei zwei Achsen. Ab drei Achsen heißen sie 1L, 1R, 2L und so weiter.
    RADNAMEN = {"VL": "vorn links", "VR": "vorn rechts", "HL": "hinten links", "HR": "hinten rechts"}
    ANTRIEBSNAMEN = {"vorn": "Vorderräder", "hinten": "Hinterräder", "allrad": "Allrad"}
    TEMPI = ((0.1, "0,1x"), (0.25, "0,25x"), (0.5, "0,5x"), (1.0, "1x"))
    VERSTAERKUNGEN = ((1, "echt"), (2, "2-fach"), (3, "3-fach"))
    # Was die Tasten beim freien Fahren tun
    FAHRTASTEN = {"links": ("Left", "A"), "rechts": ("Right", "D"), "gas": ("Up", "W"), "bremse": ("Down", "S"),
                  "voll": ("Space",)}
    TEXT_LIVE = "Pfeiltasten oder W A S D: fahren · Leertaste: Vollbremsung · R: zurücksetzen · Esc: beenden"
    TIPPS = {
        "ansicht": "3D-Ansicht als PNG speichern", "video": "Animation als MP4 speichern",
        "diagramme": "Beide Diagramme als PNG speichern", "messwerte": "Alle Größen als CSV speichern",
        "laden": "Gespeicherte Fahrt öffnen und neu berechnen", "ordner": "Ordner mit den gespeicherten Dateien",
        "hilfe": "Kurze Anleitung", "dunkel": "Helles oder dunkles Farbschema", "anfang": "Zum Anfang",
        "zurueck": "Ein Bild zurück", "start": "Start und Pause", "vor": "Ein Bild vor", "b_weg": "Fahrt B entfernen",
        "ausgangswerte": "Alle Regler auf die Werte des Fahrzeugs stellen"}
    _HILFE = Path(__file__).resolve().parent.parent / "daten" / "hilfe.md"

    @classmethod
    def farben(cls, dunkel):
        return cls.DUNKEL if dunkel else cls.HELL

    @classmethod
    def hilfetext(cls):
        """Die Hilfeseite als Markdown."""
        return cls._HILFE.read_text(encoding="utf-8")

    @staticmethod
    def zeit_text(sekunden):
        return f"{sekunden:.2f} s".replace(".", ",")
