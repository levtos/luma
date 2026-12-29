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
