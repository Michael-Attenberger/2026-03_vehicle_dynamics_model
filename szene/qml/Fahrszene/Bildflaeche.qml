// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick

// Die ganze 3D-Ansicht für Bilder ohne Fenster
Rectangle {
    id: flaeche
    property real teiler: 1                          // Bildpunkte je Punkt, für lesbare Schrift
    color: "#20242a"
    Szene { id: welt }
    Kraefte { id: kraefte }
    Bildwand {
        width: flaeche.width / flaeche.teiler; height: flaeche.height / flaeche.teiler
        scale: flaeche.teiler; transformOrigin: Item.TopLeft
        szene: welt; kraefte: kraefte; teiler: flaeche.teiler
    }
}
