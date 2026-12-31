"""Die Manöver: Einstellungen, Ablauf und Ergebnis in Worten.

Ein `Auftrag` beschreibt eine Fahrt vollständig und lässt sich als JSON speichern.
Ein `Lauf` rechnet einen Auftrag in kleinen Stücken, damit die Oberfläche flüssig bleibt.
"""
import json
from dataclasses import dataclass, field
from math import degrees, hypot, inf, radians, sqrt

import numpy as np

from modell.bewegung import GIER, SCHLUPF, U, X, Y
from modell.fahrbahn import FAKTOR, Fahrbahn
from modell.fahrzeug import G, REGLER, anwenden, ausgangswerte, lade_fahrzeuge, pruefe, zahl_text
from modell.simulation import AUFZEICHNUNG, SP, Simulation
from modell.startzustand import gleichmaessige_fahrt, stand

from . import strecke
from .fahrer import Tempomat, abstand_vom_kreis, lenken_kreis, lenken_spurwechsel

KMH = 1 / 3.6
STILLSTAND = 0.5 * KMH
# Parameter: Schlüssel -> (Beschriftung, Einheit, Minimum, Maximum, Schritt, Nachkommastellen, Startwert)
TEMPO = lambda klein, gross, start: ("Tempo", "km/h", klein, gross, 5, 0, start)
RADIUS = ("Radius", "m", 30, 200, 5, 0, 100)
MANOEVER = {
    "kreis": ("Stationäre Kreisfahrt", {"radius": RADIUS}, False),
    "sprung": ("Lenksprung", {"tempo": TEMPO(30, 150, 80),
                              "lenkrad": ("Lenkradwinkel", "Grad", 5, 180, 1, 0, 25)}, False),
    "spurwechsel": ("Doppelter Spurwechsel", {"tempo": TEMPO(30, 100, 50)}, False),
    "bremsen": ("Vollbremsung geradeaus", {"tempo": TEMPO(30, 200, 100)}, True),
    "kurve": ("Bremsen in der Kurve", {"radius": RADIUS, "tempo": TEMPO(30, 150, 80)}, True),
    "frei": ("Freies Fahren", {}, True),
}


def pruefe_parameter(manoever, schluessel, wert):
    """Leerer Text, wenn der Wert erlaubt ist, sonst eine verständliche Meldung."""
    name, einheit, klein, gross, _, stellen, _ = MANOEVER[manoever][1][schluessel]
    if isinstance(wert, (int, float)) and klein <= wert <= gross:
        return ""
    gezeigt = zahl_text(wert, stellen) if isinstance(wert, (int, float)) else str(wert)
    return f"{name}: {gezeigt} ist nicht erlaubt. Möglich sind {klein} bis {gross} {einheit}."


def startwerte(manoever):
    return {k: float(w[6]) for k, w in MANOEVER[manoever][1].items()}


def lenkrad_fuer(fz, tempo_kmh, querbeschleunigung=4.0):
    """Lenkradwinkel in Grad, der auf trockener Fahrbahn die Querbeschleunigung ergibt."""
    loesung = gleichmaessige_fahrt(fz, tempo_kmh * KMH, querbeschleunigung=querbeschleunigung)
    klein, gross = MANOEVER["sprung"][1]["lenkrad"][2:4]
    grad = degrees(loesung[1] * fz.lenkuebersetzung) if loesung else gross
    return max(klein, min(gross, round(grad, 1)))


