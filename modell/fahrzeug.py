"""Fahrzeugdaten: laden, mit Reglern ändern, prüfen, speichern.

Im Programm gelten SI-Einheiten (m, kg, s, N). In der JSON-Datei und in der
Oberfläche stehen gut lesbare Einheiten wie N/mm oder kN/rad.
"""
import json
from dataclasses import dataclass, replace
from pathlib import Path

G = 9.81                       # Erdbeschleunigung in m/s²
DATEN = Path(__file__).resolve().parent.parent / "daten"
FAHRZEUG_DATEI = DATEN / "fahrzeuge.json"
EIGENE_DATEI = DATEN / "eigene_fahrzeuge.json"
ANTRIEBE = ("vorn", "hinten", "allrad")


@dataclass(frozen=True)
class Fahrzeug:
    """Alle Werte eines Fahrzeugs. Paare stehen für (vorn, hinten)."""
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


def aus_json(d):
    """Baut ein Fahrzeug aus einem Eintrag der JSON-Datei."""
    paar = lambda name, faktor=1.0: tuple(float(x) * faktor for x in d[name])
    masse, radstand, sp = d["masse_kg"], d["radstand_m"], d["schwerpunkt_hinter_vorderachse_m"]
    vorn = masse * G * (radstand - sp) / radstand / 2
    return Fahrzeug(
        name=d["name"], form=d["form"], masse=float(masse), masse_rad=float(d["masse_je_rad_kg"]),
        laenge=d["laenge_m"], breite=d["breite_m"], hoehe=d["hoehe_m"], radstand=radstand, sp_laengs=sp,
        sp_hoehe=d["schwerpunkt_hoehe_m"], spurweite=d["spurweite_m"],
        j_wank=float(d["traegheit_wanken_kgm2"]), j_nick=float(d["traegheit_nicken_kgm2"]),
        j_gier=float(d["traegheit_gieren_kgm2"]),
        feder=paar("feder_N_mm", 1e3), daempfer=paar("daempfer_Ns_m"), stabi=paar("stabilisator_N_mm", 1e3),
        wankzentrum=paar("wankzentrum_m"), radradius=d["reifenradius_m"], j_rad=d["traegheit_rad_kgm2"],
        reifenfeder=d["reifenfeder_N_mm"] * 1e3, schraeg=paar("schraeglaufsteifigkeit_kN_rad", 1e3),
        reibwert=d["reibwert"], lenkuebersetzung=d["lenkuebersetzung"], antrieb=d["antrieb"],
        leistung=d["leistung_kW"] * 1e3, nennlast=(vorn, masse * G / 2 - vorn))


def lade_fahrzeuge(datei=FAHRZEUG_DATEI):
    """Liest die mitgelieferten Fahrzeuge als Wörterbuch Name -> Fahrzeug."""
    daten = json.loads(Path(datei).read_text(encoding="utf-8"))
    return {d["name"]: aus_json(d) for d in daten["fahrzeuge"]}


# --- Regler -------------------------------------------------------------------
# Schlüssel: (Beschriftung, Einheit, Minimum, Maximum, Schritt, Nachkommastellen)
REGLER = {
    "masse":     ("Masse", "kg", 800, 3000, 10, 0),
    "sp_laengs": ("Schwerpunkt hinter der Vorderachse", "% Radstand", 35, 65, 0.5, 1),
    "sp_hoehe":  ("Schwerpunkthöhe", "m", 0.40, 1.00, 0.01, 2),
    "feder_v":   ("Federn vorn", "%", 50, 200, 5, 0),
    "feder_h":   ("Federn hinten", "%", 50, 200, 5, 0),
    "daempf_v":  ("Dämpfer vorn", "%", 50, 200, 5, 0),
    "daempf_h":  ("Dämpfer hinten", "%", 50, 200, 5, 0),
    "stabi_v":   ("Stabilisator vorn", "%", 0, 300, 10, 0),
    "stabi_h":   ("Stabilisator hinten", "%", 0, 300, 10, 0),
    "schraeg_v": ("Schräglaufsteifigkeit vorn", "%", 50, 150, 5, 0),
    "schraeg_h": ("Schräglaufsteifigkeit hinten", "%", 50, 150, 5, 0),
    "reibwert":  ("Reibwert der Reifen", "", 0.7, 1.2, 0.05, 2),
}


