# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Startet alle Prüfungen gleichzeitig:  python -m tests.alle  [Wort im Namen ...]

Jede Testklasse läuft in einem eigenen Prozess. So stören sich die Prüfungen nicht. Wer Zeiten misst, kommt zum
Schluss und allein an die Reihe."""
import ast
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


class Pruefstand:
    """Findet die Testklassen und startet sie."""
    WURZEL = Path(__file__).resolve().parent.parent
    ALLEIN = ("Rechenzeit",)     # diese Klassen messen Zeiten, daneben darf nichts laufen

    def __init__(self, woerter=()):
        self._gruppen = [g for g in self._finde() if not woerter or any(w.lower() in g.lower() for w in woerter)]

    def _finde(self):
        """Alle Testklassen, ohne die Dateien zu laden. Lange zuerst, damit am Ende nichts nachläuft."""
        gefunden = []
        for datei in sorted((self.WURZEL / "tests").glob("*/test_*.py")):
            modul = ".".join(datei.relative_to(self.WURZEL).with_suffix("").parts)
            for klasse in ast.parse(datei.read_text(encoding="utf-8")).body:
                if isinstance(klasse, ast.ClassDef) and any(ast.unparse(b) == "unittest.TestCase" for b in klasse.bases):
                    gefunden.append((f"{modul}.{klasse.name}", len(list(ast.walk(klasse)))))
        return [name for name, _ in sorted(gefunden, key=lambda g: ("manoever" not in g[0], "Referenz" not in g[0], -g[1]))]

    def _starte(self, gruppe):
        t = time.time()
        p = subprocess.run([sys.executable, "-m", "unittest", gruppe], cwd=self.WURZEL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return gruppe, p.returncode, p.stderr, time.time() - t

    def _ergebnisse(self):
        """Erst alles, was nebeneinander laufen darf, dann einzeln die Zeitmessungen."""
        allein = [g for g in self._gruppen if g.rsplit(".", 1)[1] in self.ALLEIN]
        with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as pool:
            yield from pool.map(self._starte, [g for g in self._gruppen if g not in allein])
        yield from map(self._starte, allein)

    def starte_alle(self):
        """Ergebnis: Anzahl der Gruppen mit Fehlern."""
        fehler = anzahl = 0
        for gruppe, code, text, dauer in self._ergebnisse():
            zahl = next((z.split()[1] for z in text.splitlines() if z.startswith("Ran ")), "0")
            anzahl += int(zahl)
            print(f"{'FEHLER' if code else 'OK    '} {gruppe.removeprefix('tests.'):58} {zahl:>3} {dauer:5.1f} s",
                  flush=True)
            if code:
                fehler += 1
                print(text, flush=True)
        print(f"Alle {anzahl} Prüfungen bestanden." if not fehler else f"{fehler} Gruppe(n) mit Fehlern.")
        return fehler


if __name__ == "__main__":
    sys.exit(bool(Pruefstand(sys.argv[1:]).starte_alle()))
