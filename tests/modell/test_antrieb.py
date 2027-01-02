# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme B15 bis B19, B22, B26, B27 und B34: Elektroantrieb, Energie und Motordrehzahl. Benutzt nur das Modul `modell`."""
import unittest
from math import isnan, nan

import numpy as np

from modell import (Aufzeichnung, Eingaben, Elektrodaten, Fahrbahn, Fahrzeug, Fahrzeugkatalog, Simulation,
                    Startzustand, Variodaten, Verbrennerdaten)
from modell.einheiten import G, KMH

KATALOG = Fahrzeugkatalog.standard()
FAHRZEUGE = {name: KATALOG.hole(name) for name in KATALOG.namen()}
VERBRENNER = [fz for fz in FAHRZEUGE.values() if isinstance(fz.antriebsdaten, Verbrennerdaten)]
PKW, NUTZFAHRZEUGE = ([fz for fz in VERBRENNER if (fz.art.name == "Pkw") == pkw] for pkw in (True, False))
TRAKTOREN = [fz for fz in FAHRZEUGE.values() if isinstance(fz.antriebsdaten, Variodaten)]
ELEKTRO = [fz for fz in FAHRZEUGE.values() if isinstance(fz.antriebsdaten, Elektrodaten)]
WIRKUNGSGRAD, NEBENVERBRAUCH = 0.9, 500.0        # aus der SPEC, hier mit Absicht noch einmal


class Testfahrt:
    """Eine Fahrt mit festen Pedalen. Sie zählt mit, wie viel Energie Luft, Rollen und Schlupf kosten."""

    def __init__(self, fz, tempo=0.0, belag="trocken", ay=None):
        bahn = Fahrbahn(belag, belag)
        start = Startzustand(fz, bahn.kleinster)
        self.fz = fz
        self.sim = Simulation(fz, bahn, start.gleichmaessige_fahrt(tempo, querbeschleunigung=ay) if tempo else start.stand())
        self.verluste = 0.0                      # in J

    def fahre(self, sekunden, gas=0.0, bremse=0.0, bis_tempo=None):
        sim, fz, ende = self.sim, self.fz, self.sim.t + sekunden
        while sim.t < ende - 1e-9 and (bis_tempo is None or sim.tempo < bis_tempo):
            sim.schritt(Eingaben(sim.lenkrad, sim.gas if gas is None else gas, bremse))
            u = sim.laengstempo
            self.verluste += (fz.luft * u ** 3 + fz.art.rollwiderstand * fz.masse * G * u) * sim.SCHRITT
        return self

    def spalte(self, name):
        return self.sim.aufzeichnung.spalte(name)


