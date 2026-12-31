const defaultAreas=[[.2,0,.8,.34],[.66,0,1,.5],[.66,.5,1,1],[.2,.66,.8,1],[0,0,.34,1]]

function switchPicker(c,key,label){
 const bias=key==="bias",path=bias?["bias_switch"]:["light_sources","switches",key],current=readPath(c.cfg,path)
 const devices=c.p.devices?.filter(x=>x.kind==="switch")||[]
 return picker(label,current,[["","Keiner"],...devices.map(d=>[d.resource,titleOf(c,d.resource)])],v=>{
 const rs=c.cfg.resources||[]
 if(v&&!rs.some(x=>x.resource===v))c.set(["resources"],[...rs,{template:"switch",resource:v}],"Schalter",namesOf(c))
 c.set(path,v||(bias?"":undefined),label,x=>x?titleOf(c,x):"Keiner")
 })
}
function fieldPreview(areas){
 return h("div",{className:"lu-preview"},...areas.map(([l,t,r,b],i)=>h("div",{key:i,style:{
 left:l*100+"%",top:t*100+"%",width:(r-l)*100+"%",height:(b-t)*100+"%"
 }},h("span",null,i+1))))
}
function MediaPage({c}){
 const {cfg,o}=c,lead=o.facts?.lead?.value,devices=Object.entries(DEVICES)
 const [device,selectDevice]=useState(DEVICES[lead]?lead:"pc"),[title,selectTitle]=useState(false),[count,total]=useState(null)
 useEffect(()=>{let alive=true;(async()=>{let after,n=0;do{const page=await c.p.dataPage("titles",after);after=page.next;n+=Object.values(page.rows).filter(x=>Object.keys(x).length).length}while(after&&alive);if(alive)total(n)})().catch(()=>{}) ;return ()=>{alive=false}},[])
 const active=lead===device,look=o.deviceLooks?.[device],fromPrisma=Object.hasOwn(o.deviceLooks||{},device),source=cfg.sources?.[device]||{},screen=device==="pc"?"pc":"screen",base=cfg.screens?.[screen]||{}
 const effects=[["standard","Standard"],["theater","Theater-Mode"],...device==="homepods"?[]:[["immersive","Immersiv"]],...foldersOf(c).filter(([k])=>k!=="standard")]
 const effectName=v=>labelOf(effects,v,"Nicht zugeordnet")
 const canTitle=active&&o.hasTitle&&o.binding&&o.canSwitch
 const width=base.width_cm??170.5,height=base.height_cm??95.9
 const saved=o.framing||{},binding=cfg._title?.binding||o.binding
 const t={source:screen,action:"save",binding,cm:saved.margins?.map((v,i)=>Math.round(v*(i%2?height:width)))||base.cm||[3,3,3,3],areas:saved.areas||base.areas||defaultAreas,groups:saved.groups||source.groups||[],...cfg._title}
 const data=title?t:base,cm=data.cm||[3,3,3,3],areas=data.areas||defaultAreas,gs=title?t.groups:source.groups||[]
 const fmt=v=>v.action==="reset"?"Gerätevorgaben":v.cm.join(" / ")+" cm · "+groupList(c)(v.groups)+" · "+v.areas.map(a=>a.map(x=>Math.round(x*100)).join("/")).join(" · ")
 const set=(k,v,label,format)=>title?c.set(["_title"],{...t,[k]:v},"Laufender Titel",fmt):c.set(k==="groups"?["sources",device,k]:["screens",screen,k],v,label,format)
 const ok=()=>!c.dirty||confirm("Auswahl wechseln und Entwurf behalten?")
 const effective=active&&o.choice?o.choice:fromPrisma?(cfg.look_effects?.[look]||look||"standard"):source.standard||"standard"
 const origin=active&&o.choiceOrigin==="temporary"?"Nur für jetzt":fromPrisma?"Prisma":"Übergang in Luma"
 async function copy(k){
 try{await navigator.clipboard.writeText(k);c.notify("Kennung kopiert.")}
 catch{c.notify("Markiere die Kennung und kopiere sie von Hand.")}
 }
 return stack(box("Lichtwahl",line(picker("Gerät",device,devices,v=>{if(ok()){selectTitle(false);selectDevice(v)}}),picker("Geltungsbereich",title?"title":"source",[["source","Geräte-Vorgaben"],["title","Laufender Titel"]],v=>{if(ok())selectTitle(v==="title")},!canTitle&&!title)),
 note(count==null?"Titelanzahl nicht verfügbar":count+" gespeicherte Titeleinstellungen"),
 title&&!canTitle&&warn("Der Titel ist nicht mehr bestätigt. Zurück zu den Geräte-Vorgaben wechseln."),
 bold(effectName(effective)+" · "+origin),
 note("Die Lichtwahl änderst du in der Mediathek in Prisma. Menü heißt: Das Gerät ist an, es läuft noch kein Titel."),
 fromPrisma&&!look&&note("Prisma liefert gerade keine bestätigte Wahl. Dann gilt Standard."),
 active&&o.unmapped&&warn("Prüfe die Kennung in der Mediathek. Luma verwendet Standard."),
 !title&&!fromPrisma&&stack(bold("Übergang"),note("Für dieses Gerät gibt es noch kein Feld für die Lichtwahl in Prisma."),
 ...["standard","menu"].map(k=>picker(k==="menu"?"Menü":"Standard bei Wiedergabe",source[k]??(k==="menu"?"":"standard"),k==="menu"?[["","Standard übernehmen"],...effects]:effects,v=>c.set(["sources",device,k],v||undefined,DEVICES[device]+(k==="menu"?" · Menü":" · Standard"),effectName)))),
 h("details",null,h("summary",null,"Kennungen für Prisma"),stack(...effects.map(([k,name])=>split(stack(bold(name),h("code",{style:{overflowWrap:"anywhere"}},k)),btn("Kopieren",()=>copy(k))))))),
 (!title||canTitle)&&grid(
 stack(box("Weitere Gruppen",note("Zusätzlich zum Wohnbereich für Theater, Immersiv und Pause."),...(cfg.groups||[]).filter(g=>groupLink(c,g.contract)).map(g=>check(groupName(c,g.contract),gs.includes(g.contract),on=>set("groups",toggled(gs,g.contract,on),"Weitere Gruppen",groupList(c)))),
 title&&btn("Gerätevorgaben übernehmen",()=>c.set(["_title"],{source:screen,action:"reset",binding},"Laufender Titel",fmt))),
 !title&&box("Schalter",switchPicker(c,"bias","Bias Light"),switchPicker(c,"screen","Fernseher"),switchPicker(c,"pc","PC"))),
 device!=="homepods"&&box("Screen Harmony",!c.p.links?.some(x=>x.key==="color:"+screen&&x.status==="connected")&&note("Für Live-Farben das Farbraster in Kaleido unter Verknüpfungen zuordnen."),
 !title&&line(...["width_cm","height_cm"].map((k,i)=>numberField(i?"Bildhöhe":"Bildbreite",i?height:width,v=>set(k,v,i?"Höhe":"Breite"),1,10000,"cm",.1))),
 bold("Bildrand"),grid(...cm.map((v,i)=>numberField(["Links","Oben","Rechts","Unten"][i],v,x=>set("cm",cm.with(i,x),"Bildrand",a=>a.join(" / ")+" cm"),0,20,"cm"))),
 fieldPreview(areas),
 ...areas.map((a,i)=>h("details",null,h("summary",null,"Messfeld "+(i+1)),grid(...a.map((v,j)=>numberField(["Links","Oben","Rechts","Unten"][j],Math.round(v*100),x=>set("areas",areas.with(i,a.with(j,x/100)),"Messfelder",xs=>xs.map(z=>z.join("/")).join(" · ")),j<2?0:Math.round(a[j-2]*100)+1,j<2?Math.round(a[j+2]*100)-1:100,"%"))))),
 line(btn("Bild holen",null,true),btn("Aufnahmetakt je Titel",null,true),btn("Cover",null,true)),note("Bildfarben ist für Einzelbilder und Aufnahmetakt noch nicht angebunden. Prisma liefert noch kein Cover."))),
 !title&&box("Immersiv",check("Immersiv auch bei Helligkeit (zum Testen)",c.cfg.light_sources?.screen_bright_test,on=>c.set(["light_sources","screen_bright_test"],on,"Immersiv auch bei Helligkeit (zum Testen)",v=>v?"An":"Aus")),
 numeric(c,["light_sources","screen_min_brightness_percent"],"Kleinste Helligkeit")),
 !title&&box("Pausen und Ausfälle",grid(numeric(c,["timing","media_end_s"]),numeric(c,["timing","media_hold_s"]),...Object.keys(c.spec.pause_light.properties).map(k=>numeric(c,["pause_light",k])),...["black_hold_s","screen_fade_s","screen_jump_ms","screen_min_change","fade_s"].map(k=>numeric(c,["light_sources",k])))))
}
function timesPage(c){
 return grid(box("Licht und Wiederholungen",...Object.keys(c.spec.timing.properties).filter(k=>!/^bathroom|^hallway_off|^media/.test(k)).map(k=>numeric(c,["timing",k]))),
 box("Anwesenheit",picker("Unbekannte Anwesenheit",c.cfg.unknown_presence,[["present","Zuhause"],["away","Abwesend"]],v=>c.set(["unknown_presence"],v,"Anwesenheit",x=>x==="present"?"Zuhause":"Abwesend")),
 note("Prisma verwaltet die Helligkeitsschwellen. Innen 40/90 lx, fünf Minuten hell. Außen im Winter 300/500, Übergang 350/500, Sommer 400/550 lx. Flur 100 lx."),note("Tests enden nach 60 Minuten ohne Änderung, die Simulation nach 60 Minuten.")))
}
