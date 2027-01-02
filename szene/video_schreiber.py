# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""VideoSchreiber: schreibt einzelne Bilder als MP4-Video. Nutzt Qt Multimedia, keine weitere Bibliothek."""
from collections import deque
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QDeadlineTimer, QObject, QSize, Qt, QUrl, Signal
from PySide6.QtGui import QImage
from PySide6.QtMultimedia import (QMediaCaptureSession, QMediaFormat, QMediaRecorder, QVideoFrame,
                                  QVideoFrameInput)


class VideoSchreiber(QObject):
    """Nimmt Bilder mit `bild()` an. Die Zeit im Video folgt aus der Nummer des Bildes, nicht aus der Uhr."""
    angenommen = Signal()           # ein Bild ist beim Rekorder
    fertig = Signal(str)            # leerer Text = Erfolg, sonst Fehlermeldung

    def __init__(self, pfad, bildrate, groesse, eltern=None):
        super().__init__(eltern)
        self._pfad, self._bildrate, self._groesse = Path(pfad), bildrate, QSize(*groesse)
        self._nummer = 0
        self._warten = deque()
        self._schluss = self._gemeldet = False
        self._eingang = QVideoFrameInput(self)
        self._sitzung = QMediaCaptureSession(self)
        self._rekorder = rekorder = QMediaRecorder(self)
        format_ = QMediaFormat(QMediaFormat.FileFormat.MPEG4)
        format_.setVideoCodec(QMediaFormat.VideoCodec.H264)
        rekorder.setMediaFormat(format_)
        rekorder.setQuality(QMediaRecorder.Quality.VeryHighQuality)
        rekorder.setVideoResolution(self._groesse)
        rekorder.setVideoFrameRate(bildrate)
        rekorder.setOutputLocation(QUrl.fromLocalFile(str(pfad)))
        rekorder.setAutoStop(True)
        self._sitzung.setVideoFrameInput(self._eingang)
        self._sitzung.setRecorder(rekorder)
        self._eingang.readyToSendVideoFrame.connect(self._senden)
        rekorder.recorderStateChanged.connect(self._zustand)
        rekorder.errorOccurred.connect(lambda _, text: self._melden(text or "Das Video konnte nicht gespeichert werden."))
        rekorder.record()

    def bild(self, bild):
        """Hängt ein QImage an."""
        if bild.size() != self._groesse:
            bild = bild.scaled(self._groesse, mode=Qt.TransformationMode.SmoothTransformation)
        rahmen = QVideoFrame(bild.convertToFormat(QImage.Format.Format_RGBX8888))
        rahmen.setStartTime(round(self._nummer * 1e6 / self._bildrate))
        rahmen.setEndTime(round((self._nummer + 1) * 1e6 / self._bildrate))
        self._nummer += 1
        self._warten.append(rahmen)
        self._senden()

    def abschliessen(self):
        """Ein leeres Bild beendet die Aufnahme, sobald alles geschrieben ist."""
        self._schluss = True
        self._warten.append(QVideoFrame())
        self._senden()

    def abbrechen(self):
        """Stoppt und löscht die unvollständige Datei, sobald der Rekorder sie losgelassen hat."""
        self._gemeldet = True
        self._warten.clear()
        self._rekorder.stop()
        frist = QDeadlineTimer(2000)
        while self._rekorder.recorderState() != QMediaRecorder.RecorderState.StoppedState and not frist.hasExpired():
            QCoreApplication.processEvents()
        self._pfad.unlink(missing_ok=True)

    def _senden(self):
        while self._warten and self._eingang.sendVideoFrame(self._warten[0]):
            if self._warten.popleft().isValid():
                self.angenommen.emit()

    def _zustand(self, zustand):
        if zustand == QMediaRecorder.RecorderState.StoppedState:
            self._melden("" if self._schluss else "Die Aufnahme wurde unerwartet beendet.")

    def _melden(self, text):
        if not self._gemeldet:
            self._gemeldet = True
            self.fertig.emit(text)
