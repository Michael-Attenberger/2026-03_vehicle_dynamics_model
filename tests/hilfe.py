# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Gemeinsame Helfer für die Prüfungen."""
import random
import struct

from manoever import Auftrag, Lauf, Manoeverkatalog, Tasten
from modell import Fahrzeugkatalog

KATALOG = Fahrzeugkatalog.standard()
NAMEN = tuple(KATALOG.namen())
FAHRZEUGE = {name: KATALOG.hole(name) for name in NAMEN}
VERBRENNER, ELEKTRO, NUTZFAHRZEUGE = NAMEN[:3], NAMEN[3:6], NAMEN[6:16]     # die ersten beiden sind Pkw
TRAKTOREN, RAUPE = NAMEN[16:], NAMEN[24]                                    # acht mit Rädern, einer mit Raupen


def auftrag(fahrzeug, manoever, links="trocken", rechts=None, abs_an=True, regler=None, **parameter):
    fz, art = FAHRZEUGE[fahrzeug], Manoeverkatalog.standard().hole(manoever)
    werte = {**art.vorschlag(fz, parameter), **parameter}
    return Auftrag(fahrzeug, {**fz.reglerwerte, **(regler or {})}, links, rechts or links, manoever, werte, abs_an)


def fahre(*args, **kwargs):
    return Lauf(auftrag(*args, **kwargs)).bis_ende()


def zufallsfahrt(lauf, bloecke, saat=3):
    """Freie Fahrt mit zufälligen, aber immer gleichen Tasten."""
    zufall, tasten = random.Random(saat), Tasten()
    for n in range(bloecke):
        if n % 60 == 0:
            for name, anteil in (("gas", 0.65), ("links", 0.35), ("rechts", 0.3), ("bremse", 0.1), ("voll", 0.05)):
                tasten.taste(name, zufall.random() < anteil)
        lauf.block(tasten.eingaben(lauf.sim))
        if lauf.fertig:
            break
    lauf.beenden()
    return lauf


def videolaenge(datei):
    """Länge in s aus dem Kopf einer MP4-Datei."""
    roh = datei.read_bytes()
    i = roh.index(b"mvhd") + 4
    form, anfang = (">II", 12) if roh[i] == 0 else (">IQ", 20)
    teiler, laenge = struct.unpack_from(form, roh, i + anfang)
    return laenge / teiler
