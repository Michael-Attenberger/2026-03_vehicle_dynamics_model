"""Abnahme B5, B6, B8 bis B11 und Wiederholbarkeit."""
import random
import unittest
from math import degrees

import numpy as np

from modell.fahrzeug import G
from modell.simulation import SP
from manoever.freie_fahrt import Tasten
from manoever.manoever import Auftrag, Lauf

from .hilfe import FAHRZEUGE, NAMEN, auftrag, fahre


class Kreisfahrt(unittest.TestCase):
    def test_b5_haftgrenze(self):
        for name in NAMEN:
            lauf = fahre(name, "kreis")
            self.assertEqual(lauf.grund, "Grenze")
            self.assertTrue(0.75 <= lauf.ay_max <= 0.95, (name, lauf.ay_max))

    def test_glatte_fahrbahn(self):
        self.assertLess(fahre("Limousine", "kreis", "Schnee").ay_max, 0.26)
        self.assertLess(fahre("Kleinwagen", "kreis", "Eis").ay_max, 0.11)


class Lenksprung(unittest.TestCase):
    def test_b6_einschwingen(self):
        for name in NAMEN:
            lauf = fahre(name, "sprung")
            self.assertLessEqual(lauf.t90, 0.4)
            self.assertLessEqual(lauf.ueberschwingen, 0.2)
            rate = np.degrees(lauf.daten[-100:, SP["gierrate"]])
            self.assertLess(np.ptp(rate), 0.05 * rate.mean())       # am Ende ruhig
            self.assertAlmostEqual(lauf.daten[-50:, SP["ay"]].mean(), 4.0, delta=0.3)


class Bremsen(unittest.TestCase):
    def test_b8_mit_und_ohne_abs(self):
        for name in NAMEN:
            mit, ohne = fahre(name, "bremsen"), fahre(name, "bremsen", abs_an=False)
            ideal = (100 / 3.6) ** 2 / (2 * FAHRZEUGE[name].reibwert * G)
            self.assertTrue(ideal < mit.bremsweg <= 1.15 * ideal, (name, mit.bremsweg, ideal))
            self.assertGreater(ohne.bremsweg, mit.bremsweg)
            mitte = len(ohne.daten) // 2
            self.assertTrue((ohne.daten[mitte, SP["lage_VL"]:] == 1).all())     # alle Räder blockiert
            schnell = np.hypot(mit.daten[:, SP["u"]], mit.daten[:, SP["v"]]) > 2
            self.assertTrue((mit.daten[schnell, SP["lage_VL"]:] == 0).all())    # kein Rad blockiert

    def test_b7_nicken(self):
        for name in NAMEN:
            nick = degrees(fahre(name, "bremsen").daten[:, SP["nick"]].max())
            self.assertTrue(2 <= nick <= 4, (name, nick))

    def test_b9_kurve(self):
        for name in NAMEN:
            mit, ohne = fahre(name, "kurve"), fahre(name, "kurve", abs_an=False)
            self.assertLess(abs(mit.nach_aussen), 2.0)
            self.assertGreater(ohne.nach_aussen, 3.0)
            # ohne ABS geradeaus: Abstand von der Tangente am Bremspunkt
            i = ohne.bremspunkt + 15
            d = ohne.daten
            kurs = d[i, SP["gier"]] + np.arctan2(d[i, SP["v"]], d[i, SP["u"]])
            dx, dy = d[-1, 1] - d[i, 1], d[-1, 2] - d[i, 2]
            self.assertLess(abs(dy * np.cos(kurs) - dx * np.sin(kurs)), 1.0)

    def test_b10_mu_split(self):
        for name in NAMEN:
            for abs_an in (True, False):
                lauf = fahre(name, "bremsen", "trocken", "Schnee", abs_an=abs_an, tempo=80.0)
                self.assertGreater(lauf.drehung, 20)        # nach links, zur griffigen Seite
            self.assertLess(fahre(name, "bremsen", "Schnee", "trocken", tempo=80.0).drehung, -20)

    def test_zu_schnell_fuer_die_kurve(self):
        with self.assertRaisesRegex(ValueError, "höchstens .* km/h"):
            Lauf(auftrag("Limousine", "kurve", "Eis"))


