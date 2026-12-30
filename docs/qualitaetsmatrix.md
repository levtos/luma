# Qualitätsmatrix Luma

> Erzeugt aus `src/kaleido_luma/quality.py`, nicht von Hand ändern (`uv run python scripts/render_quality_matrix.py`).
> Grundlage: Lastenheft §3 und O11, §15 R12; Design §7. Luma rechnet Frische und Qualität nicht selbst nach, es nimmt die Bewertung von Prisma und Kaleido.

**Vorgaben von Benni (19.12.2026)**

- Meldet die Anwesenheitserkennung „unbekannt“, gilt Benni als **anwesend**. Das ist ein Standardwert und in den Einstellungen auf „abwesend“ umstellbar (`unknown_presence`).
- Die Kalender-Tagesart „Abwesend“ ist kein Ersatz für die Anwesenheit. Sie ist deshalb kein Eingang dieser Matrix.
- Nach „Wohnung verlassen“ bleibt das Licht aus, auch wenn die Anwesenheit danach unbekannt wird. „Unbekannt gilt als anwesend“ ist keine bestätigte Rückkehr (Regel `departure_lock`).
- Bewusst hingenommen: Fällt die Anwesenheitserkennung auf einer Reise aus, läuft keine Anwesenheitssimulation.

**Neutraler Wunsch (R12):** Fehlt eine gültige Tagesphase und gab es noch nie eine, gilt 4000 K bei 50 %, ohne Ersatzphase.

**Lesart:** Je Regel und gelesenem Eingang eine Zeile. † bedeutet: Vorschlag des Autors, den Lastenheft, Design und Benni noch nicht entscheiden (im Review zu prüfen). Ohne † folgt die Zelle einer Entscheidung der Quelle. Die Spalte „Neustart“ sagt, was beim Wiederanlauf mit dem Eingang geschieht.

| Verhalten | Bedeutung |
|---|---|
| `use` | der Wert gilt |
| `keep` | Bestehendes bleibt, nichts Neues beginnt oder endet |
| `inactive` | die Regel greift nicht |
| `protect` | die Lampe ist geschützt, Luma tut nichts an ihr |
| `no_replay` | Verpasstes wird nicht nachgespielt |
| `assume_configured` | Luma nimmt die eingestellte Annahme |
| `last_valid_then_neutral` | Luma nimmt die letzte gültige Phase, ganz ohne Phase den neutralen Wunsch |
| `fallback` | die nächste Stufe der Rückfallkette gilt |
| `invalidate` | die laufende Aufzeichnung wird verworfen |

| Neustart | Bedeutung |
|---|---|
| `persisted` | bleibt im Fachzustand |
| `deadline` | absolute Frist läuft weiter, nichts wird nachgeholt |
| `reevaluate` | neu aus aktuellen Eingängen, nichts wird nachgespielt |
| `resume` | weiter an der erreichten Stelle |
| `discard` | wird verworfen |
| `event_pointer` | neue Oberkante, alte Ereignisse werden nicht abgespielt |

## `dark_gate`: Raum dunkel und Mindestbrenndauer

Modul `rules/gates` · Lastenheft §5.2, R8, R42

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Raum dunkel (`room_dark`) | `use` | `use` † | `keep` | `keep` | `keep` † | `deadline` | Design §7: nichts neu ein, nichts wegen Helligkeit aus |

## `presence_gate`: Kommen und Gehen

