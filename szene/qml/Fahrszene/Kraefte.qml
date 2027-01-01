import QtQuick
import QtQuick3D

// Kraftpfeile und Schwimmwinkel von Fahrt A. Eigene Ebene, damit das Auto sie nicht verdeckt.
Node {
    id: ebene
    readonly property real massstab: 1 / 5000       // 1 m Pfeil = 5000 N
    readonly property var w: szenenBruecke.A.werte

    eulerRotation.x: -90                             // wie in Szene.qml: z nach oben
    Node {
        visible: szenenBruecke.A.da
        x: ebene.w[0]; y: ebene.w[1]
        eulerRotation.z: ebene.w[5]
        Repeater3D {
            model: 4
            Node {
                id: rad
                required property int index
                readonly property var r: szenenBruecke.A.raeder[index]
                visible: szenenBruecke.kraefte
                x: r[0]; y: r[1]; z: 0.03
                eulerRotation.z: index < 2 ? ebene.w[6] : 0
                Pfeil { laenge: rad.r[4] * ebene.massstab; farbe: Stil.radlast }
                Node { eulerRotation.y: 90; Pfeil { laenge: rad.r[5] * ebene.massstab; farbe: Stil.laengskraft } }
                Node { eulerRotation.x: -90; Pfeil { laenge: rad.r[6] * ebene.massstab; farbe: Stil.seitenkraft } }
            }
        }
        // Fahrzeugachse (grau) und Bewegungsrichtung (violett)
        Node {
            visible: szenenBruecke.schwimmwinkel && ebene.w[7] > 4
            z: 0.05
            Node { eulerRotation.y: 90; Pfeil { laenge: 4.6; farbe: Stil.fahrzeugachse; dicke: 0.045 } }
            Node { eulerRotation.z: ebene.w[8]; Node { eulerRotation.y: 90; Pfeil { laenge: 4.6; farbe: Stil.fahrtrichtung; dicke: 0.06 } } }
        }
    }
}