@dataclass
class Auftrag:
    """Alles, was man braucht, um eine Fahrt genau zu wiederholen."""
    fahrzeug: str
    regler: dict
    links: str
    rechts: str
    manoever: str
    parameter: dict
    abs_an: bool = True
    eingaben: list = field(default_factory=list)    # nur freies Fahren: [Lenkrad, Gas, Bremse] je 0,01 s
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
            a = cls(str(d["fahrzeug"]), {str(k): w for k, w in d["regler"].items()}, d["fahrbahn"]["links"],
                    d["fahrbahn"]["rechts"], d["manoever"], dict(d["parameter"]), bool(d["abs"]),
                    [[float(x) for x in zeile] for zeile in d["eingaben"]], str(d.get("bezeichnung", ""))[:60])
        except (KeyError, TypeError, ValueError, AttributeError):
            raise ValueError("Diese Datei enthält keine gespeicherte Fahrt.") from None
        a.pruefen()
        return a

    def pruefen(self):
        if self.fahrzeug not in lade_fahrzeuge():
            raise ValueError(f"Das Fahrzeug „{self.fahrzeug}“ gibt es nicht.")
        if self.links not in FAKTOR or self.rechts not in FAKTOR:
            raise ValueError("Die Fahrbahn ist unbekannt.")
        if self.manoever not in MANOEVER or set(self.parameter) != set(MANOEVER[self.manoever][1]):
            raise ValueError("Das Manöver ist unbekannt.")
        if any(k not in REGLER and k != "antrieb" for k in self.regler):
            raise ValueError("Die Fahrzeugdaten enthalten einen unbekannten Wert.")
        for meldung in ([pruefe(k, w) for k, w in self.regler.items()]
                        + [pruefe_parameter(self.manoever, k, w) for k, w in self.parameter.items()]):
            if meldung:
                raise ValueError(meldung)
        if any(len(z) != 3 or not all(abs(x) < 1e3 for x in z) for z in self.eingaben):
            raise ValueError("Die gespeicherten Eingaben der freien Fahrt sind fehlerhaft.")

    def baue_fahrzeug(self):
        return anwenden(lade_fahrzeuge()[self.fahrzeug], self.regler)

    @property
    def name_fahrzeug(self):
        if self.bezeichnung:
            return self.bezeichnung
        basis = lade_fahrzeuge()[self.fahrzeug]
        gleich = all(abs(w - self.regler.get(k, w)) < 1e-9 if k != "antrieb" else w == self.regler.get(k, w)
                     for k, w in ausgangswerte(basis).items())
        return self.fahrzeug if gleich else f"{self.fahrzeug} (geändert)"

    @property
    def name_manoever(self):
        return MANOEVER[self.manoever][0]

    @property
    def kurztext(self):
        teile = [self.name_fahrzeug, Fahrbahn(self.links, self.rechts, self.parameter.get("radius", 0)).text]
        for k, w in self.parameter.items():
            name, einheit, *_ = MANOEVER[self.manoever][1][k]
            teile.append(f"{'' if k == 'tempo' else name + ' '}{w:.0f} {einheit}")
        if MANOEVER[self.manoever][2]:
            teile.append("mit ABS" if self.abs_an else "ohne ABS")
        return ", ".join(teile)


