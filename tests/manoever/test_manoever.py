# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme B5, B6, B8 bis B11, B22 bis B25, C2, C8 und Wiederholbarkeit. B14 wiederholt alles mit den Elektroautos."""
import json
import unittest
from math import degrees
from pathlib import Path

import numpy as np

from manoever import Auftrag, Lauf, Manoever, Manoeverkatalog, Tasten
from modell import Startzustand
from modell.einheiten import G

from ..hilfe import ELEKTRO, FAHRZEUGE, NUTZFAHRZEUGE, VERBRENNER, auftrag, fahre, zufallsfahrt

TRANSPORTER, *LKW = NUTZFAHRZEUGE


def tempo(aufzeichnung):
    return np.hypot(aufzeichnung.spalte("u"), aufzeichnung.spalte("v"))


class Kreisfahrt:
    """Wie alle Klassen hier mehrfach: für Verbrenner, Elektroautos und Nutzfahrzeuge. So laufen sie gleichzeitig."""
    namen = ()

    def test_b5_haftgrenze(self):
        for name in self.namen:
            lauf = fahre(name, "kreis")
            self.assertIn(lauf.grund, ("Grenze", "Durchdrehen"))
            self.assertTrue(0.75 <= lauf.manoever.ay_max <= 0.95, (name, lauf.manoever.ay_max))

    def test_glatte_fahrbahn(self):
        klein, limousine, _ = self.namen
        self.assertLess(fahre(limousine, "kreis", "Schnee").manoever.ay_max, 0.26)
        self.assertLess(fahre(klein, "kreis", "Eis").manoever.ay_max, 0.11)


class KreisfahrtVerbrenner(Kreisfahrt, unittest.TestCase):
    namen = VERBRENNER


class KreisfahrtElektro(Kreisfahrt, unittest.TestCase):
    namen = ELEKTRO


class KreisfahrtNutzfahrzeuge:
    namen = ()

    def test_b23_haftgrenze(self):
        for name in self.namen:
            lauf = fahre(name, "kreis")
            von, bis = (0.65, 0.75) if name == TRANSPORTER else (0.35, 0.55)
            self.assertTrue(von <= lauf.manoever.ay_max <= bis, (name, lauf.manoever.ay_max))
            self.assertEqual(lauf.grund, "Durchdrehen", name)
            self.assertIn("Dann verliert das innere Antriebsrad seine Last und dreht durch.", lauf.ergebnis)
            self.assertIn("Der Transporter" if name == TRANSPORTER else "Der Lkw", lauf.ergebnis)


