# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrzeugkatalog: mitgelieferte und eigene Fahrzeuge in JSON-Dateien."""
import json
from functools import cache
from pathlib import Path
from typing import NamedTuple

from .fahrzeug import Fahrzeug


class EigenesFahrzeug(NamedTuple):
    """Eine gespeicherte Reglerstellung."""
    basis: str                  # Name des mitgelieferten Fahrzeugs
    regler: dict


class Fahrzeugkatalog:
    """Liefert zu einem Namen das Fahrzeug."""
    DATEN = Path(__file__).resolve().parent.parent / "daten"

    def __init__(self, datei=DATEN / "fahrzeuge.json", eigene=DATEN / "eigene_fahrzeuge.json"):
        eintraege = json.loads(Path(datei).read_text(encoding="utf-8"))["fahrzeuge"]
        self._fahrzeuge = {d["name"]: Fahrzeug.aus_json(d) for d in eintraege}
        self._datei = Path(eigene)

    @classmethod
    @cache
    def standard(cls):
        """Der Katalog mit den mitgelieferten Dateien, nur einmal geladen."""
        return cls()

    def namen(self):
        """Namen der mitgelieferten Fahrzeuge."""
        return list(self._fahrzeuge)

    def hole(self, name):
        if name not in self._fahrzeuge:
            raise ValueError(f"Das Fahrzeug „{name}“ gibt es nicht.")
        return self._fahrzeuge[name]

    def eigene(self):
        """Eigene Fahrzeuge als Wörterbuch Name -> EigenesFahrzeug. Fehlerhafte Einträge entfallen."""
        try:
            daten = json.loads(self._datei.read_text(encoding="utf-8"))
            return {n: EigenesFahrzeug(e["basis"], e["regler"]) for n, e in daten.items() if self._gueltig(e)}
        except (OSError, ValueError, AttributeError):
            return {}

    def sichere(self, name, basis, regler):
        """Speichert eine Reglerstellung unter einem Namen."""
        alle = {n: {"basis": e.basis, "regler": e.regler} for n, e in self.eigene().items()}
        alle[name] = {"basis": basis, "regler": dict(regler)}
        self._datei.write_text(json.dumps(alle, ensure_ascii=False, indent=2), encoding="utf-8")

    def _gueltig(self, eintrag):
        return (isinstance(eintrag, dict) and isinstance(eintrag.get("regler"), dict)
                and eintrag.get("basis") in self._fahrzeuge
                and not self._fahrzeuge[eintrag["basis"]].pruefe_regler(eintrag["regler"]))
