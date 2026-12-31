import QtQuick
import QtQuick.Controls.Basic

// Kurze Anleitung, Fachbegriffe und Grenzen
Dialog {
    title: "Hilfe"
    modal: true
    standardButtons: Dialog.Close
    ScrollView {
        id: rolle
        anchors.fill: parent
        contentWidth: availableWidth
        Text {
            width: rolle.availableWidth - 14
            wrapMode: Text.WordWrap
            textFormat: Text.MarkdownText
            font.pixelSize: 14
            color: Stil.text
            text: `
## So geht es

1. Links **Fahrzeug**, **Fahrbahn** und **Manöver** wählen.
2. **Fahrt A berechnen** klicken. Die Fahrt startet danach von selbst.
3. Zum Vergleichen etwas ändern, zum Beispiel die Fahrbahn, und **Fahrt B berechnen** klicken. Fahrt B erscheint als durchsichtiges, orangefarbenes Auto und als gestrichelte Linie.
4. Oben rechts Bild, Video, Diagramme oder Messwerte speichern. Das Fenster dabei nicht minimieren, sonst pausiert der Export.

## Bedienung

- **Tasten 1 bis 8:** Kamera wechseln. Bei vier Bildern gilt das für das Bild oben links.
- **Doppelklick auf ein Bild:** groß zeigen und zurück.
- **Freie Kamera:** mit gedrückter Maustaste drehen, mit dem Mausrad zoomen.
- **Leertaste:** Start und Pause. **Pfeiltasten links und rechts:** Einzelbild.
- **Klick in ein Diagramm:** zu diesem Zeitpunkt springen.

## Freies Fahren

Pfeiltasten oder W, A, S, D lenken, geben Gas und bremsen. Die Leertaste ist die Vollbremsung, R setzt das Auto zurück, Esc beendet die Fahrt. Danach lässt sie sich ansehen, speichern und als Fahrt B mit einem anderen Fahrzeug wiederholen.

## Fachbegriffe

- **Gieren:** Das Auto dreht sich um die Hochachse, also nach links oder rechts.
- **Wanken:** Das Auto neigt sich zur Seite. In der Linkskurve neigt es sich nach rechts.
- **Nicken:** Das Auto neigt sich nach vorn oder hinten. Beim Bremsen sinkt die Front.
- **Radlast:** So stark drückt ein Rad auf die Straße. In der Kurve tragen die äußeren Räder mehr, beim Bremsen die vorderen.
- **Längskraft und Seitenkraft:** Mit der Längskraft bremst und beschleunigt ein Rad, mit der Seitenkraft hält es das Auto in der Kurve. Beide teilen sich die Haftung.
- **Schwimmwinkel:** Winkel zwischen Fahrzeugachse und Fahrtrichtung. Bei einem großen Winkel rutscht das Heck.
- **Schräglaufwinkel:** Winkel zwischen Rad und seiner Bewegungsrichtung. Ohne ihn gibt es keine Seitenkraft.
- **Schlupf:** Das Rad dreht sich langsamer oder schneller, als das Auto fährt. Bei −100 % ist es blockiert, bei +100 % dreht es auf der Stelle durch.
- **Untersteuern:** Das Auto schiebt über die Vorderräder nach außen. **Übersteuern:** Das Heck drängt nach außen.
- **g:** Vielfaches der Erdbeschleunigung. 1 g sind 9,81 m/s².
- **µ-Split:** Links und rechts sind verschieden glatt. Bei Kreisfahrten gilt „links“ innen und „rechts“ außen.

## Im Bild

- Rote Felge: Das Rad blockiert. Orange Felge: Das Rad hebt ab.
- Dunkle, breite Reifenspur: Das Rad rutscht.
- Eine berührte Pylone fällt um und wird rot. Gezeigt und umgeworfen werden die Pylonen von Fahrt A. Die Gassen richten sich nach der Fahrzeugbreite.

## Grenzen des Modells

- Die Fahrzeuge haben **typische Werte**. Sie entsprechen keinem bestimmten Auto. Das Programm eignet sich nicht für Gutachten.
- Es gibt **kein ESP**. Moderne Autos bleiben in vielen Situationen stabiler als das Modell.
- Das ABS ist vereinfacht und regelt besser als viele echte Systeme.
- Schnee und Eis ändern nur den Reibwert. Winterreifen verhalten sich anders.
- Das Umkippen selbst wird nicht berechnet. Bei „Auto kippt“ stoppt die Fahrt.
- Unter etwa 4 km/h sind die Reifenkräfte ungenau.
`
        }
    }
}
