# Lastenheft Luma – gemeinsames Licht-Plugin für Kaleido

> **Sollfassung zur Prüfung vom 29.12.2026** · Quellen und Vorrang siehe §0.
> **Was das ist:** Die Zusammenführung aller bisher getroffenen Licht-Entscheidungen in **einem** Dokument. Seit der Bereinigung enthält es auch die Entscheidungen D1–D9 vom 28./29.12.2026. Wo sich Quellen widersprechen, gilt die jüngste Entscheidung von Benni. Das ist jeweils vermerkt.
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
| B28 | Benni, Bereinigungsauftrag vom 28.12.2026 im zugehörigen PR zu [Luma #44](https://github.com/levtos/luma/issues/44) · nur Soll, vier Abnahmenachweise, offene Zuständigkeiten und technische Fragen | 28.12.2026 |
| L44 | [Luma #44](https://github.com/levtos/luma/issues/44), insbesondere Nr. 4 und 13 sowie Abschnitt 9. [Nachtrag 28–34](https://github.com/levtos/luma/issues/44#issuecomment-8165812146) als Prüfhilfe, keine neuen Beschlüsse | 28.12.2026 |
| V28 | Benni, [Kaleido #52](https://github.com/levtos/kaleido/issues/52#issuecomment-8165559664) und [Prisma #378, Punkt 25](https://github.com/levtos/prisma/issues/378) · Verknüpfungen und Modulansicht (KA G1, E+8) | 28.12.2026 |
| T26 | Benni, [Prisma #259](https://github.com/levtos/prisma/issues/259#issuecomment-8098153147), bekräftigt in L44 Nr. 13 | 26./28.12.2026 |
| B34 | [Luma #34](https://github.com/levtos/luma/issues/34), Einführung und technische Festlegungen des Architektur-Chats. E1–E3 sind keine eigenständigen Betreiberentscheidungen. E2 ist durch D1 ersetzt. | 27.12.2026 |
| R | [Light Policy #71](https://github.com/levtos/benni_light_policy/issues/71), Präzisierungen R1–R44 in §15 | 15.12.2026 |
| D1 | Benni, [PR #45 zu #44](https://github.com/Levtos/luma/pull/45), Gespräch über Vorlage, fünf Messfelder und Übergabe der Reiter an die UX-Prüfung | 28./29.12.2026 |
| D2 | Benni, [PR #45](https://github.com/Levtos/luma/pull/45), Switch Manager, Arbeitslicht, Bad, Anrufe und Zuständigkeit für das Bias Light | 29.12.2026 |
| D3 | Benni, [PR #45](https://github.com/Levtos/luma/pull/45), Fernsehabend und Farbkalibrierung, ergänzt F1.1 und F2.1–2.3 der Pinsel-Akte vom 06./07.12. | 29.12.2026 |
| D4 | Benni, [PR #45](https://github.com/Levtos/luma/pull/45), Medienaktivität, Vererbung, Theater-Mode, Pause und unbekannte Quelle | 29.12.2026 |
| D5 | Benni, [PR #45](https://github.com/Levtos/luma/pull/45), Anlässe, Raumhelligkeit und Kalibrierung | 29.12.2026 |
| D6 | Benni, [Lampentest](https://github.com/levtos/luma/pull/45#issuecomment-8168933532): Farbkorrektur ändert den Farbwert, nicht die Helligkeit. Ergänzt D3 | 29.12.2026 |
| D7 | Benni, direkte Durchsprache: sieben Abende für die Anwesenheitssimulation, Montag bis Sonntag, ohne Theater-Mode. Ersetzt den Zyklus aus D3 | 29.12.2026 |
| D8 | Benni, Gespräch am 28.12. und Klarstellung am 29.12. zu [PR #45](https://github.com/levtos/luma/pull/45) und [#44 Nr. 25](https://github.com/levtos/luma/issues/44). Reiter an „UX-Lastenheft schreiben (Prisma)“, Blickrichtung je Bildschirm, Ordner mit Bildern je Wochentag. Ergänzt D1 und D7. | 28./29.12.2026 |
| D9 | Benni, Gespräch zu [PR #45](https://github.com/levtos/luma/pull/45) nach [Bildfarben #3](https://github.com/levtos/image-colors/issues/3). Bildorientiertes Raumlicht mit vorhandenen Mitteln, keine zusätzliche Hersteller-Bridge. | 29.12.2026 |
| D10 | Benni, Gespräch am 30.12.: Bildfolgen aus Aufnahmen und Videos über das PC-Programm von Bildfarben, „Farben wandern“ je Ordner, Ende des Ersatzabends als Uhrzeit. Ergänzt D1 und D7, ersetzt das Ende des Ersatzabends aus R17. | 30.12.2026 |
| D11 | Benni, Gespräch am 30.12.: Nach dem Ende einer Wiedergabe bleibt das Licht stehen, bis der neue Zustand feststeht. Eingeschaltet wird immer mit rund 5 s Überblendung. Ergänzt D4, R14 und §6. | 30.12.2026 |

D1–D9 dokumentieren die Gespräche vom 28./29.12.2026 zu [#44](https://github.com/levtos/luma/issues/44) in [PR #45](https://github.com/levtos/luma/pull/45). Die Zuordnung der Entscheidungen zu den Sollstellen steht in PR #45. Technische Festlegungen aus dem Review sind als solche gekennzeichnet und keine persönlichen Entscheidungen von Benni. Beispiele und offene Fragen sind keine Werkseinstellungen.

Umsetzungsstände und Abweichungen werden in L44 geführt (B28). Historische Befunde sind keine Vorgaben.

**Vorrang bei Widerspruch:** jüngere Benni-Entscheidung vor älterer; Kaleido-Akte vor den Arbeitsbasen, wo sie denselben Punkt regelt (z. B. K2 ersetzt „zwei Plugins“).

Leseschlüssel: **SOLL** beschlossen · **OFFEN** erfordert eine noch ausstehende fachliche Entscheidung · **BELEG** technisch zu prüfen, keine Betreiberfrage · **BEDINGT** nur nach bestandenem Gate.

---

## 1. Zweck und Abgrenzung

**Luma macht das Licht in der Wohnung:** Es entscheidet, *wann* welche Lampen *wie* leuchten (früher Funkel), und es gestaltet, *wie* Farben und Weißtöne aussehen (früher Pinsel). Ein Plugin, eine Oberfläche, ein Besitzer aller Licht-Entitäten (KA K2).

| Luma besitzt | Luma besitzt nicht |
|---|---|
| Lichtregeln (Prioritätskette, Tagesphase, Kino, Gaming, Wecken, Sleep, manuelle Lichtwünsche nach D2) | Wahrheiten über die Welt → **Prisma** (Tagesphase, Anwesenheit, Schlaf, Raum dunkel, Lichtgruppen, Medien, manuell/automatisch) |
| Gestaltung (Farbkatalog, Geräteprofile, Lichtquellen und Vorlage, Kelvin-Definitionen) | Senden an HA → **gemeinsamer Sendeweg im Kaleido-Kern** (Anmeldung bei Prisma, Journal, Rückmeldung) |
| Abläufe und Schaltung des Bias Lights nach TV-Status (D2, R13) | Tasterbelegung → Switch Manager. Sonstige Steckdosen gehören nicht zu Luma (§11). |
| Einrichtung, Farbtest, Simulation des eigenen Plugins | RGB-Ring → **Benachrichtigungen** (eigener Eintrag, nicht Luma) |
| Begründung jeder Entscheidung (Warum-Ansicht) | Wahrheiten anderer Plugins: Luma liest nur Prisma, nie Ausgaben anderer Plugins (KA K1) |

Für das Bias Light gilt die eigene TV-Regel R13. Die nachfolgenden Raumlichtregeln betreffen die Raumbeleuchtung (D2).

**Grundsätze, die für alles gelten** (KA):
- **G1** Luma arbeitet nur mit logischen Referenzen. Welche HA-Entität dahintersteckt, steht in Prisma. Prisma zeigt den Bedarf je Plugin. Dort wählt Benni die Verträge einschließlich der Farbquellen. Kaleido darf den Status anzeigen. Eine zweite Auswahl in Kaleido entfällt (V28).
- **G2** Erst alle benötigten Prisma-Verträge bereitstellen und prüfen, dann das Regelwerk bauen (siehe §3).
- **G3** Jeder Zahlenwert in diesem Dokument ist ein **änderbarer Standardwert** in der Oberfläche, nie fest im Code.
- **G4** Fehler werden dort protokolliert, wo sie auftreten; sichtbar an Ressource oder Plugin.
- **G7** Bestehende Regeln, Algorithmen und Tests aus Light Policy und Scene Presets werden übernommen, wo sie passen.
- **K7** Nach Neustart oder Ausfall neu berechnen. Keine alten Befehle wiederholen oder nachholen. Für gespeicherte Ausnahmen, Fristen und laufende Abläufe gelten §6, R1, R7, R11, R22, R32 und R41.
- **V1** Kein Shadow-Modus. Umstieg: alte Light Policy aus, Luma an, bei Problemen zurück.
- Die Wohnung bleibt im schlimmsten Fall **nicht dunkel** (F56/P36): Fällt jede Bildquelle aus, leuchtet das eingebaute Notfallbild, falls auch das austauschbare Standardbild ausfällt (§4.3, R18).

---

## 2. Begriffe

| Begriff | Bedeutung |
|---|---|
| **Farbkatalog** | Gemeinsame Referenz für alle RGB-Profile (D3, AK F2.1) (Katalogfarben + Unterfarben). Grundlage für Farbtest, Profilkorrektur und Farbsperren. Bildfarben werden **nicht** auf ihn gerundet, sondern direkt gesendet (O23, §9). |
| **Geräteprofil** | Lampen **desselben Herstellers** (z. B. Hue, Govee, INNR), nicht nach Bauart (Benni 28.12.). Frei anlegbar. Hält nur Abweichungen vom Katalog. |
| **Lichtquelle** | Woher das farbige Licht seine Farben nimmt (Benni 15.12.): **live** (Fernseher, PC, eventuell Wand-Dashboard), **Vorlage** oder **Cover** des laufenden Mediums. Das Bild liefert nur Farben, die Helligkeit kommt aus den Luma-Regeln. |
| **Vorlage** | Nummerierte Einzelbilder (1, 2, 3 …), die als Diashow in Schleife laufen (z. B. alle 15 s ein Bild, weich überblendet), ein Ordner je Anlass, mehrere Varianten je Jahreszeit möglich (L44 Nr. 4, §4.3). Ein Ordner mit **einem** Bild ist ein fester Look. **Ersetzt die Farbpaletten vollständig** (Benni 15.12.). |
| **Kelvin-Definition** | Weißton je Tagesphase (statisch) oder Verlauf (z. B. Wecklicht). Unabhängig von den Lichtquellen. |
| **Lichtgruppe** | Benannte Lampenmenge. **Prisma-Wahrheit** (Mitglieder, an/aus, erreichbar). |
| **Anlass** | Jahreszeit oder Kalenderereignis (früher „Theme“). |
| **Lichtwunsch** | Luma-Ergebnis je Auswertung: je freigegebener Lichtgruppe Lichtquelle (RGB) oder Kelvin-Definition (CCT) + Helligkeit; „aus“ für nicht mehr freigegebene Gruppen. Vollständiger Sollzustand, zur Laufzeit gebildet. |
| **Theater-Mode** | Automatisches Ambientelicht der beteiligten Gruppen aus. Bewusst eingeschaltetes Arbeitslicht bleibt geschützt. Das Bias Light folgt dem TV (D2, D4, §5.3). |
| **Arbeitslicht** | Bewusst geschaltetes helles Deckenlicht, unabhängig von der automatischen Lichtfreigabe (§5.4, D2). |
| **Einrichtungsmodus** | Ersteinrichtung; bis zum Abschluss ist keine Logik aktiv. |
| **Testmodus / Farbtest** | Farben auf echten Lampen prüfen; Automatik lässt getestete Lampen in Ruhe. |
| **Simulation** | Eingänge und Uhrzeit überschreiben, echte Lampen reagieren (KA K10). |
| **Anwesenheitssimulation** | Licht bei Abwesenheit im Dunkeln (fachliche Regel, nicht zu verwechseln mit Simulation oben). |

Entfallen (LEGACY): Farbpaletten samt Smart Shuffle und Paletten-Import (ersetzt durch Vorlage, Benni 15.12.), Szene, Look, Szene→Lampe-Kaskade, Preview, Look-Schalter und HA-Dienste von außen (`apply_look`, `stop_look`), Aqara-Presets, Wetterregel R10, TMC, Night-Hold, Eltern-Sperre für Theater-Mode, Cosmo.

---

## 3. Eingänge aus Prisma (Bedarfsliste nach G2)

Luma liest Wahrheiten ausschließlich über die Consumer-API von Prisma (KA K9). Die benötigten Verträge werden vor dem Regelwerk geprüft (G2). Für die Auswahl gilt V28, für flüchtige Farbraster siehe §9. Wie Prisma den Bedarf erfährt, steht in §12 (T4).

| # | Wahrheit | Wofür | Quelle und Anforderungen |
|---|---|---|---|
| E1 | Tagesphase nach **M9.2** (freigegeben 15.12.): Hauptphase und Detailphase, 3–4–4–1 (§5.0) | Helligkeit, Kelvin, Freigabe | M9.2, Benni 15.12., [Prisma #266](https://github.com/levtos/prisma/issues/266) |
| E2 | Raum dunkel ja/nein, berechnet aus dem **Tageslichtanteil** = gemessene Helligkeit minus erwarteter Beitrag der eingeschalteten Lampen (Benni 14.12.); Hauptsensor Tablet, Rückfall Wohnzimmersensor, dann Außenschwellen; geglättet | Lux-Gate | Je Raum mit eigenem Sensor (Wohnbereich, Flur), Benni 14.12., R9 |
| E3 | Außenhelligkeit | Rückfall für E2 | P4-64 D-1 |
| E4 | Lichtgruppen (Mitglieder, an/aus, erreichbar) | Freigabe, Ausstieg bei Ausfall | P36, 07.12., R4 |
| E5 | Ist-Zustand je Lampe + Herkunft (manuell/automatisch) je logischer Ressource | Soll-Ist, manuelle Ausnahme | [Prisma #277](https://github.com/levtos/prisma/issues/277), R19, R38, R41 |
| E6 | Schlafzustand (awake / pre-sleep / sleep / waking) **mit Übergangszeitpunkt** (stabiler Beginn von Waking) | Sleep, Wecken, Nachtweg | Vier Zustände und Bettschalter mit dem Schlafmodul abstimmen (R44) |
| E7 | Anwesenheit (home / parents / away, „wirklich weg“) und Ankunft (Heimkommen-Flanke) | Aus-Regeln, Simulation, Heimkommen | R3, R28, R40. **Regel Benni 14.12.:** schnelles „Wohnung verlassen“ über den Etagentür-Kontakt: Bewegung in der Wohnung erkannt → Etagentür auf **und zu** → Bewegungsmelder (hängt über der Etagentür) erkennt 2 min keine Bewegung → verlassen. Bewegung nach der Tür = gekommen/geblieben. Nur angelehnte Tür (z. B. Müll rausbringen) löst nichts aus, weil kein „zu“. Licht dann mit 30 s Nachleuchten aus. Ist eine Anwesenheits-Wahrheit in Prisma (**„Wohnung verlassen“ mit Zeitbezug**, getrennt vom Ort). Luma sperrt danach das reguläre Anwesenheitslicht bis zur bestätigten Rückkehr; der Ort („bei Eltern“ / „wirklich weg“) entscheidet über manuelle Ausnahmen und den Simulationsrahmen (§15.2 R40) |
| E8 | Medien: führendes Gerät, Wiedergabezustand (spielt/pausiert/gestoppt), **Sitzungskennung** und **stabiler Titelschlüssel je Quelle** (opak, für alle Quellen, nicht nur Spiele), Titelklasse und bestätigter TV-Betriebszustand für R13 (D2) | Kino, Gaming, Screen Harmony, Merken | R14, R15, [Prisma #285](https://github.com/levtos/prisma/issues/285) |
| E9 | Prisma liefert Jahreszeit und alle gleichzeitig gültigen Anlässe einschließlich Partytag und eigener Zeiträume. Definition und Kalenderberechnung liegen in Prisma. | Ordnerwahl und Rangfolge in Luma | D5, §4.3, [Prisma #280](https://github.com/levtos/prisma/issues/280) |
| E10 | Fachlicher Lichtwunsch mit Bereich, z. B. Raum an/aus, Arbeitslicht oder Nachtweg. Die technische Übergabe ist in §12 eingeordnet (R31). | Lichtwirkung ohne Tasterbelegung in Luma | D2, R11, R29–31 |
| E11 | Anwesenheitssimulation aktiv (Vertrag) | Prio 7 | P4-64, R16, R32 |
| E12 | **Lichtwahl am Titel (Benni 26.12., ersetzt den Stand vom 15.12.):** Die Wahl steht am Titel in der Katalogpflege in Prisma und wird dort einmal gespeichert. Luma liest sie und führt keine eigene Kopie. Welche Wahlen es gibt (Modi, Ordner), was sie bewirken, und alle Kelvin-Definitionen bleiben in Luma | §5.3, „Merken“ | T26, L44 Nr. 13 |
| E13 | Wirkungsbeleg einer automatischen Aktion (eigenes Gate, nicht gleich HA-Quittung) | Journal, Diagnose | **kein Gate für Luma 1.0**: Kaleido führt den kausalen Nachweis außerhalb seines Umfangs; Luma prüft Wirkung per Soll-Ist (E5). [Prisma#263](https://github.com/levtos/prisma/issues/263) bleibt Plattformthema |
| E14 | Bedarf an Bildschirmfarben (Screen Harmony, Pflicht für Luma) und stabiler Titel-/Spielschlüssel | §9 | §9, R21, V28 |
| E15 | Aktivität (Private Time, Date `media.date_time`, Homeoffice, Arbeitslicht, Freizeit/Leerlauf, Gaming) | Prio 2c und 4–5, Medien | D2, R38, R44. Besuch und „leise“ beeinflussen Luma nicht. |
| E16 | Cover des laufenden Mediums (Film, Serie, Spiel; keine Musik-Cover) | Rückfall-Lichtquelle (§4.3) | Teilvertrag in [Prisma#273](https://github.com/levtos/prisma/issues/273): Medienidentität, Asset-Revision, Artwork-Typ (Cover vs. Platzhalter/Logo), Quality, autorisierter Einzelabruf (§15 R33) |

**Qualität je Eingang (BELEG, CG Delta 3):** Vor dem Bau wird je verwendeter Eingabe und Regel festgehalten, was bei gültig, gehalten, unbekannt, nicht anwendbar und veraltet passiert. Luma rechnet Frische und Qualität nicht selbst nach, es nimmt Prismas Bewertung.

Für Flurlicht und Nachtweg braucht Luma geordnete Bewegungsflanken mit Ereigniskennung (R6, R29). Für das schnelle Verlassen wertet Prisma die Bewegung aus (E7).

**Gibt Luma zurück:** „Lichtbedarf“ mit Begründung als reine Anzeige (Kaleido, optional über Traber ins Dashboard), keine Eingabe für andere Plugins. Einmessergebnis des Lampenbeitrags als Parameter für E2 (§7): Luma berechnet und zeigt den Datensatz, Benni übernimmt ihn über Prismas eigene Verwaltung (kein Schreibweg vom Plugin nach Prisma, R10).

---

## 4. Gestaltung

### 4.1 Farbkatalog (SOLL, AK F1.1/F1.2, AKTE-B2/B3)
- Ein zentraler, vorbefüllter, erweiterbarer RGB-Katalog. Startordnung: **5 Masterfarben** (Rot, Gelb, Grün, Blau, Violett) + **5 Brückenfarben** (Orange, Gelbgrün, Petrol, Indigo, Magenta). Keine exakten Munsell-Werte.
- Genau **eine** Unterfarben-Ebene: je Ausgangsfarbe 3 automatische + bis zu 2 optionale Nuancen. Bei den zehn Startfarben ergibt das 40 Farbtöne als Standard, 60 als Maximum; das ist der Startumfang, keine Obergrenze des Katalogs. Alle gespeichert, keine Neugenerierung beim Aktivieren.
- **Variantenstärke** beim Erzeugen der Nuancen einstellbar, Standard „ausgewogen“, „dezent“ als weitere Stufe; keine großen Farbsprünge als Standard (AKTE-B2).
- Ändert sich eine Ausgangsfarbe, werden die automatisch abgeleiteten Nuancen im selben Geltungsbereich (global oder Profil) nachgezogen. **Von Hand korrigierte Nuancen bleiben erhalten**; neu erzeugen nur auf ausdrücklichen Wunsch mit Vorschau der betroffenen Werte. Diese Vorschau in der Farbpflege ist etwas anderes als die entfallene Paletten-Preview. Zur Rechenformel siehe §12 (T3).
- Keine automatische Ähnlichkeitsprüfung, kein Mindestabstand; Sichtprüfung bei Abnahme, Pastell besonders.
- Katalogfarben nicht regulär löschen, nur ersetzen; Nuancen deaktivieren statt löschen. Änderung wirkt überall, wo die Farbe verwendet wird (Farbtest, Profilkorrektur, Farbsperren).
- Farbwerte sind Referenzen, keine gemessene Lichtfarbe.

### 4.2 Geräteprofile und Korrektur (SOLL, AK F2.1/F2.2, AKTE-B3)
- Ein Profil je Hersteller (Benni 28.12.), frei anlegbar, benennbar, Lampen zuordenbar. Gepflegt werden nur Abweichungen. Alle RGB-Profile erben zunächst den vollständigen gemeinsamen Katalog. Eine neue Lampe erfordert keine Kopie des Katalogs (AK F2.1, D3).
- Korrektur-Kaskade: **Standard → Geräteprofil → Einzellampe**, die genaueste gewinnt.
- **Farbkorrektur (D6, ersetzt die absolute Helligkeit aus D3):** Je Profil und je Einzellampe lässt sich zu jeder Katalogfarbe ein eigener Farbwert (XY) einstellen und speichern. So sieht dieselbe Farbe bei verschiedenen Herstellern möglichst gleich aus. Die angeforderte Helligkeit bleibt dabei erhalten; eine Korrektur hellt weder eine gedimmte Tagesphase auf noch überspringt sie die Weckrampe. Eine zusätzliche Helligkeitskorrektur je Farbe ist nicht freigegeben. Eine Korrektur erteilt keine Einschaltfreigabe.
- **Farbsperre je Profil** optional: diese Farbe wird auf dem Profil nicht ausgespielt.
- Zwei HA-Systeme (eigener Haushalt, Eltern): Profile und Korrekturen je Installation getrennt.
- Die Korrektur gilt auch für Vorlage, Cover und Live-Bilder. Wie sie auf Zwischentöne wirkt, steht in §12 (T3).

### 4.3 Lichtquellen und Vorlage (SOLL, Benni 15.12., ersetzt die Farbpaletten)

Private Time und Date verwenden ab Werk die mitgelieferte Vorlage mit fünf
Rottönen, auch nach einem Update. Eigene Ordner, Immersiv und das Weiß der
Tagesphase sind wählbar. Ist die Vorlage nicht spielbar, folgt das Licht dem
Live-Bild der führenden Quelle, sonst dem PC-Bild. Fehlt auch dieses, hält
Luma das gedimmte Weiß. Die übrigen Vorrangregeln gelten nach §5.1.
- **Ein Begriff statt Paletten:** Farbiges Licht holt seine Farben immer aus einem **Bild**. Dahinter steckt dieselbe Rechenkette wie bei Screen Harmony (§9): Bild rein, jede Lampe liest ihr Messfeld, Farbe raus.
- **Arten von Lichtquellen:**
  - **live**: Fernsehbild, PC-Bildschirm, eventuell Wand-Dashboard (Screen Harmony, §9).
  - **Vorlage**: nummerierte Einzelbilder (1, 2, 3 …), Diashow in fester Reihenfolge und in Schleife. Wechselintervall und Überblendung am Ordner einstellbar (Startwert 15 s, auch vom letzten zum ersten Bild weich überblendet, sofern die Lampe das unterstützt, D1/D5 und R23). Ein Ordner mit **einem** Bild ist ein fester Look und ersetzt die frühere feste Palette.
    - **Farben wandern (D10):** Schalter je Ordner, ab Werk aus. Ein Bild bleibt stehen, während seine Farben je Wechselintervall um ein Messfeld im Uhrzeigersinn weiterrücken. Nach einer vollen Runde folgt das nächste Bild. Bei fünf Feldern ergeben 5 Bilder 25 Schritte und 1 Bild 5 Schritte. Lampen am selben Feld bleiben gleich, Lampen ohne Feld behalten die Farbe des gesamten Bildes. Gilt nicht für Live-Bild, Cover, Sonnenaufgang und aufgezeichnete Abende.
  - **Cover** des laufenden Mediums (E16): ein Einzelbild, z. B. das Spielcover von der PlayStation.
- Das Bild liefert die Farbe. Die Tagesphase liefert die Grundhelligkeit. Die XY-Korrektur lässt diese Helligkeit unverändert (§4.2, D6).
- **Feste Lampenpositionen:** Jede Lampe liest das ihr zugeordnete Messfeld (§9, D1) (im TV-Beispiel Lampe 2 = Feld 2 rechts oben). So wandert ein Farbverlauf ruhig durch den Raum. Die Farben je Lampe dürfen beim Einlesen des Ordners vorab berechnet werden.
- **Party (Benni 15.12., O22):** ein Anlass mit eigenem Party-Ordner. Benni setzt ihn **von Hand** („heute ist Partytag“) oder legt ihn auf **bestimmte Tage** (z. B. Geburtstag 21.10., Silvester). Von Hand gesetzt gilt er bis Ende des Betriebstags oder bis Benni ihn ausschaltet (Startwert).
- **Ordnerwahl:** ein Ordner je Anlass (z. B. Karneval, Halloween, Advent, Geburtstag), unabhängig von der Tagesphase (L44 Nr. 4). Mehrere Varianten je Jahreszeit sind erlaubt, z. B. ein anderer Herbstordner je Kalenderwoche. **Vorrang (Benni 15.12., O26):** Luma hat in den Einstellungen eine **Rangliste der Anlässe**, die Benni ändern und ergänzen kann. Ab Werk (D5): einzelne Tage (Party, Geburtstag, Silvester …) vor besonderen Zeiträumen (Karneval, Advent …) vor den vier Jahreszeiten. Die Jahreszeiten sind immer der Rückfall. Gelten zwei Anlässe gleichzeitig, gewinnt der höhere Rang. Anlässe aus dem Kalender liefert Prisma (E9).
- **Erweiterbarkeit (D5):** Auch neu in Prisma angelegte Anlässe und eigene Zeiträume lassen sich ohne Luma-Update einem Ordner und einem Rang zuordnen. Als Grundausstattung wurden Neujahr, Karneval, Valentinstag, St. Patrick’s Day, Ostern, Pfingsten, Pride, Halloween, Geburtstag, Advent 1–4, Nikolaus, Weihnachten, Silvester und der manuelle Partytag genannt. Luma berechnet keine Termine.
- **Zuordnung (D5):** Anlässe sind keine Unterpunkte einer bestimmten Jahreszeit. Auch für einen weiteren Anlass wie Allerheiligen kann Benni eine eigene Vorlage wählen.
- **Ordner anlegen:** Import und Verwaltung in Luma (D1, R34). Bilder kommen als Stapel oder ZIP über einen Durchsuchen-Knopf hinein (Benni 22.12.). Benni wählt die Dateien aus und übernimmt sie in Luma. Ein dauerhaft eingebundenes Benutzerverzeichnis ist dafür nicht erforderlich (D1). Die Zahl der Ordner ist fachlich nicht begrenzt. Mögliche Quelle ist ein Video, aus dem jede Sekunde oder alle 10 s ein Bild entnommen wird. Das PC-Programm von Bildfarben erzeugt solche Bildfolgen aus einer Videodatei oder aus einer bewusst gestarteten Aufnahme als ZIP (D10). Den Import und die Verwaltung behält Luma. Abgespielt wird immer die Bildfolge, nie das Video. Die Schleifenlänge ist Anzahl Bilder × Intervall (z. B. 120 Bilder × 15 s = 30 min).
- **Rückfallkette:** Fällt die gewählte Lichtquelle aus (live leer, veraltet, fehlerhaft oder nach §9 anhaltend schwarz; Ordner fehlt oder ist fehlerhaft; Kriterien §15 R20), gilt der Reihe nach: **Cover des laufenden Mediums** (Benni 15.12.) → **Anlass- bzw. Jahreszeit-Ordner** → **Standardbild** → **fest eingebautes Notfallbild** (R18, B28). Jede Quelle wird je Auswertung höchstens einmal geprüft. Läuft kein Medium, entfällt die Cover-Stufe. **Musik-Cover werden nicht verwendet**, weil sie mit jedem Lied wechseln und die Stimmung zerreißen (Benni 15.12.). Die Cover-Stufe gilt nur für Film, Serie und Spiel. Das Standardbild liefert Luma mit; Benni kann es durch ein eigenes Bild ersetzen (z. B. aus dem `www`-Ordner). Jeder Rückfall ist in der Warum-Ansicht sichtbar.
- Mitgeliefert werden je Jahreszeit ein Ordner und das Standardbild, editierbar, nicht löschbar. Eigene Ordner sind löschbar (mit Bestätigung und Verwenderliste).
- Keine Bildhistorie, keine privaten Bilder im Repo oder Journal. Live-Bilder werden nie gespeichert (§9).

### 4.4 Kelvin (SOLL, P36 Frage 8, AKTE-B5)
- Vier mitgelieferte Stufen **2700 / 4000 / 5000 / 6500 K**, weitere frei anlegbar.
- **Eine** Kelvin-Definition (Weißton je Tagesphase), ab Werk je Hauptphase: Morgen 6500, Tag 5000, Abend 4000, Nacht 2700 K. Detailphasen erben und sind einzeln änderbar. Keine Varianten je Jahreszeit. Folge der Gruppierung 3–4–4–1: Frühmorgen erbt 6500 K (Beginn frühestens 04:12), frühe Nacht erbt 4000 K. Bei der Abnahme prüfen (O28).
- Eine Kelvin-Definition kann drei Arten haben (AKTE-B5): **statisch**, **gerichteter Verlauf** (z. B. Wecklicht: Start warm und dunkel, sanft hoch) und **Pendeln** in einem Bereich (Start, Ziel, Intervall, Übergang einstellbar). Die Entscheidung vom 08.12. legt nur fest, welche Definition ab Werk mitkommt (statisch je Tagesphase); den Pendelmodus hat sie nicht abgeschafft (Klarstellung aus CG Delta 2).
- Kelvin und Helligkeit getrennt; Min/Max aus Gerätefähigkeit (R19).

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
- Im regulären Tagesphasenlicht bestimmt der höchstrangige Anlass die Vorlage, ersatzweise die Jahreszeit. Ein Phasenwechsel allein wechselt den Ordner nicht. Die Tagesphase liefert Helligkeit, Weißton und Gruppenfreigabe (§4.3, §5.0, L44 Nr. 4). Sonderregeln bleiben vorrangig.
- Erste passende Regel gewinnt im jeweiligen Wirkbereich (§5.3, R4, D4). Die Medienzeile verwendet das von Prisma gemeldete Gerät.

| Prio | Regel |
|---|---|
| 2 | Sleep → aus (Hard-Off, **einmal beim Schlafbeginn**; was danach von Hand eingeschaltet wird, ist eine manuelle Ausnahme) |
| 2a | Nachtweg bei entsprechendem Lichtwunsch während Sleep (§5.4, D2) |
| 2b | Waking (bis 255, **auch bei hellem Raum**: Das Licht soll wecken; Benni 15.12.) |
| 2c | Bewusstes Raumlicht und Arbeitslicht haben im betroffenen Bereich Vorrang vor Theater-Mode und „Raum nicht dunkel“ (D2, D4) |
| 3 | Abwesend (away, bzw. „Wohnung verlassen“ nach 30 s Nachleuchten) oder bei Eltern, ohne laufende Simulation, **oder** Raum nicht dunkel **und Mindestbrenndauer (15 min) abgelaufen** → aus (bei Eltern im Dunkeln läuft die Simulation, §5.6; §15.2 R42) |
| 4–5 | Private Time (auch bei „Date aktiv“, gleiches Licht, Benni 15.12.), Homeoffice (beide bleiben, Benni 15.12.; Haushalt ist im Arbeitslicht aufgegangen, Prio 2c) |
| 7 | Anwesenheitssimulation |
| 8–12 | Medienaktivität der führenden Quelle gemäß §5.3, ohne eigene Gerätepriorisierung in Luma (D4) |
| 13 | Tagesphase mit Anlass- bzw. Jahreszeit-Ordner (Endpunkt) |

- **Homeoffice (15.12., D2):** Prisma liefert den automatischen Zustand (Homeoffice-Signal, zuhause, Werktag). Deckenlicht kühlweiß, Startwert 5000 K. Die Erkennung eines Arbeitsgeräts ist keine Aufgabe von Luma.
- **Arbeitslicht (D2, D4):** Bewusstes Einschalten der hellen Deckenlampe unabhängig von der Raumhelligkeit und Medienwiedergabe. Tagesphasenlicht gemäß Freigabe und §5.3. Kein Zeitlimit. Ausschalten und weitere Endbedingungen siehe §5.4.
- **Date (Benni 15.12.):** „Date aktiv“ wird wie Private Time behandelt (Prio 4, gleiches Licht), kein eigener Modus.
- **Besuch (Benni 15.12.):** „Besuch da“ ändert an der Kette nichts; Besuch ist für Luma nur eine Info.
- **Umschalter Theater-Mode ↔ Screen Harmony:** Ein Knopf schaltet während der Wiedergabe zwischen Theater-Mode und *Immersiv*. Bei Immersiv kommen Farbe und Helligkeit vom Bild. Steht der Titel auf *Standard* oder *Ordner X*, führt der erste Druck in den Theater-Mode.
  - **Nur für jetzt (R14):** Die Wahl endet bei Wiedergabeende, Geräte-, Titel- oder Sitzungswechsel. Eine Pause derselben Sitzung erhält sie.
  - **„Merken“ (T26, R14):** Nur mit bestätigtem Titelschlüssel die bewusst gewählte Einstellung am Titel in Prisma speichern. Ein angezeigter Rückfall darf nie gespeichert werden. Der Geräte-Standard bleibt unverändert.
- **„leise“** (Prisma: Etagentür offen, Lied stummgeschaltet) betrifft nur die Lautstärke; Luma liest es nicht.
- **Helligkeit** kommt für Tagesphasen, Anlässe, Jahreszeiten und Vorlagen aus dem Tagesphasenprofil. Ab Werk erben die 12 Detailphasen von ihrer Hauptphase (§5.0). Bei *Immersiv* gibt das Bild die Helligkeit vor (§9).
- **Freigabe ≠ an:** freigegebene Gruppen leuchten nur, wenn die Gates passen. Nicht mehr freigegebene Gruppen gehen aus, sofern keine andere gültige Regel sie braucht („keine gestrandeten Lampen“).
- **Gruppen-Nudge:** relative Helligkeitskorrektur je Lichtgruppe (Richtwert −5 bis −10 %).
- Lampen ohne Gruppe steuert Luma nicht automatisch. Die Einrichtung weist darauf hin (technische Festlegung von Claude im [Review zu PR #45](https://github.com/levtos/luma/pull/45), 29.12.).
- **RGB und Weißlicht sind unabhängig:** Eine Lichtquelle schaltet nie von selbst eine weiße Deckenlampe (CCT) ein. Welche Gruppen leuchten, entscheidet allein die Freigabe (AKTE-B5/C).

### 5.2 Raum dunkel / Lux-Gate (SOLL, F56 08.12.)
- Automatisches Licht im Wohnbereich braucht **Dunkelheit im Raum** und **Dunkelheit draußen**. Draußen ist eine optionale Verbindung vom Typ `room.dark` mit dem Außensensor als Hauptsensor. Fehlt der Wert oder die Verbindung, gilt nur der Raum und die Einrichtung erklärt das.
- In der Hauptphase Tag muss es nach einem Wechsel **10 Minuten am Stück dunkel** bleiben. Die Wartezeit ist einstellbar. In Morgen, Abend, Nacht, beim Heimkommen und nach dem Neustart mit bereits dunklem Raum geht das Licht sofort an.
- Bei Helligkeit gelten 15 Minuten Mindestbrenndauer in Luma und die 5-Minuten-Helligkeitsregel des Sensors in Prisma (R8, R42). Endet die Wiedergabe einer Medien-Lichtwahl bestätigt, während es draußen hell ist, geht das automatische Licht sofort sanft aus. Luma hält am Aus fest, auch wenn Lampen später antworten oder Luma neu startet. Sobald es dunkel genug ist oder wieder eine Wiedergabe läuft, greifen die normalen Regeln. Handbedienung und Arbeitslicht haben weiter Vorrang.
- Unter Medien kannst du Immersiv bei Helligkeit testen. Die Übersicht zeigt den eingeschalteten Test. Fehlt vorübergehend der Wiedergabestand derselben Sitzung, hält Luma den Lichtzustand bis zum Ende der bestehenden Medienhaltefrist (R14). „Warum?“ zeigt, ob es draußen hell ist oder wie lange die Dunkelheit schon anhält.
- Rückfall bei Sensorausfall: Außenschwellen (Winter 300/500, Frühling/Herbst 350/500, Sommer 400/550 lx). Alle Luxwerte sind einstellbare Ausgangswerte. Raum- und Außenwerte getrennt prüfen und die Schwellen insbesondere im Winter am Arbeitsplatz einmessen (D5, O19/O20).
- Eingemessen wird der Lampenbeitrag **in Weiß bei der jeweiligen Helligkeit**. Farbiges Licht ergibt weniger Lux, es wird also eher zu viel abgezogen: Der Raum gilt dann eher als dunkel, und das Licht bleibt an. Das ist die sichere Richtung (Teufelsadvokat 10, 15.12.).
- Henne-Ei-Schutz (Benni 14.12.): Prisma rechnet mit dem **Tageslichtanteil**, also Messwert minus erwarteter Beitrag der gerade eingeschalteten Lampen (je Lampe/Gruppe und Helligkeit eingemessen, §7.1). Eingeschaltetes Licht schaltet sich so nicht selbst aus. Das ersetzt die frühere Krücke „Aus-Schwelle = An-Schwelle + Beitrag + Reserve“.
- **Rollo wird nicht herausgerechnet:** Der Rollostand erklärt die Dunkelheit im Raum. Draußen muss es ebenfalls dunkel sein, wenn der Außensensor verfügbar ist.

### 5.3 Medien, Kino, Gaming (SOLL, F56 F2 + 08.12.)
- **Quelle-Standard, Titel überschreibt:** Jede Bildquelle (PS5, Nintendo, PC, Apple TV/TV, künftige) hat einen einstellbaren Standard mit vier Wahlen (Benni 15.12.): *Standard* (die normale Kette läuft weiter, am Ende der Anlass- bzw. Jahreszeit-Ordner), *Theater-Mode* (beteiligtes Ambientelicht aus, R13 gilt unabhängig), *Ordner X* (eine bestimmte Vorlage, z. B. für ein Spiel mit farblosem Bild) oder *Immersiv* (Screen Harmony live, §9; O9 = A). Ein Titel kann eine eigene Wahl bekommen; ohne eigene Wahl gilt die nächste übergeordnete Vorgabe. Prisma liefert dafür das aktive Gerät, den Titel bzw. das Spiel und die am Titel gespeicherte Wahl (Benni 26.12., ersetzt „die Wahl je Titel ist Luma-Einstellung“). Die Vererbung folgt den vorhandenen Ebenen Gerät → App → Serie → Folge. Die spezifischste Angabe gewinnt. Entfällt eine Wahl, bleibt sie am Titel als „nicht mehr vorhanden“ sichtbar (T26). Dieselbe Wahl ist in Prisma, in Luma und später in der Mediathek von Kaleido änderbar; alle ändern denselben Eintrag, es gibt keine zweite Speicherung.
- Die Titelliste lebt in der **Katalogpflege in Prisma**, nicht in Luma.
- **Menü (D4, T26):** Das Menü ist ein eigener Katalogeintrag. Ohne eigene Wahl erbt es den Geräte-Standard. Eine eigene Wahl hat Vorrang. Beim Wechsel zwischen Spiel und Menü gilt unmittelbar die Wahl des neuen Eintrags. Bleibt die Lichtwirkung gleich, entsteht kein Aus-/Einschalten allein wegen des Wechsels (R14, R36).
- Den Geräte-Standard setzt Benni in der Prisma-Katalogpflege (D4). Bis zur Auswahl läuft die normale Kette. Die Einrichtung weist auf die fehlende Auswahl hin.
- **Führende Quelle (D4, [Prisma #285](https://github.com/levtos/prisma/issues/285)):** Luma folgt `media.lead_device`. Erwartete Rangfolge bei konkurrierenden aktiven Bildquellen für die Prüfung in Prisma: PS5 → Nintendo Switch → Apple TV → TV → PC. Luma sortiert Geräte nicht erneut. Ein eingeschalteter PC bei normaler Nutzung löst keinen Medienmodus aus. Für laufende Filme, Serien oder Spiele gilt die wirksame Lichtwahl.
- **Führendes Gerät kurz unbekannt (Review 24.12.2026, bestätigt D4):** War gerade eine Medienregel aktiv (z. B. Theater-Mode, Pause-Licht nur unter den Bedingungen unten) und wird das führende Gerät unbekannt, hält Luma die letzte Medienentscheidung (Start 5 Minuten, einstellbar), danach läuft die normale Kette. Dasselbe gilt, wenn das Gerät bekannt, sein Wiedergabezustand aber nicht lesbar ist, und nur für die Entscheidung derselben Quelle. Beide Unklarheiten teilen eine Frist; ein Wechsel zwischen ihnen beginnt sie nicht neu. Das gilt auch über einen Neustart. Ein bestätigtes „nichts läuft“ wird nach „Ende einer Wiedergabe“ behandelt (D11). Einen Rückgriff auf andere Quellen gibt es weiterhin nicht (R14).
- **Ende einer Wiedergabe (D11):** Endet eine Wiedergabe am Fernseher, deren Lichtwahl gerade wirkte (Theater-Mode, Ordner oder Immersiv), bleibt das Licht der beteiligten Gruppen stehen, wie es ist, bis der neue Zustand feststeht. Es gibt kein Zwischenlicht und kein Zwischendunkel. Das Halten endet mit dem ersten zutreffenden Punkt:
  1. Der Fernseher ist bestätigt aus: sofort die normale Kette, auch wenn das führende Gerät noch unbekannt ist.
  2. Eine andere Quelle spielt bestätigt oder zeigt ihr Menü: ihre Lichtwahl.
  3. Eine höhere Regel greift (Schlaf, Weggehen, Raumtaster, Arbeitslicht, Raum nicht dunkel): sofort.
  4. Der Fernseher bleibt an und nichts läuft: nach 30 s (einstellbar) die normale Kette. Ist die Lage unbekannt, gilt die Frist aus dem vorigen Punkt.

  Während des Haltens sendet Luma keine neuen Farben. Dass der Fernseher an ist oder Strom zieht, ist allein nie ein Grund für den Theater-Mode. Andere Geräte wie Verstärker oder Subwoofer zählen für das Licht nicht.
- Raum nicht dunkel (Prio 3) schlägt alles ab Prio 4, auch Gaming und Kino.
- **Theater-Mode läuft auch bei anwesenden Eltern** (Eltern-Sperre gestrichen). Wer Licht braucht, drückt „an“.
- **Theater-Mode (D4):** Er schaltet die automatisch gesteuerten Lampen der **beteiligten Lichtgruppen** aus. Alle anderen Gruppen bleiben unverändert. Die technische Voreinstellung aus dem Review zu PR #45 (Claude, 29.12.) umfasst nur den Wohnbereich. Weitere Gruppen (z. B. der Schlafbereich) lassen sich je Quelle und je Titel dazunehmen. Dieselbe Auswahl gilt für Screen Harmony (§9). Es gibt keine feste Lampenzahl (G3). Manuelle Ausnahmen gelten weiter. Die bewusst eingeschaltete Deckenlampe bleibt auch beim Start des Fernsehers und während der Wiedergabe an. Das Bias Light folgt allein dem TV-Status (D2, R13).
- Serie/Film-Unterscheidung braucht keine neue Logik: läuft über Vererbung gemäß T26.
- **Pause-Licht (D4, ersetzt die frühere Freigabe bei Pre-Sleep):** Nur bei bestätigtem `awake`, wirksamem Theater-Mode und bestätigter Pause der führenden Quelle. Nach 5 s leuchten die normalen Wohnbereichsgruppen mit 20 % der Tagesphasenhelligkeit und dem Weißton der Tagesphase (beide Zahlen einstellbar). Bei Fortsetzung sanft zurück in den Theater-Mode. In Pre-Sleep, Sleep und Waking kein Pause-Licht. Beim Eintritt in Pre-Sleep eine ausstehende Verzögerung verwerfen. Eine Pause ist kein Wachsignal und setzt den Einschlaftimer nicht zurück.
- **Musik (D4):** Bei Musik allein oder zusammen mit gewöhnlicher PC-Nutzung bleibt die normale Anlass- oder Jahreszeitbeleuchtung aktiv. Musik löst keine besondere Lichtwahl aus. Keine Musik-Cover, kein Immersiv-Umschalter (R15).

### 5.4 Manuelle Bedienung, Raumlicht und Arbeitslicht (D2, F56, P36)
- **Manuelle Ausnahme** (Lampe von Hand verändert, Prisma meldet „manuell“) endet **nur** durch einen gegenläufigen Bedienwunsch im Raum, Sleep oder Anwesenheit „wirklich weg“. Dunkelwerden und stärkere Regeln beenden sie **nicht**. Bei Eltern zählt nicht als weg.
- Die manuelle Ausnahme gehört zum gespeicherten Zustand von Luma und **übersteht einen Neustart**; sie endet nur durch die drei Ereignisse oben. Das ist kein Wiederaufleben des alten `manual_off`-Merkers (P4-64 hat diesen Mechanismus gestrichen), sondern derselbe Zustand im neuen Speicher (K4/K7). Beim Neustart wird kein alter Lampenbefehl abgespielt (Widerspruch aus CG Delta 3 aufgelöst; Grundlage: Benni 07.12. „manueller Zustand bleibt, endet durch Sleep oder echtes Weggehen“).
- **Herkunft noch unklar** (Prisma meldet „unknown“, solange die Zuordnung läuft): Auf dieser einen Lampe überstimmt Luma nichts automatisch. Korrigiert Prisma die Herkunft nachträglich, wird das berücksichtigt, ohne eine berechtigte manuelle Ausnahme versehentlich zu löschen. Eine fehlgeschlagene Herkunftsanmeldung wird als Fehler protokolliert; ein danach bestätigtes „manuell“ gilt als manuell (KA K6).
- **Herkunft bleibt unklar (Review 24.12.2026):** Kann Prisma niemanden zuordnen (z. B. bei einem direkt gekoppelten Wandschalter), ist die Lampe wie bei einer manuellen Ausnahme geschützt und wird an denselben Grenzen wieder frei: gegenläufiger Bedienwunsch, Schlafbeginn oder „wirklich weg“. Maßgeblich ist der Zeitpunkt der Beobachtung. Die Obergrenze im Bad (§5.7) gilt unabhängig davon.
- **Flurlampen sind ausgenommen (Benni 24.12.2026):** Für sie gelten weder die manuelle Ausnahme noch der Schutz bei unklarer Herkunft (§5.7).
- Bei laufendem Farbwechsel steigt **nur die betroffene Lampe** aus und kommt nach Ende der Ausnahme wieder rein. Ausgefallene Lampe: draußen, solange Prisma „nicht erreichbar“ meldet. Sind alle draußen, endet der Ablauf.
- **Bedienung (D2):** Nur Switch Manager wertet die physischen Tasten, Druckdauer und Kombinationen aus. Luma hat dafür weder Konfiguration noch Auswertungslogik. Es setzt den fachlichen Wunsch für die adressierten Gruppen um. Der Schlafbereich ist eine Lichtgruppe im offenen Loft. „Raum dunkel“ kommt für den Loft aus dem Wohnbereich.
  - **Raum an:** startet die reguläre Lichtlogik des Raums (Lichtwunsch der aktuellen Tagesphase), **unabhängig** von Raum dunkel, Gruppenfreigabe und Theater-Mode. Ende gemäß den unten genannten Bedingungen (R2, R28). Ist **kein Wach-Signal**.
  - **Schlafbeginn beendet die Überstimmung** (Benni 13.12., O1 = B): Wer abends „an“ gedrückt hat und mit dem Bettschalter schlafen geht, bekommt wie gewohnt Hard-Off.
  - **„an“ während Sleep = Nachtweg** (Benni 13.12., verfeinert 14.12.): kein Wach-Signal, Sleep bleibt bestehen. Gedacht für den Weg Bett → Küche → Flur → Bad und zurück. Ersetzt die Folge aus Frage 2 vom 08.12. („bei Sleep gilt das Helligkeitsprofil der Nacht-Phase“).
    - Die **Nachtweg-Lampen** gehen an: eine einstellbare Auswahl (z. B. eine Lampe im Schlafbereich, eine im Wohnbereich), als **Nachtlicht** (einstellbar; Standard warmweiß, sehr gedimmt). Die Flurlampe kommt wie gewohnt über den Bewegungsmelder (Nachtstufe).
    - **Hinweg:** Erkennt der Flur-Bewegungsmelder Bewegung, gehen die Nachtweg-Lampen kurz danach aus (Standard 20 s), Benni ist dann im Bad. Das Badlicht bleibt manuell.
    - **Rückweg:** Die nächste Bewegung im Flur (Rückkehr aus dem Bad) schaltet die Nachtweg-Lampen wieder an, für die Rückweg-Zeit (Standard 60 s, bei Bedarf 90 s), danach sanft aus. **Damit ist der Nachtweg beendet**; es brennt nichts nach, damit Benni schnell wieder einschläft (Benni 14.12., Loft, Weg ca. 3 m).
    - **Früheres Ende:** „aus“ beendet den Nachtweg sofort. Kommt nach „an“ gar keine Flurbewegung, gehen die Lampen nach dem Nachtlicht-Timer aus (Standard 3 min). Kommt nach dem Hinweg keine Rückweg-Bewegung, endet der Nachtweg still nach einer Höchstdauer (Standard 30 min), ohne dass dabei Licht brennt.
  - **Raum aus:** Licht im Raum aus, setzt die Überstimmung zurück (manuelles Aus).
  - **Arbeitslicht ein/aus (D2):** Der bewusste Ein-Befehl aktiviert das Arbeitslicht. Der zugehörige Aus-Befehl beendet es. Ein allgemeines Raum-Aus bleibt auf seinen Bereich begrenzt (R5, R30).
  - **Ende (R2, R5, R28, R30, R39, R40):** Schlafbeginn, die bestätigte Meldung „Wohnung verlassen“, der Wechsel zu den Eltern oder „wirklich weg“ beenden Arbeitslicht und Raumlicht-Überstimmung. Raum-„aus“ beendet nur die Überstimmung im eigenen Bereich und schützt ihn vor erneutem Einschalten durch Arbeitslicht. Das schnelle Verlassen setzt manuelle Lampenausnahmen nicht zurück (§5.4, R41).
- Räume mit nur Kelvin-Lampen ohne Automatik (z. B. Küche): Auf den Lichtwunsch liefert Luma Kelvin-Definition + Helligkeit der Tagesphase.

### 5.5 Schlaf und Wecken (SOLL, P4-64, F56 F3)
- **Sleep:** Hard-Off für steuerbares Licht **beim Schlafbeginn**, auch gegen manuelle Bedienung und gegen eine vorher gesetzte Raumlicht-Überstimmung. Es wird nicht die ganze Nacht durchgesetzt: Was Benni danach von Hand einschaltet, bleibt als manuelle Ausnahme an (Benni 15.12.). Ein Helligkeitswechsel allein schaltet während Sleep kein Raumlicht ein (D2, D5). Während Sleep holt „an“ das Nachtlicht mit Timer (§5.4). Ausnahme: ereignisgebundenes, gedimmtes Orientierungslicht mit Auto-Off (Flur); Flurlampen kennen keine Handbedienung (§5.7).
- **Bettschalter:** Was er bedeutet (Schlafbeginn, Nachtweg, Aufwachen), legt **Schlummer** fest; Luma liest nur die Folgen (Sleep, fachlicher Lichtwunsch gemäß D2). Wird mit dem Schlummer-Lastenheft geprüft (Teufelsadvokat 11, 15.12.).
- **Pre-Sleep (D4):** Normale Kette mit Ausnahme des Pause-Lichts (§5.3). Auch eine automatische Wiedergabepause darf weder Licht einschalten noch den Einschlaftimer verlängern.
- **Waking:** hebt die tagesphasenabhängige Helligkeitsgrenze auf; erlaubt bis 255, das ist eine **Freigabe, kein Zwang** (M9.2-Freigabe 15.12.). Alle dafür definierten Lampen gehen an (Bestand: Deckenlampe Wohnzimmer). CCT-Gruppen spielen das Wecklicht (Kelvin-Verlauf), RGB-Gruppen spielen einen **Sonnenaufgang-Ordner** (Benni 15.12.: Farben wandern von Dunkelrot über Orange zu Weiß; Helligkeit steigt weiter nach der Regel, Waking-Freigabe bis 255) mit sanftem Einschalten. Eine eigene Wecklicht-Farblogik entfällt. Waking ignoriert Raum dunkel, auch an einem hellen Sommermorgen (Prio 2b, Benni 15.12.).
- **Awake (R7):** Direkt in den normalen Sollzustand mit Lux-Regel wechseln, ohne zwischenzeitliches Aus- und Einschalten.
- Der alte Wake-Up-Subentry (feste 6500 K, max. 30 s) wird abgelöst.

### 5.6 Abwesenheit und Anwesenheitssimulation (SOLL, P4-64)
- Abwesend ohne Simulation → aus.
- **Heimkommen (Bestand R12, übernehmen):** Meldet Prisma die Ankunft, endet eine laufende Anwesenheitssimulation sofort, und Luma wertet sofort neu aus, noch bevor die Anwesenheit ganz auf „zuhause“ steht. Ist der Raum dunkel, geht das Licht der aktuellen Tagesphase sanft an. Nur bestätigtes „wirklich weg“ setzt beim Weggehen manuelle Ausnahmen zurück (R28, R40).
- Simulation bei **away oder bei Eltern** × dunkel × Zeitfenster (Benni 13.12., O14 = C: die Wohnung soll in der dunklen Jahreszeit bewohnt wirken, auch wenn Benni nebenan ist). Ankunft (home) stoppt sie ohne Wiederherstellen. Ändert P4-64 D-3 („parents regulär“) und den Bestand (Prio 3 schaltet bei Eltern aus).
- Zwei verschiedene Unklarheiten, getrennt behandelt (P4-64, Korrektur aus CG Delta 3):
  - **Anwesenheit unklar:** Es gilt der letzte gültige Anwesenheitskontext; alle anderen Regeln laufen normal weiter.
  - **Simulationsvertrag unklar:** Eine laufende Simulation läuft höchstens bis zum Ende ihres Zeitfensters weiter, eine neue startet nicht.
- **Nur abends (Benni 15.12.):** Die Simulation läuft ab Dunkelheit bis zur Schlafenszeit des nachgespielten Abends, nie morgens. Morgens schläft Benni oder ist weg, und dann ist es meist hell; ein Licht am Morgen ergibt kein glaubwürdiges Bild.
- **Sieben Abende, Montag bis Sonntag (D7, ersetzt den Zyklus aus D3):** Es gibt einen Hauptordner „Anwesenheitssimulation“ mit je einem Ordner für Montag bis Sonntag. Jeder enthält **ein** Lichtszenario eines echten Abends. Dem Wochentag sind die zugehörigen Farbbilder als geordnete Folge und die Ein- und Ausschaltzeitpunkte der einzelnen Lampen zugeordnet (D7, D8). An einem Montag läuft der Montag, an einem Dienstag der Dienstag. Nach Sonntag beginnt die nächste Woche wieder mit Montag. Bei zwei Wochen Abwesenheit läuft die Folge also zweimal, jeweils relativ zur Dunkelheit am betreffenden Tag (D8). Maßgeblich ist der Tag, an dem der Abend beginnt. Der Ablauf wird relativ zum Dunkelwerden nachgespielt und innerhalb eines Abends nicht wiederholt (R16, R32).
- **Nur Abende mit laufendem Farblicht (D7):** Verwendet werden nur Abende, an denen Bilder oder Farben liefen (Vorlage, Cover oder Screen Harmony). Abende mit Theater-Mode sind nicht geeignet und werden nicht übernommen. Eine eigene Regel für Theater-Abschnitte entfällt damit.
- **Füllen der sieben Ordner (technische Festlegung von Claude, [PR #45](https://github.com/levtos/luma/commit/786d95265c088be49dca9bf9b3d5f624ed37f887), 29.12.):** Ein leerer Wochentag übernimmt den nächsten geeigneten Abend dieses Wochentags von selbst. Ein gefüllter Wochentag bleibt, bis Benni ihn in der Oberfläche durch einen neuen Abend ersetzt oder leert. Fehlt ein Wochentag noch, läuft der nächstliegende gefüllte. Gibt es noch keinen, gilt der Ersatzabend aus R17.
- **Inhalt der Wochentagsordner (D7, D8, R17, §9):** Die Farbbilder bilden die tatsächlichen Lichtverläufe ab. Gespeichert werden die Lichtdaten mit ihrem zeitlichen Verlauf, keine Bildschirmfotos oder Videodateien. Die Wiedergabe folgt den aufgezeichneten Zeitpunkten statt dem gleichmäßigen Diashow-Takt aus §4.3. Die Grundhelligkeit kommt aus der Tagesphase.

### 5.7 Flur und Bad (SOLL, F56 F3)
- **Flur:** zwei Stufen **Wach** und **Nacht**, je eine Kelvin-Definition mit eigener Helligkeit (Anhalt: Nacht ~2700 K, Wach ~3500–4000 K), Auto-Off (Bestand 120 s). Nacht = Orientierungslicht während Sleep.
- **Flur richtet sich nach seiner eigenen Helligkeit** (Benni 14.12.): Bewegung im Flur schaltet das Licht ein, wenn der **Flur selbst** dunkel ist (eigener Lux-Wert des Bewegungsmelders, Standard-Schwelle 100 lx, einstellbar), unabhängig von Außen- und Wohnzimmerhelligkeit. Grund: Der Flur hat kein Fenster; ist die Verbindungstür angelehnt, ist er dunkel, auch wenn es draußen hell ist. Die Lux-Schwelle entscheidet nur beim Einschalten; ausgeschaltet wird über „keine Bewegung“, daher schaltet sich das Flurlicht nicht selbst aus. Allgemein: Jeder Raum mit eigenem Lux-Sensor bekommt sein eigenes „Raum dunkel“ in Prisma (§3 E2).
- **Flurlampen kennen keine Handbedienung** (Benni 24.12.2026, [#10](https://github.com/Levtos/luma/issues/10)): Sie reagieren nur auf den Bewegungsmelder; die manuelle Ausnahme und der Schutz bei unklarer Herkunft (§5.4) gelten für sie nicht. Brennt eine Flurlampe ohne Bewegung, geht sie nach der Auto-Off-Zeit aus, egal, wer sie eingeschaltet hat. Gezählt wird ab dem späteren Zeitpunkt: beobachtetes Einschalten oder Ende der letzten Bewegung. Wurde sie ausgeschaltet, schaltet die nächste neue Bewegungsflanke wieder normal ein; während derselben laufenden Bewegung schaltet Luma nicht dagegen. Die Frist übersteht einen Neustart. Alle anderen Räume bleiben unverändert.
- **Bad:** nur Schalter (Shelly, an/aus). Vergessensschutz **3600 s** als **Obergrenze** (F56 F3) ab bestätigtem Einschalten; Aktivität oder Neustart verlängern ihn nicht. Er ist eine Bad-eigene Aus-Regel mit Vorrang vor der manuellen Ein-Ausnahme im Bad (gilt nur dort). Bei „wirklich weg“ schon früher aus. Manuelles Einschalten. Bei Heimkehr bleibt ein wegen Abwesenheit ausgeschaltetes Badlicht aus (D2).
- **Einschaltzeit in Flur und Bad ([#79](https://github.com/levtos/luma/issues/79)):** Fehlt der Zeitpunkt aus Prisma, zählt die erste Meldung „an“. Solange die Lampe weiter „an“ meldet, bleibt dieser Start erhalten. Ein neuer Start braucht einen tatsächlich gemeldeten Einschaltzeitpunkt nach Ablauf der Frist oder ein beobachtetes „aus“ mit anschließendem „an“. Der Aus-Wunsch bleibt bei weiterhin abgelaufener Frist bestehen, bis die Lampe „aus“ meldet.
- Flur und Bad nehmen beim Start denselben Prüfpfad wie das Wohnzimmer (Bestandsfehler G17 beheben).

---

## 6. Abläufe und Zeiten

| Was | Wer spielt es ab | Standard |
|---|---|---|
| Sanftes Einschalten von ganz dunkel auf die gewünschte Helligkeit (unterscheidet „war aus“ von „war schon an“), bei jedem Einschalten (D11). Das Flurlicht auf Bewegung behält seine eigene kurze Zeit | Regelteil | 5 s, einstellbar |
| Ausschalten (alle Aus-Fälle inkl. Sleep-Hard-Off) | Regelteil | eine globale Ausschaltzeit, 0 = sofort |
| Wechsel des Lichtwunsches auf brennenden Lampen (Lichtquelle oder Helligkeit, z. B. Phasenwechsel) | Gestaltungsteil | eine globale Wechselzeit, Startidee 10–15 s, nie hart |
| Bildwechsel innerhalb eines Ordners | Gestaltungsteil | Intervall/Überblendung am Ordner (Startwert 15 s) |
| Wecklicht-Verlauf | Gestaltungsteil | an der Kelvin-Definition |

- Alle Zeiten werden in Luma eingestellt (globale Einstellungen bzw. Gruppenansicht).
- **Retry:** Kommt eine Aktion nicht an, versucht Luma es erneut (editierbar), nie gegen manuelle Bedienung. Ein unbekannter Ausgang ist kein bestätigter Fehler (KA K5).
- **Fehlende oder gestörte Lichtquelle:** Es greift die Rückfallkette aus §4.3 (Cover → Anlass-/Jahreszeit-Ordner → Standardbild → Notfallbild, R18). Sichtbar in der Diagnose.
- **Neustart (K7):** Kaleido startet mit leerer Sollliste. Luma wertet mit gespeichertem Zustand (inkl. manueller Ausnahmen und Fristen), aktuellen Prisma-Eingängen und aktueller Uhrzeit neu aus und sendet nur, was laut aktuellem Ist und Hoheit wirklich nötig ist. Verpasste Aktionen werden nicht nachgeholt. Das ersetzt die ältere Formulierung „beim Start einmal den Sollzustand setzen“ (KALEIDO-SEND, 07.12.), Widerspruch aus CG Delta 3 aufgelöst. Prisma weg: nichts Neues bis zum vollständigen Snapshot.
- **Störungen (K4/K5/K7):** Eine fehlerhafte, unvollständige oder verspätete Auswertung widerruft keinen gültigen Sollzustand. Ist das Plugin gestört, wird nichts Neues gesendet und Bestehendes bleibt stehen; nach der Rückkehr neu auswerten. Bei HA-Ausfall wird die Warteschlange verworfen. „Ausgang unbekannt“ führt nicht zu blindem Wiederholen; neu entschieden wird anhand von Rückmeldung und aktuellem Ist.
- Rampen könnten später ein gemeinsamer Kaleido-Baustein werden, erst wenn ein zweites Plugin sie braucht.

---

## 7. Einrichtung, Test, Simulation

### 7.1 Einrichtungsmodus (SOLL, P36 Frage 6, KA K19)
- Bis zum Abschluss ist **keine Regel-Logik aktiv** und Luma sendet **nichts von selbst**. Erlaubt sind nur Aktionen, die Benni in der Einrichtung ausdrücklich auslöst (geführter Farbtest, Einmessen), über den normalen Sendeweg mit Hoheitsprüfung. So ist K19 Kriterium 2 („nichts gesendet“) zu lesen; sonst wären Farbtest und Einmessen in der Einrichtung unmöglich (Widerspruch aus CG Delta 4 aufgelöst).
- Umfang: Geräteprofile anlegen, Lampen zuordnen, Farbkatalog je Profil geführt durchtesten, Jahreszeit-Ordner und Standardbild sind mitgeliefert. Eigene Ordner danach. Die Zuordnung zu den Messfeldern erfolgt in Luma (§9, D1).
- **Lampenbeitrag einmessen** (nachts, Lampen bzw. Gruppen nacheinander, auf mehreren Helligkeitsstufen); das Ergebnis nutzt Prisma, um den Tageslichtanteil zu berechnen (§5.2). Neu einmessen per Knopf, z. B. nach Umsetzen eines Sensors oder Lampentausch.
- Die Einrichtung zeigt die wirksamen Quellen-Standards aus Prisma und weist auf fehlende Angaben hin (D4, §5.3).
- Hinweis, wenn die alte Light Policy noch aktiv ist (vom Plugin-Manifest deklariert).

### 7.2 Testmodus / Farbtest (SOLL, P36 F2.3 + Frage 6)

Beim Farbabgleich zeigt Luma die gewählte Farbe ohne Überblendung, auch
beim Einschalten. Die Oberfläche zeigt, welche Lampen die gewählte Farbe
zurückmelden und bei welchen ein Farbwert fehlt. „Passt“ speichert die
Bestätigung unabhängig von der Farbkorrektur.
- Farben auf echten Lampen prüfen; die Automatik lässt getestete Lampen in Ruhe. Die Testfarbe am realen Leuchtmittel manuell justieren, Ziel, Vorher und Nachher vergleichen und die Korrektur dauerhaft speichern (D3, AK F2.3).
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
- Gemeinsame Luma-Oberfläche im Kaleido-Designsystem, Deutsch, ohne KI bedienbar. Oben erscheinen ausschließlich die eigenen Reiter von Luma, ohne zweite Reiterleiste oder doppelte Einstellungen (KA E+8, V28, B28). Die konkrete Benennung und Gruppierung ist Aufgabe der UX-Prüfung im Chat „UX-Lastenheft schreiben (Prisma)“ (D1, D8).
- **Orientierung für die UX-Prüfung (D8, keine festgelegte Reiterliste):** Benni schlägt vor, Lampen, Licht, Farben, Medien und Zeiten unter Einstellungen zu bündeln. Als Beispiel für Verwaltung nennt er die Blickrichtung. Das sind mögliche Inhalte, keine Vorgabe für einzelne Reiter. Vertragsverknüpfungen einschließlich Farbquellen werden ausschließlich in Prisma gepflegt (V28).
- Alles aus §4–§7 einstellbar (G3): Gruppierung, erweiterter Bereich, Rücksetzen auf Standard.
- Helligkeit in Prozent anzeigen (intern 0–255).
- **Warum-Ansicht:** je Lampe/Gruppe, welche Regel gewonnen hat und warum (mit Prisma-Vertrag und Wert).
- Die eigenen Gestaltungseinstellungen gehören Luma (KA K4/K12). Prisma verwaltet die Vertragszuordnungen einschließlich Farbquellen (V28) und die Lichtwahl am Titel (T26).

---

## 9. Screen Harmony – Kern (SOLL, Benni 15.12.)

Bildschirmmaße und Messfelder werden unter „Blickrichtung“ gepflegt.
Unter „Medien“ wählst du 16:9, 4:3, Kino oder randlos. Luma misst nur
innerhalb des gewählten Zuschnitts und der gewählten Form. Bereits
gespeicherte Messfelder bleiben zunächst Rechtecke. Neue runde Felder
lassen sich gemeinsam anlegen und einzeln zu Dreiecken oder Rechtecken
ändern.

Beschluss vom 01.01.2027, [Luma #81](https://github.com/Levtos/luma/issues/81).
Für Immersiv begrenzt die Tagesphase die vom Bild bestimmte Helligkeit. Die
Vorgaben sind morgens und tagsüber 100 %, abends 80 % und nachts 50 %. Zwölf
Detailphasen können ihre Hauptphase einzeln übersteuern. Bei unbekannter
Tagesphase gilt die zuletzt bekannte. Die konfigurierte Mindesthelligkeit
hat Vorrang vor einer niedrigeren Obergrenze. Übergänge verwenden die
vorhandene Immersiv-Überblendung.

Atmosphäre des Bildschirms als Lichtquelle, kein Ambilight. Screen Harmony ist **Kernbestandteil von Luma**, kein Vorbehalt und keine spätere Erweiterung: Seine Rechenkette (Bild rein, jede Lampe liest ihr Messfeld, Farbe raus) erzeugt **alle** Farben, für Vorlage, Cover und Live-Bild gleichermaßen (§4.3). Es ersetzt die Farbpaletten und trägt Immersiv und den Umschalter (§5.1). Ausführlicher Stand und Audit in [#57](https://github.com/levtos/benni_light_policy/issues/57).

**Ziel für den Alltag (D9):** Das Raumlicht soll sich erkennbar am Bild orientieren und ruhig übergehen. Keine Mindestbildrate für virtuelles Ambilight, keine zusätzliche Hersteller-Bridge und keine Hochfrequenzanforderung an die Lampen. Die bestehenden Funktions- und Dauertests bleiben bestehen. Erst die Wirkung im Alltag zeigt, ob die Farbauswahl oder die Reaktionszeit verbessert werden muss.

**Abnahme (SH §13, B34 E3):** Dauerbetrieb einschließlich HDR am Zielgerät prüfen. Keine zusätzliche Hardware oder alternativer HDMI-Abgriff (§11).

**Voraussetzungen (Bauabhängigkeit, kein Vorbehalt):**
- **Verknüpfung (V28):** Prisma liefert die Medienidentität (E8) und verwaltet die Auswahl der Farbquellen. Bildbedarf und geschützter Einzelabruf je Fernseher sind von der Auswahl getrennt (SH §13, R21, R22).
- **Farbeingang (R21, V28, B34 E1):** Image Colors stellt die Live-Bildinformationen für TV und PC bereit. Luma bestimmt daraus die Lampenfarben (D1). Flüchtige Raster werden nicht gespeichert, ins Journal dürfen nur fertige Lampenfarben. Zum Transport siehe §12 (T6). Die Auswahl der Farbquelle erfolgt in Prisma. Luma verwaltet die Vorlage (D1, R34).

**Bildaufnahme (live):**
- Ein Einzelbild je Takt. Der Aufnahmetakt ist je Quelle und Titel einstellbar. Aufnahme und Lampenreaktion sind getrennt (B34 E3, [Luma #16 vom 23.12.](https://github.com/levtos/luma/issues/16#issuecomment-8010279506)). Die Reaktion richtet sich nach der Größe des Farbwechsels. Erprobungswerte aus dem [Review vom 29.12.](https://github.com/levtos/luma/pull/45#issuecomment-8183896612) und dem Gespräch (D9) sind 1 s für Filme und Serien und beispielsweise 10 s für Spiele. Das sind keine festen Vorgaben je Medienart oder Spielgenre. Kaum eine Änderung sendet nichts, ein allmählicher Wechsel blendet über, ein großer Sprung wechselt in rund 0,4 s. Keine Überblendung dauert länger als der Takt der Quelle (R23). Stufentest gemäß SH §13 und R22 (30 → 10 → 5 → 1 s, Erfolgsquote, Antwortzeit, Ruckler und Lampenbefehle unter den vor Ort verwendeten Bedingungen, D9).
- **PC als Live-Quelle:** Bildschirm-Abgriff unter Windows (z. B. HyperHDR). Übertragen werden nur Farben.
- Bild nur im Arbeitsspeicher; nach dem Auslesen sofort verworfen. Kein Bild, keine Bildadresse, kein Klartexttitel in Journal, Replay, Repo oder Supportdaten. Ins Journal gehen nur die ausgelesenen Farben.
- Kaleido schaltet eine verbundene Farbquelle ein, wenn Immersiv freigegeben ist oder du ihr Raster unter Blickrichtung ansiehst. Der Abruf in Blickrichtung bleibt in der Vorschau. Die Lampen nutzen neue Zuschnitte und Felder erst nach dem Speichern.

**Vom Bild zur Lampe (technische Festlegungen Claude 15.12., Abnahme prüft):**
- **Messbereiche sind Rechtecke.** Ab Werk gibt es **fünf Felder**, angeordnet aus Sicht des Zuschauers und im Uhrzeigersinn nummeriert (Benni 22.12.): 1 vorn (oben im Bild), 2 rechts vorn (rechts oben), 3 rechts hinten (rechts unten), 4 hinten (unten), 5 links (linke Seite). Eine zugeordnete Lampe behält **ein** in Luma eingerichtetes Feld für die jeweilige Blickrichtung (D1, D8). **Mehrere Lampen dürfen dasselbe Feld nutzen:** Im Wohnzimmer entsprechen die Lampen 1–5 den Feldern 1–5. Die beiden Lampen im Schlafbereich übernehmen die rechten Felder (Lampe 6 = Feld 2, Lampe 7 = Feld 3). Lampen am selben Feld bekommen absichtlich dieselbe Ausgangsfarbe vor der individuellen Korrektur (D1, D3); die Regel „zu wenig Farben“ (O10) greift dafür nicht. Nur Lampen ohne Zuordnung bekommen die nach der folgenden Regel bestimmte Farbe des gesamten Bildes (B34 E3). Die Felder bleiben gleich, egal wie viele Lampen mitmachen. Welche Lampen mitmachen, folgt aus den beteiligten Lichtgruppen der Quelle oder des Titels (§5.3), soweit die Tagesphase sie freigibt. Die genannten Lampenzahlen sind Bennis heutiger Bestand, keine Grenze.
- **Blickrichtung (D1, D8):** Links und rechts gelten beim Blick auf den jeweils genutzten Bildschirm. Im beschriebenen Aufbau steht der PC-Monitor dem TV um 180° entgegengesetzt. Deshalb ist die Lampenzuordnung für den Monitor gesondert zu berücksichtigen. Die Nummerierung der Bildfelder bleibt aus Zuschauersicht gleich. Daraus folgt keine pauschale Drehung aller Bilder und keine zufällige Drehung bei der Anwesenheitssimulation.
- **Farbe je Live-Messfeld ([#79](https://github.com/levtos/luma/issues/79), [#76](https://github.com/levtos/luma/issues/76)):** Farbige Zellen zählen ab Helligkeit 12 % und Sättigung 20 %. Ihre Stärke ist Sättigung zum Quadrat mal Helligkeit. Blasse warme Farben werden schwächer gewertet. Für eine Farbfamilie zählen ihre Zellen und die Zellen beider Nachbarfamilien. Zusammen brauchen sie mindestens drei Zellen und mindestens 4 % aller nicht schwarzen Zellen. Bei der Stärke werden beide Nachbarfamilien je zur Hälfte mitgezählt. Geteilt durch die Zahl aller Zellen muss die Stärke mindestens 0,005 erreichen.
- **Neutral und Farbgedächtnis:** Zellen ab 12 % Helligkeit und unter 20 % Sättigung zählen zur neutralen Familie. Ihre Stärke ist 0,2 mal die Summe ihrer quadrierten Helligkeiten, geteilt durch die Zahl aller Zellen. Neutral hat keine Nachbarfamilien. Gewinnt Neutral, leuchtet die Lampe im Weiß der Tagesphase. Luma wertet Feld und ganzes Bild gemeinsam. Fehlt die Siegerfarbe im Feld, gilt sie aus dem ganzen Bild. Bisherige Stärken klingen mit etwa vier Sekunden ab. Die bisherige Familie bleibt bis unter 60 % der stärksten. Zwei Bilder mit derselben neuen, deutlich anderen Hauptfamilie lösen einen Szenenwechsel aus. Neutral gilt gegenüber jeder Farbe als deutlich anders. Ein einzelner weißer Blitz lässt die bisherige Farbe stehen. Farbiges Live-Licht hat mindestens 80 % Sättigung vor der Lampenkorrektur.
- **Bildrand je Titel:** vier Seiten einzeln, 1-cm-Schritte, 3 cm Standard bis 20 cm, gespeichert als Anteil der Bildfläche (Rechenweg [#57](https://github.com/levtos/benni_light_policy/issues/57) §13). Erst Rand abschneiden, dann verkleinern (Analyse höchstens 480 × 270).
- **Blickrichtung:** Das Live-Raster mit Alter zeigt die fünf Felder und den Bildrand. Ziehen mit Maus oder Finger, Tastatur und Eingabe in Zentimetern ändern denselben Entwurf. Die Vorschau zeigt Farbe, Helligkeit und Lampen je Feld. Titel und Gerät behalten ihre gespeicherten Werte und haben passende Vorgaben zum Zurücksetzen.
- **Farben direkt senden** (O23): Die Bildfarbe wird an Farbraum und Geräteprofil der Lampe angepasst und direkt gesendet, nicht auf den Katalog gerundet. So sind Übergänge stufenlos. Der Farbkatalog bleibt für Farbtest, Profilkorrektur und Farbsperren: Liegt eine Bildfarbe bei einer gesperrten Katalogfarbe, wird die nächste erlaubte genommen. Zwischenfarben beim Überblenden erzeugt die Lampe selbst. Zur technischen Frage der Zwischenfarben im Bild siehe §4.2 (B28, L44 Abschnitt 5).
- **Zu wenig Farben** (O10): Liefert ein Bild weniger brauchbare Farben als Lampen, werden zuerst Nuancen der vorhandenen Farben genommen, erst dann wird eine Farbe wiederholt. Fast farblose Bereiche (Grau, Weiß, Silber) ergeben das **Weiß der Tagesphase** (Kelvin), kein Grau.
- **Helligkeit bei Immersiv:** Alle beteiligten Lampen erhalten dieselbe Helligkeit. Sie beträgt 1,1 mal die Wurzel aus der mittleren Bildhelligkeit ohne Rand. Sie ist auf 15 bis 100 % begrenzt, mit einstellbarem Mindestwert. Sie gleitet mit etwa 2,5 Sekunden. Schritte unter drei Prozentpunkten entfallen. Der interne TV-Faktor beginnt bei 1,0.
- **Schwarzbild (B34 E3, [Luma #16, 23.12.](https://github.com/levtos/luma/issues/16#issuecomment-8010279506), L44 Abschnitt 9, R20/R22/R35):** Sind mehr als 98 % der Pixel nahezu schwarz, beginnt beim ersten solchen Bild eine Frist (Startwert 30 s, einstellbar). Bis zum Ablauf bleiben die letzten brauchbaren Farben derselben Wiedergabe erhalten. Ohne solche Farben sofort auf §4.3 zurückfallen. Bei durchgehendem Schwarz ab Fristablauf ebenfalls §4.3 anwenden. Ein brauchbares Bild setzt die Frist zurück. Nie Schwarz als Ziel senden.
- **Andere Ausfälle (§9, R22, L44 Nr. 29–30):** Fehlt das Bild, ist es veraltet oder fehlerhaft, die letzten brauchbaren Farben höchstens bis zum nächsten regulären Versuch halten. Scheitert auch dieser, gilt §4.3. Ohne brauchbare Vorfarben sofort zurückfallen. Bei Titel-, Sitzungs- oder Quellenwechsel, Widerruf oder Neustart alte Bildfarben und Schwarzfrist verwerfen. Ein neuer Titel darf auch auf demselben Gerät keine alten Farben übernehmen (R14, R22).
- **Überblendung:** Bei Immersiv gleiten Farben bis zum nächsten Bild, höchstens drei Sekunden. Bei erkanntem Szenenwechsel ist eine Sekunde die Vorgabe. Eigene gespeicherte Werte gelten weiter. Die Einrichtung zeigt Lampen, die direkt wechseln.

---

## 10. Übernahme aus dem Bestand (G7)

| Quelle | Übernehmen | Bei der Übernahme prüfen (G7, R27) |
|---|---|---|
| `benni_light_policy` v0.3.12 | Prioritätskette, Helligkeitsprofile, Gaming-/Titel-Zuordnung, Startup-Prüfung, Tests (nicht übernommen: Verlängerung des Bad-Timers bei Aktivität, R43) | Musik erkennen (G06), Flur und Bad beim Start prüfen (G17, §5.7), Pre-Sleep neutral behandeln, fehlende Lichtquelle abfangen (§4.3) |
| `benni_scene_presets` v0.1.5 | Farbmanagement, Kelvin-Logik, Import/Export, Tests (Smart Shuffle entfällt, ersetzt durch Vorlage) | Weißpunkt ohne Division durch null (D65), dynamischen Ablauf bei Ausfall einer einzelnen Lampe fortsetzen (§5.4), RGBWW testen, Kelvin-Grenzen beachten (R19) |

Altes bleibt bis zur verifizierten Ablösung als Rückfall bestehen.

**Übernahmematrix (R27):**
| Art | Inhalt | Umgang |
|---|---|---|
| bleibt fachlich gültig | Prioritätskette, Helligkeitsprofile, Gaming-/Titel-Zuordnung, fachliche Raumlichtwünsche (D2), Flur/Bad, Kelvin-Werte, Geräteprofile, Korrekturen, Gruppenzuordnung | Regressionstests laufen gegen Luma; Daten per Import mit Zuordnungsnachweis |
| durch neuen Bildpfad ersetzt | Paletten, Smart Shuffle, Looks, Szenen | Szenario wird mit Vorlage/Immersiv neu getestet; alte Paletten nur als bewusst geprüfte Migration (z. B. Ordner mit einem Bild) |
| bewusst Legacy | `apply_look`/`stop_look`, Look-Schalter, Preview | kein Test, kein Nachbau |

---

## 11. Nicht im Umfang
- **Abgrenzung (D2):** Pluggy entfällt. Nur der Bias-Light-Schalter gehört zu Luma. Die Duftdiffusoren gehören zur Klimalogik, bei der Küche vorbehaltlich der Prüfung. Die PC-Steckdose wird nie automatisch ausgeschaltet (Kaleido F1). RGB-Ring und Rollos bleiben außerhalb von Luma.
- **Anrufe (D2):** Keine Lichtreaktion. Bei eingehendem Festnetzanruf gehört die Absenkung des Medientons zur Medienlogik. Eine iPhone-Anbindung ist nicht beschlossen.
- Wahrheiten berechnen (das macht Prisma), eigene Gerätezuordnung, eigene Ist-Ermittlung.
- Shadow-Betrieb, HDMI-Grabber, Steuerung der TV-Helligkeit.
- Klon-Funktion für Nuancen: Backlog. (Räumlicher Shuffle für Paletten entfällt mit den Paletten.)

---

## 12. Entscheidungen, Prüfbedarf und offene Punkte

| # | Punkt | Art |
|---|---|---|
| O1 | ~~Raumtaster × Sleep-Beginn~~ **entschieden 13.12.: B** (Schlafbeginn schaltet aus; „an“ während Sleep = Nachtlicht mit Timer, §5.4) | erledigt |
| O2 | ~~Titel/Phase/beides für Gaming-Zuordnung~~ ([LP#49](https://github.com/levtos/benni_light_policy/issues/49)) **erledigt 15.12.:** Die Quelle hat einen Standard, ein Titel überschreibt ihn (§5.3); die Tagesphase bestimmt ohnehin die Helligkeit. | erledigt |
| O3 | Musik behält die normale Grundbeleuchtung (§5.3, D4). | geklärt |
| O4 | Start mit bestätigtem Waking ohne verfügbaren Luxwert prüfen (§5.5, R7). | BELEG |
| O5 | Alle benötigten Eingänge gegen die eingerichteten Verträge prüfen (§3, G2, B28). | BELEG |
| O6 | TV-Signal während einer PS5-Sitzung am Zielgerät nachweisen ([#46](https://github.com/levtos/benni_light_policy/issues/46)). | BELEG |
| O7 | ~~Screen Harmony: offene Punkte aus [#57](https://github.com/levtos/benni_light_policy/issues/57) §13~~ **erledigt 15.12.:** Screen Harmony ist Kern (§9); Dauerbetrieb wird in der Abnahme gemessen | erledigt |
| O9 | ~~Screen Harmony einschalten~~ **entschieden 13.12.: A**, vierte Wahl „Immersiv“ je Quelle/Titel (§5.3, §9) | erledigt |
| O14 | ~~Bei Eltern~~ **entschieden 13.12.: C** (Anwesenheitssimulation auch bei Eltern, §5.6) | erledigt |
| O17 | Sieben Wochentagsordner mit den jeweiligen Farbbildern (§5.6, D7, D8). [#46](https://github.com/levtos/luma/issues/46) bleibt eine separate Untersuchung ohne Änderung an R13 (D9). | geklärt |
| O15 | ~~Besuch + Sleep~~ **entfällt 13.12.** (offener Loft, Wohn- und Schlafbereich in einem Raum; unrealistischer Randfall, keine Sonderregel) | erledigt |
| O16 | ~~Schlafzimmer~~ **geklärt 13.12.:** Die Wohnung ist ein offener Loft. Der Schlafbereich ist eine Lichtgruppe wie die anderen im Wohnbereich; die Regelkette gilt für alle freigegebenen Gruppen, welche Gruppe je Tagesphase leuchtet, ist Einstellung (§5.1). Eigener Raumtaster bleibt. | erledigt |
| O18 | ~~Ist die Winter-Rückfallschwelle außen (250/400 lx) zu streng?~~ **entschieden 25.12.: 300/500 lx** (Benni). Der Referenzfall S21 (255 lx) war schon zu dunkel. Betrifft nur den Rückfall ohne gültigen Raumwert | entschieden |
| O19 | Komfortmessung „zu dunkel / zu hell / passt“ nach Tagesphase, Raum- und Außenwert sowie Lichtzustand. Insbesondere die Sicht am Arbeitsplatz im Winter prüfen. Keine automatische Lernregel (Benni 14.12., D5). | Messreihe |
| O20 | **Sensorstandort (Benni 14.12., E2, R9):** Tablet als Hauptsensor, Wohnzimmersensor als Rückfall. Repräsentativen Standort ohne direkte Sonne oder Lampe wählen, ggf. Sensor versetzen. Je Sensor eigene Schwellen und Glättung in Prisma, keine Mittelung beider Sensoren. Eignung mit O19 prüfen. Der Rollostand ist kein eigener Eingang für Luma (§5.2, KA P0.2f). | Messreihe |
| O21 | ~~Etagentür~~ **entschieden 14.12.** (Regel in §3 E7; Umsetzung in Prisma) | erledigt |
| O13 | ~~Modell der Messbereiche~~ **festgelegt 15.12.:** Rechtecke, Startlage nach Lampenlage, Lampen ohne Zuordnung nehmen die auffälligste Farbe des Gesamtbildes (B34 E3, 23./27.12.). **Ergänzt 22.12. (Benni):** fünf Felder im Uhrzeigersinn, Schlafbereich übernimmt die beiden rechten (§9) | erledigt |
| O10 | ~~Zu wenig passende Farben~~ **festgelegt 15.12.:** erst Nuancen, dann Wiederholung; fast farblose Bereiche ergeben das Weiß der Tagesphase (§9) | erledigt |
| O11 | Qualitätsmatrix je Eingang und Regel (§3) | BELEG |
| O22 | ~~Party: Ordner oder Cover~~ **entschieden 15.12.:** Party ist ein von Hand gesetzter Anlass mit eigenem Party-Ordner. Musik-Cover werden nie als Lichtquelle genutzt, Rückfall gemäß §4.3 und R18. | erledigt |
| O23 | ~~Katalog-Rundung~~ **festgelegt 15.12.:** Bildfarben direkt senden (an Lampe und Profil angepasst), Katalog für Farbtest, Korrektur und Farbsperren (§9) | erledigt |
| O24 | ~~Helligkeit stufenlos ergänzen~~ **entschieden 15.12.: spätere Ausbaustufe.** Erster Bau mit Schalter-Logik (40/90 lx, §5.2). Später gibt die Tagesphase eine Ziel-Helligkeit vor, und die Lampen füllen nur auf, was das Tageslicht nicht schafft. Gerechnet wird dabei **immer mit dem Tageslichtanteil**, das eigene Lampenlicht fließt nicht ein (Benni 15.12.; sonst regeln sich die Lampen über ihr eigenes Licht selbst herunter). Umstieg erst, wenn die Messreihe (O19/O20) einen tauglichen Sensor bestätigt. | Ausbaustufe |
| O26 | ~~Vorrang zweier Anlässe~~ **entschieden 15.12.:** einstellbare und erweiterbare Rangliste in den Luma-Einstellungen; ab Werk einzelne Tage > besondere Zeiträume > Jahreszeiten (§4.3) | erledigt |
| O27 | ~~Name des dynamischen Modus~~ **entschieden 15.12.: „Immersiv“** (früher „Dynamisch“), weil sich seit dem Ordner-Konzept auch die Diashow bewegt | erledigt |
| O28 | Kelvin- und Helligkeits-Standardwerte unter der Gruppierung 3–4–4–1 prüfen (Frühmorgen erbt Morgen, frühe Nacht erbt Abend, §4.4) | Abnahme, Standardwert |
| O29 | Arbeitslicht bewusst ein- und ausschalten, Homeoffice separat (§5.1, §5.4, D2). | geklärt |
| O30 | Menü erbt den Geräte-Standard, solange keine eigene Wahl vorliegt (D4, §5.3). | geklärt |

**Zuständigkeiten geklärt:** Die Reiterstruktur geht mit den Vorgaben aus §8 an „UX-Lastenheft schreiben (Prisma)“ (D8). Für die Blickrichtung gilt §9. Eine Variation der Simulation ist nicht beschlossen. Treffen Wecken und Arbeitslicht zusammen, gilt die Reihenfolge aus §5.1 (L44 Nr. 34).

**Technische Festlegungen (Claude, 29.12.2026, keine persönlichen Entscheidungen von Benni).** Zeigt der Bau, dass eine davon nicht trägt, wird das vor einer Änderung in [#44](https://github.com/levtos/luma/issues/44) gemeldet. Verhalten und Bedienung ändern sich dadurch nicht.

| # | Punkt | Festlegung |
|---|---|---|
| T1 | Knopfmeldung (D2, R31) | Je Knopfdruck ein Ereignis mit Funktion, Bereich, eigener Kennung und kurzer Gültigkeit über Traber/Orbis → Prisma → Kaleido. Doppelte und abgelaufene Ereignisse wirken nicht. |
| T2 | Vorlage (D1, R34) | Der Browser liest ZIP oder Bilder ein und verkleinert jedes Bild auf dasselbe Farbraster wie Bildfarben (32 × 18). Gespeichert werden Raster, Reihenfolge und Zeiten in einer eigenen Tabelle von Luma, nicht die Originalbilder. Damit gilt für Ordner und Live-Bild dieselbe Rechenkette, und die Datenbanksicherung umfasst die Ordner. Die Grenze der Live-Farbquellen im SDK gilt nicht für Ordner. Import vollständig oder gar nicht. In Firefox prüfen, ob der Browser die Bildpunkte unverfälscht liefert; sonst verständlich melden. |
| T3 | Farbkorrektur und Nuancen (§4.1, §4.2) | Zwischentöne übernehmen die XY-Verschiebung der beiden im Farbkreis benachbarten Katalogfarben anteilig. Zu Weiß hin nimmt sie bis null ab. Einzellampe vor Profil. Die Helligkeit bleibt. Nuancen nach der vorhandenen Rechnung in Luma. |
| T4 | Bedarf an Prisma (V28) | Luma nennt seinen Bedarf im Manifest, Kaleido reicht ihn an Prisma weiter, ausgewählt wird in Prisma. Bis Prisma das kann, dient die vorhandene Seite „Verknüpfungen“ in Kaleido als Übergang. |
| T5 | Lichtwahl am Titel (T26) | Prisma liefert die wirksame Wahl samt Herkunft und nimmt Änderungen über Kaleido entgegen. Luma speichert keine Kopie. |
| T6 | Live-Farbraster (§9) | Der vorhandene Weg Bildfarben → Kaleido → Luma bleibt. Raster gelangen nicht ins Journal und sind in Home Assistant von der Verlaufsaufzeichnung auszunehmen. |

Prüfungen und Messreihen sind getrennt von fachlichen Entscheidungen zu führen.

---

## 13. Abnahme (Rahmen)

Für **jede einzelne Anforderung** werden vier Ergebnisse getrennt festgehalten (Benni, B28 vom 28.12.2026, L44 Abschnitt 7). Jede Zeile benennt die Sollstelle. Zu jedem Ergebnis gehören der jeweilige Nachweis oder der Hinweis, was noch ungeprüft ist. Die Ergebnisse stehen in [Luma #44](https://github.com/levtos/luma/issues/44), außerhalb des Lastenhefts.

| Anforderung / Sollstelle | Fachlich erfüllt | Technisch gebaut | Von Benni in der Oberfläche bedienbar | Live geprüft |
|---|---|---|---|---|
| Je Anforderung | Stimmen Verhalten und Gegenbeispiele mit dem Soll überein? | Ist die Funktion vollständig angeschlossen und technisch geprüft? | Kann Benni die vorgesehene Handlung selbst ausführen und das Ergebnis erkennen? | Was wurde in Bennis Installation mit welchem Ergebnis geprüft? |

Kein Ergebnis belegt automatisch ein anderes. Eine veröffentlichte Beta ist keine vollständige Abnahme (B28, B34).

1. Prisma-Bedarfsliste vollständig vorhanden und geprüft (G2).
2. Einrichtungsmodus: ohne Abschluss keine Logik und keine **automatischen** Aktionen; ausdrücklich ausgelöste Testaktionen nur über den sicheren Sendeweg mit Hoheit, nach Deaktivieren der alten Schreiber. Alle echten Luma-Aktionen, auch Tests, laufen unter **derselben** Plugin-Erzeugerkennung; „Luma-Test“ ist nur eine interne Kennzeichnung im Kaleido-Journal (R24, R37).
3. Replay-Tests je Regel aus §5 mit synthetischen Eingängen; Bestandstests nach der Übernahmematrix (§10) laufen gegen Luma. Replay berücksichtigt Eingänge, Konfigurationsstand, Ausgangszustand, Fristen und Rückmeldungen (K4); Bild-/Farbwerte, Reihenfolge, Fristen, manuelle Ausnahmen und Timer sind im Replay reproduzierbar.
4. Gegenbeispiele: Simulation verändert keine echte Frist; Abbruch während eines Farbablaufs führt zu neuer echter Auswertung; Neustart mit gespeicherter manueller Ausnahme spielt keinen alten Befehl ab.
5. Simulation: jede Regel einmal live auslösbar (Nacht, Raum dunkel, Kino, Gaming, Sleep, Waking, fachlicher Raumlichtwunsch).
6. **Einführung (Benni 27.12., ersetzt die Regel vom 15.12. „erst nach allen Phasen“):** Was funktioniert, erscheint sofort als Beta und wird im Alltag getestet, auch wenn spätere Pakete fehlen (luma#34). Vor jeder Beta ist ein Durchlauf mit echtem Kaleido-Host und nachgestelltem Prisma grün. Live-Test: Die Integrationen Light Policy **und** Scene Presets werden **deaktiviert, bleiben aber installiert** (vorher Bestandsaufnahme weiterer Aufrufer, z. B. Automationen mit Look-Diensten, und Sicherung der Kaleido-Datenbank/Luma-Konfiguration); dann wird Luma installiert. Schlägt der Test fehl, wird zuerst Luma vollständig gestoppt und entfernt (Senden aus, Hoheit zurück), dann werden beide alten Integrationen wieder aktiviert. Der Rückweg muss auch nach der M9.2-Umstellung von Prisma funktionieren. Dafür bleibt `benni_core_state` installiert (R26). Danach höchstens eine Reparaturschleife und ein neuer Test. Das alles läuft als **Beta** ([Umstieg und Rückweg](umstieg.md)); erst danach folgt ein Release, dem höchstens zwei bis drei Korrekturpakete folgen. Danach muss die Logik stehen.
7. Bekannte Bestandsfehler (§10) behoben.
8. Kaleido- und Prisma-MCP-Diagnose vor dem ersten Live-Test verfügbar (KA K22).

---

## 14. Alltagsdrehbuch (Prüfung gegen dieses Lastenheft)

Jede Situation ist ein Abnahmefall für Simulation oder Replay. Das erwartete Verhalten ist die Prüfvorgabe. Die vier Ergebnisse werden gemäß §13 getrennt erfasst (B28).

| # | Situation | Erwartet laut Lastenheft |
|---|---|---|
| S1 | Ankommen um 23 Uhr, draußen dunkel | Heimkommen-Flanke → sofort neu auswerten → Licht der Nacht-/Abendphase geht sanft an (§5.6) |
| S2 | Ankommen tagsüber, hell | Raum nicht dunkel → bleibt aus |
| S3 | Ankommen an einem trüben Nachmittag | Raum dunkel (<40 lx) → an |
| S4 | Rüber zu den Eltern, draußen dunkel | Anwesenheitssimulation läuft; bei Rückkehr ins WLAN sofort normales Licht |
| S5 | Weggehen (away) | aus mit Ausschaltzeit; im Dunkeln und Zeitfenster Anwesenheitssimulation |
| S6 | Ankommen während die Simulation läuft | Simulation endet sofort, normale Auswertung (R12) |
| S7 | Wecken | Wecklicht-Verlauf (CCT), RGB über den Sonnenaufgang-Ordner; bei „wach“ direkter Übergang zur normalen Regel ohne Aus/Ein (R7) |
| S8 | Nachts zur Toilette | Bettschalter „an“ → Nachtweg-Lampen gedimmt; Flurbewegung → Flur-Nachtlicht, Nachtweg-Lampen nach 20 s aus; Rückweg: Flurbewegung → Nachtweg-Lampen 60 s an, dann Nachtweg beendet |
| S8b | Film im Theater-Mode bei Awake pausiert | Nach 5 s Pause-Licht mit 20 % der Phasenhelligkeit und Phasenweiß. Weiter → sanft zurück (§5.3, D4). |
| S8c | Mittags, Verbindungstür angelehnt, Flur dunkel | Flurbewegung + Flur < 100 lx → Flurlicht an, egal wie hell draußen |
| S9 | Film im Theater-Mode mit eingeschalteter Arbeitsleuchte | Ambientelicht der beteiligten Gruppen aus, Arbeitslicht bleibt an. Bias Light folgt TV-Status (D2, D4). |
| S10 | Film zu Ende / TV aus | TV aus: Theater-Mode endet sofort → normale Kette, 5 s Einschalten. Film zu Ende, TV bleibt an: nach 30 s dasselbe (§5.3, D11) |
| S11 | Gewitter am Nachmittag | Innen und draußen zehn Minuten am Stück dunkel → an. Aus nach mindestens 15 Minuten an und 5 Minuten hell. |
| S11a | Medien enden und draußen ist es hell | Automatisches Licht geht sanft aus. Späte oder teilweise Rückmeldungen und ein Neustart von Luma schalten keine Lampe wieder ein. |
| S11b | Wolken ziehen vorbei, Heimkommen oder Neustart | Kurze Dunkelheit am Tag schaltet nichts ein. Beim Heimkommen oder Neustart im dunklen Raum geht das Licht sofort an. |
| S11c | Beim Immersiv-Test ist der Wiedergabestand kurz unklar | Luma hält das Licht, bis wieder ein bestätigter Stand vorliegt oder die Medienhaltefrist abläuft. |
| S12 | Ins Bett gehen | Bettschalter → Sleep → Hard-Off im ganzen Loft (sanft mit Ausschaltzeit); eine vorher gesetzte Raumlicht-Überstimmung endet |
| S13 | Lampe per App ausgemacht, später wird es dunkel | bleibt aus bis zum Gegenbefehl, zum Schlafbeginn oder zu „wirklich weg“ (bewusst akzeptiert 08.12.) |
| S14 | Tagesphasenwechsel abends | Helligkeit/Weißton wechseln mit der globalen Wechselzeit |
| S15 | HA- oder Kaleido-Neustart am Abend | neu auswerten, nur nötige Befehle, manuelle Ausnahmen bleiben |
| S16 | Prisma kurz weg | nichts Neues senden, Lampen bleiben, nach vollständigem Snapshot neu auswerten |
| S17 | Abends im Schlafbereich | Schlafbereich ist eine Lichtgruppe im offenen Loft; leuchtet, wenn sie für die Tagesphase freigegeben ist; Raumtaster wirkt wie überall |
| S18 | Kochen in der Küche | Taster „an“ → Weißton und Helligkeit der Tagesphase |
| S19 | Zocken auf der PS5 | Quellen-Standard bzw. Titel: Standard, Theater-Mode, Ordner X oder Immersiv |
| S20 | Unbekanntes neues Spiel | erbt den Quellen-Standard; Immersiv mit Standard-Bildrand |
| S21 | **Live-Referenz 14.12.2026** (trüber Winternachmittag): Raum 20 lx gültig, außen 255 lx („bright“), zuhause, wach, keine Ausnahme | Raum dunkel (<40 lx) → Licht der Tagesphase an. Die Außenhelligkeit allein darf bei gültigem Raumwert nie sperren. Regressionstest; dazu Gegenfall: Raumwert fehlt/ungültig → Außen-Rückfall greift |
| S22 | Immersiv, 1-s-Takt, 30-s-Schwarzfrist, brauchbare Vorfarben | Bei 1 s und 7 s Schwarz Farben halten. Ab 30 s Rückfall gemäß §4.3 mit Begründung. Ein brauchbares Bild setzt die Frist zurück. Beginnt ein neuer Titel schwarz, sofort ohne alte Farben zurückfallen (§9, R22, R35, B34 E3). |
| S23 | Herbstabend, nur Musik läuft, kein Fernseher | Herbst-Ordner als Diashow (z. B. 15 s je Bild, weich überblendet), Helligkeit aus der Tagesphase |
| S24 | Herbst-Ordner unbrauchbar | Geeignetes Cover bei Film, Serie oder Spiel gemäß §4.3 prüfen. Keine Quelle zweimal versuchen. Ohne brauchbare Alternative das Standardbild nutzen. Ist auch dieses ungültig, gilt das eingebaute Notfallbild (R18, B28). |
| S25 | Pre-Sleep beginnt während der Pause-Verzögerung oder die Wiedergabe pausiert automatisch in Pre-Sleep | Kein Pause-Licht, kein Neustart des Einschlaftimers (D4). |
| S26 | Menü Immersiv → Spiel Immersiv → Menü → Spiel Theater → Menü | Kein Zwischen-Aus bei gleicher Wirkung. Beim zweiten Spiel Theater, bei Rückkehr wieder Immersiv (D4). |
| S27 | PC im normalen Betrieb, dazu Musik | Normales Anlass- oder Jahreszeitenlicht (D4). |
| S28 | Badlicht war beim Weggehen an | Bei „wirklich weg“ aus. Heimkehr schaltet es nicht wieder ein (D2). |
| S29 | Phasenhelligkeit 60 % und 10 %, je ein Profil mit und ohne korrigiertes Blau | Der Farbwert unterscheidet sich je Profil, die Helligkeit bleibt 60 % bzw. 10 % (§4.2, D6). |
| S30 | Zwei Wochen abwesend, Neustart während eines Abends | Am ersten und zweiten Montag läuft die Bildfolge aus Montag, am Dienstag die aus Dienstag usw. bis Sonntag. Beginn jeweils relativ zur Dunkelheit. Nach dem Neustart geht derselbe Abend an der aktuellen Stelle weiter. Keine Schleife innerhalb des Abends (D7, D8, R16, R32). |
| S31 | Theater-Mode, Schlafbereich beim Titel beteiligt bzw. nicht beteiligt | Nur bei Beteiligung gehen die automatisch gesteuerten Lampen des Schlafbereichs mit aus (§5.3, D4). |
| S32 | Festnetzanruf bei Medienwiedergabe | Der Anruf löst in Luma keine Lichtänderung aus (D2). |
| S33 | Luma öffnen und eine Farbquelle verknüpfen | Nur eine Reihe eigener Modulreiter oben. Die Auswahl der Farbquelle erfolgt in Prisma. Einstellungen werden nicht doppelt angeboten (§8, V28, D8). |
| S34 | TV und gegenüberliegender Monitor zeigen rechts oben eine auffällige Farbe | Feld 2 liegt aus beiden Blickrichtungen rechts oben. Für die Lampen zählt die Blickrichtung zum jeweiligen Bildschirm. Bei TV und beteiligtem Schlafbereich teilen sich im Beispiel Lampe 2 und 6 die Ausgangsfarbe (§9, D1, D8). |
| S35 | Themenordner mit 5 Bildern, „Farben wandern“ an | Jedes Bild läuft einmal im Uhrzeigersinn durch die fünf Felder, dann folgt das nächste. Nach 25 Schritten beginnt die Folge von vorn (D10). |
| S36 | Abwesend, noch kein Abend aufgezeichnet | Ersatzabend ab Dunkelwerden bis 01:00 ±15 min. Kommt Benni um 20 Uhr heim, endet er sofort, und das normale Licht gilt (D10, R12). |
| S37 | Spiel mit eigenem Lichtordner, Konsole aus, Fernseher geht erst kurz danach aus | Das Licht des Spiels bleibt stehen, bis der Fernseher aus ist, dann weich zum normalen Licht. Nie dunkel dazwischen, auch wenn Verstärker oder Subwoofer noch laufen (§5.3, D11). |
| S38 | Wechsel von einem Spiel im Theater-Mode zu einem Film im Theater-Mode, dazwischen läuft 10 s nichts | Es bleibt dunkel, kein Zwischenlicht (§5.3, D11). |
| S39 | Fernseher bestätigt aus, führendes Gerät noch unbekannt | Sofort die normale Kette, kein Warten auf die 5-Minuten-Frist (§5.3, D11). |

---

## 15. Präzisierungen aus der Review-Runde 1 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

Die Zuordnungen in den Review-Protokollen vom 15.12. sind historische Angaben der jeweiligen Autoren. Maßgeblich sind die Quellen in §0 einschließlich D1–D9.

- **R1 Sleep:** Sleep ist eine **dauerhafte Sperre** des automatischen Einschaltens, solange Sleep gilt; der Hard-Off passiert nur beim Eintritt. Erlaubt bleiben: manuell eingeschaltete Lampen (Ausnahme), Nachtweg, Flur-Nachtstufe, Waking. Neustart während Sleep: kein erneuter Hard-Off. Fand der Schlafbeginn während eines Ausfalls statt, schaltet Luma nach dem Wiederanlauf nur Lampen aus, deren letzter Zustand nachweislich von Luma stammt; unbekannte Herkunft schützt die Lampe.
- **R2 Eltern (Benni):** Das Arbeitslicht und die Raumlicht-Überstimmung enden beim Gehen zu den Eltern. Waking nur, wenn Benni zuhause ist (Lux-Override von Waking unverändert).
- **R3 Kommen und Gehen:** Prisma liefert „gerade angekommen“ als zeitlich begrenzte Beobachtung (`presence.benni.arrived_recently`); Luma behandelt sie als zuhause, bis der Ort bestätigt ist oder eine neuere gegenteilige Beobachtung kommt. Beim Gehen: 30 s Nachleuchten mit Ausblenden in Luma, danach aus bzw. Simulation. Rückkehr innerhalb der Frist bricht sie ab. Die 2-min-Türregel bleibt in Prisma ([#278](https://github.com/levtos/prisma/issues/278)).
- **R4 Überlappende Gruppen:** Luma ermittelt **je Lampe genau einen Gewinner** und sendet je Lampe genau einen Wunsch. Spezifischere Gruppe vor allgemeiner; bei Gleichrang gilt eine einstellbare Gruppenreihenfolge, und die Einrichtung warnt. Nudge wird einmal je Lampe aus der Gewinnergruppe angewendet. „Nicht freigegeben“ heißt nicht „aus“, wenn eine andere berechtigte Gruppe die Lampe braucht. Manuelle Ausnahmen hängen an der Lampe.
- **R5 Arbeitslicht (D2):** Arbeitslicht-Aus beendet den Modus. Raum-Aus schaltet nur die eigenen Gruppen aus und schützt sie vor Wiedereinschalten (R30).
- **R6 Nachtweg als Ablauf:** Warten auf Hinweg → Nachlauf → Warten auf Rückweg → Nachlauf → Ende, mit absoluten Fristen. Nur eine **neue** Bewegungsflanke (eigene Ereigniskennung) zählt; dieselbe Meldung zweimal löst nichts aus. Sind Hin- und Rückweg nicht trennbar, gelten die Timer als begrenzter Rückfall. Flur-Auto-Off zählt ab Ende der letzten gültigen Bewegung. Neustart: kein Nachholen.
- **R7 Wecklicht:** Der Sonnenaufgangs-Ordner läuft **einmal** bis zum letzten Bild und hält es, bis Waking endet (keine Schleife). Dauer und Helligkeitsrampe sind getrennt einstellbar und beziehen sich auf den Beginn von Waking. Neustart: Weiter an der erreichten Stelle. Bei Awake direkt in den normalen Sollzustand, ohne Aus/Ein dazwischen.
- **R8:** siehe §5.2 (15 min = Luma-Frist, 5 min hell = Prisma).
- **R9 Messquellen:** Schwellen, Glättung und Einmessdaten **je Messquelle** in Prisma; Lampenbeitrag aus den tatsächlich leuchtenden Lampen (nicht doppelt gezählt). Außen-Rückfall ohne Lampenabzug, Flur getrennt. Fehlende Einmessung ist ein Qualitätsbefund, kein Nullbeitrag.
- **R10 Einmessen:** siehe §3 Rückgabe (Luma berechnet, Benni übernimmt in Prisma).
- **R11 Ereignisse:** Einmalige fachliche Bedienereignisse (D2) brauchen eine Ereigniskennung und Reihenfolge (Prisma [#281](https://github.com/levtos/prisma/issues/281)). Ein nach Neustart im Snapshot sichtbares Ereignis löst nichts erneut aus; verpasste Einmalaktionen werden nicht nachgeholt.
- **R12 Teilweise unbekannte Fakten:** Die **Qualitätsmatrix je Regel** (O11) ist Pflichtergebnis der ersten Bauphase, vor den Fachregeln. Sleep, Abwesenheit und Hard-Off hängen nicht an der Tagesphase. Fehlt beim allerersten Start eine gültige Tagesphase, nutzt Luma einen neutralen Lichtwunsch (4000 K, 50 %) und erfindet keine Ersatzphase. Herkunft unbekannt schützt die Lampe.
- **R13 Bias Light (D2, ersetzt die frühere Pluggy-Zuordnung):** Luma ist alleiniger Besitzer. Bestätigtes `device.tv.power` an → Bias Light an, TV aus → Bias Light aus. Der Medienmodus entscheidet darüber nicht.
- **R14 Medienidentität:** siehe E8. „Merken“ nur mit bestätigtem Titelschlüssel und nur für die bewusst gewählte Einstellung, nie für einen gerade angezeigten Rückfall. Neue Sitzung oder Titelwechsel beenden den Umschalter; Pause derselben Sitzung erhält ihn. Ist das führende Gerät unbekannt, kein Rückgriff auf nachrangige Quellen; eine laufende Medienentscheidung bleibt befristet bestehen, ebenso bei unbekanntem Wiedergabezustand derselben Quelle. Ein bestätigt ausgeschalteter Fernseher beendet sie sofort (§5.3, D11).
- **R15 Pause und Musik (D4):** Pause-Licht ausschließlich bei Awake nach §5.3. Kein Timer-Reset durch Pause. Für Musik gilt die reguläre Grundbeleuchtung.
- **R16 Simulation (Benni):** Läuft bis zum Ende des nachgespielten Abends; Bennis Schlaf an einem anderen Ort beendet sie nicht (Prio 2 Sleep gilt nur zuhause). Rahmen von Prisma: abwesend und abends dunkel, nie morgens. Bei späterem Weggehen oder Neustart steigt sie an der aktuellen Stelle ein (relativ zum Dunkelwerden), ohne Nachholen und ohne Wiederholung innerhalb desselben Abends (D3).
- **R17 Aufzeichnung:** Luma zeichnet auf (nicht Prisma): logische Lampenreferenz, An/Aus, tatsächliche Farbverläufe, Zeit relativ zum Dunkelwerden. Nur echte Anwesenheitsabende mit gültigem Ist; Theater-Mode, Test, Einmessen, Simulation und Ausfälle nie (D7). Gespeichert bleiben nur die sieben Wochentage nach §5.6, die Zahl der Farbwechsel je Abend hat keine fachliche Grenze. Ersatzabend bis zum ersten geeigneten Abend: Tagesphasenlicht im Wohnbereich ab Dunkelwerden bis zu einer einstellbaren Uhrzeit (Startwert 01:00, D10), Ende zufällig ±15 min, spätestens Beginn „Frühmorgen“.
- **R18 Rückfallkette endlich:** Jede Quelle wird je Auswertung höchstens einmal geprüft. Ist auch das editierbare Standardbild ungültig, gilt ein fest eingebautes Notfallbild. Ordner-Import sortiert numerisch, prüft die Bilder und behält die letzte gültige Version bis zur erfolgreichen Übernahme.
- **R19 Gerätefähigkeiten:** E5 (Prisma [#277](https://github.com/levtos/prisma/issues/277)) liefert je Lampe Farbmodi, Kelvin-Bereich und ob sie selbst überblenden kann. Farbsperre: Eine Bildfarbe gilt als „bei“ einer gesperrten Katalogfarbe, wenn ihr Farbabstand (CIELAB ΔE2000) unter einem einstellbaren Wert liegt (Startwert 10); dann wird die nächste erlaubte Farbe genommen, gibt es keine, das Weiß der Tagesphase. Reine RGB-Lampen nähern Weiß an.
- **R20 Bild gültig?** Die Zeitregel und Ausfallarten in §9 sind maßgeblich. Neutrale Live-Bilder ergeben Weiß. Bei Immersiv gilt die Bildhelligkeit. Die Tests nutzen künstliche Raster.
- **R21 Screen Harmony (SH §13, V28, B34 E1):** Geschützter Abruf, Bildbedarf und Farbeingang gemäß §9 prüfen. Bildaufbereitung außerhalb des Fachkerns. Für den PC gelten dieselben Messbereiche, übertragen werden nur Farbwerte. SH §13 bleibt Abnahmegrundlage im Rahmen der jüngeren Entscheidungen (§0).
- **R22 Takt und Frische:** Je Quelle höchstens ein laufender Abruf; Sitzungs- und Profilkennung, absolute Frist; Halten nur in derselben Sitzung gemäß §9 (eigene Schwarzfrist nach B34 E3, sonst höchstens bis zum nächsten regulären Versuch); bei Quellenwechsel, Widerruf oder Neustart sofort verwerfen; kein Nachholen, keine Wiederholschleife. „Bild holen“ schaltet keine Lampe; Replay löst nie eine Aufnahme aus. Stufentest-Werte sind Ziele, Gates nur für Stabilität.
- **R23 Übergänge:** Lampen ohne eigene Überblendung wechseln bei allen Bildquellen direkt (in der Einrichtung gekennzeichnet). Überblendzeit höchstens bis zum nächsten Takt. Ein neuer, höherrangiger Sollzustand beendet einen laufenden Übergang; keine nachlaufenden Zwischenbefehle.
- **R24:** siehe §13 Nr. 2. Echte Testaktionen laufen unter der normalen Luma-Erzeugerkennung, sind intern als „Luma-Test“ gekennzeichnet und werden nie als Abend aufgezeichnet.
- **R25:** siehe E8, E12, E13, E15. Eigentümer: Mess- und Wahrheitsparameter sowie Anlassdefinitionen in Prisma; Angebot und Bedeutung der Lichtwahlen, Lichtfristen und Gestaltung in Luma. Die Wahl je Titel steht seit 26.12. in Prisma (E12).
- **R26:** siehe §13 Nr. 6.
- **R27:** siehe Übernahmematrix §10.

### 15.1 Runde 2 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

- **R28 Schnelles Gehen ≠ wirklich weg:** Die Türregel (Prisma [#278](https://github.com/levtos/prisma/issues/278)) liefert „Wohnung verlassen“. Darauf reagieren nur Nachleuchten, Ende des Arbeitslichts und Ende der Raumlicht-Überstimmung. **Manuelle Lampenausnahmen** werden erst bei bestätigtem „wirklich weg“ (Ortsklassifikation) zurückgesetzt, nie auf die schnelle Meldung hin. Wird aus „gegangen“ später „bei Eltern“, bleiben sie erhalten.
- **R29 Ereignisse ohne Verlust:** Fachliche Bedienereignisse (D2) und Flur-Bewegungsflanken kommen über einen **geordneten Ereignisweg** (Prisma: begrenzte Ereignisfolge mit Cursor, [#281](https://github.com/levtos/prisma/issues/281); Kaleido: Ereigniseingang ohne „neuester gewinnt“, [#11](https://github.com/levtos/kaleido/issues/11)). Im laufenden Betrieb werden alle noch gültigen Ereignisse ausgewertet; nach Neustart/Resync werden alte nicht nachgespielt. Gate vor der Bauphase Bedienung.
- **R30 Raum-Aus im Fachzustand:** Ein bestätigter Lichtwunsch für den Raum (D2) erzeugt die Überstimmung bzw. die Aus-Ausnahme **direkt im Luma-Fachzustand**, bevor der Sollzustand berechnet wird. Prismas Herkunft bleibt wahrheitsgemäß „automatisch“. Ein aktives Arbeitslicht schaltet den so ausgeschalteten Bereich nicht wieder ein.
- **R31 Bedienweg (D2):** Switch Manager übernimmt die Tasterbelegung. Luma verarbeitet die fachliche Wirkung (§5.4). Prisma liefert bestätigte Zustände für Arbeitslicht und Partytag. Auslösbare Funktionen (z. B. „Licht an“, „Arbeitslicht“) erscheinen als Knöpfe in Home Assistant über die gemeinsame Integration (Traber, künftig Orbis; Benni 27.12.) und laufen über den bestehenden Weg Prisma → Kaleido → Luma. Zur Form der Meldung siehe §12 (T1). Der temporäre Umschalter wirkt nur in Luma (R14). „Merken“ wird in der Luma-Oberfläche von Kaleido auch am iPhone und Tablet bedient. Es ändert denselben Katalogeintrag in Prisma (T26, E12). Zum technischen Weg siehe §12 (T5). Es entsteht keine zweite Speicherung.
- **R32 Simulationsrahmen:** Prisma ([#282](https://github.com/levtos/prisma/issues/282)) liefert: abwesend oder bei Eltern, Betriebstag und **Zeitpunkt des Dunkelwerdens** dieses Abends; der Rahmen schneidet das aufgezeichnete Ende nicht ab, spätestens endet er mit Beginn „Frühmorgen“ (nie morgens). Luma speichert Abendwahl und Zeitbezug für den laufenden Abend; Neustart oder späterer Einstieg wählen keinen neuen Abend.
- **R33 Cover:** eigener Teilvertrag in Prisma [#273](https://github.com/levtos/prisma/issues/273) (siehe E16). Platzhalter oder Logo zählen nicht als Cover; dann greift die Rückfallkette. Ein verspätetes Cover gilt nur für dieselbe Sitzung. Keine Bildbytes, Adressen oder Klartexttitel im Fachkern oder Journal. Gate vor der Bauphase Vorlage.
- **R34 Vorlage (B28, 28.12., zu B34 E2 und [Kaleido #14](https://github.com/levtos/kaleido/issues/14)):** Import und Verwaltung erfolgen in Luma (D1, ersetzt B34 E2). Unabhängig davon gelten lokaler, atomarer, validierter Import, Revisionen, Sicherung und Wiederherstellung sowie Aufbereitung außerhalb des Fachkerns. Der Fachkern erhält nur versionierte Farbfolgen. Die Konfiguration verweist auf Ordner-Revisionen. Bei geändertem Messbereich oder Geräteprofil neu berechnen (R18, R34 vom 15.12.).
- **R35:** siehe §9 Ausfall und S22.
- **R36 Laufende Überblendung:** Je Lampe und Ziel merkt sich Luma die laufende Ausführung (Zielgeneration, erwartetes Ende der Überblendung, Toleranz). Ein gleicher Wunsch während der Überblendung sendet nichts; ein neuer Wunsch darf ablösen. Erst nach dem Ende und mit frischem Ist wird über einen begrenzten Wiederholversuch entschieden. Nie gegen eine manuelle Ausnahme.
- **R37:** siehe §13 Nr. 2 (eine Erzeugerkennung, „Luma-Test“ nur intern).
- **R38 Gates je Bauphase (vorläufig, für den Umsetzungsplan):**

| Bauphase | Voraussetzung | Eigentümer |
|---|---|---|
| Gerüst | Plugin-Readiness [kaleido#11–#14](https://github.com/levtos/kaleido/issues/11) | Kaleido |
| Kernlicht | Tagesphase M9.2 [#266](https://github.com/levtos/prisma/issues/266); Raum dunkel [#275](https://github.com/levtos/prisma/issues/275); Lichtgruppen [#276](https://github.com/levtos/prisma/issues/276); Ist, Herkunft, Fähigkeiten **und K8-Bindung** (Steuerziel, Ist und Herkunft auf derselben Ressource, atomar beim Wechsel) [#277](https://github.com/levtos/prisma/issues/277) | Prisma, Kaleido (K8) |
| Bedienung | Ereignisweg [#281](https://github.com/levtos/prisma/issues/281) + Kaleido-Ereigniseingang (R29); Flur/Tür [#278](https://github.com/levtos/prisma/issues/278); Arbeitslicht/Homeoffice [#283](https://github.com/levtos/prisma/issues/283) mit fachlicher Übergabe (R31) | Prisma, Kaleido |
| Medien | pausiert [#279](https://github.com/levtos/prisma/issues/279); führendes Gerät, Sitzung, Titelschlüssel [#285](https://github.com/levtos/prisma/issues/285) | Prisma |
| Vorlage und Anlässe | Anlässe [#280](https://github.com/levtos/prisma/issues/280), Cover [#273](https://github.com/levtos/prisma/issues/273), Import und Verwaltung nach R34 | Prisma für Anlässe und Cover, Luma für Ordner (D1) |
| Screen Harmony | Geschützter Abruf, Bildbedarf und Farbeingang (§9, R21) | Verknüpfung in Prisma (V28), technischer Weg siehe §9 |
| Wecken, Simulation | Simulationsrahmen [#282](https://github.com/levtos/prisma/issues/282) | Prisma |

E12 gilt seit 26.12. wieder (Lichtwahl am Titel in Prisma), E13 ist kein Gate für Luma 1.0.

### 15.2 Runde 3 ([#71](https://github.com/levtos/benni_light_policy/issues/71), 15.12.2026)

- **R39 Bedienung (D2, R31):** Maßgeblich ist der bestätigte Modus. Ein alter Tastendruck darf einen beendeten Modus nicht wieder aktivieren. Für die Endbedingungen gelten §5.4 und §4.3. Luma interpretiert keine physischen Tasten.
- **R40 Schnelles Gehen wirkt bis zur Rückkehr:** Nach bestätigtem „Wohnung verlassen“ und 30 s Nachleuchten bleibt das reguläre Anwesenheitslicht gesperrt, bis Prisma eine **neuere** Rückkehr bestätigt (Ankunft oder Bewegung nach Türöffnung). Es zählt die zeitliche Reihenfolge der Beobachtungen; eine ältere Ankunftsmeldung überstimmt keinen neueren Weggang. Der Ortswert bleibt maßgeblich für manuelle Ausnahmen (R28) und den Simulationsrahmen.
- **R41 Ausnahmen mit Beobachtungsbezug:** Zu jeder gespeicherten manuellen Ausnahme merkt Luma die zugehörige Beobachtung (Zeit/Kennung aus E5) und die letzte Rücksetzgrenze (gegenläufiger Bedienwunsch, Sleep-Beginn, wirklich weg). Nur eine manuelle Beobachtung, die **nach** der Rücksetzgrenze liegt, erzeugt wieder eine Ausnahme; ein noch stehender alter Herkunftswert „manuell“ nicht. Rücksetzungen während eines Ausfalls nutzen den von Prisma bestätigten Übergangszeitpunkt; ohne Beleg wird nichts erfunden und die Herkunftssperre bleibt; dieselben Grenzen beenden den Schutz bei dauerhaft unklarer Herkunft (§5.4) (Prisma [#277](https://github.com/levtos/prisma/issues/277)).
- **R42 Mindestbrenndauer im Gate:** Prio 3 „Raum nicht dunkel → aus“ gilt erst nach Ablauf der 15 min. Die Frist beginnt mit dem **bestätigten** automatischen Einschalten (nicht mit dem Versand); Helligkeits- und Farbwechsel starten sie nicht neu. Ihr Ablauf ist ein Kaleido-Timer, also auch ohne neuen Sensorwert. Sie blockiert nur das luxbedingte Aus, nie Sleep, bewusstes Aus, Weggang oder Theater-Mode. Wird es vor Ablauf wieder dunkel, bleibt das Licht an.
- **R43 Bad:** siehe §5.7. E5/K8 und der Aktionskatalog tragen auch reine An/Aus-Lampen ohne Kelvin oder Helligkeit.
- **R44 Gates Schlaf und Anwesenheit:** Ergänzung zur Tabelle in §15.1:

| Bauphase | zusätzliche Prüfung vorhandener Verträge (G2, kein neues Issue nötig) |
|---|---|
| Kernlicht | E7 Anwesenheit inkl. „Wohnung verlassen“ ([#278](https://github.com/levtos/prisma/issues/278)) und Reihenfolge der Beobachtungen; E15 Private Time, Date und TV-Status für R13 (D2) |
| Bedienung | E6 Sleep-Beginn mit Zeitpunkt (Nachtweg, Hard-Off) |
| Wecken, Simulation | E6: bestätigtes Mapping der vier Schlafzustände, stabiler Beginn von Waking, Bedeutung des Bettschalters mit **Schlummer** abgestimmt; erst danach Weck-Logik. [#282](https://github.com/levtos/prisma/issues/282) allein genügt nicht. |

Der Soll-Ist-Abgleich über E5 wird nirgends als kausaler Wirkungsbeleg bezeichnet (E13 bleibt Plattformthema).

### Vorlagen ab 01.01.2027

Die vier Jahreszeiten und alle 17 Werksanlässe enthalten je fünf im Build erzeugte Bilder. Du kannst sie durchblättern, umsortieren und unter eigenem Namen kopieren. Die Freigabe zur Übernahme speichert die Raster auf demselben Weg wie einen Bilderimport. Bereits gespeicherte Zuordnungen einschließlich bewusst leerer Einträge und der eigenen Reihenfolge bleiben gültig.

### Ergänzung vom 01.01.2027 zu Dashboard und Diagnose

Kaleido und das Modul-Dashboard beziehen Lampenstand, Tagesphase und Lichtregel aus derselben Auswertung. Der Anteil eingeschalteter Lampen zählt nur erreichbare Lampen mit bekannter Rückmeldung. Für Phasen erscheint ein Beginn nur mit bestätigter Zeit. Einzelne Bildfarben erzeugen keine Ereignisse. Die MCP-Diagnose verknüpft freigegebene feste Regelsätze mit den betroffenen Sollwerten. Ordnernamen, Titel und dynamisch zusammengesetzte Meldungen bleiben außerhalb dieser Freigabe.

### Wiedergabe und private Medien ab 01.01.2027

Die Vorgabe, Klartexttitel grundsätzlich auszublenden, entfällt. Berechtigte Nutzer sehen auch bei Private Time und Date die verfügbare Wiedergabe. Der derzeitige Prisma-Vertrag liefert nur eine undurchsichtige Titelkennung. Sie ist kein Titel und darf nicht als solcher angezeigt werden. Für den Titeltext und für kurzlebig über Kaleido bereitgestellte Cover fehlt eine freigegebene Schnittstelle. MCP bekommt weder Titel noch Bilder.
