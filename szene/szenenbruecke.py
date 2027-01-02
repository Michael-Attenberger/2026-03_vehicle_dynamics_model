# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""SzenenBruecke: die einzige Stelle, an der Werte der Steuerung in Qt-Eigenschaften übersetzt werden."""
from dataclasses import asdict
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot

from steuerung import Gestaltung, Instrumentenwerte, Zeigerskala

from .fahrzeugform import Fahrzeugform
from .raupenband import Raupenband


class AutoBruecke(QObject):
    """Ein Auto für QML."""
    geaendert = Signal()
    fahrzeugGeaendert = Signal()
    KEIN_RAD = (0.0,) * 8

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self.fahrzeug = None
        self._werte, self._raeder, self._masse = [0.0] * 9, [], self._miss(None)
        self._baender = [0.0, 0.0]
        self._instrumente = self._anzeige(Instrumentenwerte(0.0, 0.0, "0", "", Zeigerskala("", 0.0, 1.0, 1.0), "", ()))

    def setzeFahrzeug(self, fahrzeug):
        self.fahrzeug, self._masse = fahrzeug, self._miss(fahrzeug)
        # Gleich so viele Räder wie das neue Fahrzeug, die Lage kommt erst danach
        self._raeder = [] if fahrzeug is None else [list(self.KEIN_RAD) for _ in fahrzeug.radorte]
        self.fahrzeugGeaendert.emit()

    def setzeLage(self, lage):
        if lage is not None:
            self._werte, self._raeder = list(lage.werte), [list(rad) for rad in lage.raeder]
            self._baender = list(lage.baender) or [0.0, 0.0]
            self._instrumente = self._anzeige(lage.instrumente)
            self.geaendert.emit()

    @staticmethod
    def _anzeige(w):
        """`Instrumentenwerte` als Wörterbuch für QML."""
        skala = w.skala
        return {"tempo": w.tempo, "zweiter": w.zweiter, "text": w.text, "zusatz": w.zusatz, "titel": w.titel,
                "zeilen": [list(z) for z in w.zeilen], "einheit": skala.einheit, "von": skala.von, "bis": skala.bis,
                "strich": skala.strich, "teiler": skala.teiler, "rotAb": skala.rot_ab, "gruenBis": skala.gruen_bis,
                "tachoBis": w.tacho.bis, "tachoStrich": w.tacho.strich}

    @classmethod
    def _miss(cls, fz):
        """Alles, was sich während der Fahrt nicht ändert, Längen in m."""
        if fz is None:
            return {"raeder": [], "leuchten": []}
        form, achse = Fahrzeugform.fuer(fz), fz.momentanpolachse
        front, heck = form().enden(fz)
        linie = achse.linie(fz.sp_laengs - front, fz.sp_laengs - heck)
        return {"momentanpolachse": [[fz.sp_laengs - ort, hoehe] for ort, hoehe in linie],
                "drehpunkt": achse.hoehe(fz.sp_laengs),       # unter dem Schwerpunkt, um ihn wankt der Aufbau
                "schwerpunkt": fz.sp_hoehe, "raupe": fz.art.raupe, "spur": fz.achsen[0].spurweite,
                # Ohne Federn bleibt die Hinterachse beim Nicken auf ihrer Höhe. So weit liegt sie hinter dem Schwerpunkt.
                "nickpunkt": fz.radstand - fz.sp_laengs if cls._starr(fz) else 0.0,
                # So weit reichen die Pfeile von Fahrzeugachse und Fahrtrichtung vor den Schwerpunkt
                "richtung": max(4.6, fz.mitte_vor_schwerpunkt + fz.laenge / 2 + 2.2),
                "lenkuebersetzung": fz.lenkuebersetzung, "lenkrad": list(form.lenkrad(fz)),
                "leuchten": [[float(wert) for wert in leuchte] for leuchte in form.leuchten(fz)],
                "raeder": cls._miss_raeder(fz)}

    @staticmethod
    def _starr(fz):
        """Federn hinten nur die Reifen?"""
        return "feder_h" in fz.art.ohne_regler

    @classmethod
    def _miss_raeder(cls, fz):
        """Je Rad: wie es aussieht und wie hoch seine Mitte liegt. Im Gummiband stecken verschieden große Rollen."""
        raupe, traktor = fz.art.raupe, cls._starr(fz)
        radien, band = Raupenband.rollen(fz) if raupe else ([achse.radius for achse in fz.achsen], 0.0)
        return [{"nummer": 2 * i + seite, "lenkt": achse.lenkanteil, "zwilling": achse.zwilling, "radius": float(radius),
                 "breite": 0.75 * achse.reifenbreite if raupe else achse.reifenbreite or max(0.21, 0.58 * achse.radius),
                 "hoehe": float(radius + band), "imBand": raupe, "stollen": traktor and not raupe,
                 "amAufbau": traktor and not raupe and not achse.vorn}
                for i, (achse, radius) in enumerate(zip(fz.achsen, radien)) for seite in (0, 1)]

    werte = Property("QVariantList", lambda s: s._werte, notify=geaendert)
    raeder = Property("QVariantList", lambda s: s._raeder, notify=geaendert)
    baender = Property("QVariantList", lambda s: s._baender, notify=geaendert)
    instrumente = Property("QVariantMap", lambda s: s._instrumente, notify=geaendert)
    masse = Property("QVariantMap", lambda s: s._masse, notify=fahrzeugGeaendert)
    da = Property(bool, lambda s: s.fahrzeug is not None, notify=fahrzeugGeaendert)


