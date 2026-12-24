# Änderungen

## Unreleased

- Luma entscheidet jetzt, ob Licht brennen darf: nur, wenn du zu Hause bist und der Raum dunkel ist. Ist es wieder hell, brennt das Licht noch mindestens 15 Minuten.
- Beim Gehen leuchtet das Licht 30 Sekunden nach. Nach „Wohnung verlassen“ bleibt es aus, bis eine neuere Rückkehr bestätigt ist. Meldet Prisma deine Ankunft, geht das Licht sofort an.
- Beim Schlafbeginn gehen die Lampen einmal aus, auch von Hand geschaltete. Während du schläfst, schaltet Luma nichts von selbst ein. War Luma beim Einschlafen nicht erreichbar, gehen nachträglich nur Lampen aus, die Luma selbst eingeschaltet hat.
- Von Hand geschaltete Lampen lässt Luma in Ruhe, bis du schläfst oder wirklich weg bist. Ist unklar, wer eine Lampe zuletzt geschaltet hat, überstimmt Luma sie nicht.
- Nachleuchten und Mindestbrenndauer sind in den Einstellungen änderbar.
- Luma bildet aus Tagesphase und Lichtgruppen je Lampe genau einen Lichtwunsch: Die kleinere Gruppe gewinnt, bei gleicher Größe die eingestellte Reihenfolge (mit Hinweis). Die Helligkeitskorrektur einer Gruppe wirkt einmal. Lampen ohne Gruppe bleiben unberührt.
- Gruppen lassen sich je Haupt- und Detailphase freigeben. Eine nicht freigegebene Lampe wird nur ausgeschaltet, wenn keine andere freigegebene oder unlesbare Gruppe sie braucht.
- Helligkeit und Farbton sind je Haupt- und Detailphase einstellbar. Der Farbton kann fest sein, ab Phasenbeginn verlaufen oder pendeln, begrenzt auf den Bereich der Lampe.
- Bei unklarer Tagesphase bleibt brennendes Licht, wie es ist. Neu einschaltendes Licht nimmt die letzte gültige Phase.
- Luma verlangt jetzt Kaleido 0.1.0-beta.6 (SDK 0.2.0). Lampen werden in den Einstellungen ausgewählt.
- Die Qualitätsmatrix ist als Datentabelle angelegt: je Regel und gelesenem Eingang eine Zeile, was bei gültig, gehalten, veraltet, unbekannt und nicht anwendbar geschieht und was nach einem Neustart gilt. Ein Test erzwingt genau eine Zeile je Regel und Eingang, ein zweiter, dass `docs/qualitaetsmatrix.md` aktuell ist.
- Unbekannte Anwesenheit gilt standardmäßig als anwesend und ist über „Anwesenheit unbekannt gilt als“ umstellbar. Der Kalender-Tagesart „Abwesend“ ersetzt keine Anwesenheit. Die Sperre nach „Wohnung verlassen“ bleibt auch bei unbekannter Anwesenheit bestehen.
- Ohne gültige Tagesphase gilt die letzte gültige, sonst ein neutraler Startwunsch (Standard 4000 K, 50 %, in den Einstellungen änderbar).
- Solange die Einrichtung nicht abgeschlossen ist, ist Luma aktiv, wünscht aber nichts.
- Die Begründungen kennen jetzt alle Regelnamen der Matrix.
- Luma ist als leeres Kaleido-Plugin angelegt: Es lädt im Kaleido-Worker, wünscht noch kein Licht und sendet nichts.
- Die Einstellungen kennen „Einrichtung abgeschlossen“ und „Anwesenheit unbekannt gilt als“ (Standard: anwesend).
- Der Fachzustand wird in einer eigenen Tabelle des Plugins gespeichert und trägt einen Formatstand.
- Die CI prüft Lint, Format, Typen, Tests, Manifest, Datenschutz und die Migration gegen PostgreSQL.
- Luma erscheint erst nach Phase L7 als Version. Bis dahin gibt es keine Veröffentlichung.
