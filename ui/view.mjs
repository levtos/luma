// Luma settings view for Kaleido (UI Kit 0.2.0). Plain ES module without a build step.
// Kaleido's generic form shows lists as JSON, which is hard to fill in on a phone.
import {createElement as h, useState} from "react";
import {Alert, Button, Checkbox, Input, Select, SettingsGroup, SettingsRow, Switch, Tabs} from "@kaleido/design-system";

const MAIN = [["morning", "Morgen"], ["day", "Tag"], ["evening", "Abend"], ["night", "Nacht"]];
const SLOTS = Array.from({length: 12}, (_, i) => `lightgroup.slot_${String(i + 1).padStart(2, "0")}`);
const SOURCES = [["appletv", "Apple TV"], ["tv", "Fernseher"], ["ps5", "PlayStation 5"],
  ["nintendo", "Nintendo"], ["pc", "PC"], ["homepods", "Musik"]];
const CHOICES = [["standard", "Standard"], ["theater", "Theater-Mode"]];
const CONTRACT = "[a-z][a-z0-9_.\\-]{0,127}";
const DAY_KELVIN = {morning: 6500, day: 5000, evening: 4000, night: 2700};
const DAY_PERCENT = {morning: 100, day: 100, evening: 86, night: 39};
const TIMES = [
  ["glow_s", "Nachleuchten beim Gehen", 0, 300, 30],
  ["minimum_burn_s", "Mindestbrenndauer bei Dunkelheit", 0, 7200, 900],
  ["switch_on_s", "Einschalten", 0, 300, 15],
  ["change_s", "Wechsel auf brennenden Lampen", 0, 300, 12],
  ["switch_off_s", "Ausschalten", 0, 300, 3],
  ["bathroom_limit_s", "Höchste Brenndauer im Bad", 60, 3600, 3600],
  ["hallway_off_s", "Flurlicht aus nach der letzten Bewegung", 10, 3600, 120],
  ["hallway_on_s", "Flurlicht einschalten", 0, 30, 1],
  ["media_hold_s", "Medienregel halten, wenn unbekannt", 0, 3600, 300],
  ["retries", "Erneute Versuche", 0, 5, 2],
  ["retry_after_s", "Wartezeit vor neuem Versuch", 5, 120, 10],
  ["tolerance_percent", "Toleranz der Helligkeit", 1, 20, 5],
];

// minmax(0, …) lets the column shrink below its content, so the tab list scrolls instead of the page.
const COLUMN = {display: "grid", gap: "20px", gridTemplateColumns: "minmax(0, 1fr)", minWidth: 0};

const FOLDERS = Array.from({length: 6}, (_, i) => [`folder_${i + 1}`, `Ordner ${i + 1}`]);
const ROLES = [["spring", "Frühling"], ["summer", "Sommer"], ["autumn", "Herbst"], ["winter", "Winter"],
  ["standard", "Wenn sonst nichts geht"], ["sunrise", "Sonnenaufgang beim Wecken"]];
const FIELDS = [["0", "Ganzes Bild"], ["1", "Vorne (oben)"], ["2", "Rechts vorne"], ["3", "Rechts hinten"],
  ["4", "Hinten (unten)"], ["5", "Links"], ["white", "Bleibt weiß"]];
const COLOURS = [["red", "Rot"], ["orange", "Orange"], ["yellow", "Gelb"], ["lime", "Gelbgrün"], ["green", "Grün"],
  ["teal", "Petrol"], ["blue", "Blau"], ["indigo", "Indigo"], ["violet", "Violett"], ["magenta", "Magenta"]];

const SCREENS = [["screen", "Fernseher"], ["pc", "PC"]];
// What a media source may show while it plays; music has no picture.
const choicesFor = source => [...CHOICES,
  ...(source === "homepods" ? [] : [["immersive", "Immersiv (Bildschirmfarben)"]]), ...FOLDERS];

// The "active" switches of the folders are sent like lamps, so Kaleido needs them as resources.
const switchesOf = values => Object.values(values?.light_sources?.switches ?? {}).filter(Boolean);

function withSwitches(values, saved) {
  const before = switchesOf(saved);
  const now = switchesOf(values);
  if (!before.length && !now.length) return values;
  const kept = (values.resources ?? []).filter(item => !before.includes(item.resource) || now.includes(item.resource));
  const added = [...new Set(now)].filter(name => !kept.some(item => item.resource === name));
  const switches = Object.fromEntries(Object.entries(values.light_sources?.switches ?? {}).filter(([, name]) => name));
  return {...values, resources: [...kept, ...added.map(resource => ({template: "switch", resource}))],
    light_sources: {...values.light_sources, switches}};
}

const without = (list, index) => list.filter((_, i) => i !== index);
const replaced = (list, index, value) => list.map((item, i) => (i === index ? value : item));
const toggled = (list, value, on) => (on ? [...new Set([...list, value])] : list.filter(x => x !== value));

// What a simulation may replace; an empty choice stays as it really is.
const YES_NO = [["yes", "Ja"], ["no", "Nein"]];
const SIMULATE = [
  ["where", "Ort", [["home", "Zuhause"], ["away", "Weg"], ["parents", "Bei den Eltern"]]],
  ["dark", "Dunkel", YES_NO],
  ["phase", "Tagesphase", [["early_morning","Früher Morgen"],["morning", "Morgen"], ["late_morning","Später Morgen"],["forenoon","Vormittag"],["midday", "Mittag"],["afternoon","Nachmittag"], ["late_afternoon", "Später Nachmittag"],
    ["early_evening","Früher Abend"], ["evening", "Abend"], ["late_evening", "Später Abend"],["early_night","Frühe Nacht"], ["night", "Nacht"]]],
  ["sleep", "Schlaf", [["awake", "Wach"], ["sleep", "Schläft"], ["waking", "Wird geweckt"]]],
  ["media", "Führendes Gerät", [["tv", "Fernseher"], ["appletv", "Apple TV"], ["ps5", "PlayStation 5"],
    ["nintendo", "Nintendo"], ["pc", "PC"], ["homepods", "HomePods"]]],
  ["playback", "Wiedergabe", [["playing", "Läuft"], ["paused", "Pause"], ["menu", "Menü"], ["idle", "Aus"]]],
  ["work", "Arbeitslicht", YES_NO], ["private", "Private Time", YES_NO],
  ["homeoffice", "Homeoffice", YES_NO], ["motion", "Bewegung im Flur", YES_NO],
];
const flags = values => Object.fromEntries(Object.entries(values).filter(([, value]) => value)
  .map(([key, value]) => [key, value === "yes" ? true : value === "no" ? false : value]));

