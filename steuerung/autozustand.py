"""AutoZustand: ein Auto zum gezeigten Zeitpunkt."""
from math import degrees

from modell import Aufzeichnung
from modell.einheiten import schwimmwinkel, tempo_kmh

from .bildzustand import Autolage


class AutoZustand:
    """Liest die Messwerte einer Fahrt und rechnet sie für die Anzeige um. Winkel in Grad."""

    def __init__(self):
        self.lauf = None
        self._zeile = None
        self.x = self.y = self.z = self.wank = self.nick = self.gier = self.gier_weich = 0.0
        self.zuschauerplatz = (0.0, -12.0)
        self.lage = None                 # Autolage für die 3D-Szene

    @property
    def fahrzeug(self):
        return self.lauf.fahrzeug

    def setzeLauf(self, lauf):
        """Diese Fahrt zeigen. None = kein Auto."""
        self.lauf, self._zeile, self.lage = lauf, None, None
        if lauf is not None:
            self.zuschauerplatz = lauf.manoever.zuschauerplatz()

    def zeigen(self, zeit):
        """Stellt das Auto auf die Lage zu dieser Zeit."""
        if self.lauf is None:
            return
        self._zeile = self.lauf.aufzeichnung.zeile_bei(zeit)
        w, fz = Aufzeichnung.als_woerter(self._zeile), self.fahrzeug
        self.x, self.y, self.z = w["x"], w["y"], w["z"]
        self.wank, self.nick, self.gier = degrees(w["wank"]), degrees(w["nick"]), degrees(w["gier"])
        self.gier_weich = degrees(w["gier_kamera"])
        a, b, s = fz.sp_laengs, fz.sp_laengs - fz.radstand, fz.spurweite / 2
        raeder = zip(((a, s), (a, -s), (b, s), (b, -s)), w["hub"], w["drehung"], w["last"], w["laengs"], w["seite"], w["lage"])
        self.lage = Autolage(
            (self.x, self.y, self.z, self.wank, self.nick, self.gier, degrees(w["lenkrad"]) / fz.lenkuebersetzung,
             float(tempo_kmh(w["u"], w["v"])), schwimmwinkel(w["u"], w["v"])),
            tuple((*ort, hub, degrees(drehung) % 360, last, laengs, seite, lage)
                  for ort, hub, drehung, last, laengs, seite, lage in raeder))

    @property
    def messwerte(self):
        """Aufzeichnung mit genau der gezeigten Zeile, für die Legenden der Diagramme. None = kein Auto."""
        return None if self._zeile is None else Aufzeichnung.aus_zeilen([self._zeile])
