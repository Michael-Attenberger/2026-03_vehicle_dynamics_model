# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrzeugachse: die Werte einer Achse. Ein Fahrzeug hat zwei bis vier davon."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Fahrzeugachse:
    """Unveränderlich. Alle Werte gelten je Rad, bei Zwillingsreifen für beide Reifen zusammen."""
    ort: float                  # hinter der ersten Achse in m
    spurweite: float
    feder: float
    daempfer: float
    stabi: float                # zusätzliche Radkraft je Meter Unterschied links/rechts
    wankzentrum: float          # Höhe über der Straße
    masse_rad: float
    j_rad: float
    reifenfeder: float
    schraeg: float              # Schräglaufsteifigkeit in N/rad bei Nennlast
    lenkanteil: float           # 1 = lenkt voll mit, 0 = starr
    antriebsanteil: float       # Anteil der ganzen Achse an der Kraft des Motors
    lastanteil: float = 1.0     # Anteil an der Last ihrer Achsgruppe, vorn oder hinten
    zwilling: bool = False
    nennlast: float = 0.0       # Radlast, für die `schraeg` gilt. Gehört zum Reifen.

    def mit(self, **werte):
        """Neue Achse mit diesen Werten."""
        return replace(self, **werte)

    @property
    def vorn(self):
        """Gelenkte Achsen zählen zur vorderen Achsgruppe."""
        return self.lenkanteil > 0

    @classmethod
    def paar(cls, d, antriebsanteile):
        """Vorder- und Hinterachse eines Pkw. In der JSON-Datei stehen dafür Paare (vorn, hinten)."""
        return tuple(cls(
            ort=ort, spurweite=d["spurweite_m"], feder=d["feder_N_mm"][i] * 1e3, daempfer=float(d["daempfer_Ns_m"][i]),
            stabi=d["stabilisator_N_mm"][i] * 1e3, wankzentrum=float(d["wankzentrum_m"][i]),
            masse_rad=float(d["masse_je_rad_kg"]), j_rad=d["traegheit_rad_kgm2"],
            reifenfeder=d["reifenfeder_N_mm"] * 1e3, schraeg=d["schraeglaufsteifigkeit_kN_rad"][i] * 1e3,
            lenkanteil=1.0 - i, antriebsanteil=antriebsanteile[i]) for i, ort in enumerate((0.0, d["radstand_m"])))

    @classmethod
    def liste(cls, eintraege):
        """Achsen eines Nutzfahrzeugs. In der JSON-Datei hat jede Achse einen eigenen Eintrag."""
        gruppe = {v: sum(a["achslast_t"] for a in eintraege if (a["lenkanteil"] > 0) == v) for v in (True, False)}
        return tuple(cls(
            ort=float(a["ort_m"]), spurweite=a["spurweite_m"], feder=a["feder_N_mm"] * 1e3,
            daempfer=a["daempfer_kNs_m"] * 1e3, stabi=a["stabilisator_N_mm"] * 1e3, wankzentrum=a["wankzentrum_m"],
            masse_rad=float(a["masse_je_rad_kg"]), j_rad=a["traegheit_rad_kgm2"], reifenfeder=a["reifenfeder_N_mm"] * 1e3,
            schraeg=a["schraeglaufsteifigkeit_kN_rad"] * 1e3, lenkanteil=float(a["lenkanteil"]),
            antriebsanteil=float(a["antriebsanteil"]), zwilling=a["zwillingsreifen"],
            lastanteil=a["achslast_t"] / gruppe[a["lenkanteil"] > 0]) for a in eintraege)
