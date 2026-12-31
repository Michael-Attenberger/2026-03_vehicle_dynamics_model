"""3D-Formen, aus Zahlen erzeugt. Keine fremden 3D-Modelle.

Alle Formen nutzen die Fahrzeugkoordinaten nach ISO 8855 (x vorn, y links, z oben).
Die Umrechnung auf die Achsen von Qt steht nur in Szene.qml.
"""
import numpy as np
from PySide6.QtCore import Property, QByteArray, QSize, Signal
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DGeometry, QQuick3DTextureData

QML_IMPORT_NAME = "Fahrdynamik"
QML_IMPORT_MAJOR_VERSION = 1
_A = QQuick3DGeometry.Attribute


class Netz(QQuick3DGeometry):
    """Dreiecksnetz aus NumPy-Feldern."""

    def setzen(self, punkte, normalen, dreiecke, uv=None, farben=None):
        self.clear()
        punkte = np.asarray(punkte, dtype=np.float32).reshape(-1, 3)
        if len(punkte) == 0 or len(dreiecke) == 0:
            self.update()
            return
        teile = [punkte, np.asarray(normalen, dtype=np.float32).reshape(-1, 3)]
        self.addAttribute(_A.Semantic.PositionSemantic, 0, _A.ComponentType.F32Type)
        self.addAttribute(_A.Semantic.NormalSemantic, 12, _A.ComponentType.F32Type)
        weite = 24
        if uv is not None:
            teile.append(np.asarray(uv, dtype=np.float32).reshape(-1, 2))
            self.addAttribute(_A.Semantic.TexCoordSemantic, weite, _A.ComponentType.F32Type)
            weite += 8
        if farben is not None:
            teile.append(np.asarray(farben, dtype=np.float32).reshape(-1, 4))
            self.addAttribute(_A.Semantic.ColorSemantic, weite, _A.ComponentType.F32Type)
            weite += 16
        self.addAttribute(_A.Semantic.IndexSemantic, 0, _A.ComponentType.U32Type)
        self.setStride(weite)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
        self.setVertexData(QByteArray(np.hstack(teile).tobytes()))
        self.setIndexData(QByteArray(np.asarray(dreiecke, dtype=np.uint32).tobytes()))
        klein, gross = punkte.min(axis=0), punkte.max(axis=0)
        self.setBounds(QVector3D(*map(float, klein)), QVector3D(*map(float, gross)))
        self.update()


# --- Karosserie -----------------------------------------------------------------
# Seitenlinien: Lage von vorn (0) bis hinten (1) und Höhe über der Straße in m
FORM = {
    "klein": dict(boden=0.19, haube=[(0, .52), (.03, .68), (.10, .80), (.24, .95), (.60, .98), (.96, .97), (1, .80)],
                  dach=(.20, .40, .84, .985), gurt=.95),
    "limousine": dict(boden=0.17, haube=[(0, .50), (.03, .66), (.10, .76), (.27, .92), (.70, .95), (.94, .96), (1, .74)],
                      dach=(.25, .43, .69, .88), gurt=.92),
    "suv": dict(boden=0.25, haube=[(0, .66), (.03, .88), (.10, 1.00), (.24, 1.10), (.60, 1.13), (.97, 1.13), (1, .92)],
                dach=(.20, .38, .86, .985), gurt=1.10),
}


def _flaechen(gitter, achse_z):
    """Gitter aus Querschnitten zu Dreiecken mit weichen Normalen nach außen."""
    n, m, _ = gitter.shape
    a = np.gradient(gitter, axis=0)
    b = np.gradient(gitter, axis=1)
    normal = np.cross(a, b)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True) + 1e-9
    aussen = gitter - np.stack([gitter[..., 0], np.zeros((n, m)), np.broadcast_to(achse_z[:, None], (n, m))], axis=2)
    normal *= np.where((normal * aussen).sum(axis=2, keepdims=True) < 0, -1, 1)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    p = (i * m + j).ravel()
    dreiecke = np.concatenate([np.stack([p, p + 1, p + m], 1), np.stack([p + 1, p + m + 1, p + m], 1)])
    return gitter.reshape(-1, 3), normal.reshape(-1, 3), dreiecke


def _richten(punkte, normalen, dreiecke):
    """Dreht Dreiecke so, dass ihre Vorderseite in Richtung der Normalen zeigt."""
    d = np.asarray(dreiecke).copy()
    e = np.cross(punkte[d[:, 1]] - punkte[d[:, 0]], punkte[d[:, 2]] - punkte[d[:, 0]])
    falsch = (e * normalen[d[:, 0]]).sum(axis=1) < 0
    d[falsch] = d[falsch][:, [0, 2, 1]]
    return d


