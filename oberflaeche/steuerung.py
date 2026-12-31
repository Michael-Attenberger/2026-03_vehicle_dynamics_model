"""Bindeglied zwischen Rechenkern und QML-Oberfläche."""
from math import degrees, hypot, isfinite, pi
from pathlib import Path

import numpy as np
from PySide6.QtCore import Property, QEvent, QObject, QTimer, Qt, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices, QImage
from PySide6.QtGraphs import QLineSeries  # noqa: F401  (macht den Typ der Diagrammlinien bekannt)
from PySide6.QtQml import QmlElement, QmlUncreatable

from ausgabe.dateien import ORDNER, freier_pfad, speichere_messwerte
from ausgabe.video import BILDRATE, VideoSchreiber
from manoever import strecke
from manoever.freie_fahrt import TAKT, Tasten
from manoever.manoever import MANOEVER, Auftrag, Lauf, lenkrad_fuer, pruefe_parameter, startwerte
from modell.fahrbahn import FAKTOR
from modell.fahrzeug import (ANTRIEBE, REGLER, anwenden, ausgangswerte, lade_eigene, lade_fahrzeuge, pruefe,
                             speichere_eigenes, zahl_text)
from modell.simulation import SP, schwimmwinkel

from . import diagramme, kamera

QML_IMPORT_NAME = "Fahrdynamik"
QML_IMPORT_MAJOR_VERSION = 1
FARBE_A, FARBE_B = (0.10, 0.36, 0.72, 0.75), (0.80, 0.36, 0.10, 0.75)


@QmlElement
@QmlUncreatable("Kommt aus der Steuerung")
class AutoZustand(QObject):
    """Lage eines Autos zum gezeigten Zeitpunkt, fertig umgerechnet für die 3D-Szene."""
    geaendert = Signal()
    fahrzeugGeaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self.lauf = self.fz = None
        self._werte, self._raeder, self._kameras = [0.0] * 9, [[0.0] * 8 for _ in range(4)], [[0.0] * 8 for _ in range(8)]
        self.rand = (0.0, -12.0)

    def setze_lauf(self, lauf):
        self.lauf = lauf
        if lauf is not None:
            self.fz = lauf.fz
            par = lauf.par
            self.rand = kamera.rand_standort(lauf.art, par.get("tempo", 0) / 3.6, par.get("radius", 0),
                                             lauf.bahn.kleinster)
        self.fahrzeugGeaendert.emit()

    def zeile(self, t):
        """Messwerte zur Zeit t, zwischen zwei Zeilen gemittelt."""
        lauf = self.lauf
        if lauf.fertig:
            d = lauf.daten
            ort = min(max(0.0, t / TAKT), len(d) - 1.0)
            i = min(int(ort), max(0, len(d) - 2))
        else:
            d = lauf.sim.daten(2)
            i, ort = 0, (t - d[0, 0]) / TAKT
            ort = min(max(0.0, ort), len(d) - 1.0)
        if len(d) == 1:
            return d[0]
        anteil = ort - i
        neu = d[i] + (d[i + 1] - d[i]) * anteil
        neu[SP["lage_VL"]:] = d[i + (anteil > 0.5), SP["lage_VL"]:]
        return neu

    def zeigen(self, t, dreht_mit):
        if self.lauf is None:
            return
        z, fz = self.zeile(t), self.fz
        w = lambda n: float(z[SP[n]])
        wank, nick, gier = degrees(w("wank")), degrees(w("nick")), degrees(w("gier"))
        lenk = degrees(w("lenkrad")) / fz.lenkuebersetzung
        self._werte = [w("x"), w("y"), w("z"), wank, nick, gier, lenk, 3.6 * hypot(w("u"), w("v")),
                       schwimmwinkel(w("u"), w("v"))]
        a, b, s = fz.sp_laengs, fz.sp_laengs - fz.radstand, fz.spurweite / 2
        orte = ((a, s), (a, -s), (b, s), (b, -s))
        k = lambda n, i: float(z[SP[n] + i])
        self._raeder = [[*orte[i], k("hub_VL", i), degrees(k("drehung_VL", i)) % 360, k("last_VL", i), k("laengs_VL", i),
                         k("seite_VL", i), k("lage_VL", i)] for i in range(4)]
        self._kameras = [list(s) for s in kamera.stellungen(w("x"), w("y"), w("z"), wank, nick, gier,
                                                            w("gier_kamera"), fz, self.rand, dreht_mit)]
        self.geaendert.emit()

    def _masse(self):
        fz = self.fz
        if fz is None:
            return {}
        return {"laenge": fz.laenge, "breite": fz.breite, "hoehe": fz.hoehe, "radradius": fz.radradius,
                "schwerpunkt": fz.sp_hoehe, "mitte": strecke.mitte_hinter_schwerpunkt(fz),
                "vorn": fz.sp_laengs + 0.46 * (fz.laenge - fz.radstand), "form": fz.form}

    werte = Property("QVariantList", lambda s: s._werte, notify=geaendert)
    raeder = Property("QVariantList", lambda s: s._raeder, notify=geaendert)
    kameras = Property("QVariantList", lambda s: s._kameras, notify=geaendert)
    masse = Property("QVariantMap", _masse, notify=fahrzeugGeaendert)
    da = Property(bool, lambda s: s.lauf is not None, notify=fahrzeugGeaendert)


