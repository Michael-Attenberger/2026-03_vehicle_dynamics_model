# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Zeichner: zeichnet QML ohne Fenster in ein Bild."""
from PySide6.QtCore import QCoreApplication, QEvent, QSize, QUrl
from PySide6.QtGui import (QImage, QRhiColorAttachment, QRhiReadbackDescription, QRhiReadbackResult, QRhiRenderBuffer,
                           QRhiTexture, QRhiTextureRenderTargetDescription)
from PySide6.QtQml import QQmlComponent
from PySide6.QtQuick import QQuickRenderControl, QQuickRenderTarget, QQuickWindow


class Zeichner:
    """Eine Zeichenfläche mit einer QML-Datei aus dem Modul `Fahrszene`.

    Qt zeichnet in eine Textur der Grafikkarte, danach kommt das Bild in den Arbeitsspeicher."""
    ANLAUF = 20                  # so viele Bilder dauert es, bis neu geladene Inhalte ganz aufgebaut sind

    def __init__(self, engine, datei, **werte):
        self._steuer = QQuickRenderControl()
        self._fenster = QQuickWindow(self._steuer)
        # Alle Teile festhalten: Gibt Python eines frei, löscht Qt auch den Inhalt
        self._wurzel = self._fenster.contentItem()
        self._bauteil = QQmlComponent(engine, QUrl.fromLocalFile(str(datei)))
        self._inhalt = self._bauteil.createWithInitialProperties(werte)
        if self._inhalt is None:
            raise RuntimeError(self._bauteil.errorString())
        self._inhalt.setParentItem(self._wurzel)
        if not self._steuer.initialize():
            raise RuntimeError("Die Grafikkarte ist nicht erreichbar.")
        self._masse = None
        self._ziel = ()          # Textur, Tiefenpuffer und Zeichenziel. Sie müssen erhalten bleiben.
        self._frisch = True

    def groesse(self, breite, hoehe, teiler=1.0):
        """Größe des Bildes in Bildpunkten. `teiler` = Bildpunkte je Punkt."""
        if self._masse == (breite, hoehe, teiler):
            return
        self._masse, self._frisch = (breite, hoehe, teiler), True
        self._inhalt.setProperty("teiler", float(teiler))
        self._inhalt.setWidth(breite)
        self._inhalt.setHeight(hoehe)
        self._fenster.setGeometry(0, 0, breite, hoehe)
        rhi, flaeche, F = self._steuer.rhi(), QSize(breite, hoehe), QRhiTexture.Flag
        textur = rhi.newTexture(QRhiTexture.Format.RGBA8, flaeche, 1, F.RenderTarget | F.UsedAsTransferSource)
        textur.create()
        tiefe = rhi.newRenderBuffer(QRhiRenderBuffer.Type.DepthStencil, flaeche, 1)
        tiefe.create()
        beschreibung = QRhiTextureRenderTargetDescription(QRhiColorAttachment(textur))
        beschreibung.setDepthStencilBuffer(tiefe)
        ziel = rhi.newTextureRenderTarget(beschreibung)
        ablauf = ziel.newCompatibleRenderPassDescriptor()
        ziel.setRenderPassDescriptor(ablauf)
        ziel.create()
        self._fenster.setRenderTarget(QQuickRenderTarget.fromRhiRenderTarget(ziel))
        self._ziel = (textur, tiefe, beschreibung, ziel, ablauf)

    def zeichnen(self, fertig_aufgebaut=True):
        """Ergebnis: Bildpunkte als Bytes, je Punkt rot, grün, blau, deckend.

        Ohne `fertig_aufgebaut` kommt auch das erste, noch unvollständige Bild zurück. Das ist schneller."""
        if self._frisch and fertig_aufgebaut:
            for _ in range(self.ANLAUF):
                self._ein_bild()
                QCoreApplication.processEvents()
        self._frisch = self._frisch and not fertig_aufgebaut
        return self._ein_bild()

    def _ein_bild(self):
        steuer = self._steuer
        steuer.polishItems()
        steuer.beginFrame()
        steuer.sync()
        steuer.render()
        ergebnis = QRhiReadbackResult()
        auftrag = steuer.rhi().nextResourceUpdateBatch()
        auftrag.readBackTexture(QRhiReadbackDescription(self._ziel[0]), ergebnis)
        steuer.commandBuffer().resourceUpdate(auftrag)
        steuer.endFrame()
        # Sofort kopieren: Der Speicher gehört Qt und ist gleich wieder weg
        return bytes(ergebnis.data.data())

    def als_bild(self):
        """Wie `zeichnen`, aber als QImage."""
        breite, hoehe, _ = self._masse
        return QImage(self.zeichnen(), breite, hoehe, QImage.Format.Format_RGBA8888).copy()

    def schliessen(self):
        """Löscht den Inhalt sofort, damit er nicht mehr auf seine Datenquelle zugreift."""
        self._inhalt.deleteLater()
        QCoreApplication.sendPostedEvents(self._inhalt, QEvent.Type.DeferredDelete)
