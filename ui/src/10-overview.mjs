function describe(v){
 if(!v||v.on==null)return "Unbekannt"
 if(!v.on)return "Aus"
 return ["An",v.brightness_percent!=null&&v.brightness_percent+" %",v.kelvin&&v.kelvin+" K",v.xy&&"Farbe xy "+v.xy.map(n=>n.toFixed(3)).join(" / ")].filter(Boolean).join(" · ")
}
const ENDS={manual_exception:"Bis zum Ende der manuellen Ausnahme.",sleep_off:"Bis zum Aufwachen oder einer ausdrücklichen Bedienung.",waking:"Bis zum Ende des Weckens.",work_light:"Bis zum Ausschalten, Schlafen oder Verlassen.",hallway:"Bis der Nachlauf nach der letzten Bewegung endet.",bathroom:"Bis zur Ausschaltgrenze im Bad.",night_path:"Bis zum Ende des Weges oder bis du ausschaltest.",presence_sim:"Bei Ankunft endet die Simulation sofort.",room_override:"Bis der Raumwunsch endet.",media_choice:"Bis die Wiedergabe endet oder die Lichtwahl wechselt.",away_off:"Bis zur Rückkehr."}
function countdown(end,reason){
 if(!end)return null
 const remaining=Math.ceil((Date.parse(end)-Date.now())/1000)
 return note(reason+" · "+(remaining>0?"Noch "+timeText(remaining):"Neuer Stand ausstehend"))
}
function why(c,name){
 const {o,rows,reasons}=c,r=rows[name]||{},a=o.actual?.[name],source=reasons.find(x=>x.rule_id==="light_source"&&x.need?.lamps?.includes(name))
 const mismatch=a?.reachable&&r.target&&(a.on!==r.target.on||r.target.on&&["kelvin","brightness_percent"].some(k=>r.target[k]!=null&&r.target[k]!==a[k]))
 return stack(box(titleOf(c,name),bold(r.reason||"Noch keine Entscheidung."),r.rule==="media_choice"&&o.held?countdown(o.mediaUntil,"Spätestens dann endet das Warten"):ENDS[r.rule]&&note(ENDS[r.rule]),
 note("Ist · "+(a?.reachable?describe(a):reachability(a))),note("Soll · "+(r.target?describe(r.target):"Keine Änderung")),
 note("Herkunft · "+human(a?.origin)+" · "+when(a?.at)),countdown(r.until,"Frist dieser Regel"),
 a?.reachable==null?note("Warte auf den ersten Stand."):!a.reachable?warn("Prüfe die Verbindung zur Lampe."):a.unclear?warn("Wird vorerst nicht automatisch geändert."):mismatch&&warn("Der Zielwert ist noch nicht bestätigt. Warte die Überblendung ab und prüfe die Lampe.")),
 box("Entscheidende Angabe",bold((r.input||"Noch keine Angabe")+" · "+human(r.value)),note(human(r.status)+" · "+when(r.since)),
 source&&note(source.message),source?.need?.failed?.length?note("Ohne Ergebnis geprüft · "+source.need.failed.map(x=>EFFECT[x]||"Bildquelle").join(", ")):null,
 choiceText(c)),
 box("Weitere Angaben aus Prisma",note("Diese Angaben erklären die Prüfung. Sie lösen für diese Lampe keine eigene Änderung aus."),
 ...Object.entries(o.facts||{}).map(([k,f])=>split(bold(({playback:"Wiedergabe",lead:"Führendes Gerät"})[k]||f.label),note(human(f.value)+" · "+human(f.status)+" · "+when(f.since))))))
}
function choiceText(c){
 const o=c.o
 return note(o.unmapped?"Unbekannte Lichtwahl. Prüfe die Mediathek in Prisma. ":"",(o.choice?EFFECT[o.choice]||folderName(c)(o.choice):"Keine Wahl")+" · "+({temporary:"Nur für jetzt",prisma:"Aus Prisma",local:"Übergang in Luma"}[o.choiceOrigin]||"Quelle unbekannt"))
}
function mediaCard(c){
 const {o}=c,f=o.facts||{},next=o.choice==="theater"?"immersive":"theater"
 return box("Medien gerade jetzt",bold(human(f.lead?.value)+" · "+human(f.playback?.value)),
 note(o.hasTitle?"Titel erkannt. Prisma liefert hier keinen Anzeigenamen.":"Kein bestätigter Titel"),choiceText(c),
 countdown(o.mediaUntil,o.held?(o.ended?"Wiedergabe beendet":"Wiedergabe unklar")+" · Das Licht bleibt bis zum Start, bis der Fernseher ausgeht oder bis die Zeit abläuft":"Pause"),
 o.canSwitch?line(btn("Nur für jetzt · "+EFFECT[next],()=>c.event("light_choice",{choice:next},"Für diese Wiedergabe zu "+EFFECT[next]+" wechseln?"),c.actionHint||c.setupHint),btn("Merken",null,true)):note("Umschalten ist nur bei bestätigter Wiedergabe mit Bild möglich."),
 note("Kaleido darf Prisma nur lesen. Die Lichtwahl am Titel kannst du in der Katalogpflege von Prisma speichern."))
}
function overview(c){
 const {o,p}=c,f=o.facts||{},active=p.state==="active",bias=p.configuration.bias_switch
 const lamps=(p.configuration.resources||[]).map(d=>d.resource).filter(k=>k!==bias&&!Object.values(p.configuration.light_sources?.switches||{}).includes(k))
 const metric=(title,i,value,desc)=>h(Metric,{title,icon:icon(i),value,description:desc})
 return stack(h("div",{className:"lu-trio"},
 metric("Tagesphase","sun",human(f.phase?.value),human(f.phase?.status)),
 metric("Raum dunkel","home",yes(f.dark?.value),human(f.dark?.status)),
 metric("Anlass","spark",o.occasions?.[0]||EFFECT[o.season]||"Unbekannt",o.occasions?.length?"Aktiver Anlass":"Jahreszeit")),
 grid(mediaCard(c),box("Luma-Betrieb",tag(!active?"Pausiert":!p.configuration.setup_complete?"Einrichtung offen":!c.canAct?"Senden gesperrt":"Aktiv",!active||!p.configuration.setup_complete?"info":!c.canAct?"alert":"check"),
 note("Letzte Auswertung · "+when(p.lastDecision?.evaluated_at)),
 !p.configuration.setup_complete&&btn("Einrichtung fortsetzen",()=>c.go("setup")),
 active?btn("Luma pausieren",()=>c.ask("Luma pausieren?","Luma sendet nicht mehr. Prüfe vor dem Einschalten der alten Steuerung, ob Kaleido alle Lampen freigegeben hat.","Jetzt pausieren",()=>p.setActive(false)),c.lockHint):btn("Luma aktivieren",()=>c.ask("Luma aktivieren?","Prüfe die Erlaubnis in Kaleido und schalte die alte Steuerung aus. Bei freigegebenem Senden kann Luma sofort Licht ändern.","Jetzt aktivieren",()=>p.setActive(true)),c.lockHint||c.guardHint))),
 box("Lampen",!lamps.length&&note("Noch keine Lampe ausgewählt. Öffne Einstellungen und wähle deine Lampen."),
 h("div",{className:"lu-cards"},...[...lamps,...(bias?[bias]:[])].map(name=>{
 const a=o.actual?.[name],r=c.rows[name]||{},groups=Object.keys(o.members||{}).filter(k=>o.members[k].includes(name))
 const reason=name===bias?(c.reasons.find(x=>x.rule_id==="bias_light")?.message||"TV-Zustand unbekannt"):r.reason
 return h("div",{className:"lu-lamp"},h("div",null,bold(name===bias?"Bias Light":titleOf(c,name)),note(name===bias?titleOf(c,name):groups.filter(k=>groupLink(c,k)).map(k=>groupName(c,k)).join(", ")||"Ohne Gruppe")),
 h("div",null,bold(a?.reachable?describe(a):reachability(a)),note("Soll · "+(r.target?describe(r.target):"Unverändert"))),
 h("div",null,reason||"Noch keine Entscheidung",note(a?.unclear?"Wird vorerst nicht automatisch geändert.":human(a?.origin))),
 line(btn("Warum?",()=>c.dialog("Warum?",why(c,name)),false,"ghost","info")) )
 }))))
}