class KreisfahrtZweiAchsen(KreisfahrtNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[:5]


class KreisfahrtMehrAchsen(KreisfahrtNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[5:]


class Lenksprung(unittest.TestCase):
    def test_startwert(self):
        """Das Programm schlägt einen Winkel vor, der zur Fahrzeugart passt."""
        for name in NUTZFAHRZEUGE:
            lauf = fahre(name, "sprung")
            self.assertAlmostEqual(lauf.aufzeichnung.spalte("ay")[-50:].mean(), 3.0 if name == TRANSPORTER else 2.0, delta=0.2)
            rate = np.degrees(lauf.aufzeichnung.spalte("gierrate")[-100:])
            self.assertLess(np.ptp(rate), 0.05 * rate.mean(), name)

    def test_b6_einschwingen(self):
        for name in VERBRENNER + ELEKTRO:
            lauf = fahre(name, "sprung")
            self.assertLessEqual(lauf.manoever.t90, 0.4)
            self.assertLessEqual(lauf.manoever.ueberschwingen, 0.2)
            rate = np.degrees(lauf.aufzeichnung.spalte("gierrate")[-100:])
            self.assertLess(np.ptp(rate), 0.05 * rate.mean())       # am Ende ruhig
            self.assertAlmostEqual(lauf.aufzeichnung.spalte("ay")[-50:].mean(), 4.0, delta=0.3)


class Bremsen:
    namen = ()

    def test_b8_mit_und_ohne_abs(self):
        for name in self.namen:
            mit, ohne = fahre(name, "bremsen"), fahre(name, "bremsen", abs_an=False)
            ideal = (100 / 3.6) ** 2 / (2 * FAHRZEUGE[name].reibwert * G)
            self.assertTrue(ideal < mit.manoever.bremsweg <= 1.15 * ideal, (name, mit.manoever.bremsweg, ideal))
            self.assertGreater(ohne.manoever.bremsweg, mit.manoever.bremsweg)
            a = ohne.aufzeichnung
            self.assertTrue((a.je_rad("lage")[len(a) // 2] == a.BLOCKIERT).all())       # alle Räder blockiert
            a = mit.aufzeichnung
            self.assertTrue((a.je_rad("lage")[tempo(a) > 2] == a.NORMAL).all())         # kein Rad blockiert

    def test_b7_nicken(self):
        for name in self.namen:
            nick = degrees(fahre(name, "bremsen").aufzeichnung.spalte("nick").max())
            self.assertTrue(2 <= nick <= 4, (name, nick))

    def test_b9_kurve(self):
        for name in self.namen:
            mit, ohne = fahre(name, "kurve"), fahre(name, "kurve", abs_an=False)
            self.assertLess(abs(mit.manoever.nach_aussen), 2.0)
            self.assertGreater(ohne.manoever.nach_aussen, 3.0)
            # ohne ABS geradeaus: Abstand von der Tangente am Bremspunkt
            x, y, gier, u, v = (ohne.aufzeichnung.spalte(n)[ohne.manoever.bremspunkt + 15:]
                                for n in ("x", "y", "gier", "u", "v"))
            kurs = gier[0] + np.arctan2(v[0], u[0])
            self.assertLess(abs((y[-1] - y[0]) * np.cos(kurs) - (x[-1] - x[0]) * np.sin(kurs)), 1.0)

    def test_b10_mu_split(self):
        for name in self.namen:
            for abs_an in (True, False):
                lauf = fahre(name, "bremsen", "trocken", "Schnee", abs_an=abs_an, tempo=80.0)
                self.assertGreater(lauf.manoever.drehung, 20)        # nach links, zur griffigen Seite
            self.assertLess(fahre(name, "bremsen", "Schnee", "trocken", tempo=80.0).manoever.drehung, -20)

    def test_zu_schnell_fuer_die_kurve(self):
        with self.assertRaisesRegex(ValueError, "höchstens .* km/h"):
            Lauf(auftrag(self.namen[1], "kurve", "Eis"))


class BremsenVerbrenner(Bremsen, unittest.TestCase):
    namen = VERBRENNER


class BremsenElektro(Bremsen, unittest.TestCase):
    namen = ELEKTRO


class BremsenNutzfahrzeuge:
    namen = ()

    def test_b24_mit_und_ohne_abs(self):
        for name in self.namen:
            mit, ohne = (fahre(name, "bremsen", abs_an=abs_an, tempo=80.0) for abs_an in (True, False))
            ideal = (80 / 3.6) ** 2 / (2 * FAHRZEUGE[name].reibwert * G)
            self.assertTrue(ideal < mit.manoever.bremsweg <= 1.2 * ideal, (name, mit.manoever.bremsweg, ideal))
            self.assertAlmostEqual(mit.manoever.bremsweg, 31 if name == TRANSPORTER else 38.5, delta=1.0, msg=name)
            self.assertGreater(ohne.manoever.bremsweg, mit.manoever.bremsweg)
            a = ohne.aufzeichnung
            self.assertTrue((a.je_rad("lage")[len(a) // 2] == a.BLOCKIERT).all(), name)
            a = mit.aufzeichnung
            self.assertTrue((a.je_rad("lage")[tempo(a) > 2] == a.NORMAL).all(), name)
            self.assertGreater(a.spalte("nick").max(), 0)                # vorn taucht es ein

    def test_b22_kurve_und_mu_split(self):
        for name in self.namen:
            self.assertLess(abs(fahre(name, "kurve", tempo=50.0).manoever.nach_aussen), 2.0, name)
            self.assertGreater(fahre(name, "bremsen", "trocken", "Schnee", tempo=60.0).manoever.drehung, 10, name)
            self.assertLess(fahre(name, "bremsen", "Schnee", "trocken", tempo=60.0).manoever.drehung, -10, name)

    def test_zu_schnell_fuer_den_lkw(self):
        for name in self.namen:
            with self.assertRaisesRegex(ValueError, "30 bis (90|160) km/h"):
                Lauf(auftrag(name, "bremsen", tempo=165.0))


class BremsenZweiAchsen(BremsenNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[:5]


class BremsenMehrAchsen(BremsenNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[5:]


class Spurwechsel:
    namen, tempi = (), ()

    def test_b11_pylonen(self):
        for name in self.namen:
            langsam, schnell = fahre(name, "spurwechsel"), fahre(name, "spurwechsel", tempo=80.0)
            self.assertEqual((langsam.strecke.anzahl_beruehrt, langsam.manoever.verfehlt), (0, 0), name)
            self.assertIn("Keine Pylone berührt", langsam.ergebnis)
            self.assertGreater(schnell.strecke.anzahl_beruehrt, 0)
            self.assertIn(f"{schnell.strecke.anzahl_beruehrt} Pylone", schnell.ergebnis)

    def test_langsam_ohne_beruehrung(self):
        """Bis 60 km/h kommt jedes Fahrzeug sauber durch, sonst wäre langsamer schlechter."""
        for name in self.namen:
            for v in self.tempi:
                lauf = fahre(name, "spurwechsel", tempo=v)
                self.assertEqual((lauf.strecke.anzahl_beruehrt, lauf.manoever.verfehlt), (0, 0), (name, v))

    def test_a9_schwerpunkt(self):
        name = self.namen[2]
        normal = fahre(name, "spurwechsel")
        hoch = fahre(name, "spurwechsel", regler={"sp_hoehe": 0.9})
        wieder = fahre(name, "spurwechsel")
        self.assertGreater(*(np.abs(lauf.aufzeichnung.spalte("wank")).max() for lauf in (hoch, normal)))
        np.testing.assert_array_equal(normal.aufzeichnung.tabelle(), wieder.aufzeichnung.tabelle())


class SpurwechselVerbrenner(Spurwechsel, unittest.TestCase):
    namen, tempi = VERBRENNER, (30.0, 40.0, 60.0)        # B25


class SpurwechselElektro(Spurwechsel, unittest.TestCase):
    namen, tempi = ELEKTRO, (40.0, 60.0)

    def test_rollt_vorher_aus(self):
        """Ohne Gas bremst der Motor. Langsame Elektroautos erreichen das Ende nicht, und das Ergebnis sagt es."""
        for lauf in (fahre("Kleinwagen BEV", "spurwechsel", tempo=30.0),
                     fahre("Limousine BEV", "spurwechsel", regler={"rekuperation": 2.5})):
            self.assertIn("Das Auto erreicht das Ende der Strecke nicht.", lauf.ergebnis)
            self.assertNotIn("Gassen", lauf.ergebnis)
        frei = fahre("Kleinwagen BEV", "spurwechsel", tempo=30.0, regler={"rekuperation": 0.0})
        self.assertEqual((frei.strecke.anzahl_beruehrt, frei.manoever.verfehlt), (0, 0))


class SpurwechselNutzfahrzeuge:
    namen = ()

    def test_b25_pylonen(self):
        for name in self.namen:
            for v in (40.0, 50.0) if name == TRANSPORTER else (30.0, 40.0, 50.0):
                lauf = fahre(name, "spurwechsel", tempo=v)
                self.assertEqual((lauf.grund, lauf.strecke.anzahl_beruehrt, lauf.manoever.verfehlt), ("", 0, 0), (name, v))
            schnell = fahre(name, "spurwechsel", tempo=80.0)
            self.assertTrue(schnell.strecke.anzahl_beruehrt > 0 or schnell.grund == Lauf.KIPPT, name)


class SpurwechselZweiAchsen(SpurwechselNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[:5]


class SpurwechselDreiAchsen(SpurwechselNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[5:7]


class SpurwechselVierAchsen(SpurwechselNutzfahrzeuge, unittest.TestCase):
    namen = NUTZFAHRZEUGE[7:]


class Vergleichbar(unittest.TestCase):
    def test_pkw_und_lkw_auf_verschiedenen_strecken(self):
        art = Manoeverkatalog.standard().hole("spurwechsel")
        pkw, transporter, lkw, noch = (FAHRZEUGE[n] for n in ("SUV", TRANSPORTER, *LKW[-2:]))
        self.assertEqual((art.hindernis(pkw, transporter), art.hindernis(lkw, noch)), ("", ""))
        self.assertIn("2,5-mal so langen Strecke", art.hindernis(pkw, lkw))
        self.assertEqual(Manoeverkatalog.standard().hole("bremsen").hindernis(pkw, lkw), "")


class Wiederholen(unittest.TestCase):
    def test_a12_json(self):
        for name, regler in (("SUV", {"masse": 1900.0, "antrieb": "hinten"}), ("SUV BEV", {"rekuperation": 1.5}),
                             ("Lkw 6x4 26 t", {"masse": 14000.0, "stabi_h": 0.0})):
            erst = fahre(name, "bremsen", "nass", "trocken", regler=regler, tempo=90.0)
            noch = Lauf(Auftrag.aus_json(erst.auftrag.als_json())).bis_ende()
            np.testing.assert_array_equal(erst.aufzeichnung.tabelle(), noch.aufzeichnung.tabelle())

    def test_fehlerhafte_dateien(self):
        gut = auftrag("SUV", "bremsen").als_json()
        for schlecht in ("", "[]", "{}", gut.replace("SUV", "Panzer"), gut.replace("2100", "99"),
                         gut.replace('"bremsen"', '"fliegen"'), gut.replace('"trocken"', '"Lava"'),
                         gut.replace("2100.0", "NaN"), gut.replace("2100.0", '"x"'),
                         gut.replace('"masse"', '"rekuperation"'),       # gibt es beim Verbrenner nicht
                         gut.replace('"eingaben": []', '"eingaben": [[1, 2]]'),
                         gut.replace('"eingaben": []', '"eingaben": [[1, 2, 1e9]]')):
            with self.assertRaises(ValueError, msg=schlecht[:80]):
                Auftrag.aus_json(schlecht)


class Referenzfahrten:
    """C8: Die Fahrten sind dieselben wie nach der Korrektur der Lastverlagerung in Version 2.4."""
    fahrzeug = ""

    def test_c8_wie_vorher(self):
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


class ReferenzKleinwagenBev(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Kleinwagen BEV"


class ReferenzLimousineBev(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Limousine BEV"


class ReferenzSuvBev(Referenzfahrten, unittest.TestCase):
    fahrzeug = "SUV BEV"


class ReferenzTransporter(Referenzfahrten, unittest.TestCase):
    fahrzeug = TRANSPORTER


class ReferenzDreiAchsen(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Lkw 6x4 26 t"


class ReferenzVierAchsen(Referenzfahrten, unittest.TestCase):
    fahrzeug = "Lkw 8x8 32 t"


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


class FreiesFahrenNutzfahrzeuge(unittest.TestCase):
    def test_b22_nutzfahrzeuge_kippen_nicht(self):
        """30 s zufällige Tasten. Die Lenkung lässt bei schnellen Lkw nur kleine Winkel zu."""
        for name in NUTZFAHRZEUGE:
            lauf = zufallsfahrt(Lauf(auftrag(name, "frei")), 30 * 100)
            self.assertEqual((lauf.dauer, lauf.grund), (30, ""), name)
            self.assertGreater(np.abs(lauf.aufzeichnung.spalte("ay")).max(), 1.5, name)      # es wurde gelenkt


class FreiesFahren(unittest.TestCase):
    def test_a10_fuenf_minuten(self):
        """Fünf Minuten zufällige Tasten, mit Vollbremsungen und Drift auf glatter Fahrbahn."""
        lauf = zufallsfahrt(Lauf(auftrag("Limousine", "frei", "trocken", "nass")), 300 * 100)
        self.assertEqual((lauf.dauer, lauf.grund), (300, ""))
        a = lauf.aufzeichnung
        tabelle = a.tabelle()[:, ~np.isnan(a.tabelle()[0])]      # ohne Ladezustand und Energie
        self.assertTrue(np.isfinite(tabelle).all())
        self.assertEqual(tabelle.shape[1], len(a.spalten) - 3)
        v = tempo(a)
        self.assertGreater(v.max(), 15)
        # keine Sprünge: Weg pro Zeile passt zum Tempo
        weg = np.hypot(np.diff(a.spalte("x")), np.diff(a.spalte("y")))
        self.assertLess(np.abs(weg - 0.01 * (v[1:] + v[:-1]) / 2).max(), 0.01)

    def test_s3_wiederholen(self):
        for name in ("Kleinwagen", "Kleinwagen BEV", "Lkw 8x4 32 t"):
            with self.subTest(name):
                self.fahre_und_wiederhole(name)

    def fahre_und_wiederhole(self, name):
        lauf, tasten = Lauf(auftrag(name, "frei")), Tasten()
        for n in range(600):
            tasten.taste("gas", n < 450)
            tasten.taste("links", 200 < n < 260)
            tasten.taste("voll", n > 500)
            lauf.block(tasten.eingaben(lauf.sim))
        lauf.beenden()
        noch = Lauf(Auftrag.aus_json(lauf.auftrag.als_json())).bis_ende()
        np.testing.assert_array_equal(lauf.aufzeichnung.tabelle(), noch.aufzeichnung.tabelle())

    def test_anfahren_und_anhalten(self):
        for name in ("SUV", "SUV BEV", "Lkw 6x2 26 t"):
            with self.subTest(name):
                self.fahre_an_und_halte(name)

    def fahre_an_und_halte(self, name):
        lauf, tasten = Lauf(auftrag(name, "frei")), Tasten()
        tasten.taste("gas", True)
        for _ in range(1000 if "Lkw" in name else 500):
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
