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
