const tabs={overview:"Übersicht",settings:"Einstellungen",manage:"Verwaltung",try:"Ausprobieren"}
const pages={
 overview:[null,"Übersicht",overview],settings:[null,"Einstellungen"],manage:[null,"Verwaltung"],try:[null,"Ausprobieren"],
 lamps:["settings","Lampen",lampsPage,"lamp","Auswahl, Fähigkeiten und Profile"],
 light:["settings","Licht",null,"sun","Tagesphasen, Gruppen und besondere Zeiten"],
 colors:["settings","Farben",null,"palette","Katalog, Profile und Weißtöne"],
 media:["settings","Medien",c=>h(MediaPage,{c}),"screen","Lichtwahl, Bildrand und Pausen"],
 times:["settings","Zeiten",timesPage,"clock","Übergänge und Wiederholungen"],
 catalog:["colors","Farbkatalog",catalogPage,"palette","Grundfarben und Nuancen"],
 profiles:["colors","Herstellerprofile",profilesPage,"gear","Farbsperren und Abstand"],
 whites:["colors","Weißtöne",whitesPage,"sun","Fester Wert, Verlauf oder Pendeln"],
 balance:["colors","Farbabgleich",c=>h(Balance,{c}),"lamp","Profil oder einzelne Lampe"],
 phases:["light","Tagesphasen",phasesPage,"sun","Helligkeit, Weißton und Freigabe"],
 groups:["light","Lichtgruppen",groupsPage,"home","Wohnbereich und Vorrang"],
 occasions:["light","Anlässe",occasionsPage,"folder","Rangfolge und Jahreszeiten"],
 modes:["light","Arbeitslicht und besondere Zeiten",modesPage,"lamp","Homeoffice und Private Time"],
 night:["light","Nachtweg",nightPage,"moon","Lampen und Zeiten"],
 waking:["light","Wecken",wakePage,"sun","Sonnenaufgang und Rampe"],
 hall:["light","Flur und Bad",hallPage,"home","Bewegung und Vergessensschutz"],
 neutral:["light","Neutrales Licht",neutral,"sun","Wenn noch keine gültige Tagesphase vorliegt"],
 direction:["light","Blickrichtung",directionPage,"compass","Bildschirme und Messfelder"],
 folders:["manage","Vorlagen",c=>h(Folders,{c}),"folder","Import und Wechselzeiten"],
 evenings:["manage","Anwesenheitssimulation",c=>h(Evenings,{c}),"moon","Sieben Abende"],
 setup:["manage","Ersteinrichtung",c=>h(Setup,{c}),"check","Voraussetzungen und Abschluss"],
 colorTest:["try","Farbtest",c=>h(Balance,{c}),"palette","Farbe vergleichen und abgleichen"],
 folderTest:["try","Vorlage testen",c=>h(FolderTest,{c}),"folder","Gespeicherte Farben abspielen"],
 measure:["try","Einmessen",c=>h(Measure,{c}),"lamp","Helligkeit und Ergebnis"],
 simulation:["try","Simulation",c=>h(Simulation,{c}),"clock","Tagesphase und Ortszeit"],
}
const intros={
 overview:"So leuchtet dein Zuhause gerade.",
 settings:"Passe an, wie dein Licht aussehen und reagieren soll.",
 manage:"Richte Luma ein und pflege eigene Bilder, Blickrichtungen und Abendaufzeichnungen.",
 try:"Probiere Licht aus oder prüfe Regeln in der Simulation.",
 light:"Bestimme Helligkeit, Weißton und beteiligte Lampengruppen.",
 colors:"Gleiche die Farben deiner Lampen ab und lege passende Weißtöne fest.",
 setup:"Prüfe die Grundlagen, bevor Luma automatisch Licht steuern darf.",
 direction:"Links und rechts gelten so, wie du auf den jeweiligen Bildschirm schaust."
}
const primary=c=>c.dirty||c.step||c.modal?"outline":"default"
function appPage(c){
 const [parent,title,render]=pages[c.page]
 const tiles=Object.entries(pages).filter(([,v])=>v[0]===c.page)
 const back=c.trail.at(-1)?.page||parent
 const step=c.step
 return stack(step&&h("div",{className:"lu-box lu-guide"},split(
 bold("Einrichtung · Schritt "+(steps.indexOf(step)+1)+" von "+steps.length),
 line(btn("Zurück zur Einrichtung",c.toSetup,false,"outline","back"),
 btn("Geprüft, weiter",c.complete,c.lockHint||c.dirty&&saveHint,c.dirty||c.modal?"outline":"default","check"))),
 c.dirty&&note("Prüfe und speichere deine Änderungen, bevor du weitergehst.")),
 back&&(!step||back!=="setup")&&line(btn("Zurück zu "+pages[back][1],c.back,false,"ghost","back")),
 split(h(Title,{order:1,tabIndex:-1},title),c.page==="overview"&&tag(c.status,c.locked?"alert":"check")),
 (intros[c.page]||pages[c.page][4])&&note(intros[c.page]||pages[c.page][4]),
 render?render(c):tiles.length?h("div",{className:"lu-trio"},...tiles.map(([k,[,t,,i,d]])=>tile(t,i,d,()=>c.go(k)))):note("Keine weiteren Seiten."))
}
function differences(base,next,edits){
 return Object.values(edits).flatMap(({path,label,format})=>{
 const before=readPath(base,path),after=readPath(next,path)
 const display=v=>v==null?"Nicht festgelegt":format?format(v):typeof v==="boolean"?yes(v):String(v)
 return same(before,after)?[]:[{label,before:display(before),after:display(after)}]
 })
}
export default function Luma(p){
 const [page,setPage]=useState(()=>{const key=sessionStorage.getItem("luma-page");return Object.hasOwn(pages,key)?key:"overview"})
 const [draft,change]=useState(null), [dialog,open]=useState(null),[notice,notify]=useState(""),[busy,working]=useState(false),[uncertain,block]=useState(false)
 const [online,connect]=useState(navigator.onLine),[,tick]=useState(0)
 const root=useRef(null),latestProps=useRef(p)
 latestProps.current=p
 const [folders,loadFolders]=useState([]),[scope,setScope]=useState("")
 useEffect(()=>{p.listSequences().then(loadFolders).catch(()=>notify("Vorlagen nicht erreichbar."))},[])
 const cfg=draft?.cfg||p.configuration,changes=draft?differences(draft.base,cfg,draft.edits):[]
 const dirty=changes.length>0,conflict=dirty&&draft.revision<p.revision
 const reasons=p.lastDecision?.reasons||[],need=reasons.find(x=>x.need?.overview)?.need||{},o=need.overview||{}
 useEffect(()=>{
  const update=()=>connect(navigator.onLine),timer=setInterval(()=>tick(x=>x+1),1000)
  window.addEventListener("online",update);window.addEventListener("offline",update)
  return ()=>{clearInterval(timer);window.removeEventListener("online",update);window.removeEventListener("offline",update)}
 },[])
 useEffect(()=>{
  if(!dirty&&!busy)return
  const stop=e=>{e.preventDefault();e.returnValue=true}
  const leave=e=>{const link=e.target.closest?.("a[href]");if(link&&link.href!==location.href&&!confirm("Luma verlassen und ungesicherte Änderungen verwerfen?")){e.preventDefault();e.stopPropagation()}}
  window.addEventListener("beforeunload",stop);document.addEventListener("click",leave,true)
  return ()=>{window.removeEventListener("beforeunload",stop);document.removeEventListener("click",leave,true)}
 },[dirty,busy])
 const [trail,setTrail]=useState(()=>{
 try{return JSON.parse(sessionStorage.getItem("luma-trail")||"[]").filter(x=>Object.hasOwn(pages,x.page))}
 catch{return []}
 })
 const setup=trail.findLastIndex(x=>x.page==="setup")
 const step=setup<0?null:trail[setup+1]?.page||page
 const position=useRef(null)
 // Keep every accessible button description, but show repeated guidance only once.
 useEffect(()=>{
 const form=root.current
 if(!form)return
 function deduplicate(){
 const seen=new Set()
 for(const hint of form.querySelectorAll(".lu-blocked small")){
  const closed=hint.closest("details:not([open])")
  hint.hidden=!closed&&seen.has(hint.textContent)
  if(!closed)seen.add(hint.textContent)
 }
 }
 const observer=new MutationObserver(deduplicate)
 observer.observe(form,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:["open"]})
 deduplicate()
 return ()=>observer.disconnect()
 },[page])
 useEffect(()=>{
 if(!position.current)return
 const {top,inside}=position.current
 position.current=null
 root.current.querySelector("h1")?.focus({preventScroll:true})
 root.current.closest("main")?.scrollTo(0,inside)
 window.scrollTo(0,top)
 },[page,trail])
 function navigate(key,path,restore={top:0,inside:0}){
 position.current=restore
 setPage(key);setTrail(path);notify("")
 sessionStorage.setItem("luma-page",key)
 sessionStorage.setItem("luma-trail",JSON.stringify(path))
 }
 const go=key=>navigate(key,[...trail,{page,top:window.scrollY,inside:root.current.closest("main")?.scrollTop||0}])
 const back=()=>navigate(trail.at(-1)?.page||pages[page][0],trail.slice(0,-1),trail.at(-1))
 const toSetup=()=>navigate("setup",trail.slice(0,setup),trail[setup])
 const complete=()=>perform(async()=>{
 if(dirty||!steps.includes(step))return
 const done=p.configuration.setup_steps||[]
 if(!done.includes(step)){
 const saved=await p.saveSettings({...p.configuration,setup_steps:[...done,step]},p.revision)
 if(saved.revision<=p.revision||!saved.configuration.setup_steps.includes(step))throw Error()
 }
 toSetup()
 })
 let active=step?"setup":page;while(pages[active][0])active=pages[active][0]
 function set(path,value,label,format){
 if(draft&&!!cfg._title!==(path[0]==="_title")){notify("Speichere zuerst die bisherigen Änderungen.");return}
 change(previous=>{
 const next=previous?{...previous,edits:{...previous.edits}}:{base:p.configuration,revision:p.revision,edits:{}}
 next.cfg=structuredClone(previous?.cfg||p.configuration)
 assign(next.cfg,path,value)
 next.edits[JSON.stringify(path)]={path,label,format}
 return same(next.base,next.cfg)?null:next
 });notify("")
 }
 const stale=p.host.stale||p.readOnly||!online
 // Without a current answer from Kaleido nobody knows whether Luma may still switch.
 const unknown=stale||p.host.loading
 const status=!online?"Offline":stale?"Stand veraltet":p.host.loading?"Lampen werden geladen":!p.host.connected?"Verbindung fehlt":"Bereit"
 const locked=busy||stale||p.host.loading||!p.host.connected||uncertain
 const lockHint=busy?waitHint:uncertain?"Der Stand ist unklar. Wähle Stand prüfen.":locked?status+". Warte auf die Verbindung.":false
 const guardHint=p.host.guarded&&"Die Lampen sind gesperrt. Öffne in Kaleido die Hoheitsliste und erlaube Luma das Schalten."
 const actionHint=lockHint||dirty&&saveHint||p.state!=="active"&&"Luma ist aus. Schalte Luma auf der Übersicht ein."||guardHint||!p.host.sending&&"Kaleido darf noch nicht schalten. Prüfe die Sendefreigabe in Kaleido."
 const canAct=!actionHint
 // A running colour test survives drafts and saving. Only these end it.
 const forbidden=!unknown&&(p.state!=="active"||!p.host.sending||!!p.host.guarded||!p.host.connected)
 const otherDraft=dirty&&"Du hast noch einen anderen Entwurf. Speichere oder verwirf ihn zuerst."
 const setupHint=!cfg.setup_complete&&"Die Einrichtung ist offen. Schließe sie zuerst ab."
 const reviewHint=lockHint||conflict&&"Dein Entwurf ist älter. Wähle Stand prüfen."
 async function perform(fn){
 if(locked)return
 working(true);notify("")
 try{
 await Promise.race([fn(),wait(30000).then(()=>{throw Error()})])
 open(null)
 }catch{open(null);block(true);notify("Ergebnis unklar oder Stand geändert. Dein Entwurf bleibt erhalten. Prüfe den bestätigten Stand vor einem neuen Versuch.")}
 finally{working(false)}
 }
 const ask=(title,text,button,action)=>open({title,body:note(text),button,action})
 const show=(title,body)=>open({title,body})
 const store=(path,value,done)=>perform(async()=>{
 const next=structuredClone(p.configuration)
 assign(next,path,value)
 const saved=await p.saveSettings(next,p.revision)
 if(saved.revision<p.revision||!same(readPath(saved.configuration,path),value))throw Error()
 done()
 notify("Korrektur gespeichert.")
 })
 const send=async(kind,payload,quiet=false)=>{
 let result=await p.submitEvent(kind,payload,"view-"+Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-"))
 for(let i=0;i<20&&result.status==="pending";i++){await wait(500);result=await p.eventStatus(result.event_id,result.epoch)}
 if(result.status!=="processed")throw Error()
 if(!quiet)notify("Anfrage verarbeitet. Prüfe die Wirkung im bestätigten Stand.")
 }
 const c={latestProps,modal:!!dialog,p,folders,loadFolders,scope,setScope,page,go,trail,back,step,toSetup,complete,set,cfg,o,rows:need.per_lamp||{},reasons,locked,canAct,actionHint,setupHint,guardHint,lockHint,status,busy,unknown,forbidden,otherDraft,store,ask,dialog:show,notify,send,perform,dirty,spec:p.schema?.properties||{},
 all:[...new Set([...(cfg.resources||[]).map(d=>d.resource),...(p.devices||[]).map(d=>d.resource)])],
 event:(kind,payload,title)=>ask(title,"Die Aktion kann echtes Licht ändern. Danach wertet Luma die aktuellen Regeln neu aus.","Jetzt bestätigen",()=>send(kind,payload))}
 function review(){
 if(!root.current.reportValidity())return
 open({title:"Änderungen prüfen",body:h("dl",{className:"lu-changes"},...changes.map(({label,before,after})=>h("div",{key:label},h("dt",null,label),h("dd",null,"Vorher · "+before),h("dd",null,"Danach · "+after)))),button:"Jetzt speichern",action:async()=>{
 if(cfg.setup_complete&&!p.configuration.setup_complete&&!setupReady(c))throw Error();
 if(cfg._title){if(cfg._title.binding!==o.binding)throw Error();await send("framing",cfg._title);change(null);return}
 const saved=await p.saveSettings(cfg,draft.revision)
 if(saved.revision<=draft.revision)throw Error()
 change(null);notify("Änderungen gespeichert.")
 }})
 }
 async function refresh(){
 try{
 const res=await fetch(new URL("api/v1/plugins/"+encodeURIComponent(p.pluginId)+"/settings",document.baseURI),{cache:"no-store"})
 if(!res.ok)throw Error()
 const latest=await res.json()
 if(!draft){location.reload();return}
 const updated=structuredClone(latest.configuration)
 for(const {path} of Object.values(draft.edits))assign(updated,path,readPath(cfg,path))
 change({...draft,base:latest.configuration,cfg:updated,revision:latest.revision})
 block(false);notify("Stand neu gelesen. Prüfe die Unterschiede vor dem Speichern.")
 }catch{notify("Stand nicht verfügbar. Prüfe die Verbindung und versuche es erneut.")}
 }
 return h("form",{ref:root,className:"lu",onSubmit:e=>e.preventDefault()},
 h("style",null,CSS),
 h(p.Navigation,null,h("nav",{className:"lu-nav","aria-label":"Luma"},...Object.entries(tabs).map(([k,t])=>h(UnstyledButton,{key:k,type:"button",className:"lu-nav-link","aria-current":active===k?"page":undefined,onClick:()=>{if(!dirty||active===k||confirm("Seite verlassen und Entwurf behalten?"))navigate(k,[])}},t)))),
 (stale||p.host.loading||!p.host.connected)&&warn(status+" · Letzter Stand "+when(p.lastDecision?.evaluated_at)+". Warte auf die Verbindung."),
 p.host.guarded&&warn("Die Lampen sind gesperrt. Öffne in Kaleido die Hoheitsliste und erlaube Luma das Schalten."),
 notice&&h("div",{role:"status"},note(notice)),
 (conflict||uncertain)&&line(warn("Speichern gesperrt. Gleiche deinen Entwurf mit dem letzten Stand ab."),btn("Stand prüfen",refresh)),
 p.host.targetState==="target_token_missing"&&warn("Kaleido fehlt der Schlüssel für die Lampenziele. Öffne in Home Assistant die App Kaleido und ergänze den Schlüssel unter Konfiguration → Lampenziele. Gekoppelt wird die Lampe in Prisma. Hier wählst du nur aus."),
 testBanner(c),
 appPage(c),
 dirty&&h("div",{className:"lu-box lu-sticky"},split(bold(changes.length+" ungesicherte Änderungen"),line(btn("Verwerfen",()=>{if(confirm("Entwurf verwerfen?"))change(null)}),btn("Änderungen prüfen",review,reviewHint,dialog?"outline":"default")))),
 dialog&&h(Modal,{opened:true,title:dialog.title,onClose:()=>!busy&&open(null),centered:true,size:"lg",withinPortal:false,closeButtonProps:{"aria-label":"Schließen"}},stack(dialog.body,dialog.action&&btn(dialog.button,()=>perform(dialog.action),reviewHint,"default"))))
}
