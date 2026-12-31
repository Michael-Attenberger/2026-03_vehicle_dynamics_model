"""Schreibt einzelne Bilder als MP4-Video. Nutzt Qt Multimedia, keine weitere Bibliothek."""
from collections import deque

from PySide6.QtCore import QObject, QSize, Qt, QUrl, Signal
from PySide6.QtGui import QImage
from PySide6.QtMultimedia import (QMediaCaptureSession, QMediaFormat, QMediaRecorder, QVideoFrame, QVideoFrameFormat,
                                  QVideoFrameInput)

BILDRATE = 30
GROESSE = QSize(1920, 1080)


class VideoSchreiber(QObject):
    """Nimmt Bilder mit `bild()` an. `bereit` meldet, dass das nächste Bild kommen darf."""
    bereit = Signal()
    fertig = Signal(str)            # leerer Text = Erfolg, sonst Fehlermeldung

    def __init__(self, pfad, eltern=None):
        super().__init__(eltern)
        self._nummer = 0
        self._warten = deque()
        self._schluss = False
        self._gemeldet = False
        self.eingang = QVideoFrameInput(self)
        self.sitzung = QMediaCaptureSession(self)
        self.rekorder = QMediaRecorder(self)
        format_ = QMediaFormat(QMediaFormat.FileFormat.MPEG4)
        format_.setVideoCodec(QMediaFormat.VideoCodec.H264)
        self.rekorder.setMediaFormat(format_)
        self.rekorder.setQuality(QMediaRecorder.Quality.VeryHighQuality)
        self.rekorder.setVideoResolution(GROESSE)
        self.rekorder.setVideoFrameRate(BILDRATE)
        self.rekorder.setOutputLocation(QUrl.fromLocalFile(str(pfad)))
        self.rekorder.setAutoStop(True)
        self.sitzung.setVideoFrameInput(self.eingang)
        self.sitzung.setRecorder(self.rekorder)
        self.eingang.readyToSendVideoFrame.connect(self._senden)
        self.rekorder.recorderStateChanged.connect(self._zustand)
        self.rekorder.errorOccurred.connect(lambda _, text: self._melden(text or "Das Video konnte nicht gespeichert werden."))
        self.rekorder.record()

    def bild(self, bild):
        """Hängt ein Bild an. Die Zeit folgt aus der laufenden Nummer, nicht aus der Uhr."""
        if bild.size() != GROESSE:
            bild = bild.scaled(GROESSE, mode=Qt.TransformationMode.SmoothTransformation)
        bild = bild.convertToFormat(QImage.Format.Format_RGBX8888)
        frame = QVideoFrame(bild)
        frame.setStartTime(round(self._nummer * 1e6 / BILDRATE))
        frame.setEndTime(round((self._nummer + 1) * 1e6 / BILDRATE))
        self._nummer += 1
        self._warten.append(frame)
        self._senden()

    def abschliessen(self):
        """Ein leeres Bild beendet die Aufnahme, sobald alles geschrieben ist."""
        self._schluss = True
        self._warten.append(QVideoFrame())
        self._senden()

    def abbrechen(self):
        self._gemeldet = True
        self._warten.clear()
        self.rekorder.stop()

    def _senden(self):
        while self._warten and self.eingang.sendVideoFrame(self._warten[0]):
            self._warten.popleft()
        if not self._warten and not self._schluss:
            self.bereit.emit()

    def _zustand(self, zustand):
        if zustand == QMediaRecorder.RecorderState.StoppedState:
            self._melden("" if self._schluss else "Die Aufnahme wurde unerwartet beendet.")

    def _melden(self, text):
        if not self._gemeldet:
            self._gemeldet = True
            self.fertig.emit(text)