Modul `rules/gates` · Lastenheft §5.6, R3, R12

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `reevaluate` | Benni 19.12.: unbekannt gilt als anwesend (umstellbar); LH §5.6 |
| Ankunft (`presence_arrival`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `reevaluate` | R3: zeitlich begrenzte Beobachtung |
| Wohnung verlassen (`home_left`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `persisted` | R28, R40 |

## `departure_lock`: Sperre nach „Wohnung verlassen“

Modul `rules/gates` · Lastenheft §5.6, R28, R40

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Wohnung verlassen (`home_left`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `persisted` | R40: Sperre bleibt bis zur bestätigten Rückkehr |
| Anwesenheit (`presence`) | `use` | `keep` † | `keep` † | `keep` | `keep` † | `persisted` | Benni 19.12.: unbekannt ist keine bestätigte Rückkehr |
| Ankunft (`presence_arrival`) | `use` | `keep` † | `keep` † | `keep` † | `inactive` † | `persisted` | R40: neuere Rückkehr hebt die Sperre auf |

## `manual_exception`: Manuelle Ausnahme je Lampe

Modul `rules/manual` · Lastenheft §5.4, R41

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Herkunft der Lampe (`lamp_origin`) | `use` | `use` † | `protect` † | `protect` | `protect` † | `persisted` | §5.4: Herkunft unklar schützt die Lampe bis Schlafbeginn oder „wirklich weg“; nicht für Flurlampen (§5.7); R41 |
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `persisted` | §5.4: Ist unklar, keine Aktion |
| Erreichbarkeit der Lampe (`lamp_reachable`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `persisted` | §5.4: nicht erreichbar, Lampe draußen |

## `reset_bounds`: Rücksetzgrenzen der Ausnahmen

Modul `rules/manual` · Lastenheft §5.4, R1, R28

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Übergang des Schlafzustands (`sleep_transition`) | `use` | `keep` | `keep` | `keep` | `inactive` † | `persisted` | Design §3.3 Schritt 3: bestätigte Übergangszeiten |
| Anwesenheit (`presence`) | `use` | `keep` | `keep` | `keep` | `inactive` † | `persisted` | R28: erst bei bestätigtem „wirklich weg“ |
| Tasterereignisse (`button_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | R11, R29 |

## `room_override`: Raumtaster-Überstimmung

Modul `rules/manual` · Lastenheft §5.4, R5, R11, R29, R30

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Tasterereignisse (`button_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | R11, R29, R30 |
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `persisted` | R2: endet beim Gehen zu den Eltern |

## `private_time`: Private Time und Date

Modul `rules/modes` · Lastenheft §5.1 Prio 4

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Private Time (`private_time`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `reevaluate` | §5.1 Prio 4 |
| Date (`date_time`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `reevaluate` | §5.1: Date wie Private Time |

## `homeoffice`: Homeoffice

Modul `rules/modes` · Lastenheft §5.1 Prio 5

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Homeoffice (`homeoffice`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `reevaluate` | §5.1 Prio 5 |

## `work_light`: Arbeitslicht

Modul `rules/modes` · Lastenheft §5.1, R2, R5

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Arbeitslicht (`work_light`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `reevaluate` | §5.1: endet nur per Knopf, daher bleibt es bei unklarem Wert |
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `reevaluate` | R2: endet beim Gehen zu den Eltern |

## `hallway`: Flur

Modul `rules/areas` · Lastenheft §5.7, R6, R43

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Bewegungsflanken (`motion_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | R6, R29 |
| Bewegung im Flur (Stand) (`hallway_motion`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `deadline` | §5.7, R6: der Stand hält oder beendet eine Bewegung, er schaltet nie ein; unbekannt startet die Auto-Off-Frist |
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `persisted` | §5.7: beobachtetes Einschalten startet die Auto-Off-Frist, egal durch wen; unklar, keine Aktion |
| Flur dunkel (`hallway_dark`) | `use` | `use` † | `keep` † | `keep` † | `keep` † | `deadline` | §5.7: Schwelle entscheidet nur beim Einschalten |
| Schlafzustand (`sleep_state`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `deadline` | §5.7: Nachtstufe während Sleep |

## `bathroom`: Bad

Modul `rules/areas` · Lastenheft §5.7, R43

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `deadline` | §5.7, R43: Frist ab bestätigtem Einschalten |
| Anwesenheit (`presence`) | `use` | `keep` † | `keep` † | `keep` † | `inactive` † | `deadline` | §5.7: bei „wirklich weg“ früher aus |

## `media_choice`: Wahl je Quelle und Titel

Modul `rules/media` · Lastenheft §5.3, R14

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Fernseher eingeschaltet (`tv_power`) | `use` | `keep` | `keep` | `keep` | `keep` | `persisted` | D11: Nur ein bestätigt ausgeschalteter Fernseher beendet das Warten sofort. Nach dem Ende der Wiedergabe wartet Luma sonst bis zu 30 s, bei unklarer Quelle bis zu 5 min. |
| Führendes Mediengerät (`media_lead`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `persisted` | R14: kurz unbekannt hält die letzte Medienregel (Start 5 min), dann normale Kette; kein Rückgriff auf andere Quellen |
| Menü-Zustand der Quelle (`media_activity`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `persisted` | §5.3: ohne Menü-Zustand gilt der Quellen-Standard; kurz unbekannte Wiedergabe derselben Quelle hält die letzte Medienregel |
| Titelschlüssel (`title_key`) | `use` | `use` † | `fallback` † | `fallback` | `fallback` † | `persisted` | R14: neue Titel erben den Quellen-Standard |
| Mediensitzung (`media_session`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `persisted` | R14: Sitzung hält den Umschalter |

## `theater_switch`: Umschalter und „Merken“

Modul `rules/media` · Lastenheft §5.1, R14

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Mediensitzung (`media_session`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `persisted` | R14: neue Sitzung beendet den Umschalter |
| Titelschlüssel (`title_key`) | `use` | `inactive` | `inactive` | `inactive` | `inactive` † | `persisted` | R14: „Merken“ nur mit bestätigtem Titelschlüssel |

## `bias_light`: Bias Light

Modul `rules/media` · Lastenheft R13

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Fernseher eingeschaltet (`tv_power`) | `use` | `keep` | `keep` | `keep` | `keep` | `reevaluate` | R13: nur bestätigter Fernsehzustand |

## `pause_light`: Pause-Licht

Modul `rules/media` · Lastenheft §5.3, R15

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Schlafzustand (`sleep_state`) | `use` | `inactive` | `inactive` | `inactive` | `inactive` | `reevaluate` | R15: nur bei bestätigtem Wachzustand |
| Wiedergabezustand (`media_playback`) | `use` | `inactive` | `inactive` | `inactive` | `inactive` † | `reevaluate` | R15: nur bei bestätigtem „pausiert“ |
| Führendes Mediengerät (`media_lead`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `persisted` | R14, R15: die gehaltene Entscheidung umfasst das Pause-Licht |

## `sleep_off`: Sleep: Hard-Off beim Schlafbeginn

Modul `rules/sleep` · Lastenheft §5.5, R1

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Schlafzustand (`sleep_state`) | `use` | `keep` † | `keep` | `keep` | `inactive` † | `persisted` | Design §7: kein neuer Hard-Off bei unklarem Schlafzustand |
| Übergang des Schlafzustands (`sleep_transition`) | `use` | `keep` † | `keep` | `keep` | `inactive` † | `persisted` | R1: kein zweiter Hard-Off nach Neustart |
| Herkunft der Lampe (`lamp_origin`) | `use` | `protect` † | `protect` † | `protect` | `protect` † | `persisted` | R1: unklare Herkunft schützt beim Hard-Off nur, wenn erst nach dem Einschlafen beobachtet |
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `persisted` | R1: nur Lampen, deren Ist zum letzten eigenen Ziel passt |

## `night_path`: Nachtweg

Modul `rules/sleep` · Lastenheft §5.4, R6

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Schlafzustand (`sleep_state`) | `use` | `use` † | `keep` † | `keep` † | `inactive` † | `deadline` | §5.4: Nachtweg nur während Sleep |
| Tasterereignisse (`button_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | R6, R29 |
| Bewegungsflanken (`motion_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | R6, R29 |

## `waking`: Wecken

Modul `rules/sleep` · Lastenheft §5.5, R2, R7

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Schlafzustand (`sleep_state`) | `use` | `keep` † | `keep` | `keep` | `inactive` † | `resume` | Design §7: kein neues Wecken bei unklarem Schlafzustand |
| Übergang des Schlafzustands (`sleep_transition`) | `use` | `keep` † | `keep` | `keep` | `inactive` † | `resume` | R7: Beginn von Waking als Bezug |
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `resume` | R2: Waking nur, wenn Benni zuhause ist |

## `presence_sim`: Anwesenheitssimulation

Modul `rules/presence_sim` · Lastenheft §5.6, R16, R32

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Simulationsrahmen (`simulation_frame`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `resume` | §5.6: laufende Simulation bis Fensterende, neue startet nicht; R32 |
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `resume` | Benni 19.12.; bewusst: bei Ausfall auf Reisen keine Simulation |

## `presence_record`: Aufzeichnung der Abende

Modul `rules/presence_sim` · Lastenheft §5.6, R17

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `invalidate` † | `invalidate` | `invalidate` | `invalidate` † | `discard` | R17: nur gültiges Ist, Ausfall macht den Abend unbrauchbar |
| Anwesenheit (`presence`) | `use` | `use` | `invalidate` † | `invalidate` † | `invalidate` † | `discard` | R17: nur echte Anwesenheitsabende |

## `away_off`: Abwesend oder bei Eltern: aus

Modul `rules/chain` · Lastenheft §5.1 Prio 3

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Anwesenheit (`presence`) | `use` | `use` | `assume_configured` † | `assume_configured` | `assume_configured` † | `reevaluate` | Benni 19.12. |
| Wohnung verlassen (`home_left`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `reevaluate` | R3: 30 s Nachleuchten, nur bestätigt |
| Simulationsrahmen (`simulation_frame`) | `use` | `use` † | `keep` | `keep` | `inactive` † | `reevaluate` | §5.6: Simulationsvertrag unklar |

## `group_release`: Freigabe der Lichtgruppen

Modul `design/wish` · Lastenheft §5.1, R4

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Lichtgruppen (`light_groups`) | `use` | `use` † | `protect` † | `protect` | `protect` † | `reevaluate` | §5.1: Lampen ohne Gruppe bleiben unberührt |

## `day_phase_wish`: Lichtwunsch der Tagesphase

Modul `design/wish` · Lastenheft §5.0, §5.1, R12

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Tagesphase (`day_phase`) | `use` | `use` † | `last_valid_then_neutral` † | `last_valid_then_neutral` | `last_valid_then_neutral` † | `persisted` | §5.0, R12: Brennendes bleibt, neu Einschaltendes nimmt die letzte gültige Phase, sonst neutral |

## `device_limits`: Gerätegrenzen

Modul `design/colour` · Lastenheft §4.2, R19

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Fähigkeiten der Lampe (`lamp_capabilities`) | `use` | `use` † | `protect` † | `protect` † | `protect` † | `reevaluate` | §4.2, R19: ohne Fähigkeiten keine Farb- oder Kelvin-Aktion |

## `light_source`: Lichtquelle und Rückfallkette

Modul `colouring` · Lastenheft §4.3, R18, R20, R33

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Jahreszeit (`season`) | `use` | `use` † | `fallback` † | `fallback` † | `fallback` † | `reevaluate` | §4.3: ohne Jahreszeit gilt der Standardordner |
| Anlass (`occasion`) | `use` | `use` † | `fallback` † | `fallback` † | `fallback` † | `reevaluate` | §4.3: ohne Anlass gilt die Jahreszeit |
| Farbraster der Lichtquelle (`colour_sample`) | `use` | `use` † | `fallback` † | `fallback` † | `fallback` † | `persisted` | R20: Ausfall führt zur nächsten Quelle, nie zu Dunkel |
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` † | `protect` † | `protect` † | `reevaluate` | R36: keine Aktion auf unklarem Ist |
| Erreichbarkeit der Lampe (`lamp_reachable`) | `use` | `protect` † | `protect` † | `protect` † | `protect` † | `reevaluate` | §5.4: nicht erreichbar, keine Aktion |
| Cover (`cover`) | `use` | `use` † | `fallback` | `fallback` | `fallback` † | `persisted` | R33: Platzhalter zählt nicht als Cover |

## `screen_harmony`: Screen Harmony

Modul `design/source` · Lastenheft §9, R20–R22

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Bildschirmfarben (`screen_colours`) | `use` | `use` | `fallback` | `fallback` | `fallback` † | `discard` | Design §7, R22: Haltefrist, dann Rückfallkette; Neustart verwirft |
| Mediensitzung (`media_session`) | `use` | `use` † | `fallback` † | `fallback` † | `fallback` † | `discard` | R22: Sitzungswechsel verwirft |

## `calibration`: Einmessen

Modul `measuring` · Lastenheft §5.2, §7.1, R9, R10

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Rohwert der Raumhelligkeit (`room_lux`) | `use` | `keep` † | `keep` † | `keep` † | `inactive` † | `resume` | §7.1, R9: gemessen wird nur ein gültiger Rohwert |
| Schlafzustand (`sleep_state`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `resume` | §7.1: nur bestätigter Schlaf oder bestätigtes Wecken bricht ab |
| Anwesenheit (`presence`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `resume` | §7.1: nur bestätigte Abwesenheit bricht ab |
| Tasterereignisse (`button_events`) | `use` | `no_replay` | `no_replay` | `no_replay` | `inactive` † | `event_pointer` | §5.4: ein Raumtaster bricht den Lauf ab |
| Herkunft der Lampe (`lamp_origin`) | `use` | `use` † | `inactive` † | `inactive` † | `inactive` † | `resume` | R41: ein Eingriff von Hand bricht ab |
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` † | `protect` † | `protect` † | `resume` | §7.1: gemessen wird erst, wenn alle Lampen den Schritt zeigen |
| Erreichbarkeit der Lampe (`lamp_reachable`) | `use` | `protect` † | `protect` † | `protect` † | `protect` † | `resume` | §5.4: nicht erreichbare Lampen werden nicht gemessen |

## `test_mode`: Farbtest und Simulation

Modul `testmode` · Lastenheft §7.2, §7.3, R24, R37

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` † | `protect` † | `protect` † | `resume` | §7.2: ein Farbtest braucht eine Lampe, die Farbe meldet |

## `execution`: Soll-Ist und laufende Überblendung

Modul `execution` · Lastenheft §6, R36

| Eingang | gültig | gehalten | veraltet | unbekannt | nicht anwendbar | Neustart | Quelle |
|---|---|---|---|---|---|---|---|
| Ist-Zustand der Lampe (`lamp_state`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `reevaluate` | R36: erst mit frischem Ist neu entscheiden |
| Erreichbarkeit der Lampe (`lamp_reachable`) | `use` | `protect` † | `protect` | `protect` | `protect` † | `reevaluate` | §5.4: nicht erreichbar, keine Aktion |
