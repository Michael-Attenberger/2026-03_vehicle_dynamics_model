# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme A25, B1 bis B4, B7, B12, B13, B20, B21, B28 und ihre Wiederholung mit anderen Fahrzeugen (B14, B22, B29, B30, B36).

Benutzt nur das Modul `modell`."""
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


def tempo(fz, kmh):
    """In m/s, aber immer etwas unter dem Höchsttempo."""
    return min(kmh / 3.6, fz.hoechsttempo - 2 / 3.6)


class Modell:
    """Mehrfach: für Pkw, Nutzfahrzeuge und Traktoren. So laufen die Prüfungen gleichzeitig."""
    TABELLE = {}                # Name -> Radlast je Achse in N, Eigenlenkgradient in Grad pro g
    WANKEN = {}                 # Name -> Grenzen der Neigung in Grad pro g
    QUER = 4.0                  # Querbeschleunigung in m/s²
    TEMPO = 80                  # für den Eigenlenkgradienten in km/h

    @property
    def fahrzeuge(self):
        return [FAHRZEUGE[name] for name in self.TABELLE]

    def im_stand(self, fz, schritte):
        sim = Simulation(fz, Fahrbahn(), Startzustand(fz).stand())
        for _ in range(schritte):
            sim.schritt(NICHTS)
        return sim

    def test_b1_stillstand(self):
        for fz in self.fahrzeuge:
            sim = self.im_stand(fz, 10000)
            self.assertLess(max(abs(w) for w in (sim.x, sim.y, sim.hoehe)), 1e-3)
            self.assertLess(max(abs(degrees(w)) for w in (sim.wank, sim.nick, sim.gier)), 0.01)

    def test_b2_b21_radlast_im_stand(self):
        for fz in self.fahrzeuge:
            soll, lasten = self.TABELLE[fz.name][0], self.im_stand(fz, 500).radlasten
            self.assertEqual(len(lasten), 2 * len(soll), fz.name)
            for nummer, last in enumerate(lasten):
                self.assertAlmostEqual(last / soll[nummer // 2], 1, delta=0.01, msg=fz.name)

    def test_b3_b20_radlasten_in_der_kurve(self):
        """Die Summe ist das Gewicht. Links und rechts unterscheiden sich so, wie es die Handrechnung verlangt."""
        for fz in self.fahrzeuge:
            start = Startzustand(fz).gleichmaessige_fahrt(tempo(fz, 50), querbeschleunigung=self.QUER)
            sim = Simulation(fz, Fahrbahn(), start)
            for _ in range(1500):
                sim.schritt(Eingaben(sim.lenkrad, sim.gas, 0.0))
            links, rechts = np.array(sim.radlasten[::2]), np.array(sim.radlasten[1::2])
            self.assertAlmostEqual((links + rechts).sum() / (fz.masse * G), 1, delta=0.01)
            self.assertTrue((rechts > links).all(), fz.name)        # Linkskurve: rechts ist außen
            quer = sim.aufzeichnung.spalte("ay")[-1]
            self.assertAlmostEqual(quer, self.QUER, delta=0.1)
            ist = sum((rechts - links) * [achse.spurweite / 2 for achse in fz.achsen])
            soll = fz.masse * quer * fz.sp_hoehe + self.neigung(fz) * sim.wank
            self.assertAlmostEqual(ist / soll, 1, delta=0.01, msg=fz.name)

    @staticmethod
    def neigung(fz):
        """Moment in Nm je rad: Der Aufbau neigt sich um die Wankzentren, sein Gewicht rückt nach außen."""
        aufbau = fz.masse - 2 * sum(achse.masse_rad for achse in fz.achsen)
        wankzentrum = np.average([achse.wankzentrum for achse in fz.achsen], weights=fz.radlasten_stand)
        return aufbau * G * (fz.sp_hoehe - wankzentrum)

    def test_b4_eigenlenkgradient(self):
        for fz in self.fahrzeuge:
            v, ay, soll = tempo(fz, self.TEMPO), 1.0, self.TABELLE[fz.name][1]
            fahrt = Startzustand(fz).gleichmaessige_fahrt(v, querbeschleunigung=ay)
            gradient = degrees(fahrt.lenkwinkel - fz.wirksamer_radstand * fahrt.gierrate / v) / ay * G
            self.assertAlmostEqual(gradient / soll, 1, delta=0.10, msg=fz.name)

    def test_b7_wankrichtung(self):
        for fz in self.fahrzeuge:
            wank = Startzustand(fz).gleichmaessige_fahrt(tempo(fz, 72), querbeschleunigung=self.QUER).wankwinkel
            von, bis = self.WANKEN.get(fz.name, (1, 10))        # positiv: linke Seite steigt = Neigung nach rechts
            self.assertTrue(von <= degrees(wank) / self.QUER * G <= bis, fz.name)


class ModellPkw(Modell, unittest.TestCase):
    TABELLE = {
        "Kleinwagen": ((3384, 2256), 0.89), "Limousine": ((4148, 3700), 0.74), "SUV": ((5313, 4988), 0.81),
        "Kleinwagen BEV": ((4007, 3252), 0.68), "Limousine BEV": ((4612, 4953), 0.62), "SUV BEV": ((5703, 5824), 0.78)}
    WANKEN = {"Limousine": (4, 5), "Limousine BEV": (3.5, 4.5)}


class ModellNutzfahrzeuge(Modell, unittest.TestCase):
    TABELLE = {
        "Kleintransporter 3,5 t": ((7400, 9800), 0.36), "Leicht-Lkw 7,5 t": ((13200, 23500), 1.11),
        "Lkw 13 t": ((23000, 40700), 1.16), "Lkw 4x2 18 t": ((32900, 55400), 1.10),
        "Lkw 4x4 18 t": ((34300, 53900), 1.13), "Lkw 6x2 26 t": ((34300, 56400, 36800), 1.10),
        "Lkw 6x4 26 t": ((35300, 46100, 46100), 1.12), "Lkw 8x4 32 t": ((31900, 31900, 46600, 46600), 1.17),
        "Lkw 8x6 32 t": ((31900, 31900, 46600, 46600), 1.15), "Lkw 8x8 32 t": ((31900, 31900, 46600, 46600), 1.13)}
    QUER = 2.0


class ModellTraktoren(Modell, unittest.TestCase):
    """B29 und B30. Beim Raupentraktor stehen hier die vier Auflagestellen einer Seite."""
    TABELLE = {
        "Fendt 200 Vario (211)": ((8400, 12600), 1.13), "Fendt 300 Vario (314)": ((9830, 14740), 1.05),
        "Fendt 500 Vario (516)": ((13100, 20500), 1.10), "Fendt 600 Vario (620)": ((14800, 23150), 1.14),
        "Fendt 700 Vario (728)": ((18000, 28200), 1.06), "Fendt 800 Vario (832)": ((19400, 29100), 1.04),
        "Fendt 900 Vario (942)": ((23100, 34700), 1.09), "Fendt 1000 Vario (1052)": ((27500, 41200), 1.10),
        "Fendt 1100 Vario MT (1167)": ((21400, 27200, 24400, 19200), 0.41)}
    QUER, TEMPO = 2.0, 50

    def test_alle_fahrzeuge_sind_geprueft(self):
        self.assertEqual([*ModellPkw.TABELLE, *ModellNutzfahrzeuge.TABELLE, *self.TABELLE], KATALOG.namen())

    def test_raupe_lenkt_schwerer(self):
        """Die Bänder schieben in der Kurve quer. Die Raupe lenkt deshalb wie ein Fahrzeug mit längerem Radstand."""
        raupe = FAHRZEUGE["Fendt 1100 Vario MT (1167)"]
        self.assertAlmostEqual(raupe.radstand, 3.0)
        self.assertAlmostEqual(raupe.wirksamer_radstand, 4.95, delta=0.05)


class Genauigkeit:
    """B12: Slalom, eigener Rechenweg mit 1 ms gegen SciPy mit enger Fehlergrenze."""
    namen = ()

    def test_b12_vergleich_mit_scipy(self):
        for name in self.namen:
            with self.subTest(name):
                self.vergleiche(FAHRZEUGE[name], 0.03 if "Lkw" in name else 0.05)

    def vergleiche(self, fz, lenkwinkel):
        modell, verfahren, raeder = Fahrzeugmodell(fz), RungeKutta4(1e-3), len(fz.radorte)
        start = list(Startzustand(fz).gleichmaessige_fahrt(tempo(fz, 80)).werte)

        def stellwerte(t):
            null = [0.0] * raeder
            return Stellwerte(lenkwinkel * sin(3 * t), null, null, [False] * raeder, [1.0] * raeder)

        s = list(start)
        for n in range(3000):
            s, _ = verfahren.schritt(modell, s, stellwerte(n * 1e-3))
        genau = solve_ivp(lambda t, y: modell.ableitungen(list(y), stellwerte(t)).ableitung,
                          (0, 3), start, method="LSODA", rtol=1e-8, atol=1e-9)
        self.assertTrue(genau.success)
        ende = genau.y[:, -1]
        self.assertGreater(abs(ende[1]), 0.5)   # es wurde wirklich gelenkt
        self.assertLess(np.hypot(s[0] - ende[0], s[1] - ende[1]), 0.01)


class GenauigkeitAutos(Genauigkeit, unittest.TestCase):
    namen = ("Limousine", *ModellNutzfahrzeuge.TABELLE)


class GenauigkeitTraktoren(Genauigkeit, unittest.TestCase):
    namen = tuple(ModellTraktoren.TABELLE)


class Rechenzeit(unittest.TestCase):
    def test_b13_b28_b36_rechenzeit(self):
        for name in ("Limousine", "Limousine BEV", "Lkw 4x4 18 t", "Lkw 6x4 26 t", "Lkw 8x8 32 t", "Fendt 500 Vario (516)",
                     "Fendt 1100 Vario MT (1167)"):
            fz = FAHRZEUGE[name]
            sim = Simulation(fz, Fahrbahn(), Startzustand(fz).gleichmaessige_fahrt(tempo(fz, 72)))
            zeiten, eingaben = [], Eingaben(radians(20), 0.05, 0.0)
            for _ in range(6):                   # der beste Wert zählt, das System arbeitet nebenher
                t = time.process_time()
                for _ in range(1000):
                    sim.schritt(eingaben)
                zeiten.append(time.process_time() - t)
            self.assertLess(min(zeiten), 0.25, name)


class Regler(unittest.TestCase):
    def test_regler(self):
        fz = FAHRZEUGE["SUV"]
        gleich = fz.mit_reglern(fz.reglerwerte)
        self.assertAlmostEqual(gleich.sp_laengs, fz.sp_laengs)
        self.assertEqual(gleich.achsen, fz.achsen)
        self.assertEqual(Fahrzeug.REGLER["masse"].pruefe(1500), "")
        self.assertIn("800 bis 3000 kg", Fahrzeug.REGLER["masse"].pruefe(100))
        for falsch in ({"masse": 100}, {"masse": float("nan")}, {"antrieb": "Propeller"}, {"farbe": 1}):
            with self.assertRaises(ValueError):
                fz.mit_reglern(falsch)
        schwer = fz.mit_reglern({"masse": 2 * 1050 * 1.2})
        self.assertAlmostEqual(schwer.j_gier / fz.j_gier, 1.2)
        self.assertEqual([a.nennlast for a in schwer.achsen], [a.nennlast for a in fz.achsen])     # dieselben Reifen

    def test_regler_der_nutzfahrzeuge(self):
        """Jede Fahrzeugart hat eigene Grenzen. Beim Lkw gehören die angetriebenen Achsen fest dazu."""
        for name, leer, voll in (("Kleintransporter 3,5 t", 2200, 3500), ("Lkw 4x2 18 t", 8500, 18000),
                                 ("Lkw 8x8 32 t", 16000, 32000)):
            fz = FAHRZEUGE[name]
            self.assertEqual(fz.mit_reglern(fz.reglerwerte).achsen, fz.achsen)
            self.assertEqual((fz.stellgroessen["masse"].kleinster, fz.stellgroessen["masse"].groesster), (leer, voll))
            self.assertEqual("antrieb" in fz.reglerwerte, "Lkw" not in name)
            leicht = fz.mit_reglern({"masse": leer, "feder_h": 150.0})
            self.assertAlmostEqual(2 * sum(leicht.radlasten_stand), leer * G)
            self.assertEqual([a.feder / b.feder for a, b in zip(leicht.achsen, fz.achsen)],
                             [1.0 if achse.vorn else 1.5 for achse in fz.achsen])
            for falsch in ({"masse": voll + 1}, {"masse": leer - 1}, {"sp_hoehe": 0.5}, {"rekuperation": 1.0}):
                with self.assertRaises(ValueError, msg=(name, falsch)):
                    fz.mit_reglern(falsch)
        with self.assertRaises(ValueError):
            FAHRZEUGE["Lkw 4x2 18 t"].mit_reglern({"antrieb": "allrad"})

    def test_regler_der_traktoren(self):
        """Hinten federn nur die Reifen, beim Raupentraktor gibt es gar keinen Stabilisator. Diese Regler entfallen."""
        for name in ModellTraktoren.TABELLE:
            fz = FAHRZEUGE[name]
            gleich = fz.mit_reglern(fz.reglerwerte)
            self.assertEqual((gleich.achsen, gleich.masse, gleich.sp_hoehe), (fz.achsen, fz.masse, fz.sp_hoehe))
            entfallen = {"feder_h", "daempf_h", "stabi_h", "rekuperation"} | ({"stabi_v"} if fz.art.raupe else set())
            self.assertEqual(set(Fahrzeug.REGLER) - set(fz.reglerwerte), entfallen, name)
            for schluessel, wert in (*((e, 100.0) for e in entfallen), ("antrieb", "allrad")):
                with self.assertRaises(ValueError, msg=(name, schluessel)):
                    fz.mit_reglern({schluessel: wert})
            leer, voll = fz.stellgroessen["masse"].kleinster, fz.stellgroessen["masse"].groesster
            self.assertTrue(leer <= fz.masse < voll, name)
            self.assertAlmostEqual(2 * sum(fz.mit_reglern({"masse": voll}).radlasten_stand) / voll / G, 1)

    def test_bremse_verteilt_nach_der_achslast(self):
        for fz in FAHRZEUGE.values():
            self.assertAlmostEqual(sum(fz.bremsanteile), 1)
            self.assertEqual(len(fz.bremsanteile), len(fz.achsen))
        self.assertEqual(FAHRZEUGE["SUV"].bremsanteile[0], 0.7)
        beladen = FAHRZEUGE["Lkw 4x2 18 t"]
        self.assertGreater(beladen.mit_reglern({"sp_laengs": 50.0}).bremsanteile[0], beladen.bremsanteile[0])

    def test_mu_split_kreis_und_gerade(self):
        gerade = Fahrbahn("trocken", "Schnee")
        self.assertEqual((gerade.faktor(5, 1), gerade.faktor(5, -1)), (1.0, 0.25))
        kreis = Fahrbahn("trocken", "Schnee", 100)
        self.assertEqual((kreis.faktor(0, 1), kreis.faktor(0, -1)), (1.0, 0.25))


class Momentanpole(unittest.TestCase):
    """A25: die Linie durch die Momentanpole aller Achsen."""
    DATEN = Path(__file__).resolve().parents[2] / "daten" / "fahrzeuge.json"

    def test_a25_linie(self):
        daten = json.loads(self.DATEN.read_text(encoding="utf-8"))
        eintraege = {d["name"]: d for d in (daten["fahrzeuge"] if isinstance(daten, dict) else daten)}
        self.assertEqual(set(eintraege), set(FAHRZEUGE))
        for name, fz in FAHRZEUGE.items():
            d = eintraege[name]
            hoehen = [a["wankzentrum_m"] for a in d["achsen"]] if "achsen" in d else d["wankzentrum_m"]
            achse, front, heck = fz.momentanpolachse, fz.mitte - fz.laenge / 2, fz.mitte + fz.laenge / 2
            (vorn, _), *pole, (hinten, _) = linie = achse.linie(front, heck)
            self.assertEqual([h for _, h in pole], hoehen, name)
            self.assertEqual([ort for ort, _ in pole], [a.ort for a in fz.achsen], name)
            self.assertAlmostEqual(front - vorn, 1)
            self.assertAlmostEqual(hinten - heck, 1)
            steigung = [(h1 - h0) / (x1 - x0) for (x0, h0), (x1, h1) in zip(linie, linie[1:])]
            self.assertAlmostEqual(steigung[0], steigung[1])        # vor der ersten Achse gerade weiter
            self.assertAlmostEqual(steigung[-1], steigung[-2])      # hinter der letzten auch
            for ort, hoehe in linie:
                self.assertAlmostEqual(achse.hoehe(ort), hoehe, msg=name)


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
