"""Gemeinsame Helfer für die Prüfungen."""
from modell.fahrzeug import ausgangswerte, lade_fahrzeuge
from manoever.manoever import Auftrag, Lauf, lenkrad_fuer, startwerte

FAHRZEUGE = lade_fahrzeuge()
NAMEN = tuple(FAHRZEUGE)


def auftrag(fahrzeug, manoever, links="trocken", rechts=None, abs_an=True, regler=None, **parameter):
    fz = FAHRZEUGE[fahrzeug]
    werte = {**startwerte(manoever), **parameter}
    if manoever == "sprung" and "lenkrad" not in parameter:
        werte["lenkrad"] = lenkrad_fuer(fz, werte["tempo"])
    return Auftrag(fahrzeug, {**ausgangswerte(fz), **(regler or {})}, links, rechts or links, manoever, werte, abs_an)


def fahre(*args, **kwargs):
    return Lauf(auftrag(*args, **kwargs)).bis_ende()
