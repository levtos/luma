# Umstieg und Rückweg

Diese Anleitung führt von Light Policy (Funkel) und Scene Presets (Pinsel) zu Luma und wieder zurück. Die Installation selbst steht in [Luma in Kaleido installieren](https://github.com/levtos/kaleido/blob/main/docs/luma-installieren.md).

**Grundregel:** Jede Lampe hat genau einen Schreiber. Luma darf eine Lampe erst übernehmen, wenn die alte Steuerung sie nicht mehr schaltet.

## Was du vor dem Test einrichtest

### Versionen

| Baustein | Mindestens |
|---|---|
| Kaleido | `0.1.0-beta.13` (SDK 0.6.0) |
| Prisma | `2.0.0b2` |
| Bildfarben (`image-colors`), nur für farbiges Licht | `0.1.1` |

**Vor dem Update von `0.1.0-beta.1`:** Sichere die Kaleido-Datenbank und exportiere die Einstellungen. `beta.1` kennt die neuen Abschnitte für Farben nicht und braucht beim Zurückgehen den alten Stand.

### Verträge in Prisma

Öffne in Kaleido **Luma → Verknüpfungen**. Die Namen in der Tabelle sind Vorschläge.
Gleichnamige Verträge verwendet Kaleido automatisch. Deine eigene Wahl hat Vorrang.

1. Vergleiche die aktuellen Werte. Bestätige passende Vorschläge einzeln oder mit **Alle Vorschläge übernehmen**. Bei mehreren Treffern wählst du selbst, etwa zwischen zwei Räumen oder Lichtgruppen.
2. Unter **Stand** siehst du, was noch nicht verknüpft ist. Gibt es in Prisma noch keinen passenden Vertrag, lege dort eine Wahrheit der benötigten Art an und aktiviere sie.
3. Wähle die Lampen im Reiter **Lampen**. Ist die Liste leer, lege in Prisma je Lampe einen Vertrag der Art **Lampe** an und verbinde ihn mit der Quelle aus Home Assistant.
4. Eine neue Auswahl gilt sofort. Verschwindet der gewählte Vertrag, bleibt die Angabe offen, bis er wieder da ist oder du neu wählst. Für den Rückweg stelle auf die automatische Wahl zurück.

| Namensvorschlag | Wofür | Wenn er fehlt |
|---|---|---|
| `day.phase` | Helligkeit und Farbton je Tageszeit | neutrales Licht (4000 K, 50 %) |
| `room.dark_living` | ob Licht brennen darf | Luma schaltet nichts neu ein |
| `lightgroup.slot_01` bis `slot_12` (die eingestellten) | welche Lampen dazugehören | diese Gruppe bleibt unberührt |
| `presence.location`, `presence.arrival` | zuhause, bei den Eltern, weg | gilt wie unter „Anwesenheit unbekannt“ eingestellt |
| `presence.hallway` | „Wohnung verlassen“ und Flurbewegung | kein Ausschalten beim Gehen, kein Flurlicht |
| `room.dark_hallway` | nur mit Flurlampen | Flurlicht bleibt aus |
| `sleep.state_view` | Schlafen, Nachtweg, Wecken | keine Schlafsperre, kein Wecklicht |
| `media.lead_device` | Theater-Mode und Pause-Licht | Medien wirken nicht |
| `activity.work_light`, `activity.homeoffice` | Arbeitslicht, Homeoffice | der Modus wirkt nicht |
| `media.private_time`, `media.date_time` | gedimmte Modi | der Modus wirkt nicht |
| `communication.call.active` | Deckenlicht beim Anruf | der Modus wirkt nicht |
| `season.meteorological` | nur mit Jahreszeit-Ordnern | es gilt der Standardordner |
| `day.occasions` | nur mit Anlass-Ordnern | es gilt die Jahreszeit |
| `presence.simulation` | Anwesenheitssimulation | keine Aufzeichnung, kein Nachspielen |

Dazu kommen je Lampe ein Lampenvertrag (`resource.light`), die Tasterereignisse deiner Raumtaster und, für das Flurlicht, die Bewegungsereignisse des Flurs.

### Für jede Lampe

- ein Lampenvertrag in Prisma,
- ein Eintrag unter `authority` in den App-Optionen von Kaleido (siehe Installationsanleitung).

## Einmessen

Damit Prisma das Licht deiner Lampen vom Tageslicht trennen kann, braucht es je Lampe eine Kurve. Luma misst sie auf dem Reiter „Messen“. Das geht auch, solange die Einrichtung offen ist.

Vorher:

- `room.dark_living` und, mit Flurlampen, `room.dark_hallway` in Version 2 mit angebundenem Helligkeitssensor,
- Senden und Hoheit für die Lampen wie unter „Umschalten“,
- Nacht, Vorhänge zu, Licht außerhalb der gemessenen Lampen aus.

Starte den Lauf. Er dauert je dimmbarer Lampe etwa fünfmal die eingestellte Wartezeit (Start 45 Sekunden). Die Badlampen bleiben unberührt. Am Ende trägst du die angezeigten Kurven in Prisma in die Messung des Vertrags ein und verbindest dieselben Lampen dort als Eingänge. Luma schreibt nichts in Prisma. Nach einem Lampentausch oder einem umgesetzten Sensor misst du neu.

## Farben (ab `0.1.0-beta.2`)

Ohne diese Schritte bleibt alles Licht weiß. Du kannst sie auch später machen.

1. **Bildfarben** (`levtos/image-colors`) über HACS installieren.
2. Die mitgelieferten Ordner laden: Am Release hängen `luma-fruehling.zip`, `luma-sommer.zip`, `luma-herbst.zip`, `luma-winter.zip`, `luma-standard.zip` und `luma-sonnenaufgang.zip`. Lege in Bildfarben je ZIP eine Quelle „Bildordner“ an. Eigene Bilder gehen genauso.
3. Beim Sonnenaufgang stellst du in Bildfarben „einmal bis zum letzten Bild“ und den Takt ein: 30 Bilder mal 60 Sekunden sind 30 Minuten.
4. Wähle unter **Verknüpfungen → Farbquellen** für jeden Bildordner den passenden Farbraster-Sensor. Bisherige Einträge unter `color_sources` gelten weiter, bis du selbst eine Quelle auswählst.
5. Soll Luma die Ordner selbst ein- und ausschalten: je Schalter „Aktiv“ in Prisma einen Vertrag `resource.switch` anlegen und ihm unter `authority` `kaleido:luma` geben. Ohne das lässt du die Schalter einfach an.
6. In Prisma die Jahreszeit (`season.meteorological`) bereitstellen. Für Anlässe legst du aus dem Bauplan „Anlässe des Tages“ eine Wahrheit an und verknüpfst sie mit „Anlässe des Tages“.
7. In Luma auf dem Reiter „Farben“ eintragen, welcher Ordner wofür gilt, und je Lampe das Messfeld wählen.

### Fernsehbild und PC-Bild (ab `0.1.0-beta.3`)

1. In Bildfarben eine Quelle „Fernseher“ anlegen und den Takt wählen (1 Sekunde lief im Test stabil). Für den PC gilt dasselbe, sobald Bildfarben dort eine Quelle hat.
2. Wähle unter **Verknüpfungen → Farbquellen** die Farbraster für den Bildschirm des Fernsehers und den des Computers.
3. In Luma unter „Medien“ je Quelle „Immersiv“ wählen, oder während der Wiedergabe auf dem Reiter „Stand“ auf „Screen Harmony“ drücken.

Luma sendet nur, wenn sich die Farbe merklich ändert. „Merken“ je Titel, Bildrand und Messfelder je Titel gehen noch nicht: Prisma liefert keinen Titelschlüssel.

Sechs Ordner sind die Obergrenze je Plugin in Kaleido (acht Farbquellen, zwei bleiben für Fernseher und PC). Ein Ordner darf mehrfach dienen, etwa Winter auch für Weihnachten.

## Abwesenheit, Test und alte Werte (ab `0.1.0-beta.4`)

**Anwesenheitssimulation.** In Prisma das Werkzeug [`docs/prisma/simulationsrahmen.yaml`](prisma/simulationsrahmen.yaml) importieren und daraus eine Wahrheit anlegen und mit „Anwesenheitssimulation“ verknüpfen: Ort aus deiner Anwesenheit, Phase aus der Tagesphase (die genaue Phase), „dunkel“ aus draußen oder Raum. Gibt es den Namen schon mit dem alten Bauplan, ersetzt du ihn: dem fehlt „Dunkel seit“. Luma merkt sich danach die Abende zu Hause; der erste Abend unterwegs ohne Aufzeichnung hat Tagesphasenlicht bis kurz in die frühe Nacht. Abschalten: Reiter „Nacht“, „Anwesenheitssimulation“.

**Testen.** Reiter „Stand“, „Testen und simulieren“: Farbtest auf einzelnen oder allen Lampen, oder eine Simulation mit gesetzten Werten. Die Lampen reagieren wirklich. Ende per Knopf, nach einer Stunde ohne Änderung oder nach einem Neustart, der länger als zweieinhalb Minuten dauert. Die Uhrzeit lässt sich nicht verstellen, nur die Tagesphase.

**Alte Helligkeitswerte** übernimmt das Skript aus [Übernahme aus dem Bestand](uebernahme.md).

**Zurück auf eine frühere Beta** geht nur mit den exportierten Einstellungen von dort: Sie kennen neue Abschnitte nicht.

## Umstieg

### 1. Sichern

- Kaleido-Datenbank sichern.
- Die aktuellen App-Optionen von Kaleido notieren, vor allem `authority` und `plugins`.
- Ein Home-Assistant-Backup, wenn du vorher Integrationen anpasst.

### 2. Weitere Schreiber erfassen

Die alte Steuerung wird nicht nur von ihren Integrationen angesprochen. Suche in Home Assistant nach allem, was dieselben Lampen schaltet:

- Automationen und Skripte, die Aktionen von `benni_light_policy` oder `benni_scene_presets` aufrufen,
- Automationen, die Taster oder Bewegungsmelder direkt auf Lampen legen,
- Dashboard-Knöpfe und Sprachbefehle mit Szenen oder Looks.

Schreib dir auf, was du gleich abschaltest. Genau diese Liste brauchst du für den Rückweg.

### 3. Luma einrichten, noch ohne Schalten

Das geht gefahrlos neben der alten Steuerung:

1. Luma in Kaleido eintragen. Jede Lampe bleibt unter `authority` auf `legacy` oder `keiner`.
2. Luma aktivieren, Lampen, Lichtgruppen, Taster, Nachtweg und Wecken einstellen.
3. „Einrichtung abgeschlossen“ einschalten.
4. Im Journal und auf dem Reiter „Stand“ prüfen, was Luma wünschen würde.

Die globale Sendefreigabe bleibt dabei aus. Luma schickt nichts.

### 4. Umschalten

1. Integrationen **Light Policy** und **Scene Presets** deaktivieren (Einstellungen → Geräte & Dienste → ⋮ → Deaktivieren). Nicht löschen.
2. Die Automationen und Skripte aus Schritt 2 ausschalten.
3. In den Kaleido-Optionen jede Lampe auf `owner: kaleido:luma` setzen und Kaleido neu starten.
4. Im Systemstatus prüfen: Prisma verbunden, Lampenziele bereit, Ereignisse kommen an.
5. Die globale Sendefreigabe einschalten.

**Nach jedem Neustart von Kaleido ist die Sendefreigabe wieder aus.** Luma bleibt aktiv, schaltet aber erst wieder, wenn du sie einschaltest.

### 5. Prüfen

| Versuch | Erwartung |
|---|---|
| Raum dunkel, du bist zuhause | Licht der freigegebenen Gruppen geht an |
| Raumtaster „aus“, dann „an“ | Licht geht aus und wieder an |
| Schlafen | alle Lampen gehen aus |
| „an“ kurz während du schläfst | nur die Nachtweg-Lampen, gedimmt |
| Wecken | Wecklicht startet dunkel und warm |
| Sendefreigabe aus | nichts wird mehr geschaltet |

## Rückweg

In dieser Reihenfolge, damit nie zwei Schreiber gleichzeitig schalten:

1. **Globale Sendefreigabe aus.** Ab jetzt sendet Kaleido nichts mehr. Die Lampen bleiben, wie sie sind.
2. Luma unter „Module“ deaktivieren.
3. In den Kaleido-Optionen jede Lampe zurück auf `owner: legacy` setzen und den Luma-Eintrag unter `plugins` entfernen. Kaleido neu starten.
4. Die beiden alten Integrationen wieder aktivieren.
5. Die Automationen und Skripte aus deiner Liste wieder einschalten.
6. Prüfen: Raumtaster drücken, eine Lampe aus und an.

Die alte Light Policy liest die Tagesphase aus `benni_core_state`, nicht aus Prisma. Lass `benni_core_state` installiert, solange du zurück willst.

Die Kaleido-Datenbank musst du für den Rückweg nicht zurückspielen. Lumas Zustand stört die alte Steuerung nicht.

## Was geprüft ist

Ein automatischer Durchlauf mit echtem Kaleido-Host und nachgestelltem Prisma prüft vor jeder Beta: Installation, Einrichtung, kein Senden ohne Freigabe, Lampe an, Raumtaster, Schlaf, Nachtweg, Wecken, Deaktivieren ([`tests/e2e`](../tests/e2e/test_run_through.py)). Mit deinen Geräten ist Luma damit noch nicht geprüft. Den Live-Test machst du.
