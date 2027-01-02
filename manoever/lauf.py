# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Lauf: rechnet einen Auftrag."""
from modell import Simulation
from modell.einheiten import zahl_text


class Lauf:
    """Rechnet in kleinen Stücken, damit die Oberfläche flüssig bleibt. Welches Manöver es ist, muss er nicht wissen."""
    KIPPT = "kippt"

    def __init__(self, auftrag):
        auftrag.pruefen()
        self.auftrag = auftrag
        self.fahrzeug, self.fahrbahn = auftrag.baue_fahrzeug(), auftrag.baue_fahrbahn()
        self.manoever = auftrag.baue_manoever()
        start = self.manoever.start(self.fahrzeug, self.fahrbahn)
        self.sim = Simulation(self.fahrzeug, self.fahrbahn, start, auftrag.abs_an)
        self.fertig = False
        self.grund = ""              # warum die Fahrt zu Ende ist
        self.ergebnis = ""           # in Worten

    @property
    def aufzeichnung(self):
        return self.sim.aufzeichnung

    @property
    def strecke(self):
        return self.manoever.strecke

    @property
    def dauer(self):
        """Länge der Fahrt in s."""
        return self.sim.t

    def weiter(self, schritte):
        """Rechnet höchstens `schritte` Millisekunden weiter."""
        sim, eingaben = self.sim, self.manoever.eingaben
        for _ in range(schritte):
            if self.fertig:
                return
            befehl = None if sim.gekippt else eingaben(sim)
            if befehl is None:
                self.beenden()
                return
            sim.schritt(befehl)

    def bis_ende(self):
        while not self.fertig:
            self.weiter(1000)
        return self

    def block(self, eingaben):
        """Freies Fahren live: 0,01 s mit festen Eingaben. Der Auftrag merkt sie sich."""
        self.auftrag.eingaben.append(eingaben)
        for _ in range(self.sim.JE_ZEILE):
            self.sim.schritt(eingaben)
        self.strecke.pruefe_jetzt(self.sim)
        if self.sim.gekippt:
            self.beenden()

    def beenden(self):
        """Schließt die Fahrt ab und wertet sie aus."""
        if self.fertig:
            return
        self.fertig = True
        self.strecke.beruehrungen(self.fahrzeug, self.aufzeichnung)
        self.ergebnis = self.manoever.ergebnis(self.aufzeichnung)
        self.grund = self.manoever.grund
        if self.sim.gekippt:
            self.grund = self.KIPPT
            self.ergebnis = (f"{self.manoever.satzanfang} kippt nach {zahl_text(self.sim.t, 1)} s, die Berechnung stoppt "
                             f"hier. {self.ergebnis}")
