# Umsetzungsplan Luma

> **Stand:** 15.12.2026 · **Status:** Issues angelegt; Start mit L0.1 (Design) · Agent: Claude
> **Grundlage:** [Lastenheft Luma](lastenheft-luma.md) (Review [#71](https://github.com/levtos/benni_light_policy/issues/71) abgeschlossen, 44 Befunde bearbeitet, Abschlusskontrolle ChatGPT 15.12.), Kaleido-Lastenheft und -Entscheidungsakte, [Arbeitsregeln](https://github.com/levtos/control/blob/main/docs/workflow/working-rules.md).
> Dieser Plan ist **keine** Implementierungs- oder Live-Freigabe. Er legt Reihenfolge, Zuschnitt und Gates fest.

## 1. Grundsätze

1. **Betas in der Kette** (Lastenheft §13 Nr. 6, geändert 27.12.2026): Die offenen Pakete werden in [#34](https://github.com/levtos/luma/issues/34) am Stück gebaut und als Beta veröffentlicht, sobald sie im Alltag taugen. CI, Replay und der Durchlauf mit echtem Kaleido-Host (`tests/e2e`) prüfen jede Beta.
2. **G2 vor Fachlogik:** Jede Bauphase beginnt erst, wenn ihre Prisma- und Kaleido-Voraussetzungen (§3) nachweislich vorhanden sind. Fehlt eine, wird sie gemeldet, nicht umgangen.
3. **Codex baut, Claude prüft.** Ein Issue = ein Codex-Auftrag in einer frischen Sitzung. Claude schreibt die Issues, prüft die PRs und trägt Ergebnisse ein.
4. **Größe:** Luma ist ein großer Auftrag. Statt Design-PR und Go je Issue gilt: **ein** Design-PR in L0, danach baut jedes Issue als Paket (bauen → CI grün → mergen). Seit #34 gilt ein Go für die ganze Kette; die Betas stehen dort in der Tabelle.
5. **Codex-Budget schonen:** Issues sind eng geschnitten, nennen Dateien, Schnittstellen, Tests und Fertig-Bedingung. Analysen und Messungen macht Claude.
6. Jedes Issue nennt die verbindlichen Stellen im Lastenheft. Was dort entschieden ist, wird nicht neu diskutiert.

## 2. Repository und Grundgerüst (O8, technisch entschieden)

- Neues Repository **`levtos/luma`** (Kaleido-Plugin, eigenes Repo nach Kaleido-SDK-Doku).
- Python-Paket `kaleido_luma`, Plugin-ID `luma`, feste `producer_id` **`kaleido.luma`** (eine für alle Aktionen, auch Tests; R37).
- Lastenheft und dieser Plan liegen seit 15.12.2026 in `levtos/luma/docs/`; in `benni_light_policy` bleibt ein Verweis.
- `benni_light_policy` und `benni_scene_presets` bleiben unverändert bis zur Ablösung (Rückweg, §13 Nr. 6).

## 3. Voraussetzungen außerhalb von Luma (G2)

Diese Arbeiten liegen in Prisma bzw. Kaleido und sind **vor** der jeweiligen Bauphase fertig. Sie laufen in den dortigen Issues, nicht in Luma.

| Paket | Inhalt | Issues | gebraucht ab |
|---|---|---|---|
| **K-A** Kaleido Plugin-Readiness | SDK, Replay, Lifecycle, Konfiguration, Journal, Worker-Isolation | [kaleido#11–#14](https://github.com/levtos/kaleido/issues/11) | L0 |
| **K-B** Kaleido Ereigniseingang | Eingang ohne „neuester gewinnt“ für Taster und Bewegungsflanken | [kaleido#30](https://github.com/Levtos/kaleido/issues/30) | L2 |
| **K-C** Kaleido Asset-Pfad | Import, Revisionen, Sicherung von Bildordnern | [kaleido#31](https://github.com/Levtos/kaleido/issues/31) | L4 |
| **K-D** Kaleido Bildbedarf | Bildbedarf melden, Farbwerte als Eingang | [kaleido#32](https://github.com/Levtos/kaleido/issues/32) | L5 |
| **K-E** Kaleido Lichtbetrieb | Licht-Sendeweg mit Parametern, Bedienweg aus der Plugin-Ansicht, Freigabe nach unklarem Ausgang, viele und je Installation verschiedene Lampen (Benni 19.12.2026, [Design §11](design-luma.md)) | [kaleido#26](https://github.com/Levtos/kaleido/issues/26) | L1 |
| **K-F** Kaleido Fachdaten | eigene Fachtabellen, Journalmenge, Wechsel des Speicherstands (Benni 19.12.2026, [Design §11](design-luma.md)) | [kaleido#27](https://github.com/Levtos/kaleido/issues/27) | L3.2 |
| **P-A** Prisma Kernlicht | Tagesphase M9.2, Raum dunkel, Lichtgruppen, Ist/Herkunft/Fähigkeiten + K8, „Wohnung verlassen“ | [#266](https://github.com/levtos/prisma/issues/266), [#275](https://github.com/levtos/prisma/issues/275), [#276](https://github.com/levtos/prisma/issues/276), [#277](https://github.com/levtos/prisma/issues/277), [#278](https://github.com/levtos/prisma/issues/278) | L1 |
| **P-B** Prisma Bedienung | geordnete Tasterereignisse, Arbeitslicht/Homeoffice als Tasten | [#281](https://github.com/levtos/prisma/issues/281), [#283](https://github.com/levtos/prisma/issues/283) | L2 |
| **P-C** Prisma Medien | führendes Gerät (Fehler), Sitzung, Titelschlüssel, „pausiert“ | [#285](https://github.com/levtos/prisma/issues/285), [#279](https://github.com/levtos/prisma/issues/279) | L3 |
| **P-D** Prisma Gestaltung | Anlässe und Partytag, Cover-Teilvertrag | [#280](https://github.com/levtos/prisma/issues/280), [#273](https://github.com/levtos/prisma/issues/273) | L4 |
| **P-E** Prisma Bild vom TV | Einzelbild auf Anforderung inkl. Traber | [#274](https://github.com/levtos/prisma/issues/274) | L5 |
| **P-F** Prisma Schlaf und Simulation | Simulationsrahmen; E6-Mapping, Waking-Beginn, Bettschalter mit **Schlummer** abgestimmt | [#282](https://github.com/levtos/prisma/issues/282), E6-Prüfung | L6 |

Sammelstand: [Prisma#284](https://github.com/levtos/prisma/issues/284). Die Prisma-Pakete P-A bis P-F können als je ein Codex-Auftrag in Prisma laufen; P-A ist der dringendste.

**Reihenfolge über alle Repos:** K-A, P-A und K-E parallel → L0 → L1 · danach P-B/K-B → L2 · P-C → L3 (K-F vor L3.2) · P-D/K-C → L4 · P-E/K-D → L5 · P-F → L6 · L7. Prisma- und Kaleido-Pakete dürfen vorauslaufen; Luma wartet nur auf das jeweils nächste Gate.

## 4. Bauphasen und Issues

Jede Zeile ist ein Issue in `levtos/luma`. „Fertig“ heißt: PR gemergt, CI grün, Replay-Tests für die genannten Regeln vorhanden, Claude-Review eingetragen.

### L0 – Gerüst und Fundament
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L0.1](https://github.com/levtos/luma/issues/1)** Design-PR | Modulaufbau, Fachzustand, Datenmodell (Plugin-Schema in der Kaleido-Datenbank), Manifest-Entwurf, Teststrategie | §1, §8, §15 | Benni gibt Go |
| **[L0.2](https://github.com/levtos/luma/issues/2)** Gerüst | Repo, Paket, Manifest, CI, Konfigurationsschema, Migrationen, leere Auswertung, Replay-Rahmen | §7.4, §8 | Plugin lädt in Kaleido, Replay läuft |
| **[L0.3](https://github.com/levtos/luma/issues/3)** Qualitätsmatrix und Einrichtung | Qualitätsmatrix je Regel (O11, R12), Einrichtungsmodus ohne Logik/automatische Aktionen, Warum-Ansicht-Grundlage, neutraler Startwunsch | §3, §7.1, §13 Nr. 2, §15 R12 | Matrix als Datei + Tests; ohne Einrichtung kein Senden |

### L1 – Kernlicht
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L1.1](https://github.com/levtos/luma/issues/4)** Lichtwunsch und Gruppen | Lichtgruppen, Freigabe, Kelvin-Definitionen, Helligkeitsprofile je Detailphase, je Lampe ein Gewinner, Nudge | §4.4, §5.0, §5.1, §15 R4 | Replay: überlappende Gruppen, Phasenwechsel |
| **[L1.2](https://github.com/levtos/luma/issues/5)** Kette und Gates | Prioritätskette Grundstock: Sleep als Sperre mit einmaligem Hard-Off, Abwesend/Eltern/„Wohnung verlassen“ mit Nachleuchten, Raum dunkel mit 15-min-Mindestbrenndauer, Heimkommen, Endpunkt Tagesphase | §5.1, §5.2, §5.6 (ohne Simulation), §15 R1, R3, R28, R40, R42 | Replay der Alltagsfälle S1–S3, S5, S11–S16, S21 (S4/S6 mit L6.3) |
| **[L1.3](https://github.com/levtos/luma/issues/6)** Ausführung und manuelle Ausnahmen | Sendeweg, Soll-Ist, laufende Überblendung, begrenzte Wiederholung, manuelle Ausnahme mit Beobachtungsbezug und Rücksetzgrenze, Neustart ohne Nachholen | §6, §15 R36, R41 | Replay: Neustart, Gegentaste, Ausfall |
| **[L1.4](https://github.com/levtos/luma/issues/7)** Einmessen | Lampenbeitrag einmessen, Datensatz anzeigen/exportieren zur Übernahme in Prisma | §5.2, §7.1, §3 Rückgabe | Export-Format getestet, kein Schreibweg nach Prisma |

### L2 – Bedienung
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L2.1](https://github.com/levtos/luma/issues/8)** Raumtaster | an/aus kurz und lang, Überstimmung im Fachzustand, Ende bei aus/Sleep/Eltern/wirklich weg, Ereignisse ohne Verlust und ohne Nachspielen | §5.4, §15 R5, R11, R29, R30 | Replay: zwei schnelle Drücke, Neustart mit altem Ereignis |
| **[L2.2](https://github.com/levtos/luma/issues/9)** Modi | Arbeitslicht (Knopf, Taster lang), Homeoffice, Private Time/Date, Anruf | §5.1, §15 R2, R39 | Replay aller Endbedingungen |
| **[L2.3](https://github.com/levtos/luma/issues/10)** Flur und Bad | Flur Wach/Nacht, Auto-Off, Bad-Vergessensschutz als Obergrenze | §5.7, §15 R43 | Replay inkl. Neustart bei laufender Frist |

### L3 – Medien
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L3.1](https://github.com/levtos/luma/issues/11)** Medienregeln | führendes Gerät als einzige Medienwahrheit, Theater-Mode, Pause-Licht, Musik, PS5/Nintendo/TV/PC, Quellen-Standard und Titel | §5.1, §5.3, §15 R14, R15 | Replay: Titelwechsel, Pause, unbekanntes Gerät |
| **[L3.2](https://github.com/levtos/luma/issues/12)** Umschalter und Merken | Umschalter Theater-Mode ↔ Screen Harmony, „Merken“ je Titel, Oberfläche in Kaleido (iPhone-tauglich) | §5.1, §8, §15 R14 | Replay A→B→A, Sitzungswechsel |

### L4 – Gestaltung, Bildordner, Anlässe
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L4.1](https://github.com/levtos/luma/issues/13)** Farbkatalog und Profile | Katalog, Nuancen, Geräteprofile, Korrektur-Kaskade, Farbsperren (ΔE), Gerätefähigkeiten | §4.1, §4.2, §15 R19 | Tests inkl. D65-Fehler aus dem Bestand behoben |
| **[L4.2](https://github.com/levtos/luma/issues/14)** Bild-Rechenkette | Messbereiche (Rechtecke), Bild → Farbe je Lampe, direkte Ausgabe, Nuancen/Neutral, Übergänge | §4.3, §9 (ohne Live), §15 R20, R23 | Tests mit synthetischen Bildern |
| **[L4.3](https://github.com/levtos/luma/issues/15)** Bildordner und Anlässe | Ordner-Import über Asset-Pfad, Diashow, Rangliste der Anlässe, Party, Cover-Rückfall, Standard- und Notfallbild | §4.3, §15 R18, R33, R34 | Replay: Ordner kaputt, Platzhalter-Cover, Anlasswechsel |

### L5 – Screen Harmony live
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L5.1](https://github.com/levtos/luma/issues/16)** TV-Bild | Bildbedarf, Takt je Titel, Bildrand, Messbereiche je Titel, „Bild holen“, Frische und Ausfall (1×/2× schwarz) | §9, §15 R21, R22, R35 | Replay nach [#57](https://github.com/levtos/benni_light_policy/issues/57) §13 (ohne private Bilder) |
| **[L5.2](https://github.com/levtos/luma/issues/17)** PC-Bild | PC als Live-Quelle mit denselben Messbereichen, nur Farbwerte | §9 | Test mit synthetischer Quelle |

### L6 – Schlaf und Abwesenheit
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L6.1](https://github.com/levtos/luma/issues/18)** Nachtweg | Nachtweg als Zustandsfolge mit Bewegungsflanken | §5.4, §15 R6 | Replay inkl. fehlender Rückweg, Neustart |
| **[L6.2](https://github.com/levtos/luma/issues/19)** Wecken | Waking ohne Lux-Abhängigkeit (O4), Sonnenaufgangs-Ordner einmal bis Endbild, Übergang zu Awake | §5.5, §15 R7 | Replay inkl. Neustart mitten im Wecken |
| **[L6.3](https://github.com/levtos/luma/issues/20)** Anwesenheitssimulation | Aufzeichnung echter Abende, Auswahl, Nachspielen ab Dunkelwerden, Rückfall ohne Aufzeichnung | §5.6, §15 R16, R17, R32 | Replay: späterer Weggang, Neustart, Ankunft |

### L7 – Abschluss und Beta
| Issue | Inhalt | Lastenheft | Fertig, wenn … |
|---|---|---|---|
| **[L7.1](https://github.com/levtos/luma/issues/21)** Test- und Simulationsmodus | Farbtest, Live-Simulation jeder Regel, Kennzeichnung „Luma-Test“ | §7.2, §7.3, §13 Nr. 5, §15 R24 | jede Regel einmal auslösbar |
| **[L7.2](https://github.com/levtos/luma/issues/22)** Übernahme aus dem Bestand | Import nach Übernahmematrix, Regressionstests, bekannte Bestandsfehler behoben | §10, §13 Nr. 3, Nr. 7 | Matrix vollständig belegt |
| **[L7.3](https://github.com/levtos/luma/issues/23)** Beta und Rückweg | Runbook Umstieg und Rückweg (beide Alt-Integrationen deaktivieren, Sicherung), CHANGELOG, Beta-Release | §13 Nr. 6, §15 R26 | Beta installierbar; Rückweg trocken geprüft |

**Summe:** 23 Issues (L0: 3, L1: 4, L2: 3, L3: 2, L4: 3, L5: 2, L6: 3, L7: 3, davon ein Design-PR), angelegt am 15.12.2026 als [levtos/luma#1–#23](https://github.com/levtos/luma/issues).

## 5. Danach: Live-Test (Benni)

1. Nach [Umstieg und Rückweg](umstieg.md): Light Policy und Scene Presets deaktivieren (installiert lassen), Luma übernehmen lassen.
2. Alltag testen nach dem Alltagsdrehbuch (§14) und den Messaufträgen (O18–O20, O28, Stufentest Screen Harmony).
3. Fehlschlag: Luma entfernen, alte Integrationen aktivieren; **eine** Reparaturschleife, neuer Test.
4. Danach Release; höchstens zwei bis drei Korrekturpakete.

## 6. Offene Bau- und Abnahmeaufgaben (keine Lastenheft-Fragen)

O4 → L6.2 · O6 (PS5 liefert TV-Signal) → L3.1 · O11 → L0.3 · O18–O20, O28 → Live-Test · Capture-Dauerbetrieb → Live-Test · Ideen O12, O25 → nach Release.