function box(width, child) {
  return h("div", {style: {width, maxWidth: "100%"}}, child);
}

function number({label, value, min, max, unit, disabled, onChange}) {
  return box("8.5rem", h("div", {style: {display: "flex", alignItems: "center", gap: "6px"}},
    h(Input, {type: "number", inputMode: "numeric", required: true, min, max, step: 1, "aria-label": label,
      value: value ?? "", disabled, onChange: e => onChange(e.target.value === "" ? "" : Number(e.target.value))}),
    unit ? h("span", {className: "kd-muted", style: {minWidth: "1.5rem"}}, unit) : null));
}

function select({label, value, options, disabled, onChange, width = "11rem"}) {
  return box(width, h(Select, {"aria-label": label, value, disabled, onChange: e => onChange(e.target.value)},
    options.map(([key, text]) => h("option", {key, value: key}, text))));
}

function check({label, checked, disabled, onChange}) {
  return h("label", {style: {display: "inline-flex", alignItems: "center", gap: "6px", minHeight: "32px"}},
    h(Checkbox, {checked, disabled, onCheckedChange: value => onChange(value === true)}), label);
}

function checks(children) {
  return h("div", {style: {display: "flex", flexWrap: "wrap", gap: "4px 16px"}}, ...children);
}

function toneRows({name, tone, disabled, onChange}) {
  const value = tone ?? {kind: "static", kelvin: 4000};
  const kind = value.kind;
  const set = patch => onChange({...value, ...patch});
  const change = next => {
    const from = value.from_kelvin ?? value.kelvin ?? 2700;
    const to = value.to_kelvin ?? value.kelvin ?? 4000;
    if (next === "static") onChange({kind: next, kelvin: value.kelvin ?? value.to_kelvin ?? 4000});
    else if (next === "ramp") onChange({kind: next, from_kelvin: from, to_kelvin: to, duration_s: value.duration_s ?? 1800});
    else onChange({kind: next, from_kelvin: from, to_kelvin: to, interval_s: value.interval_s ?? 300,
      transition_s: value.transition_s ?? 60});
  };
  const field = (key, label, min, max, unit) =>
    h(SettingsRow, {key, label: `${name}: ${label}`},
      number({label: `${name}: ${label}`, value: value[key], min, max, unit, disabled, onChange: v => set({[key]: v})}));
  return [
    h(SettingsRow, {key: "kind", label: `${name}: Farbton`},
      select({label: `${name}: Art des Farbtons`, value: kind, disabled, onChange: change,
        options: [["static", "Fest"], ["ramp", "Verlauf"], ["swing", "Pendeln"]]})),
    kind === "static" ? field("kelvin", "Farbtemperatur", 1000, 10000, "K") : null,
    kind !== "static" ? field("from_kelvin", "Start", 1000, 10000, "K") : null,
    kind !== "static" ? field("to_kelvin", "Ziel", 1000, 10000, "K") : null,
    kind === "ramp" ? field("duration_s", "Dauer", 60, 14400, "s") : null,
    kind === "swing" ? field("interval_s", "Intervall", 30, 3600, "s") : null,
    kind === "swing" ? field("transition_s", "Übergang", 0, 3600, "s") : null,
  ].filter(Boolean);
}

// The export is pasted into Prisma by hand; without clipboard access the text stays selectable.
function exportBlock(value) {
  const text = JSON.stringify(value, null, 2);
  return [
    h(SettingsRow, {key: "export", label: "Ergebnis",
      description: "Trage die Kurven in Prisma in die Messung deines room.dark-Vertrags ein und verbinde die Lampen dort als Eingänge. Luma schreibt nichts in Prisma."},
      box("100%", h("textarea", {readOnly: true, rows: 12, value: text, "aria-label": "Ergebnis des Einmessens",
        onFocus: e => e.target.select(), style: {width: "100%", boxSizing: "border-box", fontFamily: "monospace",
          fontSize: "12px", color: "var(--foreground)", background: "var(--background)",
          border: "1px solid var(--border)", borderRadius: "8px", padding: "8px"}}))),
    h(SettingsRow, {key: "copy", label: ""},
      h(Button, {type: "button", variant: "outline",
        onClick: () => navigator.clipboard?.writeText(text)}, "Kopieren")),
  ];
}

