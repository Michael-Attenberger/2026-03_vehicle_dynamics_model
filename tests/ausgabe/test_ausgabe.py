"""Abnahme A11 (Aufbau der CSV-Datei), A12 und Dateinamen."""
import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from ausgabe import CsvSchreiber, Ergebnisordner

from ..hilfe import auftrag, fahre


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
        self.assertEqual(len(kopf), 14 + 7 * 4)
        self.assertTrue(all(len(z) == len(kopf) for z in werte))
        self.assertNotIn(".", "".join(werte[5]))                # Dezimalkomma
        zahl = lambda z, n: float(werte[z][kopf.index(n)].replace(",", "."))
        self.assertAlmostEqual(zahl(0, "Geschwindigkeit [km/h]"), 100, places=2)
        self.assertAlmostEqual(zahl(1, "Zeit [s]") - zahl(0, "Zeit [s]"), 0.01)
        self.assertNotEqual(pfad, self.ordner.freier_pfad(lauf.auftrag, (".csv", ".json")))      # nie überschreiben
        with self.assertRaises(FileExistsError):
            CsvSchreiber().schreiben(ziel, lauf.aufzeichnung)
        self.assertEqual(ziel.read_bytes(), roh)

    def test_dateiname(self):
        a = auftrag("Limousine", "spurwechsel")
        jetzt = datetime(2026, 12, 31, 14, 5)
        self.assertEqual(self.ordner.freier_pfad(a, (".csv",), jetzt=jetzt).name, "2026-12-31_1405_Limousine_Spurwechsel")
        a.bezeichnung = "../Mein Auto / 2"
        self.assertEqual(self.ordner.freier_pfad(a, (".csv",), jetzt=jetzt).parent, Path(self.ordner.pfad))


if __name__ == "__main__":
    unittest.main()
