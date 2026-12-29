# Bedienanschlüsse von Luma

Die Namen bezeichnen Pfade in der Konfiguration oder Ereignisse im vorhandenen Modul. Lampen und Schalter werden über die logischen Ressourcen aus Prisma gewählt. Bei offener Einrichtung bleibt die Automatik aus.

## Regeln

| Name | Bedeutung und Werte | Start | Grundlage |
|---|---|---|---|
| `groups[].living` | Gruppe im Wohnbereich, ja/nein. Ohne Markierung nehmen alle teil, mit Hinweis im Grund. | nein | §5.3 D4 |
| `sources.<Quelle>.groups` | Zusätzliche Gruppen aus der Gruppenliste für Theater, Pause und Screen Harmony | leer | §5.3 D4 |
| `bias_switch` | Schalter aus resources, ausschließlich nach bestätigtem device.power. Unbekannt lässt ihn unverändert. | leer | R13 |
| `pause_light.delay_s`, `brightness_percent` | Sekunden und Prozent der Phasenhelligkeit, nur wach | 5, 20 | R15 |
| `waking.lamps`, `groups[].ceiling` | Wecklampen haben Vorrang vor Arbeitslicht. Anrufe bleiben wirkungslos. | leer, nein | §5.1 D2 S32 |
| `light_choice` | Wahl theater oder immersive. Quelle, Titel- oder Sitzungswechsel beenden sie. Grund zeigt aktive Wahl. | keine | R14 |
| `room_controls` | Bereich aus Gruppen, Übergang vom Taster zu an, aus, Aus aufheben. Ereigniskennung und Gültigkeit aus dem Ereignis. | leer | E10 T1 R31 |
| `simulate` (Ereignis test) mit `values.phase` und `values.clock` | Eine der zwölf Detailphasen und optionale Uhrzeit HH:MM (UTC). Gründe aus der Simulation, Frist läuft in Echtzeit. | echte Eingänge | §7.3 |

## Farben

| Name | Bedeutung und Werte | Start | Grundlage |
|---|---|---|---|
| catalogue.base, .manual, .disabled | RGB-Tripel 0–255 nach Farbkennung, Nuancen mit Suffix .1 bis .5, deaktivierte Nuancen als Liste. Für Neuberechnung die gewünschte manuelle Abweichung entfernen. | zehn Grundfarben, drei automatische Nuancen je Farbe | §4.1 |
| catalogue.strength | balanced oder subtle | balanced | §4.1 |
| colour_profiles[].xy, lamp_colour.xy | XY-Paar je Farbe im Profil bzw. je Lampe und Farbe, Summe höchstens 1. Einzellampe gewinnt. | leer | D6 T3 |
| colour_profiles[].locked, light_sources.lock_distance | gesperrte Farbkennungen und Mindestabstand ΔE2000 | leer, 10 | R19 |
| lamp_colour.fields, pc_fields | Liste mit lamp und field 1–5, sonst Gesamtbild. Ordner nutzen die TV-Liste. | leer, PC ohne eigene Zuordnung erbt bisherige Felder | S34 |
| tones, tone_choices | Name → Definition wie kelvin (static, ramp, swing), Phasenname → Name | leer, bisherige Phasenwerte | §4.4 |
| test mit action colour | colour, lamps oder profile, optional xy. Grund zeigt Ziel, Vorher und Nachher für die erste Lampe. Nach Vergleich XY als Profil- oder Lampenkorrektur speichern. | aus, stop oder 60 min ohne Änderung | §7.2 |
| test mit action folder | folder und lamps oder profile für gespeicherte Bilder | aus | §7.2 |
| light_sources.screen_min_change, screen_fade_s, screen_jump_ms, black_hold_s | XY-Abstand in Tausendsteln, Übergang in Sekunden, Sprung in ms, Schwarzfrist in Sekunden. Gemessener Takt begrenzt den Übergang. | 20, 3, 400, 30 | R22–23 |
| Einrichtung | Gründe nennen fehlende Überblendung und reine Schalter aus gemeldeten Fähigkeiten | automatisch | R19 R23 |

## Bildordner und Anlässe

| Name | Bedeutung und Werte | Start | Grundlage |
|---|---|---|---|
| GET und PUT auf api/v1/plugins/luma/sequences | Auflisten und mit plugin=luma, key und revision anlegen (0), umbenennen (name), ersetzen (frames), Zeiten ändern, löschen (delete). Metadaten ohne Raster zurück. | interval_ms 15000, fade_ms 5000 oder kürzer | R34 |
| importFrames(files) in ui/import.mjs | ZIP und Einzeldateien in numerischer Reihenfolge als frames übernehmen. Vor dem PUT vollständig prüfen. | keine Dateien | §4.3 |
| light_sources.roles | Schlüssel für spring, summer, autumn, winter, standard und sunrise. Voreinstellungen sind vorab gemessene Farbfolgen. Ersetzen durch Upload mit gleichem Schlüssel, erste Revision 0. Sonnenaufgang hält das letzte Bild. | gleichnamige Schlüssel | D5, R7 |
| light_sources.occasions | Rangliste mit name und source. Leere Zuordnung überspringen, weitere Namen aus Prisma ergänzen. | Partytag und einzelne Tage vor Zeiträumen | E9, O26 |
| light_sources.weekly | Liste von Ordnerschlüsseln je Jahreszeit, ab Kalenderwoche 1 zyklisch | leer | §4.3 |
| sources.<Quelle>.standard und .menu | standard, theater, immersive oder Ordnerschlüssel. Live nur über screen und pc. | standard, Menü erbt | §5.3 |
| Rückfall | Quelle, später Cover, Anlass, Jahreszeit, Standardbild, Notfallbild. Warum meldet Ausfälle. | automatisch | R18 |

