# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Ereignis: meldet Änderungen an alle, die sich angemeldet haben. Ersetzt Qt-Signale, damit die Steuerung ohne Qt läuft."""


class Ereignis:
    """Wer sich mit `verbinden` anmeldet, erfährt von jeder Änderung."""

    def __init__(self):
        self._empfaenger = []

    def verbinden(self, empfaenger):
        self._empfaenger.append(empfaenger)

    def trennen(self, empfaenger):
        if empfaenger in self._empfaenger:
            self._empfaenger.remove(empfaenger)

    def ausloesen(self, *werte):
        """Ruft alle Empfänger auf. Auf einer Kopie, falls sich einer dabei abmeldet."""
        for empfaenger in list(self._empfaenger):
            empfaenger(*werte)