class SzenenBruecke(QObject):
    """Nimmt einen `Bildzustand` und stellt ihn der 3D-Szene in QML als `szenenBruecke` bereit."""
    buehneGeaendert = Signal()
    lageGeaendert = Signal()
    anzeigeGeaendert = Signal()
    pylonenGeaendert = Signal()
    gueteGeaendert = Signal()
    QML = Path(__file__).resolve().parent / "qml"
    SPURFARBEN = ((0.10, 0.36, 0.72, 0.75), (0.80, 0.36, 0.10, 0.75))       # Fahrt A und B, auf der Straße gut zu sehen

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._autos = (AutoBruecke(self), AutoBruecke(self))
        self._zustand = None
        self._buehne, self._kameras, self._umgefallen, self._anzeige = {}, [], [], (True, True, True, 1, True, False, False)
        self._spuren = {}
        self._guete, self._bildzeit, self._bilder = 2, 1 / 60, 0

    def einrichten(self, engine):
        """Macht die 3D-Szene als QML-Modul `Fahrszene` verfügbar."""
        engine.addImportPath(str(self.QML))
        engine.rootContext().setContextProperty("szenenBruecke", self)
        engine.rootContext().setContextProperty("gestaltung", {
            "hell": self._farben(Gestaltung.HELL), "dunkel": self._farben(Gestaltung.DUNKEL),
            "schrift": [Gestaltung.SCHRIFT_KLEIN, Gestaltung.SCHRIFT, Gestaltung.SCHRIFT_GROSS]})

    @staticmethod
    def _farben(farben):
        return {k: list(w) if isinstance(w, tuple) else w for k, w in asdict(farben).items()}

    def setzen(self, zustand):
        """Zeigt diesen Zeitpunkt."""
        alt, self._zustand = self._zustand, zustand
        if zustand is alt:
            return
        if alt is None or zustand.buehne is not alt.buehne:
            self._neue_buehne(zustand.buehne)
        for i, auto in enumerate(self._autos):
            auto.setzeLage(zustand.autos[i])
        for i, daten in enumerate(zustand.spuren):
            if alt is None or daten is not alt.spuren[i]:
                self._lade_spur(i)
            if i in self._spuren:
                self._spuren[i].bis(zustand.spur_bis)
        if list(zustand.umgefallen) != self._umgefallen:
            self._umgefallen = list(zustand.umgefallen)
            self.pylonenGeaendert.emit()
        anzeige = (zustand.kraefte, zustand.schwimmwinkel, zustand.spur, zustand.verstaerkung, zustand.instrumente,
                   zustand.bordcomputer, zustand.momentanpolachse)
        if anzeige != self._anzeige:
            self._anzeige = anzeige
            self.anzeigeGeaendert.emit()
        self._kameras = [{"name": k.name, "stellung": list(k.stellung), "pfeile": k.pfeile} for k in zustand.kameras]
        self.lageGeaendert.emit()

    def _neue_buehne(self, b):
        self._buehne = {"links": b.links, "rechts": b.rechts, "radius": float(b.radius), "fahrbahn": b.fahrbahn,
                        "linien": [list(linie) for linie in b.linien], "pylonen": [list(p) for p in b.pylonen],
                        "kraftJeMeter": b.kraft_je_meter, "radnamen": list(b.radnamen)}
        for auto, fahrzeug in zip(self._autos, b.fahrzeuge):
            if fahrzeug is not auto.fahrzeug:
                auto.setzeFahrzeug(fahrzeug)
        self.buehneGeaendert.emit()

    @Slot(QObject, int)
    def meldeSpur(self, spur, nummer):
        """Die Szene stellt hier ihre 3D-Spur vor."""
        self._spuren[nummer] = spur
        self._lade_spur(nummer)

    def _lade_spur(self, nummer):
        if nummer in self._spuren and self._zustand is not None:
            self._spuren[nummer].laden(self._zustand.spuren[nummer], self.SPURFARBEN[nummer])

    # --- Güte ---
    def melde_bildzeit(self, dt):
        """Ist der Computer zu langsam, fallen zuerst Schatten, dann die Kantenglättung weg."""
        self._bildzeit += (min(dt, 0.2) - self._bildzeit) * 0.03
        self._bilder += 1
        if self._bilder > 120 and self._bildzeit > 1 / 28 and self._guete > 0:
            self.setzeGuete(self._guete - 1)

    def setzeGuete(self, guete):
        """2 = alles, 1 = ohne Schatten, 0 = auch ohne Kantenglättung."""
        if guete != self._guete:
            self._guete, self._bilder = guete, 0
            self.gueteGeaendert.emit()

    A = Property(QObject, lambda s: s._autos[0], constant=True)
    B = Property(QObject, lambda s: s._autos[1], constant=True)
    buehne = Property("QVariantMap", lambda s: s._buehne, notify=buehneGeaendert)
    kameras = Property("QVariantList", lambda s: s._kameras, notify=lageGeaendert)
    umgefallen = Property("QVariantList", lambda s: s._umgefallen, notify=pylonenGeaendert)
    kraefte = Property(bool, lambda s: s._anzeige[0], notify=anzeigeGeaendert)
    schwimmwinkel = Property(bool, lambda s: s._anzeige[1], notify=anzeigeGeaendert)
    spur = Property(bool, lambda s: s._anzeige[2], notify=anzeigeGeaendert)
    verstaerkung = Property(int, lambda s: s._anzeige[3], notify=anzeigeGeaendert)
    instrumente = Property(bool, lambda s: s._anzeige[4], notify=anzeigeGeaendert)
    bordcomputer = Property(bool, lambda s: s._anzeige[5], notify=anzeigeGeaendert)
    momentanpolachse = Property(bool, lambda s: s._anzeige[6], notify=anzeigeGeaendert)
    guete = Property(int, lambda s: s._guete, notify=gueteGeaendert)
