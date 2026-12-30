const duration=ms=>ms<60000?ms/1000+" s":Math.floor(ms/60000)+" min "+Math.floor(ms%60000/1000)+" s"
function Cover({data}){
 const ref=useRef(null),[failed,fail]=useState(false)
 useEffect(()=>{
 let alive=true
 const bytes=Uint8Array.from(atob(data),x=>x.charCodeAt(0))
 createImageBitmap(new Blob([bytes],{type:"image/jpeg"})).then(bitmap=>{
 if(alive)ref.current.getContext("2d").drawImage(bitmap,0,0,256,144)
 bitmap.close()
 }).catch(()=>{if(alive)fail(true)})
 return ()=>{alive=false}
 },[data])
 return failed?note("Vorschau fehlt. Lies die Bilder erneut ein."):h("canvas",{ref,"aria-label":"Erstes Bild in der Vorlage",role:"img",width:256,height:144,className:"lu-cover"})
}
const picture=data=>h(Cover,{key:data,data})
const strip=colors=>h("div",{style:{display:"flex",minHeight:32,borderRadius:8,overflow:"hidden"}},...colors.map(background=>h("span",{style:{background,flex:1}})))
function Raster({data}){
 const ref=useRef(null)
 useEffect(()=>{if(!data)return
 const ctx=ref.current.getContext("2d"),im=ctx.createImageData(32,18),s=atob(data)
 for(let i=0;i<576;i++){for(let j=0;j<3;j++)im.data[4*i+j]=s.charCodeAt(3*i+j);im.data[4*i+3]=255}
 ctx.putImageData(im,0,0)
 },[data])
 return h("canvas",{ref,width:32,height:18,style:{width:"100%",maxWidth:240,imageRendering:"pixelated"}})
}
function Thumbnail({c,f,index}){
 const [data,set]=useState(null)
 useEffect(()=>{let alive=true;if(f.revision&&(index||!f.thumbnail))c.p.previewFrame(f.key,f.revision,index).then(x=>alive&&set(x)).catch(()=>alive&&set(null));return()=>{alive=false}},[f.key,f.revision,index,f.thumbnail])
 if(index===0&&f.thumbnail)return picture(f.thumbnail)
 return f.revision?data?stack(h(Raster,{data}),note("Nur die Lichtfarben sind gespeichert. Lies die Bilder für eine Vorschau erneut ein.")):note("Vorschau nicht verfügbar"):strip((supplied[f.key]?.[index]||[]).map(hex))
}
function usages(c,k){
 const s=c.cfg.light_sources,used=[]
 for(const [role,id] of Object.entries(s.roles||{}))if(k===id)used.push(EFFECT[role])
 for(const [role,list] of Object.entries(s.weekly||{}))if(list.includes(k))used.push(EFFECT[role]+" · Wochenwechsel")
 for(const x of s.occasions||[])if(x.source===k)used.push(x.name)
 for(const [d,x] of Object.entries(c.cfg.sources||{}))for(const a of ["standard","menu"])if(x[a]===k)used.push(DEVICES[d]+(a==="menu"?" · Menü":" · Standard"))
 for(const [name,id] of Object.entries(c.cfg.look_effects||{}))if(id===k)used.push("Lichtwahl · "+name)
 if(s.wander?.includes(k))used.push("Farben wandern")
 if(c.o.look===k)used.push("Laufender Titel")
 return used
}
function folderInfo(f,wander){
 const n=f.total*(wander?5:1)
 return n===1?"Fester Look":duration(n*f.interval_ms)+" · Schritt "+(1+Math.floor(Date.now()/f.interval_ms)%n)+" von "+n
}
function Folders({c}){
 const [key,choose]=useState(""),[draft,edit]=useState(null),[idx,seek]=useState(0),[error,fail]=useState(""),[busy,waitFor]=useState(false)
 const all=foldersOf(c).map(([key,name])=>c.folders.find(f=>f.key===key)||{key,name,revision:0,interval_ms:15000,fade_ms:5000,total:supplied[key]?.length||1})
 const f=all.find(x=>x.key===key),wander=c.cfg.light_sources.wander||[],used=usages(c,key)
 function open(x){choose(x.key);seek(0);fail("");edit({key:x.key,revision:x.revision,name:x.name,interval_ms:x.interval_ms,fade_ms:x.fade_ms})}
 if(!draft)return stack(h("div",{className:"lu-action"},btn("Neue Vorlage",()=>open({key:"folder_"+crypto.randomUUID().replaceAll("-",""),revision:0,name:"",interval_ms:15000,fade_ms:5000}),c.lockHint,primary(c))),
 h("div",{className:"lu-pairs"},...all.map(x=>box(x.name,h(Thumbnail,{c,f:x,index:0}),x.revision?note(x.total+" Bilder · "+folderInfo(x,wander.includes(x.key))):note("Fünf Farbflächen, noch keine Bilder"),note(supplied[x.key]?"Geschützt · austauschbar":"Eigene Vorlage"),btn("Öffnen",()=>open(x)),!x.revision&&btn("Eigene Bilder hinzufügen",()=>open(x),c.lockHint)))))
 const frames=draft.frames,n=frames?.length||f?.total||0
 async function write(change){
 try{const items=await c.p.saveSequence(change);c.loadFolders(items);const saved=items.find(x=>x.key===key)
 if(saved)open(saved);else edit(null);c.notify(change.delete?"Vorlage gelöscht.":"Vorlage gespeichert.")}
 catch{fail("Vorlage nicht bestätigt. Lade die Liste neu und prüfe den Stand.")}
 }
 const patch=values=>edit({...draft,...values})
 const valid=draft.name.trim()&&draft.interval_ms>=1000&&draft.fade_ms>=0&&draft.fade_ms<=draft.interval_ms&&!!(frames||draft.revision)
 async function files(e){
 const selected=Array.from(e.target.files);if(!selected.length)return
 waitFor(true);fail("");seek(0)
 try{let thumbnail;const frames=await importFrames(selected,data=>{thumbnail=data});patch({frames,thumbnail})}catch(err){patch({frames:undefined,thumbnail:undefined});fail(err.message)}finally{waitFor(false)}
 }
 return stack(btn("Zur Vorlagenliste",()=>edit(null),busy),grid(box("Durchsuchen",note("Luma speichert die Lichtfarben und ein kleines Bild vom ersten Foto. Die Originale bleiben bei dir."),field("ZIP oder Bilder",h("input",{type:"file",multiple:true,accept:".zip,.png,.jpg,.jpeg,.bmp,.webp",onChange:files,disabled:busy})),busy&&note("Prüfe alle Bilder …"),error&&warn(error),
 n>0&&stack(!frames&&!f?.revision?note("Fünf Farbflächen, noch keine Bilder"):note(n+" Bilder · "+folderInfo({...draft,total:n},wander.includes(key))),frames?!idx&&draft.thumbnail?picture(draft.thumbnail):h(Raster,{data:frames[idx]}):h(Thumbnail,{c,f,index:idx}),
 line(btn("Vorheriges",()=>seek(idx-1),idx===0),bold((idx+1)+" / "+n),btn("Nächstes",()=>seek(idx+1),idx>=n-1)),
 n>1&&line(...[-1,1].map(d=>btn(d<0?"Hoch":"Runter",async()=>{
 waitFor(true)
 try{const a=frames?.slice()||[];if(!frames)for(let i=0;i<n;i++)a.push(await c.p.previewFrame(key,f.revision,i))
 a.splice(idx+d,0,...a.splice(idx,1));patch({frames:a,thumbnail:idx===0||idx+d===0?undefined:draft.thumbnail||f.thumbnail});seek(idx+d)}catch{fail("Bildfolge konnte nicht geladen werden.")}finally{waitFor(false)}
 },busy?waitHint:!frames&&!f?.revision?"Füge zuerst eigene Bilder hinzu.":idx+d<0||idx+d>=n))))),
 box("Übernahme",textField("Name der Vorlage",draft.name,v=>patch({name:v})),numberField("Wechselintervall",draft.interval_ms/1000,v=>patch({interval_ms:v*1000}),1,2147483,"s",.001),numberField("Überblendung",draft.fade_ms/1000,v=>patch({fade_ms:v*1000}),0,draft.interval_ms/1000,"s",.001),
 f&&!f.revision&&!frames&&note("Zum Ersetzen oder Ändern der Bildzeiten zuerst eigene Bilder auswählen."),
 btn("Vorlage übernehmen",()=>c.ask("Vorlage übernehmen?",(f?f.name+" · "+f.total+" Bilder":"Neu")+" → "+draft.name+" · "+n+" Bilder, Wechsel nach "+duration(draft.interval_ms)+", Übergang "+duration(draft.fade_ms),"Jetzt übernehmen",()=>write(draft)),c.lockHint||busy&&waitHint||c.dirty&&saveHint||!valid&&"Wähle Bilder und einen Namen. Die Überblendung darf höchstens so lange wie der Bildwechsel dauern."))),
 f&&box("Verwendung",check("Farben wandern",wander.includes(key),on=>c.set(["light_sources","wander"],toggled(wander,key,on),"Farben wandern",xs=>xs.map(folderName(c)).join(", ")||"Aus")),
 note(used.join(", ")||"Keine Verwendung"),picker("Anlass zuordnen","",[["","Bitte wählen"],...(c.cfg.light_sources.occasions||[]).map((x,i)=>[String(i),x.name])],v=>{if(v!==""){c.set(["light_sources","occasions",+v,"source"],key,"Anlass",folderName(c));c.go("occasions")}}),
 pages.folderTest&&btn("Vorlage testen",()=>{c.setScope(key);c.go("folderTest")}),!supplied[key]&&btn("Löschen",()=>c.ask("Vorlage löschen?",f.name+" · Keine Verwendung.","Endgültig löschen",()=>write({key,revision:f.revision,delete:true})),c.lockHint||c.dirty&&saveHint||used.length>0&&"Die Vorlage wird noch benutzt. Wähle dort zuerst eine andere aus.")))
}
const fieldNames=["Gesamtbild","Vorn oben","Rechts vorn","Rechts hinten","Hinten unten","Links"]
const rotateAreas=areas=>areas.map(([l,t,r,b])=>[r,b,l,t].map(v=>Number((1-v).toFixed(12))))
const moveLamp=(xs,lamp,field,on)=>[...xs.filter(x=>x.lamp!==lamp),...on?[{lamp,field}]:[]]
function directionPage(c){
 const s=c.cfg.lamp_colour||{},white=s.white_lamps||[],fields=s.fields||[]
 const ids=lampIds(c).filter(k=>c.o.actual?.[k]?.colour)
 const tv=c.cfg.screens?.screen?.areas||defaultAreas,pc=c.cfg.screens?.pc?.areas||defaultAreas
 const opposite=same(pc,rotateAreas(tv))
 const write=xs=>c.set(["lamp_colour","fields"],xs,"Plätze",vs=>vs.map(x=>titleOf(c,x.lamp)+" · "+x.field).join(", ")||"Gesamtbild")
 function turn(on){
 const apply=()=>{
 c.set(["screens","pc","areas"],on?rotateAreas(tv):tv,"Messfelder Monitor",v=>same(v,tv)?"Wie Fernseher":"Gegenüber")
 if(s.pc_fields?.length)c.set(["lamp_colour","pc_fields"],[],"Monitor übernimmt die Plätze")
 }
 if(s.pc_fields?.length||!same(pc,defaultAreas)&&!same(pc,tv)&&!opposite)c.ask("Eigene Monitorfelder ersetzen?","Der Monitor übernimmt die Plätze und Messfelder vom Fernseher. Zuschnitte für einzelne Titel bleiben erhalten.","Ersetzen",apply)
 else apply()
 }
 return stack(box("Lampen am Bildschirm",note("Tippe eine Lampe an, um sie hierher zu holen. Ohne Platz bekommt sie die Farbe des ganzen Bildes."),btn("Lampen auswählen",()=>c.go("lamps"))),
 grid(...[tv,pc].map((areas,i)=>{
 const label=i?"Monitor":"Fernseher",placed=i&&s.pc_fields?.length?s.pc_fields:fields
 const names=j=>placed.filter(a=>a.field===j+1).map(a=>titleOf(c,a.lamp))
 const reverse=i&&opposite
 return box(label,i?check("Steht dem Fernseher gegenüber",opposite,turn):note("Blick zum Bildschirm"),fieldPreview(areas),
 h("div",{className:"lu-map",role:"group","aria-label":"Blick von deinem Sitzplatz",style:{minHeight:(340+Math.max(0,...areas.map((_,j)=>names(j).length-1))*75)+"px"}},
 h("strong",{className:"lu-screen"},label),h("span",{className:"lu-seat"},"↑ Sitzplatz"),
 ...[[50,27],[82,32],[82,76],[50,88],[17,54]].map(([x,y],j)=>h("span",{className:"lu-point",style:{left:(reverse?100-x:x)+"%",top:(reverse?115-y:y)+"%"}},bold(j+1),names(j).join(", ")||(reverse?["Hinten","Links hinten","Links vorn","Vorn","Rechts"]:["Vorn","Rechts vorn","Rechts hinten","Hinten","Links"])[j]))),
 !!i&&!!s.pc_fields?.length&&btn("Fernseher übernehmen",()=>turn(opposite)))
 })),
 grid(...fieldNames.slice(1).map((label,j)=>box("Platz "+(j+1)+" · "+label,...ids.map(l=>check(titleOf(c,l),fields.some(a=>a.lamp===l&&a.field===j+1),on=>write(moveLamp(fields,l,j+1,on)),white.includes(l))))),
 box("Nur Weiß",...ids.map(l=>check(titleOf(c,l),white.includes(l),on=>c.set(["lamp_colour","white_lamps"],toggled(white,l,on),"Nur Weiß",namesOf(c)))))))
}
const weekdays=["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"]
function lightColor(v){
 if(!Array.isArray(v))return typeof v==="number"?v<3500?"#ffce87":v<4500?"#fff0cc":v<5800?"#f5f7ff":"#c3dcff":"#eeeeee"
 const [x,y]=v,z=1-x-y,r=3.24*x-1.54*y-.5*z,g=-.97*x+1.88*y+.04*z,b=.056*x-.204*y+1.057*z
 return hex([r,g,b].map(n=>Math.round(255*Math.sqrt(Math.max(0,n)/Math.max(r,g,b,.001)))))
}
function Evenings({c}){
 const [days,update]=useState(null),[error,fail]=useState(false)
 const statuses=c.reasons.find(r=>r.need?.weekdays)?.need.weekdays
 const signature=c.reasons.find(r=>r.rule_id==="presence_sim"&&r.message.startsWith("Wochentage"))?.message
 useEffect(()=>{let alive=true;(async()=>{
 const rows={};let after
 do{const page=await c.p.dataPage("evenings",after);Object.assign(rows,page.rows);after=page.next}while(after&&alive)
 const result={}
 for(const [date,entry] of Object.entries(rows).sort()){
 if(!entry.end||!entry.ticks)continue
 const i=(new Date(date+"T12:00:00").getDay()+6)%7
 result[i]={date,end:entry.end,frames:entry.ticks.flatMap((_,j)=>rows[date+":"+j]?.frames||[])}
 }
 if(alive)update(result)
 })().catch(()=>alive&&fail(true));return()=>{alive=false}},[signature])
 return stack(box("Ersatzabend",check("Anwesenheitssimulation",c.cfg.presence_simulation,v=>c.set(["presence_simulation"],v,"Anwesenheitssimulation")),
 field("Ende in Ortszeit",h(Input,{type:"time",required:true,"aria-label":"Ende in Ortszeit",value:c.cfg.evening_end||"01:00",onChange:e=>c.set(["evening_end"],e.target.value,"Ende in Ortszeit")})),numeric(c,["evening_spread_min"]),note("Ab Dunkelheit bis zur eingestellten Uhrzeit, spätestens bis Frühmorgen. Bei Ankunft endet die Wiedergabe sofort.")),
 error?warn("Abende nicht erreichbar."):!days?note("Abende werden geladen …"):h("div",{className:"lu-pairs"},...weekdays.map((day,i)=>{
 const d=days[i],colors=d?.frames.flatMap(([,v])=>Object.values(v).map(lightColor))
 return box(day,d?stack(note("Gespeichert · "+d.date+" · "+duration(d.end)),strip(colors),h("details",null,h("summary",null,"Verlauf"),...d.frames.map(([ms,values])=>stack(bold("+"+duration(ms)),...lampIds(c).map(k=>line(values[k]&&strip([lightColor(values[k])]),note(titleOf(c,k)+(values[k]?" · An":" · Aus")))))))):stack(note("Wartet auf passenden Abend"),statuses?.[i]?.reason&&note(statuses[i].reason)),statuses?.[i]?.replace&&tag("Ersatz vorgemerkt"),
 note("Beim nächsten passenden "+day+" neu aufnehmen. Der bisherige Abend bleibt bis dahin."),
 line(...["replace","clear"].map(action=>btn(action==="replace"?"Ersetzen":"Leeren",()=>c.ask(day,action==="replace"?"Bisheriger Abend → nächste geeignete Aufnahme ohne Theater, Ausfall oder Test.":"Gespeichert → leer. Die nächste passende Aufnahme füllt den Tag.","Bestätigen",()=>c.send("evening",{weekday:i,action})),!d?"Noch kein Abend. Warte auf die erste Aufnahme.":c.actionHint||c.setupHint))))
 })))
}
function buttonsPage(c){
 const controls=c.cfg.room_controls||[],write=xs=>c.set(["room_controls"],xs,"Raumtaster",a=>a.map((x,i)=>"Taster "+(i+1)+" · "+groupList(c)(x.groups)).join(", ")||"Keine")
 return stack(note("Übergang bis die Taster über Orbis kommen."),...controls.map((x,i)=>box("Taster "+(i+1),textField("Tastername in Prisma",x.source,v=>c.set(["room_controls",i,"source"],v,"Tastername")),
 ...(c.cfg.groups||[]).filter(g=>groupLink(c,g.contract)).map(g=>check(groupName(c,g.contract),x.groups.includes(g.contract),on=>c.set(["room_controls",i,"groups"],toggled(x.groups,g.contract,on),"Bereich",groupList(c)))),btn("Entfernen",()=>write(controls.filter((_,j)=>j!==i))))),
 btn("Taster hinzufügen",()=>write([...controls,{source:"",groups:[]}]),controls.length>=16))
}
const steps=["lamps","groups","profiles","balance","folders","phases","direction","measure","media"]
const stepHints={
 lamps:"Wähle die Lampen aus und prüfe, was sie können.",
 groups:"Prüfe, welche Gruppen zum Wohnbereich gehören.",
 profiles:"Lege Profile an und ordne ihnen Lampen zu.",
 balance:"Vergleiche die Farben und korrigiere Abweichungen.",
 folders:"Sieh dir die mitgelieferten Vorlagen an.",
 phases:"Prüfe die Helligkeit und die Freigaben der zwölf Phasen.",
 direction:"Ordne die Lampen den Bildfeldern deiner Bildschirme zu.",
 measure:"Miss nachts, wie viel Licht deine Lampen beitragen.",
 media:"Prüfe die Lichtwahl für jedes Gerät und für Pausen."
}
const linkAdvice={
 missing:"Fehlt in Prisma. Stelle den Vertrag dort bereit und verknüpfe ihn in Kaleido.",
 mismatch:"Der Vertrag ist älter, als Luma braucht, oder passt nicht. Prüfe den Typ und aktualisiere ihn in Prisma.",
 suggestion:"Mehrere Angaben passen. Wähle in Kaleido eine davon aus.",
 unassigned:"Wähle in Kaleido eine Farbquelle aus.",
 inactive:"Schalte die Farbquelle in Kaleido ein.",
 error:"Prüfe die Farbquelle in Kaleido."
}
function checklist(c){
 const lamps=lampIds(c),unknown=lamps.filter(k=>!c.o.actual?.[k]?.known)
 const links=c.p.links,missing=new Set(c.reasons.flatMap(r=>r.need?.missing_contracts||[]))
 const groups=(c.cfg.groups||[]).map(g=>g.contract)
 const core=["day.phase","room.dark_living","presence.location","sleep.state_view"]
 const ready=k=>links?.some(x=>x.key===k&&x.status==="connected")&&!missing.has(k)
 const checked=steps.filter(k=>c.cfg.setup_steps?.includes(k))
 const checks=[
 [steps.every(k=>k==="measure"||checked.includes(k)),"Alle nötigen Schritte geprüft","Schritte","Prüfe die offenen Schritte."],
 [!!lamps.length,"Lampen ausgewählt","Lampen","Wähle mindestens eine Lampe aus."],
 [groups.some(ready),"Lichtgruppe ausgewählt","Lichtgruppe","Wähle eine verbundene Gruppe unter Lichtgruppen aus."],
 [!c.locked,"Verbindung bereit","Verbindung","Warte auf einen aktuellen Stand."],
 [!c.p.host.guarded,"Kaleido darf die Lampen übernehmen","Erlaubnis","Prüfe in Kaleido unter Plugins, wer die Lampen steuern darf."],
 [core.every(ready),"Nötige Verknüpfungen bereit","Verknüpfungen",links?"Öffne in Kaleido Plugins → Luma → Verknüpfungen.":"Warte auf die Verknüpfungen von Kaleido."]
 ]
 const open=(links||[]).filter(x=>(!groupSlot(c,x.key)||groups.includes(x.key))&&!ready(x.key))
 const needed=x=>core.includes(x.key)||groups.includes(x.key)&&!groups.some(ready)
 return {checks,checked,open,needed,unknown,ready:checks.every(([ok])=>ok)}
}
const setupReady=c=>checklist(c).ready
function freshSetup(cfg,lamps,colors){
 const next=structuredClone(cfg)
 next.setup_steps=[];next.setup_complete=false
 if(lamps)next.resources=(next.resources||[]).filter(x=>x.template!=="light")
 if(colors){
 if(next.lamp_colour)delete next.lamp_colour.xy
 for(const p of next.colour_profiles||[])delete p.xy
 }
 return next
}
function RestartSetup({c}){
 const [lamps,L]=useState(false),[colors,C]=useState(false),[folders,F]=useState(false)
 const unused=c.folders.filter(f=>!supplied[f.key]&&!usages(c,f.key).length)
 const reset=async()=>{
 await c.p.saveSettings(freshSetup(c.cfg,lamps,colors),c.p.revision)
 if(folders)for(const f of unused)c.loadFolders(await c.p.saveSequence({key:f.key,revision:f.revision,delete:true}))
 L(false);C(false);F(false);c.notify("Du kannst jetzt von vorn beginnen.")
 }
 return h("details",null,h("summary",null,"Einrichtung neu beginnen"),
 stack(note("Die Automatik pausiert und die Haken verschwinden. Deine Einstellungen bleiben. Wähle nur aus, was zusätzlich weg soll."),
 check("Lampenauswahl leeren",lamps,L),check("Farbabgleich löschen",colors,C),
 ...unused.length?[check("Ungenutzte eigene Vorlagen löschen",folders,F),note(unused.map(f=>f.name).join(", "))]:[note("Genutzte Vorlagen bleiben geschützt.")],
 btn("Neu beginnen",()=>c.ask("Einrichtung neu beginnen?",["Automatik pausieren und Haken entfernen",lamps&&"Lampenauswahl leeren",colors&&"Farbabgleich löschen",folders&&"ungenutzte Vorlagen löschen"].filter(Boolean).join(" · "),"Ja, neu beginnen",reset),c.lockHint||c.dirty&&saveHint)))
}
function Setup({c}){
 const [confirmed,confirm]=useState(false)
 const {checks,checked,open,needed,unknown,ready}=checklist(c)
 const nextStep=steps.find(k=>k!=="measure"&&!checked.includes(k))
 const optional=open.filter(x=>!needed(x))
 function advice(rows){
 const names=x=>groupSlot(c,x.key)?"Ausgewählte Lichtgruppe":x.label
 return [...new Set(rows.map(x=>x.status))].map(status=>h("div",{className:"lu-state"},icon("info"),
 h("div",null,bold(rows.filter(x=>x.status===status).map(names).join(", ")),note(linkAdvice[status]||"Warte auf den nächsten Stand aus Prisma."))))
 }
 return stack(
 h(RestartSetup,{c}),
 !c.p.configuration.setup_complete&&note("Die Automatik ist aus. Starte Tests erst, wenn die alte Steuerung aus ist und Kaleido die Lampen steuern darf."),
 grid(box("Deine Einrichtung",
 bold(checked.length+" von "+steps.length+" geprüft"),
 h("progress",{value:checked.length,max:steps.length,"aria-label":"Geprüfte Schritte"}),
 ...steps.map((k,i)=>h("button",{type:"button",className:"lu-step",onClick:()=>c.go(k)},
 h("span",{className:"lu-num"},i+1),h("span",null,bold(pages[k][1]),h("small",null,stepHints[k])),
 checked.includes(k)?h("span",{className:"lu-seen"},icon("check"),"Geprüft · Ansehen"):nextStep===k?h("span",{className:c.dirty?"":"lu-open"},"Öffnen"):icon("right")))),
 box("Vor dem Abschluss",
 ...checks.map(([ok,title,subject,hint])=>h("div",{className:"lu-state","data-ready":!!ok},icon(ok?"check":"alert"),h("div",null,bold(ok?title:"Offen · "+subject),!ok&&note(hint)))),
 ...advice(open.filter(needed)),
 !!unknown.length&&note("Für "+namesOf(c)(unknown)+" fehlen noch Angaben. Prüfe in Prisma, was diese Lampen können."),
 ...optional.filter(x=>["activity.homeoffice","activity.work_light","presence.simulation"].includes(x.key)).map(x=>note(x.label+" fehlt. "+(x.key==="presence.simulation"?"Die Simulation":"Der Modus")+" wirkt noch nicht.")),
 !!optional.length&&h("details",null,h("summary",null,"Optionale Verknüpfungen ("+optional.length+")"),note("Du kannst diese Verbindungen später ergänzen. Bis dahin wirken die genannten Funktionen noch nicht."),...advice(optional)),
 note("Lampen ohne Gruppe bleiben außerhalb der Gruppenautomatik."),
 c.cfg.setup_complete?btn("Einrichtung erneut öffnen",()=>c.set(["setup_complete"],false,"Einrichtung")):stack(
 check("Light Policy und Scene Presets sind deaktiviert",confirmed,confirm),
 btn("Einrichtung abschließen",()=>c.set(["setup_complete"],true,"Einrichtung"),!ready?"Prüfe zuerst die offenen Punkte.":!confirmed&&"Bestätige, dass die alte Steuerung ausgeschaltet ist.",nextStep?"outline":primary(c))))))
}
