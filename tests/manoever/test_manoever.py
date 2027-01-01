"""Abnahme B5, B6, B8 bis B11, C2, C5 und Wiederholbarkeit."""
import json
import unittest
from math import degrees
from pathlib import Path

import numpy as np

from manoever import Auftrag, Lauf, Manoever, Manoeverkatalog, Tasten
from modell import Startzustand
from modell.einheiten import G

from ..hilfe import FAHRZEUGE, NAMEN, auftrag, fahre, zufallsfahrt


def tempo(aufzeichnung):
    return np.hypot(aufzeichnung.spalte("u"), aufzeichnung.spalte("v"))


class Kreisfahrt(unittest.TestCase):
    def test_b5_haftgrenze(self):
        for name in NAMEN:
            lauf = fahre(name, "kreis")
            self.assertEqual(lauf.grund, "Grenze")
            self.assertTrue(0.75 <= lauf.manoever.ay_max <= 0.95, (name, lauf.manoever.ay_max))

    def test_glatte_fahrbahn(self):
        self.assertLess(fahre("Limousine", "kreis", "Schnee").manoever.ay_max, 0.26)
        self.assertLess(fahre("Kleinwagen", "kreis", "Eis").manoever.ay_max, 0.11)


class Lenksprung(unittest.TestCase):
    def test_b6_einschwingen(self):
        for name in NAMEN:
            lauf = fahre(name, "sprung")
            self.assertLessEqual(lauf.manoever.t90, 0.4)
            self.assertLessEqual(lauf.manoever.ueberschwingen, 0.2)
            rate = np.degrees(lauf.aufzeichnung.spalte("gierrate")[-100:])
            self.assertLess(np.ptp(rate), 0.05 * rate.mean())       # am Ende ruhig
            self.assertAlmostEqual(lauf.aufzeichnung.spalte("ay")[-50:].mean(), 4.0, delta=0.3)


