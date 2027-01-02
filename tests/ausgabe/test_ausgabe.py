# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme A11 (Aufbau der CSV-Datei), A12, A23, A29 und Dateinamen."""
import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from ausgabe import CsvSchreiber, Ergebnisordner
from modell.einheiten import G

from ..hilfe import RAUPE, TRAKTOREN, auftrag, fahre


class Ausgabe(unittest.TestCase):
    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.ordner = Ergebnisordner(ordner.name)

    def test_csv_und_json(self):
        lauf = fahre("Limousine", "bremsen")
        pfad = self.ordner.freier_pfad(lauf.auftrag, (".csv", ".json"))
        ziel = self.ordner.mit_endung(pfad, ".csv")
        CsvSchreiber().schreiben(ziel, lauf.aufzeichnung)
        self.assertEqual(self.ordner.schreibe_auftrag(pfad, lauf.auftrag), ziel.with_suffix(".json"))
        roh = ziel.read_bytes()
        self.assertTrue(roh.startswith(b"\xef\xbb\xbf"))        # Kennung für Excel
        with open(ziel, encoding="utf-8-sig", newline="") as f:
            kopf, *werte = csv.reader(f, delimiter=";")
        self.assertIn("Gierrate [Grad/s]", kopf)
        self.assertIn("Längsbeschleunigung [m/s²]", kopf)
        self.assertEqual(len(kopf), 14 + 7 * 4 + 7)
        self.assertEqual((kopf[13], kopf[14 + 7 * 4]), ("Bremse [%]", "Strecke [m]"))       # Neues steht ganz rechts
        self.assertTrue(all(len(z) == len(kopf) for z in werte))
        self.assertNotIn(".", "".join(werte[5]))                # Dezimalkomma
        zahl = lambda z, n: float(werte[z][kopf.index(n)].replace(",", "."))
        self.assertAlmostEqual(zahl(0, "Geschwindigkeit [km/h]"), 100, places=2)
        self.assertAlmostEqual(zahl(1, "Zeit [s]") - zahl(0, "Zeit [s]"), 0.01)
        self.assertNotEqual(pfad, self.ordner.freier_pfad(lauf.auftrag, (".csv", ".json")))      # nie überschreiben
        with self.assertRaises(FileExistsError):
            CsvSchreiber().schreiben(ziel, lauf.aufzeichnung)
        self.assertEqual(ziel.read_bytes(), roh)

    def test_a23_drei_und_vier_achsen(self):
        for name, raeder in (("Kleintransporter 3,5 t", "VL VR HL HR"), ("Lkw 6x2 26 t", "1L 1R 2L 2R 3L 3R"),
                             ("Lkw 8x8 32 t", "1L 1R 2L 2R 3L 3R 4L 4R"), (TRAKTOREN[0], "VL VR HL HR"),
                             (RAUPE, "1L 1R 2L 2R 3L 3R 4L 4R")):
            ziel = self.ordner.mit_endung(self.ordner.freier_pfad(auftrag(name, "bremsen"), (".csv",)), ".csv")
            lauf = fahre(name, "bremsen")
            CsvSchreiber().schreiben(ziel, lauf.aufzeichnung)
            with open(ziel, encoding="utf-8-sig", newline="") as f:
                kopf, *werte = csv.reader(f, delimiter=";")
            self.assertEqual([k for k in kopf if k.startswith("Radlast ")], [f"Radlast {rad} [N]" for rad in raeder.split()])
            self.assertEqual(len(kopf), 14 + 7 * len(raeder.split()) + 7)
            last = sum(float(w.replace(",", ".")) for k, w in zip(kopf, werte[50]) if k.startswith("Radlast "))
            self.assertAlmostEqual(last / (lauf.fahrzeug.masse * G), 1, delta=0.01)

    def test_was_es_nicht_gibt_bleibt_leer(self):
        nur_verbrenner, nur_elektro = {"Gang"}, {"Ladezustand [%]", "Verbrauchte Energie [kWh]", "Zurückgewonnene Energie [kWh]"}
        for name, leer in (("Limousine", nur_elektro), ("Limousine BEV", nur_verbrenner),
                           (TRAKTOREN[0], nur_elektro | nur_verbrenner)):
            ziel = self.ordner.mit_endung(self.ordner.freier_pfad(auftrag(name, "bremsen"), (".csv",)), ".csv")
            CsvSchreiber().schreiben(ziel, fahre(name, "bremsen").aufzeichnung)
            with open(ziel, encoding="utf-8-sig", newline="") as f:
                kopf, *werte = csv.reader(f, delimiter=";")
            self.assertEqual({k for k, *spalte in zip(kopf, *werte) if "" in spalte}, leer, name)
            self.assertTrue(all(set(spalte) == {""} for k, *spalte in zip(kopf, *werte) if k in leer), name)

    def test_dateiname(self):
        a = auftrag("Limousine", "spurwechsel")
        jetzt = datetime(2026, 12, 31, 14, 5)
        self.assertEqual(self.ordner.freier_pfad(a, (".csv",), jetzt=jetzt).name, "2026-12-31_1405_Limousine_Spurwechsel")
        a.bezeichnung = "../Mein Auto / 2"
        self.assertEqual(self.ordner.freier_pfad(a, (".csv",), jetzt=jetzt).parent, Path(self.ordner.pfad))


if __name__ == "__main__":
    unittest.main()
