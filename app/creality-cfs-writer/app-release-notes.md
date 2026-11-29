**3.8.2 · 28.11.2026 · Startanzeige und sichtbarer Synchronisierungsfortschritt**

- Kleines Startfenster in der gewählten Ansicht. Module und gespeicherte
  Einstellungen laden im Hintergrund; anschließend werden Drucker und Profile geprüft.
- Sichtbarer Ladebalken auf allen Hauptfenster-Unterseiten, auch beim Slicerabgleich.
  Echte Profilzahlen ergeben einen Fortschritt, unbekannte Dauer eine laufende Animation.
- Anfangs bereits als unbestimmt angelegte Balken starten nun zuverlässig.
- Wiederholte lokale Profilzuordnungs-Abfragen vermeiden erneutes Lesen und Validieren.
  Gespeicherte Änderungen, Dateiaustausch, beschädigte und gelöschte Dateien werden
  weiterhin bei der nächsten Abfrage erkannt. Slicerwerte behalten Vorrang.
- Druckerdienst bleibt 2.1.0, Arduino-Bridge bleibt 1.1.0.
