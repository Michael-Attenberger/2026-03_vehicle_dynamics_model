# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme D3, D4, D6, D10 und D11: austauschbare Oberflächen."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import main
from oberflaechen import Oberflaechenkatalog
from steuerung import Bildquelle, Oberflaeche

from ..steuerung.stand import Stand
from ..hilfe import videolaenge

WURZEL = Path(__file__).resolve().parents[2]


class Blindflug(Oberflaeche):
    """Vierte Oberfläche für D4: kein Fenster, nur eine Schleife."""
    name = "blindflug"

    def __init__(self, steuerung, bildquelle):
        self._st, self._quelle, self._laeuft = steuerung, bildquelle, True

    def starten(self):
        while self._laeuft:
            self._quelle.zeigen(self._st.takt(0.05))
            if not self._st.beschaeftigt and not self._st.wiedergabe.spielt:
                self.beenden()

    def beenden(self):
        self._laeuft = False


class Zettel(Bildquelle):
    """Bildquelle ohne Grafik: schreibt nur mit."""

    def __init__(self):
        self.zeiten = []

    def groesse(self, breite, hoehe, teiler=1.0):
        pass

    def zeigen(self, zustand):
        self.zeiten.append(zustand.zeit)

    def neuestes(self):
        return None

    def beenden(self):
        pass


class Austauschbar(unittest.TestCase):
    def test_d4_vierte_oberflaeche(self):
        st, zettel = Stand(self).st, Zettel()
        st.berechne("A")
        Blindflug(st, zettel).starten()
        self.assertTrue(st.fahrten.a.fertig)
        self.assertEqual(zettel.zeiten[-1], st.wiedergabe.dauer)         # ganz abgespielt
        self.assertEqual(zettel.zeiten, sorted(zettel.zeiten))

    def test_d3_jede_variante_ist_weglassbar(self):
        ordner = {"fluent": "fluent", "dearpygui": "dearpygui_app", "flet": "flet_app"}
        befehl = ("from oberflaechen import Oberflaechenkatalog as K; k = K(); n = k.namen(); [k.lade(x) for x in n]; "
                  "from steuerung import Steuerung; s = Steuerung(); s.berechne('A')\n"
                  "while s.beschaeftigt: s.takt(0.02)\n"
                  "print(*n, s.fahrten.a.fertig)")
        with tempfile.TemporaryDirectory() as temp:
            kopie = Path(temp) / "kopie"
            shutil.copytree(WURZEL, kopie, ignore=shutil.ignore_patterns(".*", "ergebnisse", "__pycache__", "doku", "tests"))
            for weg, name in ordner.items():
                (kopie / "oberflaechen" / name).rename(Path(temp) / name)
                p = subprocess.run([sys.executable, "-c", befehl], cwd=kopie, capture_output=True, text=True)
                (Path(temp) / name).rename(kopie / "oberflaechen" / name)
                self.assertEqual(p.stdout.split(), [n for n in ordner if n != weg] + ["True"], p.stderr)

    def test_d11_fehlendes_paket(self):
        class Unvollstaendig(Oberflaechenkatalog):
            """Als wäre Flet nicht installiert."""
            def fehlende_pakete(self, name):
                return ["flet", "flet_desktop"] if name == "flet" else super().fehlende_pakete(name)

        katalog = Unvollstaendig()
        self.assertEqual(main.lies_befehl(katalog, []), "fluent")        # Standard
        with self.assertRaises(SystemExit) as ende:
            main.lies_befehl(katalog, ["--oberflaeche", "flet"])
        self.assertIn("pip install --require-hashes -r requirements-flet.txt", str(ende.exception))


class Fenster(unittest.TestCase):
    """Startet alle drei Programme gleichzeitig. Öffnet kurz drei Fenster."""

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.ordner = Path(temp.name)
        katalog = Oberflaechenkatalog()
        cls.namen = [n for n in katalog.namen() if not katalog.fehlende_pakete(n)]
        with ThreadPoolExecutor() as pool:
            cls.ergebnisse = dict(zip(cls.namen, pool.map(cls.starte, cls.namen)))

    @classmethod
    def starte(cls, name):
        ziel = cls.ordner / name
        ziel.mkdir()
        p = subprocess.run([sys.executable, "-m", "tests.oberflaechen.fensterlauf", name, str(ziel)], cwd=WURZEL,
                           capture_output=True, text=True, timeout=80)
        try:
            return json.loads(p.stdout.splitlines()[-1]) | {"protokoll": (ziel / "protokoll.log").read_text()}
        except (IndexError, ValueError):
            return {"absturz": p.stdout + p.stderr}

    def test_start_und_ende(self):
        for name, e in self.ergebnisse.items():
            with self.subTest(name):
                self.assertNotIn("absturz", e, e.get("absturz"))
                self.assertTrue(e["spielt"] and e["beendet"])
                self.assertEqual(e["protokoll"], "")                     # kein technischer Fehler

    def test_d6_gleiche_messwerte(self):
        inhalte = {}
        for name in self.namen:
            for datei in sorted((self.ordner / name).glob("*.csv")):
                inhalte.setdefault(datei.name[-6:], {})[name] = datei.read_bytes()
        self.assertEqual(set(inhalte), {"_A.csv", "_B.csv"})
        for welche, je_variante in inhalte.items():
            self.assertEqual(len(je_variante), len(self.namen), welche)
            self.assertEqual(len(set(je_variante.values())), 1, welche)

    def test_d10_video_bei_minimiertem_fenster(self):
        for name, e in self.ergebnisse.items():
            with self.subTest(name):
                self.assertFalse(e["fehler"], e["video"])
                video, = (self.ordner / name).glob("*.mp4")
                self.assertAlmostEqual(videolaenge(video), e["dauer"], delta=0.1)


if __name__ == "__main__":
    unittest.main()