export default function LumaSettings({configuration, revision, readOnly, state, lastDecision, saveSettings,
  submitEvent, DevicePicker, links, lampNames: names}) {
  const [draft, setDraft] = useState(null);
  const [message, setMessage] = useState(null);
  const [busy, setBusy] = useState(false);
  const [trial, setTrial] = useState({lamp: "", colour: "red", values: {}});
  const config = draft?.values ?? configuration;
  const disabled = readOnly || busy;
  const set = (key, value) => {
    setMessage(null);
    setDraft({values: {...config, [key]: value}, revision: draft?.revision ?? revision});
  };
  const part = key => config[key] ?? {};
  const setPart = (key, name, value) => set(key, {...part(key), [name]: value});

  async function save(event) {
    event.preventDefault();
    if (!draft) return;
    setBusy(true);
    try {
      await saveSettings(withSwitches(draft.values, configuration), draft.revision);
      setDraft(null);
      setMessage(["success", "Gespeichert."]);
    } catch (error) {
      setMessage(["error", `${error.message} Prüfe die Werte: Jede Lampe und jeder Taster darf nur einmal vorkommen.`]);
    } finally {
      setBusy(false);
    }
  }

  const resources = config.resources ?? [];
  const groups = config.groups ?? [];
  const controls = config.room_controls ?? [];
  const sourceSwitches = switchesOf(configuration);
  const lampNames = resources.map(item => item.resource)
    .filter(name => name && !sourceSwitches.includes(name));
  const lampLabel = id => names?.[id] && names[id] !== id ? names[id]
    : lampNames.includes(id) ? `Lampe ${lampNames.indexOf(id) + 1}` : "Nicht mehr ausgewählte Lampe";
  const slotName = slot => `Gruppe ${slot.slice(-2)}`;

  const lampChoice = (label, description, selected, onChange) =>
    h(SettingsRow, {key: label, label, description},
      box("100%", lampNames.length
        ? checks([...new Set([...lampNames, ...selected])].map(name =>
          check({key: name, label: lampLabel(name), checked: selected.includes(name), disabled,
            onChange: on => onChange(toggled(selected, name, on))})))
        : h("span", {className: "kd-muted"}, "Trage zuerst oben Lampen ein.")));

  async function send(kind, payload) {
    setBusy(true);
    setMessage(null);
    try {
      // Event IDs must be new each time; randomUUID needs HTTPS, which Kaleido does not require.
      await submitEvent(kind, payload, `${kind}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`);
    } catch (error) {
      setMessage(["error", error.message]);
    } finally {
      setBusy(false);
    }
  }

  // One list of groups per tab; the order here is the order on screen.
  const tabs = {state: [], lamps: [], night: [], looks: [], colours: [], media: [], times: [], measure: []};

  tabs.state.push(h(SettingsGroup, {key: "status", title: "Stand",
    description: state === "active" ? "Das sagt Luma gerade." : "Luma ist nicht aktiv. Aktiviere das Modul, um eine Entscheidung zu sehen."},
    ...(lastDecision?.reasons?.length
      ? lastDecision.reasons.map((reason, i) => h(SettingsRow, {key: i,
        label: reason.rule_id === "setup_open" && reason.need?.missing_contracts
          ? "Die Einrichtung ist offen. Luma wertet noch keine Regeln aus und schaltet nicht von selbst."
          : reason.message}))
      : [h(SettingsRow, {key: "none", label: "Noch keine Entscheidung."})])));

  const setup = lastDecision?.reasons?.find(reason => reason.rule_id === "setup_open");
  const missing = new Set(setup?.need?.missing_contracts ?? []);
  const statuses = {
    suggestion: "Noch nicht verknüpft. Wähle einen passenden Vertrag.",
    missing: "Diesen Vertrag gibt es in Prisma noch nicht.",
    mismatch: "Der Vertrag passt nicht. Prüfe die Vertragsart und die Felder.",
    unassigned: "Noch keine Farbquelle zugeordnet.",
    inactive: "Die Farbquelle ist ausgeschaltet.",
    error: "Die Farbquelle ist gestört.",
  };
  const open = links?.filter(item => item.status !== "connected" && (
    item.required || missing.has(item.key) || item.key.startsWith("color:") && item.status !== "unassigned"
    || groups.some(slot => slot.contract === item.key)
  ));
  tabs.state.push(h(SettingsGroup, {key: "links", title: "Verknüpfungen",
    description: "Öffne „Verknüpfungen“ neben „Einstellungen“. Dort wählst du Verträge und Farbquellen aus."},
    ...(open?.length ? open.map(item => h(SettingsRow, {key: item.key, label: item.label,
      description: statuses[item.status]})) : [h(SettingsRow, {key: "summary",
        label: links ? "Alle benötigten Angaben sind verknüpft." : "Der Stand der Verknüpfungen ist gerade nicht verfügbar."})])));

  const press = (choice, label) => h(Button, {key: choice, type: "button", variant: "outline",
    disabled: disabled || state !== "active", onClick: () => send("light_choice", {choice})}, label);
  tabs.state.push(h(SettingsGroup, {key: "playback", title: "Während der Wiedergabe",
    description: "Schaltet für die laufende Wiedergabe um. Läuft nichts, passiert nichts."},
    h(SettingsRow, {label: "Licht umschalten"},
      press("immersive", "Screen Harmony"), press("theater", "Theater-Mode")),
    h(SettingsRow, {label: "Für diesen Titel merken",
      description: "Geht noch nicht: Prisma liefert keinen Titelschlüssel und hat keinen Weg, die Wahl zu speichern."},
      h(Button, {type: "button", variant: "outline", disabled: true}, "Merken"))));

  const action = (label, payload, off = false) => h(Button, {key: label, type: "button", variant: "outline",
    disabled: disabled || state !== "active" || off, onClick: () => send("test", payload)}, label);
  tabs.state.push(h(SettingsGroup, {key: "test", title: "Testen und simulieren",
    description: "Die Lampen reagieren wirklich. Nichts wird aufgezeichnet, echte Fristen bleiben stehen. Ende per Knopf oder eine Stunde nach der letzten Änderung."},
    h(SettingsRow, {label: "Farbtest", description: "Zeigt eine Farbe aus dem Katalog auf Lampen, die Farbe können."},
      select({label: "Farbtest Lampe", value: trial.lamp, disabled, width: "14rem",
        options: [["", "Alle Lampen"], ...lampNames.map(name => [name, lampLabel(name)])],
        onChange: lamp => setTrial({...trial, lamp})}),
      select({label: "Farbtest Farbe", value: trial.colour, disabled, options: COLOURS,
        onChange: colour => setTrial({...trial, colour})}),
      action("Farbe zeigen", {action: "colour", colour: trial.colour,
        lamps: trial.lamp ? [trial.lamp] : lampNames.slice(0, 40)}, !lampNames.length)),
    ...SIMULATE.map(([key, label, options]) => h(SettingsRow, {key, label},
      select({label: `Simulation ${label}`, value: trial.values[key] ?? "", disabled, width: "14rem",
        options: [["", "wie echt"], ...options],
        onChange: value => setTrial({...trial, values: {...trial.values, [key]: value}})}))),
    h(SettingsRow, {label: "Uhrzeit der Simulation (UTC)"},
      h("input", {type:"time", "aria-label":"Uhrzeit der Simulation", disabled, value:trial.values.clock ?? "",
        onChange:e=>setTrial({...trial,values:{...trial.values,clock:e.target.value}})})),
    h(SettingsRow, {label: "Simulation"},
      action("Simulation starten", {action: "simulate", values: flags(trial.values)},
        config.setup_complete !== true || !Object.keys(flags(trial.values)).length),
      action("Test beenden", {action: "stop"}))));

  tabs.state.push(h(SettingsGroup, {key: "setup", title: "Einrichtung",
    description: "Solange sie offen ist, gibt Luma keinen Sollzustand aus und sendet nichts."},
    h(SettingsRow, {label: "Einrichtung abgeschlossen"},
      h(Switch, {"aria-label": "Einrichtung abgeschlossen", checked: config.setup_complete === true, disabled,
        onCheckedChange: value => set("setup_complete", value)}))));

  // Kaleido 0.1.0-beta.11 offers Prisma's lamps by name; on older versions the ID is typed.
  const lampField = (item, i) => {
    const change = resource => set("resources", replaced(resources, i, {...item, resource}));
    if (DevicePicker)
      return box("24rem", h(DevicePicker, {label: `Gerät der Lampe ${i + 1}`, value: item.resource, disabled,
        exclude: resources.filter((_, n) => n !== i).map(other => other.resource), onChange: change}));
    return box("16rem", h(Input, {type: "text", required: true, pattern: CONTRACT, value: item.resource, disabled,
      autoCapitalize: "none", spellCheck: false, "aria-label": `Vertrag der Lampe ${i + 1}`,
      placeholder: "z. B. lamp.beispiel", onChange: e => change(e.target.value)}));
  };

  tabs.lamps.push(h(SettingsGroup, {key: "lamps", title: "Lampen",
    description: DevicePicker
      ? "Wähle jede Lampe aus der Liste. Darunter steht, ob Luma sie schalten darf."
      : "Trage den Vertragsnamen der Lampe aus Prisma ein. Ob Luma schalten darf, regelst du zusätzlich in Kaleido unter Hoheit."},
    names && !Object.keys(names).length ? h(SettingsRow, {key: "empty", label: "In Prisma gibt es noch keinen Lampen-Vertrag.",
      description: "Lege in Prisma eine Wahrheit der Art Lampe an. Wähle die Lampe aus Home Assistant als Quelle, speichere und aktiviere den Vertrag. Wähle die Lampe anschließend hier aus."}) : null,
    ...resources.map((item, i) => sourceSwitches.includes(item.resource) ? null : h(SettingsRow, {key: i, label: `Lampe ${i + 1}`},
      lampField(item, i),
      // Kind and removal wrap together, so no button is left alone on a line.
      h("div", {style: {display: "flex", gap: "8px", alignItems: "center"}}, select({label: `Art der Lampe ${i + 1}`, value: item.template, disabled, width: "8rem",
        options: [["light", "Licht"], ["switch", "Schalter"]],
        onChange: v => set("resources", replaced(resources, i, {...item, template: v}))}),
      h(Button, {variant: "ghost", disabled, onClick: () => set("resources", without(resources, i))}, "Entfernen")))),
    h(SettingsRow, {label: ""},
      h(Button, {variant: "outline", disabled: disabled || resources.length >= 32,
        onClick: () => set("resources", [...resources, {template: "light", resource: ""}])}, "Lampe hinzufügen"))));

  tabs.lamps.push(h(SettingsGroup, {key: "groups", title: "Lichtgruppen",
    description: "Welche Lampen dazugehören, liest Luma aus Prisma. Liegt eine Lampe in zwei gleich großen Gruppen, gilt die obere."},
    ...groups.map((entry, i) => {
      const release = entry.release ?? {};
      const phases = release.phases ?? {};
      const change = patch => set("groups", replaced(groups, i, {...entry, ...patch}));
      return h("div", {key: i},
        h(SettingsRow, {label: `Lichtgruppe ${i + 1}`},
          select({label: `Lichtgruppe ${i + 1} in Prisma`, value: entry.contract, disabled,
            options: SLOTS.map(slot => [slot, `${slotName(slot)} (${slot})`]), width: "17rem",
            onChange: v => change({contract: v})}),
          h(Button, {variant: "ghost", disabled, onClick: () => set("groups", without(groups, i))}, "Entfernen")),
        h(SettingsRow, {label: "Freigegeben in"},
          checks(MAIN.map(([key, text]) => check({key, label: text, disabled, checked: phases[key] !== false,
            onChange: on => change({release: {...release, phases: {...phases, [key]: on}}})})))),
        h(SettingsRow, {label: "Helligkeitskorrektur"},
          number({label: "Helligkeitskorrektur", value: entry.nudge_percent ?? 0, min: -50, max: 50, unit: "%",
            disabled, onChange: v => change({nudge_percent: v})})),
        h(SettingsRow, {label: "Deckenlicht", description: "Hell bei Arbeitslicht."},
          h(Switch, {"aria-label": "Deckenlicht", checked: entry.ceiling === true, disabled,
            onCheckedChange: v => change({ceiling: v})})));
    }),
    h(SettingsRow, {label: ""},
      h(Button, {variant: "outline", disabled: disabled || groups.length >= 12, onClick: () => {
        const free = SLOTS.find(slot => !groups.some(entry => entry.contract === slot));
        set("groups", [...groups, {contract: free}]);
      }}, "Lichtgruppe hinzufügen"))));

  tabs.lamps.push(h(SettingsGroup, {key: "buttons", title: "Raumtaster",
    description: "Die Quelle ist der Tastername in Prisma. „An“ kurz während du schläfst startet den Nachtweg."},
    ...controls.map((control, i) => {
      const change = patch => set("room_controls", replaced(controls, i, {...control, ...patch}));
      const choices = [...new Set([...groups.map(entry => entry.contract), ...control.groups])];
      return h("div", {key: i},
        h(SettingsRow, {label: `Taster ${i + 1}`},
          box("16rem", h(Input, {type: "text", required: true, maxLength: 64, value: control.source, disabled,
            autoCapitalize: "none", spellCheck: false, "aria-label": `Quelle von Taster ${i + 1}`,
            onChange: e => change({source: e.target.value})})),
          h(Button, {variant: "ghost", disabled, onClick: () => set("room_controls", without(controls, i))}, "Entfernen")),
        h(SettingsRow, {label: "Wirkt auf"},
          choices.length
            ? checks(choices.map(slot => check({key: slot, label: slotName(slot), disabled,
              checked: control.groups.includes(slot),
              onChange: on => change({groups: toggled(control.groups, slot, on)})})))
            : h("span", {className: "kd-muted"}, "Lege zuerst Lichtgruppen an.")));
    }),
    h(SettingsRow, {label: ""},
      h(Button, {variant: "outline", disabled: disabled || controls.length >= 16,
        onClick: () => set("room_controls", [...controls, {source: "", groups: []}])}, "Taster hinzufügen"))));

  const night = part("night_path");
  tabs.night.push(h(SettingsGroup, {key: "away", title: "Unterwegs",
    description: "Luma merkt sich die Abende zu Hause und spielt einen davon nach, wenn du abends weg bist. Dafür braucht Prisma den Simulationsrahmen (docs/prisma)."},
    h(SettingsRow, {label: "Anwesenheitssimulation"},
      h(Switch, {"aria-label": "Anwesenheitssimulation", checked: config.presence_simulation !== false, disabled,
        onCheckedChange: value => set("presence_simulation", value)}))));

  tabs.night.push(h(SettingsGroup, {key: "night", title: "Nachtweg",
    description: "Gedimmtes Licht für den Weg in der Nacht, ohne dich zu wecken."},
    lampChoice("Nachtweg-Lampen", "Ohne Flurlampen, die folgen dem Bewegungsmelder.", night.lamps ?? [],
      v => setPart("night_path", "lamps", v)),
    ...toneRows({name: "Nachtlicht", tone: night.tone ?? {kind: "static", kelvin: 2200}, disabled,
      onChange: v => setPart("night_path", "tone", v)}),
    ...[["brightness_percent", "Helligkeit", 1, 100, 5, "%"], ["out_s", "Ohne Bewegung aus nach", 30, 900, 180, "s"],
      ["follow_s", "Nach dem Hinweg aus nach", 0, 120, 20, "s"], ["back_s", "Licht auf dem Rückweg", 10, 600, 60, "s"],
      ["max_s", "Endet spätestens nach", 300, 7200, 1800, "s"]].map(([key, label, min, max, start, unit]) =>
      h(SettingsRow, {key, label}, number({label: `Nachtweg: ${label}`, value: night[key] ?? start, min, max, unit,
        disabled, onChange: v => setPart("night_path", key, v)})))));

  const waking = part("waking");
  tabs.night.push(h(SettingsGroup, {key: "waking", title: "Wecken",
    description: "Läuft, solange Prisma „waking“ meldet und du zuhause bist, auch bei hellem Raum."},
    lampChoice("Wecklicht-Lampen", "Lampen ohne Weißton bekommen den angenäherten Weißton.", waking.lamps ?? [],
      v => setPart("waking", "lamps", v)),
    ...toneRows({name: "Wecklicht",
      tone: waking.tone ?? {kind: "ramp", from_kelvin: 2000, to_kelvin: 4000, duration_s: 1800}, disabled,
      onChange: v => setPart("waking", "tone", v)}),
    ...[["from_percent", "Helligkeit am Anfang", 1, 100, 1, "%"], ["to_percent", "Helligkeit am Ende", 1, 100, 100, "%"],
      ["duration_s", "Dauer des Heller-Werdens", 60, 14400, 1800, "s"]].map(([key, label, min, max, start, unit]) =>
      h(SettingsRow, {key, label}, number({label: `Wecken: ${label}`, value: waking[key] ?? start, min, max, unit,
        disabled, onChange: v => setPart("waking", key, v)})))));

  const brightness = part("brightness");
  const levels = brightness.phases ?? {};
  tabs.looks.push(h(SettingsGroup, {key: "brightness", title: "Helligkeit je Tagesphase",
    description: "Abweichungen je Detailphase stellst du unter „Einstellungen“ ein."},
    ...MAIN.map(([key, label]) => h(SettingsRow, {key, label},
      number({label: `Helligkeit ${label}`, value: levels[key] ?? DAY_PERCENT[key], min: 1, max: 100, unit: "%",
        disabled, onChange: v => setPart("brightness", "phases", {...levels, [key]: v})})))));

  const kelvin = part("kelvin");
  const tones = kelvin.phases ?? {};
  tabs.looks.push(h(SettingsGroup, {key: "kelvin", title: "Farbton je Tagesphase"},
    ...MAIN.flatMap(([key, label]) => toneRows({name: label,
      tone: tones[key] ?? {kind: "static", kelvin: DAY_KELVIN[key]}, disabled,
      onChange: v => setPart("kelvin", "phases", {...tones, [key]: v})})
      .map(row => h("div", {key: `${key}-${row.key}`}, row)))));

  const bath = config.bathroom_lamps ?? [];
  const hallLamps = config.hallway_lamps ?? [];
  const hall = part("hallway");
  tabs.lamps.push(h(SettingsGroup, {key: "areas", title: "Bad und Flur"},
    lampChoice("Badlampen", "Luma schaltet sie nie von selbst ein, nur auf „an“ am Raumtaster.", bath,
      v => set("bathroom_lamps", v)),
    lampChoice("Flurlampen", "Folgen nur dem Bewegungsmelder.", hallLamps, v => set("hallway_lamps", v)),
    ...[["awake", "Flur wach", 4000, 60], ["night", "Flur nachts", 2700, 10]].flatMap(([key, label, k, percent]) => {
      const stage = hall[key] ?? {};
      const change = patch => setPart("hallway", key, {...stage, ...patch});
      return [
        ...toneRows({name: label, tone: stage.tone ?? {kind: "static", kelvin: k}, disabled,
          onChange: v => change({tone: v})}).map(row => h("div", {key: `${key}-${row.key}`}, row)),
        h(SettingsRow, {key: `${key}-percent`, label: `${label}: Helligkeit`},
          number({label: `${label}: Helligkeit`, value: stage.brightness_percent ?? percent, min: 1, max: 100,
            unit: "%", disabled, onChange: v => change({brightness_percent: v})})),
      ];
    })));

  const sources = part("sources");
  const pause = part("pause_light");
  tabs.media.push(h(SettingsGroup, {key: "media", title: "Medien",
    description: "Was während der Wiedergabe gilt: normales Licht, Theater-Mode (Wohnbereich dunkel), Immersiv (Farben vom Bildschirm) oder ein Bildordner."},
    ...SOURCES.map(([key, label]) => {
      const source = sources[key] ?? {};
      const change = patch => {
        const next = {...source, ...patch};
        if (!next.menu) delete next.menu;
        setPart("sources", key, next);
      };
      return h(SettingsRow, {key, label},
        select({label: `${label}: Standard`, value: source.standard ?? "standard", options: choicesFor(key), disabled,
          width: "15rem",
          onChange: v => change({standard: v})}),
        select({label: `${label}: Menü`, value: source.menu ?? "", disabled, width: "15rem",
          options: [["", "Menü: wie Standard"], ...choicesFor(key).map(([k, t]) => [k, `Menü: ${t}`])],
          onChange: v => change({menu: v})}));
    }),
    h(SettingsRow, {label: "Pause-Licht", description: "Anteil an der Helligkeit der Tagesphase."},
      number({label: "Pause-Licht", value: pause.brightness_percent ?? 20, min: 1, max: 100, unit: "%", disabled,
        onChange: v => setPart("pause_light", "brightness_percent", v)})),
    h(SettingsRow, {label: "Pause-Licht nach"},
      number({label: "Pause-Licht Verzögerung", value: pause.delay_s ?? 5, min: 0, max: 60, unit: "s", disabled,
        onChange: v => setPart("pause_light", "delay_s", v)}))));

  const modes = part("modes");
  tabs.media.push(h(SettingsGroup, {key: "modes", title: "Modi"},
    ...[["ceiling_percent", "Deckenlicht bei Arbeitslicht", 1, 100, 100, "%"],
      ["private_time_percent", "Helligkeit bei Private Time und Date", 1, 100, 31, "%"],
      ["homeoffice_percent", "Helligkeit im Homeoffice", 1, 100, 86, "%"],
      ["homeoffice_kelvin", "Farbton im Homeoffice", 1000, 10000, 5000, "K"]].map(([key, label, min, max, start, unit]) =>
      h(SettingsRow, {key, label}, number({label, value: modes[key] ?? start, min, max, unit, disabled,
        onChange: v => setPart("modes", key, v)})))));

  const neutral = part("neutral_wish");
  tabs.media.push(h(SettingsGroup, {key: "start", title: "Anwesenheit und Start"},
    h(SettingsRow, {label: "Anwesenheit unbekannt gilt als"},
      select({label: "Anwesenheit unbekannt gilt als", value: config.unknown_presence ?? "present", disabled,
        options: [["present", "Zuhause"], ["away", "Abwesend"]], onChange: v => set("unknown_presence", v)})),
    h(SettingsRow, {label: "Neutraler Start: Farbtemperatur", description: "Gilt ohne jede gültige Tagesphase."},
      number({label: "Neutraler Farbton", value: neutral.kelvin ?? 4000, min: 1000, max: 10000, unit: "K", disabled,
        onChange: v => setPart("neutral_wish", "kelvin", v)})),
    h(SettingsRow, {label: "Neutraler Start: Helligkeit"},
      number({label: "Neutrale Helligkeit", value: neutral.brightness_percent ?? 50, min: 1, max: 100, unit: "%",
        disabled, onChange: v => setPart("neutral_wish", "brightness_percent", v)}))));

  const timing = part("timing");
  tabs.times.push(h(SettingsGroup, {key: "timing", title: "Zeiten"},
    ...TIMES.map(([key, label, min, max, start]) => h(SettingsRow, {key, label},
      number({label, value: timing[key] ?? start, min, max, unit: key.endsWith("_s") ? "s" : key === "tolerance_percent" ? "%" : "",
        disabled, onChange: v => setPart("timing", key, v)})))));

  const reason = lastDecision?.reasons?.find(item => item.rule_id === "calibration");
  const run = reason?.need;
  const running = run?.status === "running" || run?.status === "ending";
  const blocked = disabled || state !== "active" || !!draft;
  const start = (room, label, count) => h(SettingsRow, {key: room, label},
    h(Button, {type: "button", variant: "outline", disabled: blocked || !count,
      onClick: () => send("calibrate", {action: "start", room})}, `${label} messen`));
  tabs.measure.push(h(SettingsGroup, {key: "measure", title: "Einmessen",
    description: "Luma misst, was jede Lampe zur Raumhelligkeit beiträgt. Starte nachts ohne Tageslicht: Alle Lampen außer den Badlampen gehen nacheinander an und aus. Dafür müssen Schalten und Hoheit in Kaleido an sein."},
    h(SettingsRow, {label: "Wartezeit je Stufe",
      description: "Länger als der Meldeabstand deines Helligkeitssensors."},
      number({label: "Wartezeit je Stufe", value: part("calibration").settle_s ?? 45, min: 10, max: 600, unit: "s",
        disabled, onChange: v => setPart("calibration", "settle_s", v)})),
    reason ? h(SettingsRow, {label: reason.message}) : null,
    draft ? h(SettingsRow, {label: "Speichere zuerst deine Änderungen."}) : null,
    ...(running
      ? [h(SettingsRow, {key: "stop", label: ""},
        h(Button, {type: "button", variant: "outline", disabled: disabled || run.status !== "running",
          onClick: () => send("calibrate", {action: "stop"})}, "Abbrechen"))]
      : [start("living", "Wohnbereich", lampNames.filter(name => !hallLamps.includes(name) && !bath.includes(name)).length),
        start("hall", "Flur", hallLamps.length)]),
    ...Object.entries(run?.skipped ?? {}).map(([name, why]) =>
      h(SettingsRow, {key: `skipped-${name}`, label: `${lampLabel(name)} · ${why}`})),
    run?.unchanged?.length ? h(SettingsRow, {key: "unchanged",
      label: `Rohwert unverändert bei: ${run.unchanged.map(lampLabel).join(", ")}`,
      description: "Entweder erreicht die Lampe den Sensor nicht, oder die Wartezeit ist zu kurz."}) : null,
    ...(run?.export ? exportBlock(run.export) : []),
    run && !running ? h(SettingsRow, {key: "discard", label: ""},
      h(Button, {type: "button", variant: "ghost", disabled: blocked,
        onClick: () => send("calibrate", {action: "discard"})}, "Ergebnis verwerfen")) : null));

  const lightSources = part("light_sources");
  const roles = lightSources.roles ?? {};
  const switches = lightSources.switches ?? {};
  const occasions = lightSources.occasions ?? [];
  const setSources = (name, value) => setPart("light_sources", name, value);
  const lampColour = part("lamp_colour");
  const whiteLamps = lampColour.white_lamps ?? [];
  const fields = lampColour.fields ?? [];
  const profiles = config.colour_profiles ?? [];
  const folderOptions = [["", "Keiner"], ...FOLDERS];

  tabs.colours.push(h(SettingsGroup, {key: "roles", title: "Bildordner",
    description: "Die Ordner legst du in der Integration Bildfarben an und ordnest ihr „Farbraster“ in den Optionen der Kaleido-App zu. Hier sagst du, wofür welcher Ordner gilt. Ohne Ordner bleibt alles weiß."},
    ...ROLES.map(([key, label]) => h(SettingsRow, {key, label},
      select({label, value: roles[key] ?? "", disabled, width: "14rem", options: folderOptions,
        onChange: v => setSources("roles", Object.fromEntries(Object.entries({...roles, [key]: v}).filter(([, x]) => x)))})))));

  tabs.colours.push(h(SettingsGroup, {key: "occasions", title: "Anlässe",
    description: "Name wie in Prisma, Bauplan „Anlässe des Tages“. Gelten mehrere, gewinnt der obere. Ein Anlass geht vor die Jahreszeit."},
    ...occasions.map((entry, i) => h(SettingsRow, {key: i, label: `Anlass ${i + 1}`},
      box("14rem", h(Input, {type: "text", required: true, maxLength: 40, value: entry.name, disabled,
        placeholder: "z. B. Weihnachten", "aria-label": `Name des Anlasses ${i + 1}`,
        onChange: e => setSources("occasions", replaced(occasions, i, {...entry, name: e.target.value}))})),
      select({label: `Ordner für Anlass ${i + 1}`, value: entry.source, disabled, width: "8rem", options: FOLDERS,
        onChange: v => setSources("occasions", replaced(occasions, i, {...entry, source: v}))}),
      h(Button, {type: "button", variant: "ghost", disabled,
        onClick: () => setSources("occasions", without(occasions, i))}, "Entfernen"))),
    h(SettingsRow, {label: ""},
      h(Button, {type: "button", variant: "outline", disabled: disabled || occasions.length >= 12,
        onClick: () => setSources("occasions", [...occasions, {name: "", source: "folder_1"}])}, "Anlass hinzufügen"))));

  tabs.colours.push(h(SettingsGroup, {key: "screens", title: "Bildschirm (Immersiv)",
    description: "Die Quellen legst du in Bildfarben an und ordnest ihr „Farbraster“ in Kaleido als „screen“ und „pc“ zu. Der Schalter „Aktiv“ ist freiwillig wie bei den Ordnern."},
    ...SCREENS.map(([key, label]) => h(SettingsRow, {key, label: `Schalter ${label}`},
      box("16rem", h(Input, {type: "text", pattern: CONTRACT, value: switches[key] ?? "", disabled,
        autoCapitalize: "none", spellCheck: false, placeholder: "z. B. quelle.beispiel",
        "aria-label": `Schalter der Quelle ${label}`, onChange: e => setSources("switches", {...switches, [key]: e.target.value})})))),
    ...[["screen_fade_s", "Überblendung im laufenden Bild", 0, 10, 3, "s"],
      ["screen_jump_ms", "Wechsel bei einem Schnitt", 0, 2000, 400, "ms"],
      ["screen_min_change", "Kleinste Farbänderung, die gesendet wird", 0, 200, 20, ""]].map(([key, label, min, max, start, unit]) =>
      h(SettingsRow, {key, label},
        number({label, value: lightSources[key] ?? start, min, max, unit, disabled, onChange: v => setSources(key, v)})))));

  tabs.colours.push(h(SettingsGroup, {key: "switches", title: "Ordner ein- und ausschalten",
    description: "Vertragsname des Schalters „Aktiv“ in Prisma. Luma schaltet den Ordner nur ein, solange es ihn braucht; in Kaleido braucht er Hoheit wie eine Lampe. Leer lassen, wenn der Ordner immer laufen soll."},
    ...FOLDERS.map(([key, label]) => h(SettingsRow, {key, label},
      box("16rem", h(Input, {type: "text", pattern: CONTRACT, value: switches[key] ?? "", disabled,
        autoCapitalize: "none", spellCheck: false, placeholder: "z. B. quelle.beispiel",
        "aria-label": `Schalter von ${label}`, onChange: e => setSources("switches", {...switches, [key]: e.target.value})}))))));

  tabs.colours.push(h(SettingsGroup, {key: "lamps", title: "Farbe je Lampe",
    description: "Gilt für Lampen, die Farbe können. Jede liest ein Feld des Bildes."},
    ...(lampNames.length ? lampNames.map(name => {
      const field = fields.find(entry => entry.lamp === name)?.field;
      const value = whiteLamps.includes(name) ? "white" : String(field ?? 0);
      return h(SettingsRow, {key: name, label: lampLabel(name)},
        select({label: `Messfeld von ${lampLabel(name)}`, value, disabled, options: FIELDS,
          onChange: v => set("lamp_colour", {
            white_lamps: toggled(whiteLamps, name, v === "white"),
            fields: [...fields.filter(entry => entry.lamp !== name),
              ...(v === "white" || v === "0" ? [] : [{lamp: name, field: Number(v)}])],
          })}));
    }) : [h(SettingsRow, {key: "none", label: "Trage zuerst unter Lampen deine Lampen ein."})])));

  tabs.colours.push(h(SettingsGroup, {key: "profiles", title: "Geräteprofile",
    description: "Lampen mit denselben Eigenheiten. Eine gesperrte Farbe zeigt Luma dort nie, sondern die nächste erlaubte."},
    ...profiles.map((profile, i) => {
      const change = patch => set("colour_profiles", replaced(profiles, i, {...profile, ...patch}));
      const locked = profile.locked ?? [];
      return h("div", {key: i},
        h(SettingsRow, {label: `Profil ${i + 1}`},
          box("14rem", h(Input, {type: "text", required: true, maxLength: 40, value: profile.name, disabled,
            placeholder: "z. B. Stehlampen", "aria-label": `Name von Profil ${i + 1}`,
            onChange: e => change({name: e.target.value})})),
          h(Button, {type: "button", variant: "ghost", disabled,
            onClick: () => set("colour_profiles", without(profiles, i))}, "Entfernen")),
        lampChoice("Lampen", undefined, profile.lamps ?? [], value => change({lamps: value})),
        h(SettingsRow, {label: "Gesperrte Farben"}, box("100%", checks(COLOURS.map(([key, text]) =>
          check({key, label: text, checked: locked.includes(key), disabled,
            onChange: on => change({locked: toggled(locked, key, on)})}))))));
    }),
    h(SettingsRow, {label: ""},
      h(Button, {type: "button", variant: "outline", disabled: disabled || profiles.length >= 8,
        onClick: () => set("colour_profiles", [...profiles, {name: "", lamps: [], locked: []}])}, "Profil hinzufügen"))));

  tabs.colours.push(h(SettingsGroup, {key: "timing", title: "Übergang"},
    h(SettingsRow, {label: "Überblendung zwischen Bildern"},
      number({label: "Überblendung zwischen Bildern", value: lightSources.fade_s ?? 5, min: 0, max: 60, unit: "s",
        disabled, onChange: v => setSources("fade_s", v)})),
    h(SettingsRow, {label: "Schwarzes Bild gilt als Ausfall nach"},
      number({label: "Schwarzes Bild gilt als Ausfall nach", value: lightSources.black_hold_s ?? 30, min: 0, max: 600,
        unit: "s", disabled, onChange: v => setSources("black_hold_s", v)}))));

  const panels = [["state", "Stand"], ["lamps", "Lampen"], ["night", "Nacht"], ["looks", "Licht"],
    ["colours", "Farben"], ["media", "Medien"], ["times", "Zeiten"], ["measure", "Messen"]]
    .map(([value, label]) => ({value, label,
      content: h("div", {style: COLUMN}, ...tabs[value])}));

  return h("form", {onSubmit: save, style: {...COLUMN, gap: "12px", paddingBottom: "8px"}},
    h("div", {style: {display: "flex", alignItems: "center", gap: "10px"}},
      h("img", {src: LOGO, alt: "", width: 40, height: 40}), h("strong", null, "Luma")),
    h(Tabs, {label: "Bereiche von Luma", defaultValue: "state", items: panels}),
    h("div", {style: {position: "sticky", bottom: 0, display: "flex", flexWrap: "wrap", gap: "8px",
      alignItems: "center", padding: "10px 0", background: "var(--background)", borderTop: "1px solid var(--border)"}},
      h(Button, {type: "submit", disabled: disabled || !draft, loading: busy}, "Einstellungen speichern"),
      h(Button, {type: "button", variant: "outline", disabled: busy || !draft,
        onClick: () => { setDraft(null); setMessage(null); }}, "Verwerfen"),
      h("div", {role: "status"}, message ? h(Alert, {tone: message[0]}, message[1])
        : draft ? h("span", {className: "kd-muted"}, "Noch nicht gespeichert.") : null)));
}

