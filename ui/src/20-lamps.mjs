const toggled=(xs,x,on)=>on?[...new Set([...xs,x])]:xs.filter(k=>k!==x)
const lampIds=c=>(c.cfg.resources||[]).map(d=>d.resource).filter(k=>k!==c.cfg.bias_switch&&!Object.values(c.cfg.light_sources?.switches||{}).includes(k))
const namesOf=c=>xs=>xs.map(k=>titleOf(c,k.resource||k)).join(", ")||"Keine"
function lampChecks(c,path,title,ids=lampIds(c)){
 const xs=readPath(c.cfg,path)||[]
 return stack(bold(title),...ids.map(k=>check(titleOf(c,k),xs.includes(k),on=>c.set(path,toggled(xs,k,on),title,namesOf(c)))),!ids.length&&note("Wähle zuerst Lampen aus."))
}
function lampsPage(c){
 const ps=c.cfg.colour_profiles||[],rs=c.cfg.resources||[],keys=lampIds(c)
 const add=(c.p.devices||[]).filter(d=>!rs.some(x=>x.resource===d.resource))
 return stack(box("Auswahl",note("Gekoppelt wird die Lampe in Prisma. Hier wählst du nur aus."),picker("Lampe hinzufügen","",[["","Bitte wählen"],...add.map(d=>[d.resource,titleOf(c,d.resource)])],k=>{
 const d=add.find(x=>x.resource===k)
 if(d)c.set(["resources"],[...rs,{template:d.kind,resource:k}],"Auswahl",namesOf(c))
 },!add.length||rs.length>=32),!add.length&&note("Keine weiteren Lampen verfügbar. Prüfe die Verknüpfungen in Kaleido.")),
 grid(...keys.map(k=>{
 const a=c.o.actual?.[k],gs=Object.keys(c.o.members||{}).filter(g=>c.o.members[g].includes(k))
 return box(titleOf(c,k),note(gs.filter(k=>groupLink(c,k)).map(k=>groupName(c,k)).join(", ")||"Ohne Gruppe"),tag(reachability(a)),c.p.PermissionPrompt&&h(c.p.PermissionPrompt,{resource:k}),h("details",null,h("summary",null,"Lampe bearbeiten"),stack(
 note(a?.known?[a.colour&&"RGB",a.white&&"Weiß",a.simple&&"An/Aus",a.min&&a.max&&a.min+"–"+a.max+" K","Überblenden "+yes(a.fade)].filter(Boolean).join(" · "):"Fähigkeiten unbekannt"),
 a?.colour&&picker("Herstellerprofil",String(ps.findIndex(p=>p.lamps?.includes(k))),[["-1","Ohne Profil"],...ps.map((p,i)=>[String(i),p.name])],v=>ps.forEach((p,i)=>{
 if(!!p.lamps?.includes(k)===(i===Number(v)))return
 c.set(["colour_profiles",i,"lamps"],toggled(p.lamps||[],k,i===Number(v)),p.name,namesOf(c))
 })),
 a?.colour&&pages.balance&&btn("Eigene Korrektur",()=>{c.setScope(k);c.go("balance")}),
 btn("Entfernen",()=>c.set(["resources"],rs.filter(d=>d.resource!==k),"Auswahl",namesOf(c))))))
 })))
}
function order(xs,i,write,remove=true){
 function move(n){const copy=xs.slice();copy.splice(i+n,0,...copy.splice(i,1));write(copy)}
 return line(btn("Hoch",()=>move(-1),!i),btn("Runter",()=>move(1),i===xs.length-1),remove&&btn("Entfernen",()=>write(xs.filter((_,j)=>i!==j))))
}
const seasons=["spring","summer","autumn","winter"]
const foldersOf=c=>[...new Map([...seasons,"standard","sunrise"].map(k=>[k,k==="standard"?"Standardbild":EFFECT[k]]).concat(Object.entries(occasionNames),[["private-time","Private Time und Date"]],c.folders.map(f=>[f.key,f.name])))]
const folderName=c=>k=>labelOf(foldersOf(c),k,"Nicht zugeordnet")
const folderPick=(c,path,title)=>picker(title,readPath(c.cfg,path),[["","Nicht zugeordnet"],...foldersOf(c)],v=>c.set(path,v,title,folderName(c)))
function numeric(c,path,label){
 let s={properties:c.spec}
 for(const k of path)s=s.properties[k]
 const u=s["x-unit"]||""
 return numberField(label||s.title,readPath(c.cfg,path)??s.default,v=>c.set(path,v,label||s.title,x=>u==="s"?timeText(x):x+" "+u),s.minimum,s.maximum,u,s.multipleOf||1)
}