Beim Update bleiben bisherige Ordnerschlüssel erhalten. Die externen Bildfarben-Zuordnungen und Aktiv-Schalter liefern keine lokalen Bilder. Importiere die Folge erneut mit demselben Schlüssel. Vor dem Löschen die Verwendungen in Rollen, Wochenlisten, Anlässen und Medien prüfen. Die vorbereitete Importfunktion benötigt noch die separat beauftragte Oberfläche.

### Prüfnachtrag (§4.3, R7, R22, R34)

- `waking.sunrise_s` bestimmt die Zeit bis zum letzten Bild (60–14400 Sekunden, Startwert 1800), getrennt von `waking.duration_s`. Pro Schritt mindestens eine Sekunde. Das letzte Bild bleibt stehen.
- Ordnerintervall ab 1000 ms, Testordner über eigenen Messplatz. Die simulierte Uhrzeit ist UTC.

## Anwesenheitssimulation (§5.6, D7, R16, R17, R32, S30)

- `presence_simulation` (Ja/Nein, Start Ja) erlaubt Aufzeichnung und Wiedergabe. Leer sind anfangs alle sieben Plätze. Die Tabelle `evenings` enthält Zeitabstände ab Dunkelheit in Millisekunden und die tatsächlichen Lichtwerte. Ein ausgeschaltetes Licht fehlt im jeweiligen Bild. Alte An/Aus-Abende ohne Farbverlauf zählen nach D7 nicht.
- Ereignis `evening` mit `weekday` (0 Montag bis 6 Sonntag) und `action`. `replace` merkt den Austausch vor und erhält den bisherigen Abend bis zum Abschluss. `clear` leert den Platz und beendet die Vormerkung. Die Antwort nennt den Stand aller sieben Plätze. Bei gleichem Abstand hat der frühere Wochentag Vorrang.
- `evening_spread_min` (0–120, Start 15) streut das Ende des Ersatzabends um den Beginn der frühen Nacht. Für ein vorgezogenes Ende braucht Luma vorab `presence.simulation.early_night_start`. Fehlt die Vorschau, kann ein früheres Ende erst beim Phasenwechsel erkannt werden. `operating_day` ist der Betriebstag im ISO-Datumsformat, sonst zählt das Datum von `dark_since`.

## Bildausschnitt und Warum (§8, §9)

- `screens.screen` (TV) und `screens.pc` (Monitor) sind zunächst leer. `width_cm`, `height_cm` beschreiben die sichtbare Fläche in cm (1–10000). Ohne gemessene Maße gilt das Rechenbeispiel aus #57 mit 170,5 × 95,9 cm. Für jeden Bildschirm die tatsächlichen Maße eintragen.
- `cm` enthält links, oben, rechts und unten jeweils 0–20 cm in ganzen Schritten, Start 3. `areas` enthält die fünf Rechtecke in Feldreihenfolge aus §9, jeweils links, oben, rechts, unten zwischen 0 und 1. Vorgabe sind die fünf Felder aus `design/picture.py`.
- Ereignis `framing` mit `source` (screen oder pc) und `action`. `read` liefert die wirksamen Anteile und Felder, `save` setzt `cm` und/oder `areas` für die aktuelle Wiedergabe, `reset` stellt die Quellenvorgabe wieder her. Fehlt der Schlüssel oder passt die Quelle nicht, wird nichts gespeichert. Antwort über `light_source`. Die zurückgegebene `binding` beim Speichern und Zurücksetzen mitsenden, damit ein zwischenzeitlicher Titelwechsel den Vorgang abbricht. Die Tabelle enthält nur die Kombination aus Bildschirm und Fingerabdruck des opaken Schlüssels mit den Einstellungen. Der exakte Zuschnitt vor der Verkleinerung und der geschützte Einzelabruf sind bei Bildfarben offen. Lokal werden die Zellmittelpunkte des verfügbaren Rasters ausgewertet.
- `reasons[0].need.per_lamp` enthält bei laufendem Betrieb je logischer Referenz Regel, Grund, Vertrag, Feld, Status, Wert, Gruppe und Schaltwunsch. Unbekannte Werte bleiben leer. Keine Klartexttitel.
