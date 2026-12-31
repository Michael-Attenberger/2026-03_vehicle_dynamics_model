"""Abnahme A11 (Aufbau der CSV-Datei), A12 und Dateinamen."""
import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from ausgabe.dateien import freier_pfad, speichere_messwerte

from .hilfe import auftrag, fahre


class Ausgabe(unittest.TestCase):
    def test_csv_und_json(self):
        lauf = fahre("Limousine", "bremsen")
        with tempfile.TemporaryDirectory() as ordner:
            pfad = speichere_messwerte(lauf, ordner)
            self.assertTrue(pfad.with_suffix(".json").exists())
            roh = pfad.read_bytes()
            self.assertTrue(roh.startswith(b"\xef\xbb\xbf"))        # Kennung für Excel
            with open(pfad, encoding="utf-8-sig", newline="") as f:
                zeilen = list(csv.reader(f, delimiter=";"))
            kopf, werte = zeilen[0], zeilen[1:]
            self.assertIn("Gierrate [Grad/s]", kopf)
            self.assertIn("Längsbeschleunigung [m/s²]", kopf)
            self.assertEqual(len(kopf), 14 + 7 * 4)
            self.assertTrue(all(len(z) == len(kopf) for z in werte))
            self.assertNotIn(".", "".join(werte[5]))                # Dezimalkomma
            zahl = lambda z, n: float(werte[z][kopf.index(n)].replace(",", "."))
            self.assertAlmostEqual(zahl(0, "Geschwindigkeit [km/h]"), 100, places=2)
            self.assertAlmostEqual(zahl(1, "Zeit [s]") - zahl(0, "Zeit [s]"), 0.01)
            zweite = speichere_messwerte(lauf, ordner)              # nie überschreiben
            self.assertNotEqual(pfad, zweite)
            self.assertEqual(pfad.read_bytes(), roh)

    def test_dateiname(self):
        a = auftrag("Limousine", "spurwechsel")
        with tempfile.TemporaryDirectory() as ordner:
            jetzt = datetime(2026, 12, 31, 14, 5)
            self.assertEqual(freier_pfad(a, (".csv",), ordner, jetzt=jetzt).name, "2026-12-31_1405_Limousine_Spurwechsel")
            a.bezeichnung = "../Mein Auto / 2"
            self.assertEqual(freier_pfad(a, (".csv",), ordner, jetzt=jetzt).parent, Path(ordner))


if __name__ == "__main__":
    unittest.main()
