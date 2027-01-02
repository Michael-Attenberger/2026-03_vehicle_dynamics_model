# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Ergebnisordner: vergibt Dateinamen und überschreibt nie etwas."""
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


class Ergebnisordner:
    """Der Ordner, in dem Messwerte, Bilder und Videos landen."""
    STANDARD = Path(__file__).resolve().parent.parent / "ergebnisse"

    def __init__(self, pfad=None):
        self.pfad = Path(pfad or self.STANDARD)

    def freier_pfad(self, auftrag, endungen, zusatz="", jetzt=None):
        """Neuer Dateiname ohne Endung. Keine der Endungen ist dafür schon vergeben."""
        self.pfad.mkdir(parents=True, exist_ok=True)
        fahrzeug = re.sub(r"[^\w-]+", "-", auftrag.bezeichnung or auftrag.fahrzeug).strip("-") or "Fahrzeug"
        zeit = (jetzt or datetime.now()).strftime("%Y-%m-%d_%H%M")
        name = f"{zeit}_{fahrzeug}_{auftrag.art.kurzname}{zusatz}"
        nummer = 1
        while True:
            pfad = self.pfad / (name if nummer == 1 else f"{name}_{nummer}")
            if not any(self.mit_endung(pfad, e).exists() for e in endungen):
                return pfad
            nummer += 1

    @staticmethod
    def mit_endung(pfad, endung):
        """Hängt die Endung an, auch wenn im Namen schon ein Punkt steht."""
        return pfad.with_name(pfad.name + endung)

    def oeffnen(self):
        """Zeigt den Ordner im Dateifenster des Betriebssystems."""
        self.pfad.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(self.pfad)
        else:
            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(self.pfad)], check=False)

    def schreibe_auftrag(self, pfad, auftrag):
        """Legt die Einstellungen der Fahrt als JSON neben die Messwerte."""
        ziel = self.mit_endung(pfad, ".json")
        with open(ziel, "x", encoding="utf-8") as f:
            f.write(auftrag.als_json())
        return ziel
