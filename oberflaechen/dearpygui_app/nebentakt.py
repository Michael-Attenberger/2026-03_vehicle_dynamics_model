# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Nebentakt: lässt Berechnung und Export weiterlaufen, während das Fenster minimiert ist."""
import threading
import time
from contextlib import contextmanager


class Nebentakt:
    """Dear PyGui kehrt aus dem Zeichnen nicht zurück, solange das Fenster minimiert ist. Dann übernimmt ein Thread.

    Die Sperre gehört dem Hauptthread. Er gibt sie nur beim Zeichnen ab, deshalb arbeiten nie beide gleichzeitig."""
    GEDULD = 0.2                 # erst nach dieser Zeit gilt das Zeichnen als blockiert, in s
    PAUSE = 0.01                 # zwischen zwei Takten, in s

    def __init__(self, steuerung):
        self._st, self._sperre = steuerung, threading.Lock()
        self._sperre.acquire()
        self._seit = None                    # Beginn des Zeichnens, None = der Hauptthread arbeitet selbst
        self._laeuft = True
        self._thread = threading.Thread(target=self._warten, daemon=True)
        self._thread.start()

    @contextmanager
    def zeichnen(self):
        """Umschließt den Aufruf, der blockieren kann."""
        self._seit = time.perf_counter()
        self._sperre.release()
        try:
            yield
        finally:
            self._sperre.acquire()
            self._seit = None

    def _warten(self):
        while self._laeuft:
            time.sleep(self.PAUSE)
            with self._sperre:
                if self._seit and time.perf_counter() - self._seit > self.GEDULD and self._st.braucht_takt:
                    self._st.takt(self.PAUSE)

    def beenden(self):
        self._laeuft = False
        self._sperre.release()
        self._thread.join()
