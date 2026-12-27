# Lastenheft Luma – gemeinsames Licht-Plugin für Kaleido

> **Stand:** 15.12.2026 (Lichtquellen und Bildordner statt Farbpaletten, Theater-Mode, Tagesphasen M9.2 freigegeben), ergänzt um das ChatGPT-Material aus [#59](https://github.com/levtos/benni_light_policy/issues/59) · **Status:** Entwurf zur Durchsicht durch Benni · Agent: Claude (Opus)
> **Was das ist:** Die Zusammenführung aller bisher getroffenen Licht-Entscheidungen in **einem** Dokument. Neu entschieden wird hier nichts. Wo sich Quellen widersprechen, gilt die jüngste Entscheidung von Benni. Das ist jeweils vermerkt.
> **Name:** „Luma“ ist der Name aus dem Weltenbuch (`control/docs/herde/weltenbuch.md`) für das zusammengelegte Plugin aus Funkel und Pinsel (Kaleido K2). Eine technische Umbenennung von Repos ist damit nicht freigegeben.
> **Ablage:** `levtos/luma` (seit 15.12.2026; vorher `benni_light_policy`, dort bleibt ein Verweis).

## 0. Quellen und Vorrang

| Kürzel | Quelle | Stand |
|---|---|---|
| F56 | [Arbeitsbasis Funkel #56](https://github.com/levtos/benni_light_policy/issues/56) mit allen Kommentaren | 08.12.2026 |
| P36 | [Arbeitsbasis Pinsel #36](https://github.com/levtos/benni_scene_presets/issues/36) mit allen Kommentaren | 08.12.2026 |
| SH | [Screen Harmony #57](https://github.com/levtos/benni_light_policy/issues/57) | 13.12.2026 |
| KA | [Kaleido-Entscheidungsakte](https://github.com/levtos/kaleido/blob/main/docs/entscheidungsakte.md) (K1–K22, G1–G7, V1, E+) | 10.12.2026 |
| AK | Pinsel/Funkel-Entscheidungsakte 07.12.2026 (`quellenarchiv/entscheidungsakten/`) | 07.12.2026 |
| P4-64 | Phase-4-Entscheidungsprotokoll, Licht (`quellenarchiv/final/`) | 01.10.2026, angepasst 08.12.2026 |
| CG | ChatGPT-Abgleich in [#59](https://github.com/levtos/benni_light_policy/issues/59) (Delta 1–5) | 13.12.2026 |

**Vorrang bei Widerspruch:** jüngere Benni-Entscheidung vor älterer; Kaleido-Akte vor den Arbeitsbasen, wo sie denselben Punkt regelt (z. B. K2 ersetzt „zwei Plugins“).

Leseschlüssel: **SOLL** beschlossen · **OFFEN** braucht Entscheidung · **BELEG** technisch zu prüfen, keine Betreiberfrage · **BEDINGT** nur nach bestandenem Gate.

---

## 1. Zweck und Abgrenzung

**Luma macht das Licht in der Wohnung:** Es entscheidet, *wann* welche Lampen *wie* leuchten (früher Funkel), und es gestaltet, *wie* Farben und Weißtöne aussehen (früher Pinsel). Ein Plugin, eine Oberfläche, ein Besitzer aller Licht-Entitäten (KA K2).

| Luma besitzt | Luma besitzt nicht |
|---|---|
| Lichtregeln (Prioritätskette, Tagesphase, Kino, Gaming, Wecken, Sleep, Raumtaster) | Wahrheiten über die Welt → **Prisma** (Tagesphase, Anwesenheit, Schlaf, Raum dunkel, Lichtgruppen, Medien, manuell/automatisch) |
| Gestaltung (Farbkatalog, Geräteprofile, Lichtquellen und Bildordner, Kelvin-Definitionen) | Senden an HA → **gemeinsamer Sendeweg im Kaleido-Kern** (Anmeldung bei Prisma, Journal, Rückmeldung) |
| Abläufe (sanftes Ein/Aus, Wechsel, Farbwechsel, Wecklicht-Verlauf) | Steckdosen inkl. Bias Light → **Pluggy** (eigenes kleines Plugin, F56 Frage 5) |
| Einrichtung, Farbtest, Simulation des eigenen Plugins | RGB-Ring → **Benachrichtigungen** (eigener Eintrag, nicht Luma) |
| Begründung jeder Entscheidung (Warum-Ansicht) | Wahrheiten anderer Plugins: Luma liest nur Prisma, nie Ausgaben anderer Plugins (KA K1) |

**Grundsätze, die für alles gelten** (KA):
- **G1** Luma arbeitet nur mit logischen Referenzen. Welche HA-Entität dahintersteckt, steht in Prisma.
- **G2** Erst alle benötigten Prisma-Verträge bereitstellen und prüfen, dann das Regelwerk bauen (siehe §3).
- **G3** Jeder Zahlenwert in diesem Dokument ist ein **änderbarer Standardwert** in der Oberfläche, nie fest im Code.
- **G4** Fehler werden dort protokolliert, wo sie auftreten; sichtbar an Ressource oder Plugin.
- **G7** Bestehende Regeln, Algorithmen und Tests aus Light Policy und Scene Presets werden übernommen, wo sie passen.
- **K7** Nach Neustart oder Ausfall neu berechnen, nichts wiederherstellen, nichts nachholen.
- **V1** Kein Shadow-Modus. Umstieg: alte Light Policy aus, Luma an, bei Problemen zurück.
- Die Wohnung bleibt im schlimmsten Fall **nicht dunkel** (F56/P36): Fällt jede Bildquelle aus, leuchtet das eingebaute Standardbild (§4.3).

---

## 2. Begriffe

| Begriff | Bedeutung |
|---|---|
| **Farbkatalog** | Zentrale Liste von Grundfarben je Hersteller bzw. Geräteprofil (Katalogfarben + Unterfarben). Grundlage für Farbtest, Profilkorrektur und Farbsperren. Bildfarben werden **nicht** auf ihn gerundet, sondern direkt gesendet (O23, §9). |
| **Geräteprofil** | Frei angelegter Lampentyp (z. B. „Hue Leiste“). Hält nur Abweichungen vom Katalog. |
| **Lichtquelle** | Woher das farbige Licht seine Farben nimmt (Benni 15.12.): **live** (Fernseher, PC, eventuell Wand-Dashboard), **Bildordner** oder **Cover** des laufenden Mediums. Das Bild liefert nur Farben, die Helligkeit kommt aus den Luma-Regeln. |
| **Bildordner** | Nummerierte Einzelbilder (1, 2, 3 …), die als Diashow in Schleife laufen (z. B. alle 15 s ein Bild, weich überblendet), je Anlass oder Jahreszeit, gern mehrere Varianten. Ein Ordner mit **einem** Bild ist ein fester Look. **Ersetzt die Farbpaletten vollständig** (Benni 15.12.). |
| **Kelvin-Definition** | Weißton je Tagesphase (statisch) oder Verlauf (z. B. Wecklicht). Unabhängig von den Lichtquellen. |
| **Lichtgruppe** | Benannte Lampenmenge. **Prisma-Wahrheit** (Mitglieder, an/aus, erreichbar). |
| **Anlass** | Jahreszeit oder Kalenderereignis (früher „Theme“). |
| **Lichtwunsch** | Luma-Ergebnis je Auswertung: je freigegebener Lichtgruppe Lichtquelle (RGB) oder Kelvin-Definition (CCT) + Helligkeit; „aus“ für nicht mehr freigegebene Gruppen. Vollständiger Sollzustand, zur Laufzeit gebildet. |
| **Theater-Mode** | Lichtwunsch **ohne** freigegebene Gruppen (Wohnzimmer dunkel). Ein Modus für Film **und** Spiel, kein eigener Gaming-Modus (Benni 15.12.; früher „Movie Time“). Das Bias Light gehört nicht zu Luma: Pluggy schaltet es, solange der Fernseher läuft (R13, Benni 15.12.). |
| **Arbeitslicht** | Taste „an“ lang: Deckenlampe hell, hält Theater-Mode zurück, bis bewusst aus. |
| **Einrichtungsmodus** | Ersteinrichtung; bis zum Abschluss ist keine Logik aktiv. |
| **Testmodus / Farbtest** | Farben auf echten Lampen prüfen; Automatik lässt getestete Lampen in Ruhe. |
| **Simulation** | Eingänge und Uhrzeit überschreiben, echte Lampen reagieren (KA K10). |
| **Anwesenheitssimulation** | Licht bei Abwesenheit im Dunkeln (fachliche Regel, nicht zu verwechseln mit Simulation oben). |

Entfallen (LEGACY): Farbpaletten samt Smart Shuffle und Paletten-Import (ersetzt durch Bildordner, Benni 15.12.), Szene, Look, Szene→Lampe-Kaskade, Preview, Look-Schalter und HA-Dienste von außen (`apply_look`, `stop_look`), Aqara-Presets, Wetterregel R10, TMC, Night-Hold, Eltern-Sperre für Theater-Mode, Cosmo.

---

## 3. Eingänge aus Prisma (Bedarfsliste nach G2)

Luma liest ausschließlich Prisma über die Consumer-API (KA K9). Vor dem Bau des Regelwerks muss jeder Punkt in Prisma vorhanden und geprüft sein. Der Bau-Stand ist **noch nicht geprüft** (BELEG, erster Schritt vor jedem Codex-Auftrag).

| # | Wahrheit | Wofür | Bekannter Stand |
|---|---|---|---|
| E1 | Tagesphase nach **M9.2** (freigegeben 15.12.): Hauptphase und Detailphase, 3–4–4–1 (§5.0) | Helligkeit, Kelvin, Ordnerwahl, Freigabe | [Prisma#266](https://github.com/levtos/prisma/issues/266) freigegeben, Umsetzung in Prisma offen |
| E2 | Raum dunkel ja/nein, berechnet aus dem **Tageslichtanteil** = gemessene Helligkeit minus erwarteter Beitrag der eingeschalteten Lampen (Benni 14.12.); Hauptsensor Tablet, Rückfall Wohnzimmersensor, dann Außenschwellen; geglättet | Lux-Gate | beschlossen 08.12./14.12., Bau ungeprüft; **je Raum mit eigenem Sensor** (Wohnbereich, Flur) |
| E3 | Außenhelligkeit | Rückfall für E2 | Bestand P4-64 D-1 |
| E4 | Lichtgruppen (Mitglieder, an/aus, erreichbar) | Freigabe, Ausstieg bei Ausfall | beschlossen 07.12. (P36), Bau ungeprüft |
| E5 | Ist-Zustand je Lampe + Herkunft (manuell/automatisch) je logischer Ressource | Soll-Ist, manuelle Ausnahme | [#176](https://github.com/levtos/prisma/issues/176) geschlossen; Ressourcenfunktion KA K8 offen |
| E6 | Schlafzustand (awake / pre-sleep / sleep / waking) **mit Übergangszeitpunkt** (stabiler Beginn von Waking) | Sleep, Wecken, Nachtweg | Bestand; Mapping der vier Zustände und Bettschalter-Bedeutung mit Schlummer abstimmen (G2-Prüfung vor der Bauphase Wecken, §15.2 R44) |
| E7 | Anwesenheit (home / parents / away, „wirklich weg“) und Ankunft (Heimkommen-Flanke) | Aus-Regeln, Simulation, Heimkommen | Bestand (heute `presence_transition = coming_home`); Prisma-Vertrag „Ankunft“ BELEG. **Regel Benni 14.12.:** schnelles „Wohnung verlassen“ über den Etagentür-Kontakt: Bewegung in der Wohnung erkannt → Etagentür auf **und zu** → Bewegungsmelder (hängt über der Etagentür) erkennt 2 min keine Bewegung → verlassen. Bewegung nach der Tür = gekommen/geblieben. Nur angelehnte Tür (z. B. Müll rausbringen) löst nichts aus, weil kein „zu“. Licht dann mit 30 s Nachleuchten aus. Ist eine Anwesenheits-Wahrheit in Prisma (**„Wohnung verlassen“ mit Zeitbezug**, getrennt vom Ort). Luma sperrt danach das reguläre Anwesenheitslicht bis zur bestätigten Rückkehr; der Ort („bei Eltern“ / „wirklich weg“) entscheidet über manuelle Ausnahmen und den Simulationsrahmen (§15.2 R40) |
| E8 | Medien: führendes Gerät, Wiedergabezustand (spielt/pausiert/gestoppt), **Sitzungskennung** und **stabiler Titelschlüssel je Quelle** (opak, für alle Quellen, nicht nur Spiele), Titelklasse | Kino, Gaming, Screen Harmony, Merken | Titelklassen vorhanden; führendes Gerät fehlerhaft (Prisma#285); Titelschlüssel und Sitzung offen (Prisma#274/#285) |
| E9 | Anlässe als Prisma-Wahrheit (Benni 15.12.): Jahreszeit; feste Tage (z. B. Geburtstag 21.10., Silvester) und wandernde Feste, **von Prisma selbst berechnet** (Ostern, Advent 1–4, Weihnachten; Karneval am 11.11., an Weiberfastnacht und an Rosenmontag); dazu ein **Partytag-Knopf** für Spontanes. Mehrere Anlässe dürfen gleichzeitig gelten; den Vorrang fürs Licht entscheidet Luma (§4.3). | Ordnerwahl | Prisma kennt heute nur die Jahreszeit; Feiertags-ICS enthält nur gesetzliche Feiertage. Ein berechnetes Kalender-Thema wurde im Live-System nicht gefunden (15.12.) |
| E10 | Raumtaster an/aus, kurz/lang | Überstimmung, Arbeitslicht | **ungeprüft**, ob als Prisma-Eingang vorhanden |
| E11 | Anwesenheitssimulation aktiv (Vertrag) | Prio 7 | P4-64 beschlossen; lief im Bestand laut HA-Historie durchaus (Modus `presence_sim`, 28 Zeiträume in 4 Wochen bis 15.12.) |
| E12 | **Lichtwahl am Titel (Benni 26.12., ersetzt den Stand vom 15.12.):** Die Wahl steht am Titel in der Katalogpflege in Prisma und wird dort einmal gespeichert. Luma liest sie und führt keine eigene Kopie. Welche Wahlen es gibt (Modi, Ordner), was sie bewirken, und alle Kelvin-Definitionen bleiben in Luma | §5.3, „Merken“ | [Prisma#259](https://github.com/levtos/prisma/issues/259), [Prisma#340](https://github.com/levtos/prisma/issues/340) offen |
| E13 | Wirkungsbeleg einer automatischen Aktion (eigenes Gate, nicht gleich HA-Quittung) | Journal, Diagnose | **kein Gate für Luma 1.0**: Kaleido führt den kausalen Nachweis außerhalb seines Umfangs; Luma prüft Wirkung per Soll-Ist (E5). [Prisma#263](https://github.com/levtos/prisma/issues/263) bleibt Plattformthema |
| E14 | Bildschirm-Aufnahme (Screen Harmony, Pflicht für Luma) und stabiler Titel-/Spielschlüssel | §9 | [Prisma#274](https://github.com/levtos/prisma/issues/274) offen |
| E15 | Aktivität (Private Time, Date `media.date_time`, Homeoffice, Arbeitslicht, Freizeit/Leerlauf, Gaming) und Anruf `communication.call.active` | Prio 2c, 2d, 4–5 und 8 | Private Time, Date, Anruf live vorhanden; Homeoffice/Arbeitslicht Prisma#283. Besuch und „leise“ nutzt Luma nicht. |
| E16 | Cover des laufenden Mediums (Film, Serie, Spiel; keine Musik-Cover) | Rückfall-Lichtquelle (§4.3) | Teilvertrag in [Prisma#273](https://github.com/levtos/prisma/issues/273): Medienidentität, Asset-Revision, Artwork-Typ (Cover vs. Platzhalter/Logo), Quality, autorisierter Einzelabruf (§15 R33) |

**Qualität je Eingang (BELEG, CG Delta 3):** Vor dem Bau wird je verwendeter Eingabe und Regel festgehalten, was bei gültig, gehalten, unbekannt, nicht anwendbar und veraltet passiert. Luma rechnet Frische und Qualität nicht selbst nach, es nimmt Prismas Bewertung.

### 3.1 Abgleich gegen Prisma (14.12.2026, Prisma `main` 501512c)

Geprüft wurden die mitgelieferten Prisma-Vorlagen (`examples/*.json`) und der Code, **nicht** die live eingerichteten Verträge in Bennis Prisma. ✅ vorhanden · 🟡 teilweise / Anpassung nötig · ❌ fehlt.

| # | Stand | Befund |
|---|---|---|
| E1 Tagesphase | 🟡 | `day.phase` liefert noch 10 Phasen nach dem alten Modell; M9.2 (Prisma#266, freigegeben 15.12.) ist noch nicht umgesetzt |
| E2 Raum dunkel | ❌ | nur `outdoor.brightness` (hell/dunkel mit Hysterese). Neu nötig: Raum dunkel **je Raum** (Wohnbereich mit Tablet → Wohnzimmersensor → außen; Flur), aus dem **Tageslichtanteil** (Messwert minus Lampenbeitrag). Der Hysterese-Baustein ist vorhanden |
| E3 Außenhelligkeit | ✅ | `outdoor.illuminance`, `outdoor.brightness` |
| E4 Lichtgruppen | ❌ | keine Vorlage |
| E5 Ist + Herkunft | 🟡 | Herkunft manuell/automatisch vorhanden ([#176](https://github.com/levtos/prisma/issues/176)/#178); Ist-Zustand je logischer Ressource (K8) fehlt |
| E6 Schlaf | ✅ | `sleep.state_view`, `sleep.flow`; Abbildung Pre-Sleep bleibt BELEG |
| E7 Anwesenheit | 🟡 | `presence.location`, `.arrival`, `.departure`, `.approaching` vorhanden; Etagentür-Regel fehlt |
| E8 Medien | 🟡 | `media.lead_device`, `.tv_source`, Titelklassen je Gerät, `media.playback_facts` vorhanden. Für das Pause-Licht fehlt ein eindeutiges „pausiert“ (heute nur „spielt ja/nein“); stabiler Spielschlüssel offen ([#274](https://github.com/levtos/prisma/issues/274)) |
| E9 Anlass | 🟡 | `season.meteorological`, `day.context`, `day.holiday_at` vorhanden. Es fehlen: berechnete Anlässe (Ostern, Advent, Karneval …), feste Tage aus einer Liste in Prisma, Partytag-Knopf. Live speist die Light Policy ihr „Kalender-Thema“ aus `day_context` (werktag/wochenende/frei), Event-Themen greifen daher heute nicht (15.12.: Preset `winter_…` trotz Adventszeit) |
| E10 Raumtaster | ❌ | keine Vorlage für Tasterereignisse (kurz/lang, an/aus) |
| E11 Simulation | 🟡 | `simulation.state` vorhanden, aber **„bei Eltern“ → inaktiv** (widerspricht O14 = C) und nur abends/spätabends; anpassen |
| E12 Lichtwahl am Titel | 🟡 | Klasse „Licht-Look“ in der Katalogpflege vorhanden, bisher nur mit „Standard“; Abgleich der Namen mit Luma, Vorgabe je App und der Schreibweg aus Luma fehlen ([Prisma#259](https://github.com/levtos/prisma/issues/259), Benni 26.12.) |
| E13 Wirkungsbeleg | ⏸ | kein Gate für Luma 1.0; Wirkung prüft Luma per Soll-Ist über E5 (§15 R38) |
| E14 Bildschirmbild | ❌ | Prisma#274 offen (Pflicht, Voraussetzung für L5) |
| E15 Aktivität | 🟡 | `media.private_time` vorhanden; Homeoffice und Arbeitslicht fehlen als Prisma-Wahrheit. Beide bleiben (Benni 15.12.); Arbeitslicht per Taster lang oder Knopf (§5.1) |
| E16 Cover | ❓ | nicht geprüft (Abgleich vom 14.12. kannte diesen Bedarf noch nicht) |
| Flur-Bewegung | ❌ | keine eigene Vorlage für Bewegung (nur innerhalb der Anwesenheit); für Flurlicht, Nachtweg und Etagentür nötig |

**Ergebnis:** 3 vorhanden, 7 teilweise, 7 fehlen. Nach G2 kommen diese Prisma-Ergänzungen **vor** dem Luma-Fachkern, gebündelt in einem Prisma-Auftrag.

**Gibt Luma zurück:** „Lichtbedarf“ mit Begründung als reine Anzeige (Kaleido, optional über Traber ins Dashboard), keine Eingabe für andere Plugins. Einmessergebnis des Lampenbeitrags als Parameter für E2 (§7): Luma berechnet und zeigt den Datensatz, Benni übernimmt ihn über Prismas eigene Verwaltung (kein Schreibweg vom Plugin nach Prisma, R10).

---

## 4. Gestaltung

### 4.1 Farbkatalog (SOLL, AK F1.1/F1.2, AKTE-B2/B3)
- Ein zentraler, vorbefüllter, erweiterbarer RGB-Katalog. Startordnung: **5 Masterfarben** (Rot, Gelb, Grün, Blau, Violett) + **5 Brückenfarben** (Orange, Gelbgrün, Petrol, Indigo, Magenta). Keine exakten Munsell-Werte.
- Genau **eine** Unterfarben-Ebene: je Ausgangsfarbe 3 automatische + bis zu 2 optionale Nuancen. Bei den zehn Startfarben ergibt das 40 Farbtöne als Standard, 60 als Maximum; das ist der Startumfang, keine Obergrenze des Katalogs. Alle gespeichert, keine Neugenerierung beim Aktivieren.
- **Variantenstärke** beim Erzeugen der Nuancen einstellbar, Standard „ausgewogen“, „dezent“ als weitere Stufe; keine großen Farbsprünge als Standard (AKTE-B2).
- Ändert sich eine Ausgangsfarbe, werden die automatisch abgeleiteten Nuancen im selben Geltungsbereich (global oder Profil) nachgezogen. **Von Hand korrigierte Nuancen bleiben erhalten**; neu erzeugen nur auf ausdrücklichen Wunsch mit Vorschau der betroffenen Werte. Diese Vorschau in der Farbpflege ist etwas anderes als die entfallene Paletten-Preview. Die genaue Rechenformel ist technisch offen.
- Keine automatische Ähnlichkeitsprüfung, kein Mindestabstand; Sichtprüfung bei Abnahme, Pastell besonders.
- Katalogfarben nicht regulär löschen, nur ersetzen; Nuancen deaktivieren statt löschen. Änderung wirkt überall, wo die Farbe verwendet wird (Farbtest, Profilkorrektur, Farbsperren).
- Farbwerte sind Referenzen, keine gemessene Lichtfarbe.

### 4.2 Geräteprofile und Korrektur (SOLL, AK F2.1/F2.2, AKTE-B3)
- Profile frei anlegbar, benennbar, Lampen zuordenbar. Gepflegt werden nur Abweichungen.
- Korrektur-Kaskade: **Standard → Geräteprofil → Einzellampe**, die genaueste gewinnt.
- **Farbsperre je Profil** optional: diese Farbe wird auf dem Profil nicht ausgespielt.
- Zwei HA-Systeme (eigener Haushalt, Eltern): Profile und Korrekturen je Installation getrennt.

### 4.3 Lichtquellen und Bildordner (SOLL, Benni 15.12., ersetzt die Farbpaletten)
- **Ein Begriff statt Paletten:** Farbiges Licht holt seine Farben immer aus einem **Bild**. Dahinter steckt dieselbe Rechenkette wie bei Screen Harmony (§9): Bild rein, jede Lampe liest ihr Messfeld, Farbe raus.
- **Stand der Umsetzung (beta.2, [#34](https://github.com/levtos/luma/issues/34) E1, E2):** Bildordner liegen in der Integration `levtos/image-colors`, nicht in Kaleido; Luma liest je Ordner das Farbraster und schaltet dessen Schalter „Aktiv“. Sechs Ordner je Installation. Die Cover-Stufe wartet auf [prisma#273](https://github.com/levtos/prisma/issues/273).
- **Arten von Lichtquellen:**
  - **live**: Fernsehbild, PC-Bildschirm, eventuell Wand-Dashboard (Screen Harmony, §9).
  - **Bildordner**: nummerierte Einzelbilder (1, 2, 3 …), Diashow in fester Reihenfolge und in Schleife. Wechselintervall und Überblendung am Ordner einstellbar (Startwert 15 s, weich überblendet, nie hart). Ein Ordner mit **einem** Bild ist ein fester Look und ersetzt die frühere feste Palette.
  - **Cover** des laufenden Mediums (E16): ein Einzelbild, z. B. das Spielcover von der PlayStation.
- **Helligkeit kommt nie aus dem Bild**, sondern aus den Luma-Regeln (Tagesphase, Raum dunkel). Das Bild liefert nur die Farben (Benni 15.12.).
- **Feste Lampenpositionen:** Jede Lampe liest immer denselben Bildbereich (z. B. Lampe 2 = links unten). So wandert ein Farbverlauf ruhig durch den Raum. Die Farben je Lampe dürfen beim Einlesen des Ordners vorab berechnet werden.
- **Party (Benni 15.12., O22):** ein Anlass mit eigenem Party-Ordner. Benni setzt ihn **von Hand** („heute ist Partytag“) oder legt ihn auf **bestimmte Tage** (z. B. Geburtstag 21.10., Silvester). Von Hand gesetzt gilt er bis Ende des Betriebstags oder bis Benni ihn ausschaltet (Startwert).
- **Ordnerwahl:** je Anlass (Karneval, Halloween, Advent, Geburtstag …) und Jahreszeit. Mehrere Varianten je Jahreszeit sind erlaubt, z. B. ein anderer Herbstordner je Kalenderwoche. **Vorrang (Benni 15.12., O26):** Luma hat in den Einstellungen eine **Rangliste der Anlässe**, die Benni ändern und ergänzen kann. Ab Werk: einzelne Tage (Party, Geburtstag, Silvester …) vor besonderen Zeiträumen (Karneval, Advent …) vor den vier Jahreszeiten. Die Jahreszeiten sind immer der Rückfall. Gelten zwei Anlässe gleichzeitig, gewinnt der höhere Rang. Anlässe aus dem Kalender liefert Prisma (E9).
- **Ordner anlegen:** typischerweise aus einem Video, aus dem jede Sekunde oder alle 10 s ein Bild entnommen wird. Abgespielt wird immer die Bildfolge, nie das Video. Die Schleifenlänge ist Anzahl Bilder × Intervall (z. B. 120 Bilder × 15 s = 30 min).
- **Rückfallkette:** Fällt die gewählte Lichtquelle aus (live leer, veraltet, fehlerhaft oder mehrmals in Folge vollständig schwarz; Ordner fehlt oder ist fehlerhaft; Kriterien §15 R20), gilt der Reihe nach: **Cover des laufenden Mediums** (Benni 15.12.) → **Anlass- bzw. Jahreszeit-Ordner** → **Standardbild**. Läuft kein Medium, entfällt die Cover-Stufe. **Musik-Cover werden nicht verwendet**, weil sie mit jedem Lied wechseln und die Stimmung zerreißen (Benni 15.12.). Die Cover-Stufe gilt nur für Film, Serie und Spiel. Das Standardbild liefert Luma mit; Benni kann es durch ein eigenes Bild ersetzen (z. B. aus dem `www`-Ordner). Jeder Rückfall ist in der Warum-Ansicht sichtbar.
- Mitgeliefert werden je Jahreszeit ein Ordner und das Standardbild, editierbar, nicht löschbar. Eigene Ordner sind löschbar (mit Bestätigung und Verwenderliste).
- Keine Bildhistorie, keine privaten Bilder im Repo oder Journal. Live-Bilder werden nie gespeichert (§9).

### 4.4 Kelvin (SOLL, P36 Frage 8, AKTE-B5)
- Vier mitgelieferte Stufen **2700 / 4000 / 5000 / 6500 K**, weitere frei anlegbar.
- **Eine** Kelvin-Definition (Weißton je Tagesphase), ab Werk je Hauptphase: Morgen 6500, Tag 5000, Abend 4000, Nacht 2700 K. Detailphasen erben und sind einzeln änderbar. Keine Varianten je Jahreszeit. Folge der Gruppierung 3–4–4–1: Frühmorgen erbt 6500 K (Beginn frühestens 04:12), frühe Nacht erbt 4000 K. Bei der Abnahme prüfen (O28).
- Eine Kelvin-Definition kann drei Arten haben (AKTE-B5): **statisch**, **gerichteter Verlauf** (z. B. Wecklicht: Start warm und dunkel, sanft hoch) und **Pendeln** in einem Bereich (Start, Ziel, Intervall, Übergang einstellbar). Die Entscheidung vom 08.12. legt nur fest, welche Definition ab Werk mitkommt (statisch je Tagesphase); den Pendelmodus hat sie nicht abgeschafft (Klarstellung aus CG Delta 2).
- Kelvin und Helligkeit getrennt; Min/Max aus Gerätefähigkeit (BELEG, heute nicht begrenzt).

---

## 5. Regeln (wann leuchtet was)

### 5.0 Tagesphasen (M9.2, freigegeben 15.12.2026, [Prisma#266](https://github.com/levtos/prisma/issues/266))

| Hauptphase | Detailphasen |
|---|---|
| Morgen | Frühmorgen · Morgen · Spätmorgen |
| Tag | Vormittag · Mittag · Nachmittag · später Nachmittag |
| Abend | früher Abend · Abend · Spätabend · frühe Nacht |
| Nacht | Nacht |

- **Prisma berechnet** die Tagesphase astronomisch aus Sun2 (gleitende Mischung Sommer/Übergang/Winter). Luma liest Haupt- und Detailphase nur und rechnet nie selbst. Beispiele (Wuppertal): Frühmorgen beginnt übers Jahr zwischen 04:12 und 05:35, die Nacht zwischen 23:22 und 00:51.
- **Die Tagesphase ist kein Hell/Dunkel-Signal.** Ob Licht nötig ist, entscheidet allein „Raum dunkel“ (§5.2). Die Tagesphase bestimmt nur, *wie* das Licht aussieht (Helligkeit, Kelvin, Freigabe der Gruppen).
- **Unbekannte Tagesphase** (Prisma meldet `unknown`): An brennendem Licht ändert Luma nichts. Muss Licht neu angehen (Raum wird dunkel, Taster, Ankunft), nimmt Luma die **letzte gültige Tagesphase**, damit die Wohnung nicht dunkel bleibt (Teufelsadvokat 5, 15.12.). Sobald die Phase wieder gültig ist, wird neu ausgewertet.
- **Schlummer ändert die Tagesphase nie.** Waking hebt nur die Helligkeitsgrenze auf (§5.5).

### 5.1 Lichtwunsch und Prioritätskette (SOLL, Bestand F56)
- **Anlass × Tagesphase → Lichtquelle oder Kelvin-Definition + freigegebene Lichtgruppen + Helligkeit.**
- Erste passende Regel gewinnt. Bestandsreihenfolge Wohnzimmer (übernehmen, G7), ergänzt um die Sonderregeln 2a–2c (Benni 15.12.):

| Prio | Regel |
|---|---|
| 2 | Sleep → aus (Hard-Off, **einmal beim Schlafbeginn**; was danach von Hand eingeschaltet wird, ist eine manuelle Ausnahme) |
| 2a | Nachtweg (Raumtaster „an“ während Sleep, §5.4) |
| 2b | Waking (bis 255, **auch bei hellem Raum**: Das Licht soll wecken; Benni 15.12.) |
| 2c | Raumtaster „an“ und Arbeitslicht: ein bewusster Tastendruck schlägt die Automatik, auch Theater-Mode und „Raum nicht dunkel“ |
| 2d | Anruf aktiv: Wohnbereich heller, solange der Anruf läuft (Benni 15.12.) |
| 3 | Abwesend (away, bzw. „Wohnung verlassen“ nach 30 s Nachleuchten) oder bei Eltern, ohne laufende Simulation, **oder** Raum nicht dunkel **und Mindestbrenndauer (15 min) abgelaufen** → aus (bei Eltern im Dunkeln läuft die Simulation, §5.6; §15.2 R42) |
| 4–5 | Private Time (auch bei „Date aktiv“, gleiches Licht, Benni 15.12.), Homeoffice (beide bleiben, Benni 15.12.; Haushalt ist im Arbeitslicht aufgegangen, Prio 2c) |
| 7 | Anwesenheitssimulation |
| 8 | Musik |
| 9 / 10 / 11 / 12 | PS5 / Nintendo / TV inkl. Apple TV (Kino) / PC |
| 13 | Tagesphase mit Anlass- bzw. Jahreszeit-Ordner (Endpunkt) |

- **Homeoffice bleibt** (Benni 15.12.), auch wenn es gerade selten greift. Ein späteres Neubauen wäre teurer als eine ruhende Regel. Prisma-Wahrheit wie im Bestand (Homeoffice-Signal, zuhause, Werktag); Licht wie im Bestand: Deckenlicht kühlweiß (Bestand 5000 K).
- **Arbeitslicht (= früher „Haushalt“, Benni 15.12.):** ein Modus für Arbeit und Haushalt. Auslöser: Raumtaster „an“ lang **oder** Knopf (Wandtablet, iPhone, Dashboard); Prisma macht daraus eine Wahrheit „Arbeitslicht aktiv“. Licht: **Deckenlampe hell plus das Licht der Tagesphase**, unabhängig von Theater-Mode, Medien und Raum dunkel (Prio 2c). **Keine Höchstdauer:** endet **nur per Knopf** (Raumtaster „aus“ schaltet nur seinen Bereich, Benni 15.12., R5), beim Schlafbeginn, **beim Gehen zu den Eltern** (Benni 15.12., R2) oder bei „wirklich weg“. Heute gibt es keinen Knopf; Benni deaktiviert stattdessen die ganze Light Policy.
- **Anruf (Benni 15.12.):** Solange Prisma „Anruf aktiv“ meldet, Benni **zuhause** ist und der Raum dunkel ist, macht Luma den Wohnbereich heller: Licht der Tagesphase plus Deckenlampe, wie beim Arbeitslicht. Nicht während Sleep. Nach dem Anruf geht es mit der normalen Kette weiter (sanfter Übergang).
- **Date (Benni 15.12.):** „Date aktiv“ wird wie Private Time behandelt (Prio 4, gleiches Licht), kein eigener Modus.
- **Besuch (Benni 15.12.):** „Besuch da“ ändert an der Kette nichts; Besuch ist für Luma nur eine Info.
- **Umschalter Theater-Mode ↔ Screen Harmony (Benni 15.12.):** Ein Knopf (Wandtablet, iPhone, Dashboard) schaltet während einer laufenden Wiedergabe in beide Richtungen um: Theater-Mode → Screen Harmony (= Wahl *Immersiv*: Farben vom Bildschirm, Helligkeit aus der Tagesphase) und zurück. Steht der Titel auf *Standard* oder *Ordner X*, führt der erste Druck in den Theater-Mode. Gilt immer, nicht nur bei Besuch.
  - **Nur für jetzt:** Der Druck gilt für die laufende Wiedergabe und endet, wenn sie endet bzw. das führende Gerät wechselt.
  - **Taste „Merken“:** speichert die gerade aktive Wahl als Einstellung **für diesen Titel** (Titel überschreibt Quellen-Standard, §5.3). Der Quellen-Standard des Geräts bleibt unverändert; ändern lässt er sich weiter in den Einstellungen. Gespeichert wird am Titel in Prisma (E12, Benni 26.12.), nicht in Luma.
- **„leise“** (Prisma: Etagentür offen, Lied stummgeschaltet) betrifft nur die Lautstärke; Luma liest es nicht.
- **Helligkeit** kommt aus der Tagesphase: Helligkeitsprofil für alle 12 Detailphasen, ab Werk erben die Detailphasen von ihrer Hauptphase (3–4–4–1, §5.0).
- **Freigabe ≠ an:** freigegebene Gruppen leuchten nur, wenn die Gates passen. Nicht mehr freigegebene Gruppen gehen aus, sofern keine andere gültige Regel sie braucht („keine gestrandeten Lampen“).
- **Gruppen-Nudge:** relative Helligkeitskorrektur je Lichtgruppe (Richtwert −5 bis −10 %).
- Lampen ohne Gruppe bleiben unberührt (Annahme aus P36).
- **RGB und Weißlicht sind unabhängig:** Eine Lichtquelle schaltet nie von selbst eine weiße Deckenlampe (CCT) ein. Welche Gruppen leuchten, entscheidet allein die Freigabe (AKTE-B5/C).

### 5.2 Raum dunkel / Lux-Gate (SOLL, F56 08.12.)
- Gate richtet sich nach **Raum dunkel** (E2): an unter **40 lx**, aus über **90 lx**.
- Einschalten sofort; ausschalten erst, wenn das automatische Licht mindestens **15 min an** war **und** Prisma **5 min am Stück** hell meldet. Zuständigkeit (R8): Prisma meldet „Raum dunkel“ mit 40/90 lx und der 5-min-Bedingung; die 15-min-Mindestbrenndauer ist eine **Luma-Frist** ab dem Einschalten, keine Prisma-Bedingung.
- Rückfall bei Sensorausfall: Außenschwellen (Winter 300/500, Frühling/Herbst 350/500, Sommer 400/550 lx).
- Eingemessen wird der Lampenbeitrag **in Weiß bei der jeweiligen Helligkeit**. Farbiges Licht ergibt weniger Lux, es wird also eher zu viel abgezogen: Der Raum gilt dann eher als dunkel, und das Licht bleibt an. Das ist die sichere Richtung (Teufelsadvokat 10, 15.12.).
- Henne-Ei-Schutz (Benni 14.12.): Prisma rechnet mit dem **Tageslichtanteil**, also Messwert minus erwarteter Beitrag der gerade eingeschalteten Lampen (je Lampe/Gruppe und Helligkeit eingemessen, §7.1). Eingeschaltetes Licht schaltet sich so nicht selbst aus. Das ersetzt die frühere Krücke „Aus-Schwelle = An-Schwelle + Beitrag + Reserve“.
- **Rollo wird nicht herausgerechnet:** Ein heruntergefahrenes Rollo macht den Raum wirklich dunkler, also darf Licht angehen. Der Rollostand erscheint nur als Erklärung in der Warum-Ansicht („Raum dunkel, Rollo unten“), nicht in der Rechnung.
- Wetterregel R10 entfällt.

### 5.3 Medien, Kino, Gaming (SOLL, F56 F2 + 08.12.)
- **Quelle-Standard, Titel überschreibt:** Jede Quelle (PS5, Nintendo, PC, Apple TV/TV, **HomePods/Musik**, künftige) hat einen einstellbaren Standard mit vier Wahlen (Benni 15.12.): *Standard* (die normale Kette läuft weiter, am Ende der Anlass- bzw. Jahreszeit-Ordner), *Theater-Mode* (Wohnzimmer dunkel, Bias Light bleibt an), *Ordner X* (ein bestimmter Bildordner, z. B. für ein Spiel mit farblosem Bild) oder *Immersiv* (Screen Harmony live, §9; O9 = A). Ein Titel kann eine eigene Wahl bekommen; neue Titel erben automatisch den Quellen-Standard. Prisma liefert dafür das aktive Gerät, den Titel bzw. das Spiel und die am Titel gespeicherte Wahl (Benni 26.12., ersetzt „die Wahl je Titel ist Luma-Einstellung“). Eine Wahl gilt für alles darunter, bis dort etwas Eigenes steht; Benni will das wie bei der PS5 auch je Streaming-App. Dieselbe Wahl ist in Prisma, in Luma und später in der Mediathek von Kaleido änderbar; alle ändern denselben Eintrag, es gibt keine zweite Speicherung.
- Die Titelliste lebt in der **Katalogpflege in Prisma**, nicht in Luma.
- **Menü-Eintrag je Quelle (Benni 16.12.):** Meldet Prisma für eine Quelle einen Menü-Zustand (heute PS5: `media.activity` = `ps5_menu`, Konsole am TV ohne Spielsitzung), wird das Menü **wie ein eigener Titel** behandelt und hat eine eigene Wahl (Standard, Theater-Mode, Ordner X, Immersiv). Ohne eigene Wahl **erbt** der Menü-Eintrag den Quellen-Standard. Die Werkseinstellung entscheidet Benni nach dem Live-Test von Immersiv (O30). Ob Prisma den Menü-Zustand auch für weitere Quellen (z. B. Nintendo, Apple-TV-Startbildschirm) liefert, wird vor L3 geprüft (G2).
- Keine Vorbelegung: Standardwerte setzt Benni bei der Einrichtung; bis dahin läuft die normale Kette, in der Einrichtung als offen sichtbar.
- **Welche Quelle gerade zählt, entscheidet allein Prisma** (`media.lead_device`, führendes Mediengerät). Luma führt keine eigene Medien-Rangfolge mehr (Teufelsadvokat 4, 15.12.); die Zeilen Musik und PS5/Nintendo/TV/PC in §5.1 gelten nur für das jeweils führende Gerät. Live-Befund 15.12.: Bei Apple-TV-Wiedergabe meldet Prisma heute `unknown` → [Prisma#285](https://github.com/levtos/prisma/issues/285).
- **Führendes Gerät kurz unbekannt (Review 24.12.2026):** War gerade eine Medienregel aktiv (Theater-Mode samt Pause-Licht) und wird das führende Gerät unbekannt, hält Luma die letzte Medienentscheidung (Start 5 Minuten, einstellbar), danach läuft die normale Kette. Dasselbe gilt, wenn das Gerät bekannt, sein Wiedergabezustand aber nicht lesbar ist, und nur für die Entscheidung derselben Quelle. Beide Unklarheiten teilen eine Frist; ein Wechsel zwischen ihnen beginnt sie nicht neu. Das gilt auch über einen Neustart. Ein bestätigtes „nichts läuft“ beendet sie sofort. Einen Rückgriff auf andere Quellen gibt es weiterhin nicht (R14).
- Raum nicht dunkel (Prio 3) schlägt alles ab Prio 4, auch Gaming und Kino.
- **Theater-Mode läuft auch bei anwesenden Eltern** (Eltern-Sperre gestrichen). Wer Licht braucht, drückt „an“.
- **Kino × manuell = Option C:** Kino schaltet nur von der Automatik gesteuerte Lampen aus; manuell eingeschaltete bleiben an.
- Serie/Film-Unterscheidung braucht keine neue Logik: läuft über Quelle-Standard und Titel-Zuordnung.
- **Pause-Licht (Benni 14.12.):** Läuft auf einer Quelle Theater-Mode und wird die Wiedergabe pausiert, gehen die normalen Wohnbereichsgruppen gedimmt an (Kelvin der Tagesphase; R15) (Standard 20 % der Tagesphase, einstellbar; kurze Verzögerung, Standard 5 s, damit kurzes Pausieren nichts auslöst). Geht die Wiedergabe weiter, wird es wieder dunkel (mit der Wechselzeit). Braucht von Prisma den Wiedergabezustand der Quelle (spielt/pausiert).
- **Musik (Benni 13.12., O3 = B):** Die HomePods sind eine normale Quelle nach demselben Muster und ersetzen die alte Sonder-Musikregel (Prio 8). Ab Werk steht die Quelle auf „Standard“, ändert also nichts, bis einem Titel bewusst ein Ordner zugeordnet wird (z. B. Geburtstagslied). Läuft nur Musik, gilt der Anlass- bzw. Jahreszeit-Ordner. Party ist ein von Hand gesetzter Anlass mit eigenem Party-Ordner (§4.3, O22). Prisma führt die HomePods bereits als Quelle (`media.homepods.playback`, `media.homepods.track_class`); die Aussage aus [#56](https://github.com/levtos/benni_light_policy/issues/56) (07.12.), die HomePods seien keine Medienquelle mehr, betraf die alte Medienkette, nicht Prisma.

### 5.4 Manuelle Bedienung, Raumtaster, Arbeitslicht (SOLL, F56 + P36, 08.12.)
- **Manuelle Ausnahme** (Lampe von Hand verändert, Prisma meldet „manuell“) endet **nur** durch Gegentaste im Raum, Sleep oder Anwesenheit „wirklich weg“. Dunkelwerden und stärkere Regeln beenden sie **nicht**. Bei Eltern zählt nicht als weg.
- Die manuelle Ausnahme gehört zum gespeicherten Zustand von Luma und **übersteht einen Neustart**; sie endet nur durch die drei Ereignisse oben. Das ist kein Wiederaufleben des alten `manual_off`-Merkers (P4-64 hat diesen Mechanismus gestrichen), sondern derselbe Zustand im neuen Speicher (K4/K7). Beim Neustart wird kein alter Lampenbefehl abgespielt (Widerspruch aus CG Delta 3 aufgelöst; Grundlage: Benni 07.12. „manueller Zustand bleibt, endet durch Sleep oder echtes Weggehen“).
- **Herkunft noch unklar** (Prisma meldet „unknown“, solange die Zuordnung läuft): Auf dieser einen Lampe überstimmt Luma nichts automatisch. Korrigiert Prisma die Herkunft nachträglich, wird das berücksichtigt, ohne eine berechtigte manuelle Ausnahme versehentlich zu löschen. Eine fehlgeschlagene Herkunftsanmeldung wird als Fehler protokolliert; ein danach bestätigtes „manuell“ gilt als manuell (KA K6).
- **Herkunft bleibt unklar (Review 24.12.2026):** Kann Prisma niemanden zuordnen (z. B. bei einem direkt gekoppelten Wandschalter), ist die Lampe wie bei einer manuellen Ausnahme geschützt und wird an denselben Grenzen wieder frei: Gegentaste, Schlafbeginn oder „wirklich weg“. Maßgeblich ist der Zeitpunkt der Beobachtung. Die Obergrenze im Bad (§5.7) gilt unabhängig davon.
- **Flurlampen sind ausgenommen (Benni 24.12.2026):** Für sie gelten weder die manuelle Ausnahme noch der Schutz bei unklarer Herkunft (§5.7).
- Bei laufendem Farbwechsel steigt **nur die betroffene Lampe** aus und kommt nach Ende der Ausnahme wieder rein. Ausgefallene Lampe: draußen, solange Prisma „nicht erreichbar“ meldet. Sind alle draußen, endet der Ablauf.
- **Raumtaster** (Wohnzimmer, Küche, Schlafbereich, Bad): zwei Tasten, wirken auf **ihre zugeordneten Lichtgruppen** (offener Loft: der Schlafbereich ist eine Lichtgruppe, kein Raum; Teufelsadvokat 6, 15.12.). „Raum dunkel“ kommt für den ganzen Loft aus dem Wohnbereich.
  - **„an“ kurz:** startet die reguläre Lichtlogik des Raums (Lichtwunsch der aktuellen Tagesphase), **unabhängig** von Raum dunkel, Gruppenfreigabe und Theater-Mode. Hält bis „aus“. Ist **kein Wach-Signal**.
  - **Schlafbeginn beendet die Überstimmung** (Benni 13.12., O1 = B): Wer abends „an“ gedrückt hat und mit dem Bettschalter schlafen geht, bekommt wie gewohnt Hard-Off.
  - **„an“ während Sleep = Nachtweg** (Benni 13.12., verfeinert 14.12.): kein Wach-Signal, Sleep bleibt bestehen. Gedacht für den Weg Bett → Küche → Flur → Bad und zurück. Ersetzt die Folge aus Frage 2 vom 08.12. („bei Sleep gilt das Helligkeitsprofil der Nacht-Phase“).
    - Die **Nachtweg-Lampen** gehen an: eine einstellbare Auswahl (z. B. eine Lampe im Schlafbereich, eine im Wohnbereich), als **Nachtlicht** (einstellbar; Standard warmweiß, sehr gedimmt). Die Flurlampe kommt wie gewohnt über den Bewegungsmelder (Nachtstufe).
    - **Hinweg:** Erkennt der Flur-Bewegungsmelder Bewegung, gehen die Nachtweg-Lampen kurz danach aus (Standard 20 s), Benni ist dann im Bad. Das Badlicht bleibt manuell.
    - **Rückweg:** Die nächste Bewegung im Flur (Rückkehr aus dem Bad) schaltet die Nachtweg-Lampen wieder an, für die Rückweg-Zeit (Standard 60 s, bei Bedarf 90 s), danach sanft aus. **Damit ist der Nachtweg beendet**; es brennt nichts nach, damit Benni schnell wieder einschläft (Benni 14.12., Loft, Weg ca. 3 m).
    - **Früheres Ende:** „aus“ beendet den Nachtweg sofort. Kommt nach „an“ gar keine Flurbewegung, gehen die Lampen nach dem Nachtlicht-Timer aus (Standard 3 min). Kommt nach dem Hinweg keine Rückweg-Bewegung, endet der Nachtweg still nach einer Höchstdauer (Standard 30 min), ohne dass dabei Licht brennt.
  - **„aus“ kurz:** Licht im Raum aus, setzt die Überstimmung zurück (manuelles Aus).
  - **„an“ lang = Arbeitslicht:** Deckenlampe hell plus Licht der Tagesphase, hält Theater-Mode zurück. Arbeitslicht und Haushaltslicht sind derselbe Modus; auslösbar auch per Knopf (§5.1, Benni 15.12.).
  - **Ende der Überstimmung:** „aus“, Schlafbeginn, **Gehen zu den Eltern** (Benni 15.12., Review [#71](https://github.com/levtos/benni_light_policy/issues/71)) und **„wirklich weg“** (Benni 15.12.). So brennt nach dem Gehen nichts weiter. Das **Arbeitslicht** endet nur per Knopf, beim Schlafbeginn, beim Gehen zu den Eltern oder bei „wirklich weg“ (§5.1).
- Räume mit nur Kelvin-Lampen ohne Automatik (z. B. Küche): Taster ist eine Luma-Eingabe, Luma liefert Kelvin-Definition + Helligkeit der Tagesphase.

### 5.5 Schlaf und Wecken (SOLL, P4-64, F56 F3)
- **Sleep:** Hard-Off für steuerbares Licht **beim Schlafbeginn**, auch gegen manuelle Bedienung und gegen eine vorher gesetzte Raumtaster-Überstimmung. Es wird nicht die ganze Nacht durchgesetzt: Was Benni danach von Hand einschaltet, bleibt als manuelle Ausnahme an (Benni 15.12.). Während Sleep holt „an“ das Nachtlicht mit Timer (§5.4). Ausnahme: ereignisgebundenes, gedimmtes Orientierungslicht mit Auto-Off (Flur); Flurlampen kennen keine Handbedienung (§5.7).
- **Bettschalter:** Was er bedeutet (Schlafbeginn, Nachtweg, Aufwachen), legt **Schlummer** fest; Luma liest nur die Folgen (Sleep, Taster-Ereignis). Wird mit dem Schlummer-Lastenheft geprüft (Teufelsadvokat 11, 15.12.).
- **Pre-Sleep ist neutral** (normale Kette). Der Bestandscode behandelt `provisional_sleep` wie Sleep: muss angepasst werden.
- **Waking:** hebt die tagesphasenabhängige Helligkeitsgrenze auf; erlaubt bis 255, das ist eine **Freigabe, kein Zwang** (M9.2-Freigabe 15.12.). Alle dafür definierten Lampen gehen an (Bestand: Deckenlampe Wohnzimmer). CCT-Gruppen spielen das Wecklicht (Kelvin-Verlauf), RGB-Gruppen spielen einen **Sonnenaufgang-Ordner** (Benni 15.12.: Farben wandern von Dunkelrot über Orange zu Weiß; Helligkeit steigt weiter nach der Regel, Waking-Freigabe bis 255) mit sanftem Einschalten. Eine eigene Wecklicht-Farblogik entfällt. Waking ignoriert Raum dunkel, auch an einem hellen Sommermorgen (Prio 2b, Benni 15.12.).
- **Awake:** Wecklicht aus, danach normale Auswertung mit Lux-Regel.
- Der alte Wake-Up-Subentry (feste 6500 K, max. 30 s) wird abgelöst.

### 5.6 Abwesenheit und Anwesenheitssimulation (SOLL, P4-64)
- Abwesend ohne Simulation → aus.
- **Heimkommen (Bestand R12, übernehmen):** Meldet Prisma die Ankunft, endet eine laufende Anwesenheitssimulation sofort, und Luma wertet sofort neu aus, noch bevor die Anwesenheit ganz auf „zuhause“ steht. Ist der Raum dunkel, geht das Licht der aktuellen Tagesphase sanft an. Eine vor dem Weggehen gesetzte manuelle Ausnahme ist durch „wirklich weg“ schon beendet.
- Simulation bei **away oder bei Eltern** × dunkel × Zeitfenster (Benni 13.12., O14 = C: die Wohnung soll in der dunklen Jahreszeit bewohnt wirken, auch wenn Benni nebenan ist). Ankunft (home) stoppt sie ohne Wiederherstellen. Ändert P4-64 D-3 („parents regulär“) und den Bestand (Prio 3 schaltet bei Eltern aus).
- Zwei verschiedene Unklarheiten, getrennt behandelt (P4-64, Korrektur aus CG Delta 3):
  - **Anwesenheit unklar:** Es gilt der letzte gültige Anwesenheitskontext; alle anderen Regeln laufen normal weiter.
  - **Simulationsvertrag unklar:** Eine laufende Simulation läuft höchstens bis zum Ende ihres Zeitfensters weiter, eine neue startet nicht.
- **Nur abends (Benni 15.12.):** Die Simulation läuft ab Dunkelheit bis zur Schlafenszeit des nachgespielten Abends, nie morgens. Morgens schläft Benni oder ist weg, und dann ist es meist hell; ein Licht am Morgen ergibt kein glaubwürdiges Bild.
- **Nachspielen statt Regelwerk (Benni 15.12., Richtung beschlossen):** Die Simulation spielt einen echten Abend nach, an dem Benni zuhause war (aufgezeichneter Lichtablauf von damals). Wie lange und wie viele Abende aufgezeichnet werden und wie ein Abend ausgewählt wird, ist technisch und wird beim Ausarbeiten entschieden. Datenschutz: aufgezeichnet wird nur der Lichtablauf, keine Bilder. Entscheidungen Benni 15.12. (Teufelsadvokat 8): **Alle** aufgezeichneten Abende können drankommen. Der Ablauf wird am **Beginn der Dunkelheit** ausgerichtet, nicht an der alten Uhrzeit. Abschnitte im Theater-Mode werden mit dem **normalen Licht der Tagesphase** gefüllt (keine Sonderregel, kein eigener Ordner). Aus der Aufzeichnung kommt nur, welche Lampe wann an oder aus ist; die **Helligkeit kommt wie immer aus der Tagesphase**, die Farben aus dem Ordner der Tagesphase.
- Laut HA-Historie lief die Simulation im Bestand durchaus (Modus `presence_sim`, 28 Zeiträume in den 4 Wochen bis 15.12.). Die frühere Annahme „lief nie“ war falsch.

### 5.7 Flur und Bad (SOLL, F56 F3)
- **Flur:** zwei Stufen **Wach** und **Nacht**, je eine Kelvin-Definition mit eigener Helligkeit (Anhalt: Nacht ~2700 K, Wach ~3500–4000 K), Auto-Off (Bestand 120 s). Nacht = Orientierungslicht während Sleep.
- **Flur richtet sich nach seiner eigenen Helligkeit** (Benni 14.12.): Bewegung im Flur schaltet das Licht ein, wenn der **Flur selbst** dunkel ist (eigener Lux-Wert des Bewegungsmelders, Standard-Schwelle 100 lx, einstellbar), unabhängig von Außen- und Wohnzimmerhelligkeit. Grund: Der Flur hat kein Fenster; ist die Verbindungstür angelehnt, ist er dunkel, auch wenn es draußen hell ist. Die Lux-Schwelle entscheidet nur beim Einschalten; ausgeschaltet wird über „keine Bewegung“, daher schaltet sich das Flurlicht nicht selbst aus. Allgemein: Jeder Raum mit eigenem Lux-Sensor bekommt sein eigenes „Raum dunkel“ in Prisma (§3 E2).
- **Flurlampen kennen keine Handbedienung** (Benni 24.12.2026, [#10](https://github.com/Levtos/luma/issues/10)): Sie reagieren nur auf den Bewegungsmelder; die manuelle Ausnahme und der Schutz bei unklarer Herkunft (§5.4) gelten für sie nicht. Brennt eine Flurlampe ohne Bewegung, geht sie nach der Auto-Off-Zeit aus, egal, wer sie eingeschaltet hat. Gezählt wird ab dem späteren Zeitpunkt: beobachtetes Einschalten oder Ende der letzten Bewegung. Wurde sie ausgeschaltet, schaltet die nächste neue Bewegungsflanke wieder normal ein; während derselben laufenden Bewegung schaltet Luma nicht dagegen. Die Frist übersteht einen Neustart. Alle anderen Räume bleiben unverändert.
- **Bad:** nur Schalter (Shelly, an/aus). Vergessensschutz **3600 s** als **Obergrenze** (F56 F3) ab bestätigtem Einschalten; Aktivität oder Neustart verlängern ihn nicht. Er ist eine Bad-eigene Aus-Regel mit Vorrang vor der manuellen Ein-Ausnahme im Bad (gilt nur dort). Bei „wirklich weg“ schon früher aus.
- Flur und Bad nehmen beim Start denselben Prüfpfad wie das Wohnzimmer (Bestandsfehler G17 beheben).

---

## 6. Abläufe und Zeiten

| Was | Wer spielt es ab | Standard |
|---|---|---|
| Sanftes Einschalten (unterscheidet „war aus“ von „war schon an“) | Regelteil | Beispiel 15–30 s |
| Ausschalten (alle Aus-Fälle inkl. Sleep-Hard-Off) | Regelteil | eine globale Ausschaltzeit, 0 = sofort |
| Wechsel des Lichtwunsches auf brennenden Lampen (Lichtquelle oder Helligkeit, z. B. Phasenwechsel) | Gestaltungsteil | eine globale Wechselzeit, Startidee 10–15 s, nie hart |
| Bildwechsel innerhalb eines Ordners | Gestaltungsteil | Intervall/Überblendung am Ordner (Startwert 15 s) |
| Wecklicht-Verlauf | Gestaltungsteil | an der Kelvin-Definition |

- Alle Zeiten werden in Luma eingestellt (globale Einstellungen bzw. Gruppenansicht).
- **Retry:** Kommt eine Aktion nicht an, versucht Luma es erneut (editierbar), nie gegen manuelle Bedienung. Ein unbekannter Ausgang ist kein bestätigter Fehler (KA K5).
- **Fehlende oder gestörte Lichtquelle:** Es greift die Rückfallkette aus §4.3 (Cover → Anlass-/Jahreszeit-Ordner → Standardbild). Sichtbar in der Diagnose.
- **Neustart (K7):** Kaleido startet mit leerer Sollliste. Luma wertet mit gespeichertem Zustand (inkl. manueller Ausnahmen und Fristen), aktuellen Prisma-Eingängen und aktueller Uhrzeit neu aus und sendet nur, was laut aktuellem Ist und Hoheit wirklich nötig ist. Verpasste Aktionen werden nicht nachgeholt. Das ersetzt die ältere Formulierung „beim Start einmal den Sollzustand setzen“ (KALEIDO-SEND, 07.12.), Widerspruch aus CG Delta 3 aufgelöst. Prisma weg: nichts Neues bis zum vollständigen Snapshot.
- **Störungen (K4/K5/K7):** Eine fehlerhafte, unvollständige oder verspätete Auswertung widerruft keinen gültigen Sollzustand. Ist das Plugin gestört, wird nichts Neues gesendet und Bestehendes bleibt stehen; nach der Rückkehr neu auswerten. Bei HA-Ausfall wird die Warteschlange verworfen. „Ausgang unbekannt“ führt nicht zu blindem Wiederholen; neu entschieden wird anhand von Rückmeldung und aktuellem Ist.
- Rampen könnten später ein gemeinsamer Kaleido-Baustein werden, erst wenn ein zweites Plugin sie braucht.

---

## 7. Einrichtung, Test, Simulation

### 7.1 Einrichtungsmodus (SOLL, P36 Frage 6, KA K19)
- Bis zum Abschluss ist **keine Regel-Logik aktiv** und Luma sendet **nichts von selbst**. Erlaubt sind nur Aktionen, die Benni in der Einrichtung ausdrücklich auslöst (geführter Farbtest, Einmessen), über den normalen Sendeweg mit Hoheitsprüfung. So ist K19 Kriterium 2 („nichts gesendet“) zu lesen; sonst wären Farbtest und Einmessen in der Einrichtung unmöglich (Widerspruch aus CG Delta 4 aufgelöst).
- Umfang: Geräteprofile anlegen, Lampen zuordnen, Farbkatalog je Profil geführt durchtesten, Jahreszeit-Ordner und Standardbild sind mitgeliefert. Eigene Ordner danach.
- **Lampenbeitrag einmessen** (nachts, Lampen bzw. Gruppen nacheinander, auf mehreren Helligkeitsstufen); das Ergebnis nutzt Prisma, um den Tageslichtanteil zu berechnen (§5.2). Neu einmessen per Knopf, z. B. nach Umsetzen eines Sensors oder Lampentausch.
- Quellen-Standards (§5.3) werden hier gesetzt.
- Hinweis, wenn die alte Light Policy noch aktiv ist (vom Plugin-Manifest deklariert).

### 7.2 Testmodus / Farbtest (SOLL, P36 F2.3 + Frage 6)
- Farben auf echten Lampen prüfen; die Automatik lässt getestete Lampen in Ruhe.
- Ende per Taste oder **automatisch nach 60 min ohne Änderung** (Frage 6 vom 08.12. ersetzt die Opus-Zahl 10 min vom selben Tag).
- Nach Testende neu auswerten, nichts wiederherstellen.
- Getestet werden nur gespeicherte Ordner (keine Preview von Entwürfen).

### 7.3 Simulation (SOLL, KA K10)
- Eingänge und optional Uhrzeit überschreiben, echte Lampen reagieren. Szenario-Knopf „Raum dunkel erzwingen“ deklariert Luma selbst.
- Banner, Auto-Ende nach 60 min, nach Neustart beendet, im Journal als „simuliert“, nichts geht nach Prisma.
- Die Simulation arbeitet nur auf einer **Kopie** des Luma-Zustands; echter Zustand und echte Fristen bleiben unverändert. Bei Ende, Abbruch oder Fehler wird mit den echten Eingängen neu ausgewertet, kein alter Lampenzustand wiederhergestellt. Offline-Replay und Offline-Simulation steuern nie echte Lampen (KA K10).

### 7.4 Modulschalter
- Luma pausieren = Rückweg auf die alte Light Policy (K3, Big Bang für das gesamte Licht).

---

## 8. Oberfläche und Einstellungen
- Gemeinsame Luma-Oberfläche im Kaleido-Designsystem, Deutsch, ohne KI bedienbar.
- Alles aus §4–§7 einstellbar (G3): Gruppierung, erweiterter Bereich, Rücksetzen auf Standard.
- Helligkeit in Prozent anzeigen (intern 0–255).
- **Warum-Ansicht:** je Lampe/Gruppe, welche Regel gewonnen hat und warum (mit Prisma-Vertrag und Wert).
- Hinweis „neue Titel, Zuordnung prüfen“ (Badge) und Baum Quelle → Titel mit Vererbung: UX-Vorschläge, nicht beschlossen.
- Konfiguration gehört dem Plugin (eigenes Schema in der Kaleido-Datenbank); Prisma hält nur Referenzen (KA K4/K12, G3).

---

## 9. Screen Harmony – Kern (SOLL, Benni 15.12.)

Atmosphäre des Bildschirms als Lichtquelle, kein Ambilight. Screen Harmony ist **Kernbestandteil von Luma**, kein Vorbehalt und keine spätere Erweiterung: Seine Rechenkette (Bild rein, jede Lampe liest ihr Messfeld, Farbe raus) erzeugt **alle** Farben, für Bildordner, Cover und Live-Bild gleichermaßen (§4.3). Es ersetzt die Farbpaletten und trägt Immersiv und den Umschalter (§5.1). Ausführlicher Stand und Audit in [#57](https://github.com/levtos/benni_light_policy/issues/57).

**Nachweis:** Einzelbilder vom LG C4 sind auf dem Zielgerät belegt (Apple-TV-Oberfläche, Netflix, Disney+, PS5-Spiel; [#57](https://github.com/levtos/benni_light_policy/issues/57) §§10–11). Damit ist die frühere Einstufung „BEDINGT“ aus dem Audit vom 13.12. überholt. Der Dauerbetrieb (30-s-Takt über längere Zeit, HDR) wird in der Luma-Abnahme gemessen, nicht vorab als Bedingung. Govee- und PS5-Alternativen werden nicht weiterverfolgt; keine neue Hardware.

**Voraussetzungen (Bauabhängigkeit, kein Vorbehalt):**
- **Prisma [#274](https://github.com/levtos/prisma/issues/274):** Einzelbild vom Fernseher auf Anforderung (ein Abruf je Takt, nur wenn Luma ihn braucht), geschützter Antwortweg, **stabiler Titel-/Spielschlüssel** je Quelle (zwei Spiele derselben Klasse brauchen getrennte Profile). Prisma ist einziger Bildlieferant je Fernseher.
- **Kaleido-SDK:** Ein Plugin muss Bildbedarf melden und normalisierte Farbwerte als Eingang erhalten können (heute erlaubt das SDK nur Prisma-Eingänge). Gemeldet bei Kaleido [#11](https://github.com/levtos/kaleido/issues/11).

**Bildaufnahme (live):**
- Ein Einzelbild je Takt. Takt je Quelle/Titel einstellbar (Teil der Wahl *Immersiv*), **Startwert 30 s**, 5 s Überblendung. Die untere Grenze ergibt der Stufentest in der Abnahme (30 → 10 → 5 → 1 s; gemessen: Erfolgsquote, Antwortzeit des Fernsehers, Ruckler, Zahl der Lampenbefehle; Engpass sind eher die Lampen, Richtwert Hue ~10 Befehle/s).
- **PC als Live-Quelle:** Bildschirm-Abgriff unter Windows (z. B. HyperHDR). Übertragen werden nur Farben.
- Bild nur im Arbeitsspeicher; nach dem Auslesen sofort verworfen. Kein Bild, keine Bildadresse, kein Klartexttitel in Journal, Replay, Repo oder Supportdaten. Ins Journal gehen nur die ausgelesenen Farben.
- Bildaufnahme nur, wenn Luma sie wirklich braucht (laufende Wiedergabe, Wahl Immersiv, Licht freigegeben). Eine geöffnete Einstellungsseite allein löst nie eine Aufnahme aus.

**Vom Bild zur Lampe (technische Festlegungen Claude 15.12., Abnahme prüft):**
- **Messbereiche sind Rechtecke.** Ab Werk gibt es **fünf Felder**, angeordnet aus Sicht des Zuschauers und im Uhrzeigersinn nummeriert (Benni 22.12.): 1 vorn (oben im Bild), 2 rechts vorn (rechts oben), 3 rechts hinten (rechts unten), 4 hinten (unten), 5 links (linke Seite). Jede Lampe ist fest **einem** Feld zugeordnet, einstellbar in Luma. **Mehrere Lampen dürfen dasselbe Feld nutzen:** Die beiden Lampen im Schlafbereich übernehmen die rechten Felder (Lampe 6 = Feld 2, Lampe 7 = Feld 3). Lampen am selben Feld bekommen absichtlich dieselbe Farbe; die Regel „zu wenig Farben“ (O10) greift dafür nicht. Nur Lampen ohne Zuordnung bekommen die **Durchschnittsfarbe des ganzen Bildes**. Die Felder bleiben gleich, egal wie viele Lampen mitmachen. Wie viele Lampen mitmachen (5 oder 7), folgt aus den freigegebenen Lichtgruppen (O13).
- **Farbe je Messfeld (Benni, [#14](https://github.com/levtos/luma/issues/14) vom 23.12., gebaut 27.12.):** Es zählt die auffälligste Farbe, nicht der Durchschnitt, auch bei Lampen ohne Feld. Schwarz und fast Schwarz zählen nie. Eine Farbfamilie muss rund 8 % des Felds füllen. Sonst gilt bei hellem Neutral das Weiß der Tagesphase; Braun ist zurückgestellt und wird nur dann als warmes Orange gezeigt, wenn nichts anderes da ist; ein leeres Feld nimmt leicht abgewandelt die Farbe des Nachbarfelds. Die bisherige Farbe bleibt, solange sie ähnlich stark vertreten ist. Eine eigene Balkenerkennung gibt es nicht. Alle Zahlen sind Startwerte.
- **Bildrand je Titel:** vier Seiten einzeln, 1-cm-Schritte, 3 cm Standard bis 20 cm, gespeichert als Anteil der Bildfläche (Rechenweg [#57](https://github.com/levtos/benni_light_policy/issues/57) §13). Erst Rand abschneiden, dann verkleinern (Analyse höchstens 480 × 270).
- **Messbereiche je Titel verschiebbar**, eingestellt am echten Bild über den Knopf **„Bild holen“** (Einzelabruf auf Knopfdruck, nur zur Anzeige, nicht gespeichert; auch am iPhone bedienbar).
- **Farben direkt senden** (O23): Die Bildfarbe wird an Farbraum und Geräteprofil der Lampe angepasst und direkt gesendet, nicht auf den Katalog gerundet. So sind Übergänge stufenlos. Der Farbkatalog bleibt für Farbtest, Profilkorrektur und Farbsperren: Liegt eine Bildfarbe bei einer gesperrten Katalogfarbe, wird die nächste erlaubte genommen. Zwischenfarben beim Überblenden erzeugt die Lampe selbst.
- **Zu wenig Farben** (O10): Liefert ein Bild weniger brauchbare Farben als Lampen, werden zuerst Nuancen der vorhandenen Farben genommen, erst dann wird eine Farbe wiederholt. Fast farblose Bereiche (Grau, Weiß, Silber) ergeben das **Weiß der Tagesphase** (Kelvin), kein Grau.
- **Dunkle Szene ≠ Ausfall:** Eine dunkle Filmszene ergibt dunkle Farben in normaler Helligkeit der Tagesphase. Ein leeres, schwarzes, veraltetes oder fehlerhaftes Bild ist ein Ausfall.
- **Ausfall (R35, schwarzes Bild ersetzt durch [#16](https://github.com/levtos/luma/issues/16) vom 23.12.: Ausfall erst nach 30 s Schwarz, einstellbar):** Erstes vollständig schwarzes Bild = Verdacht: keine schwarze Zielfarbe, die letzten brauchbaren Farben bleiben in derselben Sitzung bis zum nächsten Versuch (ohne brauchbare Vorfarben direkt Rückfall). Zweites schwarzes Bild in Folge = bestätigter Ausfall: sofort Rückfallkette aus §4.3 (Cover → Anlass-/Jahreszeit-Ordner → Standardbild), kein weiterer Haltezyklus. Ein brauchbares Bild setzt den Zähler zurück, ein Sitzungswechsel verwirft alles. Andere Ausfälle (kein Bild, veraltet, fehlerhaft): letzte Farben höchstens bis zum nächsten Versuch, dann Rückfallkette. Nie schwarz.
- **Überblendung:** Lampen mit eigener Überblendung bekommen die Zielfarbe mit Überblendzeit (höchstens bis zum nächsten Takt). Lampen ohne Überblendung wechseln direkt; die Einrichtung zeigt, welche das sind.
- Helligkeit kommt nie aus dem Bild, sondern aus der Tagesphase (§4.3). Bestehende Gates, Prioritäten und manuelle Ausnahmen bleiben unverändert.

---

## 10. Übernahme aus dem Bestand (G7)

| Quelle | Übernehmen | Bekannte Fehler, beim Übernehmen beheben |
|---|---|---|
| `benni_light_policy` v0.3.12 | Prioritätskette, Helligkeitsprofile, Gaming-/Titel-Zuordnung, Startup-Prüfung, Tests (nicht übernommen: Verlängerung des Bad-Timers bei Aktivität, R43) | **G06** Musik-Gate kennt `music` nicht · **G17** Flur/Bad/Ring ohne Startup-Pfad · `provisional_sleep` = Hard-Off · `look_found=false` ungeprüft |
| `benni_scene_presets` v0.1.5 | Farbmanagement, Kelvin-Logik, Import/Export, Tests (Smart Shuffle entfällt, ersetzt durch Bildordner) | **D65** Division durch null am Weißpunkt · dynamischer Loop bricht bei fehlendem Lampenzustand ab · `rgbww` fehlt im RGB-Test · Kelvin ohne Gerätegrenzen |

Altes bleibt bis zur verifizierten Ablösung als Rückfall bestehen.

**Übernahmematrix (R27):**
| Art | Inhalt | Umgang |
|---|---|---|
| bleibt fachlich gültig | Prioritätskette, Helligkeitsprofile, Gaming-/Titel-Zuordnung, Raumtaster, Flur/Bad, Kelvin-Werte, Geräteprofile, Korrekturen, Gruppenzuordnung | Regressionstests laufen gegen Luma; Daten per Import mit Zuordnungsnachweis |
| durch neuen Bildpfad ersetzt | Paletten, Smart Shuffle, Looks, Szenen | Szenario wird mit Bildordner/Immersiv neu getestet; alte Paletten nur als bewusst geprüfte Migration (z. B. Ordner mit einem Bild) |
| bewusst Legacy | `apply_look`/`stop_look`, Look-Schalter, Preview | kein Test, kein Nachbau |

---

## 11. Nicht im Umfang
- Steckdosen und Bias Light (Pluggy), RGB-Ring (Benachrichtigungen), Rollos (Blinzel/Umbra).
- Wahrheiten berechnen (das macht Prisma), eigene Gerätezuordnung, eigene Ist-Ermittlung.
- Shadow-Betrieb, HDMI-Grabber, Bildhelligkeit als Sollhelligkeit.
- Klon-Funktion für Nuancen: Backlog. (Räumlicher Shuffle für Paletten entfällt mit den Paletten.)

---

## 12. Offene Punkte

| # | Punkt | Art |
|---|---|---|
| O1 | ~~Raumtaster × Sleep-Beginn~~ **entschieden 13.12.: B** (Schlafbeginn schaltet aus; „an“ während Sleep = Nachtlicht mit Timer, §5.4) | erledigt |
| O12 | Idee Benni 13.12.: Bewegung im Flur (Weg zum Bad) könnte den Nachtlicht-Timer verlängern. Nicht beschlossen; erst prüfen, ob der Timer allein reicht. | Idee, später |
| O2 | ~~Titel/Phase/beides für Gaming-Zuordnung~~ ([LP#49](https://github.com/levtos/benni_light_policy/issues/49)) **erledigt 15.12.:** Die Quelle hat einen Standard, ein Titel überschreibt ihn (§5.3); die Tagesphase bestimmt ohnehin die Helligkeit. | erledigt |
| O3 | ~~Musik-Regel~~ **entschieden 13.12.: B** (HomePods als normale Quelle, §5.3) | erledigt |
| O4 | Waking × Startup-Frische: erster Plan nach HA-Start wartet auf Lux, obwohl Waking Lux ignoriert | technisch |
| O5 | ~~Prisma-Bedarfsliste prüfen~~ **erledigt 14.12.** (§3.1); offen bleibt der Abgleich mit den live eingerichteten Verträgen | teilweise |
| O6 | Liefert eine PS5-Sitzung das TV-Signal ([#46](https://github.com/levtos/benni_light_policy/issues/46)); positive PS5-Abnahme | BELEG |
| O7 | ~~Screen Harmony: offene Punkte aus [#57](https://github.com/levtos/benni_light_policy/issues/57) §13~~ **erledigt 15.12.:** Screen Harmony ist Kern (§9); technische Punkte festgelegt, Dauerbetrieb wird in der Abnahme gemessen | erledigt |
| O8 | Repo, Paketname und Version des Luma-Plugins | technisch, beim ersten Auftrag |
| O9 | ~~Screen Harmony einschalten~~ **entschieden 13.12.: A**, vierte Wahl „Immersiv“ je Quelle/Titel (§5.3, §9) | erledigt |
| O14 | ~~Bei Eltern~~ **entschieden 13.12.: C** (Anwesenheitssimulation auch bei Eltern, §5.6) | erledigt |
| O17 | ~~„Fernsehabend“ in der Simulation~~ **aufgegangen 15.12.** im Ordner-Konzept (§4.3) und im Nachspielen echter Abende (§5.6) | erledigt |
| O15 | ~~Besuch + Sleep~~ **entfällt 13.12.** (offener Loft, Wohn- und Schlafbereich in einem Raum; unrealistischer Randfall, keine Sonderregel) | erledigt |
| O16 | ~~Schlafzimmer~~ **geklärt 13.12.:** Die Wohnung ist ein offener Loft. Der Schlafbereich ist eine Lichtgruppe wie die anderen im Wohnbereich; die Regelkette gilt für alle freigegebenen Gruppen, welche Gruppe je Tagesphase leuchtet, ist Einstellung (§5.1). Eigener Raumtaster bleibt. | erledigt |
| O18 | ~~Ist die Winter-Rückfallschwelle außen (250/400 lx) zu streng?~~ **entschieden 25.12.: 300/500 lx** (Benni). Der Referenzfall S21 (255 lx) war schon zu dunkel. Betrifft nur den Rückfall ohne gültigen Raumwert | entschieden |
| O19 | **Komfortkurve aus Messreihe** (Benni 14.12.): Vergleichsmessungen „zu dunkel / zu hell / passt“ sammeln, getrennt nach Tagesphase, Innen-/Außenwert und Lichtzustand, um An-/Aus-Schwellen empirisch festzulegen. Erste Werte 14.12.: außen 255 lx / innen 20 lx bei Licht aus = zu dunkel; Licht ging bei 214 lx außen an, innen danach 28 lx (eigener Lampenbeitrag am Sensor nur ~8 lx, für die Einmessung §7.1 beachten). Kein Lernalgorithmus beschlossen | Messreihe läuft |
| O20 | **Standort des Wohnzimmer-Lux-Sensors** (Benni 14.12.): steht heute direkt neben dem Fernseher, gedacht für Blendung auf dem TV (Rollo), nicht für „wie hell ist der Raum“. Für E2 braucht es einen Platz, der den Raum vertritt (keine direkte Sonne, nicht unter einer Lampe, etwa auf Sitzhöhe). Optionen: umsetzen oder zweiter Sensor. Dank Prisma-Zuordnung (Symlink-Prinzip) ohne Codeänderung tauschbar. Messreihe O19 erst nach der Entscheidung. **Kandidat 14.12.:** Lichtsensor des Wandtablets (Android-Umgebungslichtsensor über die Companion-App). Erste Auswertung 12.–14.12. (Stundenmittel): grauer Tag Tablet ~3–6 lx / Wohnzimmersensor ~23–29 lx, Abend mit Lampen ~4–9 / ~13–20 lx. Das Tablet sieht anteilig mehr Lampenlicht und weniger Fenster, also eher den Raum; die Skala ist aber eine andere (eigene Schwellen nötig, nicht mitteln) und das Signal springt (0/1 alle paar Sekunden, Glättung in Prisma). Vorschlag: Tablet als Hauptsensor erproben, Wohnzimmersensor als Rückfall; welcher besser zu „zu dunkel“ passt, entscheidet die Messreihe O19. **Richtung Benni 14.12.:** Tablet (hängt gegenüber dem Fenster) als Hauptsensor, Wohnzimmersensor ggf. umgesetzt als Rückfall. Rollostand ist **kein** eigener Eingang für Luma: Ein heruntergefahrenes Rollo macht den Raum dunkler, das misst der Sensor direkt (Wirkungskopplung Rollo → Licht bleibt bewusst zurückgestellt, KA P0.2f) | Richtung steht, Messreihe bestätigt |
| O21 | ~~Etagentür~~ **entschieden 14.12.** (Regel in §3 E7; Umsetzung in Prisma) | erledigt |
| O13 | ~~Modell der Messbereiche~~ **festgelegt 15.12.:** Rechtecke, Startlage nach Lampenlage, Lampen ohne Zuordnung nehmen den Bilddurchschnitt. **Ergänzt 22.12. (Benni):** fünf Felder im Uhrzeigersinn, Schlafbereich übernimmt die beiden rechten (§9) | erledigt |
| O10 | ~~Zu wenig passende Farben~~ **festgelegt 15.12.:** erst Nuancen, dann Wiederholung; fast farblose Bereiche ergeben das Weiß der Tagesphase (§9) | erledigt |
| O11 | Qualitätsmatrix je Eingang und Regel (§3) | BELEG |
| O22 | ~~Party: Ordner oder Cover~~ **entschieden 15.12.:** Party ist ein von Hand gesetzter Anlass mit eigenem Party-Ordner. Musik-Cover werden nie als Lichtquelle genutzt, Rückfall ist das (austauschbare) Standardbild (§4.3). | erledigt |
| O23 | ~~Katalog-Rundung~~ **festgelegt 15.12.:** Bildfarben direkt senden (an Lampe und Profil angepasst), Katalog für Farbtest, Korrektur und Farbsperren (§9) | erledigt |
| O24 | ~~Helligkeit stufenlos ergänzen~~ **entschieden 15.12.: spätere Ausbaustufe.** Erster Bau mit Schalter-Logik (40/90 lx, §5.2). Später gibt die Tagesphase eine Ziel-Helligkeit vor, und die Lampen füllen nur auf, was das Tageslicht nicht schafft. Gerechnet wird dabei **immer mit dem Tageslichtanteil**, das eigene Lampenlicht fließt nicht ein (Benni 15.12.; sonst regeln sich die Lampen über ihr eigenes Licht selbst herunter). Umstieg erst, wenn die Messreihe (O19/O20) einen tauglichen Sensor bestätigt. | Ausbaustufe |
| O25 | **Idee Claude 15.12.: Kelvin als Kurve** mit 3–4 Stützwerten statt zwölf Stufen, gleitend über den Tag. Für Benni nicht kritisch. | Idee, später |
| O26 | ~~Vorrang zweier Anlässe~~ **entschieden 15.12.:** einstellbare und erweiterbare Rangliste in den Luma-Einstellungen; ab Werk einzelne Tage > besondere Zeiträume > Jahreszeiten (§4.3) | erledigt |
| O27 | ~~Name des dynamischen Modus~~ **entschieden 15.12.: „Immersiv“** (früher „Dynamisch“), weil sich seit dem Ordner-Konzept auch die Diashow bewegt | erledigt |
| O28 | Kelvin- und Helligkeits-Standardwerte unter der Gruppierung 3–4–4–1 prüfen (Frühmorgen erbt Morgen, frühe Nacht erbt Abend, §4.4) | Abnahme, Standardwert |
| O29 | ~~Arbeitslicht = Haushaltslicht~~ **entschieden 15.12.:** ein Modus „Arbeitslicht“, Raumtaster lang oder Knopf, Deckenlampe hell plus Tagesphase, keine Höchstdauer (§5.1) | erledigt |
| O30 | Werkseinstellung des Menü-Eintrags je Quelle (§5.3): bis dahin erbt er den Quellen-Standard. Benni entscheidet nach dem Live-Test von Immersiv | ABNAHME |

---

## 13. Abnahme (Rahmen)
1. Prisma-Bedarfsliste vollständig vorhanden und geprüft (G2).
2. Einrichtungsmodus: ohne Abschluss keine Logik und keine **automatischen** Aktionen; ausdrücklich ausgelöste Testaktionen nur über den sicheren Sendeweg mit Hoheit, nach Deaktivieren der alten Schreiber. Alle echten Luma-Aktionen, auch Tests, laufen unter **derselben** Plugin-Erzeugerkennung; „Luma-Test“ ist nur eine interne Kennzeichnung im Kaleido-Journal (R24, R37).
3. Replay-Tests je Regel aus §5 mit synthetischen Eingängen; Bestandstests nach der Übernahmematrix (§10) laufen gegen Luma. Replay berücksichtigt Eingänge, Konfigurationsstand, Ausgangszustand, Fristen und Rückmeldungen (K4); Bild-/Farbwerte, Reihenfolge, Fristen, manuelle Ausnahmen und Timer sind im Replay reproduzierbar.
4. Gegenbeispiele: Simulation verändert keine echte Frist; Abbruch während eines Farbablaufs führt zu neuer echter Auswertung; Neustart mit gespeicherter manueller Ausnahme spielt keinen alten Befehl ab.
5. Simulation: jede Regel einmal live auslösbar (Nacht, Raum dunkel, Kino, Gaming, Sleep, Waking, Taster).
6. **Einführung (Benni 27.12., ersetzt die Regel vom 15.12. „erst nach allen Phasen“):** Was funktioniert, erscheint sofort als Beta und wird im Alltag getestet, auch wenn spätere Pakete fehlen (luma#34). Vor jeder Beta ist ein Durchlauf mit echtem Kaleido-Host und nachgestelltem Prisma grün. Live-Test: Die Integrationen Light Policy **und** Scene Presets werden **deaktiviert, bleiben aber installiert** (vorher Bestandsaufnahme weiterer Aufrufer, z. B. Automationen mit Look-Diensten, und Sicherung der Kaleido-Datenbank/Luma-Konfiguration); dann wird Luma installiert. Schlägt der Test fehl, wird zuerst Luma vollständig gestoppt und entfernt (Senden aus, Hoheit zurück), dann werden beide alten Integrationen wieder aktiviert. Die alte Light Policy liest die Tagesphase aus `benni_core_state`, nicht aus Prisma; der Rückweg bleibt also auch nach der M9.2-Umstellung in Prisma intakt, solange `benni_core_state` installiert bleibt (R26). Danach höchstens eine Reparaturschleife und ein neuer Test. Das alles läuft als **Beta** ([Umstieg und Rückweg](umstieg.md)); erst danach folgt ein Release, dem höchstens zwei bis drei Korrekturpakete folgen. Danach muss die Logik stehen.
7. Bekannte Bestandsfehler (§10) behoben.
8. Kaleido- und Prisma-MCP-Diagnose vor dem ersten Live-Test verfügbar (KA K22).

---

## 14. Alltagsdrehbuch (Prüfung gegen dieses Lastenheft)

Jede Situation ist zugleich ein Abnahmefall (Simulation oder Replay). **✓** = durch das Lastenheft eindeutig geregelt · **?** = Lücke, siehe offene Punkte.

| # | Situation | Erwartet laut Lastenheft | Stand |
|---|---|---|---|
| S1 | Ankommen um 23 Uhr, draußen dunkel | Heimkommen-Flanke → sofort neu auswerten → Licht der Nacht-/Abendphase geht sanft an (§5.6) | ✓ |
| S2 | Ankommen tagsüber, hell | Raum nicht dunkel → bleibt aus | ✓ |
| S3 | Ankommen an einem trüben Nachmittag | Raum dunkel (<40 lx) → an | ✓ |
| S4 | Rüber zu den Eltern, draußen dunkel | Anwesenheitssimulation läuft; bei Rückkehr ins WLAN sofort normales Licht | ✓ |
| S5 | Weggehen (away) | aus mit Ausschaltzeit; im Dunkeln und Zeitfenster Anwesenheitssimulation | ✓ |
| S6 | Ankommen während die Simulation läuft | Simulation endet sofort, normale Auswertung (R12) | ✓ |
| S7 | Wecken | Wecklicht-Verlauf (CCT), RGB über den Sonnenaufgang-Ordner; bei „wach“ Wecklicht aus, normale Regeln | ✓ |
| S8 | Nachts zur Toilette | Bettschalter „an“ → Nachtweg-Lampen gedimmt; Flurbewegung → Flur-Nachtlicht, Nachtweg-Lampen nach 20 s aus; Rückweg: Flurbewegung → Nachtweg-Lampen 60 s an, dann Nachtweg beendet | ✓ |
| S8b | Film pausiert für den Gang in die Küche | Pause-Licht 20 % nach 5 s; weiter → wieder dunkel | ✓ |
| S8c | Mittags, Verbindungstür angelehnt, Flur dunkel | Flurbewegung + Flur < 100 lx → Flurlicht an, egal wie hell draußen | ✓ |
| S9 | Abends Film auf Apple TV | Quellen-Standard Theater-Mode → Wohnzimmer dunkel; Bias Light via Pluggy | ✓ |
| S10 | Film zu Ende / TV aus | Theater-Mode endet → normale Kette, sanftes Einschalten | ✓ |
| S11 | Gewitter am Nachmittag | Raum dunkel → sofort an; aus erst nach ≥15 min an und 5 min am Stück hell (kein Flackern) | ✓ |
| S12 | Ins Bett gehen | Bettschalter → Sleep → Hard-Off im ganzen Loft (sanft mit Ausschaltzeit); eine vorher gesetzte Raumtaster-Überstimmung endet | ✓ |
| S13 | Lampe per App ausgemacht, später wird es dunkel | bleibt aus bis Gegentaste, Sleep oder „wirklich weg“ (bewusst akzeptiert 08.12.) | ✓ |
| S14 | Tagesphasenwechsel abends | Helligkeit/Weißton wechseln mit der globalen Wechselzeit | ✓ |
| S15 | HA- oder Kaleido-Neustart am Abend | neu auswerten, nur nötige Befehle, manuelle Ausnahmen bleiben | ✓ |
| S16 | Prisma kurz weg | nichts Neues senden, Lampen bleiben, nach vollständigem Snapshot neu auswerten | ✓ |
| S17 | Abends im Schlafbereich | Schlafbereich ist eine Lichtgruppe im offenen Loft; leuchtet, wenn sie für die Tagesphase freigegeben ist; Raumtaster wirkt wie überall | ✓ |
| S18 | Kochen in der Küche | Taster „an“ → Weißton und Helligkeit der Tagesphase | ✓ |
| S19 | Zocken auf der PS5 | Quellen-Standard bzw. Titel: Standard, Theater-Mode, Ordner X oder Immersiv | ✓ |
| S20 | Unbekanntes neues Spiel | erbt den Quellen-Standard; Immersiv mit Standard-Bildrand | ✓ |
| S21 | **Live-Referenz 14.12.2026** (trüber Winternachmittag): Raum 20 lx gültig, außen 255 lx („bright“), zuhause, wach, keine Ausnahme | Raum dunkel (<40 lx) → Licht der Tagesphase an. Die Außenhelligkeit allein darf bei gültigem Raumwert nie sperren. Die alte Light Policy hat hier fälschlich gesperrt (Rückfall-Außenschwelle). Regressionstest; dazu Gegenfall: Raumwert fehlt/ungültig → Außen-Rückfall greift | ✓ |
| S22 | Abends Netflix auf „Immersiv“, das Live-Bild kommt zweimal in Folge schwarz an (Vermutung: Kopierschutz) | Erstes Schwarz: letzte Farben halten; zweites Schwarz: Rückfall auf das Cover des laufenden Titels, sonst Jahreszeit-Ordner; sichtbar in der Warum-Ansicht | ✓ (Ob das Live-Bild bei Netflix schwarz ist, ist ungeprüft) |
| S23 | Herbstabend, nur Musik läuft, kein Fernseher | Herbst-Ordner als Diashow (z. B. 15 s je Bild, weich überblendet), Helligkeit aus der Tagesphase | ✓ |
| S24 | Herbst-Ordner ist beschädigt oder gelöscht | Läuft ein Film oder Spiel: dessen Cover; bei Musik oder ohne Medium: Standardbild. Die Wohnung bleibt nicht dunkel | ✓ |

---

## 15. Präzisierungen aus der Review-Runde 1 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

Verhaltensentscheidungen Benni: R2, R5, R13, R16. Alles andere sind technische Festlegungen der KIs; Benni kann widersprechen.

- **R1 Sleep:** Sleep ist eine **dauerhafte Sperre** des automatischen Einschaltens, solange Sleep gilt; der Hard-Off passiert nur beim Eintritt. Erlaubt bleiben: manuell eingeschaltete Lampen (Ausnahme), Nachtweg, Flur-Nachtstufe, Waking. Neustart während Sleep: kein erneuter Hard-Off. Fand der Schlafbeginn während eines Ausfalls statt, schaltet Luma nach dem Wiederanlauf nur Lampen aus, deren letzter Zustand nachweislich von Luma stammt; unbekannte Herkunft schützt die Lampe.
- **R2 Eltern (Benni):** Das Arbeitslicht und die Raumtaster-Überstimmung („an“ kurz) enden beim Gehen zu den Eltern. Anruf-Aufhellung nur, wenn Benni zuhause ist. Waking nur, wenn Benni zuhause ist (Lux-Override von Waking unverändert).
- **R3 Kommen und Gehen:** Prisma liefert „gerade angekommen“ als zeitlich begrenzte Beobachtung (vorhanden: `presence.benni.arrived_recently`); Luma behandelt sie als zuhause, bis der Ort bestätigt ist oder eine neuere gegenteilige Beobachtung kommt. Beim Gehen: 30 s Nachleuchten mit Ausblenden in Luma, danach aus bzw. Simulation. Rückkehr innerhalb der Frist bricht sie ab. Die 2-min-Türregel bleibt in Prisma ([#278](https://github.com/levtos/prisma/issues/278)).
- **R4 Überlappende Gruppen:** Luma ermittelt **je Lampe genau einen Gewinner** und sendet je Lampe genau einen Wunsch. Spezifischere Gruppe vor allgemeiner; bei Gleichrang gilt eine einstellbare Gruppenreihenfolge, und die Einrichtung warnt. Nudge wird einmal je Lampe aus der Gewinnergruppe angewendet. „Nicht freigegeben“ heißt nicht „aus“, wenn eine andere berechtigte Gruppe die Lampe braucht. Manuelle Ausnahmen hängen an der Lampe.
- **R5 Taster (Benni):** Nur der Knopf beendet das Arbeitslicht. Raumtaster „aus“ schaltet nur die eigenen Gruppen aus (manuelles Aus dort).
- **R6 Nachtweg als Ablauf:** Warten auf Hinweg → Nachlauf → Warten auf Rückweg → Nachlauf → Ende, mit absoluten Fristen. Nur eine **neue** Bewegungsflanke (eigene Ereigniskennung) zählt; dieselbe Meldung zweimal löst nichts aus. Sind Hin- und Rückweg nicht trennbar, gelten die Timer als begrenzter Rückfall. Flur-Auto-Off zählt ab Ende der letzten gültigen Bewegung. Neustart: kein Nachholen.
- **R7 Wecklicht:** Der Sonnenaufgangs-Ordner läuft **einmal** bis zum letzten Bild und hält es, bis Waking endet (keine Schleife). Dauer und Helligkeitsrampe sind getrennt einstellbar und beziehen sich auf den Beginn von Waking. Neustart: Weiter an der erreichten Stelle. Bei Awake direkt in den normalen Sollzustand, ohne Aus/Ein dazwischen.
- **R8:** siehe §5.2 (15 min = Luma-Frist, 5 min hell = Prisma).
- **R9 Messquellen:** Schwellen, Glättung und Einmessdaten **je Messquelle** in Prisma; Lampenbeitrag aus den tatsächlich leuchtenden Lampen (nicht doppelt gezählt). Außen-Rückfall ohne Lampenabzug, Flur getrennt. Fehlende Einmessung ist ein Qualitätsbefund, kein Nullbeitrag.
- **R10 Einmessen:** siehe §3 Rückgabe (Luma berechnet, Benni übernimmt in Prisma).
- **R11 Ereignisse:** Tasterereignisse brauchen eine Ereigniskennung und Reihenfolge (Prisma [#281](https://github.com/levtos/prisma/issues/281)). Ein nach Neustart im Snapshot sichtbares Ereignis löst nichts erneut aus; verpasste Einmalaktionen werden nicht nachgeholt.
- **R12 Teilweise unbekannte Fakten:** Die **Qualitätsmatrix je Regel** (O11) ist Pflichtergebnis der ersten Bauphase, vor den Fachregeln. Sleep, Abwesenheit und Hard-Off hängen nicht an der Tagesphase. Fehlt beim allerersten Start eine gültige Tagesphase, nutzt Luma einen neutralen Lichtwunsch (4000 K, 50 %) und erfindet keine Ersatzphase. Herkunft unbekannt schützt die Lampe.
- **R13 Bias Light (Benni):** Pluggy schaltet es, solange der Fernseher läuft (Prisma-Wahrheit `device.tv.power`). Keine Verbindung zwischen Luma und Pluggy nötig.
- **R14 Medienidentität:** siehe E8. „Merken“ nur mit bestätigtem Titelschlüssel und nur für die bewusst gewählte Einstellung, nie für einen gerade angezeigten Rückfall. Neue Sitzung oder Titelwechsel beenden den Umschalter; Pause derselben Sitzung erhält ihn. Ist das führende Gerät unbekannt, kein Rückgriff auf nachrangige Quellen; eine laufende Medienentscheidung bleibt befristet bestehen, ebenso bei unbekanntem Wiedergabezustand derselben Quelle (§5.3).
- **R15 Pause und Musik:** Pause-Licht = normale Wohnbereichsgruppen mit 20 % der Tagesphasen-Helligkeit, nur solange Theater-Mode wirkt und „pausiert“ bestätigt ist. Für Quellen ohne Bild (Musik) gibt es die Wahlen Standard, Theater-Mode und Ordner X; *Immersiv* und der Umschalter werden dort nicht angeboten.
- **R16 Simulation (Benni):** Läuft bis zum Ende des nachgespielten Abends; Bennis Schlaf an einem anderen Ort beendet sie nicht (Prio 2 Sleep gilt nur zuhause). Rahmen von Prisma: abwesend und abends dunkel, nie morgens. Bei späterem Weggehen oder Neustart steigt sie an der aktuellen Stelle ein (relativ zum Dunkelwerden), ohne Nachholen und ohne Schleife.
- **R17 Aufzeichnung:** Luma zeichnet auf (nicht Prisma): logische Lampenreferenz, An/Aus, Zeit relativ zum Dunkelwerden, Theater-Abschnitte markiert. Nur echte Anwesenheitsabende mit gültigem Ist; Test, Einmessen, Simulation und Ausfälle nie. Aufbewahrung Startwert 60 Abende. Bis zum ersten brauchbaren Abend: Tagesphasenlicht im Wohnbereich ab Dunkelwerden bis Beginn „frühe Nacht“, Ende zufällig ±15 min.
- **R18 Rückfallkette endlich:** Jede Quelle wird je Auswertung höchstens einmal geprüft. Ist auch das editierbare Standardbild ungültig, gilt ein fest eingebautes Notfallbild. Ordner-Import sortiert numerisch, prüft die Bilder und behält die letzte gültige Version bis zur erfolgreichen Übernahme.
- **R19 Gerätefähigkeiten:** E5 (Prisma [#277](https://github.com/levtos/prisma/issues/277)) liefert je Lampe Farbmodi, Kelvin-Bereich und ob sie selbst überblenden kann. Farbsperre: Eine Bildfarbe gilt als „bei“ einer gesperrten Katalogfarbe, wenn ihr Farbabstand (CIELAB ΔE2000) unter einem einstellbaren Wert liegt (Startwert 10); dann wird die nächste erlaubte Farbe genommen, gibt es keine, das Weiß der Tagesphase. Reine RGB-Lampen nähern Weiß an.
- **R20 Bild gültig?** Ausfall nur bei: kein Bild, veraltet, fehlerhaft, oder **zweimal in Folge** vollständig schwarz (>98 % der Pixel nahezu schwarz). Einmal schwarz (z. B. Abblende) und dunkle Szenen sind gültig. Neutrale Flächen ergeben das Weiß der Tagesphase. Nuancen nur, wenn nach den Messbereichen tatsächlich zu wenige unterscheidbare Farben übrig sind. Tests mit synthetischen Bildern.
- **R21 Gates für Screen Harmony (L5):** Fachlich entschieden; technisch offen und Voraussetzung: Traber-Fähigkeit und geschützter Abruf (Prisma [#274](https://github.com/levtos/prisma/issues/274)), Bildbedarf und Farbeingang im Kaleido-SDK ([#11](https://github.com/levtos/kaleido/issues/11)), Bildaufbereitung außerhalb des Fachkerns, PC-Pfad mit denselben Messbereichen und nur Farbwerten. [#57](https://github.com/levtos/benni_light_policy/issues/57) §13 ist verbindliche Abnahmegrundlage.
- **R22 Takt und Frische:** Je Quelle höchstens ein laufender Abruf; Sitzungs- und Profilkennung, absolute Frist; Halten nur in derselben Sitzung bis zum nächsten regulären Versuch; bei Quellenwechsel, Widerruf oder Neustart sofort verwerfen; kein Nachholen, keine Wiederholschleife. „Bild holen“ schaltet keine Lampe; Replay löst nie eine Aufnahme aus. Stufentest-Werte sind Ziele, Gates nur für Stabilität.
- **R23 Übergänge:** Lampen ohne eigene Überblendung wechseln bei allen Bildquellen direkt (in der Einrichtung gekennzeichnet). Überblendzeit höchstens bis zum nächsten Takt. Ein neuer, höherrangiger Sollzustand beendet einen laufenden Übergang; keine nachlaufenden Zwischenbefehle.
- **R24:** siehe §13 Nr. 2. Echte Testaktionen laufen unter der normalen Luma-Erzeugerkennung, sind intern als „Luma-Test“ gekennzeichnet und werden nie als Abend aufgezeichnet.
- **R25:** siehe E8, E12, E13, E15. Eigentümer: Mess- und Wahrheitsparameter sowie Anlassdefinitionen in Prisma; Angebot und Bedeutung der Lichtwahlen, Lichtfristen und Gestaltung in Luma. Die Wahl je Titel steht seit 26.12. in Prisma (E12).
- **R26:** siehe §13 Nr. 6.
- **R27:** siehe Übernahmematrix §10.

### 15.1 Runde 2 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

- **R28 Schnelles Gehen ≠ wirklich weg:** Die Türregel (Prisma [#278](https://github.com/levtos/prisma/issues/278)) liefert „Wohnung verlassen“. Darauf reagieren nur Nachleuchten, Ende des Arbeitslichts und Ende der Raumtaster-Überstimmung. **Manuelle Lampenausnahmen** werden erst bei bestätigtem „wirklich weg“ (Ortsklassifikation) zurückgesetzt, nie auf die schnelle Meldung hin. Wird aus „gegangen“ später „bei Eltern“, bleiben sie erhalten.
- **R29 Ereignisse ohne Verlust:** Tasterereignisse und Flur-Bewegungsflanken kommen über einen **geordneten Ereignisweg** (Prisma: begrenzte Ereignisfolge mit Cursor, [#281](https://github.com/levtos/prisma/issues/281); Kaleido: Ereigniseingang ohne „neuester gewinnt“, [#11](https://github.com/levtos/kaleido/issues/11)). Im laufenden Betrieb werden alle noch gültigen Ereignisse ausgewertet; nach Neustart/Resync werden alte nicht nachgespielt. Gate vor der Bauphase Bedienung.
- **R30 Taster-Aus im Fachzustand:** Ein bestätigter Raumtaster-Befehl erzeugt die Überstimmung bzw. die Aus-Ausnahme **direkt im Luma-Fachzustand**, bevor der Sollzustand berechnet wird. Prismas Herkunft bleibt wahrheitsgemäß „automatisch“. Ein aktives Arbeitslicht schaltet den so ausgeschalteten Bereich nicht wieder ein.
- **R31 Bedienweg:** Arbeitslicht-Knopf und Partytag sind **HA-Helfer**, die Prisma als Eingang liest und zur Wahrheit macht ([#283](https://github.com/levtos/prisma/issues/283), [#280](https://github.com/levtos/prisma/issues/280)). Luma liest nur den bestätigten Zustand; kein Schreibweg Plugin → Prisma, keine zweite Wahrheit. Umschalter und „Merken“ sind Luma-intern und werden in der Luma-Oberfläche (Kaleido, auch am iPhone/Tablet) bedient.
- **R32 Simulationsrahmen:** Prisma ([#282](https://github.com/levtos/prisma/issues/282)) liefert: abwesend oder bei Eltern, Betriebstag und **Zeitpunkt des Dunkelwerdens** dieses Abends; der Rahmen schneidet das aufgezeichnete Ende nicht ab, spätestens endet er mit Beginn „Frühmorgen“ (nie morgens). Luma speichert Abendwahl und Zeitbezug für den laufenden Abend; Neustart oder späterer Einstieg wählen keinen neuen Abend.
- **R33 Cover:** eigener Teilvertrag in Prisma [#273](https://github.com/levtos/prisma/issues/273) (siehe E16). Platzhalter oder Logo zählen nicht als Cover; dann greift die Rückfallkette. Ein verspätetes Cover gilt nur für dieselbe Sitzung. Keine Bildbytes, Adressen oder Klartexttitel im Fachkern oder Journal. Gate vor der Bauphase Bildordner.
- **R34 Bildordner-Speicher:** Kaleido braucht einen **Asset-Pfad für Plugins**: lokaler Import (atomar, validiert, Revisionen), Aufbereitung außerhalb des Fachkerns, Sicherung und Wiederherstellung. Der Fachkern bekommt nur versionierte Farbfolgen; die Konfiguration verweist auf Ordner-Revisionen. Neuberechnung bei geändertem Messbereich oder Geräteprofil. Gate vor der Bauphase Bildordner (Kaleido [#14](https://github.com/levtos/kaleido/issues/14)).
- **R35:** siehe §9 Ausfall und S22.
- **R36 Laufende Überblendung:** Je Lampe und Ziel merkt sich Luma die laufende Ausführung (Zielgeneration, erwartetes Ende der Überblendung, Toleranz). Ein gleicher Wunsch während der Überblendung sendet nichts; ein neuer Wunsch darf ablösen. Erst nach dem Ende und mit frischem Ist wird über einen begrenzten Wiederholversuch entschieden. Nie gegen eine manuelle Ausnahme.
- **R37:** siehe §13 Nr. 2 (eine Erzeugerkennung, „Luma-Test“ nur intern).
- **R38 Gates je Bauphase (vorläufig, für den Umsetzungsplan):**

| Bauphase | Voraussetzung | Eigentümer |
|---|---|---|
| Gerüst | Plugin-Readiness [kaleido#11–#14](https://github.com/levtos/kaleido/issues/11) | Kaleido |
| Kernlicht | Tagesphase M9.2 [#266](https://github.com/levtos/prisma/issues/266); Raum dunkel [#275](https://github.com/levtos/prisma/issues/275); Lichtgruppen [#276](https://github.com/levtos/prisma/issues/276); Ist, Herkunft, Fähigkeiten **und K8-Bindung** (Steuerziel, Ist und Herkunft auf derselben Ressource, atomar beim Wechsel) [#277](https://github.com/levtos/prisma/issues/277) | Prisma, Kaleido (K8) |
| Bedienung | Ereignisweg [#281](https://github.com/levtos/prisma/issues/281) + Kaleido-Ereigniseingang (R29); Flur/Tür [#278](https://github.com/levtos/prisma/issues/278); Arbeitslicht/Homeoffice [#283](https://github.com/levtos/prisma/issues/283) mit HA-Helfern (R31) | Prisma, Kaleido |
| Medien | pausiert [#279](https://github.com/levtos/prisma/issues/279); führendes Gerät, Sitzung, Titelschlüssel [#285](https://github.com/levtos/prisma/issues/285) | Prisma |
| Bildordner und Anlässe | Anlässe [#280](https://github.com/levtos/prisma/issues/280); Cover-Teilvertrag [#273](https://github.com/levtos/prisma/issues/273); Asset-Pfad (R34) | Prisma, Kaleido |
| Screen Harmony | Bild vom TV [#274](https://github.com/levtos/prisma/issues/274) (inkl. Traber); Bildbedarf und Farbeingang im SDK [#11](https://github.com/levtos/kaleido/issues/11) | Prisma, Kaleido |
| Wecken, Simulation | Simulationsrahmen [#282](https://github.com/levtos/prisma/issues/282) | Prisma |

E12 gilt seit 26.12. wieder (Lichtwahl am Titel in Prisma), E13 ist kein Gate für Luma 1.0. Sammelstand in [Prisma#284](https://github.com/levtos/prisma/issues/284).

### 15.2 Runde 3 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

- **R39 Knöpfe sind Ereignisse:** Arbeitslicht- und Partytag-Knopf sind **Tasten ohne eigenen Zustand** (HA `input_button`), keine rastenden Schalter. Ein Druck ist eine Anforderung zum Umschalten; Prisma besitzt den Modus und alle Endbedingungen (Sleep, Eltern, wirklich weg, Betriebstagwechsel). Die Anzeige am Knopf zeigt Prismas Zustand. Ein beendeter Modus wird so nie durch einen alten Helferwert wieder eingeschaltet. Raumtaster lang und Knopf landen beim selben Prisma-Modus.
- **R40 Schnelles Gehen wirkt bis zur Rückkehr:** Nach bestätigtem „Wohnung verlassen“ und 30 s Nachleuchten bleibt das reguläre Anwesenheitslicht gesperrt, bis Prisma eine **neuere** Rückkehr bestätigt (Ankunft oder Bewegung nach Türöffnung). Es zählt die zeitliche Reihenfolge der Beobachtungen; eine ältere Ankunftsmeldung überstimmt keinen neueren Weggang. Der Ortswert bleibt maßgeblich für manuelle Ausnahmen (R28) und den Simulationsrahmen.
- **R41 Ausnahmen mit Beobachtungsbezug:** Zu jeder gespeicherten manuellen Ausnahme merkt Luma die zugehörige Beobachtung (Zeit/Kennung aus E5) und die letzte Rücksetzgrenze (Gegentaste, Sleep-Beginn, wirklich weg). Nur eine manuelle Beobachtung, die **nach** der Rücksetzgrenze liegt, erzeugt wieder eine Ausnahme; ein noch stehender alter Herkunftswert „manuell“ nicht. Rücksetzungen während eines Ausfalls nutzen den von Prisma bestätigten Übergangszeitpunkt; ohne Beleg wird nichts erfunden und die Herkunftssperre bleibt; dieselben Grenzen beenden den Schutz bei dauerhaft unklarer Herkunft (§5.4) (Prisma [#277](https://github.com/levtos/prisma/issues/277)).
- **R42 Mindestbrenndauer im Gate:** Prio 3 „Raum nicht dunkel → aus“ gilt erst nach Ablauf der 15 min. Die Frist beginnt mit dem **bestätigten** automatischen Einschalten (nicht mit dem Versand); Helligkeits- und Farbwechsel starten sie nicht neu. Ihr Ablauf ist ein Kaleido-Timer, also auch ohne neuen Sensorwert. Sie blockiert nur das luxbedingte Aus, nie Sleep, bewusstes Aus, Weggang oder Theater-Mode. Wird es vor Ablauf wieder dunkel, bleibt das Licht an.
- **R43 Bad:** siehe §5.7. E5/K8 und der Aktionskatalog tragen auch reine An/Aus-Lampen ohne Kelvin oder Helligkeit.
- **R44 Gates Schlaf und Anwesenheit:** Ergänzung zur Tabelle in §15.1:

| Bauphase | zusätzliche Prüfung vorhandener Verträge (G2, kein neues Issue nötig) |
|---|---|
| Kernlicht | E7 Anwesenheit inkl. „Wohnung verlassen“ ([#278](https://github.com/levtos/prisma/issues/278)) und Reihenfolge der Beobachtungen; E15 Private Time, Date, Anruf |
| Bedienung | E6 Sleep-Beginn mit Zeitpunkt (Nachtweg, Hard-Off) |
| Wecken, Simulation | E6: bestätigtes Mapping der vier Schlafzustände, stabiler Beginn von Waking, Bedeutung des Bettschalters mit **Schlummer** abgestimmt; erst danach Weck-Logik. [#282](https://github.com/levtos/prisma/issues/282) allein genügt nicht. |

Der Soll-Ist-Abgleich über E5 wird nirgends als kausaler Wirkungsbeleg bezeichnet (E13 bleibt Plattformthema).

