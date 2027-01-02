// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D

// Momentanpolachse von Fahrt A: rote Linie durch die Momentanpole aller Achsen, vorn und hinten 1 m länger als das Auto.
// Sie fährt mit dem Auto mit, neigt sich aber nicht.
Node {
    id: ebene
    readonly property var w: szenenBruecke.A.werte
    readonly property var masse: szenenBruecke.A.masse
    readonly property var punkte: masse.momentanpolachse ?? []                 // je Punkt x und z in m
    readonly property real dicke: 0.05 * (masse.richtung ?? 4.6) / 4.6         // bei großen Fahrzeugen wie die Pfeile dicker

    PrincipledMaterial { id: rot; baseColor: Stil.momentanpolachse; lighting: PrincipledMaterial.NoLighting }

    eulerRotation.x: -90                             // wie in Szene.qml: z nach oben
    Node {
        visible: szenenBruecke.A.da
        x: ebene.w[0]; y: ebene.w[1]
        eulerRotation.z: ebene.w[5]
        Repeater3D {
            // Gerade Stücke zwischen den Punkten
            model: Math.max(0, ebene.punkte.length - 1)
            Model {
                required property int index
                readonly property var a: ebene.punkte[index] ?? [0, 0]
                readonly property var b: ebene.punkte[index + 1] ?? [0, 0]
                source: "#Cylinder"; materials: rot
                x: (a[0] + b[0]) / 2; z: (a[1] + b[1]) / 2
                // Der Zylinder von Qt steht entlang y: nach vorn legen, dann neigen
                eulerRotation: Qt.vector3d(0, -Math.atan2(a[1] - b[1], a[0] - b[0]) * 180 / Math.PI, -90)
                scale: Qt.vector3d(ebene.dicke / 100, Math.hypot(a[0] - b[0], a[1] - b[1]) / 100, ebene.dicke / 100)
            }
        }
        Repeater3D {
            // Dicker Punkt je Momentanpol, an den Enden nur abgerundet
            model: ebene.punkte.length
            Model {
                required property int index
                readonly property bool pol: index > 0 && index < ebene.punkte.length - 1
                readonly property real d: ebene.dicke * (pol ? 2.6 : 1) / 100
                source: "#Sphere"; materials: rot
                x: ebene.punkte[index]?.[0] ?? 0; z: ebene.punkte[index]?.[1] ?? 0
                scale: Qt.vector3d(d, d, d)
            }
        }
    }
}