class Elektroauto(unittest.TestCase):
    def test_b15_beschleunigung(self):
        for fz, soll in zip(ELEKTRO, (8.4, 6.0, 5.4)):
            zeit = Testfahrt(fz).fahre(20, gas=1.0, bis_tempo=100 * KMH).sim.t
            self.assertAlmostEqual(zeit / soll, 1, delta=0.05, msg=fz.name)

    def test_hoechsttempo(self):
        fz = ELEKTRO[0]
        fahrt = Testfahrt(fz, 150 * KMH).fahre(25, gas=1.0)
        self.assertAlmostEqual(fahrt.sim.tempo, 160 * KMH, delta=1)
        self.assertLess(Testfahrt(fz, 180 * KMH).fahre(1, gas=1.0).sim.tempo, 180 * KMH)      # schneller gestartet

    def test_b16_gas_wegnehmen(self):
        for fz in ELEKTRO:
            for a in (0.8, 2.5):
                fahrt = Testfahrt(fz.mit_reglern({"rekuperation": a}), 80 * KMH).fahre(2)
                widerstand = fahrt.verluste / fz.masse / fahrt.spalte("weg")[-1]
                verzoegerung = (80 * KMH - fahrt.sim.tempo) / 2
                self.assertAlmostEqual(verzoegerung / (a + widerstand), 1, delta=0.1, msg=(fz.name, a))
                self.assertLess(fahrt.spalte("leistung")[-1], 0)
            eis = Testfahrt(fz.mit_reglern({"rekuperation": 2.5}), 80 * KMH, "Eis").fahre(3)
            self.assertGreater(eis.sim.aufzeichnung.je_rad("schlupf").min(), -0.05)
            self.assertFalse(eis.sim.aufzeichnung.je_rad("lage").any())

    def test_ohne_rekuperation_rollt_es(self):
        for fz in ELEKTRO:
            fahrt = Testfahrt(fz.mit_reglern({"rekuperation": 0.0}), 80 * KMH).fahre(2)
            self.assertAlmostEqual((80 * KMH - fahrt.sim.tempo) / 2, fahrt.verluste / fz.masse / fahrt.spalte("weg")[-1],
                                   delta=0.02)
            self.assertEqual((fahrt.spalte("zurueckgewonnen")[-1], fahrt.spalte("leistung")[-1]), (0, 0))

    def test_b17_energie(self):
        for fz, soll in zip(ELEKTRO, (14.7, 16.3, 17.6)):
            fahrt = Testfahrt(fz).fahre(40, gas=0.5, bis_tempo=100 * KMH)
            a, radius = fahrt.sim.aufzeichnung, fz.radradius
            am_rad = (a.spalte("verbraucht")[-1] - NEBENVERBRAUCH * fahrt.sim.t) * WIRKUNGSGRAD
            bewegung = (fz.masse * fahrt.sim.tempo ** 2 + fz.achsen[0].j_rad * (a.je_rad("drehzahl")[-1] ** 2).sum()) / 2
            schlupf = (a.je_rad("laengs") * (a.je_rad("drehzahl") * radius - a.spalte("u")[:, None])).sum() * 0.01
            self.assertAlmostEqual((bewegung + fahrt.verluste + schlupf) / am_rad, 1, delta=0.01, msg=fz.name)
            # Gleichmäßig mit 100 km/h
            fahrt = Testfahrt(fz, 100 * KMH).fahre(10, gas=None)
            self.assertAlmostEqual(fahrt.sim.tempo, 100 * KMH, delta=0.1)
            je_100_km = fahrt.spalte("verbraucht")[-1] / 3.6e6 / fahrt.spalte("weg")[-1] * 1e5
            self.assertAlmostEqual(je_100_km / soll, 1, delta=0.03, msg=fz.name)

    def test_b17_ladezustand(self):
        for fz in ELEKTRO:
            fahrt = Testfahrt(fz).fahre(4, gas=1.0).fahre(2).fahre(3, bremse=0.2)
            netto = (fahrt.spalte("verbraucht") - fahrt.spalte("zurueckgewonnen")) / fz.antriebsdaten.kapazitaet
            np.testing.assert_allclose(fahrt.spalte("ladezustand"), 0.8 - netto, atol=1e-12)
            self.assertGreater(fahrt.spalte("zurueckgewonnen")[-1], 0.1 * fahrt.spalte("verbraucht")[-1])
            self.assertTrue((np.diff(fahrt.spalte("verbraucht")) > 0).all())

    def test_bremsen_mit_motor_aendert_den_weg_nicht(self):
        """Der Motor übernimmt nur einen Teil der Bremskraft. Ohne ihn ist der Bremsweg derselbe."""
        for fz in ELEKTRO:
            mit, ohne = (Testfahrt(fz.mit_reglern({"rekuperation": a}), 80 * KMH).fahre(15, bremse=1.0) for a in (0.1, 0.0))
            self.assertAlmostEqual(mit.spalte("weg")[-1], ohne.spalte("weg")[-1], delta=0.3)
            self.assertLess(mit.spalte("leistung").min(), -5e3)          # am Anfang lädt er
            self.assertGreaterEqual(mit.spalte("leistung").min(), -fz.antriebsdaten.ladeleistung * 1.001)

    def test_b18_lastwechsel_auf_schnee(self):
        for fz in ELEKTRO:
            fahrt = Testfahrt(fz.mit_reglern({"rekuperation": 2.5}), 60 * KMH, "Schnee", 1.5).fahre(2.5)
            winkel = np.abs(np.degrees(np.arctan2(fahrt.spalte("v"), np.maximum(1, fahrt.spalte("u"))))).max()
            if fz.antrieb == "hinten":
                self.assertGreater(winkel, 5, fz.name)
            else:
                self.assertLess(winkel, 2, fz.name)


