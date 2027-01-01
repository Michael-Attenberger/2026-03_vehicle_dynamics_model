"""Fahrzeug: alle Werte eines Autos und die Regler, mit denen man sie ändert.

Im Programm gelten SI-Einheiten (m, kg, s, N). In der JSON-Datei und in der
Oberfläche stehen gut lesbare Einheiten wie N/mm oder kN/rad.
"""
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import ClassVar

from .antrieb import Antriebsdaten, Verbrennerdaten
from .einheiten import G
from .elektroantrieb import Elektrodaten
from .stellgroesse import Auswahl, Stellgroesse


@dataclass(frozen=True)
class Fahrzeug:
    """Unveränderlich. Ein geändertes Fahrzeug ist ein neues Objekt. Paare stehen für (vorn, hinten)."""
    ANTRIEB: ClassVar = Auswahl("Antriebsart", ("vorn", "hinten", "allrad"))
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
    ANTRIEBSARTEN: ClassVar = MappingProxyType({"getriebe": Verbrennerdaten, "elektromotor": Elektrodaten})

    name: str
    form: str
    masse: float
    masse_rad: float
    laenge: float
    breite: float
    hoehe: float
    radstand: float
    sp_laengs: float            # Schwerpunkt hinter der Vorderachse
    sp_hoehe: float
    spurweite: float
    j_wank: float
    j_nick: float
    j_gier: float
    feder: tuple
    daempfer: tuple
    stabi: tuple                # zusätzliche Radkraft je Meter Unterschied links/rechts
    wankzentrum: tuple
    radradius: float
    j_rad: float
    reifenfeder: float
    schraeg: tuple              # Schräglaufsteifigkeit je Rad in N/rad bei Nennlast
    reibwert: float
    lenkuebersetzung: float
    antrieb: str
    leistung: float
    nennlast: tuple             # Radlast, für die `schraeg` gilt. Gehört zum Reifen.
    antriebsdaten: Antriebsdaten

    @classmethod
    def aus_json(cls, d):
        """Baut ein Fahrzeug aus einem Eintrag der JSON-Datei."""
        masse, radstand, sp = d["masse_kg"], d["radstand_m"], d["schwerpunkt_hinter_vorderachse_m"]
        vorn = masse * G * (radstand - sp) / radstand / 2
        paar = cls._paar
        return cls(
            name=d["name"], form=d["form"], masse=float(masse), masse_rad=float(d["masse_je_rad_kg"]),
            laenge=d["laenge_m"], breite=d["breite_m"], hoehe=d["hoehe_m"], radstand=radstand, sp_laengs=sp,
            sp_hoehe=d["schwerpunkt_hoehe_m"], spurweite=d["spurweite_m"],
            j_wank=float(d["traegheit_wanken_kgm2"]), j_nick=float(d["traegheit_nicken_kgm2"]),
            j_gier=float(d["traegheit_gieren_kgm2"]),
            feder=paar(d["feder_N_mm"], 1e3), daempfer=paar(d["daempfer_Ns_m"]), stabi=paar(d["stabilisator_N_mm"], 1e3),
            wankzentrum=paar(d["wankzentrum_m"]), radradius=d["reifenradius_m"], j_rad=d["traegheit_rad_kgm2"],
            reifenfeder=d["reifenfeder_N_mm"] * 1e3, schraeg=paar(d["schraeglaufsteifigkeit_kN_rad"], 1e3),
            reibwert=d["reibwert"], lenkuebersetzung=d["lenkuebersetzung"], antrieb=d["antrieb"],
            leistung=d["leistung_kW"] * 1e3, nennlast=(vorn, masse * G / 2 - vorn),
            antriebsdaten=next(art.aus_json(d[k]) for k, art in cls.ANTRIEBSARTEN.items() if k in d))

    @staticmethod
    def _paar(werte, faktor=1.0):
        return tuple(float(x) * faktor for x in werte)

    # --- Abgeleitete Werte ---
    @property
    def radlast_stand(self):
        """Radlast je Rad im Stand (vorn, hinten)."""
        vorn = self.masse * G * (self.radstand - self.sp_laengs) / self.radstand / 2
        return vorn, self.masse * G / 2 - vorn

    @property
    def eigenlenkgradient(self):
        """Handformel für den linearen Bereich, in rad je m/s². Positiv = untersteuernd."""
        fv, fh = self.radlast_stand
        return (fv / self.schraeg[0] - fh / self.schraeg[1]) / G

    @property
    def anteil_vorn(self):
        """Anteil des Antriebs an der Vorderachse."""
        return {"vorn": 1.0, "hinten": 0.0, "allrad": 0.5}[self.antrieb]

    @property
    def mitte_vor_schwerpunkt(self):
        """Abstand der Fahrzeugmitte vom Schwerpunkt in m, positiv nach vorn."""
        return self.sp_laengs - self.radstand / 2

    # --- Regler ---
    @property
    def reglerwerte(self):
        """Reglerstellung, die genau dieses Fahrzeug ergibt."""
        return {**{k: 100.0 for k, groesse in self.REGLER.items() if groesse.einheit == "%"},
                "masse": self.masse, "sp_laengs": 100 * self.sp_laengs / self.radstand, "sp_hoehe": self.sp_hoehe,
                "reibwert": self.reibwert, "antrieb": self.antrieb, **self.antriebsdaten.reglerwerte}

    def pruefe_regler(self, werte):
        """Erste Meldung zu einem falschen Wert, sonst leerer Text."""
        vorhanden = self.reglerwerte
        for schluessel, wert in werte.items():
            if schluessel not in vorhanden:
                return "Die Fahrzeugdaten enthalten einen unbekannten Wert."
            meldung = (self.ANTRIEB if schluessel == "antrieb" else self.REGLER[schluessel]).pruefe(wert)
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
            j_wank=self.j_wank * m, j_nick=self.j_nick * m, j_gier=self.j_gier * m,
            feder=self._mal(self.feder, r, "feder"), daempfer=self._mal(self.daempfer, r, "daempf"),
            stabi=self._mal(self.stabi, r, "stabi"), schraeg=self._mal(self.schraeg, r, "schraeg"),
            reibwert=r["reibwert"], antrieb=r["antrieb"], antriebsdaten=self.antriebsdaten.mit_reglern(r))

    @staticmethod
    def _mal(paar, regler, name):
        return paar[0] * regler[name + "_v"] / 100, paar[1] * regler[name + "_h"] / 100
