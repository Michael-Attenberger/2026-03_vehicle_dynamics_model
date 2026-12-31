import QtQuick
import QtQuick3D

// Ein oder vier Bilder
Item {
    id: wand
    required property Node szene
    required property Node kraefte
    property bool vier: true
    property int gross: 0                            // welches Bild bei Einzelansicht zu sehen ist
    property var modi: [0, 2, 3, 5]
    property bool bedienbar: true
    property real verstaerkung: 1
    property var frei: [35, -18, 9]
    signal kameraGewaehlt(int bild, int nummer)
    signal umschalten(int bild)

    function freieKamera() { const a = bilder.itemAt(vier ? 0 : gross); return [a.drehung, a.neigung, a.abstand] }

    Repeater {
        id: bilder
        model: 4
        Ansicht {
            required property int index
            readonly property bool allein: !wand.vier && wand.gross === index
            readonly property real b: (wand.width - 3) / 2
            readonly property real h: (wand.height - 3) / 2
            visible: wand.vier || allein
            x: wand.vier && index % 2 ? b + 3 : 0
            y: wand.vier && index > 1 ? h + 3 : 0
            width: wand.vier ? b : wand.width
            height: wand.vier ? h : wand.height
            szene: wand.szene; kraefte: wand.kraefte
            modus: wand.modi[index]
            bedienbar: wand.bedienbar
            verstaerkung: wand.verstaerkung
            legende: allein || index === 0
            drehung: wand.frei[0]; neigung: wand.frei[1]; abstand: wand.frei[2]
            onGross: wand.umschalten(index)
            onKameraGewaehlt: (n) => wand.kameraGewaehlt(index, n)
        }
    }
}
