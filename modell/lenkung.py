"""Lenkung: führt das Lenkrad nach."""
from math import radians


class Lenkung:
    """Das Lenkrad dreht sich höchstens mit 600 Grad pro Sekunde."""
    RATE = radians(600)
    GROESSTER_WINKEL = radians(35)      # am Vorderrad

    def __init__(self, uebersetzung, radwinkel, schritt):
        self._uebersetzung, self._weg = uebersetzung, self.RATE * schritt
        self._grenze = self.GROESSTER_WINKEL * uebersetzung
        self.lenkrad = radwinkel * uebersetzung

    def nachfuehren(self, ziel):
        """Dreht das Lenkrad einen Schritt weiter. Ergebnis: Winkel der Vorderräder in rad."""
        ziel = max(-self._grenze, min(self._grenze, ziel))
        self.lenkrad += max(-self._weg, min(self._weg, ziel - self.lenkrad))
        return self.lenkrad / self._uebersetzung
