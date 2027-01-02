# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Auftrag: alles, was man braucht, um eine Fahrt genau zu wiederholen."""
import json
from dataclasses import dataclass, field

from modell import Eingaben, Fahrbahn, Fahrzeugkatalog

from .katalog import Manoeverkatalog


@dataclass
class Auftrag:
    """Beschreibt eine Fahrt vollständig und lässt sich als JSON speichern."""
    fahrzeug: str
    regler: dict
    links: str
    rechts: str
    manoever: str
    parameter: dict
    abs_an: bool = True
    eingaben: list = field(default_factory=list)    # nur freies Fahren: `Eingaben` je 0,01 s
    bezeichnung: str = ""                           # Name eines eigenen Fahrzeugs

    def als_json(self):
        return json.dumps({"format": "fahrdynamik-fahrt", "version": 1, "fahrzeug": self.fahrzeug,
                           "bezeichnung": self.bezeichnung, "regler": self.regler,
                           "fahrbahn": {"links": self.links, "rechts": self.rechts},
                           "manoever": self.manoever, "parameter": self.parameter, "abs": self.abs_an,
                           "eingaben": self.eingaben}, ensure_ascii=False, indent=1)

    @classmethod
    def aus_json(cls, text):
        """Liest einen Auftrag und prüft jeden Wert. Fehler kommen als ValueError mit klarem Text."""
        try:
            d = json.loads(text)
            if d["format"] != "fahrdynamik-fahrt":
                raise KeyError
            auftrag = cls(str(d["fahrzeug"]), {str(k): w for k, w in d["regler"].items()}, d["fahrbahn"]["links"],
                          d["fahrbahn"]["rechts"], d["manoever"], dict(d["parameter"]), bool(d["abs"]),
                          [Eingaben(*(float(x) for x in zeile)) for zeile in d["eingaben"]],
                          str(d.get("bezeichnung", ""))[:60])
        except (KeyError, TypeError, ValueError, AttributeError):
            raise ValueError("Diese Datei enthält keine gespeicherte Fahrt.") from None
        auftrag.pruefen()
        return auftrag

    def pruefen(self):
        """Wirft einen ValueError mit klarem Text, wenn ein Wert nicht erlaubt ist."""
        fahrzeug = Fahrzeugkatalog.standard().hole(self.fahrzeug)
        if self.links not in Fahrbahn.FAKTOREN or self.rechts not in Fahrbahn.FAKTOREN:
            raise ValueError("Die Fahrbahn ist unbekannt.")
        groessen = self.art.groessen_fuer(fahrzeug)
        if set(self.parameter) != set(groessen):
            raise ValueError("Das Manöver ist unbekannt.")
        for meldung in (fahrzeug.pruefe_regler(self.regler),
                        *(groessen[k].pruefe(w) for k, w in self.parameter.items())):
            if meldung:
                raise ValueError(meldung)
        if not all(abs(x) < 1e3 for zeile in self.eingaben for x in zeile):
            raise ValueError("Die gespeicherten Eingaben der freien Fahrt sind fehlerhaft.")

    # --- Die Objekte, die der Auftrag beschreibt ---
    @property
    def art(self):
        """Klasse des Manövers."""
        return Manoeverkatalog.standard().hole(self.manoever)

    def baue_fahrzeug(self):
        return Fahrzeugkatalog.standard().hole(self.fahrzeug).mit_reglern(self.regler)

    def baue_fahrbahn(self):
        return Fahrbahn(self.links, self.rechts, self.parameter.get("radius", 0.0))

    def baue_manoever(self):
        return self.art(self.parameter, self.eingaben)

    # --- Texte ---
    @property
    def name_fahrzeug(self):
        if self.bezeichnung:
            return self.bezeichnung
        for k, wert in Fahrzeugkatalog.standard().hole(self.fahrzeug).reglerwerte.items():
            neu = self.regler.get(k, wert)
            if neu != wert if k == "antrieb" else abs(wert - neu) >= 1e-9:
                return f"{self.fahrzeug} (geändert)"
        return self.fahrzeug

    @property
    def name_manoever(self):
        return self.art.name

    @property
    def kurztext(self):
        teile = [self.name_fahrzeug, self.baue_fahrbahn().text]
        for k, wert in self.parameter.items():
            groesse = self.art.stellgroessen[k]
            teile.append(f"{'' if k == 'tempo' else groesse.name + ' '}{wert:.0f} {groesse.einheit}")
        if self.art.hat_abs:
            teile.append("mit ABS" if self.abs_an else "ohne ABS")
        return ", ".join(teile)