class Bremsen(unittest.TestCase):
    def test_b8_mit_und_ohne_abs(self):
        for name in NAMEN:
            mit, ohne = fahre(name, "bremsen"), fahre(name, "bremsen", abs_an=False)
            ideal = (100 / 3.6) ** 2 / (2 * FAHRZEUGE[name].reibwert * G)
            self.assertTrue(ideal < mit.manoever.bremsweg <= 1.15 * ideal, (name, mit.manoever.bremsweg, ideal))
            self.assertGreater(ohne.manoever.bremsweg, mit.manoever.bremsweg)
            a = ohne.aufzeichnung
            self.assertTrue((a.je_rad("lage")[len(a) // 2] == a.BLOCKIERT).all())       # alle Räder blockiert
            a = mit.aufzeichnung
            self.assertTrue((a.je_rad("lage")[tempo(a) > 2] == a.NORMAL).all())         # kein Rad blockiert

    def test_b7_nicken(self):
        for name in NAMEN:
            nick = degrees(fahre(name, "bremsen").aufzeichnung.spalte("nick").max())
            self.assertTrue(2 <= nick <= 4, (name, nick))

    def test_b9_kurve(self):
        for name in NAMEN:
            mit, ohne = fahre(name, "kurve"), fahre(name, "kurve", abs_an=False)
            self.assertLess(abs(mit.manoever.nach_aussen), 2.0)
            self.assertGreater(ohne.manoever.nach_aussen, 3.0)
            # ohne ABS geradeaus: Abstand von der Tangente am Bremspunkt
            x, y, gier, u, v = (ohne.aufzeichnung.spalte(n)[ohne.manoever.bremspunkt + 15:]
                                for n in ("x", "y", "gier", "u", "v"))
            kurs = gier[0] + np.arctan2(v[0], u[0])
            self.assertLess(abs((y[-1] - y[0]) * np.cos(kurs) - (x[-1] - x[0]) * np.sin(kurs)), 1.0)

    def test_b10_mu_split(self):
        for name in NAMEN:
            for abs_an in (True, False):
                lauf = fahre(name, "bremsen", "trocken", "Schnee", abs_an=abs_an, tempo=80.0)
                self.assertGreater(lauf.manoever.drehung, 20)        # nach links, zur griffigen Seite
            self.assertLess(fahre(name, "bremsen", "Schnee", "trocken", tempo=80.0).manoever.drehung, -20)

    def test_zu_schnell_fuer_die_kurve(self):
        with self.assertRaisesRegex(ValueError, "höchstens .* km/h"):
            Lauf(auftrag("Limousine", "kurve", "Eis"))


class Spurwechsel(unittest.TestCase):
    def test_b11_pylonen(self):
        for name in NAMEN:
            langsam, schnell = fahre(name, "spurwechsel"), fahre(name, "spurwechsel", tempo=80.0)
            self.assertEqual((langsam.strecke.anzahl_beruehrt, langsam.manoever.verfehlt), (0, 0), name)
            self.assertIn("Keine Pylone berührt", langsam.ergebnis)
            self.assertGreater(schnell.strecke.anzahl_beruehrt, 0)
            self.assertIn(f"{schnell.strecke.anzahl_beruehrt} Pylone", schnell.ergebnis)

    def test_langsam_ohne_beruehrung(self):
        """Bis 60 km/h kommt jedes Fahrzeug sauber durch, sonst wäre langsamer schlechter."""
        for name in NAMEN:
            for v in (30.0, 40.0, 60.0):
                lauf = fahre(name, "spurwechsel", tempo=v)
                self.assertEqual((lauf.strecke.anzahl_beruehrt, lauf.manoever.verfehlt), (0, 0), (name, v))

    def test_a9_schwerpunkt(self):
        normal = fahre("SUV", "spurwechsel")
        hoch = fahre("SUV", "spurwechsel", regler={"sp_hoehe": 0.9})
        wieder = fahre("SUV", "spurwechsel")
        self.assertGreater(*(np.abs(lauf.aufzeichnung.spalte("wank")).max() for lauf in (hoch, normal)))
        np.testing.assert_array_equal(normal.aufzeichnung.tabelle(), wieder.aufzeichnung.tabelle())


class Wiederholen(unittest.TestCase):
    def test_a12_json(self):
        erst = fahre("SUV", "bremsen", "nass", "trocken", regler={"masse": 1900.0, "antrieb": "hinten"})
        noch = Lauf(Auftrag.aus_json(erst.auftrag.als_json())).bis_ende()
        np.testing.assert_array_equal(erst.aufzeichnung.tabelle(), noch.aufzeichnung.tabelle())

    def test_fehlerhafte_dateien(self):
        gut = auftrag("SUV", "bremsen").als_json()
        for schlecht in ("", "[]", "{}", gut.replace("SUV", "Panzer"), gut.replace("2100", "99"),
                         gut.replace('"bremsen"', '"fliegen"'), gut.replace('"trocken"', '"Lava"'),
                         gut.replace("2100.0", "NaN"), gut.replace("2100.0", '"x"'),
                         gut.replace('"eingaben": []', '"eingaben": [[1, 2]]'),
                         gut.replace('"eingaben": []', '"eingaben": [[1, 2, 1e9]]')):
            with self.assertRaises(ValueError, msg=schlecht[:80]):
                Auftrag.aus_json(schlecht)


class Referenzfahrten:
    """C5: Die Fahrten sind dieselben wie vor dem objektorientierten Umbau."""
    fahrzeug = ""

    def test_c5_wie_vor_dem_umbau(self):
        faelle = json.loads((Path(__file__).parent / "referenz.json").read_text("utf-8"))
        faelle = [f for f in faelle if f["auftrag"]["fahrzeug"] == self.fahrzeug]
        self.assertGreaterEqual({f["auftrag"]["manoever"] for f in faelle},
                                {art.schluessel for art in Manoeverkatalog.standard().arten()})
        for fall in faelle:
            a = Auftrag.aus_json(json.dumps(fall["auftrag"]))
            lauf = zufallsfahrt(Lauf(a), fall["zeilen"] - 1) if a.manoever == "frei" else Lauf(a).bis_ende()
            self.assertEqual((len(lauf.aufzeichnung), lauf.ergebnis, lauf.strecke.anzahl_beruehrt),
                             (fall["zeilen"], fall["ergebnis"], fall["beruehrt"]), a.kurztext)
            zeile, x, y, gier = np.array(fall["lage"]).T
            for name, soll, grenze in (("x", x, 1e-3), ("y", y, 1e-3), ("gier", gier, 1e-4)):
                ist = lauf.aufzeichnung.spalte(name)[zeile.astype(int)]
                self.assertLess(np.abs(ist - soll).max(), grenze, (a.kurztext, name))


class ReferenzKleinwagen(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Kleinwagen"


class ReferenzLimousine(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Limousine"


class ReferenzSuv(Referenzfahrten, unittest.TestCase):
    fahrzeug = "SUV"


class Ausrollen(Manoever):
    """Ein neues Manöver, nur für die Prüfung C2."""
    schluessel, name, kurzname = "ausrollen", "Ausrollen", "Ausrollen"
    stellgroessen = {"tempo": Manoever.tempobereich(30, 100, 50)}

    def _anfang(self):
        return self._gleichmaessig(self._parameter["tempo"] / 3.6)

    def eingaben(self, sim):
        return (0.0, 0.0, 0.0) if sim.t < 2 else None

    def ergebnis(self, aufzeichnung):
        return f"Noch {3.6 * aufzeichnung.spalte('u')[-1]:.1f} km/h."


class NeuesManoever(unittest.TestCase):
    def test_c2_neues_manoever(self):
        katalog = Manoeverkatalog.standard()
        katalog.anmelden(Ausrollen)
        self.addCleanup(katalog.abmelden, Ausrollen)
        lauf = fahre("SUV", "ausrollen")
        self.assertRegex(lauf.ergebnis, r"Noch 4\d\.\d km/h\.")
        noch = Lauf(Auftrag.aus_json(lauf.auftrag.als_json())).bis_ende()
        self.assertEqual(noch.ergebnis, lauf.ergebnis)


class FreiesFahren(unittest.TestCase):
    def test_a10_fuenf_minuten(self):
        """Fünf Minuten zufällige Tasten, mit Vollbremsungen und Drift auf glatter Fahrbahn."""
        lauf = zufallsfahrt(Lauf(auftrag("Limousine", "frei", "trocken", "nass")), 300 * 100)
        self.assertEqual((lauf.dauer, lauf.grund), (300, ""))
        a = lauf.aufzeichnung
        self.assertTrue(np.isfinite(a.tabelle()).all())
        v = tempo(a)
        self.assertGreater(v.max(), 15)
        # keine Sprünge: Weg pro Zeile passt zum Tempo
        weg = np.hypot(np.diff(a.spalte("x")), np.diff(a.spalte("y")))
        self.assertLess(np.abs(weg - 0.01 * (v[1:] + v[:-1]) / 2).max(), 0.01)

    def test_s3_wiederholen(self):
        lauf, tasten = Lauf(auftrag("Kleinwagen", "frei")), Tasten()
        for n in range(600):
            tasten.taste("gas", n < 450)
            tasten.taste("links", 200 < n < 260)
            tasten.taste("voll", n > 500)
            lauf.block(tasten.eingaben(lauf.sim))
        lauf.beenden()
        noch = Lauf(Auftrag.aus_json(lauf.auftrag.als_json())).bis_ende()
        np.testing.assert_array_equal(lauf.aufzeichnung.tabelle(), noch.aufzeichnung.tabelle())

    def test_anfahren_und_anhalten(self):
        lauf, tasten = Lauf(auftrag("SUV", "frei")), Tasten()
        tasten.taste("gas", True)
        for _ in range(500):
            lauf.block(tasten.eingaben(lauf.sim))
        self.assertGreater(lauf.sim.tempo, 8)
        tasten.taste("gas", False)
        tasten.taste("bremse", True)
        for _ in range(800):
            lauf.block(tasten.eingaben(lauf.sim))
        self.assertLess(lauf.sim.tempo, 0.02)

    def test_stand_ist_ruhig(self):
        self.assertEqual(Startzustand(FAHRZEUGE["SUV"]).stand().laengstempo, 0)


if __name__ == "__main__":
    unittest.main()
