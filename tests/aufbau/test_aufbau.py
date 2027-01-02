# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Abnahme C1, C3, C4, D1, D2 und D5: liest den Quelltext, ohne ihn auszuführen."""
import ast
import subprocess
import sys
import unittest
from functools import cache
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
MODULE = ("modell", "manoever", "ausgabe", "steuerung", "szene", "oberflaechen")


class Quelltext:
    """Alle Python-Dateien des Programms, ohne die Tests."""

    @staticmethod
    @cache
    def dateien():
        pfade = [WURZEL / "main.py", *(p for m in MODULE for p in sorted((WURZEL / m).rglob("*.py")))]
        return {p.relative_to(WURZEL).as_posix(): ast.parse(p.read_text(encoding="utf-8")) for p in pfade}

    @classmethod
    def klassen(cls):
        for datei, baum in cls.dateien().items():
            for knoten in ast.walk(baum):
                if isinstance(knoten, ast.ClassDef):
                    yield datei, knoten


class Klassen(unittest.TestCase):
    def test_c1_keine_losen_funktionen(self):
        lose = {datei for datei, baum in Quelltext.dateien().items()
                if any(isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) for k in baum.body)}
        self.assertEqual(lose, {"main.py", "modell/einheiten.py"})

    def test_c3_inneres_bleibt_innen(self):
        """`_name` ist nur bei self, cls, super() und der eigenen Klasse erlaubt. In `Property(…, lambda s: s._wert)`
        direkt in der Klasse ist `s` das eigene Objekt."""
        fremd = []
        for datei, klasse in Quelltext.klassen():
            eigene = {a for z in klasse.body if not isinstance(z, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                      for f in ast.walk(z) if isinstance(f, ast.Lambda) and f.args.args
                      for a in ast.walk(f) if isinstance(a, ast.Attribute) and ast.unparse(a.value) == f.args.args[0].arg}
            for k in ast.walk(klasse):
                if k in eigene or isinstance(k, ast.Attribute) and k.attr in ("_asdict", "_replace"):
                    continue                     # die beiden gehören öffentlich zu NamedTuple
                if isinstance(k, ast.Attribute) and k.attr.startswith("_") and not k.attr.startswith("__"):
                    wer = ast.unparse(k.value)
                    if wer not in ("self", "cls", "super()", klasse.name):
                        fremd.append(f"{datei}:{k.lineno} {wer}.{k.attr}")
        self.assertEqual(fremd, [])

    def test_c4_hoechstens_300_zeilen(self):
        lang = {f"{d}: {k.name}": k.end_lineno - k.lineno + 1 for d, k in Quelltext.klassen()}
        self.assertEqual({n: z for n, z in lang.items() if z > 300}, {})

    def test_jede_klasse_ist_erklaert(self):
        ohne = [f"{d}: {k.name}" for d, k in Quelltext.klassen()
                if not ast.get_docstring(k) and not any(ast.unparse(b) == "NamedTuple" for b in k.bases)]
        self.assertEqual(ohne, [])


class Importe(unittest.TestCase):
    """Die Tabelle steht auch in doku/ARCHITEKTUR.md, Abschnitt „Erlaubte Importe“."""
    TABELLE = {
        "modell": {"numpy", "scipy"},
        "manoever": {"modell", "numpy"},
        "ausgabe": {"modell", "manoever", "numpy"},
        "steuerung": {"modell", "manoever", "ausgabe", "numpy"},
        "szene": {"steuerung", "PySide6", "numpy"},
        "oberflaechen/fluent": {"steuerung", "szene", "PySide6"},
        "oberflaechen/flet_app": {"steuerung", "flet", "flet_desktop"},
        "oberflaechen/dearpygui_app": {"steuerung", "dearpygui", "numpy"},
        "oberflaechen": {"steuerung"},
        "main.py": {"steuerung", "szene", "oberflaechen"}}

    def importe(self):
        """Je Import: Datei, Regel aus der Tabelle, Zeile und vollständiger Modulname."""
        for datei, baum in Quelltext.dateien().items():
            regel = max((r for r in self.TABELLE if datei.startswith(r)), key=len)
            for k in ast.walk(baum):
                if isinstance(k, ast.Import):
                    yield from ((datei, regel, k.lineno, a.name) for a in k.names)
                elif isinstance(k, ast.ImportFrom) and k.level == 0:
                    yield datei, regel, k.lineno, k.module
                elif isinstance(k, ast.ImportFrom):
                    self.assertEqual(k.level, 1, f"{datei}:{k.lineno} verlässt das eigene Modul")

    def test_d1_nur_erlaubte_verbindungen(self):
        verboten, inneres = [], []
        for datei, regel, zeile, name in self.importe():
            wurzel = name.split(".")[0]
            if wurzel in sys.stdlib_module_names:
                continue
            if wurzel not in self.TABELLE[regel]:
                verboten.append(f"{datei}:{zeile} {name}")
            if wurzel in MODULE and "." in name and name != "modell.einheiten":
                inneres.append(f"{datei}:{zeile} {name}")
        self.assertEqual((verboten, inneres), ([], []))

    def test_d1_kein_kreis(self):
        kennt = {r: {n for n in erlaubt if n in MODULE} for r, erlaubt in self.TABELLE.items()}

        def erreicht(start, weg=()):
            self.assertNotIn(start, weg, "Kreis")
            return {start}.union(*(erreicht(n, (*weg, start)) for n in kennt.get(start, ())))
        for modul in kennt:
            erreicht(modul)

    def test_d2_rechenkern_und_steuerung_ohne_oberflaeche(self):
        """Lädt die vier Module und fährt einmal. Danach darf keine Oberflächen-Bibliothek geladen sein."""
        befehl = ("import sys; from steuerung import Steuerung; s = Steuerung(); s.berechne('A')\n"
                  "while s.beschaeftigt: s.takt(0.02)\n"
                  "print(sorted({'PySide6', 'flet', 'dearpygui'} & set(sys.modules)), s.fahrten.a.fertig)")
        p = subprocess.run([sys.executable, "-c", befehl], cwd=WURZEL, capture_output=True, text=True, check=True)
        self.assertEqual(p.stdout.strip(), "[] True")

    def test_d5_nur_genehmigte_pakete(self):
        pakete = {z.split("==")[0].strip().lower().replace("_", "-") for d in WURZEL.glob("requirements*.txt")
                  for z in d.read_text(encoding="utf-8").splitlines() if "==" in z}
        self.assertEqual(pakete, {
            "numpy", "scipy", "pyside6-essentials", "pyside6-addons", "shiboken6", "dearpygui", "flet", "flet-desktop",
            "anyio", "certifi", "h11", "httpcore", "httpx", "idna", "markdown-it-py", "mdurl", "msgpack", "oauthlib",
            "pygments", "repath", "rich", "six", "typing-extensions"})
        for datei in WURZEL.glob("requirements*.txt"):
            text = datei.read_text(encoding="utf-8")
            self.assertGreaterEqual(text.count("--hash=sha256:"), text.count("=="), datei.name)


if __name__ == "__main__":
    unittest.main()