class Drehzahl:
    """B19 und B22: Die Drehzahl folgt den Rädern, die Automatik schaltet ruhig. Doppelt wie `Modell`."""
    fahrzeuge, tempo, quer, vollgas = (), 100, 3.0, 16

    def pruefe(self, fz, aufzeichnung):
        g, a = fz.antriebsdaten, aufzeichnung
        angetrieben = [rad for rad in range(len(fz.radorte)) if fz.achsen[rad // 2].antriebsanteil > 0]
        schleifen = fz.antriebsdaten.schaltwerte[3]
        t, gang, drehzahl = a.spalte("t"), a.spalte("gang").astype(int), a.spalte("motordrehzahl")
        self.assertTrue(((drehzahl >= g.leerlauf - 1e-9) & (drehzahl <= g.hoechstdrehzahl + 1e-9)).all(), fz.name)
        soll = a.je_rad("drehzahl")[:, angetrieben].mean(axis=1) * np.array(g.gaenge)[gang - 1] * g.achse
        wechsel = t[1:][np.diff(gang) != 0]
        self.assertTrue((np.diff(wechsel) > 0.28).all(), (fz.name, wechsel))
        frei = np.ones(len(t), bool)             # Zeilen ohne Schaltvorgang, schleifende Kupplung und durchdrehende Räder
        for zeit in wechsel:
            frei &= (t < zeit - 0.011) | (t > zeit + 0.22)
        frei &= (drehzahl > 1.02 * g.leerlauf) & (soll > g.leerlauf + (gang == 1) * schleifen * a.spalte("gas"))
        frei &= (np.abs(a.je_rad("schlupf")).max(axis=1) < 0.1) & ((gang > 1) | (a.spalte("u") > 5 * KMH))
        # Mit Vollgas ist der Lkw für die ersten Gänge zu schnell. Dann zeigt die Drehzahl kurz ihren größten Wert.
        zu_schnell = frei & (soll > g.hoechstdrehzahl)
        self.assertLessEqual(zu_schnell.sum(), 30 if fz.art.name == "Lkw" else 0, fz.name)          # zusammen 0,3 s
        soll = np.minimum(soll, g.hoechstdrehzahl)
        self.assertGreater(frei.sum(), 50, fz.name)
        np.testing.assert_allclose(drehzahl[frei], soll[frei], rtol=0.01, err_msg=fz.name)
        return gang

    def test_b19_vollgas_und_bremsen(self):
        for fz in self.fahrzeuge:
            fahrt = Testfahrt(fz).fahre(0.5).fahre(self.vollgas, gas=1.0)
            gang = self.pruefe(fz, fahrt.sim.aufzeichnung)
            self.assertTrue((np.diff(gang) >= 0).all() and gang[0] == 1 and gang[-1] >= 4, fz.name)    # nur hoch
            fahrt = Testfahrt(fz, self.tempo * KMH).fahre(1, gas=None).fahre(8, bremse=0.4)
            gang = self.pruefe(fz, fahrt.sim.aufzeichnung)
            self.assertTrue((np.diff(gang) <= 0).all() and gang[0] == len(fz.antriebsdaten.gaenge), fz.name)   # nur runter

    def test_b19_kurve(self):
        for fz in self.fahrzeuge:
            gang = self.pruefe(fz, Testfahrt(fz, 60 * KMH, ay=self.quer).fahre(8, gas=None).sim.aufzeichnung)
            self.assertLessEqual(np.count_nonzero(np.diff(gang)), 1, fz.name)


class DrehzahlPkw(Drehzahl, unittest.TestCase):
    fahrzeuge = PKW


class DrehzahlNutzfahrzeuge(Drehzahl, unittest.TestCase):
    fahrzeuge, tempo, quer = NUTZFAHRZEUGE, 80, 2.0


class Nutzfahrzeugantrieb(unittest.TestCase):
    def test_b26_schnee(self):
        """Mehr angetriebene Achsen helfen auf glatter Straße."""
        zeit = {name: Testfahrt(FAHRZEUGE[name], belag="Schnee").fahre(60, gas=1.0, bis_tempo=30 * KMH).sim.t
                for name in FAHRZEUGE if "x" in name}
        for schneller, langsamer in (("4x4 18", "4x2 18"), ("6x4 26", "6x2 26"), ("8x8 32", "8x6 32"), ("8x6 32", "8x4 32")):
            self.assertLess(zeit[f"Lkw {schneller} t"], zeit[f"Lkw {langsamer} t"] - 0.1)


class Begrenzer:
    fahrzeuge = ()

    def test_b27_begrenzer(self):
        """90 s Vollgas aus dem Stand."""
        for fz in self.fahrzeuge:
            lkw = fz.art.name == "Lkw"
            fahrt = Testfahrt(fz).fahre(90, gas=1.0)
            tempo, t = fahrt.spalte("u") / KMH, fahrt.spalte("t")
            self.assertTrue((88 if lkw else 130) < tempo.max() <= (90 if lkw else 160), (fz.name, tempo.max()))
            if lkw:
                self.assertTrue(18 <= round(t[np.argmax(tempo >= 80)]) <= 29, (fz.name, t[np.argmax(tempo >= 80)]))


class BegrenzerLeicht(Begrenzer, unittest.TestCase):
    fahrzeuge = NUTZFAHRZEUGE[:5]


class BegrenzerSchwer(Begrenzer, unittest.TestCase):
    fahrzeuge = NUTZFAHRZEUGE[5:]


class Stufenlos:
    """B34: stufenloses Getriebe und Höchsttempo der Traktoren."""
    fahrzeuge = ()

    def test_b34_vollgas_und_gas_weg(self):
        for fz in self.fahrzeuge:
            g, fahrt = fz.antriebsdaten, Testfahrt(fz).fahre(60, gas=1.0)
            tempo, t = fahrt.spalte("u"), fahrt.spalte("t")
            self.assertIn(round(fz.hoechsttempo / KMH), (40, 50, 60))
            self.assertLessEqual(tempo.max(), fz.hoechsttempo + 1e-6, fz.name)
            self.assertTrue(5.5 < t[np.argmax(tempo >= 0.9 * fz.hoechsttempo)] < 10.5, fz.name)
            drehzahl = fahrt.fahre(10).spalte("motordrehzahl")
            self.assertTrue(((drehzahl >= g.leerlauf - 1e-9) & (drehzahl <= g.nenndrehzahl + 1e-9)).all(), fz.name)
            # Mit der Formel aus der SPEC nachgerechnet: der größere Wert aus Pedal und Tempo, 0,4 s verzögert
            pedal = g.leerlauf + fahrt.spalte("gas") * (g.nenndrehzahl - g.leerlauf)
            soll = np.maximum(pedal, g.bei_hoechsttempo * fahrt.spalte("u") / fz.hoechsttempo)
            self.assertEqual(round(drehzahl[0] / g.leerlauf, 6), 1)
            erwartet = [drehzahl[0]]
            for ziel in soll[1:]:
                erwartet.append(erwartet[-1] + (ziel - erwartet[-1]) * (1 - np.exp(-0.01 / 0.4)))
            np.testing.assert_allclose(drehzahl, erwartet, rtol=0.01, err_msg=fz.name)


class StufenlosLeicht(Stufenlos, unittest.TestCase):
    fahrzeuge = TRAKTOREN[:5]


class StufenlosSchwer(Stufenlos, unittest.TestCase):
    fahrzeuge = TRAKTOREN[5:]


class Messwerte(unittest.TestCase):
    def test_neun_traktoren(self):
        self.assertEqual(len(TRAKTOREN), 9)

    def test_gang_und_batterie_nur_wo_es_sie_gibt(self):
        for fz in FAHRZEUGE.values():
            aufzeichnung = Testfahrt(fz, 10).fahre(0.1, gas=None).sim.aufzeichnung
            stand = aufzeichnung.als_woerter(aufzeichnung.zeile_bei(0.055))
            elektrisch = fz in ELEKTRO
            self.assertEqual([isnan(stand[n]) for n in ("gang", "ladezustand", "verbraucht", "zurueckgewonnen")],
                             [elektrisch or fz in TRAKTOREN, *[not elektrisch] * 3], fz.name)
            self.assertGreater(min(stand["motordrehzahl"], stand["leistung"]), 0)

    def test_gang_wird_nicht_gemittelt(self):
        for raeder in (4, 6, 8):
            leer = Aufzeichnung(raeder)
            zeilen = np.zeros((2, len(leer.spalten)))
            zeilen[1] = 1
            zeilen[:, leer.spalten.index("gang")] = 2, 3
            a = leer.mit_zeilen(zeilen)
            zeile = a.als_woerter(a.zeile_bei(0.004))
            self.assertEqual((zeile["gang"], round(zeile["weg"], 9), zeile["lage"]), (2, 0.4, (0,) * raeder))
            self.assertEqual(a.als_woerter(a.zeile_bei(0.006))["gang"], 3)

    def test_radnamen(self):
        self.assertEqual(Aufzeichnung(4).radnamen, ("VL", "VR", "HL", "HR"))
        self.assertEqual(Aufzeichnung(6).radnamen, ("1L", "1R", "2L", "2R", "3L", "3R"))


class Regler(unittest.TestCase):
    def test_rekuperation_nur_bei_elektroautos(self):
        for fz in FAHRZEUGE.values():
            self.assertEqual("rekuperation" in fz.reglerwerte, fz in ELEKTRO)
            self.assertEqual(fz.mit_reglern(fz.reglerwerte).antriebsdaten, fz.antriebsdaten)
        self.assertEqual(ELEKTRO[1].mit_reglern({"rekuperation": 1.5}).antriebsdaten.rekuperation, 1.5)
        for fz, wert in ((VERBRENNER[0], 1.0), (ELEKTRO[0], 2.6), (ELEKTRO[0], nan), (ELEKTRO[0], -0.1)):
            with self.assertRaises(ValueError, msg=(fz.name, wert)):
                fz.mit_reglern({"rekuperation": wert})
        self.assertIn("0,0 bis 2,5 m/s²", Fahrzeug.REGLER["rekuperation"].pruefe(9))


if __name__ == "__main__":
    unittest.main()
