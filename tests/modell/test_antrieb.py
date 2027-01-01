"""Abnahme B15 bis B19: Elektroantrieb, Energie und Motordrehzahl. Benutzt nur das Modul `modell`."""
import unittest
from math import isnan, nan, pi

import numpy as np

from modell import (Aufzeichnung, Eingaben, Elektrodaten, Fahrbahn, Fahrzeug, Fahrzeugkatalog, Fahrzeugmodell, Simulation,
                    Startzustand, Verbrennerdaten)
from modell.einheiten import G, KMH

KATALOG = Fahrzeugkatalog.standard()
FAHRZEUGE = {name: KATALOG.hole(name) for name in KATALOG.namen()}
VERBRENNER = [fz for fz in FAHRZEUGE.values() if isinstance(fz.antriebsdaten, Verbrennerdaten)]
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
            self.verluste += (Fahrzeugmodell.LUFT * u ** 3 + Fahrzeugmodell.ROLL * fz.masse * G * u) * sim.SCHRITT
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
            bewegung = (fz.masse * fahrt.sim.tempo ** 2 + fz.j_rad * (a.je_rad("drehzahl")[-1] ** 2).sum()) / 2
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


class Drehzahl(unittest.TestCase):
    """B19: Die Drehzahl folgt den Rädern, die Automatik schaltet ruhig."""

    def pruefe(self, fz, aufzeichnung):
        g, a = fz.antriebsdaten, aufzeichnung
        angetrieben = {"vorn": [0, 1], "hinten": [2, 3], "allrad": [0, 1, 2, 3]}[fz.antrieb]
        t, gang, drehzahl = a.spalte("t"), a.spalte("gang").astype(int), a.spalte("motordrehzahl")
        self.assertTrue(((drehzahl >= g.leerlauf - 1e-9) & (drehzahl <= g.hoechstdrehzahl + 1e-9)).all(), fz.name)
        soll = a.je_rad("drehzahl")[:, angetrieben].mean(axis=1) * np.array(g.gaenge)[gang - 1] * g.achse
        wechsel = t[1:][np.diff(gang) != 0]
        self.assertTrue((np.diff(wechsel) > 0.28).all(), (fz.name, wechsel))
        frei = np.ones(len(t), bool)             # Zeilen ohne Schaltvorgang, schleifende Kupplung und durchdrehende Räder
        for zeit in wechsel:
            frei &= (t < zeit - 0.011) | (t > zeit + 0.22)
        frei &= (drehzahl > 1.02 * g.leerlauf) & (soll > g.leerlauf + (gang == 1) * 1400 * pi / 30 * a.spalte("gas"))
        frei &= np.abs(a.je_rad("schlupf")).max(axis=1) < 0.1
        self.assertGreater(frei.sum(), 50, fz.name)
        np.testing.assert_allclose(drehzahl[frei], soll[frei], rtol=0.01, err_msg=fz.name)
        return gang

    def test_b19_vollgas_und_bremsen(self):
        for fz in VERBRENNER:
            fahrt = Testfahrt(fz).fahre(0.5).fahre(16, gas=1.0)
            gang = self.pruefe(fz, fahrt.sim.aufzeichnung)
            self.assertTrue((np.diff(gang) >= 0).all() and gang[0] == 1 and gang[-1] >= 4, fz.name)    # nur hoch
            fahrt = Testfahrt(fz, 100 * KMH).fahre(1, gas=None).fahre(8, bremse=0.4)
            gang = self.pruefe(fz, fahrt.sim.aufzeichnung)
            self.assertTrue((np.diff(gang) <= 0).all() and gang[0] == len(fz.antriebsdaten.gaenge), fz.name)   # nur runter

    def test_b19_kurve(self):
        for fz in VERBRENNER:
            gang = self.pruefe(fz, Testfahrt(fz, 60 * KMH, ay=3.0).fahre(8, gas=None).sim.aufzeichnung)
            self.assertLessEqual(np.count_nonzero(np.diff(gang)), 1, fz.name)

    def test_gang_und_batterie_nur_wo_es_sie_gibt(self):
        for fz in FAHRZEUGE.values():
            stand = Aufzeichnung.als_woerter(Testfahrt(fz, 20).fahre(0.1, gas=None).sim.aufzeichnung.zeile_bei(0.055))
            elektrisch = fz in ELEKTRO
            self.assertEqual([isnan(stand[n]) for n in ("gang", "ladezustand", "verbraucht", "zurueckgewonnen")],
                             [elektrisch, *[not elektrisch] * 3], fz.name)
            self.assertGreater(min(stand["motordrehzahl"], stand["leistung"]), 0)

    def test_gang_wird_nicht_gemittelt(self):
        zeilen = np.zeros((2, len(Aufzeichnung.SPALTEN)))
        zeilen[1] = 1
        zeilen[:, Aufzeichnung.SPALTEN.index("gang")] = 2, 3
        a = Aufzeichnung.aus_zeilen(zeilen)
        zeile = Aufzeichnung.als_woerter(a.zeile_bei(0.004))
        self.assertEqual((zeile["gang"], round(zeile["weg"], 9), zeile["lage"][0]), (2, 0.4, 0))
        self.assertEqual(Aufzeichnung.als_woerter(a.zeile_bei(0.006))["gang"], 3)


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
