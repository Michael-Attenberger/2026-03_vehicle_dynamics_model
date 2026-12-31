"""Stellung der acht Kameras.

Jede Stellung ist (x, y, z, Drehung, Neigung, Rollen, Abstand, Bildwinkel): Die Kamera schaut
vom Zielpunkt aus in Richtung `Drehung` (links positiv) und `Neigung` (nach oben positiv) und
steht um `Abstand` dahinter. Winkel in Grad, Längen in m.
"""
from math import atan, atan2, degrees, hypot

NAMEN = ("Verfolger", "Cockpit", "Draufsicht", "Seite", "Front", "Heck", "Freie Kamera", "Streckenrand")
VERFOLGER, COCKPIT, DRAUFSICHT, SEITE, FRONT, HECK, FREI, RAND = range(8)


def rand_standort(art, tempo, radius, faktor):
    """Fester Platz neben der Strecke. tempo in m/s, faktor = Reibwert der Fahrbahn."""
    from math import cos, sin
    if art == "kreis":
        return 0.0, radius
    if art == "kurve":
        winkel = (tempo + 0.6 * tempo ** 2 / (2 * 9.81 * faktor)) / radius
        return (radius + 13) * sin(winkel), radius - (radius + 13) * cos(winkel)
    if art == "bremsen":
        return tempo + 0.7 * tempo ** 2 / (2 * 9.81 * faktor), -12.0
    return {"sprung": (2.2 * tempo, -14.0), "spurwechsel": (31.0, -13.0)}.get(art, (60.0, -22.0))


def stellungen(x, y, z, wank, nick, gier, gier_weich, fz, rand, dreht_mit=False):
    """Alle Kameras für eine Lage des Autos. Eingangswinkel in Grad.

    Seite, Front und Heck folgen nur Ort und Gierwinkel. Sonst wären Wanken und Nicken unsichtbar."""
    from math import cos, radians, sin
    g = radians(gier)
    vor = lambda a, quer=0.0: (x + a * cos(g) - quer * sin(g), y + a * sin(g) + quer * cos(g))
    mitte = fz.sp_laengs - fz.radstand / 2
    auge_x, auge_y, auge_z = {"klein": (0.02, 0.36, 1.20), "limousine": (-0.18, 0.37, 1.18)}.get(fz.form, (-0.05, 0.40, 1.42))
    # Augpunkt dreht sich mit dem Aufbau um den Schwerpunkt
    dz = auge_z - fz.sp_hoehe
    augx, augy = vor(mitte + auge_x + dz * sin(radians(nick)), auge_y - dz * sin(radians(wank)))
    augz = fz.sp_hoehe + z + dz - (mitte + auge_x) * sin(radians(nick)) + auge_y * sin(radians(wank))
    mx, my = vor(mitte)
    rx, ry = rand
    abstand = max(1.0, hypot(x - rx, y - ry))
    return [
        (mx, my, 1.0, degrees(gier_weich), -11.0, 0.0, 8.8, 40.0),
        (augx, augy, augz, gier, -nick - 5.0, wank, 0.0, 62.0),
        (mx, my, 0.0, gier if dreht_mit else 90.0, -90.0, 0.0, 26.0, 36.0),
        (mx, my, 0.72, gier + 90.0, -3.0, 0.0, 11.5, 24.0),
        (mx, my, 0.75, gier + 180.0, -3.0, 0.0, 10.0, 24.0),
        (mx, my, 0.75, gier, -3.0, 0.0, 10.0, 24.0),
        (mx, my, 0.6, 0.0, 0.0, 0.0, 0.0, 40.0),
        (rx, ry, 2.2, degrees(atan2(y - ry, x - rx)), degrees(atan2(0.7 - 2.2, abstand)), 0.0, 0.0,
         max(3.0, min(50.0, 2 * degrees(atan(4.2 / abstand))))),
    ]
