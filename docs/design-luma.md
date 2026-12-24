# Design Luma (L0.1)

> **Stand:** 19.12.2026 · **Issue:** [luma#1](https://github.com/Levtos/luma/issues/1) · **Agent:** Claude Code (levtos-claude) · **Status:** Entwurf, wartet auf Claude-Review und Go von Benni
> **Grundlage:** [Lastenheft](lastenheft-luma.md) (LH), [Umsetzungsplan](umsetzungsplan-luma.md) (UP), Kaleido `main` [`ff3547a`](https://github.com/Levtos/kaleido/tree/ff3547a) (0.1.0-beta.5, SDK 0.1.0), Prisma `main` [`d59f2cb`](https://github.com/Levtos/prisma/tree/d59f2cb) (1.2.0).
> **Inhalt:** nur Entwurf, kein Produktivcode. Was das Lastenheft entscheidet, steht hier nur als Verweis.

## 1. Kurzfassung

- Luma ist **ein** Kaleido-Plugin mit **einem** reinen Fachkern. Bilder werden außerhalb des Fachkerns zu Farben verrechnet; der Fachkern sieht nur fertige Farbfolgen.
- Eine Auswertung läuft immer gleich ab: Fakten bewerten → Ereignisse anwenden → Fristen prüfen → Regelkette → ein Gewinner je Lampe → Farbe → Soll-Ist → Begründung.
- Alles, was einen Neustart überstehen muss, steht im Fachzustand: Ausnahmen, absolute Fristen, laufende Ausführungen, Ereigniszeiger.
- **L0.2 und L0.3 sind mit Kaleido Beta 5 baubar.** Für spätere Phasen fehlen Kaleido-Fähigkeiten. Bekannt waren K-B, K-C und K-D. Neu gefunden sind vor allem der Licht-Sendeweg, der Bedienweg aus der Oberfläche, eigene Fachtabellen und die Sperre nach unklarem Ausgang. Benni hat dafür am 19.12.2026 zwei Pakete als Gates freigegeben: **K-E „Lichtbetrieb“** ([kaleido#26](https://github.com/Levtos/kaleido/issues/26)) vor L1 und **K-F „Fachdaten“** ([kaleido#27](https://github.com/Levtos/kaleido/issues/27)) vor L3.2 (§11).
- Es bleibt eine echte Frage (§12).

**Lesart:** „B1“ bis „B14“ sind Befunde aus §11. `tbd.…` ist ein Platzhalter für einen Vertrag, den Prisma noch nicht liefert; den endgültigen Namen legt Prisma fest.

## 2. Entwurfsregeln aus dem Kaleido-Rahmen

Diese Regeln folgen aus dem heutigen Kern und gelten für jedes Baupaket.

| # | Regel | Grund |
|---|---|---|
| D1 | Der Fachkern ist `evaluate(inputs, configuration, state, now, feedback)`, ohne I/O, Uhr, Zufall oder globale Variablen. | K4; sonst kein Replay |
| D2 | Ein Sollwert (`Desired.value`) steht in jeder Auswertung, eine **Aktion nur in der Auswertung, die senden soll**. | Der Kern sendet dieselbe Aktion nicht erneut, solange sie unverändert im Soll steht. Eine Wiederholung braucht dazwischen eine Auswertung ohne Aktion oder ein `Once` mit neuer Kennung |
| D3 | Höchstens **eine** Aktion je Lampe und Auswertung. | Rückmeldungen nennen nur Korrelation und Ressource; die eigene Korrelation kennt der Fachkern nicht |
| D4 | Nach jeder Aktion wird eine Prüffrist gesetzt (`due_at`). | Eine Rückmeldung allein löst keine Auswertung aus |
| D5 | „Angefordert, aber keine Rückmeldung“ heißt **unbekannt**, nie „gesendet“. | Eine neuere Auswertung bricht das Senden der restlichen Lampen ab |
| D6 | Fristen sind absolute UTC-Zeitpunkte; Abläufe (Diashow, Wecken, Simulation) sind Funktionen aus Startzeit und `now`. | K4 Nr. 4, K7 |
| D7 | Zustand ändert sich nur bei einem fachlichen Wechsel. Kein „zuletzt ausgewertet“, kein mitlaufender Zähler. | Jede Zustandsänderung erzeugt einen Journaleintrag |
| D8 | Zustandszahlen sind Ganzzahlen (Farbort × 10 000, Helligkeit 0–255, Millisekunden). | Werte müssen unverändert durch `jsonb` kommen |
| D9 | Zustandsschlüssel enthalten keine geschützten Wörter (z. B. `token`, `secret`, `cookie`). | Der Kern lehnt sie ab |
| D10 | Das Konfigurationsschema wird nur additiv erweitert, jedes neue Feld hat einen Standardwert. | Nur so bleiben ältere Exporte importierbar |

## 3. Modulaufbau

### 3.1 Paketbaum

```text
luma/
  manifest.json              pyproject.toml   uv.lock   CHANGELOG.md   NOTICE
  migrations/001_state.sql
  ui/luma.mjs                vorgebaute Ansicht, höchstens 1 MiB
  src/kaleido_luma/
    __init__.py              evaluate() als einziger Einstieg, Ablauf aus §3.3
    facts.py                 Feldumschlag → typisierte Fakten
    quality.py               Qualitätsmatrix als Daten plus Auswertung
    settings.py              typisierte Sicht auf die Konfiguration
    state.py                 Fachzustand laden, prüfen, schreiben
    rules/
      chain.py               geordnete Prioritätskette (LH §5.1)
      gates.py               Raum dunkel, Mindestbrenndauer, Kommen und Gehen
      manual.py              Ausnahmen, Rücksetzgrenzen, Raumtaster
      modes.py               Private Time, Date, Homeoffice, Arbeitslicht, Anruf
      areas.py               Flur und Bad
      media.py               Quellenwahl, Umschalter, Pause-Licht
      sleep.py               Sleep, Nachtweg, Waking
      presence_sim.py        Aufzeichnung und Nachspielen
    design/
      wish.py                Freigabe, Helligkeit, Kelvin, ein Gewinner je Lampe
      colour.py              Umrechnung, Farbabstand, Gerätegrenzen
      catalogue.py           Katalog, Nuancen, Profile, Korrektur, Farbsperren
      source.py              Lichtquelle, Anlass-Rangliste, Rückfallkette
    execution.py             Soll-Ist, laufende Überblendung, Wiederholung
    explain.py               Regel-IDs, Begründungen, nächste Frist
    prepare/                 Aufbereitung, läuft nie in evaluate()
      raster.py              Rand, Messbereiche, Mittelwerte, Schwarzprüfung
      folder.py              Bildfolge → versionierte Farbfolge
  tests/
    replay/                  Szenarien als JSON, eine Datei je Fall
    unit/  contract/  prepare/  inventory/
```

Die Dateien entstehen erst in der Phase, die sie braucht. L0.2 legt nur Einstieg, `facts`, `settings`, `state` und `explain` an, L0.3 ergänzt `quality`.

### 3.2 Abhängigkeitsrichtung

`facts, settings, state` ← `rules` ← `design` ← `execution` ← `explain` ← `evaluate`

- Importe gehen nur von rechts nach links. `rules` kennt keine Farben, `design` keine Prioritäten, `execution` keine Gründe. So bleibt die frühere Trennung Funkel/Pinsel intern erhalten (LH §1, K2).
- `prepare` importiert nur `design.colour` und wird von `evaluate` nie importiert. Ein Architekturtest prüft beides.
- Jede Regel ist eine reine Funktion `rule(facts, settings, state, now) → Wish | None`. Ein Regelname ist zugleich die Regel-ID in Journal, Replay und Warum-Ansicht.

### 3.3 Ablauf einer Auswertung

| Schritt | Ergebnis | Lastenheft |
|---|---|---|
| 1. Fakten | Je Eingang: Wert, Nutzbarkeit nach Qualitätsmatrix, Beobachtungszeit. Keine eigene Frischeberechnung | §3, R12 |
| 2. Einrichtung | Nicht abgeschlossen → nur ausdrücklich ausgelöste Testaktionen, sonst Ende | §7.1 |
| 3. Grenzen | Rücksetzgrenzen (Sleep-Beginn, wirklich weg, Gegentaste) anhand bestätigter Übergangszeiten | R1, R28, R41 |
| 4. Ereignisse | Taster und Bewegungsflanken in Reihenfolge anwenden, Zeiger fortschreiben | R11, R29, R30 |
| 5. Fristen | Abgelaufene Fristen auswerten; nichts nachspielen | K7, R6, R42 |
| 6. Kette | Wunsch je Lichtgruppe aus der ersten passenden Regel; Flur und Bad mit eigener kurzer Kette | §5.1, §5.7 |
| 7. Lampen | Genau ein Gewinner je Lampe, Nudge einmal, Schutz für Ausnahme und unklare Herkunft | R4, §5.4 |
| 8. Gestaltung | Kelvin oder Bildfarbe, Profil, Sperre, Gerätegrenzen | §4, R19 |
| 9. Ausführung | Vergleich mit Ist und laufender Überblendung → Aktion, Warten oder nichts | §6, R36 |
| 10. Ausgabe | Sollzustand, Begründungen, frühester Zeitpunkt als `due_at`, neuer Zustand | K4, §8 |

**Verhalten einer Lampe in der Ausgabe**

| Lage | Ausgabe |
|---|---|
| Luma will einen Zustand und er weicht ab | Sollwert und Aktion |
| Zustand passt oder Überblendung läuft | Sollwert ohne Aktion |
| Manuelle Ausnahme, Herkunft unklar, nicht erreichbar, ohne Gruppe | Lampe fehlt im Soll, Begründung nennt den Schutz. Weglassen löst nie „aus“ aus |
| Freigabe entfällt, keine andere Regel braucht sie | Sollwert „aus“ mit Aktion |

### 3.4 Was außerhalb des Fachkerns läuft

1. Dekodieren und Verkleinern eines Bildes (höchstens 480 × 270) gehört zu Kaleido: Plugins dürfen keine Bildbibliothek mitbringen.
2. `prepare` macht aus dem Pixelraster je Messbereich einen Farbwert und meldet, ob das Bild vollständig schwarz ist.
3. Der Fachkern erhält nur `Kennung, Sitzung, Frist, Ergebnis, Farben je Lampe`.

Bild, Adresse und Klartexttitel erreichen Fachkern, Zustand und Journal nie (LH §9, R33). Wie Kaleido Schritt 1 und 2 aufruft, ist offen (B2, B3).

## 4. Fachzustand

Jeder oberste Schlüssel ist eine Zeile in `plugin_state` und wird nur bei Änderung geschrieben.

| Schlüssel | Inhalt | Ende | Nach Neustart | ab |
|---|---|---|---|---|
| `revision` | Formatstand des Zustands | – | prüfen, vorwärts umrechnen | L0.2 |
| `last_phase` | letzte gültige Haupt- und Detailphase | nächste gültige | bleibt, nur für neues Einschalten (§5.0) | L1.1 |
| `exceptions` | je Lampe: Beobachtungskennung, Zeit, Art | Gegentaste, Sleep, wirklich weg | bleibt | L1.3 |
| `reset_bounds` | je Lampe: Grund und Zeit der letzten Rücksetzung | nächste Rücksetzung | bleibt | L1.3 |
| `burn` | je Raum: bestätigtes automatisches Einschalten | Licht aus | Frist läuft weiter (R42) | L1.2 |
| `departure` | Beobachtung „Wohnung verlassen“, Ende Nachleuchten, Sperre | neuere Rückkehr | bleibt (R40) | L1.2 |
| `sleep` | Schlafepisode, Hard-Off erledigt | Ende der Episode | kein zweiter Hard-Off (R1) | L1.2 |
| `execution` | je Lampe: Ziel, Zielgeneration, erwartetes Ende, Versuche, Ergebnis | Ziel bestätigt oder abgelöst | Ergebnis gilt als unbekannt, dann Soll-Ist | L1.3 |
| `room_overrides` | je Tasterbereich: an, aus oder beendet, Ereigniskennung, Zeit; die Zeit bleibt auch beendet und beantwortet ältere Handbedienung. Kein eigener Ereigniszeiger: Kaleido liefert jedes Ereignis genau einmal und spielt nichts nach | „an“: „aus“, Sleep, Eltern, Wohnung verlassen, wirklich weg; „aus“: „an“, Sleep, wirklich weg | bleibt | L2.1 |
| `modes` | je laufendem Modus die Zeit, seit der er gilt | Prisma meldet aus; Arbeitslicht außerdem, wenn die Wohnung danach verlassen wurde | bleibt, bei unklarer Wahrheit nach Qualitätsmatrix | L2.2 |
| `areas` | Flur: Beginn der laufenden oder Ende der letzten Bewegung, beobachtetes Einschalten je Lampe, ausgeschaltete Lampen bis zur nächsten Flanke; Bad: bestätigtes Einschalten | Licht aus und Auto-Off-Zeit vorbei; Bad: Licht aus | absolute Frist läuft weiter (R43) | L2.3 |
| `media` | laufende Medienentscheidung (Quelle, Pause-Licht, unbekannt seit); Umschalter ab L3.2 | „nichts läuft“, andere Quelle, Ablauf der Haltezeit; Umschalter: Sitzungs- oder Titelwechsel | bleibt, die Haltefrist läuft weiter (R14) | L3 |
| `source` | gewählte Quelle, Ordner-Revision, Startzeit der Diashow | Quellenwechsel | Bildnummer aus der Zeit berechnen | L4.3 |
| `screen` | Sitzung, letzte brauchbare Farben, Zahl schwarzer Bilder | Sitzungswechsel, Ausfall | verwerfen (R22) | L5.1 |
| `night_path` | Schritt, Frist, letzte Bewegungskennung | Ende des Ablaufs | abgelaufene Schritte beenden, nichts nachholen | L6.1 |
| `waking` | Episode, Beginn | Awake | an der erreichten Stelle weiter (R7) | L6.2 |
| `presence_run` | Betriebstag, gewählter Abend, Dunkelwerden | Ankunft, Ende des Abends | gleicher Abend, aktuelle Stelle (R32) | L6.3 |
| `recording` | laufender Abend mit Schaltpunkten | Abendende | Ausfall: Abend unbrauchbar (R17) | L6.3 |
| `test` | getestete Lampen, Ende | Taste, 60 min ohne Änderung | Frist läuft weiter | L7.1 |

**Vier Abläufe, an denen sich der Zustand beweisen muss**

- **Manuelle Ausnahme (R41):** Nur eine Beobachtung „manuell“, die **nach** `reset_bounds` liegt, erzeugt eine Ausnahme. Ein stehen gebliebener alter Wert tut es nicht.
- **Ausführung (R36):** `frei → angefordert → läuft → bestätigt`. Ein gleiches Ziel sendet während der Überblendung nichts. Ein neues Ziel erhöht die Zielgeneration und löst ab. Erst nach erwartetem Ende **und** mit frischem Ist folgt ein begrenzter neuer Versuch.
- **Sleep während eines Ausfalls (R1):** Nach dem Wiederanlauf gehen nur Lampen aus, deren Ist zum letzten eigenen Ziel passt und deren Herkunft Prisma als automatisch bestätigt. Alles andere bleibt.
- **Taster „aus“ (R30):** Das Ereignis setzt `room_overrides` vor der Kette. Arbeitslicht schaltet diesen Bereich daher nicht wieder ein.

## 5. Datenmodell

### 5.1 Speicherorte

| Daten | Ort | Begründung |
|---|---|---|
| Einstellungen | Plugin-Konfiguration in Kaleido (versioniert, Export, Import) | K4, K12 |
| Fachzustand | `plugin_state` im Schema `kaleido_plugin_luma` | K4, K7 |
| Wahl je Titel, aufgezeichnete Abende, Farbfolgen der Ordner | eigene Fachtabellen im selben Schema | K12; **braucht B4** |
| Bilder der Ordner | Asset-Pfad in Kaleido | R34; **braucht K-C / B3** |
| Entscheidungen und Ausführungen | Kaleido-Journal | K21; keine eigene Kopie |
| Wahrheiten, Titelliste, Anlässe | nur Prisma | LH §1, §5.3 |

### 5.2 Migrationen

`001_state.sql` (L0.2):

```sql
CREATE TABLE plugin_state (key text PRIMARY KEY, value jsonb NOT NULL);
```

Zielbild der Fachtabellen. Sie werden **erst angelegt, wenn B4 gelöst ist**; vorher kann sie niemand lesen oder schreiben.

```sql
-- L3.2: Wahl je Titel, title_key ist der opake Schlüssel aus Prisma
CREATE TABLE title_choice (
  source     text NOT NULL,
  title_key  text NOT NULL,
  choice     jsonb NOT NULL,
  updated_at timestamptz NOT NULL,
  PRIMARY KEY (source, title_key)
);

-- L4.3: vorab berechnete Farben, nie Bilder
CREATE TABLE colour_sequence (
  folder_id        text NOT NULL,
  folder_revision  integer NOT NULL,
  mapping_revision integer NOT NULL,
  frame_no         integer NOT NULL,
  colours          jsonb NOT NULL,
  PRIMARY KEY (folder_id, folder_revision, mapping_revision, frame_no)
);

-- L6.3: nur logische Lampe, an oder aus, Abstand zum Dunkelwerden
CREATE TABLE evening (
  operating_day date PRIMARY KEY,
  dusk_at       timestamptz NOT NULL,
  end_offset_s  integer NOT NULL,
  events        jsonb NOT NULL
);
```

- `mapping_revision` steigt, wenn sich ein Messbereich oder Geräteprofil ändert. Die alte Folge gilt, bis die neue vollständig ist (R18, R34).
- Bereits ausgelieferte Migrationen werden nie geändert; Kaleido prüft ihre Prüfsumme. Nach einer zusätzlichen Migration startet eine ältere Plugin-Version auf dieser Datenbank nicht mehr. Der Rückweg braucht dann die gesicherte Datenbank (L7.3).

### 5.3 Konfigurationsschema

Ein JSON-Schema mit `additionalProperties: false`, Einheit, Grenzen und Standardwert je Zahl (G3). Abschnitte auf oberster Ebene:

| Abschnitt | Inhalt | ab |
|---|---|---|
| `setup_complete` | Einrichtung abgeschlossen, Standard `false` | L0.2 |
| `unknown_presence` | `present` oder `away`, Standard `present` (Vorgabe Benni 19.12.) | L0.3 |
| `neutral_wish` | 4000 K, 50 % | L0.3 |
| `groups` | Reihenfolge, Freigabe je Phase, Nudge, Rolle (Decke, Nachtweg, Pause) | L1.1 |
| `brightness`, `kelvin` | Werte je Hauptphase, Abweichungen je Detailphase; Definitionen statisch, Verlauf, Pendeln | L1.1 |
| `timing` | Einschalten, Ausschalten, Wechsel, Nachleuchten, Mindestbrenndauer, Wiederholungen, Halten der Medienregel | L1.2, L3.1 |
| `room_controls` | Tasterbereich → Gruppen | L2.1 |
| `modes` | Homeoffice, Anruf, Private Time, Arbeitslicht | L2.2 |
| `hallway`, `bathroom` | Stufen, Schwelle, Auto-Off, Obergrenze | L2.3 |
| `sources` | Standardwahl je Quelle und eigener Menü-Eintrag | L3.1 |
| `catalogue`, `profiles` | Farben, Nuancen, Abweichungen, Sperren, Zuordnung | L4.1 |
| `regions`, `folders`, `occasions` | Messbereiche, Verweise auf Ordner-Revisionen, Rangliste | L4.2/L4.3 |
| `screen` | Takt, Bildrand, Überblendung | L5.1 |
| `night_path`, `waking`, `presence_sim` | Abläufe aus §5.4 bis §5.6 | L6 |

Zahlenwerte aus dem Lastenheft werden unverändert zum Standard. Wo es keinen Wert nennt, gelten diese **änderbaren Startwerte**:

| Wert | Start | Herkunft |
|---|---|---|
| Helligkeit Morgen / Tag / Abend / Nacht | 100 / 100 / 86 / 39 % | Bestand 255/255/220/100; Detailphasen erben, Prüfung mit O28 |
| Private Time / Homeoffice | 31 / 86 % | Bestand 80/220 |
| Deckenlampe bei Arbeitslicht und Anruf | 100 % | „hell“ |
| Nachtweg | 2700 K, 5 % | „warmweiß, sehr gedimmt“ |
| Flur Wach / Nacht | 4000 K, 60 % / 2700 K, 10 % | Anhalt aus §5.7 |
| Einschalten, Wechsel, Ausschalten | 15 s, 12 s, 3 s | Rahmen aus §6 |
| Wiederholung | 2 Versuche, 10 s Abstand, Toleranz 5 % Helligkeit | „begrenzt, editierbar“ |
| Medienregel bei unbekanntem Gerät oder unbekannter Wiedergabe halten | 5 min | Review 24.12., §5.3 im Lastenheft |

Ungültige Verweise (gelöschte Gruppe, fehlende Ordner-Revision) lassen nicht die ganze Auswertung scheitern. Sie schalten nur die betroffene Stelle ab und erscheinen als Begründung.

### 5.4 Größenrechnung

Synthetisches Modell: 20 Lampen, 12 Gruppen, 60 Farben, 60 Abende, 120 Bilder je Ordner. Grenzen: 128 KiB je Auswertung (Eingänge, Konfiguration, Zustand), 48 KiB Konfiguration.

| Teil | Größe |
|---|---|
| Eingänge | 23 KB |
| Zustand ohne Aufzeichnung | 5 KB |
| Konfiguration ohne Titel | 9 KB |
| 200 Titel mit eigenem Bildrand / zusätzlich eigenen Messbereichen | 22 / 65 KB |
| 60 Abende | 30 KB |
| Farbfolge **eines** Ordners / von acht Ordnern | 29 / 232 KB |

**Folge:** Der Kern passt gut. Farbfolgen passen nicht, und viele Titel mit eigenen Messbereichen sprengen allein die Konfiguration. Beides darf nicht als Ganzes in jede Auswertung. Der Fachkern braucht nur den **Ausschnitt**: die Wahl des laufenden Titels, das aktuelle und das nächste Bild, den einen gewählten Abend (B4).

**Journal:** Jeder Bildwechsel ist eine Entscheidung und speichert heute Eingänge, Konfiguration und alten Zustand vollständig. Bei 15 s Takt sind das rund 1 440 Einträge zu etwa 42 KB, also **etwa 60 MB je sechsstündigem Abend** (vor Kompression durch PostgreSQL). Aufbewahrt wird standardmäßig unbegrenzt (K12), siehe B5.

## 6. Manifest-Entwurf

Beispiel für den Stand nach L1 mit einer Lampe, einer Gruppe und gekürztem Konfigurationsschema. In L0.2 sind `inputs` und `resources` leer, und `view` fehlt.

<!-- manifest:start -->
```json
{
  "id": "luma",
  "version": "0.1.0",
  "sdk_version": "0.1.0",
  "producer_id": "kaleido.luma",
  "entrypoint": "kaleido_luma:evaluate",
  "inputs": [
    {"contract": "day.phase", "field": "value", "source": "prisma"},
    {"contract": "presence.location", "field": "value", "source": "prisma"},
    {"contract": "presence.arrival", "field": "value", "source": "prisma"},
    {"contract": "sleep.state_view", "field": "value", "source": "prisma"},
    {"contract": "sleep.flow", "field": "last_sleep_entered_at", "source": "prisma"},
    {"contract": "sleep.flow", "field": "last_sleep_episode_id", "source": "prisma"},
    {"contract": "tbd.room_dark.living", "field": "value", "source": "prisma"},
    {"contract": "tbd.home_left", "field": "observed_at", "source": "prisma"},
    {"contract": "tbd.group_01", "field": "members", "source": "prisma"},
    {"contract": "tbd.group_01", "field": "reachable", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "on", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "brightness", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "colour", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "reachable", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "origin", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "origin_observation", "source": "prisma"},
    {"contract": "tbd.lamp_01", "field": "capabilities", "source": "prisma"}
  ],
  "resources": {
    "tbd.lamp_01": ["light.turn_on", "light.turn_off"],
    "tbd.lamp_bath": ["switch.turn_on", "switch.turn_off"]
  },
  "config_schema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "setup_complete": {"type": "boolean", "default": false, "title": "Einrichtung abgeschlossen"},
      "unknown_presence": {"type": "string", "enum": ["present", "away"], "default": "present", "title": "Anwesenheit unbekannt gilt als"}
    }
  },
  "config_revision": 1,
  "legacy": "benni_light_policy, benni_scene_presets",
  "storage_revision": 1,
  "view": {"entrypoint": "luma.mjs", "design_system_version": "0.2.0", "title": "Luma"}
}
```
<!-- manifest:end -->

- **Eine Lampe = eine Ressource.** Steuerziel, Ist und Herkunft hängen am selben Vertrag (K8, prisma#277). Das Feld `entity_id` liest nur Kaleido zur Auflösung; als Eingang ist es verboten.
- **Gruppen sind keine Ressourcen.** Sie liefern Mitglieder und Freigabe. Gesendet wird je Lampe genau ein Wunsch (R4).
- **Aktionen:** `light.*` mit Helligkeit, Kelvin oder Farbort und Überblendung, `switch.*` für reine An/Aus-Lampen (R43). Die Parameter sperrt Kaleido heute (B6).
- **Lampennamen** im Repository sind neutrale Plätze (`lamp_01`). Die Zuordnung steht nur in Prisma.

### 6.1 Eingänge je Bauphase

| ab | Eingang | Stand |
|---|---|---|
| L1 | `day.phase` mit zwölf Detailphasen | Vertrag da, M9.2 fehlt (prisma#266) |
| L1 | Raum dunkel je Raum | fehlt (prisma#275) |
| L1 | Lichtgruppen | fehlt (prisma#276) |
| L1 | Lampe: Ist, Herkunft mit Beobachtung, Fähigkeiten, Ziel | fehlt (prisma#277) |
| L1 | `presence.location`, `.arrival`, `.departure`, `presence.benni.arrived_recently` | vorhanden, Prüfung E7 |
| L1 | „Wohnung verlassen“ mit Zeit | fehlt (prisma#278) |
| L1 | `sleep.state_view`, `sleep.flow` | vorhanden, für Sleep-Sperre und Hard-Off |
| L2 | Ereignisstrom Raumtaster (`button.events.v1`) | in Prisma 1.2.0 fertig, Live-Abnahme offen; Kaleido liest ihn nicht (K-B) |
| L2 | Flur: Bewegungsflanken, eigener Helligkeitswert | fehlt (prisma#278, #275) |
| L2 | Arbeitslicht, Homeoffice | fehlt (prisma#283) |
| L2 | `media.private_time`, `media.date_time`, `communication.call.active` | vorhanden, Prüfung E15 schon in L1 |
| L3 | `media.lead_device`, Sitzung, Titelschlüssel, „pausiert“ | teilweise (prisma#285, #279) |
| L3 | `media.activity` (Menü) | für PS5 vorhanden, andere Quellen vor L3 prüfen |
| L4 | `season.meteorological`, berechnete Anlässe, Partytag | Jahreszeit da, Rest fehlt (prisma#280) |
| L4 | Cover: Identität, Revision, Art, Qualität | fehlt (prisma#273) |
| L5 | Farbwerte aus Fernseh- und PC-Bild | fehlt (prisma#274, K-D) |
| L6 | Waking-Beginn, Lichtschritt von Somnus | Mapping bestätigt, Umsetzung prisma#286; Lichtschritt kaleido#24, nicht blockierend |
| L6 | Simulationsrahmen mit Dunkelwerden und Betriebstag | anzupassen (prisma#282) |

Vertragsnamen und Felder werden zu Beginn jeder Phase gegen Prisma geprüft (G2). Ein fehlender Vertrag wird im Issue gemeldet; `tbd`-Namen dürfen nicht in ein ausgeliefertes Manifest.

## 7. Qualitätsmatrix: Form und Grundregeln

Die vollständige Matrix ist Ergebnis von L0.3. Dieses Design legt die Form fest: `quality.py` enthält sie als Daten, je Zeile `Regel, Eingang, Verhalten bei valid | held | stale | unknown | not_applicable, Wiederanlauf`. Ein Test verlangt, dass jede Regel und jeder von ihr gelesene Eingang genau eine Zeile hat.

| Eingang fehlt oder ist unklar | Verhalten | Quelle |
|---|---|---|
| Tagesphase | Brennendes bleibt; neu Einschaltendes nutzt die letzte gültige Phase, ganz ohne Phase den neutralen Wunsch | §5.0, R12 |
| Anwesenheit | gilt als **anwesend**, umstellbar. Die Kalender-Tagesart „Abwesend“ zählt nicht als Anwesenheit | [luma#3](https://github.com/Levtos/luma/issues/3), 19.12. |
| Raum dunkel | Prisma nutzt seinen Außen-Rückfall. Ist auch der unklar: nichts neu einschalten, nichts wegen Helligkeit ausschalten | §5.2 |
| Schlafzustand | kein neuer Hard-Off, kein neues Wecken; eine laufende Sperre bleibt bis zum bestätigten Wechsel | R1, R12 |
| Herkunft einer Lampe | Lampe geschützt; bleibt die Herkunft unklar, wie bei manueller Ausnahme bis Gegentaste, Schlafbeginn oder „wirklich weg“ nach der Beobachtung | §5.4, R12 |
| Ist oder Erreichbarkeit | keine Aktion auf diese Lampe | §5.4 |
| Führendes Gerät oder seine Wiedergabe | laufende Medienregel derselben Quelle befristet halten (Start 5 min, eine gemeinsame Frist), sonst keine; kein Rückgriff auf andere Quellen | §5.3, R14 |
| Bild | Haltefrist, dann Rückfallkette | §9, R35 |

**Sperre nach „Wohnung verlassen“ (Benni, 19.12.2026):** Wird die Anwesenheit danach unbekannt, bleibt das Licht aus. „Unbekannt gilt als anwesend“ ist keine bestätigte Rückkehr und hebt die Sperre aus R40 nicht auf. Das gilt auch, wenn der Standardwert `present` ist. Pflichtfall im Replay von L1.2.

Die Vorgabe vom 19.12. ist jünger als LH §5.6 („letzter gültiger Anwesenheitskontext“) und geht vor. Bewusst hingenommen: Fällt die Erkennung auf einer Reise aus, läuft keine Anwesenheitssimulation.

**Einrichtungsmodus (§7.1):** Kaleido wertet ein Plugin im eigenen Zustand `einrichtung` gar nicht aus; Farbtest und Einmessen wären dort unmöglich. Luma führt deshalb zusätzlich `setup_complete`. Bei `false` ist das Plugin aktiv, gibt aber **keinen** Sollzustand aus, nur Einzelaktionen, die Benni ausdrücklich auslöst. Bis B7 gelöst ist, bleibt auch das leer.

## 8. Teststrategie

### 8.1 Ebenen

| Ebene | Prüft | ab |
|---|---|---|
| Einheit | Umrechnung, Farbabstand, Gruppenauflösung, Fristen | L1 |
| **Replay je Regel** | Sollzustand, Aktion, Regel-ID, Zustand und nächste Frist über mehrere Zeitpunkte | L0.2 |
| Eigenschaften | siehe 8.3, über alle Replay-Fälle und erzeugte Abläufe | L1 |
| Vertrag | Manifest gültig; Eingänge, Ressourcen und Konfiguration passen zum Code; echter Worker lädt das Plugin | L0.2 |
| Datenbank | Migration auf leerem und auf vorherigem Stand, Zustand kommt unverändert zurück | L0.2 |
| Aufbereitung | synthetische Bilder: Verlauf, Grau, fast schwarz, schwarz, Rand | L4.2 |
| Bestand | übernommene Tests laufen gegen Luma (§10) | je Phase, vollständig L7.2 |
| Oberfläche | Ansicht im Kaleido-Host, Desktop und iPhone-Breite | L3.2 |

CI (L0.2): Lint, Format, Typen, Tests, Manifestprüfung, Datenschutzprüfung und Migrationstest gegen PostgreSQL, auf derselben Python-Version wie Kaleido.

### 8.2 Aufbau eines Replay-Falls

- Grundlage ist `Scenario` aus dem SDK: Ausgangszustand, danach Zeitpunkte mit Eingängen, Konfiguration, Rückmeldungen und erwartetem Ergebnis. Jeder Zeitpunkt prüft mit `checkpoint` auch Zustand, Frist und Regel-IDs.
- Ein Timer ist ein eigener Zeitpunkt. Jede Frist wird **kurz davor und genau dann** geprüft.
- Jede Regel hat mindestens: auslösend, knapp nicht auslösend, Fakt unbekannt, Neustart mittendrin.
- Ein Neustart ist derselbe Zustand mit leeren Rückmeldungen und späterer Uhrzeit.
- Dateiname ist Fall plus Regel, z. B. `s08b_pause_light.json`.
- **Daten:** nur erfundene Namen (`lamp_01`, `title_a`), Daten ab 2030 und runde Werte. Eine CI-Prüfung sucht nach Entitäts-IDs, Adressen und Bilddateien. Echte Prisma-Historie kommt nie ins Repository.
- Ereignisse tragen die Replays seit SDK 0.3.0 in `context.events`. Bildeingänge lassen sich erst abbilden, wenn K-D das SDK-Format festlegt (Teil von B2).

### 8.3 Eigenschaften, die immer gelten

1. Zweimal zum selben Zeitpunkt mit denselben Fakten ausgewertet, entsteht beim zweiten Mal keine Aktion.
2. Nie eine Aktion auf eine Lampe mit manueller Ausnahme oder unklarer Herkunft, außer durch Hard-Off beim Schlafbeginn, bestätigte Taste oder die Obergrenze im Bad. Der Schutz bei unklarer Herkunft endet an denselben Grenzen wie die manuelle Ausnahme. Für Flurlampen gibt es weder Ausnahme noch Schutz (LH §5.7).
3. Je Lampe höchstens eine Aktion; kein Ziel außerhalb der Gerätegrenzen.
4. Während Sleep schaltet keine Automatik ein, außer Nachtweg, Flur-Nachtstufe und Waking.
5. Die Rückfallkette endet immer; ihr Ergebnis ist nie schwarz und nie leer.
6. Keine Frist liegt in der Vergangenheit; jede offene Frist steht in `due_at` oder wird von einer früheren abgedeckt.
7. Dasselbe Ereignis zweimal ändert nichts.

### 8.4 Alltagsfälle (LH §14)

| Fall | Phase | Entscheidende Prüfung |
|---|---|---|
| S1 Ankommen abends | L1.2 | Ankunft genügt, bevor der Ort bestätigt ist |
| S2 Ankommen tagsüber, hell | L1.2 | keine Aktion |
| S3 Ankommen, trüber Nachmittag | L1.2 | an trotz Hauptphase Tag |
| S4 Bei den Eltern, dunkel | L6.3 | Simulation läuft, Rückkehr beendet sie |
| S5 Weggehen | L1.2, L6.3 | 30 s Nachleuchten; Rückkehr bricht ab; Anwesenheit danach unbekannt → bleibt aus; Simulationsteil mit L6.3 |
| S6 Ankommen während Simulation | L6.3 | sofort normale Auswertung |
| S7 Wecken | L6.2 | heller Raum, Neustart mittendrin, kein Aus/Ein bei „wach“ |
| S8 Nachts zur Toilette | L6.1 | alle Schritte, fehlende Flanke, doppelte Flanke |
| S8b Film pausiert | L3.1 | 4 s Pause ändert nichts, nach 5 s 20 % |
| S8c Mittags dunkler Flur | L2.3 | Flur unabhängig vom Wohnraum, Auto-Off |
| S9 Film auf Apple TV | L3.1 | Theater-Mode; manuell Eingeschaltetes bleibt |
| S10 Film zu Ende | L3.1 | normale Kette, sanftes Einschalten |
| S11 Gewitter | L1.2 | beide Bedingungen nötig, Frist läuft ohne neuen Messwert ab |
| S12 Ins Bett | L1.2 | genau ein Hard-Off; Teil „Tasterüberstimmung endet“ mit L2.1 |
| S13 Lampe per App aus | L1.2, L1.3 | bleibt aus bei Dunkelheit, Phasenwechsel und Neustart |
| S14 Phasenwechsel | L1.2 | Wechselzeit, Mindestbrenndauer startet nicht neu |
| S15 Neustart am Abend | L1.2, L1.3 | nur nötige Befehle |
| S16 Prisma kurz weg | L1.2 | ohne Snapshot keine Auswertung (Kaleido-Vertragstest), danach neu |
| S17 Schlafbereich | L1.1, L2.1 | Freigabe je Gruppe, Taster nur für den eigenen Bereich |
| S18 Kochen | L2.1 | Taster ohne Automatik, Kelvin der Phase |
| S19 PS5 | L3.1 | alle vier Wahlen; Immersiv vollständig mit L5.1 |
| S20 Neues Spiel | L3.1 | erbt den Quellen-Standard; Bildrand mit L5.1 |
| S21 Live-Referenz 14.12. | L1.2 | Raum 20 lx, außen 255 lx → an; **Gegenfall** ohne Raumwert → Außen-Rückfall |
| S22 Zweimal schwarz | L5.1 | halten, dann Cover, dann Ordner |
| S23 Nur Musik, Herbst | L4.3 | Ordner läuft, Cover der Musik nie |
| S24 Ordner beschädigt | L4.3 | mit und ohne Medium, Standardbild ungültig → Notfallbild |

Damit ist jeder der 26 Fälle (S1–S24, S8b, S8c) einer Bauphase zugeordnet.

## 9. Bauphasen, Lastenheft-Stellen und Vorbedingungen

Eine Phase beginnt erst, wenn ihre Vorbedingungen nachgewiesen sind (UP §1 Nr. 2). Stand der Gates: 19.12.2026.

| Phase | Issue | Liefert (Module) | Lastenheft | Vorbedingung | Stand |
|---|---|---|---|---|---|
| **L0** | [#1](https://github.com/Levtos/luma/issues/1) Design | dieses Dokument | §1, §2, §8, §10, §13, §15 | K-A | erfüllt, Live-Abnahme Kaleido offen |
| | [#2](https://github.com/Levtos/luma/issues/2) Gerüst | Paket, Manifest, CI, `state`, `settings`, leere Auswertung | §7.4, §8 | Go für #1 | baubar |
| | [#3](https://github.com/Levtos/luma/issues/3) Qualität | `quality`, `explain`, `setup_complete` | §3, §7.1, §13 Nr. 2, R12 | #2 | baubar; Testaktionen erst mit K-E |
| **L1** | [#4](https://github.com/Levtos/luma/issues/4) Lichtwunsch | `design/wish` | §4.4, §5.0, §5.1, R4 | **P-A**: prisma#266, #275, #276, #277 mit K8, #278; **K-E** (kaleido#26); Prüfung E7, E15 | offen |
| | [#5](https://github.com/Levtos/luma/issues/5) Kette | `rules/chain`, `gates` | §5.1, §5.2, §5.6 ohne Simulation, R1, R3, R28, R40, R42 | P-A, K-E | offen |
| | [#6](https://github.com/Levtos/luma/issues/6) Ausführung | `execution`, `rules/manual` | §5.4, §6, R36, R41 | P-A, K-E | offen |
| | [#7](https://github.com/Levtos/luma/issues/7) Einmessen | Messablauf, Export | §3 Rückgabe, §5.2, §7.1, R9, R10 | P-A, K-E | offen |
| **L2** | [#8](https://github.com/Levtos/luma/issues/8) Raumtaster | Ereignisse, `room_overrides` | §5.4, R5, R11, R29, R30 | **P-B**: prisma#281, #283; **K-B**; Prüfung E6 Sleep-Beginn | #281 technisch fertig, Rest offen |
| | [#9](https://github.com/Levtos/luma/issues/9) Modi | `rules/modes` | §5.1, R2, R39 | P-B: prisma#281, #283; Prüfung E7, E15 | #281 technisch fertig, Rest offen |
| | [#10](https://github.com/Levtos/luma/issues/10) Flur und Bad | `rules/areas` | §5.7, R43 | P-A, vor allem prisma#275 und #278; K-B | offen |
| **L3** | [#11](https://github.com/Levtos/luma/issues/11) Medien | `rules/media` | §5.1, §5.3, O6, R14, R15 | **P-C**: prisma#285, #279; Menü-Zustand prüfen | offen |
| | [#12](https://github.com/Levtos/luma/issues/12) Umschalter | `title_choice`, Ansicht | §5.1, §8, R14, R31 | P-C; **K-F** (kaleido#27) | offen |
| **L4** | [#13](https://github.com/Levtos/luma/issues/13) Katalog | `design/colour`, `catalogue` | §4.1, §4.2, R19 | P-A, vor allem prisma#277 (Fähigkeiten) | offen |
| | [#14](https://github.com/Levtos/luma/issues/14) Rechenkette | `prepare/raster` | §4.3, §9 ohne Live, R20, R23 | reine Rechnung: nur #13; Einbindung in Kaleido: **K-C** | offen |
| | [#15](https://github.com/Levtos/luma/issues/15) Ordner, Anlässe | `prepare/folder`, `design/source` | §4.3, R18, R33, R34 | **P-D**: prisma#280, #273; K-C; K-F | offen |
| **L5** | [#16](https://github.com/Levtos/luma/issues/16) TV-Bild | Bildbedarf, `screen` | §9, R21, R22, R35 | **P-E**: prisma#274 mit Traber; **K-D** | offen |
| | [#17](https://github.com/Levtos/luma/issues/17) PC-Bild | zweite Live-Quelle | §9, R21 | K-D | offen |
| **L6** | [#18](https://github.com/Levtos/luma/issues/18) Nachtweg | `night_path` | §5.4, R6 | **P-F**: Bedeutung des Bettschalters, Prüfung E6 Sleep-Beginn; K-B; prisma#278 | offen |
| | [#19](https://github.com/Levtos/luma/issues/19) Wecken | `waking` | §5.5, O4, R7, R44 | P-F: E6-Mapping und Waking-Beginn (fachlich bestätigt, Umsetzung prisma#286); K-C für den Sonnenaufgang | offen |
| | [#20](https://github.com/Levtos/luma/issues/20) Simulation | `presence_sim`, `evening` | §5.6, R16, R17, R32 | P-F: prisma#282; K-F | offen |
| **L7** | [#21](https://github.com/Levtos/luma/issues/21) Testmodus | Farbtest, Live-Simulation | §7.2, §7.3, §13 Nr. 5, R24, R37 | L0–L6; B9 | offen |
| | [#22](https://github.com/Levtos/luma/issues/22) Übernahme | Import, Matrixnachweis | §10, §13 Nr. 3 und 7, R27 | L0–L6 | offen |
| | [#23](https://github.com/Levtos/luma/issues/23) Beta | Runbook, Rückweg, Release | §7.4, §13 Nr. 6 und 8, R26 | alles Vorige; MCP-Diagnose (K22) | offen |

Zusätzlich gilt die Reihenfolge der Issues untereinander, wie sie dort steht.

**Wecken (L6.2) nach den Freigaben vom 16.12.:** Somnus führt Regie. Meldet Prisma einen Lichtschritt von Somnus, startet Luma darauf. Ohne Anforderung reagiert Luma selbst auf `waking`. Aussehen, Schutzregeln und „nur zuhause“ bleiben in Luma. Das Lastenheft wird bei L6.2 angeglichen (Vorgabe in [luma#19](https://github.com/Levtos/luma/issues/19)).

## 10. Übernahmeplan je Bestandsmodul

Beide Quell-Repositories werden nur gelesen. Jede Portierung nennt im PR Quelldatei und Commit (`benni_light_policy` `084cd82`, `benni_scene_presets` `4c824a3`).

| Quelle | Art nach §10 | Übernehmen nach | Nicht übernehmen / beheben | Phase |
|---|---|---|---|---|
| LP `policy.py`: `PolicyDef`, `_arbitrate`, `decide` | bleibt gültig | `rules/chain`: geordnete Liste reiner Funktionen | Gating per Overlay; Szenen-Kennung als Änderungsmerkmal | L1.2 |
| LP `policy.py`: `normalize_brightness_profile`, `_phase_brightness` | bleibt gültig | `design/wish` | Zuordnung auf M9.2 umstellen | L1.1 |
| LP `policy.py`: `_eval_sleep_off`, `_eval_private_time`, `_eval_work_home`, `_eval_cinema`, `_eval_dayphase`, `_eval_presence_sim` | bleibt gültig | je Regel ein Modul | `provisional_sleep` darf kein Hard-Off sein; `_eval_household` geht im Arbeitslicht auf | L1.2–L6.3 |
| LP `policy.py`: `stranded_entities` | bleibt gültig | Freigabe-Ende in `design/wish` | – | L1.1 |
| LP `policy.py`: `make_gaming_policy`, Titelzuordnung | bleibt gültig | `rules/media`, Import in `sources` und `title_choice` | `look_found=false` wird geprüft und begründet | L3.1, L7.2 |
| LP `policy.py`: `make_music_policy` | durch Quelle HomePods ersetzt | `rules/media` | **G06**: Musik-Aktivität wurde nicht erkannt; eigener Regressionstest | L3.1 |
| LP `policy.py`: `lux_gate`, `weather_darkness` | ersetzt | – | Raum dunkel rechnet Prisma; Wetter und TMC entfallen. Schwellenfälle werden S11/S21 | L1.2 |
| LP `policy.py`: `make_wake_up_policy`, `wake_exit` | ersetzt | – | neues Wecken nach §5.5 | L6.2 |
| LP `coordinator.py` | Struktur gelesen | Fälle zu Start, Wiederanwenden und Heimkommen als Replay | HA-Anbindung, `manual_off`, zweiter Speicher; „angewandt“ kommt aus Ist statt aus eigener Kennung | L1.2, L1.3 |
| LP `storage.py` | entfällt | – | nur HA-Speicherhilfe; Kaleido speichert | – |
| LP `startup_recovery.py` | bleibt gültig (Prüfgedanke) | Zeilen „Wiederanlauf“ in `quality` | eigene Frischeberechnung; Waking wartet nicht auf Helligkeit (O4) | L0.3 |
| LP `areas.py`: Flur | bleibt gültig | `rules/areas` | **G17**: gleicher Prüfpfad beim Start; Wiederholungen nur über `execution` | L2.3 |
| LP `areas.py`: Bad | bleibt gültig | `rules/areas` | Verlängerung bei Aktivität (R43); **G17** | L2.3 |
| LP `areas.py`: Ring | nicht Luma | – | gehört zu Benachrichtigungen | – |
| SP `color_conversion.py` | bleibt gültig | `design/colour` | – | L4.1 |
| SP `color_temperature.py` | bleibt gültig | `design/colour` | Grenzen aus Prisma statt aus HA | L1.1 |
| SP `color_management.py` | teils ersetzt | Grundlagen für Nuancen | **D65**: Division durch null am Weißpunkt; Smart Shuffle entfällt | L4.1 |
| SP `presets.py` | teils gültig | Gerätefähigkeiten in `design/colour` | `rgbww` fehlte; Kelvin ohne Gerätegrenzen; Presets entfallen | L4.1 |
| SP `dynamic_scenes.py` | ersetzt | Diashow als Funktion der Zeit | Abbruch bei fehlendem Lampenzustand: eine Lampe fällt aus, der Ablauf bleibt | L4.3 |
| SP `file_utils.py` | ersetzt | nur Gedanke „vollständig prüfen, dann übernehmen“ | Paletten, Looks, Kategorien | L4.3 |
| Dienste `apply_look`, `stop_look`, Look-Schalter, Vorschau | Legacy | – | kein Test, kein Nachbau; fremde Aufrufer erfasst L7.3 | – |

LP = `benni_light_policy`, SP = `benni_scene_presets`.

- **Tests:** Light Policy hat 128, Scene Presets 14 Tests. Jeder erhält in `tests/inventory/` eine Zeile: *übernommen*, *durch Fall X ersetzt* oder *Legacy* mit Grund. L7.2 ist fertig, wenn keine Zeile offen ist.
- **Daten:** Import einer von Benni exportierten Datei, mit Vorschau und Zuordnungsliste. Luma liest nie aus der alten Integration. Entitäts-IDs werden beim Import auf logische Lampen abgebildet und nicht gespeichert.
- **Lizenz:** Scene Presets ist ein Apache-2.0-Fork. Mit dem ersten portierten Teil kommen Lizenztext und Urhebervermerk in `NOTICE` mit (§12.1).

## 11. Befunde an Kaleido (E+7)

Keiner dieser Punkte wird in Luma umgangen. „Probe“ heißt: am 19.12.2026 mit einem Wegwerf-Plugin gegen den echten Kern (`ff3547a`, echter Worker, simulierte Gegenstelle und Speicher) nachgestellt.

### 11.1 Bereits eingeplante Pakete

| # | Befund und Beleg | Konkreter Bedarf | ab |
|---|---|---|---|
| **B1** (K-B) | Eingänge kennen nur den neuesten Stand (`runtime.py`, `Slot.offer`, `update`). Probe: Von zwei direkt aufeinander folgenden Ereignissen sah der Fachkern nur das zweite. `button.events.v1` wird nicht gelesen. | Geordneter Stapel als eigener Eingang mit Kennung, Epoche, Nummer und Gültigkeit. Zeiger und Fachzustand werden zusammen gespeichert. Lücke (`resync_required`) sichtbar. Für Taster **und** Bewegungsflanken. Auch im Replay. | L2.1 |
| **B2** (K-D) | `InputRef.source` erlaubt nur `prisma`; eine Auswertung kann keinen Bedarf anfordern (`Reason.need` ist reine Diagnose). | Ausgang „Bildbedarf“ mit Quelle, Sitzung, Profil, Frist. Eingang „Farbwerte“ mit Gültigkeit und Grund bei Ausfall. Höchstens ein laufender Abruf je Quelle. „Bild holen“ nur zur Anzeige. Ein PC-Pfad, der nur Farben annimmt. | L5.1 |
| **B3** (K-C) | Es gibt keinen Ort für Plugin-Dateien, und Bildbibliotheken sind im Laufzeitprofil nicht erlaubt (`plugins.py`, `_profile`). | Import mit Prüfung, Revisionen, Sicherung. Dekodieren in Kaleido. Danach ein **zweiter Plugin-Einstieg** außerhalb von `evaluate`: Pixelraster rein, Farben raus, eigene Zeit- und Größengrenze. Ein Raster von 480 × 270 hat 389 KB und passt nicht in die heutigen 128 KiB. | L4.2 |

### 11.2 Neue Pakete K-E und K-F

Freigegeben von Benni am 19.12.2026. **K-E „Lichtbetrieb“** ([kaleido#26](https://github.com/Levtos/kaleido/issues/26)): B6, B7, B8, B10, B11, B14, dazu B13 als Wunsch. **K-F „Fachdaten“** ([kaleido#27](https://github.com/Levtos/kaleido/issues/27)): B4, B5, B12. B9 gehört zu keinem der beiden Pakete und bleibt eigene Voraussetzung für L7.1. Die Spalte „ab“ nennt den frühesten Bedarf; als Gate gilt das Paket.

| # | Befund und Beleg | Konkreter Bedarf | ab |
|---|---|---|---|
| **B4** Fachtabellen | Migrationen dürfen Tabellen anlegen, der Kern liest und schreibt aber nur `plugin_state` (`postgres.py`, `prepare`, `evaluation`). K12 verlangt eigene Tabellen je Untermodul. | Fachdaten in derselben Transaktion wie der Zustand schreiben. Je Auswertung nur den benötigten Ausschnitt laden (§5.4). | L3.2 |
| **B5** Journalmenge | Jeder Eintrag enthält Eingänge, Konfiguration und alten Zustand vollständig (`runtime.py`, `_decision`). Diashow: etwa 60 MB je Abend (§5.4). | Unveränderte Konfiguration und Eingänge nur verweisen statt kopieren. Nachvollziehbarkeit für Replay bleibt. | L4.3 |
| **B6** Licht-Sendeweg | Jede Aktion mit Parametern wird abgelehnt (`authority.py`; Probe: „Action parameters are outside the E0 send profile“). Zugelassen ist höchstens eine Testentität der Art `switch` (`options.py`, `ha.py`). | Freigabe für `light.turn_on/off` mit Helligkeit, Kelvin, Farbort und Überblendung; `switch` für reine Schalter; mehrere Ressourcen je Plugin; Parameter gegen erlaubte Liste geprüft. | L1.3 |
| **B7** Bedienweg | Die Plugin-Ansicht erhält nur Plugin-ID, Konfiguration und Betriebszustand (`plugin-panel.tsx`). Es gibt keinen Weg von einem Knopf zum Fachkern und keinen Blick auf Sollzustand oder Begründung. | (a) Bedienereignis Oberfläche → Fachkern, einmalig und mit Kennung wie B1. (b) Letzte Entscheidung lesend in der Ansicht. Betrifft Umschalter, „Merken“, Farbtest, Einmessen, „Bild holen“ und Warum-Ansicht. | L1.4 |
| **B8** Sperre bei unklarem Ausgang | Nach Zeitüberschreitung oder unbekannter Herkunftsanmeldung bleibt die Lampe gesperrt, bis jemand das Plugin neu aktiviert. Probe: auch nach bestätigtem Ist und neuem Bedarf kein Befehl mehr. LH §6 verlangt eine neue Entscheidung anhand von Rückmeldung und Ist. | Der Fachkern darf die Sperre einer Ressource nach frischem, bestätigtem Ist auflösen; im Journal sichtbar. Kein blindes Wiederholen. | L1.3 |
| **B9** Live-Simulation | Simulierte Eingänge auf einer Zustandskopie (K10) gibt es noch nicht (`integration-14.md`, Nr. 13). | Eingänge und Uhrzeit überschreiben, Banner, Ende nach 60 min, Journal „simuliert“. | L7.1 |
| **B10** Senden vieler Lampen | Gesendet wird nacheinander, und jede neue Auswertung bricht den Rest ab (`runtime.py`, `_dispatch`). Probe mit sechs Lampen: Bei künstlich dichtem Eingangsstrom (197 Meldungen in 3 s) gingen nur 4 Befehle hinaus; ohne Dauerstrom alle sechs. | Unveränderte Befehle einer älteren Auswertung zu Ende senden, nur abgelöste verwerfen. Messung mit 20 Lampen im Plattformtest. | L1.3 |
| **B11** Feste Lampenliste | Eingänge und Ressourcen stehen fest im Manifest. Zahl und Art der Lampen unterscheiden sich je Installation (LH §4.2). | Wiederholbare Ressourcenvorlage (z. B. „alle Lampen aus Prisma“) oder bestätigte Regel, dass unbelegte Plätze folgenlos sind. | L1.1 |
| **B12** Speicherstand | `storage_revision` lässt sich nicht anheben; Abweichung wird abgelehnt (`postgres.py`, `prepare`). | Geordneter Wechsel des Speicherstands mit Sicherung. Bis dahin nur zusätzliche Migrationen bei gleichem Stand. | vor dem ersten Formatwechsel |
| **B13** Rückmeldung | Eine Rückmeldung löst keine Auswertung aus. Probe: Sie blieb liegen, bis ein anderer Anlass kam. | Wunsch, kein Hindernis: Anlass „Rückmeldung“ (K21 nennt ihn). Luma arbeitet mit Prüffristen (D4). | – |
| **B14** Einstellungsformular | Listen und verschachtelte Werte erscheinen als JSON-Textfeld. | Schreibweg für die eigene Luma-Ansicht über den vorhandenen Einstellungsdienst, mit Konfliktprüfung. | L1.1 |

### 11.3 Prisma

Es gibt keinen neuen Bedarf über P-A bis P-F und prisma#286 hinaus. Drei Punkte sind in den bestehenden Issues wichtig:

- **prisma#277:** Jede Lampe braucht zur Herkunft eine **Beobachtungskennung mit Zeit** (R41) und zum Ziel die atomare K8-Bindung.
- **prisma#278:** Flurbewegung wird als geordnetes Ereignis gebraucht, nicht nur als Zustand (R6, R29).
- **prisma#281:** Welche Raumtaster im Strom ankommen, ist live zu bestätigen.

## 12. Offene Punkte

### 12.1 Frage

1. **Unter welcher Lizenz steht das öffentliche Luma-Repository?** Es enthält keine Lizenzdatei. Der portierte Teil aus Scene Presets bleibt in jedem Fall Apache-2.0. **Vorschlag:** ganz Luma unter Apache-2.0. *Entscheidet: Benni, vor L4.1.*

### 12.2 Festlegungen zur Prüfung im Review

Keine Fragen an Benni, sondern technische Entscheidungen dieses Entwurfs:

- `setup_complete` zusätzlich zum Kaleido-Zustand `einrichtung` (§7).
- Startwerte aus §5.3, die das Lastenheft nicht nennt.
- Wahl je Titel in einer Tabelle statt in der Konfiguration. Der Export muss sie mitnehmen.
- Dateiname `design-luma.md` nach Auftrag; Issue #1 nennt `design.md`.

### 12.3 Bereits anderswo geführt

O6, O11, O18–O20, O28 und O30 (LH §12) bleiben dort. Das Design hängt von keinem dieser Punkte ab.