def _deckel(ring, richtung):
    """Schließt ein Ende mit einem Fächer."""
    mitte = ring.mean(axis=0)
    punkte = np.vstack([mitte, ring])
    normalen = np.tile([richtung, 0.0, 0.0], (len(punkte), 1))
    k = np.arange(1, len(ring) + 1)
    return punkte, normalen, np.stack([np.zeros_like(k), k, k % len(ring) + 1], 1)


def _balken(p, q, breite, hoehe):
    """Quader von p nach q."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    laengs = (q - p) / np.linalg.norm(q - p)
    quer = np.cross([0, 0, 1.0], laengs) if abs(laengs[2]) < 0.95 else np.array([0, 1.0, 0])
    quer /= np.linalg.norm(quer)
    hoch = np.cross(laengs, quer)
    punkte, normalen, dreiecke = [], [], []
    ecken = lambda ende, a, b: ende + a * quer * breite / 2 + b * hoch * hoehe / 2
    for n, vier in ((quer, [ecken(p, 1, -1), ecken(q, 1, -1), ecken(q, 1, 1), ecken(p, 1, 1)]),
                    (-quer, [ecken(p, -1, -1), ecken(q, -1, -1), ecken(q, -1, 1), ecken(p, -1, 1)]),
                    (hoch, [ecken(p, -1, 1), ecken(q, -1, 1), ecken(q, 1, 1), ecken(p, 1, 1)]),
                    (-hoch, [ecken(p, -1, -1), ecken(q, -1, -1), ecken(q, 1, -1), ecken(p, 1, -1)]),
                    (laengs, [ecken(q, -1, -1), ecken(q, 1, -1), ecken(q, 1, 1), ecken(q, -1, 1)]),
                    (-laengs, [ecken(p, -1, -1), ecken(p, 1, -1), ecken(p, 1, 1), ecken(p, -1, 1)])):
        i = len(punkte)
        punkte += vier
        normalen += [n] * 4
        dreiecke += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    return np.array(punkte), np.array(normalen), np.array(dreiecke)


def _zusammen(*netze):
    punkte, normalen, dreiecke, n = [], [], [], 0
    for p, q, d in netze:
        punkte.append(p), normalen.append(q), dreiecke.append(np.asarray(d) + n)
        n += len(p)
    punkte, normalen, dreiecke = np.vstack(punkte), np.vstack(normalen), np.vstack(dreiecke)
    return punkte, normalen, _richten(punkte, normalen, dreiecke)


def _hub(x, x1, x2, x3, x4):
    """0 am Fuß der Scheiben, 1 auf dem Dach."""
    weich = lambda q: q * q * (3 - 2 * q)
    vorn, hinten = np.clip((x - x1) / (x2 - x1), 0, 1), np.clip((x4 - x) / (x4 - x3), 0, 1)
    return np.minimum(1 - (1 - vorn) ** 1.35, weich(hinten) * 0.35 + 0.65 * (1 - (1 - hinten) ** 1.35))


def karosserie(fz, teil):
    """Netz für "blech", "glas", "dach" oder "innen". Ursprung ist der Schwerpunkt."""
    f = FORM[fz.form]
    vorn = fz.sp_laengs + 0.46 * (fz.laenge - fz.radstand)       # Bug vor dem Schwerpunkt
    x_von = lambda q: vorn - np.asarray(q, float) * fz.laenge
    halb = fz.breite / 2
    x1, x2, x3, x4 = f["dach"]
    gurt, dach = f["gurt"], fz.hoehe
    haube = np.array(f["haube"])
    oben = lambda q: np.interp(q, haube[:, 0], haube[:, 1])

    if teil == "blech":
        q = np.unique(np.concatenate([np.linspace(0, 1, 90), [0.004, 0.012, 0.988, 0.996]]))
        x = x_von(q)
        unten = np.full_like(q, f["boden"]) + 0.10 * np.clip((0.05 - q) / 0.05, 0, 1) + 0.12 * np.clip((q - .95) / .05, 0, 1)
        bogen = fz.radradius + 0.07
        for xr in (fz.sp_laengs, fz.sp_laengs - fz.radstand):
            im = np.abs(x - xr) < bogen
            unten[im] = np.maximum(unten[im], fz.radradius + np.sqrt(bogen ** 2 - (x[im] - xr) ** 2))
        top = np.maximum(np.convolve(np.pad(oben(q), 2, mode="edge"), np.ones(5) / 5, "valid"), unten + 0.05)
        w = halb * (1 - 0.16 * np.clip((0.10 - q) / 0.10, 0, 1) ** 2 - 0.10 * np.clip((q - 0.90) / 0.10, 0, 1) ** 2)
        h = top - unten
        seite = [(0.93, unten), (0.99, unten + 0.10 * h), (1.0, unten + 0.45 * h), (0.985, unten + 0.80 * h),
                 (0.94, top - 0.03 * h), (0.86, top), (0.45, top + 0.015), (0.0, top + 0.02)]
        ring = [(-a, z) for a, z in seite] + [(a, z) for a, z in seite[-2::-1]]
        gitter = np.stack([np.stack([x, a * w, z], 1) for a, z in ring], 1)
        return _zusammen(_flaechen(gitter, (unten + top) / 2), _deckel(gitter[0], 1), _deckel(gitter[-1], -1))

    unterbreite, dachbreite = 0.93 * halb, 0.70 * halb
    if teil in ("glas", "dach"):
        a, b = (x1, x4) if teil == "glas" else (x2 - 0.02, x3 + 0.02)
        q = np.linspace(a, b, 50)
        hub = _hub(q, x1, x2, x3, x4)
        z = gurt - 0.03 + hub * (dach - gurt + 0.03)
        w = unterbreite + (dachbreite - unterbreite) * hub
        x = x_von(q)
        if teil == "glas":
            unten = np.full_like(q, gurt - 0.05)
            seite = [(unterbreite * np.ones_like(q), unten), ((unterbreite + w) / 2, (unten + z) / 2),
                     (w, z - 0.03 * hub), (0.9 * w, z - 0.005), (0.5 * w, z + 0.008), (0 * w, z + 0.012)]
        else:
            seite = [(1.02 * w, z - 0.055), (1.0 * w, z - 0.02), (0.9 * w, z + 0.008), (0.5 * w, z + 0.022), (0 * w, z + 0.026)]
        ring = [(-y, h) for y, h in seite] + list(seite[-2::-1])
        gitter = np.stack([np.stack([x, y, h], 1) for y, h in ring], 1)
        netze = [_flaechen(gitter, np.full_like(q, gurt - 0.2 if teil == "glas" else gurt))]
        if teil == "dach":
            p = lambda q, y, z: (float(x_von(q)), y, z)
            for s in (1, -1):
                netze += [_balken(p(x1 + .01, s * unterbreite, gurt - .02), p(x2, s * dachbreite, dach - .03), .06, .06),
                          _balken(p(x4 - .015, s * unterbreite, gurt - .02), p(x3, s * dachbreite, dach - .03), .09, .09),
                          _balken(p((x2 + x3) / 2 + .02, s * unterbreite, gurt - .03),
                                  p((x2 + x3) / 2, s * dachbreite, dach - .03), .08, .05)]
        return _zusammen(*netze)

    # innen: dunkle Ablage unter der Scheibe, nur aus dem Cockpit zu sehen
    mitte = lambda q: (float(x_von(q)), 0.0, gurt + 0.045)
    return _zusammen(_balken(mitte(x1 + 0.035), mitte(x1 + 0.13), 1.62 * halb, 0.05),
                     _balken((float(x_von(x1 + 0.13)), 0, gurt + 0.02), (float(x_von(x4 - 0.05)), 0, gurt + 0.02), 1.5 * halb, 0.02))


@QmlElement
class Karosserie(Netz):
    """In QML: Karosserie { fahrzeug: ...; teil: "blech" }"""
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._halter, self._teil = None, "blech"

    def _bauen(self):
        fz = getattr(self._halter, "fz", None)
        if fz is None:
            return
        p, n, d = karosserie(fz, self._teil)
        p = p - np.array([0, 0, fz.sp_hoehe])
        self.setzen(p, n, d)

    def _hol_teil(self):
        return self._teil

    def _setz_teil(self, wert):
        self._teil = wert
        self._bauen()

    def _hol_halter(self):
        return self._halter

    def _setz_halter(self, wert):
        self._halter = wert
        if wert is not None:
            wert.fahrzeugGeaendert.connect(self._bauen)
        self._bauen()

    teil = Property(str, _hol_teil, _setz_teil, notify=geaendert)
    auto = Property("QObject*", _hol_halter, _setz_halter, notify=geaendert)


# --- Boden und Linien --------------------------------------------------------------
def band(punkte, breite, hoehe=0.0):
    """Flaches Band entlang einer Linie aus Punkten (x, y)."""
    punkte = np.asarray(punkte, float)
    richtung = np.gradient(punkte, axis=0)
    richtung /= np.linalg.norm(richtung, axis=1, keepdims=True) + 1e-9
    quer = np.stack([-richtung[:, 1], richtung[:, 0]], 1) * breite / 2
    ecken = np.empty((2 * len(punkte), 3))
    ecken[0::2, :2], ecken[1::2, :2], ecken[:, 2] = punkte + quer, punkte - quer, hoehe
    i = 2 * np.arange(len(punkte) - 1)
    dreiecke = np.stack([i, i + 1, i + 2, i + 1, i + 3, i + 2], 1).reshape(-1, 3)
    return ecken, np.tile([0.0, 0, 1], (len(ecken), 1)), dreiecke


@QmlElement
class Boden(Netz):
    """Hälfte einer geraden Strecke oder Innen- und Außenseite eines Kreises."""
    WEIT = 1500.0
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._links, self._radius = True, 0.0
        self._bauen()

    def _bauen(self):
        w, r = self.WEIT, self._radius
        if r <= 0:
            y0, y1 = (0, w) if self._links else (-w, 0)
            x, y = np.meshgrid(np.linspace(-w, w, 31), np.linspace(y0, y1, 16), indexing="ij")
        else:
            a = np.linspace(0, 2 * np.pi, 361)
            ab = np.array([0.0, r / 2, r]) if self._links else np.array([r, r + 50, r + 200, w])
            y = r - np.outer(np.cos(a), ab)
            x = np.outer(np.sin(a), ab)
        punkte = np.stack([x, y, np.zeros_like(x)], 2)
        n, m, _ = punkte.shape
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
        p = (i * m + j).ravel()
        dreiecke = np.concatenate([np.stack([p, p + m, p + 1], 1), np.stack([p + 1, p + m, p + m + 1], 1)])
        punkte = punkte.reshape(-1, 3)
        normalen = np.tile([0.0, 0, 1], (len(punkte), 1))
        self.setzen(punkte, normalen, _richten(punkte, normalen, dreiecke), uv=punkte[:, :2] / 10)

    def _hol_links(self):
        return self._links

    def _setz_links(self, wert):
        self._links = wert
        self._bauen()

    def _hol_radius(self):
        return self._radius

    def _setz_radius(self, wert):
        if wert != self._radius:
            self._radius = wert
            self._bauen()

    links = Property(bool, _hol_links, _setz_links, notify=geaendert)
    radius = Property(float, _hol_radius, _setz_radius, notify=geaendert)


@QmlElement
class Linien(Netz):
    """Straßenmarkierungen. `linien` ist eine Liste von Listen [x0, y0, x1, y1, ...]."""
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._linien, self._breite = [], 0.12

    def _bauen(self):
        netze = [band(np.array(l, float).reshape(-1, 2), self._breite) for l in self._linien if len(l) >= 4]
        if netze:
            self.setzen(*_zusammen(*netze))
        else:
            self.setzen([], [], [])

    def _hol(self):
        return self._linien

    def _setz(self, wert):
        self._linien = wert or []
        self._bauen()

    def _hol_breite(self):
        return self._breite

    def _setz_breite(self, wert):
        self._breite = wert
        self._bauen()

    linien = Property("QVariantList", _hol, _setz, notify=geaendert)
    breite = Property(float, _hol_breite, _setz_breite, notify=geaendert)


@QmlElement
class Spur(Netz):
    """Spur der vier Räder bis zur aktuellen Zeit. Rutschende Räder zeichnen dunkler und breiter."""

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._dreiecke = np.zeros((0, 3), np.uint32)
        self._je_schritt, self._gezeigt = 0, -1

    def laden(self, daten, sp, fz, farbe):
        """Bereitet die ganze Fahrt vor, eine Stützstelle je 0,03 s."""
        d = daten[::3]
        self._gezeigt = -1
        if len(d) < 2:
            self._je_schritt = 0
            self.setzen([], [], [])
            return
        cg, sg = np.cos(d[:, sp["gier"]]), np.sin(d[:, sp["gier"]])
        alle_p, alle_f = [], []
        lagen = ((fz.sp_laengs, 1), (fz.sp_laengs, -1), (fz.sp_laengs - fz.radstand, 1), (fz.sp_laengs - fz.radstand, -1))
        for i, (rx, s) in enumerate(lagen):
            ry = s * fz.spurweite / 2
            weg = np.stack([d[:, sp["x"]] + rx * cg - ry * sg, d[:, sp["y"]] + rx * sg + ry * cg], 1)
            schlupf = np.hypot(d[:, sp["schlupf_VL"] + i], d[:, sp["schraeg_VL"] + i])
            rutscht = np.clip((schlupf - 0.08) / 0.12, 0, 1) * (d[:, sp["last_VL"] + i] > 0)
            quer = np.stack([-sg, cg], 1) * (0.05 + 0.05 * rutscht)[:, None]
            ecken = np.empty((len(d), 2, 3))
            ecken[:, 0, :2], ecken[:, 1, :2], ecken[..., 2] = weg + quer, weg - quer, 0.015 + 0.001 * i
            hell, dunkel = np.array(farbe), np.array([0.03, 0.03, 0.04, 0.95])
            f = hell + (dunkel - hell) * rutscht[:, None]
            alle_p.append(ecken), alle_f.append(np.repeat(f[:, None], 2, axis=1))
        punkte, farben = np.stack(alle_p, 1), np.stack(alle_f, 1)       # Zeit, Rad, Seite, xyz
        n = len(d)
        k = np.arange(n - 1)[:, None] * 8 + np.arange(4)[None] * 2      # Zeit, Rad
        dreiecke = np.stack([k, k + 1, k + 8, k + 1, k + 9, k + 8], 2).reshape(-1, 3).astype(np.uint32)
        # Beide Drehrichtungen sind sichtbar, weil das Material keine Rückseite ausblendet
        self._dreiecke, self._je_schritt = dreiecke, 8
        self.setzen(punkte.reshape(-1, 3), np.tile([0.0, 0, 1], (8 * n, 1)), dreiecke, farben=farben.reshape(-1, 4))
        self._gezeigt = n - 1

    def bis(self, zeile):
        """Zeigt die Spur bis zur Zeile der Aufzeichnung."""
        k = int(zeile) // 3
        if self._je_schritt and k != self._gezeigt:
            self._gezeigt = k
            teil = self._dreiecke[:max(1, k * self._je_schritt)]
            self.setIndexData(QByteArray(teil.tobytes()))
            self.update()


# --- Fahrbahnbeläge -----------------------------------------------------------------
@QmlElement
class Belag(QQuick3DTextureData):
    """Bild für 10 x 10 m Fahrbahn mit Raster, berechnet aus Zufallszahlen."""
    PUNKTE = 1024
    FARBEN = {"trocken": (112, 114, 118), "nass": (62, 68, 78), "Schnee": (186, 191, 199), "Eis": (118, 158, 182)}
    geaendert = Signal()

    def __init__(self, eltern=None):
        super().__init__(eltern)
        self._art = ""

    def _hol(self):
        return self._art

    def _setz(self, art):
        if art == self._art or art not in self.FARBEN:
            return
        self._art = art
        n = self.PUNKTE
        zufall = np.random.default_rng(7)
        fein = zufall.normal(0, 1, (n, n))
        grob = np.kron(zufall.normal(0, 1, (n // 16, n // 16)), np.ones((16, 16)))
        for _ in range(3):
            grob = (grob + np.roll(grob, 8, 0) + np.roll(grob, 8, 1) + np.roll(grob, -8, 0) + np.roll(grob, -8, 1)) / 5
        staerke = {"trocken": (7, 5), "nass": (4, 7), "Schnee": (3, 6), "Eis": (1.5, 12)}[art]
        bild = np.array(self.FARBEN[art])[None, None] + (staerke[0] * fein + staerke[1] * grob)[..., None]
        linie = 40 if art in ("trocken", "nass") else -38            # Raster alle 10 m, feiner alle 5 m
        d = 5
        bild[:d], bild[-d:], bild[:, :d], bild[:, -d:] = (b + linie for b in (bild[:d], bild[-d:], bild[:, :d], bild[:, -d:]))
        m = n // 2
        bild[m - 2:m + 2] += linie * 0.45
        bild[:, m - 2:m + 2] += linie * 0.45
        rgba = np.full((n, n, 4), 255, np.uint8)
        rgba[..., :3] = np.clip(bild, 0, 255)
        self.setSize(QSize(n, n))
        self.setFormat(QQuick3DTextureData.Format.RGBA8)
        self.setHasTransparency(False)
        self.setTextureData(QByteArray(rgba.tobytes()))
        self.geaendert.emit()

    art = Property(str, _hol, _setz, notify=geaendert)
