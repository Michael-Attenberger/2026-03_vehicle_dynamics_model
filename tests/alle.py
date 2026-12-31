"""Startet alle Prüfungen gleichzeitig:  python -m tests.alle"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
GRUPPEN = ["tests.test_modell", "tests.test_ausgabe", "tests.test_oberflaeche"] + [
    "tests.test_manoever." + n for n in ("Kreisfahrt", "Lenksprung", "Bremsen", "Spurwechsel", "Wiederholen",
                                         "FreiesFahren")]


def starte(gruppe):
    t = time.time()
    p = subprocess.run([sys.executable, "-m", "unittest", gruppe], cwd=WURZEL, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return gruppe, p.returncode, p.stderr, time.time() - t


if __name__ == "__main__":
    fehler = 0
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as pool:
        for gruppe, code, text, dauer in pool.map(starte, GRUPPEN):
            anzahl = next((z for z in text.splitlines() if z.startswith("Ran ")), "")
            print(f"{'OK    ' if code == 0 else 'FEHLER'} {gruppe:38} {anzahl.split(' in ')[0]:14} {dauer:5.1f} s")
            if code:
                fehler += 1
                print(text)
    print("Alle Prüfungen bestanden." if not fehler else f"{fehler} Gruppe(n) mit Fehlern.")
    sys.exit(bool(fehler))
