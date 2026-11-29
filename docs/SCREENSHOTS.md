# Einblicke in CFS Tagwriter 3.8.2

Die Bilder zeigen die echte Tk-Oberfläche dieser Projektversion. Für die
Aufnahmen wurden ausschließlich künstliche Profile der erfundenen Marke
„Example“, Demo-Tag-UIDs und die Beispiel-Rollennummer 123456 verwendet.
Es wurden keine vorhandenen Benutzerprofile, Cloudkonten, Schlüsselbunde,
USB-Geräte oder echten Drucker angesprochen. Der Desktop ist nicht abgebildet.
Die angegebenen Druckwerte sind Beispiele und keine Kalibrierempfehlung.

## Lesen, Schreiben und Profilwahl

![Dunkle Ansicht mit Demo-Filament, Materialcode, Farbe und Restmenge](screenshots/main-dark.png)

## Zwei Tags derselben Rolle

![Helle Ansicht mit getrennten Lese- und Schreibbestätigungen](screenshots/two-tags-light.png)

## Etiketten aus Profilwerten

![40-mal-30-mm-Etiketten mit Filterung nach Hersteller, Düse und Material](screenshots/labels-light.png)

## Gespeicherte Slicerprofile vergleichen

![Drei Gruppen für neue, geänderte und unveränderte Demo-Profile](screenshots/profile-sync-dark.png)

## Erstellung und Bilddaten

`tools/capture_screenshots.py` öffnet die echte App mit simulierten Geräten und
temporären Einstellungen. Es erfasst ausschließlich das App-Fenster und speichert
die Bildpixel erneut als PNG, ohne EXIF, Kommentare, Zeitstempel oder Dateipfade
in Bildmetadaten zu übernehmen. Die Bilder wurden vor Veröffentlichung visuell
geprüft. Die normale App und der Druckerdienst werden dadurch nicht verändert.

Reproduzierbar auf einem Linux-Entwicklungsrechner mit Tk, Pillow, Xvfb und
ImageMagick; die letzten beiden Programme sind nur für die Screenshot-Erstellung
erforderlich:

```sh
xvfb-run -a --server-args="-screen 0 1400x1550x24" python tools/capture_screenshots.py ./demo-screenshots
```

Die Bildschirmaufnahmen wurden für dieses Projekt erstellt. Für eigenen
Projektcode und diese Dokumentationsbilder gilt die Projektlizenz; Hinweise zu
den in der App verwendeten Fremdkomponenten stehen in
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
