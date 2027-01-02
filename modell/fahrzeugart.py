# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Fahrzeugart: was alle Pkw, alle Transporter, alle Lkw und alle Traktoren gemeinsam haben."""
from dataclasses import dataclass, replace
from math import radians


@dataclass(frozen=True)
class Fahrzeugart:
    """Unveränderlich. Die Arten unterscheiden sich nur in Zahlen und Namen (Entscheidung E28)."""
    name: str
    benennung: str              # so heißt das Fahrzeug in Sätzen: „das Auto“
    # Bremse und Antrieb
    bremskraft: float           # größte Bremskraft in Vielfachen des Gewichts
    bremsaufbau: float          # Zeit bis zur vollen Bremskraft in s
    bremse_vorn: float | None   # fester Anteil vorn, None = nach der Achslast beim Bremsen
    zugkraft: float             # größte Zugkraft eines Verbrenners in Vielfachen des Gewichts
    abs_verstaerkung: float
    # Reifen und Lenkung
    einlauf_laengs: float       # Einlauflänge des Reifens in m
    einlauf_quer: float
    v_einlauf: float            # mit mindestens diesem Tempo läuft der Reifen ein, in m/s
    rollwiderstand: float
    lenkwinkel: float           # größter Winkel der Vorderräder in rad
    # Freies Fahren mit Tasten: so viel Querbeschleunigung in m/s² und Winkel in rad lässt die Lenkung zu
    querbeschleunigung: float
    lenkzugabe: float
    # Manöver
    streckenfaktor: float       # Länge der Spurwechselstrecke im Vergleich zu ISO 3888-2
    fahrer: tuple               # sieben Zahlen, siehe `Spurwechselfahrer`
    lenksprung: float           # Startwert: Querbeschleunigung in m/s²
    startwerte: dict            # Schlüssel des Manövers -> abweichende Startwerte
    grenzen: dict               # Schlüssel des Reglers -> (kleinster, größter Wert)
    antrieb_waehlbar: bool      # Darf der Nutzer die angetriebenen Räder wählen?
    # Nur bei Traktoren anders
    raupe: bool = False         # Fährt es auf Gummibändern?
    haelt_tempo: bool = False   # Hält es beim Spurwechsel sein Tempo, statt zu rollen?
    mit_abs: bool = True        # Ist das ABS beim Start an?
    ohne_regler: tuple = ()     # Schlüssel der Regler, die entfallen

    @property
    def satzanfang(self):
        """„Das Auto“."""
        return self.benennung[0].upper() + self.benennung[1:]

    @property
    def fuerwort(self):
        """„Es“ für das Auto, „Er“ für alle anderen. Steht am Satzanfang."""
        return "Es" if self.benennung.startswith("das ") else "Er"


FAHRZEUGARTEN = {
    "pkw": Fahrzeugart(
        "Pkw", "das Auto", bremskraft=1.5, bremsaufbau=0.15, bremse_vorn=0.70, zugkraft=0.5, abs_verstaerkung=1.5e4,
        einlauf_laengs=0.15, einlauf_quer=0.50, v_einlauf=2.0, rollwiderstand=0.011, lenkwinkel=radians(35),
        querbeschleunigung=14.0, lenkzugabe=radians(4), streckenfaktor=1.0,
        fahrer=(0.143, 1.12, 1.001, 5.872, 0.052, 0.816, 12.511), lenksprung=4.0, startwerte={},
        grenzen={"masse": (800, 3000), "sp_laengs": (35, 65), "sp_hoehe": (0.40, 1.00), "reibwert": (0.7, 1.2)},
        antrieb_waehlbar=True),
    "transporter": Fahrzeugart(
        "Transporter", "der Transporter", bremskraft=1.3, bremsaufbau=0.2, bremse_vorn=None, zugkraft=0.45,
        abs_verstaerkung=2.5e4, einlauf_laengs=0.15, einlauf_quer=0.55, v_einlauf=3.0, rollwiderstand=0.011,
        lenkwinkel=radians(35), querbeschleunigung=6.0, lenkzugabe=radians(2), streckenfaktor=1.0,
        fahrer=(0.19, 2.63, 0.994, 2.63, 0.019, 1.237, 16.769), lenksprung=3.0, startwerte={},
        grenzen={"sp_laengs": (35, 70), "sp_hoehe": (0.60, 1.40), "reibwert": (0.7, 1.2)}, antrieb_waehlbar=True),
    "lkw": Fahrzeugart(
        "Lkw", "der Lkw", bremskraft=1.0, bremsaufbau=0.4, bremse_vorn=None, zugkraft=0.35, abs_verstaerkung=1.0e5,
        einlauf_laengs=0.25, einlauf_quer=0.80, v_einlauf=5.0, rollwiderstand=0.006, lenkwinkel=radians(45),
        querbeschleunigung=3.0, lenkzugabe=radians(1), streckenfaktor=2.5,
        fahrer=(0.249, 0.177, 0.111, 5.25, 0.004, 0.29, 14.915), lenksprung=2.0,
        startwerte={"bremsen": {"tempo": 80.0}, "kurve": {"tempo": 50.0}},
        grenzen={"sp_laengs": (40, 75), "sp_hoehe": (0.80, 2.50), "reibwert": (0.5, 1.0)}, antrieb_waehlbar=False),
    "traktor": Fahrzeugart(
        "Traktor", "der Traktor", bremskraft=0.65, bremsaufbau=0.3, bremse_vorn=None, zugkraft=0.20, abs_verstaerkung=1.0e5,
        einlauf_laengs=0.40, einlauf_quer=0.90, v_einlauf=5.0, rollwiderstand=0.018, lenkwinkel=radians(50),
        querbeschleunigung=4.0, lenkzugabe=radians(1), streckenfaktor=2.0,
        fahrer=(0.19, 2.63, 0.994, 2.63, 0.019, 1.237, 16.769), lenksprung=2.0,
        startwerte={"kreis": {"radius": 30.0}, "sprung": {"tempo": 40.0}, "spurwechsel": {"tempo": 40.0},
                    "bremsen": {"tempo": 40.0}, "kurve": {"radius": 30.0, "tempo": 30.0}},
        grenzen={"sp_laengs": (40, 75), "sp_hoehe": (0.60, 2.00), "reibwert": (0.5, 1.0)}, antrieb_waehlbar=False,
        haelt_tempo=True, mit_abs=False, ohne_regler=("feder_h", "daempf_h", "stabi_h")),      # hinten federn nur die Reifen
}
# Der Raupentraktor ist ein Traktor mit anderem Laufwerk
FAHRZEUGARTEN["raupe"] = replace(
    FAHRZEUGARTEN["traktor"], name="Raupentraktor", benennung="der Raupentraktor", raupe=True, einlauf_quer=0.60,
    rollwiderstand=0.03, querbeschleunigung=3.0, grenzen=FAHRZEUGARTEN["traktor"].grenzen | {"sp_laengs": (30, 70)},
    ohne_regler=("feder_h", "daempf_h", "stabi_v", "stabi_h"))
