// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick3D

// Ein großes oder vier kleine Bilder. Wie viele, bestimmt die Zahl der gezeigten Kameras. Darüber liegen die Instrumente.
Item {
    id: wand
    required property Node szene
    required property Node kraefte
    property bool beschriftet: true
    property Component bedienung
    property real teiler: 1
    readonly property bool vier: szenenBruecke.kameras.length > 1
    readonly property int spalt: 4
    readonly property real bildbreite: vier ? (width - spalt) / 2 : width
    readonly property real bildhoehe: vier ? (height - spalt) / 2 : height

    Repeater {
        model: 4
        Ansicht {
            required property int index
            bild: index
            visible: wand.vier || index === 0
            x: index % 2 ? wand.bildbreite + wand.spalt : 0
            y: index > 1 ? wand.bildhoehe + wand.spalt : 0
            width: wand.bildbreite; height: wand.bildhoehe
            szene: wand.szene; kraefte: wand.kraefte
            legende: index === 0
            schilderAb: !wand.vier && lage.oben ? lage.y + lage.height + 4 : 44
            beschriftet: wand.beschriftet
            bedienung: wand.bedienung
            teiler: wand.teiler
        }
    }

    // Vier Bilder: Fahrt A links und B rechts, oben die Instrumente, unten der Bordcomputer.
    // Ein Bild: Fahrt A links unten, B rechts unten, der Bordcomputer darüber.
    // Ein Satz Instrumente endet vor der Bildmitte. Dort steht das Auto, es ist etwa 0,4 Bildhöhen breit.
    readonly property real zeigerWunsch: Math.min(Math.max(92, Math.min(170, bildhoehe * (vier ? 0.56 : 0.42))),
                                                  (bildbreite / 2 - 0.2 * bildhoehe - 22) / 2)
    readonly property bool knapp: bildhoehe < 150 || zeigerWunsch < 92   // dann Text statt Zeiger
    readonly property int rand: bildhoehe < 150 ? 4 : 8
    // Bei einem Bild stehen Zeiger und Bordcomputer übereinander. Dafür werden die Zeiger kleiner. Reicht auch das nicht,
    // stehen ihre Zahlen im Bordcomputer. Beide Autos sehen immer gleich aus, es zählt das Auto mit weniger Platz.
    readonly property bool gestapelt: !vier && szenenBruecke.instrumente && szenenBruecke.bordcomputer && !knapp
    readonly property real frei: kleinstes("frei")
    readonly property bool nurTafel: gestapelt && frei < 92 + 6
    readonly property real zeiger: gestapelt && !nurTafel ? Math.min(zeigerWunsch, frei - 6) : zeigerWunsch
    readonly property bool listePasst: frei >= (nurTafel ? 20 : 0) && kleinstes("seitlich") >= 0
    function kleinstes(eigenschaft) {
        let wert = Infinity
        for (let i = 0; i < pulte.count; i++) {
            const pult = pulte.itemAt(i)
            if (pult && pult.modelData.da) wert = Math.min(wert, pult[eigenschaft])
        }
        return wert
    }
    readonly property int zeile: szenenBruecke.momentanpolachse ? 16 : 0        // Mit ihr ist die Legende eine Zeile höher
    Repeater {
        id: pulte
        model: [szenenBruecke.A, szenenBruecke.B]
        Item {
            id: pult
            required property int index
            required property var modelData
            readonly property color farbe: index ? Stil.hell.fahrt_b : Stil.hell.fahrt_a
            readonly property real unten: wand.bildhoehe - wand.rand
            // Am oberen Rand stehen die Kamera und das Schild oder, bei einem Bild rechts, die Legende
            readonly property real kopf: wand.vier ? 46 : !index && lage.oben ? lage.y + lage.height + 4
                                         : index && szenenBruecke.kameras[0]?.pfeile ? 72 + wand.zeile : 46
            readonly property real frei: unten - kopf - tafel.listenhoehe          // Höhe über dem Bordcomputer
            readonly property real seitlich: wand.bildbreite / 2 - 0.24 * wand.bildhoehe - wand.rand - tafel.listenbreite
            function ort(breite) {
                return wand.vier ? index * (wand.bildbreite + wand.spalt) + wand.rand
                                 : index ? wand.width - breite - wand.rand : wand.rand
            }
            visible: modelData.da
            Instrumente {
                id: satz
                visible: szenenBruecke.instrumente && !wand.nurTafel
                x: pult.ort(width)
                y: pult.unten - height - (wand.vier || !tafel.nurText || !tafel.visible ? 0 : tafel.height + 4)
                werte: pult.modelData.instrumente; farbe: pult.farbe
                durchmesser: wand.zeiger; nurText: wand.knapp || !wand.vier && szenenBruecke.bordcomputer && !wand.listePasst
            }
            Bordcomputer {
                id: tafel
                visible: szenenBruecke.bordcomputer
                x: pult.ort(width)
                y: wand.vier ? wand.height - wand.rand - height
                             : pult.unten - height - (satz.visible && !nurText ? satz.height + 6 : 0)
                werte: pult.modelData.instrumente; farbe: pult.farbe
                nurText: !wand.listePasst; mitZahlen: wand.nurTafel
                platz: wand.vier ? wand.bildbreite - 2 * wand.rand : wand.width / 2 - 2 * wand.rand
                spielraum: Math.max(0, pult.seitlich)
            }
        }
    }
    Ansicht.Schild {
        id: lage
        readonly property real satzbreite: !szenenBruecke.instrumente ? 0 : wand.knapp ? 146 : 2 * wand.zeigerWunsch + 6 + wand.rand
        readonly property real von: satzbreite + wand.rand
        readonly property real bis: wand.bildbreite - wand.rand - (wand.vier || !szenenBruecke.B.da ? 0 : satzbreite)
        readonly property bool oben: bis - von < width            // neben den Instrumenten ist kein Platz
        visible: szenenBruecke.A.da
        x: oben || !satzbreite ? wand.rand : wand.vier ? bis - width : Math.max(von, Math.min(bis - width, (wand.width - width) / 2))
        y: !oben ? wand.bildhoehe - height - wand.rand
           : width + wand.rand > wand.bildbreite - 240 ? 74 + wand.zeile : 46      // rechts oben steht die Legende
        schrift.font.pixelSize: wand.knapp ? Stil.klein : Stil.normal
        text: (szenenBruecke.instrumente ? "" : Math.round(szenenBruecke.A.werte[7]) + " km/h  ·  ") + "Schwimmwinkel "
              + (Math.round(szenenBruecke.A.werte[8] * 10) / 10 + 0).toFixed(1).replace(".", ",").replace("-", "−")
              + (wand.knapp ? "°  ·  " : " Grad  ·  Fahrbahn ") + szenenBruecke.buehne.fahrbahn
    }
}
