# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""LiveFahrt: freies Fahren mit der Tastatur."""
from manoever import Lauf, Tasten

from .gestaltung import Gestaltung


class LiveFahrt:
    """Rechnet im Takt der Uhr und macht aus gedrückten Tasten Lenkrad, Gas und Bremse."""
    LAENGSTENS = 600.0           # in s
    AUFFRISCHEN = 0.1            # so oft werden Spur und Diagramme neu gezeichnet, in s

    def __init__(self, fahrten, wiedergabe, melden, geaendert):
        self._fahrten, self._wiedergabe = fahrten, wiedergabe
        self._melden, self._geaendert = melden, geaendert
        self._tasten = Tasten()
        self._lauf = None
        self._rest = self._aufgefrischt = 0.0

    @property
    def laeuft(self):
        return self._lauf is not None

    def starten(self, auftrag):
        """Stellt ein neues Auto auf den Übungsplatz."""
        self._lauf = Lauf(auftrag)
        self._tasten.neues_auto()
        self._rest = self._aufgefrischt = 0.0
        self._fahrten.uebernimm("A", self._lauf, live=True)
        self._melden(Gestaltung.TEXT_LIVE)
        self._geaendert.ausloesen("ablauf")

    def neu(self):
        """Setzt das Auto zurück. Gehaltene Tasten gelten weiter."""
        if self.laeuft:
            auftrag = self._lauf.auftrag
            auftrag.eingaben = []
            self.starten(auftrag)

    def taste(self, name, unten):
        """Fahrtaste gedrückt oder losgelassen: links, rechts, gas, bremse oder voll."""
        if self.laeuft:
            self._tasten.taste(name, unten)

    def loslassen(self):
        """Alle Tasten los, zum Beispiel wenn das Fenster nicht mehr vorn ist."""
        self._tasten.loslassen()

    def bild(self, dt):
        """Rechnet `dt` Sekunden weiter. Ergebnis: der neue `Bildzustand`."""
        lauf, takt = self._lauf, Tasten.TAKT
        self._rest += min(dt, 0.05)
        while self._rest >= takt and not lauf.fertig:
            lauf.block(self._tasten.eingaben(lauf.sim))
            self._rest -= takt
        if lauf.fertig or lauf.dauer >= self.LAENGSTENS:
            self.beenden()
            return self._wiedergabe.zustand
        if lauf.dauer - self._aufgefrischt >= self.AUFFRISCHEN:
            self._aufgefrischt = lauf.dauer
            self._wiedergabe.frischeSpurAuf()
            self._geaendert.ausloesen("diagramm")
        # Gezeigt wird der Moment zwischen den letzten beiden Rechenzeilen, dann ruckelt nichts
        self._wiedergabe.zeigeLive(max(0.0, lauf.dauer - takt + self._rest))
        return self._wiedergabe.zustand

    def beenden(self):
        """Macht aus der freien Fahrt eine Fahrt A zum Ansehen und Speichern."""
        if not self.laeuft:
            return
        lauf, self._lauf = self._lauf, None
        lauf.beenden()
        self._tasten.loslassen()
        self._fahrten.uebernimm("A", lauf)
        self._melden("Freie Fahrt beendet. Sie lässt sich jetzt ansehen, speichern und als Fahrt B wiederholen.")
        self._geaendert.ausloesen("ablauf")