// Exactly the bytes of assets/logo.png: Kaleido loads one module per view and no
// other files. A test keeps the two the same.
const LOGO = "data:image/png;base64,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hSgHNgNHgTRgFDDAWCTFoFoiu/x/B3iayK7/Ei4BkCwAJAsA6cK1AgeBLUA+kAmMBPoZjaQYkQX8AvgZHvEnCwDJAkCyAJACqwF2dBUBZcAwwCecpN5UBDwDfI/Ip/8VRiILAMkCQLIAkMI9T3sbsInI0YEZwCAg3Wgk0XPHlq4EfgTcTWSWUpuxyAJAwk0AJUl0x3GBe4DDwItETgq4GbicyPIASeoO2URmIj0LrAcKjUSSLAAkST2juevN+H7gBeAm4DbgEmCq8UgKQTGRsnE7sJbIGv8TxiJJFgCSpN4rAg4Ax4mcvT0fuJ3IjIBZwAQjknSB6oCSrov+/cAbwF4iR/rVGo8kWQBIkoiZpQEFXV/rgdHAHGABsAiYDYwBhgP9gYFGJiX9xX4NkSNHTwLHui769xMpFKuBJmOSJAsASVJsawLyur5WdV3sTwTGAZO7/vdYYASRfQNGETlZII3I5rApXV/n03nGf5Nylq/T/91bSekakzP+7Dztn88cL+Us96nzHP+bi7g/nWf5b1LOc78vxNl+js4zfpaUM/6584z/9kK+95v/Xcdb3N+UgM+xlBCep2+Vaed58usM+NicK8+U8zz/L+bx6HyL5+TZvu+5xnqr/915jj87gFNENuhrILKJaHnXn2VEPunPI1IaFhP5lL/Zl09JsgCQJMW3BiJTeg+f9v8NJnKCQGbXxf9gIqcJnF4CvNUF0OkXk327btcHSD1tjNTzXJy9efvUMy6QOoD2rq9TXf/cedrt3vweqWdcBL15wXPqtNud7WIt9S0uBs9WbqRGWWxw2sVYx1nuU8ppP1Pf034uzlKCdF7AheObGbSfp/hIvYCLynMVEef73lxgPhdSHp154Xz68+B8pVDnWS7iz5ZnxxljpJ72/O172m1SzvE4nK1gOf02Hac9Fh1n+Uo5y3Pr9OdY6lnyOfO/44znfucZvwftRGYGNQH1RD7trybyyX+DF/uSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmSJEmS1KP+fwzyJ+2epmdbAAAAAElFTkSuQmCC";