@QmlElement
@QmlUncreatable("Wird in main.py erzeugt")
class Steuerung(QObject):
    einstellungGeaendert = Signal()
    manoeverGeaendert = Signal()
    fahrtGeaendert = Signal()
    ablaufGeaendert = Signal()
    zeitGeaendert = Signal()
    meldungGeaendert = Signal()
    exportGeaendert = Signal()
    pylonenGeaendert = Signal()
    bildAnfordern = Signal(str)        # "png" oder "video": Die Oberfläche soll ein Bild liefern
    diagrammAuffrischen = Signal()

    TASTEN = {Qt.Key.Key_Left: "links", Qt.Key.Key_A: "links", Qt.Key.Key_Right: "rechts", Qt.Key.Key_D: "rechts",
              Qt.Key.Key_Up: "gas", Qt.Key.Key_W: "gas", Qt.Key.Key_Down: "bremse", Qt.Key.Key_S: "bremse",
              Qt.Key.Key_Space: "voll"}

    def __init__(self, ordner=None, eigene_datei=None, eltern=None):
        super().__init__(eltern)
        self.ordner = Path(ordner or ORDNER)
        self._eigene_datei = {"datei": eigene_datei} if eigene_datei else {}
        self._basis = lade_fahrzeuge()
        self._eigene = lade_eigene(**self._eigene_datei)
        self._links = self._rechts = "trocken"
        self._manoever, self._abs, self._lenkrad_auto = "spurwechsel", True, True
        self._parameter = {m: startwerte(m) for m in MANOEVER}
        self.autoA, self.autoB = AutoZustand(self), AutoZustand(self)
        self._laeufe = {"A": None, "B": None}
        self._rechnet = None                    # (Kennung, Lauf) während der Berechnung
        self._zeit, self._tempo, self._spielt, self._live = 0.0, 1.0, False, False
        self._rest = 0.0
        self._tasten = Tasten()
        self._dreht_mit = False
        self._meldung, self._fehler = "", False
        self._video, self._video_pfad, self._bild_nr, self._bilder, self._zeit_davor = None, None, 0, 0, 0.0
        self._png_pfad = None
        self._reste = []                        # abgebrochene Videos, die noch zu löschen sind
        self._guete, self._bildzeit, self._bildzahl = 2, 1 / 60, 0
        self._spuren = {}
        self._rechner = QTimer(self, interval=0)
        self._rechner.timeout.connect(self._weiterrechnen)
        self._fahrzeug = ""
        self.setzeFahrzeug("Limousine")

    # --- Meldungen ---
    def melden(self, text, fehler=False):
        self._meldung, self._fehler = text, fehler
        self.meldungGeaendert.emit()

    # --- Fahrzeug und Regler ---
    @Slot(str)
    def setzeFahrzeug(self, name):
        if name in self._eigene:
            eintrag = self._eigene[name]
            self._basisname = eintrag["basis"] if eintrag["basis"] in self._basis else "Limousine"
            self._regler = {**ausgangswerte(self._basis[self._basisname]), **eintrag["regler"]}
        elif name in self._basis:
            self._basisname, self._regler = name, ausgangswerte(self._basis[name])
        else:
            return
        self._fahrzeug = name
        self._lenkrad_nachfuehren()
        self.einstellungGeaendert.emit()

    @staticmethod
    def _zahl(text):
        """Zahl aus einer Eingabe mit Komma oder Punkt. Ungültig = der Text selbst."""
        try:
            wert = float(str(text).strip().replace(",", "."))
            return wert if isfinite(wert) else str(text)
        except ValueError:
            return str(text)

    @Slot(str, str, result=bool)
    def setzeRegler(self, schluessel, text):
        """Übernimmt einen Wert aus Regler oder Eingabefeld, wenn er erlaubt ist."""
        wert = text if schluessel == "antrieb" else self._zahl(text)
        meldung = pruefe(schluessel, wert)
        self.melden(meldung, bool(meldung))
        if not meldung:
            self._regler[schluessel] = wert
            self._lenkrad_nachfuehren()
        self.einstellungGeaendert.emit()
        return not meldung

    @Slot()
    def ausgangswerteSetzen(self):
        self.setzeFahrzeug(self._fahrzeug)
        self.melden(f"Ausgangswerte für „{self._fahrzeug}“ sind wieder eingestellt.")

    @Slot(str)
    def speichereFahrzeug(self, name):
        name = " ".join(name.split())[:40]
        if not name or name in self._basis:
            self.melden("Bitte einen eigenen Namen eingeben, der noch nicht vergeben ist.", True)
            return
        try:
            speichere_eigenes(name, self._basisname, self._regler, **self._eigene_datei)
        except OSError as e:
            self.melden(f"Das Fahrzeug konnte nicht gespeichert werden: {e.strerror}", True)
            return
        self._eigene = lade_eigene(**self._eigene_datei)
        self._fahrzeug = name
        self.einstellungGeaendert.emit()
        self.melden(f"Fahrzeug „{name}“ gespeichert.")

    # --- Fahrbahn und Manöver ---
    @Slot(str, str)
    def setzeFahrbahn(self, seite, art):
        if art in FAKTOR:
            setattr(self, "_links" if seite == "links" else "_rechts", art)
            self.einstellungGeaendert.emit()

    @Slot(int)
    def setzeManoever(self, nummer):
        neu = list(MANOEVER)[nummer]
        if neu != self._manoever:
            self._manoever = neu
            self.manoeverGeaendert.emit()
            self.einstellungGeaendert.emit()

    @Slot(str, str, result=bool)
    def setzeParameter(self, schluessel, text):
        wert = self._zahl(text)
        meldung = pruefe_parameter(self._manoever, schluessel, wert)
        self.melden(meldung, bool(meldung))
        if not meldung:
            self._parameter[self._manoever][schluessel] = wert
            if schluessel == "lenkrad":
                self._lenkrad_auto = False
            self._lenkrad_nachfuehren()
        self.einstellungGeaendert.emit()
        return not meldung

    @Slot(bool)
    def setzeAbs(self, an):
        self._abs = an
        self.einstellungGeaendert.emit()

    @Slot(bool)
    def setzeLenkradAuto(self, an):
        self._lenkrad_auto = an
        self._lenkrad_nachfuehren()
        self.einstellungGeaendert.emit()

    def _lenkrad_nachfuehren(self):
        """Lenkradwinkel für 4 m/s² passend zu Fahrzeug und Tempo."""
        if self._lenkrad_auto:
            par = self._parameter["sprung"]
            par["lenkrad"] = lenkrad_fuer(anwenden(self._basis[self._basisname], self._regler), par["tempo"])

    def _auftrag(self):
        eigen = self._fahrzeug if self._fahrzeug in self._eigene else ""
        return Auftrag(self._basisname, dict(self._regler), self._links, self._rechts, self._manoever,
                       dict(self._parameter[self._manoever]), self._abs, bezeichnung=eigen)

    # --- Berechnen ---
    @Slot(str)
    def berechne(self, welche):
        """Startet die Berechnung von Fahrt "A" oder "B" mit den aktuellen Einstellungen."""
        if self._live or self._video or self._rechnet:
            return
        auftrag, a = self._auftrag(), self._laeufe["A"]
        if welche == "B":
            if a is None:
                self.melden("Bitte zuerst Fahrt A berechnen.", True)
                return
            if a.art != auftrag.manoever:
                self.melden(f"Fahrt B braucht dasselbe Manöver wie Fahrt A: {a.auftrag.name_manoever}.", True)
                return
            auftrag.eingaben = [list(z) for z in a.auftrag.eingaben]
        elif auftrag.manoever == "frei":
            self._live_starten(auftrag)
            return
        self._rechnen(welche, auftrag)

    def _rechnen(self, welche, auftrag):
        try:
            lauf = Lauf(auftrag)
        except ValueError as e:
            self.melden(str(e), True)
            return
        self._spielt = False
        self._rechnet = (welche, lauf)
        self.melden(f"Fahrt {welche} wird berechnet …")
        self._rechner.start()
        self.ablaufGeaendert.emit()

    def _weiterrechnen(self):
        welche, lauf = self._rechnet
        lauf.weiter(200)
        if not lauf.fertig:
            self.melden(f"Fahrt {welche} wird berechnet … {zahl_text(lauf.sim.t, 1)} s")
            return
        self._rechner.stop()
        self._rechnet = None
        self._uebernehmen(welche, lauf)
        self._spielt = True
        self.melden("")
        self.ablaufGeaendert.emit()

    def _uebernehmen(self, welche, lauf):
        self._laeufe[welche] = lauf
        (self.autoA if welche == "A" else self.autoB).setze_lauf(lauf)
        if welche == "A" and self._laeufe["B"] and self._laeufe["B"].art != lauf.art:
            self._b_weg()
        self._spur_laden(welche)
        self._zeit = 0.0
        self._zeigen()
        self.fahrtGeaendert.emit()
        self.pylonenGeaendert.emit()

    def _b_weg(self):
        self._laeufe["B"] = None
        self.autoB.setze_lauf(None)
        self._spur_laden("B")

    @Slot()
    def entferneB(self):
        self._b_weg()
        self.fahrtGeaendert.emit()

    @Slot(QObject, str)
    def meldeSpur(self, spur, welche):
        """Die Szene stellt hier ihre 3D-Spur vor."""
        self._spuren[welche] = spur
        self._spur_laden(welche)

    def _spur_laden(self, welche):
        spur, lauf = self._spuren.get(welche), self._laeufe[welche]
        if spur is not None:
            daten = np.zeros((0, len(SP))) if lauf is None else lauf.daten if lauf.fertig else lauf.sim.daten(3000)
            spur.laden(daten, SP, lauf.fz if lauf else None, FARBE_A if welche == "A" else FARBE_B)

    # --- Zeit und Wiedergabe ---
    def _dauer(self):
        if self._live:
            return self._laeufe["A"].sim.t
        return max((l.sim.t for l in self._laeufe.values() if l), default=0.0)

    def _zeigen(self):
        self.autoA.zeigen(self._zeit, self._dreht_mit)
        self.autoB.zeigen(self._zeit, self._dreht_mit)
        if not self._live:
            for spur in self._spuren.values():
                spur.bis(self._zeit / TAKT)
        self.zeitGeaendert.emit()

    @Slot(float)
    def setzeZeit(self, t):
        if not self._live and not self._video:
            self._zeit = min(max(0.0, t), self._dauer())
            self._zeigen()

    @Slot(int)
    def einzelbild(self, richtung):
        self._pause()
        self.setzeZeit((round(self._zeit * BILDRATE) + richtung) / BILDRATE)

    def _pause(self):
        if self._spielt:
            self._spielt = False
            self.ablaufGeaendert.emit()

    @Slot()
    def umschalten(self):
        """Start oder Pause. Am Ende beginnt die Fahrt von vorn."""
        if self._live or self._video or self._laeufe["A"] is None or self._rechnet:
            return
        if not self._spielt and self._zeit >= self._dauer() - 1e-6:
            self._zeit = 0.0
        self._spielt = not self._spielt
        self.ablaufGeaendert.emit()

    @Slot(float)
    def setzeTempo(self, tempo):
        self._tempo = min(1.0, max(0.1, tempo))
        self.ablaufGeaendert.emit()

    @Slot(bool)
    def setzeDrehtMit(self, an):
        self._dreht_mit = an
        self._zeigen()

    @Slot(float)
    def bild(self, dt):
        """Wird vor jedem Bildschirmbild aufgerufen. dt = Zeit seit dem letzten Bild in s."""
        self._guete_pruefen(dt)
        dt = min(dt, 0.05)
        if self._live:
            self._live_bild(dt)
        elif self._spielt:
            self._zeit += dt * self._tempo
            if self._zeit >= self._dauer():
                self._zeit = self._dauer()
                self._pause()
            self._zeigen()

    def _guete_pruefen(self, dt):
        """Ist der Computer zu langsam, fallen zuerst Schatten, dann die Kantenglättung weg."""
        self._bildzeit += (min(dt, 0.2) - self._bildzeit) * 0.03
        self._bildzahl += 1
        if self._bildzahl > 120 and self._bildzeit > 1 / 28 and self._guete > 0:
            self._guete -= 1
            self._bildzahl = 0
            self.exportGeaendert.emit()

    # --- Freies Fahren ---
    def _live_starten(self, auftrag):
        self._laeufe["A"] = lauf = Lauf(auftrag)
        self._b_weg()
        self._tasten = Tasten()
        self._live, self._spielt, self._rest, self._zeit, self._letzte_spur = True, False, 0.0, 0.0, 0.0
        self.autoA.setze_lauf(lauf)
        self._spur_laden("A")
        self._zeigen()
        self.melden("Pfeiltasten oder W A S D: fahren · Leertaste: Vollbremsung · R: zurücksetzen · Esc: beenden")
        self.fahrtGeaendert.emit()
        self.pylonenGeaendert.emit()
        self.ablaufGeaendert.emit()

    def _live_bild(self, dt):
        lauf = self._laeufe["A"]
        self._rest += dt
        vorher = int(np.isfinite(lauf.t_beruehrt).sum())
        while self._rest >= TAKT and not lauf.fertig:
            lauf.block(*self._tasten.eingaben(lauf.sim))
            self._rest -= TAKT
        if lauf.fertig or lauf.sim.t >= 600:
            self.liveBeenden()
            return
        # Gezeigt wird der Moment zwischen den letzten beiden Rechenzeilen, dann ruckelt nichts
        self._zeit = max(0.0, lauf.sim.t - TAKT + self._rest)
        self._zeigen()
        if int(np.isfinite(lauf.t_beruehrt).sum()) != vorher:
            self.pylonenGeaendert.emit()
        if lauf.sim.t - self._letzte_spur > 0.1:
            self._letzte_spur = lauf.sim.t
            self._spur_laden("A")
            self.diagrammAuffrischen.emit()

    @Slot()
    def liveBeenden(self):
        if not self._live:
            return
        lauf = self._laeufe["A"]
        lauf.beenden()
        self._live = False
        self._uebernehmen("A", lauf)
        self.melden("Freie Fahrt beendet. Sie lässt sich jetzt ansehen, speichern und als Fahrt B wiederholen.")
        self.ablaufGeaendert.emit()

    @Slot()
    def liveNeu(self):
        if self._live:
            gedrueckt = self._tasten.gedrueckt          # gehaltene Tasten gelten weiter
            self._live_starten(self._auftrag() if self._manoever == "frei" else self._laeufe["A"].auftrag)
            self._tasten.gedrueckt = gedrueckt

    def eventFilter(self, ziel, ereignis):
        """Fängt beim freien Fahren die Fahrtasten ab, egal welches Feld gerade aktiv ist."""
        if self._live:
            art = ereignis.type()
            if art in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
                unten, taste = art == QEvent.Type.KeyPress, ereignis.key()
                if taste in self.TASTEN:
                    if not ereignis.isAutoRepeat():
                        self._tasten.taste(self.TASTEN[taste], unten)
                    return True
                if unten and taste == Qt.Key.Key_R and not ereignis.isAutoRepeat():
                    self.liveNeu()
                    return True
                if unten and taste == Qt.Key.Key_Escape:
                    self.liveBeenden()
                    return True
            elif art == QEvent.Type.ShortcutOverride and ereignis.key() in self.TASTEN:
                ereignis.accept()
                return True
            elif art == QEvent.Type.FocusOut:
                self._tasten.gedrueckt.clear()
        return False

    # --- Diagramme ---
    @Slot(str, "QVariantList", "QVariantList", result="QVariantMap")
    def fuelleDiagramm(self, name, serien_a, serien_b):
        """Schreibt die Linien in die Diagrammserien und liefert die Achsen."""
        grenzen = []
        for welche, serien in (("A", serien_a), ("B", serien_b)):
            lauf = self._laeufe[welche]
            kurven = []
            if lauf is not None:
                kurven = diagramme.linien(name, lauf.daten if lauf.fertig else lauf.sim.daten(2000))
            for i, serie in enumerate(serien):
                if i < len(kurven):
                    x, y = kurven[i]
                    grenzen.append((x.min(), x.max(), y.min(), y.max()))
                    if name == "Reibungskreis":
                        x, y = x[::max(1, len(x) // 1500)], y[::max(1, len(y) // 1500)]
                    else:
                        x, y = diagramme.verdichten(x, y)
                    serie.replaceNp(np.ascontiguousarray(x, float), np.ascontiguousarray(y, float))
                else:
                    serie.clear()
        if not grenzen:
            return {}
        g = np.array(grenzen)
        if name == "Reibungskreis":
            r = max(1.0, float(np.abs(g).max()) * 1.05)
            r = float(np.ceil(r * 2) / 2)
            return {"x0": -r, "x1": r, "xs": 1.0, "y0": -r, "y1": r, "ys": 0.5, "xstellen": 0, "ystellen": 1}
        x0, x1, xs = diagramme.achse(float(g[:, 0].min()), max(float(g[:, 1].max()), float(g[:, 0].min()) + 1), 6)
        y0, y1, ys = diagramme.achse(min(0.0, float(g[:, 2].min())), max(0.0, float(g[:, 3].max())))
        stellen = lambda s: next((n for n in range(4) if abs(round(s, n) - s) < 1e-9), 3)
        return {"x0": float(g[:, 0].min()), "x1": float(g[:, 1].max()), "xs": xs, "xstellen": stellen(xs),
                "y0": y0, "y1": y1, "ys": ys, "ystellen": stellen(ys)}

    @Slot(str, result="QVariantList")
    def werteJetzt(self, name):
        """Werte von Fahrt A und B zum gezeigten Zeitpunkt, für die Legende."""
        return [[] if a.lauf is None else diagramme.wert_text(name, a.zeile(self._zeit)) for a in (self.autoA, self.autoB)]

    @Slot(result="QVariantList")
    def reibungspunkte(self):
        """Aktueller Punkt im Reibungskreis für A und B in g."""
        return [[] if a.lauf is None else [float(a.zeile(self._zeit)[SP["ay"]]) / 9.81, float(a.zeile(self._zeit)[SP["ax"]]) / 9.81]
                for a in (self.autoA, self.autoB)]

    # --- Speichern und Laden ---
    def _bereit(self):
        if self._laeufe["A"] is None or self._live or self._rechnet or self._video or self._png_pfad:
            self.melden("Bitte erst eine Fahrt berechnen und warten, bis alles fertig ist.", True)
            return False
        return True

    @Slot()
    def speichereCsv(self):
        if not self._bereit():
            return
        try:
            b = self._laeufe["B"]
            pfade = [speichere_messwerte(self._laeufe["A"], self.ordner, "_A" if b else "")]
            if b:
                pfade.append(speichere_messwerte(b, self.ordner, "_B"))
        except OSError as e:
            self.melden(f"Speichern nicht möglich: {e.strerror}. Bitte den Ordner prüfen: {self.ordner}", True)
            return
        self.melden("Gespeichert: " + " und ".join(p.name for p in pfade) + ", dazu die Einstellungen als JSON.")

    @Slot(QUrl)
    def ladeFahrt(self, url):
        """Wiederholt eine Fahrt aus einer gespeicherten JSON-Datei."""
        if self._live or self._video or self._rechnet:
            return
        try:
            pfad = Path(url.toLocalFile())
            if pfad.stat().st_size > 50_000_000:
                raise ValueError("Diese Datei ist zu groß.")
            auftrag = Auftrag.aus_json(pfad.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            self.melden("Die Datei konnte nicht gelesen werden.", True)
            return
        except ValueError as e:
            self.melden(str(e), True)
            return
        self._basisname = auftrag.fahrzeug
        self._fahrzeug = auftrag.bezeichnung if auftrag.bezeichnung in self._eigene else auftrag.fahrzeug
        self._regler = {**ausgangswerte(self._basis[auftrag.fahrzeug]), **auftrag.regler}
        self._links, self._rechts, self._abs = auftrag.links, auftrag.rechts, auftrag.abs_an
        self._manoever, self._lenkrad_auto = auftrag.manoever, False
        self._parameter[auftrag.manoever] = dict(auftrag.parameter)
        self.manoeverGeaendert.emit()
        self.einstellungGeaendert.emit()
        self._b_weg()
        self._rechnen("A", auftrag)

    @Slot(str)
    def bildSpeichern(self, was):
        """was: "Ansicht" oder "Diagramme". Das Bild liefert die Oberfläche."""
        if self._bereit():
            self._pause()
            try:
                pfad = freier_pfad(self._laeufe["A"].auftrag, (".png",), self.ordner, "_" + was)
            except OSError as e:
                self.melden(f"Speichern nicht möglich: {e.strerror}. Bitte den Ordner prüfen: {self.ordner}", True)
                return
            self._png_pfad = pfad.with_name(pfad.name + ".png")
            self.bildAnfordern.emit("png-" + was)

    @Slot(QImage)
    def nimmPng(self, bild):
        pfad, self._png_pfad = self._png_pfad, None
        if pfad is None:
            return
        ok = not bild.isNull() and bild.save(str(pfad))
        self.melden(f"Bild gespeichert: {pfad.name}" if ok else "Das Bild konnte nicht gespeichert werden.", not ok)

    @Slot()
    def videoStarten(self):
        if not self._bereit():
            return
        self._pause()
        try:
            pfad = freier_pfad(self._laeufe["A"].auftrag, (".mp4",), self.ordner)
        except OSError as e:
            self.melden(f"Speichern nicht möglich: {e.strerror}. Bitte den Ordner prüfen: {self.ordner}", True)
            return
        self._video_pfad = pfad.with_name(pfad.name + ".mp4")
        self._zeit_davor, self._bild_nr = self._zeit, 0
        self._bilder = max(1, round(self._dauer() / self._tempo * BILDRATE))
        self._video = VideoSchreiber(self._video_pfad, self)
        # Erst nach dem laufenden Ereignis weitermachen, sonst verschachteln sich die Aufrufe
        self._video.bereit.connect(self._naechstes_bild, Qt.ConnectionType.QueuedConnection)
        self._video.fertig.connect(self._video_fertig, Qt.ConnectionType.QueuedConnection)
        self._wartet_auf_bild = False
        self.exportGeaendert.emit()
        self.ablaufGeaendert.emit()
        self._naechstes_bild()

    def _naechstes_bild(self):
        if self._video is None or self._wartet_auf_bild:
            return
        if self._bild_nr >= self._bilder:
            self._wartet_auf_bild = True
            self._video.abschliessen()
            return
        self._wartet_auf_bild = True
        self._zeit = min(self._dauer(), self._bild_nr / BILDRATE * self._tempo)
        self._zeigen()
        self.bildAnfordern.emit("video")

    @Slot(QImage)
    def nimmVideobild(self, bild):
        if self._video is None:
            return
        if bild.isNull():
            self._video.abbrechen()
            self._video_fertig("Die Grafikkarte hat kein Bild geliefert.")
            return
        self._wartet_auf_bild = False
        self._bild_nr += 1
        self.exportGeaendert.emit()
        self._video.bild(bild)

    @Slot()
    def keinBild(self):
        """Die Oberfläche konnte kein Bild aufnehmen."""
        if self._video:
            self.nimmVideobild(QImage())
        else:
            self.nimmPng(QImage())

    @Slot()
    def videoAbbrechen(self):
        if self._video:
            self._video.abbrechen()
            self._video_fertig("Video abgebrochen.")

    def _video_fertig(self, fehler):
        if self._video is None:
            return
        self._video.deleteLater()
        self._video = None
        if fehler:
            # Das eigene, unvollständige Video wieder entfernen, sobald der Rekorder es losgelassen hat
            self._reste.append(self._video_pfad)
            QTimer.singleShot(300, self._reste_loeschen)
        self.melden(fehler or f"Video gespeichert: {self._video_pfad.name}", bool(fehler))
        self._zeit = self._zeit_davor
        self._zeigen()
        self.exportGeaendert.emit()
        self.ablaufGeaendert.emit()

    def _reste_loeschen(self):
        while self._reste:
            try:
                self._reste.pop().unlink(missing_ok=True)
            except OSError:
                pass                                    # noch in Benutzung: dann bleibt die Datei liegen

    @Slot()
    def aufraeumen(self):
        """Beim Beenden: laufenden Export abbrechen und keine halbe Datei zurücklassen."""
        self.videoAbbrechen()
        self._reste_loeschen()

    @Slot(QUrl)
    def setzeOrdner(self, url):
        self.ordner = Path(url.toLocalFile())
        self.exportGeaendert.emit()

    @Slot()
    def ordnerOeffnen(self):
        try:
            self.ordner.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            self.melden(f"Der Ordner ist nicht erreichbar: {e.strerror}", True)
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.ordner)))

    # --- Werte für die Szene ---
    def _szene(self):
        a = self._laeufe["A"]
        if a is None:
            return {"links": "trocken", "rechts": "trocken", "radius": 0.0, "art": "", "linien": [], "pylonen": []}
        linien, r = [], a.radius
        if a.art == "spurwechsel":
            for x0, x1, mitte, weite in strecke.gassen(a.fz.breite):
                linien += [[x0, mitte + s * weite / 2, x1, mitte + s * weite / 2] for s in (1, -1)]
        elif r:
            winkel = np.linspace(0, 2 * pi, 361)
            linien.append(np.stack([r * np.sin(winkel), r - r * np.cos(winkel)], 1).ravel().tolist())
        elif a.art == "bremsen":
            linien += [[-40.0 + 12 * i, 0.0, -34.0 + 12 * i, 0.0] for i in range(60)]
            x0 = a.par["tempo"] / 3.6
            linien.append([x0, -4.0, x0, 4.0])
        elif a.art == "sprung":
            linien += [[-40.0 + 12 * i, 0.0, -34.0 + 12 * i, 0.0] for i in range(8)]
        return {"links": a.auftrag.links, "rechts": a.auftrag.rechts, "radius": float(r), "art": a.art, "linien": linien,
                "pylonen": [[float(x), float(y)] for x, y in a.pylonen]}

    def _pylonen_zeiten(self):
        a = self._laeufe["A"]
        return [] if a is None else [float(t) if isfinite(t) else -1.0 for t in a.t_beruehrt]

    def _fahrt_text(self, welche):
        lauf = self._laeufe[welche]
        if lauf is None:
            return {}
        return {"kurz": lauf.auftrag.kurztext, "ergebnis": lauf.ergebnis if lauf.fertig else "Freies Fahren läuft",
                "manoever": lauf.auftrag.name_manoever}

    def _regler_liste(self):
        return [{"schluessel": k, "name": n, "einheit": e, "min": a, "max": b, "schritt": s, "stellen": z}
                for k, (n, e, a, b, s, z) in REGLER.items()]

    def _parameter_liste(self):
        return [{"schluessel": k, "name": n, "einheit": e, "min": a, "max": b, "schritt": s, "stellen": z}
                for k, (n, e, a, b, s, z, _) in MANOEVER[self._manoever][1].items()]

    A = Property(QObject, lambda s: s.autoA, constant=True)
    B = Property(QObject, lambda s: s.autoB, constant=True)
    fahrzeuge = Property("QStringList", lambda s: list(s._basis) + list(s._eigene), notify=einstellungGeaendert)
    fahrzeug = Property(str, lambda s: s._fahrzeug, notify=einstellungGeaendert)
    reglerListe = Property("QVariantList", _regler_liste, constant=True)
    reglerWerte = Property("QVariantMap", lambda s: dict(s._regler), notify=einstellungGeaendert)
    antriebe = Property("QStringList", lambda s: list(ANTRIEBE), constant=True)
    belaege = Property("QStringList", lambda s: list(FAKTOR), constant=True)
    links = Property(str, lambda s: s._links, notify=einstellungGeaendert)
    rechts = Property(str, lambda s: s._rechts, notify=einstellungGeaendert)
    manoeverNamen = Property("QStringList", lambda s: [m[0] for m in MANOEVER.values()], constant=True)
    manoeverNummer = Property(int, lambda s: list(MANOEVER).index(s._manoever), notify=manoeverGeaendert)
    manoever = Property(str, lambda s: s._manoever, notify=manoeverGeaendert)
    hatAbs = Property(bool, lambda s: MANOEVER[s._manoever][2], notify=manoeverGeaendert)
    parameterListe = Property("QVariantList", _parameter_liste, notify=manoeverGeaendert)
    parameterWerte = Property("QVariantMap", lambda s: dict(s._parameter[s._manoever]), notify=einstellungGeaendert)
    absAn = Property(bool, lambda s: s._abs, notify=einstellungGeaendert)
    lenkradAuto = Property(bool, lambda s: s._lenkrad_auto, notify=einstellungGeaendert)
    zeit = Property(float, lambda s: s._zeit, notify=zeitGeaendert)
    dauer = Property(float, _dauer, notify=zeitGeaendert)
    spielt = Property(bool, lambda s: s._spielt, notify=ablaufGeaendert)
    live = Property(bool, lambda s: s._live, notify=ablaufGeaendert)
    rechnet = Property(bool, lambda s: s._rechnet is not None, notify=ablaufGeaendert)
    tempo = Property(float, lambda s: s._tempo, notify=ablaufGeaendert)
    meldung = Property(str, lambda s: s._meldung, notify=meldungGeaendert)
    fehler = Property(bool, lambda s: s._fehler, notify=meldungGeaendert)
    groessen = Property("QStringList", lambda s: list(diagramme.GROESSEN), constant=True)
    einheiten = Property("QVariantMap", lambda s: {k: v[0] for k, v in diagramme.GROESSEN.items()}, constant=True)
    radnamen = Property("QStringList", lambda s: list(diagramme.RADNAMEN), constant=True)
    kameraNamen = Property("QStringList", lambda s: list(kamera.NAMEN), constant=True)
    szene = Property("QVariantMap", _szene, notify=fahrtGeaendert)
    pylonenZeiten = Property("QVariantList", _pylonen_zeiten, notify=pylonenGeaendert)
    fahrtA = Property("QVariantMap", lambda s: s._fahrt_text("A"), notify=fahrtGeaendert)
    fahrtB = Property("QVariantMap", lambda s: s._fahrt_text("B"), notify=fahrtGeaendert)
    guete = Property(int, lambda s: s._guete, notify=exportGeaendert)
    exportiert = Property(bool, lambda s: s._video is not None, notify=exportGeaendert)
    exportAnteil = Property(float, lambda s: s._bild_nr / max(1, s._bilder), notify=exportGeaendert)
    ordnerName = Property(str, lambda s: str(s.ordner), notify=exportGeaendert)
