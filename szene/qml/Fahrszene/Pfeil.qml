// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D

// Pfeil entlang der eigenen z-Achse, Länge in m
Node {
    id: pfeil
    property real laenge: 0
    property color farbe: "red"
    property real dicke: 0.07
    readonly property real spitze: Math.min(0.28, Math.abs(laenge) * 0.5)
    visible: Math.abs(laenge) > 0.04
    eulerRotation.x: laenge < 0 ? 180 : 0
    PrincipledMaterial { id: stoff; baseColor: pfeil.farbe; lighting: PrincipledMaterial.NoLighting }
    // Zylinder und Kegel von Qt zeigen entlang y und sind 100 Einheiten groß
    Node {
        eulerRotation.x: 90
        Model {
            readonly property real l: Math.max(0.001, Math.abs(pfeil.laenge) - pfeil.spitze)
            source: "#Cylinder"; materials: stoff
            y: l / 2
            scale: Qt.vector3d(pfeil.dicke / 100, l / 100, pfeil.dicke / 100)
        }
        Model {
            source: "#Cone"; materials: stoff
            y: Math.abs(pfeil.laenge) - pfeil.spitze
            scale: Qt.vector3d(pfeil.dicke * 2.6 / 100, pfeil.spitze / 100, pfeil.dicke * 2.6 / 100)
        }
    }
}
