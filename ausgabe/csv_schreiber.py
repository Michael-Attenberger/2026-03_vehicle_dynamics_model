# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""CSV-Datei mit allen Messwerten, lesbar für deutsches Excel und für R."""
import csv

import numpy as np

from modell.einheiten import kilowattstunden, schlupf_prozent, schwimmwinkel, tempo_kmh, umdrehungen, zahl_text


class CsvSchreiber:
    """Semikolon, Dezimalkomma und UTF-8 mit Kennung, damit deutsches Excel alles richtig liest.

    Was es bei einem Fahrzeug nicht gibt, bleibt leer, zum Beispiel der Gang beim Elektroauto."""

    def schreiben(self, pfad, aufzeichnung):
        """Legt eine neue Datei an. Eine vorhandene wird nicht überschrieben."""
        spalten = self._spalten(aufzeichnung)
        texte = [[zahl_text(x, stellen) if x == x else "" for x in werte] for _, werte, stellen in spalten]
        with open(pfad, "x", encoding="utf-8-sig", newline="") as f:
            schreiber = csv.writer(f, delimiter=";", lineterminator="\r\n")
            schreiber.writerow(name for name, _, _ in spalten)
            schreiber.writerows(zip(*texte))

    def _spalten(self, a):
        """Alle Messgrößen mit Überschrift, Werten in lesbarer Einheit und Zahl der Nachkommastellen."""
        d, grad = a.spalte, np.degrees
        liste = [
            ("Zeit [s]", d("t"), 2), ("Position x [m]", d("x"), 4), ("Position y [m]", d("y"), 4),
            ("Geschwindigkeit [km/h]", tempo_kmh(d("u"), d("v")), 3),
            ("Längsbeschleunigung [m/s²]", d("ax"), 4), ("Querbeschleunigung [m/s²]", d("ay"), 4),
            ("Gierwinkel [Grad]", grad(d("gier")), 4), ("Gierrate [Grad/s]", grad(d("gierrate")), 4),
            ("Schwimmwinkel [Grad]", schwimmwinkel(d("u"), d("v")), 4),
            ("Wankwinkel [Grad]", grad(d("wank")), 4), ("Nickwinkel [Grad]", grad(d("nick")), 4),
            ("Lenkradwinkel [Grad]", grad(d("lenkrad")), 3),
            ("Gas [%]", 100 * d("gas"), 2), ("Bremse [%]", 100 * d("bremse"), 2)]
        for name, tabelle, stellen in (
                ("Radlast {} [N]", a.je_rad("last"), 1), ("Längskraft {} [N]", a.je_rad("laengs"), 1),
                ("Seitenkraft {} [N]", a.je_rad("seite"), 1),
                ("Schlupf {} [%]", schlupf_prozent(a.je_rad("schlupf")), 3),
                ("Schräglaufwinkel {} [Grad]", grad(np.arctan(a.je_rad("schraeg"))), 4),
                ("Drehzahl {} [1/min]", umdrehungen(a.je_rad("drehzahl")), 2),
                ("Federweg {} [mm]", 1e3 * a.je_rad("federweg"), 3)):
            liste += [(name.format(rad), tabelle[:, i], stellen) for i, rad in enumerate(a.radnamen)]
        # Neues steht immer rechts, damit vorhandene Auswertungen weiter passen
        return liste + [
            ("Strecke [m]", d("weg"), 3), ("Motordrehzahl [1/min]", umdrehungen(d("motordrehzahl")), 1),
            ("Gang", d("gang"), 0), ("Leistung [kW]", d("leistung") / 1e3, 3),
            ("Ladezustand [%]", 100 * d("ladezustand"), 3), ("Verbrauchte Energie [kWh]", kilowattstunden(d("verbraucht")), 5),
            ("Zurückgewonnene Energie [kWh]", kilowattstunden(d("zurueckgewonnen")), 5)]
