const toneText=t=>t.kind==="static"?t.kelvin+" K":t.from_kelvin+" → "+t.to_kelvin+" K · "+timeText(t.duration_s??t.interval_s)+(t.transition_s==null?"":" · Übergang "+timeText(t.transition_s))
const toneControl=(name,tone,onChange)=>{
 const number=({label,value,min,max,unit,onChange})=>numberField(label,value,onChange,min,max,unit)
 const select=({label,value,options,onChange})=>picker(label,value,options,onChange)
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
    number({label, value:value[key],min,max,unit,onChange:v=>set({[key]:v})});
  return [
    select({label:"Art des Farbtons",value:kind,onChange:change,
      options:[["static","Fest"],["ramp","Verlauf"],["swing","Pendeln"]]}),
    kind === "static" ? field("kelvin", "Farbtemperatur", 1000, 10000, "K") : null,
    kind !== "static" ? field("from_kelvin", "Start", 1000, 10000, "K") : null,
    kind !== "static" ? field("to_kelvin", "Ziel", 1000, 10000, "K") : null,
    kind === "ramp" ? field("duration_s", "Dauer", 60, 14400, "s") : null,
    kind === "swing" ? field("interval_s", "Intervall", 30, 3600, "s") : null,
    kind === "swing" ? field("transition_s", "Übergang", 0, 3600, "s") : null,
  ].filter(Boolean);
}
const toneBox=(c,path,label)=>stack(...toneControl(label,readPath(c.cfg,path),v=>c.set(path,v,label,toneText)))
function toneStrip(t){
 const colors=t.kind==="static"?[t.kelvin]:[t.from_kelvin,t.to_kelvin]
 return h("span",{className:"lu-temperature","aria-hidden":true,style:{background:"linear-gradient(90deg,"+lightColor(colors[0])+","+lightColor(colors.at(-1))+")"}})
}
function phasesPage(c){
 const gs=c.cfg.groups||[],ts=c.cfg.tones||{},choices=c.cfg.tone_choices||{}
 const maxDefault={morning:100,day:100,evening:80,night:50}
 const floor=Math.max(15,c.cfg.light_sources?.screen_min_brightness_percent??15)
 function row(main,key){
 const detail=!!key,id=key||main,name=detail?PHASES[id]:MAIN_NAMES[id]+" · Vorgabe"
 const part=detail?"details":"phases",bp=["brightness",part,id],kp=["kelvin",part,id]
 const b=readPath(c.cfg,bp),t=readPath(c.cfg,kp),base=c.cfg.brightness.phases[main]
 const own=!detail||!Object.hasOwn(MAIN_NAMES,id),choice=own&&choices[id],inherited=ts[choices[main]]||c.cfg.kelvin.phases[main]
 const shown=ts[choice]||t||inherited
 const allowed=g=>g.release?.[part]?.[id]??g.release?.phases?.[main]??true
 const capPath=["immersive_cap",part,id],cap=readPath(c.cfg,capPath)
 const inheritedCap=readPath(c.cfg,["immersive_cap","phases",main])??maxDefault[main]
 const controls=stack(numberField("Helligkeit "+name,b??base,v=>c.set(bp,v,name+" · Helligkeit",x=>x+" %"),1,100,"%"),
 numberField("Höchsthelligkeit bei Immersiv",Math.max(floor,cap??inheritedCap),v=>c.set(capPath,v,name+" · Höchsthelligkeit bei Immersiv",x=>x+" %"),floor,100,"%"),
 detail&&cap!=null&&btn("Höchsthelligkeit der Hauptphase nutzen",()=>c.set(capPath,undefined,name+" · Höchsthelligkeit bei Immersiv")),
 detail&&btn("Helligkeit übernehmen",()=>c.set(bp,undefined,name+" · Helligkeit"),b==null),
 own&&picker("Weißton",choice||"",[["","Eigener Wert"],...Object.keys(ts).map(k=>[k,k])],v=>c.set(["tone_choices",id],v||undefined,name+" · Weißton")),
 !choice&&stack(...toneControl(name,shown,v=>c.set(kp,v,name+" · Weißton",toneText))),
 detail&&btn("Weißton übernehmen",()=>{c.set(kp,undefined,name+" · Weißton",toneText);if(choice)c.set(["tone_choices",id],undefined,name+" · Vorlage")},!choice&&!t),
 ...gs.map((g,i)=>{
 if(!groupLink(c,g.contract))return null
 const path=["groups",i,"release",part,id],label=name+" · "+groupName(c,g.contract)
 return line(check(groupName(c,g.contract),allowed(g),v=>c.set(path,v,label)),detail&&btn("Übernehmen",()=>c.set(path,undefined,label),readPath(c.cfg,path)==null))
 }))
 return h("details",{className:"lu-phase"},h("summary",null,bold(detail?name+" · Ändern":"Vorgabe ändern"),
 h("span",{className:"lu-level"},h("progress",{value:b??base,max:100,"aria-label":"Vorschau der Helligkeit für "+name}),(b??base)+" %"+(detail?b==null?" geerbt":" eigen":"")),
 h("span",{className:"lu-level"},toneStrip(shown),toneText(shown)+(detail?choice||t?" eigen":" geerbt":"")),
 (!detail||cap!=null)&&note("Immersiv höchstens "+Math.max(floor,cap??inheritedCap)+" %"),
 detail&&note(gs.filter(g=>groupLink(c,g.contract)&&allowed(g)).map(g=>groupName(c,g.contract)+(g.release?.details?.[id]==null?" (geerbt)":" (eigen)")).join(", ")||"Keine Gruppe freigegeben")),controls)
 }
 return stack(note("Freigabe erlaubt das Einschalten. Die Vorschau zeigt sofort, welche Werte sich ändern und welche eigenen Werte bleiben."),grid(...Object.keys(MAIN_NAMES).map((m,i)=>box(MAIN_NAMES[m],row(m),...Object.keys(PHASES).slice([0,3,7,11][i],[3,7,11,12][i]).map(k=>row(m,k))))))
}
function groupsPage(c){
 const gs=c.cfg.groups||[],available=c.p.lightGroups
 if(!available)return note("Die Gruppen werden geladen …")
 if(!available.length)return box("Noch keine Lichtgruppe",note("Öffne in Prisma Verträge → Vertrag anlegen → Lichtgruppe. Gib ihr einen Namen und wähle ihre Lampen aus. Dann erscheint sie hier."))
 const bound=item=>item.slot||(groupLink(c,item.id)?item.id:null)
 async function toggle(item,on){
 let key=bound(item)
 if(on&&!item.slot){
 await c.p.selectGroup(item.id,true)
 // The host may reserve a missing contract. Never guess which slot it picked.
 for(let i=0;i<40;i++){
 key=c.latestProps.current.lightGroups?.find(g=>g.id===item.id)?.slot
 if(key)break
 await wait(50)
 }
 }
 if(!key)throw Error("Prüfe die Verknüpfung.")
 const groups=on?gs.some(g=>g.contract===key)?gs:[...gs,{contract:key}]:gs.filter(g=>g.contract!==key)
 if(!same(gs,groups))await c.p.saveSettings({...c.cfg,groups},c.p.revision)
 if(!on&&item.slot)await c.p.selectGroup(item.id,false)
 }
 const write=v=>c.set(["groups"],v,"Lichtgruppen",xs=>xs.map(g=>groupName(c,g.contract)+" "+(g.nudge_percent||0)+" %"+(g.living?" Wohnbereich":"")+(g.ceiling?" Decke":"")).join(", ")||"Keine")
 return stack(note("Tippe auf eine Gruppe. Eine Lampe darf in mehreren Gruppen sein."),
 grid(...available.map(g=>box(null,check(g.name,gs.some(x=>x.contract===bound(g)),on=>c.perform(()=>toggle(g,on)),c.locked||c.dirty),note(namesOf(c)(g.members))))),
 grid(...gs.map((g,i)=>{
 if(!groupLink(c,g.contract))return null
 const k=g.contract,xs=groupMembers(c,k),set=(a,v)=>c.set(["groups",i,a],v,groupName(c,k)+" · "+c.spec.groups.items.properties[a].title)
 return box("Einstellungen · "+groupName(c,k),note(namesOf(c)(xs)),xs.some(x=>gs.some(y=>y!==g&&groupMembers(c,y.contract).includes(x)))&&note("Diese Lampen dürfen auch in anderen Gruppen sein."),
 numberField("Helligkeitskorrektur",g.nudge_percent??0,v=>set("nudge_percent",v),-50,50,"%"),
 check("Gehört zum Wohnbereich",g.living,v=>set("living",v)),check("Deckenlicht",g.ceiling,v=>set("ceiling",v)),order(gs,i,write,false))
 })))
}
function occasionsPage(c){
 const s=c.cfg.light_sources,xs=s.occasions||[],add=[...new Set([...c.spec.light_sources.default.occasions.map(x=>x.name),...c.o.occasions||[]])].filter(n=>!xs.some(x=>x.name===n))
 const write=v=>c.set(["light_sources","occasions"],v,"Rangfolge",a=>a.map(x=>x.name+" · "+folderName(c)(x.source)).join(", "))
 return stack(box("Höchster Rang zuerst",picker("Anlass hinzufügen","",[["","Bitte wählen"],...add.map(n=>[n,n])],name=>name&&write([...xs,{name,source:""}]),!add.length),
 ...xs.map((x,i)=>split(folderPick(c,["light_sources","occasions",i,"source"],x.name),order(xs,i,write)))),
 grid(...seasons.map(k=>{
 const ws=s.weekly?.[k]||[],set=v=>c.set(["light_sources","weekly",k],v,EFFECT[k],a=>a.map(folderName(c)).join(", ")||"Keine Varianten")
 return box(EFFECT[k],folderPick(c,["light_sources","roles",k],EFFECT[k]),note("Varianten wechseln ab Kalenderwoche 1 der Reihe nach."),
 ...ws.map((w,i)=>line(bold(folderName(c)(w)),order(ws,i,set))),picker("Variante hinzufügen","",[["","Bitte wählen"],...foldersOf(c)],v=>v&&set([...ws,v])))
 }),box("Rückfall",folderPick(c,["light_sources","roles","standard"],"Standardbild"))))
}
const modesPage=c=>stack(box("Besondere Zeiten",note("Ohne Lampenauswahl verwenden Arbeitslicht und Homeoffice die Deckenlichtgruppen."),
 picker("Vorlage für Private Time und Date",c.cfg.modes?.private_source??"private-time",
 [["private-time","Private Time · Rottöne"],["immersive","Immersiv"],["white","Weiß der Tagesphase"],...foldersOf(c)],
 value=>c.set(["modes","private_source"],value,"Vorlage für Private Time und Date",folderName(c))),
 grid(...Object.entries(c.spec.modes.properties).filter(([k])=>k!=="private_source").map(([k,s])=>s.type==="array"?lampChecks(c,["modes",k],s.title):numeric(c,["modes",k])))),btn("Lichtgruppen",()=>c.go("groups")))
const routine=(c,k,title,...extras)=>grid(box(null,lampChecks(c,[k,"lamps"],"Lampen"),...extras),box("Verlauf",toneBox(c,[k,"tone"],title),...Object.keys(c.spec[k].properties).slice(2).map(x=>numeric(c,[k,x]))))
const nightPage=c=>routine(c,"night_path","Nachtweg")
const wakePage=c=>routine(c,"waking","Wecken",folderPick(c,["light_sources","roles","sunrise"],"Sonnenaufgang"))
const hallPage=c=>grid(box("Flur",lampChecks(c,["hallway_lamps"],"Flurlampen"),...["awake","night"].map(k=>stack(bold(TERMS[k]),toneBox(c,["hallway",k,"tone"],TERMS[k]),numeric(c,["hallway",k,"brightness_percent"],"Helligkeit"))),numeric(c,["timing","hallway_off_s"])),box("Bad",lampChecks(c,["bathroom_lamps"],"Badlampen"),numeric(c,["timing","bathroom_limit_s"])))
