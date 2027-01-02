# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Startet das Fahrdynamik-Modell:  python main.py [--oberflaeche fluent|dearpygui|flet]"""
import argparse
import logging
import sys
from pathlib import Path

from oberflaechen import Oberflaechenkatalog

PROTOKOLL = Path(__file__).resolve().parent / "ergebnisse" / "protokoll.log"


def lies_befehl(katalog, argumente=None):
    """Wertet den Startbefehl aus. Fehlt die Bibliothek, endet das Programm mit dem Befehl zum Installieren."""
    leser = argparse.ArgumentParser(description="Fahrdynamik-Modell: Fahrmanöver berechnen und in 3D ansehen.")
    leser.add_argument("--oberflaeche", choices=katalog.namen(), default=katalog.STANDARD,
                       help="; ".join(f"{n} = {katalog.text(n)}" for n in katalog.namen()))
    name = leser.parse_args(argumente).oberflaeche
    fehlend = katalog.fehlende_pakete(name)
    if fehlend:
        sys.exit(f"Für die Oberfläche „{name}“ fehlt: {', '.join(fehlend)}.\n"
                 f"Bitte einmal ausführen:  {katalog.installation(name)}")
    return name


def protokoll_beginnen():
    """Technische Fehler landen in einer Datei auf dem eigenen Computer."""
    try:
        PROTOKOLL.parent.mkdir(exist_ok=True)
        logging.basicConfig(filename=PROTOKOLL, level=logging.WARNING, encoding="utf-8",
                            format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    except OSError:
        logging.basicConfig(level=logging.WARNING)


def main(argumente=None):
    """Setzt das Programm zusammen. Nur hier steht, welche Ausführungen laufen."""
    katalog = Oberflaechenkatalog()
    name = lies_befehl(katalog, argumente)
    protokoll_beginnen()
    from steuerung import Steuerung
    from szene import Bildprozess
    bildprozess = Bildprozess()
    steuerung = Steuerung(bildprozess)
    try:
        oberflaeche = katalog.lade(name)(steuerung, bildprozess)
        steuerung.berechne("A")
        oberflaeche.starten()
    except Exception:
        logging.getLogger(__name__).exception("Das Programm ist abgebrochen.")
        raise
    finally:
        steuerung.aufraeumen()
        bildprozess.beenden()


if __name__ == "__main__":
    main()
