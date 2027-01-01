"""Antrieb: verteilt das Motormoment auf die Räder."""
from .einheiten import G


class Antrieb:
    """Motor mit begrenzter Leistung. Drehen die Räder durch, greift ein Drehzahlbegrenzer."""
    ZUGKRAFT = 0.5                # größte Zugkraft in Vielfachen des Gewichts
    RAD_FREI = 50 / 3.6           # so schnell dürfen durchdrehende Räder immer laufen (Umfang in m/s)

    def __init__(self, fahrzeug):
        self._fz = fahrzeug
        self._vorn = fahrzeug.anteil_vorn

    def groesstes_moment(self, drehzahlen, tempo):
        """Größtes Antriebsmoment an allen Rädern zusammen in Nm.

        Die Motorleistung zählt an den Antriebsrädern. Ihr Umfang läuft höchstens
        mit 50 km/h oder dem 1,5-fachen des Fahrzeugtempos."""
        fz, vorn = self._fz, self._vorn
        umfang = fz.radradius * max(max(drehzahlen[0], drehzahlen[1]) if vorn > 0 else 0.0,
                                    max(drehzahlen[2], drehzahlen[3]) if vorn < 1 else 0.0)
        kraft = min(self.ZUGKRAFT * fz.masse * G, fz.leistung / max(1.0, umfang))
        grenze = max(self.RAD_FREI, 1.5 * abs(tempo))
        return kraft * fz.radradius * max(0.0, min(1.0, 10 * (1 - umfang / grenze)))

    def momente(self, gas, drehzahlen, tempo):
        """Antriebsmoment je Rad in Nm."""
        moment, vorn = gas * self.groesstes_moment(drehzahlen, tempo), self._vorn / 2
        return [moment * vorn] * 2 + [moment * (0.5 - vorn)] * 2
