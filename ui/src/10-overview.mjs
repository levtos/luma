function describe(v){
 if(!v||v.on==null)return "Unbekannt"
 if(!v.on)return "Aus"
 return ["An",v.brightness_percent!=null&&v.brightness_percent+" %",v.kelvin&&v.kelvin+" K"].filter(Boolean).join(" · ")
}
function lightSwatch(actual){
 if(!actual?.on)return null
 let color=actual.kelvin?lightColor(actual.kelvin):null
 if(Array.isArray(actual.xy)&&actual.xy.length===2){
  const [x,y]=actual.xy
  if(Number.isFinite(x)&&Number.isFinite(y)&&y>0){
   const X=x/y,Z=Math.max(0,1-x-y)/y
   const linear=[3.2406*X-1.5372-.4986*Z,-.9689*X+1.8758+.0415*Z,.0557*X-.2040+1.057*Z]
   const max=Math.max(1,...linear)
   const channels=linear.map(value=>Math.max(0,value/max)).map(value=>Math.round(255*(value<=.0031308?12.92*value:1.055*value**(1/2.4)-.055)))
   color="rgb("+channels.join(",")+")"
  }
 }
 return color?h("span",{className:"lu-light-dot",style:{backgroundColor:color},title:"Aktuelle Lichtfarbe","aria-label":"Aktuelle Lichtfarbe",role:"img"}):null
}
const lampKind=(actual,bias)=>bias?"Hintergrundlicht":actual?.known?(actual.colour?"Farblampe":actual.white?"Einstellbares Weiß":actual.simple?"Schaltlampe":"Dimmbare Lampe"):null
const ENDS={manual_exception:"Bis zum Ende der manuellen Ausnahme.",sleep_off:"Bis zum Aufwachen oder einer ausdrücklichen Bedienung.",waking:"Bis zum Ende des Weckens.",work_light:"Bis zum Ausschalten, Schlafen oder Verlassen.",hallway:"Bis der Nachlauf nach der letzten Bewegung endet.",bathroom:"Bis zur Ausschaltgrenze im Bad.",night_path:"Bis zum Ende des Weges oder bis du ausschaltest.",presence_sim:"Bei Ankunft endet die Simulation sofort.",room_override:"Bis der Raumwunsch endet.",media_choice:"Bis die Wiedergabe endet oder die Lichtwahl wechselt.",away_off:"Bis zur Rückkehr."}
function countdown(end,reason){
 if(!end)return null
 const remaining=Math.ceil((Date.parse(end)-Date.now())/1000)
 return note(reason+" · "+(remaining>0?"Noch "+timeText(remaining):"Neuer Stand ausstehend"))
}
const lastChanged=a=>({luma:"Zuletzt von Luma geschaltet",manual:"Zuletzt von Hand geschaltet",automatic:"Zuletzt automatisch geschaltet"})[a?.origin]
const background=c=>c.reasons.find(x=>x.rule_id==="light_source"&&["occasion","season","standard","emergency"].includes(x.need?.role))
function runningTemplate(c,reason){
 const key=reason?.need?.template
 return key?key==="emergency"?"Notfallbild":folderName(c)(key):null
}
function waitingForPicture(c){
 const {o}=c
 const missing=c.reasons.find(x=>x.rule_id==="light_source"&&x.need?.failed?.some(key=>key==="pc"||key==="screen"))
 if(o.choice!=="immersive"||o.held||!missing)return null
 const device=o.facts?.lead?.value==="pc"?"PC":"Fernseher"
 const template=runningTemplate(c,missing)
 return note("Immersiv wartet auf das Bild vom "+device+".", template&&" Kein Bild, deshalb läuft "+(missing.need.role==="season"&&o.season==="winter"?"die Wintervorlage": "die Vorlage „"+template+"“")+".")
}
function why(c,name){
 const {o,rows,reasons}=c,r=rows[name]||{},a=o.actual?.[name],source=reasons.find(x=>x.rule_id==="light_source"&&x.need?.lamps?.includes(name))
 const mismatch=a?.reachable&&r.target&&(a.on!==r.target.on||r.target.on&&["kelvin","brightness_percent"].some(k=>r.target[k]!=null&&r.target[k]!==a[k]))
 return stack(box(titleOf(c,name),bold(r.reason||"Noch keine Entscheidung."),r.rule==="media_choice"&&o.held?countdown(o.mediaUntil,"Spätestens dann endet das Warten"):ENDS[r.rule]&&note(ENDS[r.rule]),
 note("Ist · "+(a?.reachable?describe(a):reachability(a))),note("Soll · "+(r.target?describe(r.target):"Keine Änderung")),
 note((lastChanged(a)||"Wer zuletzt geschaltet hat, ist unbekannt.")+(a?.at?" · "+when(a.at):"")),countdown(r.until,"Frist dieser Regel"),
 a?.reachable==null?note("Warte auf den ersten Stand."):!a.reachable?warn("Prüfe die Verbindung zur Lampe."):a.unclear?warn("Wird vorerst nicht automatisch geändert."):mismatch&&warn("Der Zielwert ist noch nicht bestätigt. Warte die Überblendung ab und prüfe die Lampe.")),
 box("Entscheidende Angabe",bold((r.input||"Noch keine Angabe")+" · "+human(r.value)),note(human(r.status)+" · "+when(r.since)),
 source&&note(source.message),source?.need?.failed?.length?note("Ohne Ergebnis geprüft · "+source.need.failed.map(x=>EFFECT[x]||"Bildquelle").join(", ")):null,
 ...reasons.filter(x=>x.need?.darkDetail).map(x=>note(x.message)),
 o.facts?.lux?.value!=null&&note("Licht ohne Lampen: "+o.facts.lux.value+" lx"),
 choiceText(c)),
 box("Weitere Angaben aus Prisma",note("Diese Angaben erklären die Prüfung. Sie lösen für diese Lampe keine eigene Änderung aus."),
 ...Object.entries(o.facts||{}).map(([k,f])=>split(bold(({playback:"Wiedergabe",lead:"Führendes Gerät"})[k]||f.label),note(human(f.value)+" · "+human(f.status)+" · "+when(f.since))))))
}
function choiceText(c){
 const o=c.o
 if(o.facts?.lead?.value==="homepods"||!o.canSwitch)return null
 const choice=EFFECT[o.choice]||folderName(c)(o.choice)
 const origin={temporary:"Für diese Wiedergabe gewählt",prisma:"Aus der Mediathek in Prisma",local:"Vorgabe für das Gerät in Luma"}[o.choiceOrigin]
 return note(o.unmapped?"Unbekannte Lichtwahl. Luma nutzt Standard. ":"","Lichtwahl: "+choice+(origin?" · "+origin:""))
}
function mediaCard(c){
 const {o}=c,f=o.facts||{},next=o.choice==="theater"?"immersive":"theater"
 const privateLook=c.reasons.find(x=>x.rule_id==="private_light")
 const mode=privateLook&&note(privateLook.message)
 const identified=o.hasTitle&&["playing","paused"].includes(f.playback?.value)&&note("Titel erkannt. Prisma liefert bisher weder Titeltext noch Cover.")
 if(f.lead?.value==="homepods"&&f.playback?.value==="playing")
  return box("Medien gerade jetzt",mode,identified,privateLook?note("Musik läuft."):note("Musik läuft. Das Licht folgt Tagesphase und Jahreszeit."))
 const picture=Object.hasOwn(DEVICES,f.lead?.value)&&f.lead?.value!=="homepods"
 if(!picture)return box("Medien gerade jetzt",mode,note("Gerade läuft keine bestätigte Wiedergabe mit Bild."))
 return box("Medien gerade jetzt",bold(human(f.lead?.value)+" · "+human(f.playback?.value)),
 mode,identified,!privateLook&&choiceText(c),!privateLook&&waitingForPicture(c),
 countdown(o.mediaUntil,o.held?(o.ended?"Wiedergabe beendet":"Wiedergabe unklar")+" · Das Licht bleibt bis zum Start, bis der Fernseher ausgeht oder bis die Zeit abläuft":"Pause"),
 o.canSwitch&&btn("Nur für jetzt · "+EFFECT[next],()=>c.event("light_choice",{choice:next},"Für diese Wiedergabe zu "+EFFECT[next]+" wechseln?"),c.actionHint||c.setupHint),
 note("Lichtwahl speichern: Prisma → Mediathek → Titel oder Mediathek → Apps und Geräte."))
}
function sendingStatus(c){
 const {p}=c
 if(p.state!=="active")return tag("Pausiert")
 if(!p.configuration.setup_complete)return tag("Einrichtung offen")
 if(c.unknown)return note("Luma wartet auf den aktuellen Stand. "+c.status+".")
 if(!p.host.sending)return stack(tag("Kaleido darf gerade nicht schalten","alert"),systemLink("Zum Schalter","#status/schalten"))
 if(!p.host.connected)return stack(tag("Die Verbindung fehlt","alert"),systemLink("Zum Systemstatus","#status"))
 if(p.host.guarded)return stack(tag("Luma darf die Lampen noch nicht schalten","alert"),systemLink("Zur Hoheitsliste","#authority"))
 return tag("Aktiv","check")
}
const systemLink=(label,href)=>h(Button,{variant:"default",component:"a",role:"button",href},label)
function overview(c){
 const {o,p}=c,f=o.facts||{},active=p.state==="active",bias=p.configuration.bias_switch
 const lamps=(p.configuration.resources||[]).map(d=>d.resource).filter(k=>k!==bias&&!Object.values(p.configuration.light_sources?.switches||{}).includes(k))
 const template=runningTemplate(c,background(c))
 const dark=f.dark?.value===true?"Ohne Lampenlicht wäre es dunkel":f.dark?.value===false?"Das Tageslicht reicht":"Dunkelheit noch unbekannt"
 return stack(h("div",{className:"lu-trio"},
 tile("Tagesphase","sun",human(f.phase?.value),()=>c.go("phases")),
 tile("Raum dunkel","home",dark,()=>c.go("measure")),
 tile(o.occasions?.length?"Anlass":"Jahreszeit","spark",
  [o.occasions?.[0]||EFFECT[o.season]||"Unbekannt",template&&"Vorlage: "+template].filter(Boolean).join(" · "),()=>c.go("occasions"))),
 grid(mediaCard(c),box("Luma-Betrieb",sendingStatus(c),
 p.configuration.light_sources?.screen_bright_test&&warn("Immersiv auch bei Helligkeit. Der Test ist an."),
 note("Letzte Auswertung · "+when(p.lastDecision?.evaluated_at)),
 !p.configuration.setup_complete&&btn("Einrichtung fortsetzen",()=>c.go("setup")),
 active?btn("Luma pausieren",()=>c.ask("Luma pausieren?","Luma sendet nicht mehr. Prüfe vor dem Einschalten der alten Steuerung, ob Kaleido alle Lampen freigegeben hat.","Jetzt pausieren",()=>p.setActive(false)),c.lockHint):btn("Luma aktivieren",()=>c.ask("Luma aktivieren?","Prüfe die Erlaubnis in Kaleido und schalte die alte Steuerung aus. Bei freigegebenem Senden kann Luma sofort Licht ändern.","Jetzt aktivieren",()=>p.setActive(true)),c.lockHint||c.guardHint))),
 box("Lampen",!lamps.length&&note("Noch keine Lampe ausgewählt. Öffne Einstellungen und wähle deine Lampen."),
 h("ul",{className:"lu-lamp-list"},...[...lamps,...(bias?[bias]:[])].map(name=>{
 const a=o.actual?.[name],r=c.rows[name]||{},groups=Object.keys(o.members||{}).filter(k=>o.members[k].includes(name))
 const groupLabels=groups.filter(k=>groupLink(c,k)).map(k=>groupName(c,k))
 const configured=new Set((p.configuration.groups||[]).map(g=>g.contract))
 const hallway=(p.configuration.hallway_lamps||[]).includes(name),bathroom=(p.configuration.bathroom_lamps||[]).includes(name)
 const modeLamps=p.configuration.modes||{}
 const separate=[modeLamps.work_lamps,modeLamps.homeoffice_lamps,modeLamps.private_lamps,p.configuration.night_path?.lamps,p.configuration.waking?.lamps].some(xs=>xs?.includes(name))
 const ungrouped=name!==bias&&!r.target&&!hallway&&!bathroom&&!separate&&!groups.some(k=>configured.has(k))
 const live=c.reasons.some(x=>x.rule_id==="light_source"&&x.need?.role==="screen"&&x.need.lamps?.includes(name))
 const ownLook=c.reasons.find(x=>x.rule_id==="private_light"&&x.need?.lamps?.includes(name))
 const reason=name===bias?(c.reasons.find(x=>x.rule_id==="bias_light")?.message||"TV-Zustand unbekannt"):ownLook?.message||(live?"Farbe und Helligkeit aus dem Bild":r.reason)||(hallway||bathroom?(a?.on?"Geht nach der Ausschaltzeit aus":"Geht bei Bewegung an"):null)
 return h("li",{key:name,className:"lu-lamp"},h("div",null,bold(name===bias?"Bias Light":titleOf(c,name)),name===bias?note(titleOf(c,name)):groupLabels.length?note(groupLabels.join(", ")):null,note(lampKind(a,name===bias))),
 h("div",null,line(lightSwatch(a),bold(a?.reachable?describe(a):reachability(a))),!ungrouped&&r.target&&note("Soll · "+describe(r.target))),
 h("div",null,ungrouped?stack(note("Luma steuert diese Lampe nicht"),btn("In eine Lichtgruppe aufnehmen",()=>c.go("groups"))):reason||"Noch keine Entscheidung",lastChanged(a)&&note(lastChanged(a))),
 line(btn("Warum?",()=>c.dialog("Warum?",why(c,name)),false,"ghost","info")) )
 }))))
}
