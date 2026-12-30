const Legacy = (() => {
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

const FOLDERS = [["spring","Frühling"],["summer","Sommer"],["autumn","Herbst"],["winter","Winter"],["standard","Standardbild"],["sunrise","Sonnenaufgang"]];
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

return function LumaSettings({configuration, revision, readOnly, state, lastDecision, saveSettings,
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
    description: "Bildordner gehören zu Luma. Wähle die Zuordnung für jede Jahreszeit und den Rückfall."},
    ...ROLES.map(([key, label]) => h(SettingsRow, {key, label},
      select({label, value: roles[key] ?? "", disabled, width: "14rem", options: folderOptions,
        onChange: v => setSources("roles", Object.fromEntries(Object.entries({...roles, [key]: v}).filter(([, x]) => x)))})))));

  tabs.colours.push(h(SettingsGroup, {key: "occasions", title: "Anlässe",
    description: "Name wie in Prisma, Bauplan „Anlässe des Tages“. Gelten mehrere, gewinnt der obere. Ein Anlass geht vor die Jahreszeit."},
    ...occasions.map((entry, i) => h(SettingsRow, {key: i, label: `Anlass ${i + 1}`},
      box("14rem", h(Input, {type: "text", required: true, maxLength: 40, value: entry.name, disabled,
        placeholder: "z. B. Weihnachten", "aria-label": `Name des Anlasses ${i + 1}`,
        onChange: e => setSources("occasions", replaced(occasions, i, {...entry, name: e.target.value}))})),
      select({label: `Ordner für Anlass ${i + 1}`, value: entry.source, disabled, width: "8rem", options: folderOptions,
        onChange: v => setSources("occasions", replaced(occasions, i, {...entry, source: v}))}),
      h(Button, {type: "button", variant: "ghost", disabled,
        onClick: () => setSources("occasions", without(occasions, i))}, "Entfernen"))),
    h(SettingsRow, {label: ""},
      h(Button, {type: "button", variant: "outline", disabled: disabled,
        onClick: () => setSources("occasions", [...occasions, {name: "", source: ""}])}, "Anlass hinzufügen"))));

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
      h(Button, {type: "button", variant: "outline", disabled: disabled,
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
})();
