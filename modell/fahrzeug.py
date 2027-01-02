# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrzeug: alle Werte eines Fahrzeugs und die Regler, mit denen man sie ändert.

Im Programm gelten SI-Einheiten (m, kg, s, N). In der JSON-Datei und in der
Oberfläche stehen gut lesbare Einheiten wie N/mm oder kN/rad.
"""
from dataclasses import dataclass, replace
from math import inf
from types import MappingProxyType
from typing import ClassVar

from .achse import Fahrzeugachse
from .antrieb import Antriebsdaten, Variodaten, Verbrennerdaten
from .einheiten import G, KMH
from .elektroantrieb import Elektrodaten
from .fahrzeugart import FAHRZEUGARTEN, Fahrzeugart
from .momentanpol import Momentanpolachse
from .reifen import Reifen
from .stellgroesse import Auswahl, Stellgroesse


@dataclass(frozen=True)
class Fahrzeug:
    """Unveränderlich. Ein geändertes Fahrzeug ist ein neues Objekt."""
    ANTRIEB: ClassVar = Auswahl("Antriebsart", ("vorn", "hinten", "allrad"))
    ANTEILE: ClassVar = MappingProxyType({"vorn": (1.0, 0.0), "hinten": (0.0, 1.0), "allrad": (0.5, 0.5)})
    # Die Grenzen gelten für Pkw. Für andere Fahrzeugarten setzt `stellgroessen` eigene ein.
    REGLER: ClassVar = MappingProxyType({
        "masse":     Stellgroesse("Masse", "kg", 800, 3000, 10),
        "sp_laengs": Stellgroesse("Schwerpunkt hinter der Vorderachse", "% Radstand", 35, 65, 0.5, 1),
        "sp_hoehe":  Stellgroesse("Schwerpunkthöhe", "m", 0.40, 1.00, 0.01, 2),
        "feder_v":   Stellgroesse("Federn vorn", "%", 50, 200, 5),
        "feder_h":   Stellgroesse("Federn hinten", "%", 50, 200, 5),
        "daempf_v":  Stellgroesse("Dämpfer vorn", "%", 50, 200, 5),
        "daempf_h":  Stellgroesse("Dämpfer hinten", "%", 50, 200, 5),
        "stabi_v":   Stellgroesse("Stabilisator vorn", "%", 0, 300, 10),
        "stabi_h":   Stellgroesse("Stabilisator hinten", "%", 0, 300, 10),
        "schraeg_v": Stellgroesse("Schräglaufsteifigkeit vorn", "%", 50, 150, 5),
        "schraeg_h": Stellgroesse("Schräglaufsteifigkeit hinten", "%", 50, 150, 5),
        "reibwert":  Stellgroesse("Reibwert der Reifen", "", 0.7, 1.2, 0.05, 2),
        **Elektrodaten.REGLER,       # nur bei Elektroautos
    })
    ANTRIEBSARTEN: ClassVar = MappingProxyType({"getriebe": Verbrennerdaten, "variogetriebe": Variodaten,
                                                "elektromotor": Elektrodaten})

    name: str
    form: str
    art: Fahrzeugart
    masse: float
    massebereich: tuple         # kleinste und größte Masse, die der Nutzer einstellen darf
    laenge: float
    breite: float
    hoehe: float
    mitte: float                # Fahrzeugmitte hinter der ersten Achse
    sp_laengs: float            # Schwerpunkt hinter der ersten Achse
    sp_hoehe: float
    j_wank: float
    j_nick: float
    j_gier: float
    radradius: float            # bei verschieden großen Rädern der Radius der angetriebenen Hinterräder
    reibwert: float
    lenkuebersetzung: float
    luft: float                 # halbe Luftdichte mal cw·A
    hoechsttempo: float         # in m/s, hier regelt der Verbrenner ab. Beim Elektroauto steht sie beim Motor.
    antrieb: str                # leer, wenn die angetriebenen Achsen fest zum Fahrzeug gehören
    leistung: float
    antriebsdaten: Antriebsdaten
    achsen: tuple               # `Fahrzeugachse`n von vorn nach hinten

    @classmethod
    def aus_json(cls, d):
        """Baut ein Fahrzeug aus einem Eintrag der JSON-Datei."""
        art, antrieb = FAHRZEUGARTEN[d.get("art", "pkw")], d.get("antrieb", "")
        achsen = (Fahrzeugachse.liste(d["achsen"], d["reifenradius_m"]) if "achsen" in d
                  else Fahrzeugachse.paar(d, cls.ANTEILE[antrieb]))
        laenge = d["laenge_m"]
        mitte = laenge / 2 - d["ueberhang_vorn_m"] if "ueberhang_vorn_m" in d else achsen[-1].ort / 2
        fahrzeug = cls(
            name=d["name"], form=d["form"], art=art, masse=float(d["masse_kg"]),
            massebereich=art.grenzen.get("masse") or (d["leermasse_kg"], d.get("gesamtmasse_kg", d["masse_kg"])),
            laenge=laenge, breite=d["breite_m"], hoehe=d["hoehe_m"], mitte=mitte,
            sp_laengs=d["schwerpunkt_hinter_vorderachse_m"], sp_hoehe=d["schwerpunkt_hoehe_m"],
            j_wank=float(d["traegheit_wanken_kgm2"]), j_nick=float(d["traegheit_nicken_kgm2"]),
            j_gier=float(d["traegheit_gieren_kgm2"]), radradius=d["reifenradius_m"], reibwert=d["reibwert"],
            lenkuebersetzung=d["lenkuebersetzung"], luft=0.5 * 1.2 * d.get("luftwiderstand_cwA_m2", 0.65),
            hoechsttempo=d.get("hoechsttempo_km_h", inf) * KMH, antrieb=antrieb, leistung=d["leistung_kW"] * 1e3,
            antriebsdaten=next(a.aus_json(d[k]) for k, a in cls.ANTRIEBSARTEN.items() if k in d), achsen=achsen)
        return replace(fahrzeug, achsen=tuple(a.mit(nennlast=last) for a, last in zip(achsen, fahrzeug.radlasten_stand)))

    # --- Abgeleitete Werte ---
    @property
    def radstand(self):
        """Abstand der ersten von der letzten Achse in m."""
        return self.achsen[-1].ort

    @property
    def radorte(self):
        """Ort (x, y) jedes Rads vom Schwerpunkt aus in m, Achse für Achse, links vor rechts."""
        return tuple((self.sp_laengs - a.ort, seite * a.spurweite / 2) for a in self.achsen for seite in (1, -1))

    @property
    def radlasten_stand(self):
        """Radlast im Stand in N, ein Wert je Achse."""
        vorn, hinten = (sum(a.lastanteil * a.ort for a in self.achsen if a.vorn == v) for v in (True, False))
        last = self.masse * G * (hinten - self.sp_laengs) / (hinten - vorn) / 2
        return tuple((last if a.vorn else self.masse * G / 2 - last) * a.lastanteil for a in self.achsen)

    @property
    def bremsanteile(self):
        """Anteil jeder Achse an der Bremskraft: beim Pkw fest, sonst nach der Achslast beim Bremsen mit 0,5 g."""
        if self.art.bremse_vorn is not None:
            return self.art.bremse_vorn, 1 - self.art.bremse_vorn
        lasten, hebel = self.radlasten_stand, [a.ort - self.sp_laengs for a in self.achsen]
        kippen = 0.5 * G * self.masse * self.sp_hoehe / sum(2 * n * x ** 2 for n, x in zip(lasten, hebel))
        teile = [n * (1 - kippen * x) for n, x in zip(lasten, hebel)]
        return tuple(teil / sum(teile) for teil in teile)

    def momentanteile(self, achsanteile):
        """Anteil jedes Rads an einem Moment, das sich auf die Achsen verteilt. Gleiche Kraft braucht an kleinen Rädern
        weniger Moment, deshalb zählt der Radius im Verhältnis zum `radradius`."""
        return tuple(anteil / 2 * (achse.radius / self.radradius)
                     for anteil, achse in zip(achsanteile, self.achsen) for _ in ("links", "rechts"))

    def _linear_raupe(self):
        """Dasselbe für Gummibänder: Der Unterschied ihrer Geschwindigkeiten dreht das Fahrzeug, die Seitenkräfte
        drehen es zurück."""
        werte = [(2 * a.schraeg, self.sp_laengs - a.ort) for a in self.achsen]
        s0, s1, s2 = (sum(c * x ** n for c, x in werte) for n in range(3))
        halb = self.achsen[0].spurweite / 2
        laengs = halb * Reifen.LAENGS * s0
        return ((halb + (s2 - s1 * s1 / s0) / laengs) * self.radstand / halb,
                -s1 * self.masse / s0 / laengs * self.radstand / halb)

    def _linear(self):
        """Wirksamer Radstand in m und Eigenlenkgradient in rad je m/s² aus dem linearen Einspurmodell."""
        if self.art.raupe:
            return self._linear_raupe()
        werte = [(2 * a.schraeg, self.sp_laengs - a.ort, a.lenkanteil) for a in self.achsen]
        s0, s1, s2 = (sum(c * x ** n for c, x, _ in werte) for n in range(3))
        l0, l1 = (sum(c * k * x ** n for c, x, k in werte) for n in range(2))
        nenner = l0 * s1 - l1 * s0
        return (s1 * s1 - s2 * s0) / nenner, self.masse * s1 / nenner

    @property
    def wirksamer_radstand(self):
        """Radstand eines gleich lenkenden Fahrzeugs mit zwei Achsen in m."""
        return self.radstand if len(self.achsen) == 2 else self._linear()[0]

    @property
    def eigenlenkgradient(self):
        """Handformel für den linearen Bereich, in rad je m/s². Positiv = untersteuernd."""
        if len(self.achsen) > 2:
            return self._linear()[1]
        (vorn, hinten), (fv, fh) = self.achsen, self.radlasten_stand
        return (fv / vorn.schraeg - fh / hinten.schraeg) / G

    @property
    def mitte_vor_schwerpunkt(self):
        """Abstand der Fahrzeugmitte vom Schwerpunkt in m, positiv nach vorn."""
        return self.sp_laengs - self.mitte

    @property
    def momentanpolachse(self):
        """Linie durch die Momentanpole aller Achsen. Um sie neigt sich der Aufbau."""
        return Momentanpolachse.aus(self.achsen)

    # --- Regler ---
    @property
    def reglerwerte(self):
        """Reglerstellung, die genau dieses Fahrzeug ergibt."""
        antrieb = {"antrieb": self.antrieb} if self.art.antrieb_waehlbar else {}
        prozent = {k: 100.0 for k, g in self.REGLER.items() if g.einheit == "%" and k not in self.art.ohne_regler}
        return {**prozent, "masse": self.masse, "sp_laengs": 100 * self.sp_laengs / self.radstand, "sp_hoehe": self.sp_hoehe,
                "reibwert": self.reibwert, **antrieb, **self.antriebsdaten.reglerwerte}

    @property
    def stellgroessen(self):
        """Schlüssel -> Stellgroesse oder Auswahl der Regler, die dieses Fahrzeug hat, mit seinen Grenzen."""
        grenzen, vorhanden = {**self.art.grenzen, "masse": self.massebereich}, self.reglerwerte
        return {k: replace(g, kleinster=grenzen[k][0], groesster=grenzen[k][1]) if k in grenzen else g
                for k, g in (*self.REGLER.items(), ("antrieb", self.ANTRIEB)) if k in vorhanden}

    def pruefe_regler(self, werte):
        """Erste Meldung zu einem falschen Wert, sonst leerer Text."""
        vorhanden = self.stellgroessen
        for schluessel, wert in werte.items():
            if schluessel not in vorhanden:
                return "Die Fahrzeugdaten enthalten einen unbekannten Wert."
            meldung = vorhanden[schluessel].pruefe(wert)
            if meldung:
                return meldung
        return ""

    def mit_reglern(self, werte):
        """Neues Fahrzeug mit dieser Reglerstellung. Das Original bleibt, wie es ist."""
        meldung = self.pruefe_regler(werte)
        if meldung:
            raise ValueError(meldung)
        r = {**self.reglerwerte, **werte}
        m = r["masse"] / self.masse
        return replace(
            self, masse=r["masse"], sp_laengs=r["sp_laengs"] / 100 * self.radstand, sp_hoehe=r["sp_hoehe"],
            j_wank=self.j_wank * m, j_nick=self.j_nick * m, j_gier=self.j_gier * m, reibwert=r["reibwert"],
            antrieb=r.get("antrieb", ""), antriebsdaten=self.antriebsdaten.mit_reglern(r),
            achsen=tuple(self._geregelt(a, r) for a in self.achsen))

    def _geregelt(self, achse, regler):
        """Diese Achse mit der neuen Reglerstellung. Wo ein Regler entfällt, bleibt der Wert."""
        neu = {n: getattr(achse, n) * regler.get(f"{k}_{'v' if achse.vorn else 'h'}", 100.0) / 100
               for n, k in (("feder", "feder"), ("daempfer", "daempf"), ("stabi", "stabi"), ("schraeg", "schraeg"))}
        if "antrieb" in regler:
            neu["antriebsanteil"] = self.ANTEILE[regler["antrieb"]][0 if achse.vorn else 1]
        return achse.mit(**neu)
