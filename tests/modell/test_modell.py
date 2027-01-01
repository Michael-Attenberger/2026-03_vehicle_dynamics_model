"""Abnahme B1 bis B4, B7, B12, B13 und ihre Wiederholung mit Elektroautos (B14). Benutzt nur das Modul `modell`."""
import json
import tempfile
import time
import unittest
from math import degrees, radians, sin
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from modell import (Eingaben, Fahrbahn, Fahrzeug, Fahrzeugkatalog, Fahrzeugmodell, RungeKutta4, Simulation,
                    Startzustand, Stellwerte)
from modell.einheiten import G

KATALOG = Fahrzeugkatalog.standard()
FAHRZEUGE = {name: KATALOG.hole(name) for name in KATALOG.namen()}
NICHTS = Eingaben(0.0, 0.0, 0.0)


class Modell(unittest.TestCase):

    def im_stand(self, fz, schritte):
        sim = Simulation(fz, Fahrbahn(), Startzustand(fz).stand())
        for _ in range(schritte):
            sim.schritt(NICHTS)
        return sim

    def test_b1_stillstand(self):
        for fz in FAHRZEUGE.values():
            sim = self.im_stand(fz, 10000)
            self.assertLess(max(abs(w) for w in (sim.x, sim.y, sim.hoehe)), 1e-3)
            self.assertLess(max(abs(degrees(w)) for w in (sim.wank, sim.nick, sim.gier)), 0.01)

    def test_b2_radlast_im_stand(self):
        soll = {"Kleinwagen": (3384, 2256), "Limousine": (4148, 3700), "SUV": (5313, 4988),
                "Kleinwagen BEV": (4007, 3252), "Limousine BEV": (4612, 4953), "SUV BEV": (5703, 5824)}
        for name, fz in FAHRZEUGE.items():
            vorn, hinten = soll[name]
            for last, wert in zip(self.im_stand(fz, 500).radlasten, (vorn, vorn, hinten, hinten)):
                self.assertAlmostEqual(last / wert, 1, delta=0.01)

    def test_b3_summe_der_radlasten(self):
        for fz in FAHRZEUGE.values():
            sim = Simulation(fz, Fahrbahn(), Startzustand(fz).gleichmaessige_fahrt(20, querbeschleunigung=5))
            for _ in range(1000):
                sim.schritt(Eingaben(sim.lenkrad, sim.gas, 0.0))
            vl, vr, hl, hr = sim.radlasten
            self.assertAlmostEqual((vl + vr + hl + hr) / (fz.masse * G), 1, delta=0.01)
            self.assertGreater(vr, vl)          # Linkskurve: rechts ist außen
            self.assertGreater(hr, hl)

    def test_b4_eigenlenkgradient(self):
        for (name, fz), soll in zip(FAHRZEUGE.items(), (0.89, 0.74, 0.81, 0.68, 0.62, 0.78)):
            tempo, ay = 80 / 3.6, 1.0
            fahrt = Startzustand(fz).gleichmaessige_fahrt(tempo, querbeschleunigung=ay)
            gradient = degrees(fahrt.lenkwinkel - fz.radstand * fahrt.gierrate / tempo) / ay * G
            self.assertAlmostEqual(gradient / soll, 1, delta=0.10, msg=name)

    def test_b7_wankrichtung(self):
        for fz in FAHRZEUGE.values():
            wank = Startzustand(fz).gleichmaessige_fahrt(20, querbeschleunigung=4).wankwinkel
            self.assertGreater(wank, 0)         # linke Seite steigt = Neigung nach rechts
            von, bis = {"Limousine": (4, 5), "Limousine BEV": (3.5, 4.5)}.get(fz.name, (0, 9))
            self.assertTrue(von <= degrees(wank) / 4 * G <= bis, fz.name)

    def test_b12_vergleich_mit_scipy(self):
        """Slalom, eigener Rechenweg mit 1 ms gegen SciPy mit enger Fehlergrenze."""
        fz = FAHRZEUGE["Limousine"]
        modell, verfahren = Fahrzeugmodell(fz), RungeKutta4(1e-3)
        start = list(Startzustand(fz).gleichmaessige_fahrt(80 / 3.6).werte)

        def stellwerte(t):
            return Stellwerte(0.05 * sin(3 * t), [0.0] * 4, [0.0] * 4, [False] * 4, [1.0] * 4)

        s = list(start)
        for n in range(3000):
            s, _ = verfahren.schritt(modell, s, stellwerte(n * 1e-3))
        genau = solve_ivp(lambda t, y: modell.ableitungen(list(y), stellwerte(t)).ableitung,
                          (0, 3), start, method="LSODA", rtol=1e-8, atol=1e-9)
        self.assertTrue(genau.success)
        ende = genau.y[:, -1]
        self.assertGreater(abs(ende[1]), 0.5)   # es wurde wirklich gelenkt
        self.assertLess(np.hypot(s[0] - ende[0], s[1] - ende[1]), 0.01)

    def test_b13_rechenzeit(self):
        for name in ("Limousine", "Limousine BEV"):
            fz = FAHRZEUGE[name]
            sim = Simulation(fz, Fahrbahn(), Startzustand(fz).gleichmaessige_fahrt(20))
            zeiten, eingaben = [], Eingaben(radians(20), 0.05, 0.0)
            for _ in range(3):
                t = time.process_time()
                for _ in range(1000):
                    sim.schritt(eingaben)
                zeiten.append(time.process_time() - t)
            self.assertLess(min(zeiten), 0.25, name)

    def test_regler(self):
        fz = FAHRZEUGE["SUV"]
        gleich = fz.mit_reglern(fz.reglerwerte)
        self.assertAlmostEqual(gleich.sp_laengs, fz.sp_laengs)
        self.assertEqual(gleich.feder, fz.feder)
        self.assertEqual(Fahrzeug.REGLER["masse"].pruefe(1500), "")
        self.assertIn("800 bis 3000 kg", Fahrzeug.REGLER["masse"].pruefe(100))
        for falsch in ({"masse": 100}, {"masse": float("nan")}, {"antrieb": "Propeller"}, {"farbe": 1}):
            with self.assertRaises(ValueError):
                fz.mit_reglern(falsch)
        schwer = fz.mit_reglern({"masse": 2 * 1050 * 1.2})
        self.assertAlmostEqual(schwer.j_gier / fz.j_gier, 1.2)
        self.assertEqual(schwer.nennlast, fz.nennlast)      # der Reifen bleibt derselbe

    def test_mu_split_kreis_und_gerade(self):
        gerade = Fahrbahn("trocken", "Schnee")
        self.assertEqual((gerade.faktor(5, 1), gerade.faktor(5, -1)), (1.0, 0.25))
        kreis = Fahrbahn("trocken", "Schnee", 100)
        self.assertEqual((kreis.faktor(0, 1), kreis.faktor(0, -1)), (1.0, 0.25))


class Katalog(unittest.TestCase):
    def test_s2_eigene_fahrzeuge(self):
        with tempfile.TemporaryDirectory() as ordner:
            datei = Path(ordner) / "eigene.json"
            katalog = Fahrzeugkatalog(eigene=datei)
            self.assertEqual(katalog.eigene(), {})
            katalog.sichere("Mein SUV", "SUV", {"masse": 2400.0})
            katalog.sichere("Leicht", "Kleinwagen", {"masse": 900.0})
            self.assertEqual(Fahrzeugkatalog(eigene=datei).eigene()["Mein SUV"], ("SUV", {"masse": 2400.0}))
            kaputt = json.loads(datei.read_text("utf-8")) | {"A": {"basis": "Panzer", "regler": {}}, "B": 3,
                                                            "C": {"basis": "SUV", "regler": {"masse": 5}}}
            datei.write_text(json.dumps(kaputt), "utf-8")
            self.assertEqual(set(katalog.eigene()), {"Mein SUV", "Leicht"})
            datei.write_text("kein JSON", "utf-8")
            self.assertEqual(katalog.eigene(), {})
        with self.assertRaises(ValueError):
            katalog.hole("Panzer")


if __name__ == "__main__":
    unittest.main()
