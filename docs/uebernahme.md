# Übernahme aus dem Bestand

Nachweis zur Übernahmematrix aus [Lastenheft §10](lastenheft-luma.md) ([#22](https://github.com/levtos/luma/issues/22)). Stand `0.1.0-beta.4`. `benni_light_policy` und `benni_scene_presets` bleiben unverändert und sind der Rückweg.

## Deine Einstellungen

Auf deinem Rechner, mit einer JSON-Datei der alten Einstellungen (zum Beispiel dem Diagnose-Download von `benni_light_policy`):

```
python scripts/import_light_policy.py alte-einstellungen.json
```

Das Skript liest nur das Helligkeitsprofil, sendet nichts und zeigt für jeden alten Wert, wohin er gegangen ist. Den Abschnitt am Ende trägst du in die Luma-Einstellungen ein.

## Matrix

| Inhalt | Umgang | Nachweis |
|---|---|---|
| Prioritätskette | neu gebaut | `tests/replay/`, `tests/unit/test_testmode.py` |
| Helligkeitsprofile | Import | `scripts/import_light_policy.py`, `tests/unit/test_takeover.py` |
| Kelvin-Werte | in Luma als Vorgaben und je Phase einstellbar; feste Sonderwerte (Homeoffice 5000 K, Wecken) stehen unter „Modi“ und „Wecken“ | `tests/replay/` |
| Raumtaster | neu gebaut; Zuordnung in Luma von Hand | `tests/replay/` |
| Flur und Bad | neu gebaut | `tests/replay/`, `tests/unit/test_takeover.py` |
| Gruppenzuordnung | **nicht importiert**: Luma nutzt die Lichtgruppen aus Prisma, die alten Gruppen nennen Entitäten | von Hand |
| Geräteprofile und Korrekturen | **nichts zu importieren**: die alten Integrationen speichern keine; Farbsperren je Profil trägst du in Luma ein | `tests/unit/test_colours.py` |
| Gaming- und Titel-Zuordnung | Wahl je Medienquelle von Hand; **je Titel noch nicht**, Prisma liefert keinen Titelschlüssel | `tests/unit/test_colouring.py` |
| Paletten, Smart Shuffle, Looks, Szenen | durch Bildordner und Immersiv ersetzt | `tests/unit/test_colouring.py` |
| `apply_look`, `stop_look`, Look-Schalter, Vorschau | bewusst nicht nachgebaut | – |

## Bekannte Fehler aus §10

| Fehler im Bestand | In Luma | Nachweis |
|---|---|---|
| G06 Musik-Sperre kennt `music` nicht | es gibt keine Musik-Sperre; Musik ist die Quelle „HomePods“ ohne Bild und lässt das Licht an | `test_takeover.py`: `test_music_leaves_the_light_on` |
| G17 Flur, Bad, Ring ohne Startprüfung | Flur und Bad prüfen ab der ersten Auswertung; den Ring steuert Luma nicht | `test_takeover.py`: Bad nach Neustart |
| `provisional_sleep` schaltet hart aus | nur bestätigter Schlaf schaltet aus | `test_takeover.py` |
| `look_found=false` ungeprüft | entfällt mit den Looks; ein Ordner ohne Bild gibt an die nächste Quelle ab | `test_colouring.py` |
| R43 Bad-Frist verlängert sich bei Aktivität | feste Frist ab dem Einschalten | `tests/replay/` |
| D65 Division durch null am Weißpunkt | Schwarz bekommt den Weißpunkt | `test_takeover.py` |
| Dynamischer Loop bricht bei fehlendem Lampenzustand ab | keine Schleife; jede Lampe wird für sich behandelt | `test_takeover.py` |
| `rgbww` fehlt im RGB-Test | gilt als Farblampe | `test_takeover.py` |
| Kelvin ohne Gerätegrenzen | wird auf die Grenzen der Lampe gekappt | `test_takeover.py` |