class Lauf:
    """Rechnet einen Auftrag. `weiter(n)` rechnet n Schritte, bis `fertig` wahr ist."""

    def __init__(self, auftrag):
        auftrag.pruefen()
        self.auftrag = auftrag
        self.fz = auftrag.baue_fahrzeug()
        self.art = auftrag.manoever
        self.par = auftrag.parameter
        self.radius = self.par.get("radius", 0.0) if self.art in ("kreis", "kurve") else 0.0
        self.bahn = Fahrbahn(auftrag.links, auftrag.rechts, self.radius)
        self.pylonen = {"spurwechsel": lambda: strecke.pylonen_spurwechsel(self.fz.breite),
                        "frei": strecke.pylonen_frei}.get(self.art, lambda: np.zeros((0, 2)))()
        self.fertig = False
        self.grund = ""
        self.ergebnis = ""
        self.t_beruehrt = np.full(len(self.pylonen), inf)
        self.bremspunkt = None            # Zeile der Aufzeichnung, ab der gebremst wird
        self._rand = 0.0
        self.sim = getattr(self, "_start_" + self.art)()
        self.tempomat = Tempomat(self.sim)

    # --- Startzustände ---
    def _fahrt(self, tempo, radius=None):
        loesung = gleichmaessige_fahrt(self.fz, tempo, self.bahn.kleinster, radius)
        if loesung is None:
            raise ValueError(self._zu_schnell(radius))
        s, lenk, moment = loesung
        return Simulation(self.fz, self.bahn, s, self.auftrag.abs_an, lenk, moment)

    def _zu_schnell(self, radius):
        """Sucht das höchste mögliche Tempo und nennt es in der Meldung."""
        tempo = int(sqrt(self.fz.reibwert * self.bahn.kleinster * G * (radius or 100)) * 3.6)
        while tempo > 5 and gleichmaessige_fahrt(self.fz, tempo * KMH, self.bahn.kleinster, radius) is None:
            tempo -= 1
        return (f"Das Tempo ist für diese Kurve zu hoch. Bei Radius {radius:.0f} m und Fahrbahn "
                f"„{self.bahn.text}“ sind höchstens {tempo} km/h möglich.")

    def _start_kreis(self):
        grenze = sqrt(self.fz.reibwert * self.bahn.kleinster * G * self.radius)
        self.v0 = min(30 * KMH, 0.6 * grenze)
        return self._fahrt(self.v0, self.radius)

    def _start_sprung(self):
        return self._fahrt(self.par["tempo"] * KMH)

    def _start_spurwechsel(self):
        sim = self._fahrt(self.par["tempo"] * KMH)
        sim.s[X] = -15.0
        self.versatz = strecke.gassen(self.fz.breite)[1][2]
        return self._neu(sim)

    def _start_bremsen(self):
        return self._fahrt(self.par["tempo"] * KMH)

    def _start_kurve(self):
        sim = self._fahrt(self.par["tempo"] * KMH, self.radius)
        # Die Bahn des Schwerpunkts soll am Start den Kreis berühren
        sim.s[GIER] = -np.arctan2(sim.s[7], sim.s[6])
        return self._neu(sim)

    def _start_frei(self):
        return Simulation(self.fz, self.bahn, stand(), self.auftrag.abs_an)

    def _neu(self, sim):
        """Neue Simulation nach geänderter Startlage, damit auch die erste Zeile stimmt."""
        neu = Simulation(self.fz, self.bahn, sim.s, self.auftrag.abs_an)
        neu.lenkrad, neu.gas = sim.lenkrad, sim.gas
        neu._daten = type(neu._daten)("d")
        neu._aufzeichnen()
        return neu

    # --- Ablauf ---
    def weiter(self, schritte):
        """Rechnet höchstens `schritte` Millisekunden weiter."""
        regel = getattr(self, "_regel_" + self.art)
        for _ in range(schritte):
            if self.fertig:
                return
            sim = self.sim
            if sim.gekippt:
                self._ende("Auto kippt")
                return
            befehl = regel(sim)
            if befehl is None:
                self._ende(self.grund)
                return
            sim.schritt(*befehl)

    def bis_ende(self):
        while not self.fertig:
            self.weiter(1000)
        return self

    def _regel_kreis(self, sim):
        # Auf glatter Fahrbahn langsamer beschleunigen, sonst verbraucht das Gasgeben die Haftung
        v_soll = self.v0 + 0.5 * sqrt(self.bahn.kleinster) * sim.t
        if abs(abstand_vom_kreis(sim, self.radius)) > 1.5:
            self.grund = "Grenze"
            return None
        if v_soll - sim.s[U] > 2.0 or sim.t > 180:
            self.grund = "Durchdrehen" if max(sim.s[SCHLUPF:SCHLUPF + 4]) > 0.08 else "Leistung"
            return None
        return lenken_kreis(sim, self.radius), self.tempomat.gas(sim, v_soll), 0.0

    def _regel_sprung(self, sim):
        if sim.t >= 6.0:
            return None
        ziel = radians(self.par["lenkrad"]) if sim.t >= 1.0 else 0.0
        return ziel, self.tempomat.gas(sim, self.par["tempo"] * KMH), 0.0

    def _regel_spurwechsel(self, sim):
        vorn = sim.s[X] + strecke.mitte_hinter_schwerpunkt(self.fz) + self.fz.laenge / 2
        if vorn - self.fz.laenge > strecke.STRECKENENDE + 5 or sim.tempo < STILLSTAND or sim.t > 15:
            return None
        gas = self.tempomat.gas(sim, self.par["tempo"] * KMH) if vorn < 0 else 0.0
        return lenken_spurwechsel(sim, self.versatz), gas, 0.0

    def _bremsablauf(self, sim, lenkrad):
        if sim.t < 1.0:
            return lenkrad, sim.gas, 0.0
        if self.bremspunkt is None:
            self.bremspunkt = sim.anzahl - 1
        if sim.tempo < STILLSTAND or sim.t > 120:
            return None
        return lenkrad, 0.0, 1.0

    def _regel_bremsen(self, sim):
        return self._bremsablauf(sim, 0.0)

    def _regel_kurve(self, sim):
        return self._bremsablauf(sim, sim.lenkrad)

    def _regel_frei(self, sim):
        """Wiederholung einer freien Fahrt aus gespeicherten Eingaben."""
        i = sim.n // AUFZEICHNUNG
        return tuple(self.auftrag.eingaben[i]) if i < len(self.auftrag.eingaben) else None

    def block(self, lenkrad, gas, bremse):
        """Freies Fahren live: 0,01 s mit festen Eingaben. Die Eingaben werden gemerkt."""
        self.auftrag.eingaben.append([lenkrad, gas, bremse])
        for _ in range(AUFZEICHNUNG):
            self.sim.schritt(lenkrad, gas, bremse)
        s = self.sim.s
        treffer = strecke.beruehrt(self.fz, s[X], s[Y], s[GIER], self.pylonen)[0]
        self.t_beruehrt[treffer & np.isinf(self.t_beruehrt)] = self.sim.t
        if self.sim.gekippt:
            self._ende("Auto kippt")

    def beenden(self):
        if not self.fertig:
            self._ende(self.grund)

    # --- Ergebnis ---
    def _ende(self, grund):
        self.fertig, self.grund = True, grund
        self.daten = self.sim.daten()
        d = self.daten
        spalte = lambda n: d[:, SP[n]]
        self.t_beruehrt = strecke.zeit_der_beruehrung(self.fz, spalte("t"), spalte("x"), spalte("y"),
                                                      spalte("gier"), self.pylonen)
        text = getattr(self, "_ergebnis_" + self.art)(spalte)
        if grund == "Auto kippt":
            text = f"Auto kippt nach {zahl_text(self.sim.t, 1)} s, die Berechnung stoppt hier. {text}"
        self.ergebnis = text.strip()

    @property
    def beruehrte_pylonen(self):
        return int(np.isfinite(self.t_beruehrt).sum())

    def _pylonen_text(self):
        n = self.beruehrte_pylonen
        return "keine Pylone berührt" if n == 0 else "1 Pylone berührt" if n == 1 else f"{n} Pylonen berührt"

    @staticmethod
    def geglaettet(werte, zeilen=20):
        """Gleitender Mittelwert über 0,2 s."""
        if len(werte) < zeilen:
            return werte
        return np.convolve(werte, np.ones(zeilen) / zeilen, mode="valid")

    def _ergebnis_kreis(self, spalte):
        self.ay_max = float(self.geglaettet(spalte("ay")).max()) / G
        tempo = float(np.hypot(spalte("u"), spalte("v")).max()) * 3.6
        text = (f"Höchstens {zahl_text(self.ay_max, 2)} g Querbeschleunigung bei {tempo:.0f} km/h.")
        if self.grund == "Grenze":
            vorn = np.abs(spalte("schraeg_VL")[-20:]).mean()
            hinten = np.abs(spalte("schraeg_HL")[-20:]).mean()
            if vorn > 1.2 * hinten:
                text += " Danach schiebt das Auto über die Vorderräder nach außen (Untersteuern)."
            elif hinten > 1.2 * vorn:
                text += " Danach drängt das Heck nach außen (Übersteuern)."
            else:
                text += " Danach rutschen alle Räder gemeinsam nach außen."
        elif self.grund == "Leistung":
            text += " Schneller geht es mit dieser Motorleistung nicht."
        elif self.grund == "Durchdrehen":
            text += " Dann drehen die Antriebsräder durch, und das Auto wird nicht mehr schneller."
        return text

    def _ergebnis_sprung(self, spalte):
        t, rate, lenk = spalte("t"), np.degrees(spalte("gierrate")), spalte("lenkrad")
        self.gierrate_ende = float(rate[-50:].mean())
        self.t90 = self.ueberschwingen = inf
        if self.gierrate_ende < 0.1:
            return "Das Auto folgt der Lenkung nicht."
        t_halb = t[np.argmax(lenk >= 0.5 * lenk[-1])]
        self.t90 = float(t[np.argmax(rate >= 0.9 * self.gierrate_ende)] - t_halb)
        self.ueberschwingen = float(rate.max() / self.gierrate_ende - 1)
        ay = float(spalte("ay")[-50:].mean())
        return (f"Nach {zahl_text(self.t90, 2)} s dreht das Auto mit 90 % der Endrate von "
                f"{zahl_text(self.gierrate_ende, 1)} Grad/s. Es schwingt {100 * self.ueberschwingen:.0f} % über. "
                f"Querbeschleunigung am Ende: {zahl_text(ay, 1)} m/s².")

    def _ergebnis_spurwechsel(self, spalte):
        self.verfehlt = strecke.gassen_verfehlt(self.fz, spalte("x"), spalte("y"), spalte("gier"))
        ay = float(np.abs(spalte("ay")).max()) / G
        text = f"{self._pylonen_text()}, höchstens {zahl_text(ay, 2)} g Querbeschleunigung."
        if self.verfehlt:
            text += f" Das Auto verlässt {self.verfehlt} von 3 Gassen."
        return text[0].upper() + text[1:]

    def _bremsweg(self, spalte):
        i = self.bremspunkt if self.bremspunkt is not None else 0
        x, y, t = spalte("x")[i:], spalte("y")[i:], spalte("t")[i:]
        self.bremsweg = float(np.hypot(np.diff(x), np.diff(y)).sum())
        self.bremszeit = float(t[-1] - t[0])
        return f"Bremsweg {zahl_text(self.bremsweg, 1)} m in {zahl_text(self.bremszeit, 1)} s."

    def _ergebnis_bremsen(self, spalte):
        text = self._bremsweg(spalte)
        self.drehung = degrees(float(spalte("gier")[-1]))
        if abs(self.drehung) > 5:
            seite = "links" if self.drehung > 0 else "rechts"
            if abs(self.drehung) > 360:
                text += f" Das Auto dreht sich dabei {zahl_text(abs(self.drehung) / 360, 1)}-mal nach {seite} um sich selbst."
            else:
                text += f" Das Auto dreht sich dabei um {abs(self.drehung):.0f} Grad nach {seite}."
        return text

    def _ergebnis_kurve(self, spalte):
        text = self._bremsweg(spalte)
        self.nach_aussen = hypot(spalte("x")[-1], spalte("y")[-1] - self.radius) - self.radius
        wo = "außerhalb" if self.nach_aussen > 0 else "innerhalb"
        return text + f" Das Auto steht {zahl_text(abs(self.nach_aussen), 1)} m {wo} des Kreises."

    def _ergebnis_frei(self, spalte):
        tempo = float(np.hypot(spalte("u"), spalte("v")).max()) * 3.6
        return (f"{zahl_text(self.sim.t, 1)} s gefahren, höchstens {tempo:.0f} km/h, {self._pylonen_text()}.")