class Spurwechsel(unittest.TestCase):
    def test_b11_pylonen(self):
        for name in NAMEN:
            langsam, schnell = fahre(name, "spurwechsel"), fahre(name, "spurwechsel", tempo=80.0)
            self.assertEqual((langsam.beruehrte_pylonen, langsam.verfehlt), (0, 0), name)
            self.assertIn("Keine Pylone berührt", langsam.ergebnis)
            self.assertGreater(schnell.beruehrte_pylonen, 0)
            self.assertIn(f"{schnell.beruehrte_pylonen} Pylone", schnell.ergebnis)

    def test_langsam_ohne_beruehrung(self):
        """Bis 60 km/h kommt jedes Fahrzeug sauber durch, sonst wäre langsamer schlechter."""
        for name in NAMEN:
            for tempo in (30.0, 40.0, 60.0):
                lauf = fahre(name, "spurwechsel", tempo=tempo)
                self.assertEqual((lauf.beruehrte_pylonen, lauf.verfehlt), (0, 0), (name, tempo))

    def test_a9_schwerpunkt(self):
        wank = lambda lauf: np.abs(lauf.daten[:, SP["wank"]]).max()
        normal = fahre("SUV", "spurwechsel")
        hoch = fahre("SUV", "spurwechsel", regler={"sp_hoehe": 0.9})
        wieder = fahre("SUV", "spurwechsel")
        self.assertGreater(wank(hoch), wank(normal))
        np.testing.assert_array_equal(normal.daten, wieder.daten)


class Wiederholen(unittest.TestCase):
    def test_a12_json(self):
        erst = fahre("SUV", "bremsen", "nass", "trocken", regler={"masse": 1900.0, "antrieb": "hinten"})
        noch = Lauf(Auftrag.aus_json(erst.auftrag.als_json())).bis_ende()
        np.testing.assert_array_equal(erst.daten, noch.daten)

    def test_fehlerhafte_dateien(self):
        gut = auftrag("SUV", "bremsen").als_json()
        for schlecht in ("", "[]", "{}", gut.replace("SUV", "Panzer"), gut.replace("2100", "99"),
                         gut.replace('"bremsen"', '"fliegen"'), gut.replace('"trocken"', '"Lava"'),
                         gut.replace("2100.0", "NaN"), gut.replace("2100.0", '"x"')):
            with self.assertRaises(ValueError, msg=schlecht[:80]):
                Auftrag.aus_json(schlecht)


class FreiesFahren(unittest.TestCase):
    def test_a10_fuenf_minuten(self):
        """Fünf Minuten zufällige Tasten, mit Vollbremsungen und Drift auf glatter Fahrbahn."""
        zufall = random.Random(3)
        lauf = Lauf(auftrag("Limousine", "frei", "trocken", "nass"))
        tasten = Tasten()
        for n in range(300 * 100):
            if n % 60 == 0:
                for name, anteil in (("gas", 0.65), ("links", 0.35), ("rechts", 0.3), ("bremse", 0.1), ("voll", 0.05)):
                    tasten.taste(name, zufall.random() < anteil)
            lauf.block(*tasten.eingaben(lauf.sim))
            self.assertFalse(lauf.fertig, lauf.grund)
        lauf.beenden()
        d = lauf.daten
        self.assertTrue(np.isfinite(d).all())
        self.assertGreater(np.hypot(d[:, SP["u"]], d[:, SP["v"]]).max(), 15)
        # keine Sprünge: Weg pro Zeile passt zum Tempo
        weg = np.hypot(np.diff(d[:, 1]), np.diff(d[:, 2]))
        tempo = np.hypot(d[:, SP["u"]], d[:, SP["v"]])
        self.assertLess(np.abs(weg - 0.01 * (tempo[1:] + tempo[:-1]) / 2).max(), 0.01)

    def test_s3_wiederholen(self):
        lauf, tasten = Lauf(auftrag("Kleinwagen", "frei")), Tasten()
        for n in range(600):
            tasten.taste("gas", n < 450)
            tasten.taste("links", 200 < n < 260)
            tasten.taste("voll", n > 500)
            lauf.block(*tasten.eingaben(lauf.sim))
        lauf.beenden()
        noch = Lauf(Auftrag.aus_json(lauf.auftrag.als_json())).bis_ende()
        np.testing.assert_array_equal(lauf.daten, noch.daten)

    def test_anfahren_und_anhalten(self):
        lauf, tasten = Lauf(auftrag("SUV", "frei")), Tasten()
        tasten.taste("gas", True)
        for _ in range(500):
            lauf.block(*tasten.eingaben(lauf.sim))
        self.assertGreater(lauf.sim.tempo, 8)
        tasten.taste("gas", False)
        tasten.taste("bremse", True)
        for _ in range(800):
            lauf.block(*tasten.eingaben(lauf.sim))
        self.assertLess(lauf.sim.tempo, 0.02)


if __name__ == "__main__":
    unittest.main()
