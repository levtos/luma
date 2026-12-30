# Luma · Abgleich mit dem Einstellungsregister

Die Nummern folgen §6 des UX-Lastenhefts. Licht, Farben, Medien, Zeiten und Lampen liegen unter Einstellungen. Die Einrichtung öffnet dieselben Seiten. D10 und die ergänzte Lichtwahl aus #56 gelten auch bei abweichenden älteren Beschreibungen.

Der Firefox-Test in `tests/e2e/test_browser.py` öffnet die Seiten per Tastatur, prüft Breite und Skriptfehler und dokumentiert sie in beiden Farbschemata. Er speichert exemplarisch Katalogstärke, Medienvorgabe, Morgenhelligkeit, Neutralwert, Ordnerwanderung, Abendende und Messwartezeit mit Neuladen. Hinzu kommen Konflikt, Warum, Umschalter und Modulbetrieb. Die Spalte Test nennt den zugehörigen Prüfbereich unter `tests/unit/test_<Name>.py`. Sie belegt keine Einzelabnahme jedes Bedienelements. Der Wechsel mit gespeicherten Werten steht in `tests/e2e/test_run_through.py`.

| Nr. | Bezug | Einstellung oder Handlung | Ort | Test | Einschränkung |
|---|---|---|---|---|---|
| 1 | §4.1 | Farbkatalog erweitern, Ausgangsfarben benennen/ersetzen und Farbwert wählen | Farben → Farbkatalog | palette47 | Neue Farben benennbar, Namen der Startfarben fest. |
| 2 | §4.1 | Automatische Nuancen erzeugen, Variantenstärke ausgewogen/dezent | Farben → Farbkatalog | palette47 | – |
| 3 | §4.1 | Automatische/handkorrigierte Nuance sehen, ändern, explizit neu erzeugen; bis zu 2 weitere aktivieren/deaktivieren | Farben → Farbkatalog | palette47 | – |
| 4 | §4.2 | Herstellerprofil anlegen, benennen, separat je Installation | Farben → Herstellerprofile | palette47 | – |
| 5 | §4.2; §7.1 | Herstellerprofil je vorhandener Farblampe auswählen/zuordnen | Lampen | colouring | – |
| 6 | §4.2; D6; T3 | Eigener Farbwert je Profil und Katalogfarbe/Nuance, übernehmen/zurücksetzen | Farben → Farbabgleich | testmode | – |
| 7 | §4.2; D6; T3 | Eigener Farbwert je Einzellampe und Farbe/Nuance, übernehmen/zurücksetzen | Farben → Farbabgleich | testmode | – |
| 8 | §4.2; R19 | Farbsperre je Profil und Katalogfarbe | Farben → Herstellerprofile | palette47 | – |
| 9 | R19 | Schwelle Farbabstand ΔE2000 (Start 10) | Farben → Herstellerprofile | palette47 | – |
| 10 | §4.3; T2/R34 | Unbegrenzt eigene Bildordner anlegen, ZIP/Bildstapel wählen, numerisch prüfen, atomar übernehmen; Name/Revision | Verwaltung → Bildordner | folders47 + check_import.py | – |
| 11 | §4.3 | Ordner-Bildwechselintervall, Überblendung, ein Bild fester Look, Schleifenlänge abgeleitet | Verwaltung → Bildordner | folders47 + check_import.py | Mitgelieferte Folgen haben feste Zeiten bis zum Austausch. |
| 12 | §4.3; R18 | Mitgelieferte Jahreszeitenordner und Standardbild ersetzen; eigene Ordner löschen mit Verwendungen/Bestätigung | Verwaltung → Bildordner | folders47 + check_import.py | – |
| 13 | §4.3 D5 O26 | Vorhandenen Anlass ergänzen, Bildordner pro Anlass, Rangliste verschieben | Licht → Anlässe | folders47 | – |
| 14 | §4.3 D5 | Jahreszeitvarianten, vorhandenen Ordner je Variante/Zeitraum (z. B. Kalenderwoche) wählen | Licht → Anlässe | folders47 | – |
| 15 | §4.4 | Benannte statische Kelvin-Definition, neuer Weißton, Start/Ziel des gerichteten Verlaufs, Dauer/Übergang, Pendeln mit Intervall | Farben → Weißtöne | wish | – |
| 16 | §4.4; §5.0–1 | Helligkeit, Kelvin-Definition und Freigabe je Hauptphase | Licht → Tagesphasen | wish | – |
| 17 | §4.4; §5.0–1 | Helligkeit, Kelvin-Definition und Freigabe je 12 Detailphasen (je Feld übernehmen/eigen) | Licht → Tagesphasen | wish | Namensgleiche Haupt- und Detailphase teilen den Schlüssel der benannten Vorlage. Eigene Kelvinwerte separat. |
| 18 | R12, G3 | „Wenn die Tagesphase fehlt“ beim ersten Start ohne gültige Phase. Weißton (4000 K) und Helligkeit (50 %), keine Ersatzphase | Licht → Neutrales Licht | wish | – |
| 19 | R13, D2 | Bias Light, Schalter aus der Liste wählen | Medien | media | – |
| 20 | R13, D2 | Bias Light, Zustand und Grund „Fernseher an“ / „Fernseher aus“, bei unbekanntem Zustand unverändert | Übersicht → Warum? / Betrieb | rules47 | – |
| 21 | §5.3 D4, R17 | „Gehört zum Wohnbereich“ je Gruppe für Theater-Mode, Screen Harmony, Pause-Licht und Ersatzabend | Licht → Lichtgruppen | wish | – |
| 22 | §5.1; R4 | Relative Helligkeitskorrektur je Lichtgruppe (Nudge) | Licht → Lichtgruppen | wish | – |
| 23 | §5.1; R4 | Reihenfolge bei gleichrangigen Gruppenüberschneidungen | Licht → Lichtgruppen | wish | – |
| 24 | §5.1; §5.4 D2 | Bewusstes Arbeitslicht: Lampen (Mehrfachauswahl) und vorgesehene Lichtwerte; kein Zeitlimit | Licht → Arbeitslicht und besondere Zeiten | wish | – |
| 25 | §5.1 Homeoffice | Automatisches Homeoffice: beteiligte Lampen (Mehrfachauswahl), vorgesehene Lichtwerte (5000 K Start) | Licht → Arbeitslicht und besondere Zeiten | wish | – |
| 26 | §5.1 Private Time/Date | Gemeinsame Lichtwerte und beteiligte Lampen/Gruppen der bestehenden Regel, optionale Ordnerwahl nur als Entwurf mit Vorgabe „Kein Ordner, Weiß der Tagesphase“ | Licht → Arbeitslicht und besondere Zeiten | wish | – |
| 27 | §5.2/R42 | Mindestbrenndauer ab bestätigt automatisch an (Start 15 min) | Zeiten | execution | – |
| 28 | §5.3 D4 | Beteiligte Gruppen für Theater und Immersiv je Gerät; eine gemeinsame Auswahl | Medien | media | – |
| 29 | §5.3 D4 | Titel-/Menüabweichung der beteiligten Gruppen, übernehmen/eigen | Medien | media | Titelgruppen über die bestätigte Wiedergabe. Menü ohne Titel übernimmt das Gerät. |
| 30 | §5.3 | Gemeinsame Haltefrist unbekannte Quelle/Wiedergabe (Start 5 min) | Medien | media | – |
| 31 | §5.3 | Pause-Licht Verzögerung (5 s), Verhältnis zur Phasenhelligkeit (20 %) | Medien | media | – |
| 32 | §5.1 R14 T5 | Temporärer Medien-Umschalter und „Merken“ (nur bewusste Titelwahl, einmalig in Prisma) | Übersicht → Warum? / Betrieb | rules47 | Merken gesperrt. Prisma ist nur lesbar. |
| 33 | §5.4 | Nachtweg-Lampen, Nachtlicht (Weißton, Helligkeit) | Licht → Nachtweg | night_and_waking | – |
| 34 | §5.4 R6 | Hinweg-Nachlauf, Rückweg-Zeit, keine Flurbewegung, Höchstdauer ohne Rückweg | Licht → Nachtweg | night_and_waking | – |
| 35 | §5.5 R7 | Wecklampen, CCT-Kelvin-Verlauf, RGB-Sonnenaufgang-Ordner | Licht → Wecken | night_and_waking | – |
| 36 | §5.5 R7 | Dauer der einmaligen RGB-Bildfolge und getrennte Helligkeitsrampe Start/Ziel/Dauer | Licht → Wecken | night_and_waking | – |
| 37 | §5.6 D7/D8 R17 | Sieben Wochentagsordner ansehen, einen geeigneten gleichnamigen Abend ersetzen/leeren (keine zusätzlichen Einstellungen pro Aufzeichnung) | Verwaltung → Anwesenheitssimulation | presence_sim | Ersetzen beim nächsten geeigneten Abend. Echter Wochenverlauf offen. |
| 38 | §5.6 R17 | Ende des Ersatzabends ±15 min (nur wenn keine Aufzeichnung) | Verwaltung → Anwesenheitssimulation | presence_sim | – |
| 39 | §5.7 | Lampen für Flur und Bad getrennt zuordnen, je eine Mehrfachauswahl aus vorhandenen Lampen | Licht → Flur und Bad | areas | – |
| 40 | §5.7 | Flur-Wach/Nacht Weißton und eigene Helligkeit | Licht → Flur und Bad | areas | – |
| 41 | §5.7 | Flur-Auto-Off (120 s) | Licht → Flur und Bad | areas | – |
| 42 | §5.7 R43 | Bad-Obergrenze ab bestätigt an (3600 s) | Licht → Flur und Bad | areas | – |
| 43 | §6 | Sanftes Einschalten, globale Ausschaltzeit (0 sofort), globale Wechselzeit bei bereits an | Zeiten | execution | – |
| 44 | §6 R3/R28 | Nachleuchten nach Verlassen (30 s) | Zeiten | execution | – |
| 45 | §6 R36 | Retry-Politik (editierbare erlaubte Wiederholung, begrenzt; konkrete fachlich unterstützte Werte erst nach Vertragsprüfung) | Zeiten | execution | – |
| 46 | §7.1 | Einrichtungsmodus beginnen/fortsetzen, Schritte prüfen, Abschluss nach gültigen Voraussetzungen | Verwaltung → Ersteinrichtung | core | Abschaltung früherer Steuerungen manuell bestätigen. |
| 47 | §7.1/R9/R10 | Einmessen (Lampen/Gruppen/Helligkeitsstufen, Ergebnis zur Übernahme in Prisma; kein Schreiben) | Ausprobieren → Einmessen | calibration_run | – |
| 48 | §7.2 | Geführte RGB-Farbe/Testlampen wählen, Teststart/Ende; Korrektur speichern am gleichen Ort | Farben → Farbabgleich | testmode | – |
| 49 | §7.2 | Gespeicherten Ordner und Testlampen wählen, Test starten/beenden | Ausprobieren → Ordner testen | testmode | – |
| 50 | §7.2 | Test-Auto-Ende ohne Änderung (60 min) | Ausprobieren → Simulation / Testende | testmode | – |
| 51 | §7.3 | Simulation Eingänge/Uhrzeit überschreiben, Szenario-Knopf Raum dunkel, Start/Ende, offline vs. live | Ausprobieren → Simulation / Testende | testmode | Nur bestätigter Live-Test. Offline-Replay ohne Schalten fehlt im Ereignisvertrag. |
| 52 | §7.3 | Simulation Auto-Ende (60 min) | Ausprobieren → Simulation / Testende | testmode | – |
| 53 | §7.4 §13.6 | Modul pausieren/Rückweg, bestätigt | Übersicht → Warum? / Betrieb | rules47 | – |
| 54 | §8 | Standard je Feld/Gruppe/Seite zurücksetzen, Unterschiede prüfen | Je Einstellungsseite → Änderungen prüfen | Browser | Einzelne Rücksetzungen vorhanden. Kein allgemeiner Reset auf allen Seiten. |
| 55 | §9 | Aufnahmetakt je Quelle und Titel (übernehmen/eigen) | Medien | media | Gesperrt. Bildfarben bietet hier keinen Takteingang. |
| 56 | §9 | Vier Bildränder je Titel, 1-cm-Schritte, 3 cm Start, 20 cm Grenze | Medien → Laufender Titel | framing47 | – |
| 57 | §9 | Fünf Rechtecke je Titel verschieben/größenanpassen und „Bild holen“ | Medien → Laufender Titel | framing47 | Rechtecke auf neutraler Fläche. Bild holen gesperrt, Einzelabruf fehlt. |
| 58 | §9 D1/D8 | Blickrichtung unabhängig je Bildschirm, vorhandene Farblampen den fünf festen Feldern oder Gesamtbild zuordnen (Mehrfachbelegung erlaubt) | Verwaltung → Blickrichtung | colouring | – |
| 59 | §9 B34 E3 | Mindestanteil Farbfamilie (8 %), Schwelle fast schwarzer Fläche (>98 %), fachlich einstellbare Schwellwerte aus §9, nicht technische Bildauflösung | Medien | media | Feste Analysegrenzen, kein Vertragsfeld. |
| 60 | §9 R22 R35 | Schwarzfrist (30 s) | Medien | media | – |
| 61 | §9 R23 | Großer Farbsprung (ca. 0,4 s), fachlich einstellbare Reaktion/Übergangswerte soweit im §9-Vertrag definiert, nie über Takt | Medien | media | – |
| 62 | §12 O19/O20 | Komfortmessung „zu dunkel / zu hell / passt“ und repräsentativer Sensorstandort: Prüf-/Messreihe, keine Lernregel; keine Sensorzuordnung in Luma | Ausprobieren → Einmessen | calibration_run | Komforturteil offen, kein Speicherfeld. |
| 63 | §3 E1–E16; §5.0; §8 V28 T4/T6 | Alle Vertrags-/Farbquellenverknüpfungen, logische Ressourcen, Qualitäts-/Frischebewertung, Gruppenzusammensetzung, Titelwahl und Geräte-Standard, Menüvererbung, Anlassdefinitionen inkl. Partytag/Datum, Medienführung, Schlaf, manuelle Herkunft | Kaleido → Verknüpfungen | Extern | In Kaleido und Prisma prüfen. |
| 64 | §5.2; §5.7; R8/R9 O18/O20 | Lux-Schwellen pro Messquelle, Glättung, 5 min hell, Außenrückfall je Jahreszeit, Flur-Schwelle, Einmessdatensatz übernehmen | Prisma, lesend unter Zeiten | Extern | Sensorparameter in Prisma, Richtwerte in Luma. |
| 65 | §5.4/§5.5 R31 | Tasterbelegung/Druckdauer, Bedeutung Bettschalter, physische Verkettung | Verwaltung → Raumtaster (Übergang) | rooms | Physische Taster extern. Zuordnung bis Orbis in Luma. |
| 66 | §1, §5.1–7, §6, §9, §15 | Regelprioritäten, Hard-Off, Reset-/Restore-/Unknown-Semantik, Quellen-/Qualitäts-Rückfall, keine Musik-Cover, Bias Light TV-Regel, Endbedingungen und Besitzgrenzen, Gruppensieger, 12 Phasen/5 Felder/7 Wochentage, kein Bildspeichern live | Übersicht → Warum? / Betrieb | rules47 | Feste Regeln, keine Einstellung. |
| 67 | §12 O24 | Stufenloses Auffüllen der Ziel-Helligkeit | Keine Einstellung | Extern | Spätere Funktion ohne Lichtregel. |
| 68 | §12 BELEG/Messreihe T1–T6; §13 | Qualitätsmatrix, Bildraster/Transport, Toleranzen, Prüf- und Release-Gates, echte Wirkungsbelege | Keine Einstellung | Extern | Technische Prüfung. Live-Abnahme offen. |
