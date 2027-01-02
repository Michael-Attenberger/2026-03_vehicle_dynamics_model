# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Netz: Dreiecksnetze aus NumPy-Feldern. Keine fremden 3D-Modelle.

Alle Formen nutzen die Fahrzeugkoordinaten nach ISO 8855 (x vorn, y links, z oben).
Die Umrechnung auf die Achsen von Qt steht nur in den QML-Dateien Szene, Kraefte und KameraRig."""
import numpy as np
from PySide6.QtCore import QByteArray
from PySide6.QtGui import QVector3D
from PySide6.QtQuick3D import QQuick3DGeometry

_A = QQuick3DGeometry.Attribute


class Netz(QQuick3DGeometry):
    """Ein Netz für Qt Quick 3D und die Bausteine, aus denen die Unterklassen ihre Formen zusammensetzen.

    Ein Teilnetz ist immer (Punkte, Normalen, Dreiecke)."""

    def setzen(self, punkte, normalen, dreiecke, uv=None, farben=None):
        """Zeigt dieses Netz. Leere Felder löschen es."""
        self.clear()
        punkte = np.asarray(punkte, dtype=np.float32).reshape(-1, 3)
        if len(punkte) == 0 or len(dreiecke) == 0:
            self.update()
            return
        teile = [punkte, np.asarray(normalen, dtype=np.float32).reshape(-1, 3)]
        self.addAttribute(_A.Semantic.PositionSemantic, 0, _A.ComponentType.F32Type)
        self.addAttribute(_A.Semantic.NormalSemantic, 12, _A.ComponentType.F32Type)
        weite = 24
        for feld, breite, bedeutung in ((uv, 2, _A.Semantic.TexCoordSemantic), (farben, 4, _A.Semantic.ColorSemantic)):
            if feld is not None:
                teile.append(np.asarray(feld, dtype=np.float32).reshape(-1, breite))
                self.addAttribute(bedeutung, weite, _A.ComponentType.F32Type)
                weite += 4 * breite
        self.addAttribute(_A.Semantic.IndexSemantic, 0, _A.ComponentType.U32Type)
        self.setStride(weite)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
        self.setVertexData(QByteArray(np.hstack(teile).tobytes()))
        self.setzeDreiecke(dreiecke)
        klein, gross = punkte.min(axis=0), punkte.max(axis=0)
        self.setBounds(QVector3D(*map(float, klein)), QVector3D(*map(float, gross)))
        self.update()

    def setzeDreiecke(self, dreiecke):
        """Tauscht nur die Dreiecke aus."""
        self.setIndexData(QByteArray(np.asarray(dreiecke, dtype=np.uint32).tobytes()))

    # --- Bausteine ---
    @staticmethod
    def _gitterdreiecke(n, m):
        """Dreiecke für ein Gitter aus n mal m Punkten."""
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
        p = (i * m + j).ravel()
        return np.concatenate([np.stack([p, p + 1, p + m], 1), np.stack([p + 1, p + m + 1, p + m], 1)])

    @classmethod
    def _flaechen(cls, gitter, achse_z):
        """Gitter aus Querschnitten zu Dreiecken mit weichen Normalen nach außen."""
        n, m, _ = gitter.shape
        normal = np.cross(np.gradient(gitter, axis=0), np.gradient(gitter, axis=1))
        normal /= np.linalg.norm(normal, axis=2, keepdims=True) + 1e-9
        aussen = gitter - np.stack([gitter[..., 0], np.zeros((n, m)), np.broadcast_to(achse_z[:, None], (n, m))], axis=2)
        normal *= np.where((normal * aussen).sum(axis=2, keepdims=True) < 0, -1, 1)
        return gitter.reshape(-1, 3), normal.reshape(-1, 3), cls._gitterdreiecke(n, m)

    @staticmethod
    def _richten(punkte, normalen, dreiecke):
        """Dreht Dreiecke so, dass ihre Vorderseite in Richtung der Normalen zeigt."""
        d = np.asarray(dreiecke).copy()
        e = np.cross(punkte[d[:, 1]] - punkte[d[:, 0]], punkte[d[:, 2]] - punkte[d[:, 0]])
        falsch = (e * normalen[d[:, 0]]).sum(axis=1) < 0
        d[falsch] = d[falsch][:, [0, 2, 1]]
        return d

    @staticmethod
    def _deckel(ring, richtung):
        """Schließt ein Ende mit einem Fächer."""
        punkte = np.vstack([ring.mean(axis=0), ring])
        normalen = np.tile([richtung, 0.0, 0.0], (len(punkte), 1))
        k = np.arange(1, len(ring) + 1)
        return punkte, normalen, np.stack([np.zeros_like(k), k, k % len(ring) + 1], 1)

    @staticmethod
    def _balken(p, q, breite, hoehe):
        """Quader von p nach q."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        laengs = (q - p) / np.linalg.norm(q - p)
        quer = np.cross([0, 0, 1.0], laengs) if abs(laengs[2]) < 0.95 else np.array([0, 1.0, 0])
        quer /= np.linalg.norm(quer)
        hoch = np.cross(laengs, quer)
        # Acht Ecken: Ende, Seite, Höhe
        ecke = {(e, a, b): ende + a * quer * breite / 2 + b * hoch * hoehe / 2
                for e, ende in ((0, p), (1, q)) for a in (-1, 1) for b in (-1, 1)}
        punkte, normalen, dreiecke = [], [], []
        for normale, vier in ((quer, [(0, 1, -1), (1, 1, -1), (1, 1, 1), (0, 1, 1)]),
                              (-quer, [(0, -1, -1), (1, -1, -1), (1, -1, 1), (0, -1, 1)]),
                              (hoch, [(0, -1, 1), (1, -1, 1), (1, 1, 1), (0, 1, 1)]),
                              (-hoch, [(0, -1, -1), (1, -1, -1), (1, 1, -1), (0, 1, -1)]),
                              (laengs, [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]),
                              (-laengs, [(0, -1, -1), (0, 1, -1), (0, 1, 1), (0, -1, 1)])):
            i = len(punkte)
            punkte += [ecke[e] for e in vier]
            normalen += [normale] * 4
            dreiecke += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
        return np.array(punkte), np.array(normalen), np.array(dreiecke)

    @staticmethod
    def _tafel(ecken, aussen):
        """Ebene Fläche aus einem nach außen gewölbten Vieleck (x, y, z), nur von der Seite `aussen` zu sehen."""
        ecken = np.asarray(ecken, float)
        normale = np.cross(ecken[1] - ecken[0], ecken[2] - ecken[0])
        normale *= np.sign(normale @ np.asarray(aussen, float)) / np.linalg.norm(normale)
        return ecken, np.tile(normale, (len(ecken), 1)), np.array([(0, k, k + 1) for k in range(1, len(ecken) - 1)])

    @staticmethod
    def _prisma(ecken, y0, y1):
        """Körper aus einem nach außen gewölbten Vieleck (x, z), quer von y0 bis y1."""
        ecken = np.asarray(ecken, float)
        mitte, n = ecken.mean(axis=0), len(ecken)
        flaechen = [(np.insert(ecken, 1, y, axis=1), [0.0, np.sign(y - (y0 + y1) / 2), 0.0]) for y in (y0, y1)]
        for p, q in zip(ecken, np.roll(ecken, -1, axis=0)):
            normale = np.array([q[1] - p[1], p[0] - q[0]]) / np.hypot(*(q - p))
            normale *= 1 if normale @ (p - mitte) > 0 else -1
            flaechen.append((np.array([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]),
                             [normale[0], 0.0, normale[1]]))
        beginn = np.cumsum([0, n, n] + [4] * (n - 1))
        return (np.vstack([p for p, _ in flaechen]), np.vstack([np.tile(nn, (len(p), 1)) for p, nn in flaechen]),
                np.array([(b, b + k, b + k + 1) for b, (p, _) in zip(beginn, flaechen) for k in range(1, len(p) - 1)]))

    @staticmethod
    def _band(punkte, breite, hoehe=0.0):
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

    @classmethod
    def _zusammen(cls, *netze):
        """Fasst Teilnetze zu einem zusammen."""
        beginn = np.cumsum([0] + [len(p) for p, _, _ in netze])
        punkte, normalen = np.vstack([p for p, _, _ in netze]), np.vstack([n for _, n, _ in netze])
        dreiecke = np.vstack([np.asarray(d) + b for (_, _, d), b in zip(netze, beginn)])
        return punkte, normalen, cls._richten(punkte, normalen, dreiecke)
