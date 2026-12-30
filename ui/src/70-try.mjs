const YES_NO = [["yes", "Ja"], ["no", "Nein"]];
const SIMULATE = [
  ["where", "Ort", [["home", "Zuhause"], ["away", "Weg"], ["parents", "Bei den Eltern"]]],
  ["dark", "Dunkel", YES_NO],
  ["phase", "Tagesphase", [["early_morning","Früher Morgen"],["morning", "Morgen"], ["late_morning","Später Morgen"],["forenoon","Vormittag"],["midday", "Mittag"],["afternoon","Nachmittag"], ["late_afternoon", "Später Nachmittag"],
    ["early_evening","Früher Abend"], ["evening", "Abend"], ["late_evening", "Später Abend"],["early_night","Frühe Nacht"], ["night", "Nacht"]]],
  ["sleep", "Schlaf", [["awake", "Wach"], ["pre_sleep","Vor dem Schlafen"],["sleep", "Schläft"], ["waking", "Wird geweckt"]]],
  ["media", "Führendes Gerät", [["tv", "Fernseher"], ["appletv", "Apple TV"], ["ps5", "PlayStation 5"],
    ["nintendo", "Nintendo"], ["pc", "PC"], ["homepods", "HomePods"]]],
  ["playback", "Wiedergabe", [["playing", "Läuft"], ["paused", "Pause"], ["menu", "Menü"], ["idle", "Aus"]]],
  ["work", "Arbeitslicht", YES_NO], ["private", "Private Time", YES_NO],
  ["homeoffice", "Homeoffice", YES_NO], ["motion", "Bewegung im Flur", YES_NO],
];
const flags = values => Object.fromEntries(Object.entries(values).filter(([, value]) => value)
  .map(([key, value]) => [key, value === "yes" ? true : value === "no" ? false : value]));
