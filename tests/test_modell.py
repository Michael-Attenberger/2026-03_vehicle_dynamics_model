"""Abnahme B1 bis B4, B7, B12, B13: Rechenkern."""
import time
import unittest
from math import degrees, radians, sin

import numpy as np
from scipy.integrate import solve_ivp

from modell.bewegung import GIERRATE, NICK, U, V, WANK, X, Y, Z, Parameter, ableitungen, rk4
from modell.fahrbahn import Fahrbahn
from modell.fahrzeug import G, anwenden, ausgangswerte, pruefe
from modell.simulation import SP, Simulation
from modell.startzustand import gleichmaessige_fahrt, stand

from .hilfe import FAHRZEUGE


class Modell(unittest.TestCase):

    def test_b1_stillstand(self):
        for fz in FAHRZEUGE.values():
            sim = Simulation(fz, Fahrbahn(), stand())
            for _ in range(10000):
                sim.schritt(0, 0, 0)
            self.assertLess(max(abs(sim.s[i]) for i in (X, Y, Z)), 1e-3)
            self.assertLess(max(abs(degrees(sim.s[i])) for i in (WANK, NICK, 5)), 0.01)

    def test_b2_radlast_im_stand(self):
        soll = {"Kleinwagen": (3384, 2256), "Limousine": (4148, 3700), "SUV": (5313, 4988)}
        for name, fz in FAHRZEUGE.items():
            sim = Simulation(fz, Fahrbahn(), stand())
            for _ in range(500):
                sim.schritt(0, 0, 0)
            last = [k[2] for k in sim.kraefte]
            for i, wert in enumerate((soll[name][0],) * 2 + (soll[name][1],) * 2):
                self.assertAlmostEqual(last[i] / wert, 1, delta=0.01)

    def test_b3_summe_der_radlasten(self):
        for fz in FAHRZEUGE.values():
            s, lenk, moment = gleichmaessige_fahrt(fz, 20, querbeschleunigung=5)
            sim = Simulation(fz, Fahrbahn(), s, lenkwinkel=lenk, moment=moment)
            for _ in range(1000):
                sim.schritt(sim.lenkrad, sim.gas, 0)
            vl, vr, hl, hr = (k[2] for k in sim.kraefte)
            self.assertAlmostEqual((vl + vr + hl + hr) / (fz.masse * G), 1, delta=0.01)
            self.assertGreater(vr, vl)          # Linkskurve: rechts ist außen
            self.assertGreater(hr, hl)

    def test_b4_eigenlenkgradient(self):
        for (name, fz), soll in zip(FAHRZEUGE.items(), (0.89, 0.74, 0.81)):
            tempo, ay = 80 / 3.6, 1.0
            s, lenk, _ = gleichmaessige_fahrt(fz, tempo, querbeschleunigung=ay)
            gradient = degrees(lenk - fz.radstand * s[GIERRATE] / tempo) / ay * G
            self.assertAlmostEqual(gradient / soll, 1, delta=0.10, msg=name)

    def test_b7_wankrichtung(self):
        for fz in FAHRZEUGE.values():
            s, _, _ = gleichmaessige_fahrt(fz, 20, querbeschleunigung=4)
            self.assertGreater(s[WANK], 0)      # linke Seite steigt = Neigung nach rechts
            if fz.name == "Limousine":
                self.assertTrue(4 <= degrees(s[WANK]) / 4 * G <= 5)

    def test_b12_vergleich_mit_scipy(self):
        """Slalom, eigener Rechenweg mit 1 ms gegen SciPy mit enger Fehlergrenze."""
        fz = FAHRZEUGE["Limousine"]
        p, null, frei, eins = Parameter(fz), [0.0] * 4, [False] * 4, [1.0] * 4
        start, _, _ = gleichmaessige_fahrt(fz, 80 / 3.6)
        lenken = lambda t: 0.05 * sin(3 * t)
        s = list(start)
        for n in range(3000):
            s = rk4(p, s, 1e-3, lenken(n * 1e-3), null, null, frei, eins)[0]
        genau = solve_ivp(lambda t, y: ableitungen(p, list(y), lenken(t), null, null, frei, eins)[0],
                          (0, 3), start, method="LSODA", rtol=1e-8, atol=1e-9)
        self.assertTrue(genau.success)
        ende = genau.y[:, -1]
        self.assertGreater(abs(ende[Y]), 0.5)   # es wurde wirklich gelenkt
        self.assertLess(np.hypot(s[X] - ende[X], s[Y] - ende[Y]), 0.01)

    def test_b13_rechenzeit(self):
        fz = FAHRZEUGE["Limousine"]
        sim = Simulation(fz, Fahrbahn(), gleichmaessige_fahrt(fz, 20)[0])
        zeiten = []
        for _ in range(3):
            t = time.process_time()
            for _ in range(1000):
                sim.schritt(radians(20), 0.1, 0)
            zeiten.append(time.process_time() - t)
        self.assertLess(min(zeiten), 0.25)

    def test_regler(self):
        fz = FAHRZEUGE["SUV"]
        gleich = anwenden(fz, ausgangswerte(fz))
        self.assertAlmostEqual(gleich.sp_laengs, fz.sp_laengs)
        self.assertEqual(gleich.feder, fz.feder)
        self.assertEqual(pruefe("masse", 1500), "")
        self.assertIn("800 bis 3000 kg", pruefe("masse", 100))
        with self.assertRaises(ValueError):
            anwenden(fz, {"masse": 100})
        schwer = anwenden(fz, {"masse": 2 * 1050 * 1.2})
        self.assertAlmostEqual(schwer.j_gier / fz.j_gier, 1.2)
        self.assertEqual(schwer.nennlast, fz.nennlast)      # der Reifen bleibt derselbe

    def test_mu_split_kreis_und_gerade(self):
        gerade = Fahrbahn("trocken", "Schnee")
        self.assertEqual((gerade.faktor(5, 1), gerade.faktor(5, -1)), (1.0, 0.25))
        kreis = Fahrbahn("trocken", "Schnee", 100)
        self.assertEqual((kreis.faktor(0, 1), kreis.faktor(0, -1)), (1.0, 0.25))


if __name__ == "__main__":
    unittest.main()
