# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Wiedergabe: welcher Zeitpunkt zu sehen ist."""
from .autozustand import AutoZustand
from .bildzustand import Bildzustand, Buehne, Spurdaten
from .gestaltung import Gestaltung
from .messgroesse import MESSGROESSEN


class Wiedergabe:
    """Spielt die Fahrten A und B ab. Alle Bilder und Diagramme zeigen denselben Zeitpunkt."""
    BILDRATE = 30                # Einzelbilder und Video, in Bildern je Sekunde
    JE_SEKUNDE = 100             # Zeilen der Aufzeichnung

    def __init__(self, anzeige, geaendert):
        self._anzeige, self._geaendert = anzeige, geaendert
        self.a, self.b = AutoZustand("A"), AutoZustand("B")
        self.zeit, self.tempo = 0.0, 1.0
        self.spielt = self.live = False
        self._buehne, self._spuren = Buehne(), (None, None)
        self._bild, self._bildstand = None, None

    # --- Fahrten ---
    def zeigeFahrten(self, a, b, live=False):
        """Andere Fahrten zeigen, von Anfang an. Bei `live` wächst Fahrt A noch."""
        self.live, self.spielt = live, False
        self.a.setzeLauf(a)
        self.b.setzeLauf(b)
        fahrzeuge = [lauf.fahrzeug for lauf in (a, b) if lauf]
        if fahrzeuge:
            self.a.bildmass = max(fz.laenge for fz in fahrzeuge), max(fz.hoehe for fz in fahrzeuge)
        self._spuren = tuple(None if lauf is None or live else Spurdaten.aus(lauf.aufzeichnung, lauf.fahrzeug)
                             for lauf in (a, b))
        if a is not None:
            bahn, strecke = a.fahrbahn, a.strecke
            self._buehne = Buehne(bahn.links, bahn.rechts, bahn.radius, strecke.linien,
                                  tuple(map(tuple, strecke.pylonen.tolist())),
                                  (a.fahrzeug, None if b is None else b.fahrzeug), bahn.text,
                                  tuple(Gestaltung.RADNAMEN.get(rad, rad) for rad in a.aufzeichnung.radnamen))
        self._stelle(0.0)

    def frischeSpurAuf(self):
        """Live: Die Spur der letzten 30 s neu aufbauen."""
        lauf = self.a.lauf
        self._spuren = (Spurdaten.aus(lauf.aufzeichnung.ausschnitt(30 * self.JE_SEKUNDE), lauf.fahrzeug), None)

    @property
    def dauer(self):
        """Länge der längeren Fahrt in s."""
        return max((auto.lauf.dauer for auto in (self.a, self.b) if auto.lauf), default=0.0)

    # --- Zeit ---
    def _stelle(self, zeit):
        self.zeit = zeit
        self.a.zeigen(zeit)
        self.b.zeigen(zeit)
        self._bild = None
        self._geaendert.ausloesen("zeit")

    def setzeZeit(self, t):
        """Springt zu einem Zeitpunkt."""
        if not self.live:
            self._stelle(min(max(0.0, t), self.dauer))

    def zeigeLive(self, t):
        """Live: der Moment zwischen den letzten beiden Rechenzeilen."""
        self._stelle(t)

    def einzelbild(self, richtung):
        """Ein Bild vor (1) oder zurück (-1)."""
        self.anhalten()
        self.setzeZeit((round(self.zeit * self.BILDRATE) + richtung) / self.BILDRATE)

    def anhalten(self):
        if self.spielt:
            self.spielt = False
            self._geaendert.ausloesen("ablauf")

    def umschalten(self):
        """Start oder Pause. Am Ende beginnt die Fahrt von vorn."""
        if self.live or self.a.lauf is None:
            return
        if not self.spielt and self.zeit >= self.dauer - 1e-6:
            self.zeit = 0.0
        self.spielt = not self.spielt
        self._geaendert.ausloesen("ablauf")

    def setzeTempo(self, tempo):
        """Wiedergabe von 0,1-fach bis 1-fach."""
        self.tempo = min(1.0, max(0.1, tempo))
        self._geaendert.ausloesen("ablauf")

    # --- Bild ---
    def bild(self, dt):
        """Geht um `dt` Sekunden weiter, wenn die Wiedergabe läuft. Ergebnis: der neue `Bildzustand`."""
        if self.spielt:
            zeit = self.zeit + min(dt, 0.05) * self.tempo
            self._stelle(min(zeit, self.dauer))
            if zeit >= self.dauer:
                self.anhalten()
        return self.zustand

    @property
    def zustand(self):
        """`Bildzustand` des gezeigten Zeitpunkts. Dasselbe Objekt, solange sich nichts ändert."""
        anzeige = self._anzeige
        if self._bild is None or self._bildstand != anzeige.stand:
            lauf = self.a.lauf
            self._bild = Bildzustand(
                self.zeit, (self.a.lage, self.b.lage), anzeige.bilder(self.a) if lauf else (),
                tuple((lauf.strecke.beruehrt_um <= self.zeit).tolist()) if lauf else (),
                None if self.live else self.zeit * self.JE_SEKUNDE,
                anzeige.kraefte, anzeige.schwimmwinkel, anzeige.spur, anzeige.verstaerkung, anzeige.instrumente,
                anzeige.bordcomputer, anzeige.momentanpolachse, self._buehne, self._spuren)
            self._bildstand = anzeige.stand
        return self._bild

    def ablesen(self, groesse):
        """Werte beider Fahrten zum gezeigten Zeitpunkt, eine `Ablesung`."""
        return MESSGROESSEN[groesse].ablesen((self.a.messwerte, self.b.messwerte))