function testBanner(c){
 const run=c.reasons.find(x=>x.rule_id==="test_mode")
 return run&&box("Test läuft",note(run.message),btn("Jetzt beenden",()=>c.ask("Test beenden?","Danach gelten wieder die aktuellen Regeln.","Beenden",()=>c.send("test",{action:"stop"})),c.lockHint))
}
function TargetLamps({c,ids,selected,set}){
 const choices=(c.cfg.groups||[]).filter(g=>groupLink(c,g.contract)&&groupMembers(c,g.contract).some(k=>ids.includes(k)))
 return stack(bold("Lampen auswählen"),line(btn("Alle",()=>set(ids)),btn("Keine",()=>set([])),
 ...choices.map(g=>btn(groupName(c,g.contract),()=>set(ids.filter(k=>groupMembers(c,g.contract).includes(k)))))),
 ...ids.map(k=>check(titleOf(c,k),selected.includes(k),on=>set(toggled(selected,k,on)))),!ids.length&&note("Für diese Auswahl sind keine passenden Lampen vorhanden."))
}
function FolderTest({c}){
 const options=foldersOf(c),[key,choose]=useState(options.some(x=>x[0]===c.scope)?c.scope:"standard"),[selected,set]=useState([])
 const ids=lampIds(c).filter(k=>c.o.actual?.[k]?.colour),lamps=selected.filter(k=>ids.includes(k)),f=c.folders.find(x=>x.key===key)
 const steps=(f?.total||supplied[key]?.length||1)*(c.cfg.light_sources.wander?.includes(key)?5:1)
 return withAction(btn("Vorlage starten",()=>c.event("test",{action:"folder",folder:key,lamps},"Vorlage auf den Lampen testen?"),c.actionHint||!lamps.length&&"Wähle zuerst eine Farblampe aus.",primary(c)),
 grid(box("Gespeicherte Vorlage",picker("Vorlage",key,options,choose),h(Thumbnail,{c,f:f||{key},index:0}),note(steps===1?"Fester Look":steps+" Schritte · "+duration(steps*(f?.interval_ms||15000))),
 note("Während des Tests sind die ausgewählten Lampen aus der Automatik genommen. Ende nach 60 Minuten ohne Änderung.")),
 box("Testlampen",h(TargetLamps,{c,ids,selected,set}))))
}
function Measure({c}){
 const [room,choose]=useState("living"),[selected,set]=useState([])
 const ids=lampIds(c).filter(k=>!(c.cfg.bathroom_lamps||[]).includes(k)&&!!c.cfg.hallway_lamps?.includes(k)===(room==="hall"))
 const lamps=selected.filter(k=>ids.includes(k))
 const reason=c.reasons.find(x=>x.rule_id==="calibration"),run=reason?.need,running=["running","ending"].includes(run?.status)
 const value=run?.export&&JSON.stringify(run.export,null,2)
 return withAction(running?btn("Abbrechen",()=>c.event("calibrate",{action:"stop"},"Messung abbrechen?"),c.lockHint):btn("Messung starten",()=>c.event("calibrate",{action:"start",room,lamps},"Helligkeitsstufen nacheinander messen?"),c.actionHint||!lamps.length&&"Wähle eine Lampe zum Messen aus.",primary(c)),
 grid(box("Nachts in Weiß messen",note("Der Sensor sieht auch das Lampenlicht. Einmessen verhindert, dass sich das Licht dadurch selbst ausschaltet."),btn("Später",c.step?c.toSetup:c.back),note("Ohne Tageslicht starten. Die übrigen Lampen außer Bad werden für die Messung ausgeschaltet. Wähle eine Wartezeit über dem Meldeabstand des Sensors."),
 picker("Raum",room,[["living","Wohnbereich"],["hall","Flur"]],v=>{choose(v);set([])},running),
 h(TargetLamps,{c,ids,selected,set}),numeric(c,["calibration","settle_s"])),
 box("Ergebnis",note(reason?.message?.replace(/room\.dark Version 2/g,"Helligkeitssensor")||"Noch keine Messung."),
 ...Object.entries(run?.skipped||{}).map(([k,why])=>warn(titleOf(c,k)+" · "+why)),
 !!run?.unchanged?.length&&warn("Keine Änderung am Sensor · "+namesOf(c)(run.unchanged)),
 value&&stack(note("Übernimm die Kurven in Prisma. Luma schreibt dort nichts."),h("textarea",{readOnly:true,rows:10,value,"aria-label":"Ergebnis des Einmessens",onFocus:e=>e.target.select()}),
 btn("Kopieren",async()=>{try{await navigator.clipboard.writeText(value);c.notify("Ergebnis kopiert.")}catch{c.notify("Markiere das Ergebnis und kopiere es von Hand.")}})),
 run&&!running&&btn("Ergebnis verwerfen",()=>c.ask("Ergebnis verwerfen?","Die Messwerte werden gelöscht.","Verwerfen",()=>c.send("calibrate",{action:"discard"})),c.lockHint))))
}
function Simulation({c}){
 const [values,set]=useState({}),change=(k,v)=>set({...values,[k]:v})
 const args=flags(values)
 if(values.clock){
 const now=new Date(),[hour,minute]=values.clock.split(":").map(Number)
 now.setHours(hour,minute,0,0);args.clock=now.toISOString().slice(11,16)
 }
 const active=c.reasons.some(x=>x.need?.kind==="simulation")
 return withAction(btn("Simulation starten",()=>c.event("test",{action:"simulate",values:args},"Simulation mit echten Lampen starten?"),c.actionHint||c.setupHint||!Object.keys(args).length&&"Wähle zuerst einen Wert aus, etwa die Tagesphase.",primary(c)),
 grid(box("Eingänge",note("Leere Felder folgen dem echten Stand. Das Auswählen sendet keine Befehle."),
 ...SIMULATE.map(([k,label,options])=>picker(label,values[k]||"",[["","Wie echt"],...k==="phase"?Object.entries(PHASES):options],v=>change(k,v))),
 field("Uhrzeit in Ortszeit",h(Input,{type:"time","aria-label":"Uhrzeit in Ortszeit",value:values.clock||"",onChange:e=>change("clock",e.target.value)}))),
 box("Simulation mit echten Lampen",note("Diese Simulation verwendet eine Kopie des Zustands. Sie endet nach einer Stunde, bei Neustart oder Fehler. Die Anwesenheitssimulation findest du unter Verwaltung."),
 note("Für eine reine Offline-Auswertung fehlt die Verbindung zum Regeltest ohne Schalten."),btn("Offline auswerten",null,true),
 active&&stack(...Object.entries(c.rows).map(([k,r])=>note(titleOf(c,k)+" · "+r.reason))))))
}
