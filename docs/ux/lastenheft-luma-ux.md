# Luma – UX-Lastenheft

**Entwurf zur Bildfreigabe durch Benni · 29.12.2026. Nur UX, kein Bauauftrag.**

Maßgeblich ist [das Luma-Lastenheft](../lastenheft-luma.md), Stand main `1a43561` (D1–D9), insbesondere §4–§9, §12 und die Präzisierungen in §15. Dieses Dokument legt ausschließlich Bedienung, Anordnung, Texte und Abnahme der Oberfläche fest; es entscheidet keine Lichtregel neu und ersetzt keinen Sollabschnitt. Der [Abgleich #44](https://github.com/Levtos/luma/issues/44) bezeichnet noch fehlende Bedienwege, nicht neue Fachregeln. [Kaleido UX](https://github.com/Levtos/kaleido/blob/main/docs/ux/README.md), [Prisma UX](https://github.com/Levtos/prisma/blob/main/docs/ux/lastenheft-prisma-ux.md), [ADR 0001](https://github.com/Levtos/control/blob/main/docs/adr/0001-ux-frontend-standard.md) liefern die gemeinsame Gestaltung.

**[Klickbare Skizze öffnen](mockups/index.html)** – bei GitHub „Download raw file“ wählen, lokal in Firefox öffnen. Die HTML-Datei läuft offline, ohne Home Assistant, Netz, echte Namen oder Bilddateien. Alle dargestellten Lampen, Hersteller, Titel, Farbverläufe und Zahlen außerhalb der ausdrücklich festgelegten Startwerte sind erfundene Beispiele. Das Sonnensymbol wechselt Hell und Dunkel; am Ende jeder Seite gibt es eine Prüfauswahl der Ansichten und Zustände. Diese Auswahl ist nur für die Skizze, nicht für das Produkt.

## 1. Leitbild und Grenzen

* Ein Mensch ohne Technikwissen soll das Licht selbst einrichten und verstehen. Kurze deutsche Sätze in Du-Form, aussagekräftige Namen, Auswahl aus vorhandenen Lampen, Gruppen, Anlässen, Bildschirmgeräten, Titeln und Ordnern. Eingeben musst du nur einen eigenen Namen, eine Zahl, einen Farbwert oder eine Datei. Keine Entitätskennungen, Vertragsschlüssel, JSON, IDs, rohe Meldungen oder technische Geräteklassen in der Alltagspflege.
* Luma zeigt **eine** eigene Navigation oben. Keine linke Luma-Leiste, keine zweite Reiterreihe, kein doppelter Einstellungen-Reiter des Hostsystems. Kaleido stellt die gemeinsame Hülle bereit, nicht eine zweite Luma-Konfiguration; diese Skizze zeigt nur den Luma-Inhalt. Poppy One, Systemschrift, Graphit/Hell/Dunkel aus dem Host, 4-px-Raster, 8/12-px-Radien, gemeinsame Knöpfe, Tabellen, Eingaben, Dialoge und Statuswörter. Keine Maskottchen.
* Firefox: gesamter Desktopbereich wird genutzt. iPhone/360 px: gleiche Funktionen, eine Spalte, kompakte Listen mit denselben wesentlichen Angaben, mindestens 44 × 44 px Tippflächen, kein horizontales Scrollen im Inhalt. Navigation bleibt eine Zeile; bei großer Schrift darf nur sie horizontal scrollen. Tastaturfokus sichtbar; klar lesbare Auswahl, Text plus Symbol, Farbe niemals allein als Signal. Messfelder haben außerdem Nummer und Namen. Vergrößerung nicht unterbinden.
* **Nur Luma-Einstellungen in Luma.** Vertragsverknüpfungen, Farbquellen auswählen, Kalenderdefinitionen, gemessene Dunkelheit/Glättung/Schwellen, Gruppenzusammensetzung und Wahrheiten pflegt Prisma. Die Verknüpfungsseite wird weder nachgebaut noch verlinkt als versteckter Editor. Luma zeigt den bereitgestellten Stand lesend und erklärt fehlende Grundlagen. Auch Tasterbelegung, Schlaftimer, Medien-Geräterangfolge und sonstige Besitzer bleiben außerhalb. Die Lichtwahl am Titel bleibt in Prisma einmal gespeichert (T26, T5), nur der bestätigte Umschalter mit „Merken“ in Luma ändert diesen selben Eintrag über den vereinbarten Weg. Kein zweiter Katalog, kein kopierter Titel-Modus.
* Einstellung und Laufzeitaktion unterscheiden: Änderungen zuerst sammeln, „Änderungen prüfen“ zeigt nur Unterschiede in Klartext mit Herkunft und ggf. betroffenen Lampen/Gruppen; „Jetzt speichern“ übernimmt. Zurück behält Eingaben, beim Verlassen ungesicherter Eingaben nachfragen. Fehlende, nicht verfügbare oder unbekannte Werte nicht durch Null ersetzen. Rücksetzen auf Standard auf der **besitzenden** Seite, mit Vorschau und Verwendungsfolgen; keine stillen Änderungen von Handkorrekturen. Test/Simulation, Modulwechsel, Dateilöschung und eine tatsächliche neue Aufzeichnung erfordern eine eindeutige eigene Bestätigung. Erfolgreich erst bei bestätigtem Ergebnis.
* Zahlen in Bildern, die nicht im Fachlastenheft festgelegt sind (z. B. Helligkeit in einer Beispielphase, Überblendzeit, Lichtfarbe), sind **keine neuen Werkseinstellungen**. G3 bleibt gültig. Ist ein Startwert im Hauptlastenheft nur Beispiel/Erprobungswert, wird er auch hier so behandelt. Technische Größen und Invarianten (12 Phasen, 5 Felder, 7 Wochentage, 32 × 18 Raster, Rechtecke, etc.) sind keine frei erfundenen Regler.

## 2. Navigation – Vorschlag zur Freigabe

| Reiter | Ziel | Seiten, auf die du von dort gelangst |
|---|---|---|
| **Übersicht** | Was tut mein Licht, und warum? | Lampenliste, Begründung je Lampe, aktueller Medienzustand, temporärer Umschalter/„Merken“, Modulsenden pausieren, Einrichtung fortsetzen |
| **Einstellungen** | Wie soll mein Licht reagieren? | Lampen · Licht · Farben · Medien · Zeiten |
| **Verwaltung** | Welche Bildordner, Blickrichtungen und Abendaufzeichnungen habe ich? | Bildordner, Blickrichtung, Anwesenheitssimulation, Ersteinrichtung |
| **Ausprobieren** | Funktion verstehen und prüfen | Farbtest (zum einzigen Farbabgleich), gespeicherten Ordner testen, Lampen einmessen, Simulation |

Der Einstieg „Einstellungen“ zeigt fünf normale Seitenkarten, keine Reiter in der Seite. Gleiches gilt für Verwaltung/Ausprobieren. Unterseiten haben einen sichtbaren Rückweg. Der aktive Reiter oben bleibt markiert. Jeder Einstellungswert hat **eine** besitzende Seite, Verweise öffnen sie, statt eine weitere Eingabemaske einzubauen. Der Einrichtungsassistent besucht diese Seiten in Reihenfolge, er kopiert sie nicht. Laufzeitstatus und lesende Zusammenfassung dürfen an anderer Stelle erscheinen, aber dort nicht erneut einstellbar sein.

**Grundriss:** PC: oben Luma-Name und die vier Reiter in einer Zeile; rechte Host-Darstellungswahl (nur in der Skizze). Darunter volle verfügbare Inhaltsbreite, je nach Aufgabe Kartenraster, Tabelle oder zwei Spalten. Handy: Name/Host-Darstellung, unmittelbar darunter dieselbe einzige Reiterreihe. Inhalt stapelt sich. Keine Fachnavigation am linken Rand. Dialoge auf dem PC zentriert; am Handy breite, senkrecht scrollbar, Abschluss bleibt erreichbar.

## 3. Seiten und Abläufe

Die Links wählen nach lokalem Öffnen der HTML-Datei direkt die Ansicht. Als Abnahme wird jeweils die Anordnung bei 1280/1920 und 360/390 CSS-Pixeln (iPhone-Breite) betrachtet; Hell/Dunkel und Tastatur gehören dazu.

### 3.1 Übersicht und „Warum?“

[Übersicht](mockups/index.html#overview) · §5, §8, §9, §15.

| PC | iPhone |
|---|---|
| Überschrift + bestätigter Zustand | Zustand und ggf. Hinweis oben |
| 3 Karten Tagesphase / Raum dunkel / Anlass | Dieselben drei Werte kompakt nacheinander |
| Medien gerade jetzt und Luma-Betrieb nebeneinander | Medienkarte, Luma-Betrieb |
| Lampentabelle: Lampe/Gruppe, An/Aus/geschützt, Helligkeit und Farbe/Weiß, Gewinnerregel, Öffnen | Je Lampe Name, Status, Helligkeit, Farbe und Grund in einer Zeile/Zeilengruppe; Antippen für „Warum?“ |

**Verhalten und Abnahme**

* Nicht nur „8 Lampen aktiv“: Für jede Lampe sind Name, Gruppe, Ist und Soll (bei Abweichung beide), Herkunft, Gültigkeit/Aktualität, konkrete Gewinnerregel und maßgebliche Werte verständlich. Beispiel: „Licht am Fenster aus – Theater-Mode. Fernseher spielt; Wohnbereich beteiligt.“ Arbeitslicht ist separat geschützt; Bias Light steht in einer eigenen Zeile mit Schalter, Zustand und Grund „Fernseher an“ oder „Fernseher aus“. Bei unbekanntem TV-Zustand bleibt der Schalter unverändert. Unklare Herkunft: „Wird vorerst nicht automatisch geändert“. Bei nicht erreichbarer Lampe: kein gefälschtes Aus.
* Bekommt eine Lampe im Immersiv-Modus ihr Licht aus dem Live-Bild, steht bei ihr „Farbe und Helligkeit aus dem Bild“. Bei fehlendem Bild und Rückfall nennt Luma den tatsächlichen Grund.
* „Warum?“ öffnet die konkrete Lampe, Gewinner und unmittelbaren Grund zuerst, darunter lesend die benannten Prisma-Angaben samt Wert, Qualität, Zeit, nicht wirksame höher priorisierte Regeln, gewählte Quelle / Rückfallstufe und erwartete Wirkung. Bei laufender Frist Restzeit und Anlass des Starts anzeigen; bei Abweichung/Fehler einen Satz mit nächstem Schritt. Bei Rückfall „Warum?“ benennt die tatsächlich geprüften Stufen, hält nie alte Bildfarben einer anderen Sitzung. Rollo unten kann erklären, ist aber keine eigene Regel. Kein technischer Feldname im Vordergrund. Diagnose nicht mit kausalem Wirkungsbeleg verwechseln.
* Aktuelle Medienkarte zeigt führende Quelle, Titel, wirksame Lichtwahl und Herkunft. Nur bei geeigneter bestätigter Wiedergabe Umschalten Theater-Mode ↔ Immersiv (Screen Harmony); bei Standard/Ordner führt der erste Druck zu Theater. „Nur für jetzt“, endet bei Geräte-/Titel-/Sitzungswechsel oder Wiedergabeende, Pause derselben Sitzung erhält. „Merken“ nur mit bestätigtem Titelschlüssel und bewusst gewählter **nicht** zurückgefallener Wahl, Vorschau vorher/nachher, schreibt denselben Prisma-Katalogwert; Geräte-Standard bleibt. Bei Musik allein kein Umschalter, keine Musik-Cover. Bei unbekannter Quelle kein Rückgriff auf nachrangige Quelle. Gerät-Standard immer in Prisma. (R14, R15, T5)
* Bei Sleep, Waking, bewusstem Raum-Aus, Flur/Bad, Arbeitslicht, Abwesenheit und manueller Ausnahme jeweils die echte entscheidende Regel und deren Endbedingungen anzeigen, nicht einfach den Medienstatus als Gewinner für alle Lampen. Bei Gruppenüberschneidung Gewinner je Lampe. Ankunft beendet Simulation sofort, kein Wiederherstellen. Der Nutzer sieht keine manuell ausgeführten physikalischen Tasterfunktionen in der Konfiguration.
* Modul pausieren: einmaliger Betriebsweg mit Bedeutung „Luma sendet nicht mehr; Rückweg erst nach vollständiger Hoheitsrückgabe“. Nicht einfach alte Steuerung parallel aktivieren. Status bestätigen, nicht aus der UI mutmaßen.

### 3.2 Erste Einrichtung

[Ersteinrichtung](mockups/index.html#setup) · §7.1, §13.2, R23/R34.

| PC | iPhone |
|---|---|
| Fortschritt mit Schritten links, bestätigte Voraussetzungen und Abschluss rechts | Fortschritt, eine klare nächste Aktion pro Schritt, Voraussetzungen vor Abschluss |

Zu Beginn: Automatik aus, keine selbsttätigen Befehle. Prüfe alte Light Policy und Scene Presets, Hoheit, verfügbare Eingänge und Fähigkeiten. Ist etwas nicht vorhanden, blockiert der betreffende Schritt mit Erklärung; es gibt **keine** Luma-eigene Vertragsverknüpfung. Erlaubte echte Test-/Einmessaktionen ausdrücklich starten, nur wenn alte Schreiber deaktiviert und Hoheit bestätigt.

1. Erkannte Lampen/Gruppen/Fähigkeiten ansehen. Lampen ohne Gruppe werden nicht automatisch gesteuert, Hinweis; nicht nach „Licht oder Schalter?“ fragen.
2. Herstellerprofile (frei anlegbar) erstellen, dann Lampen auf ihrer Lampenseite zuweisen. Profile erben Katalog.
3. Geführter Farbtest je Hersteller: Katalogfarben nacheinander wählen, Lampen wählen, Ziel/Vorher/Nachher vergleichen, korrigieren, speichern, weiter. Einzelkorrektur bei Bedarf. Test beenden (oder 60 min ohne Änderung); anschließend neu auswerten, nicht wiederherstellen.
4. Mitgelieferte Jahreszeitenordner und Standardbild ansehen, Tagesphasen und Freigaben überprüfen. Eigene Bildordner können danach jederzeit ergänzt werden.
5. Blickrichtung für jeden Bildschirm: Bildfelder zuordnen, unzugeordnete Lampe erhält Gesamtbild, Überblendfähigkeit prüfen.
6. Nachts Lampenbeitrag einmessen, mehrere Helligkeiten in Weiß. Datensatz anzeigen; manuelle Übernahme in Prisma.
7. Wirksame Geräte-Standards aus Prisma ansehen. Fehlende Auswahl sichtbar, normale Kette bis zur Auswahl; keine Kopie. Weitere Voraussetzungen aus §3/G2 bleiben prüfpflichtig.

„Schritt geprüft“ kehrt zur Liste zurück. Schritte öffnen dieselbe normale Seite (kein Assistenten-Zweitformular). Abschluss prüft Voraussetzungen und darf erst dann den Einrichtungsmodus beenden. Im Klickmodell kann die Folge durchgespielt werden, keine Verbindung, keine Hoheit, kein Live-Nachweis.

### 3.3 Einstellungen → Lampen und Licht

[Lampen](mockups/index.html#lamps) · [Lampendetail](mockups/index.html#lamp) · [Licht](mockups/index.html#light).

**Lampen:** Vorhandene Namen und Gruppen ansehen, kompakte Liste, Fähigkeiten automatisch erkannt (RGB, Weiß, an/aus, Kelvin-Grenzen, überblenden ja/nein), Erreichbarkeit/fehlende Gruppe sichtbar. Profile nur bei Farblampen aus Liste wählen; einzelne Korrektur öffnet dieselbe Farbabgleichseite im Geltungsbereich der einzelnen Lampe, dort wird sie gespeichert. Keine Gerätegruppe neu verknüpfen, keine Namen von Hand als technische Referenz eingeben. Installationen getrennt durch aktuellen Hostkontext; keine Korrektur kopieren.

**Licht** ist ein Einstieg mit Seitenkarten:

- [Tagesphasen](mockups/index.html#phases) / [Detailphase](mockups/index.html#phase). PC zwei Spalten mit vier Hauptphasen-Gruppen, Handy Gruppen nacheinander. **Alle zwölf**: Morgen – Frühmorgen, Morgen, Spätmorgen; Tag – Vormittag, Mittag, Nachmittag, später Nachmittag; Abend – früher Abend, Abend, Spätabend, frühe Nacht; Nacht – Nacht. In jeder Zeile Helligkeit in Prozent, Weißton (Name/Kelvin), freigegebene Gruppen und Herkunft. Hauptphasenvorgabe oben je Gruppe, Detail über „Ändern“; je Feld „Übernehmen“ oder eigene Einstellung. Bei Hauptphasenänderung im Produkt Vorschau aller betroffenen Detailphasen und eigener unveränderter Ausnahmen. Kelvin-Start 6500/5000/4000/2700 K; Helligkeitswerte gemäß Fachkonfiguration, keine erfundenen Werkseinstellungen. Freigabe ≠ an. Kein eigener Kalender oder astronomischer Regler, keine Anlass×Phase-Matrix. Frühmorgen erbt Morgen, frühe Nacht Abend. Unbekannte Phase: brennendes Licht nicht verändern; bei neuem Einschalten letzte gültige Phase, wenn keine vorhanden neutral 4000 K/50 % (R12).
- [Lichtgruppen](mockups/index.html#groups). Vorhandene Gruppen, relative Helligkeitskorrektur (Nudge) und Reihenfolge bei Gleichrang; Warnung bei überlappenden Gruppen, spezifischere gewinnt, genau ein Nudge je Lampe. Gruppenzusammensetzung lesend aus Prisma. „Gehört zum Wohnbereich“ je Gruppe bestimmt die Vorgabe für Theater-Mode, Screen Harmony, Pause-Licht und Ersatzabend. Eigene Gruppenfreigabe je Phase nur auf Tagesphasen.
- [Anlässe](mockups/index.html#occasions). Absteigende geordnete Liste aus bereitgestellten Anlässen, Ordner als Suche/Liste, fehlend „Nicht zugeordnet“. Verschieben mit hoch/runter (auch Tastatur; Drag nicht erforderlich), neue bereitgestellte Anlässe hinzufügen. Startreihenfolge einzelne Tage > besondere Zeiträume > vier Jahreszeiten. Reihenfolge **änderbar**; keine künstliche Begrenzung auf zwölf oder sechs Ordner. Partytag wie anderer Anlass; manuell/an konkretem Tag in Prisma definiert, keine doppelte Terminpflege. Jahreszeitvarianten am jeweiligen Anlass (z. B. je Kalenderwoche), kein Anlass unter einer Jahreszeit. Kein Szenen-/Paletteneditor. Rückfallkette fest, in Warum lesend: brauchbares Cover (Film/Serie/Spiel, kein Musik-Cover) → Anlass/Jahreszeit → editierbares Standardbild → festes Notfallbild. Jede Quelle je Auswertung höchstens einmal. Kein Stoppen bei fehlendem Ordner, Wohnung nicht dunkel lassen.
- [Arbeitslicht und besondere Zeiten](mockups/index.html#special). Getrennte Mehrfachauswahl vorhandener Lampen und konfigurierbare Werte für bewusstes Arbeitslicht, Homeoffice (automatisch bestätigter Zustand) und Private Time / Date (eine gemeinsame Wirkung). Bei Private Time / Date gilt „Kein Ordner, Weiß der Tagesphase“ als Vorgabe. Die optionale Ordnerwahl ist ein Entwurfsvorschlag außerhalb des Fachlastenhefts. Keine zusätzliche Wirkung für Besuch, Anruf oder „leise“, keine Tasterbelegung, kein Arbeitslicht-Zeitlimit. Raum-Aus, Sleep, bestätigtes Verlassen, Wechsel zu Eltern oder wirklich weg beenden Überstimmung nach §5.4. Arbeitslicht bleibt bei Medien geschützt.
- [Nachtweg](mockups/index.html#night). Lampen, sehr gedimmtes warmweißes Nachtlicht, Zeiten Hinweg (20 s), Rückweg (60 s, ggf. 90 s), keine erste Bewegung (3 min), kein Rückweg (30 min). Neue Flurbewegung zählt; aus beendet sofort. Kein Wachsignal, kein automatisches Verlängern des Timers (O12 nicht beschlossen). 
- [Wecken](mockups/index.html#wake). Wecklampen wählen, CCT-Weißtonverlauf und RGB-Sonnenaufgang-Ordner aus Liste; Dauer Bildfolge und Helligkeitsrampe getrennt (Start/Ziel in Prozent, bis 100 % erlaubt, kein Zwang). RGB-Ordner wird einmal gespielt, letztes Bild bis Ende Waking, Neustart weiter an erreichter Stelle. Waking ignoriert Raum dunkel, nur zuhause; Awake direkt normale Regel, niemals dazwischen Aus/Ein. 
- [Flur und Bad](mockups/index.html#hall). Flur und Bad erhalten je eine eigene Mehrfachauswahl aus vorhandenen Lampen. Flur Wach/Nacht je Weißton und Helligkeit, Auto-Off (120 s); eigene Raumhelligkeit lesend, Schwelle in Prisma (100 lx). Flur keine manuelle Ausnahme, spätere Zeit Einschalten/Ende Bewegung; nächste neue Flanke kann wieder einschalten. Bad reine An/Aus-Lampe, Vergessensschutz 3600 s ab bestätigt an (nie verlängern), wirklich weg früher aus, bei Ankunft aus lassen. Kein Bad-Szenen- oder Tastereditor.

PC: in den Detailseiten zwei thematische Spalten oder Karten; Handy je Gruppe ein Abschnitt, Speichern nach den Feldern. Kein horizontal scrollender Phasentisch.

### 3.4 Einstellungen → Farben

[Farben](mockups/index.html#colors) · [Farbkatalog](mockups/index.html#catalog) · [Farbdetail](mockups/index.html#color) · [Herstellerprofile](mockups/index.html#profiles) · [Farbabgleich](mockups/index.html#calibrate) · [Weißtöne](mockups/index.html#whites) · [Definition](mockups/index.html#white).

**Katalog:** zehn Startfarben im Farbkreis in nachvollziehbarer Reihenfolge (Rot, Orange, Gelb, Gelbgrün, Grün, Petrol, Blau, Indigo, Violett, Magenta). Bezeichnungen Hauptfarbe oder Brückenfarbe; gespeicherte Grundfarbe + drei automatische Nuancen, zwei optionale aktivierbare Nuancen. Eine Ebene. Kein festes Limit auf zehn Farben. Farbe ersetzen, nicht regulär löschen; Nuance deaktivieren, nicht löschen. Auswahl über Farbfeld mit Namen. Grundfarbe ändern zieht automatische Nuancen nach, handkorrigierte bleiben. Stärke ausgewogen/dezent, Vorschau beim ausdrücklichen Neuerzeugen. Keine Ähnlichkeitsautomatik. Werte sind Referenzen, keine Lichtmessung. Katalogfarben nicht als Bildfarben quantisieren.

**Farbabgleich je Hersteller / Einzellampe:** zuerst Installation (Hostkontext), Profil, Farbe und Nuance wählen, verfügbare Lampen aus Liste (mindestens eine), Test bewusst starten. Ziel (Katalog), Vorher (übernommene/aktuelle Korrektur) und Nachher (Vorschlag) nebeneinander. Echtvergleich am Leuchtmittel statt auf Bildschirmfarbe vertrauen. Farbwert anpassen – im Produkt farbbezogener XY-Wert/geeignete visuelle Auswahl, kein Helligkeitsregler je Farbe! Die Helligkeit der Regel bleibt sichtbar als Erklärung. Profil kann je Farbe sperren; Grenzwert Farbabstand als erweiterte Einstellung der Profile. Profilname/Hersteller und Zuordnung über vorhandene Lampen; keine Profilkopie bei neuer Lampe. Kaskade Standard → Profil → Einzellampe; Herkunft, eigene Abweichung und „Übernommenen Wert verwenden“. Profil-/Lampen-Korrektur auch bei Bildordner, Cover und Live (T3), stufenlos. Pro Profil geführtes Weiter zur nächsten Farbe/Nuance, Speichern vor Wechsel, Testende bewusst/automatisch. Optionaler Nuancenabgleich im jeweiligen Geltungsbereich nach §4.1/4.2 (manuelle Nuancen bleiben). Nur tatsächliche Farbkorrektur speichern, nicht den Testzustand. 
**Weißtöne:** 2700, 4000, 5000, 6500 K mitgeliefert, frei anlegbare benannte Definitionen: statisch (Wert), gerichteter Verlauf (Start/Ziel und Dauer/Übergang), Pendeln (Start/Ziel/Intervall/Übergang). Eine Definition je Anwendung aus Liste. Kelvin und Helligkeit getrennt; Lampengrenzen berücksichtigen, nicht blind Werte außerhalb Fähigkeit verwenden. Keine saisonalen Kelvin-Kopien.

PC: Katalog in Karten mit mehreren Farbfeldern; Farbabgleich links Auswahl, rechts drei Vergleichsfelder und Korrektur. Handy: Auswahl, Vergleich bleibt als beschriftete Dreiergruppe, dann Regler und Vorschau. Herstellerprofilseite ist die eine Heimat der Farbsperren; Lampenzuordnung bleibt auf Lampenseite. Ein Link vom Einrichtungsassistenten oder Ausprobieren öffnet denselben Abgleich.

### 3.5 Einstellungen → Medien und Zeiten

[Medien](mockups/index.html#media) · [je Titel](mockups/index.html#media-title) · [Zeiten](mockups/index.html#times).

**Bias Light** unter Medien hat eine einzige Schalterauswahl aus der bereitgestellten Liste, unabhängig von Quelle, Titel und Medienmodus.

**Medien:** Gerät aus bereitgestellter Liste, Geltungsbereich „Geräte-Vorgaben“ oder bestätigter Titel/Menü aus Liste. Wirksame Lichtwahl und Ursprung sind lesend. Der Geräte-Standard wird nur in der Prisma-Katalogpflege gesetzt; auch der Titel und das Menü erben dort. Luma pflegt hier die **Wirkung**: gemeinsamer Satz beteiligter Gruppen für Theater-Mode und Immersiv, zunächst nur Wohnbereich (technische Voreinstellung), weitere je Quelle/Titel möglich. Titel kann Gruppen und Takt vom Gerät übernehmen oder abweichen; kein zweites unabhängiges Set für Theater vs. Immersiv. Keine feste Lampenzahl. Die Titelwahl selbst ist hier nicht editierbar, Ausnahme „Merken“ in Übersicht (T5).

Screen Harmony: Je Titel gelten vier Randwerte in 1-cm-Schritten. Die Vorgabe ist 3 cm, die Obergrenze ist 20 cm. Luma speichert das Verhältnis zum ganzen Bild. Unter Verwaltung → Blickrichtung kannst du Zuschnitt und Messfelder am Live-Raster bearbeiten. Dort stellst du auch ein, welche Lampen welches Feld verwenden. Titel und Bilddaten bleiben aus dem Journal.
Allgemeine Medienfristen **einmal an dieser Seite**: unbekanntes führendes Gerät/Wiedergabezustand gleiche 5-Minuten-Haltefrist (keine neue Frist durch Wechsel oder Neustart), Pause 5 s / 20 % der Phasenhelligkeit, Schwarz 30 s. Pause nur Awake und Theater-Mode, in Pre-Sleep verwerfen, kein Schlaf-Timer-Reset. Erweiterte Farbauswertung: 8 % Mindestfläche, fast schwarz >98 %, großer Sprung ca. 0,4 s; die anderen Toleranzen/Frischewerte nach §9/R19/R22 als fachlich einstellbare Startwerte sofern im Vertrag definiert, keine technische Grenze oder zweite Erfassung erfinden. Übergang höchstens Takt, Lampen ohne Überblendung direkt. Schwarzfrist erste schwarze Meldung, hält nur Farben derselben Wiedergabe, brauchbares Bild setzt zurück; bei Fehler/fehlend/veraltet höchstens bis zum nächsten regulären Versuch; neuer Titel/Sitzung/Quelle, Neustart oder Widerruf verwirft Farben. Kein Schwarz senden. Kein zusätzlicher Hardwaremodus, kein virtuelles Ambilight. 
**Zeiten:** globale An-, Aus- und Wechselzeit, Luma-Mindestbrenndauer 15 min ab bestätigtem Einschalten (nur luxbedingtes Aus), Nachleuchten 30 s beim bestätigten Verlassen und konfigurierbare Retry-Politik (kein Retry bei unbekanntem Ausgang, nie gegen Handbedienung). Testende nach 60 min Inaktivität, Simulation 60 min; beide verschiedene Timer. Ersatzabend-Ende als Uhrzeit (Startwert 01:00) mit Streuung ±15 min im Geltungsbereich der Anwesenheitssimulation, hier einmal gepflegt. Alle an ihren konkreten Besitzstellen: Ordnerintervall/Überblendung am Ordner; Nachtweg-/Weck-/Flur-/Bad-/Medienzeiten an ihren jeweiligen Seiten. Keine Spiegelung in Zeiten. Prisma-Luxwerte und Glättung lediglich lesend: 40/90 lx, fünf Minuten hell, Außenrückfall 300/500 Winter, 350/500 Übergang, 400/550 Sommer sowie Flur 100 lx; Prisma verwaltet Parameter je Sensor. Komfortmessreihe O19/O20, keine Lernregel oder stufenlose Auffüllfunktion (O24 später, nicht eingebaut).

PC: Medien oben Auswahl und Herkunft, links Gruppen rechts Screen Harmony, titelbezogene Bildfelder darunter. Auf dem Handy stehen sie untereinander. Geräte- und Titelwechsel mit ungespeicherten Werten fragen nach. Unter Medien stellst du die kleinste Helligkeit ein und kannst „Immersiv auch bei Helligkeit (zum Testen)“ einschalten. Die Übersicht zeigt, wenn der Test an ist.

„Warum?“ zeigt „Draußen ist es noch hell“ oder wie lange es schon dunkel ist und ab wann das Licht angeht. Fehlt der Wert für draußen, erklärt die Einrichtung, dass Luma den Raum nutzt. In Kaleido kannst du unter Verknüpfungen „Dunkelheit draußen“ zuordnen.

### 3.6 Verwaltung → Bildordner, Blickrichtung, Anwesenheitssimulation

[Verwaltung](mockups/index.html#manage) · [Bildordner](mockups/index.html#folders) · [Ordnerdetail](mockups/index.html#folder) · [ZIP-Import](mockups/index.html#import).

**Bildordner:** PC Kartenraster mit Name, Miniatur der aufbereiteten Farbe, Bildzahl, fester Look/Schleifenlänge und geschützt/eigen. iPhone zwei Karten je Zeile, Detail einspaltig. Durchsuchen zur Auswahl von ZIP **oder** Bildstapel. Name eines neuen Ordners frei; vorhandener Ordner beim Ersetzen aus der Liste. Drei Schritte:
1. Dateien wählen – ZIP/Bilder, keine Aufforderung zu fest eingebundenem Verzeichnis. Ein Video könnte vorher in Bilder zerlegt werden (keine Videowiedergabe, kein Pflicht-Videoeditor).
2. Prüfen – numerische Reihenfolge 1, 2, 3 …, Anzahl, Vorschau der Farbraster, Fehler verständlich nennen. Alle Dateien gültig oder kein Import. Browserprüfung Firefox der Punktwerte nach T2. Nur Raster, Reihenfolge, Zeiten gespeichert, keine Originalbilder. Alte gültige Version bleibt bis zur erfolgreichen Übernahme. Kein Limit von sechs Ordnern.
3. Ordner übernehmen – Name und gespeicherten Stand bestätigen. „Anlass zuordnen“ wählt bereitgestellten Anlass und führt zur einzigen Anlässe-Einstellung mit vorbereiteter Änderung/Vorschau; dort speichern. Das ist keine zweite dauerhafte Eingabestelle. Nach Erfolg Ordner öffnen oder gespeicherten Ordner testen. 
Ordnerdetail: Reihenfolge, Intervall, Überblendung und Schalter „Farben wandern“ (ab Werk aus) einstellen; Dauer N × Intervall, mit „Farben wandern“ N × Intervall × Zahl der Felder, 1 Bild ohne Wandern = fester Look. Überblendung nicht länger als Takt, auch letztes → erstes; Geräte ohne Übergang wechseln direkt. Eigene Ordner löschbar nach Bestätigung mit allen Verwendungen (Anlass, Variante, Wahl/Titel, Wecken etc.), nicht ersetztes mitgeliefertes Jahreszeit-/Standardbild; Standardbild austauschen erlaubt. Notfallbild eingebaut, nicht editierbar. Der Klickentwurf verwendet eine simulierte ZIP-Datei und einen simulierten Fehlerstapel; keine tatsächliche Browser-Dateiübernahme/ZIP-Dekompression.

[Blickrichtung](mockups/index.html#direction) · §9, D1/D8, S34. Wähle Fernseher oder Monitor. Das Live-Raster liegt hinter fünf Feldern: **1 vorn oben, 2 rechts vorn, 3 rechts hinten, 4 hinten unten, 5 links**. Die Ansicht zeigt, wie alt das Bild ist oder warum es fehlt. Das Raster bleibt nur so lange in der Ansicht, wie es gebraucht wird. Die Ansicht fragt nur nach Bildern, solange die Seite sichtbar ist.

Zieh den Bildrand und das gewählte Feld mit Maus oder Finger. Dieselben Werte kannst du mit Pfeiltasten an den Griffen oder in Zentimetern ändern. Die Vorschau zeigt je Feld und fürs ganze Bild die Farbe dieses Rasters, die Helligkeit und die zugeordneten Lampen. Beim Schauen glättet Luma den Wechsel. Lampen können eigene Korrekturen haben. Der Entwurf wirkt erst nach dem Speichern auf die Lampen. „Auf Vorgabe zurücksetzen“ übernimmt die Standardwerte des Geräts oder beim laufenden Titel dessen Geräte-Vorgaben. Bereits gespeicherte Einstellungen gelten weiter.

Ein Diagramm von oben zeigt die Plätze aus Sicht des Sitzplatzes. Je vorhandene Farblampe wählst du ein Feld oder das ganze Bild. Mehrere Lampen dürfen dasselbe Feld nutzen und erhalten vor Korrekturen dieselbe Farbe. Bei einem gegenüberliegenden Monitor bleibt die Nummerierung aus Sicht des Sitzplatzes. Auf einem großen Bildschirm stehen Bild und Vorschau nebeneinander, auf einem Handy untereinander.

[Anwesenheitssimulation](mockups/index.html#evenings) · [Abenddetail](mockups/index.html#evening) · §5.6, R16–R17, R32, D7/D8.
* Genau sieben benannte Wochentagsordner als Wochenraster, Montag bis Sonntag. Status „Gespeichert“ mit Datum, Dauer und Farbmuster oder „Wartet auf passenden Abend“. PC Karten nebeneinander, Handy zwei pro Zeile. Keine zufällige Reihenfolge, kein Zyklus mit 14 Abenden. Wiederholt die Woche, **nicht** denselben Abend als Schleife. Maßgeblicher Tag ist Beginn des Abends, relativ zum Dunkelwerden, nicht Uhrzeit; Ende gemäß aufgezeichnetem Abend, spätestens Frühmorgen. Abwesenheit/bei Eltern × dunkel × Zeitfenster; Ankunft beendet sofort. Neustart steigt an aktueller Stelle ein.
* Detail: aufgezeichnete Lichtwechsel und Ein/Ausschaltzeiten je Lampe als Zeitlinie relativ zum Dunkelwerden, Farbbilder aus Lichtdaten, keine tatsächlichen Bildschirmfotos, Video oder Originalbilder. Kein frei erfundener gleichmäßiger Bildtakt und keine Obergrenze von 40 Wechseln. Vollständige Folge im Produkt scrollbar/aufklappbar, tatsächliche Dauer. 
* Ersetzen: nur durch einen neuen geeigneten Abend desselben Wochentags. Vorher/Danach und Eignung zeigen, bisheriger Abend bleibt bis gültige Übernahme. Kein beliebiger Import, kein Historienarchiv. Ohne verfügbaren geeigneten Abend keine Ersetzung melden. Alternativ bewusst **leeren**; leerer Tag übernimmt nächsten geeigneten Abend dieses Wochentags automatisch. Keine Abende mit Theater-Mode, Test, Einmessen, Simulation oder Ausfall; nur echten Abend mit gültigem Ist und Farblicht. Fehlender Tag: nächstliegender gefüllter (Tie-Break nicht neu entscheiden), sonst Ersatzabend Tagesphasenlicht Wohnbereich ab dunkel bis zur eingestellten Uhrzeit (Startwert 01:00) ±15 min. Vertrag unklar → laufenden Abend höchstens bis Zeitfensterende fortsetzen, keinen neuen starten; Anwesenheit unklar → letzten gültigen Kontext. Helligkeit bleibt Tagesphase. 
* Klickmodell verwendet sieben erfundene Abende und einen nachvollziehbaren erfundenen Kandidaten. Kein realer Replay, kein Produkt-Speichervorgang.

### 3.7 Ausprobieren

[Ausprobieren](mockups/index.html#try) · [Ordner testen](mockups/index.html#test) · [Einmessen](mockups/index.html#measure) · [Simulation](mockups/index.html#simulate), §7.
 
Test: vorhandene Lampen/gespeicherten Ordner wählen oder auf Farbabgleich (einziger Editor) wechseln. Statusbanner „Test läuft“, getestete Lampen aus Automatik; nur bei ausdrücklichem Start/Hoheit; 60 min ohne Änderung, Ende-Knopf; danach echte Neuauswertung, keine Wiederherstellung. Keine Vorschau-Actuation eines ungespeicherten Ordners.
Einmessen: nachts Auswahl Lampen/Gruppen, Helligkeitsstufen in Weiß, nacheinander starten, Störung/fehlendes Ergebnis kennzeichnen, Messwerte ansehen, Benni übernimmt in Prisma. Keine eigenen Sensorbindungen, kein automatisches Schreiben. Beispiel 10/30/60/100 % illustriert mehrere Stufen, kein neuer Stufenvertrag.
Simulation: sämtliche zwölf Phasen, Uhrzeit optional, Schlafzustand, Anwesenheit, Medien, Raum dunkel erzwingen und fachlicher Raumlichtwunsch; nur definierte Eingänge überschreiben. Offline-Simulation/Replay ohne echte Lampen getrennt von ausdrücklich bestätigtem Live-Test. Banner, Ende-Knopf, nach 60 min, Neustart oder Fehler beendet; Kopie des Zustands, echter Zustand/Fristen unangetastet, nichts nach Prisma, im Journal als simuliert. Ende → echte Neuauswertung, keine Wiederherstellung. Test-/Simulationsfrage unterscheidet Anwesenheitssimulation (echte Abwesenheitsregel) deutlich. PC Auswahl/Ergebnis zweispaltig, Handy Auswahl vor Ergebnis; Auslösen nie beim Öffnen.

## 4. Zustände, Speicher- und Freigabeverhalten

| Zustand | Anzeige / nächster Schritt |
|---|---|
| Lädt | „Lampen werden geladen“; keine leeren Ergebnisse vortäuschen, keine schreibende Aktion. |
| Bereit | Confirmed Stand; Speichern nach geprüfter Differenz. |
| Leer | Grund nennen, z. B. keine Lampen bereit / kein Wochentagsabend; sinnvoller Einstieg. |
| Veraltet | Zeitpunkt des letzten bestätigten Stands, „Stand veraltet“; keine unbekannten neuen Aktionen. |
| Eingeschränkt | Betroffene Lampe/Quelle benennen, übrige gültige Angaben bleiben. |
| Nicht verfügbar | Fehlende Eigenschaft/Eingang, nicht als Null/Aus werten. |
| Verbindet / Offline | Letzter bekannter Stand mit Kennzeichnung, Schreibaktionen nur nach erneut bestätigtem Stand. |
| Fehler | Ein Satz und nächster Schritt, ggf. „Erneut versuchen“. Nie Erfolg melden, wenn Ausgang unbekannt. |
| Gesperrt | Hoheit, fehlende Berechtigung, alte Steuerung, Einrichtungsmodus oder Versionskonflikt verständlich nennen. Kein Umgehen. |

Vorschau darf bei Vererbung auch geänderte effektive Werte der betroffenen Lampen/Phasen nennen, nie sämtliche Rohfelder. Bei fehlender gültiger Quelle folgt die fachliche Rückfallkette; niemand muss „Notfallbild“ im laufenden Betrieb konfigurieren. Fehler/Timeout am Speichern: keine blinde Wiederholung, vorher letzten bestätigten Stand abfragen (R22/R36, §6). Nach Neustart keine alten Befehle nachspielen; gespeicherte Ausnahmen, Fristen und Abendwahl bleiben nach Lastenheft maßgeblich. Technische und fachliche Abnahmen getrennt (§13). Der HTML-Entwurf simuliert nur lokale Beispieländerungen in der Browser-Sitzung, keine vollständige Regelberechnung, Speicherung, reale Bildschirmaufnahme, Einmessung oder Autorisierungsprüfung. 

## 5. Prüfregister – Klickwege

| Prüfung | Weg (in der lokal geöffneten Datei) | Erwartung |
|---|---|---|
| Einrichten | [Einrichtung](mockups/index.html#setup) → Schritt öffnen → geprüft → weiter → Abschluss | Besucht Originalseiten, Warnung „Automatik aus“ bis Abschluss |
| 12 Phasen | [Tagesphasen](mockups/index.html#phases) → Hauptphase → Detail → übernehmen/eigener Wert → Vorschau | 3–4–4–1, frühe Nacht ist Abend, keine Phasen doppelt |
| ZIP und Anlass | [Import](mockups/index.html#import) → Beispiel-ZIP → Prüfung → übernehmen → Anlass zuordnen | Numerische Bilder, Fehlerstapel hält alten Stand; Zuordnung nur auf Anlässe-Seite |
| Hersteller | [Profile](mockups/index.html#profiles) → Abgleich → Farbe/Nuance → Test → Farbwert → Vorschau | Ziel/Vorher/Nachher, Herkunft, Helligkeit unverändert, Testende |
| Fünf Felder | [Blickrichtung](mockups/index.html#direction) → Fernseher → Feld wählen → speichern → Monitor | Felder 1–5, mehrfach verwendbar, gesonderte Blickrichtung |
| Medien | [Medien](mockups/index.html#media) → Gerät → Gruppe → Titel → Takt/Rand/Messfeld → Bild holen | Eine gemeinsame Gruppenauswahl; Titelwahl lesend, „Merken“ nur Übersicht |
| Wochentage | [Abende](mockups/index.html#evenings) → Montag → ersetzen/leeren | Sieben, korrekte Zuordnung, Zeitlinie, Rückfall, kein beliebiger Import |
| Warum? | [Übersicht](mockups/index.html#overview) → Lampe öffnen | Gewinner, Wert und Herkunft; Medien wechseln, Arbeitslicht bleibt |
| Sonderlicht und Zeiten | [Licht](mockups/index.html#light) bzw. [Zeiten](mockups/index.html#times) | Einmalige Einstellungsorte mit Prüf-/Speicherweg |
| Test und Simulation | [Ausprobieren](mockups/index.html#try) → Test/Messung/Simulation | Bewusster Start/Ende, Offline-Kennzeichnung, keine alte Wiederherstellung |
| Zustände | Prüfauswahl unter der Skizze | Lade-, Leer-, Stör-, Sperrzustände explizit |

## 6. Vollständiges Einstellungsregister

Die Tabelle ist der **einzige Index der Einstellungsorte**. Eine Zeile kann mehrere zusammengehörende Felder derselben Seite enthalten. „Lesend/extern“ und „feste Regel/Prüfung“ sind bewusst keine Einstellung in Luma. Dadurch werden auch §3, G3 und die Grenzfälle aus §12/§15 erfasst. Kein Wert erhält eine zusätzliche Eingabestelle im Assistenten, in der Übersicht oder im Host. Die in der Skizze beispielhaft eingezeichneten Werte sind von tatsächlichen Start-/Bestandswerten zu unterscheiden.

| Sollstelle | Einstellbare Sache / Bedienhandlung | Einziger Ort |
|---|---|---|
| §4.1 | Farbkatalog erweitern, Ausgangsfarben benennen/ersetzen und Farbwert wählen | Einstellungen → Farben → Farbkatalog/Farbdetail |
| §4.1 | Automatische Nuancen erzeugen, Variantenstärke ausgewogen/dezent | Einstellungen → Farben → Farbkatalog |
| §4.1 | Automatische/handkorrigierte Nuance sehen, ändern, explizit neu erzeugen; bis zu 2 weitere aktivieren/deaktivieren | Einstellungen → Farben → Farbdetail |
| §4.2 | Herstellerprofil anlegen, benennen, separat je Installation | Einstellungen → Farben → Herstellerprofile |
| §4.2; §7.1 | Herstellerprofil je vorhandener Farblampe auswählen/zuordnen | Einstellungen → Lampen → Lampendetail |
| §4.2; D6; T3 | Eigener Farbwert je Profil und Katalogfarbe/Nuance, übernehmen/zurücksetzen | Einstellungen → Farben → Farbabgleich (Profil) |
| §4.2; D6; T3 | Eigener Farbwert je Einzellampe und Farbe/Nuance, übernehmen/zurücksetzen | Einstellungen → Farben → Farbabgleich (Einzellampe; vom Lampendetail aufgerufen) |
| §4.2; R19 | Farbsperre je Profil und Katalogfarbe | Einstellungen → Farben → Farbabgleich (Profil) |
| R19 | Schwelle Farbabstand ΔE2000 (Start 10) | Einstellungen → Farben → Herstellerprofile |
| §4.3; T2/R34 | Unbegrenzt eigene Bildordner anlegen, ZIP/Bildstapel wählen, numerisch prüfen, atomar übernehmen; Name/Revision | Verwaltung → Bildordner → Anlegen/Ersetzen |
| §4.3 | Ordner-Bildwechselintervall, Überblendung, ein Bild fester Look, Schleifenlänge abgeleitet | Verwaltung → Bildordner → Ordnerdetail |
| §4.3; R18 | Mitgelieferte Jahreszeitenordner und Standardbild ersetzen; eigene Ordner löschen mit Verwendungen/Bestätigung | Verwaltung → Bildordner → Ordnerdetail/Ersetzen |
| §4.3 D5 O26 | Vorhandenen Anlass ergänzen, Bildordner pro Anlass, Rangliste verschieben | Einstellungen → Licht → Anlässe |
| §4.3 D5 | Jahreszeitvarianten, vorhandenen Ordner je Variante/Zeitraum (z. B. Kalenderwoche) wählen | Einstellungen → Licht → Anlässe |
| §4.4 | Benannte statische Kelvin-Definition, neuer Weißton, Start/Ziel des gerichteten Verlaufs, Dauer/Übergang, Pendeln mit Intervall | Einstellungen → Farben → Weißtöne/Definition |
| §4.4; §5.0–1 | Helligkeit, Kelvin-Definition und Freigabe je Hauptphase | Einstellungen → Licht → Tagesphasen → Hauptphase |
| §4.4; §5.0–1 | Helligkeit, Kelvin-Definition und Freigabe je 12 Detailphasen (je Feld übernehmen/eigen) | Einstellungen → Licht → Tagesphasen → Detailphase |
| R12, G3 | „Wenn die Tagesphase fehlt“ beim ersten Start ohne gültige Phase. Weißton (4000 K) und Helligkeit (50 %), keine Ersatzphase | Einstellungen → Licht → Tagesphasen |
| R13, D2 | Bias Light, Schalter aus der Liste wählen | Einstellungen → Medien → Bias Light |
| R13, D2 | Bias Light, Zustand und Grund „Fernseher an“ / „Fernseher aus“, bei unbekanntem Zustand unverändert | Übersicht → Medien gerade jetzt (lesend) |
| §5.3 D4, R17 | „Gehört zum Wohnbereich“ je Gruppe für Theater-Mode, Screen Harmony, Pause-Licht und Ersatzabend | Einstellungen → Licht → Lichtgruppen |
| §5.1; R4 | Relative Helligkeitskorrektur je Lichtgruppe (Nudge) | Einstellungen → Licht → Lichtgruppen |
| §5.1; R4 | Reihenfolge bei gleichrangigen Gruppenüberschneidungen | Einstellungen → Licht → Lichtgruppen |
| §5.1; §5.4 D2 | Bewusstes Arbeitslicht: Lampen (Mehrfachauswahl) und vorgesehene Lichtwerte; kein Zeitlimit | Einstellungen → Licht → Arbeitslicht und besondere Zeiten |
| §5.1 Homeoffice | Automatisches Homeoffice: beteiligte Lampen (Mehrfachauswahl), vorgesehene Lichtwerte (5000 K Start) | Einstellungen → Licht → Arbeitslicht und besondere Zeiten |
| §5.1 Private Time/Date | Gemeinsame Lichtwerte und beteiligte Lampen/Gruppen der bestehenden Regel, optionale Ordnerwahl nur als Entwurf mit Vorgabe „Kein Ordner, Weiß der Tagesphase“ | Einstellungen → Licht → Arbeitslicht und besondere Zeiten |
| §5.2/R42 | Mindestbrenndauer ab bestätigt automatisch an (Start 15 min) | Einstellungen → Zeiten |
| §5.3 D4 | Beteiligte Gruppen für Theater und Immersiv je Gerät; eine gemeinsame Auswahl | Einstellungen → Medien → Geräte-Vorgaben |
| §5.3 D4 | Titel-/Menüabweichung der beteiligten Gruppen, übernehmen/eigen | Einstellungen → Medien → Titel/Menü |
| §5.3 | Gemeinsame Haltefrist unbekannte Quelle/Wiedergabe (Start 5 min) | Einstellungen → Medien → allgemeine Medienfristen |
| §5.3 | Pause-Licht Verzögerung (5 s), Verhältnis zur Phasenhelligkeit (20 %) | Einstellungen → Medien → allgemeine Medienfristen |
| §5.1 R14 T5 | Temporärer Medien-Umschalter und „Merken“ (nur bewusste Titelwahl, einmalig in Prisma) | Übersicht → Medien gerade jetzt (Laufzeitaktion, keine Konfigurationskopie) |
| §5.4 | Nachtweg-Lampen, Nachtlicht (Weißton, Helligkeit) | Einstellungen → Licht → Nachtweg |
| §5.4 R6 | Hinweg-Nachlauf, Rückweg-Zeit, keine Flurbewegung, Höchstdauer ohne Rückweg | Einstellungen → Licht → Nachtweg |
| §5.5 R7 | Wecklampen, CCT-Kelvin-Verlauf, RGB-Sonnenaufgang-Ordner | Einstellungen → Licht → Wecken |
| §5.5 R7 | Dauer der einmaligen RGB-Bildfolge und getrennte Helligkeitsrampe Start/Ziel/Dauer | Einstellungen → Licht → Wecken |
| §5.6 D7/D8 R17 | Sieben Wochentagsordner ansehen, einen geeigneten gleichnamigen Abend ersetzen/leeren (keine zusätzlichen Einstellungen pro Aufzeichnung) | Verwaltung → Anwesenheitssimulation → Abend |
| §5.6 R17 | Ende des Ersatzabends ±15 min (nur wenn keine Aufzeichnung) | Einstellungen → Zeiten |
| §5.7 | Lampen für Flur und Bad getrennt zuordnen, je eine Mehrfachauswahl aus vorhandenen Lampen | Einstellungen → Licht → Flur und Bad |
| §5.7 | Flur-Wach/Nacht Weißton und eigene Helligkeit | Einstellungen → Licht → Flur und Bad |
| §5.7 | Flur-Auto-Off (120 s) | Einstellungen → Licht → Flur und Bad |
| §5.7 R43 | Bad-Obergrenze ab bestätigt an (3600 s) | Einstellungen → Licht → Flur und Bad |
| §6 | Sanftes Einschalten, globale Ausschaltzeit (0 sofort), globale Wechselzeit bei bereits an | Einstellungen → Zeiten |
| §6 R3/R28 | Nachleuchten nach Verlassen (30 s) | Einstellungen → Zeiten |
| §6 R36 | Retry-Politik (editierbare erlaubte Wiederholung, begrenzt; konkrete fachlich unterstützte Werte erst nach Vertragsprüfung) | Einstellungen → Zeiten |
| §7.1 | Einrichtungsmodus beginnen/fortsetzen, Schritte prüfen, Abschluss nach gültigen Voraussetzungen | Verwaltung → Ersteinrichtung |
| §7.1/R9/R10 | Einmessen (Lampen/Gruppen/Helligkeitsstufen, Ergebnis zur Übernahme in Prisma; kein Schreiben) | Ausprobieren → Lampen einmessen |
| §7.2 | Geführte RGB-Farbe/Testlampen wählen, Teststart/Ende; Korrektur speichern am gleichen Ort | Einstellungen → Farben → Farbabgleich (Verweis aus Ausprobieren) |
| §7.2 | Gespeicherten Ordner und Testlampen wählen, Test starten/beenden | Ausprobieren → Licht testen |
| §7.2 | Test-Auto-Ende ohne Änderung (60 min) | Einstellungen → Zeiten |
| §7.3 | Simulation Eingänge/Uhrzeit überschreiben, Szenario-Knopf Raum dunkel, Start/Ende, offline vs. live | Ausprobieren → Simulation |
| §7.3 | Simulation Auto-Ende (60 min) | Einstellungen → Zeiten |
| §7.4 §13.6 | Modul pausieren/Rückweg, bestätigt | Übersicht → Luma-Betrieb |
| §8 | Standard je Feld/Gruppe/Seite zurücksetzen, Unterschiede prüfen | Jeweilige **besitzende** Einstellungsseite (kein zentral kopierter Editor) |
| §9 | Aufnahmetakt je Quelle und Titel (übernehmen/eigen) | Einstellungen → Medien → Gerät/Titel |
| §9 | Vier Bildränder je Titel, 1-cm-Schritte, 3 cm Start, 20 cm Grenze | Einstellungen → Medien → Titel → Bildrand und Messfelder |
| §9 | Fünf Rechtecke je Titel verschieben/größenanpassen und „Bild holen“ | Einstellungen → Medien → Titel → Bildrand und Messfelder |
| §9 D1/D8 | Je Bildschirm Live-Raster mit Alter oder Grund, bearbeitbarer Rand und fünf Felder, Vorschau und Lampenzuordnung | Verwaltung → Blickrichtung |
| §9 B34 E3 | Mindestanteil Farbfamilie (8 %), Schwelle fast schwarzer Fläche (>98 %), fachlich einstellbare Schwellwerte aus §9, nicht technische Bildauflösung | Einstellungen → Medien → allgemeine Medienfristen → Erweiterte Farbauswertung |
| §9 R22 R35 | Schwarzfrist (30 s) | Einstellungen → Medien → allgemeine Medienfristen |
| §9 R23 | Großer Farbsprung (ca. 0,4 s), fachlich einstellbare Reaktion/Übergangswerte soweit im §9-Vertrag definiert, nie über Takt | Einstellungen → Medien → Erweiterte Farbauswertung |
| §12 O19/O20 | Komfortmessung „zu dunkel / zu hell / passt“ und repräsentativer Sensorstandort: Prüf-/Messreihe, keine Lernregel; keine Sensorzuordnung in Luma | Ausprobieren → Lampen einmessen (Messbefund); Prisma für Sensorparameter |
| §3 E1–E16; §5.0; §8 V28 T4/T6 | Alle Vertrags-/Farbquellenverknüpfungen, logische Ressourcen, Qualitäts-/Frischebewertung, Gruppenzusammensetzung, Titelwahl und Geräte-Standard, Menüvererbung, Anlassdefinitionen inkl. Partytag/Datum, Medienführung, Schlaf, manuelle Herkunft | **Prisma**, keine Luma-Einstellung; lesende Statusanzeige |
| §5.2; §5.7; R8/R9 O18/O20 | Lux-Schwellen pro Messquelle, Glättung, 5 min hell, Außenrückfall je Jahreszeit, Flur-Schwelle, Einmessdatensatz übernehmen | **Prisma**, keine Luma-Einstellung |
| §5.4/§5.5 R31 | Tasterbelegung/Druckdauer, Bedeutung Bettschalter, physische Verkettung | **Switch Manager / Schlummer**; keine Luma-Einstellung |
| §1, §5.1–7, §6, §9, §15 | Regelprioritäten, Hard-Off, Reset-/Restore-/Unknown-Semantik, Quellen-/Qualitäts-Rückfall, keine Musik-Cover, Bias Light TV-Regel, Endbedingungen und Besitzgrenzen, Gruppensieger, 12 Phasen/5 Felder/7 Wochentage, kein Bildspeichern live | **Feste Fachregeln**, in Übersicht/Warum/Status verständlich, nicht editieren |
| §12 O24 | Stufenloses Auffüllen der Ziel-Helligkeit | **Später**, keine jetzige Einstellung |
| §12 BELEG/Messreihe T1–T6; §13 | Qualitätsmatrix, Bildraster/Transport, Toleranzen, Prüf- und Release-Gates, echte Wirkungsbelege | **Technische/Live-Prüfung**, keine Benutzerkonfiguration |

**Freigabestand:** Bild-/Klickentwurf zur Prüfung. Keine Änderung des fachlichen Lastenhefts, kein Produktcode, keine Live- oder technische Baufreigabe. 