def ausgangswerte(fz):
    """Reglerstellung, die genau das gegebene Fahrzeug ergibt."""
    werte = {k: 100.0 for k in REGLER}
    werte.update(masse=fz.masse, sp_laengs=100 * fz.sp_laengs / fz.radstand,
                 sp_hoehe=fz.sp_hoehe, reibwert=fz.reibwert, antrieb=fz.antrieb)
    return werte


def zahl_text(wert, stellen):
    """Zahl mit deutschem Dezimalkomma."""
    return f"{wert:.{stellen}f}".replace(".", ",")


def pruefe(schluessel, wert):
    """Leerer Text, wenn der Wert erlaubt ist, sonst eine verständliche Meldung."""
    if schluessel == "antrieb":
        return "" if wert in ANTRIEBE else "Antriebsart: Erlaubt sind vorn, hinten und Allrad."
    name, einheit, klein, gross, _, stellen = REGLER[schluessel]
    if isinstance(wert, (int, float)) and klein - 1e-9 <= wert <= gross + 1e-9:
        return ""
    bereich = f"{zahl_text(klein, stellen)} bis {zahl_text(gross, stellen)} {einheit}".strip()
    gezeigt = zahl_text(wert, stellen) if isinstance(wert, (int, float)) else str(wert)
    return f"{name}: {gezeigt} ist nicht erlaubt. Möglich sind {bereich}."


def anwenden(basis, regler):
    """Neues Fahrzeug aus Ausgangsfahrzeug und Reglerstellung."""
    for k, wert in regler.items():
        meldung = pruefe(k, wert)
        if meldung:
            raise ValueError(meldung)
    r = {**ausgangswerte(basis), **regler}
    m = r["masse"] / basis.masse
    mal = lambda paar, name: (paar[0] * r[name + "_v"] / 100, paar[1] * r[name + "_h"] / 100)
    return replace(
        basis, masse=r["masse"], sp_laengs=r["sp_laengs"] / 100 * basis.radstand, sp_hoehe=r["sp_hoehe"],
        j_wank=basis.j_wank * m, j_nick=basis.j_nick * m, j_gier=basis.j_gier * m,
        feder=mal(basis.feder, "feder"), daempfer=mal(basis.daempfer, "daempf"),
        stabi=mal(basis.stabi, "stabi"), schraeg=mal(basis.schraeg, "schraeg"),
        reibwert=r["reibwert"], antrieb=r["antrieb"])


# --- Eigene Fahrzeuge ----------------------------------------------------------
def lade_eigene(datei=EIGENE_DATEI):
    """Eigene Fahrzeuge: Name -> {"basis": Name, "regler": {...}}. Fehlerhafte Einträge entfallen."""
    try:
        daten = json.loads(Path(datei).read_text(encoding="utf-8"))
        return {n: e for n, e in daten.items()
                if isinstance(e, dict) and isinstance(e.get("regler"), dict) and "basis" in e
                and not any(pruefe(k, w) if k in REGLER or k == "antrieb" else "x" for k, w in e["regler"].items())}
    except (OSError, ValueError, AttributeError):
        return {}


def speichere_eigenes(name, basis, regler, datei=EIGENE_DATEI):
    """Sichert eine Reglerstellung unter einem Namen."""
    alle = lade_eigene(datei)
    alle[name] = {"basis": basis, "regler": dict(regler)}
    Path(datei).write_text(json.dumps(alle, ensure_ascii=False, indent=2), encoding="utf-8")
