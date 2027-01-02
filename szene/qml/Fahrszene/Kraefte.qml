// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D

// Kraftpfeile und Schwimmwinkel von Fahrt A. Eigene Ebene, damit das Auto sie nicht verdeckt.
Node {
    id: ebene
    readonly property real massstab: 1 / (szenenBruecke.buehne.kraftJeMeter ?? 5000)       // m je N
    readonly property var w: szenenBruecke.A.werte
    readonly property var masse: szenenBruecke.A.masse
    readonly property real richtung: masse.richtung ?? 4.6
    readonly property real stark: richtung / 4.6     // Bei großen Fahrzeugen steht die Kamera weiter weg

    eulerRotation.x: -90                             // wie in Szene.qml: z nach oben
    Node {
        visible: szenenBruecke.A.da
        x: ebene.w[0]; y: ebene.w[1]
        eulerRotation.z: ebene.w[5]
        Repeater3D {
            model: ebene.masse.raeder
            Node {
                id: rad
                required property int index
                required property var modelData
                readonly property var r: szenenBruecke.A.raeder[index] ?? [0, 0, 0, 0, 0, 0, 0, 0]
                visible: szenenBruecke.kraefte
                x: r[0]; y: r[1]; z: 0.03
                eulerRotation.z: modelData.lenkt * ebene.w[6]
                Pfeil { laenge: rad.r[4] * ebene.massstab; farbe: Stil.radlast; dicke: 0.07 * ebene.stark }
                Node { eulerRotation.y: 90; Pfeil { laenge: rad.r[5] * ebene.massstab; farbe: Stil.laengskraft; dicke: 0.07 * ebene.stark } }
                Node { eulerRotation.x: -90; Pfeil { laenge: rad.r[6] * ebene.massstab; farbe: Stil.seitenkraft; dicke: 0.07 * ebene.stark } }
            }
        }
        // Fahrzeugachse (grau) und Bewegungsrichtung (violett)
        Node {
            visible: szenenBruecke.schwimmwinkel && ebene.w[7] > 4
            z: 0.05
            Node { eulerRotation.y: 90; Pfeil { laenge: ebene.richtung; farbe: Stil.fahrzeugachse; dicke: 0.045 * ebene.stark } }
            Node { eulerRotation.z: ebene.w[8]; Node { eulerRotation.y: 90; Pfeil { laenge: ebene.richtung; farbe: Stil.fahrtrichtung; dicke: 0.06 * ebene.stark } } }
        }
    }
}
