const startColors={red:["Rot",255,0,0],orange:["Orange",255,128,0],yellow:["Gelb",255,215,0],lime:["Gelbgrün",160,230,0],green:["Grün",0,200,60],teal:["Petrol",0,170,170],blue:["Blau",0,90,255],indigo:["Indigo",75,40,220],violet:["Violett",150,50,255],magenta:["Magenta",235,30,170]}
const hex=rgb=>"#"+rgb.map(v=>v.toString(16).padStart(2,"0")).join("")
function variants(rgb,strength){
 const [r,g,b]=rgb,max=Math.max(...rgb),min=Math.min(...rgb),d=max-min,subtle=strength==="subtle"
 const hue=!d?0:max===r?(g-b)/d:max===g?2+(b-r)/d:4+(r-g)/d
 const turn=a=>[0,4,2].map(n=>{const k=(n+hue+a+6)%6;return Math.round(max-d*Math.max(0,Math.min(k,4-k,1)))})
 return [turn(subtle?-.1:-.2),turn(subtle?.1:.2),rgb.map(v=>Math.round(v+(255-v)*(subtle?.18:.3)))]
}
function palette(c){
 const cat=c.cfg.catalogue||{}
 return [...new Set([...Object.keys(startColors),...Object.keys(cat.base||{})])].map((k,i)=>{
 const rgb=cat.base?.[k]||startColors[k].slice(1),auto=variants(rgb,cat.strength),name=startColors[k]?.[0]||k
 return {k,rgb,name,bridge:i<10&&i%2===1,children:[1,2,3,4,5].map(n=>{
 const id=k+"."+n,manual=cat.manual?.[id],v=manual||auto[n-1]
 return {k:id,name:name+" "+n,rgb:v||rgb,manual,auto:auto[n-1],on:!!v&&!cat.disabled?.includes(id)}
 })}
 })
}
const textField=(label,value,update)=>field(label,h(Input,{"aria-label":label,value,maxLength:40,onChange:e=>update(e.target.value)}))
function NewName({label,add,names}){
 const [v,set]=useState(""),name=v.trim()
 return line(textField(label,v,set),btn("Hinzufügen",()=>{add(name);set("")},!name?"Gib zuerst einen Namen ein.":(names.includes(name)||name in Object.prototype||/[.]/.test(name))&&"Der Name ist belegt oder enthält einen Punkt. Wähle einen anderen Namen."))
}
function catalogPage(c){
 const cat=c.cfg.catalogue||{},colors=palette(c),disabled=cat.disabled||[]
 const swatch=(x,base=false)=>field(x.name,h("input",{type:"color","aria-label":x.name,value:hex(x.rgb),onChange:e=>c.set(["catalogue",base?"base":"manual",x.k],e.target.value.slice(1).match(/../g).map(a=>parseInt(a,16)),x.name,hex)}))
 return stack(box("Referenzfarben",note("Die Vorschau zeigt Referenzen. Von Hand geänderte Nuancen bleiben erhalten."),
 picker("Stärke",cat.strength||"balanced",[["balanced","Ausgewogen"],["subtle","Dezent"]],v=>c.set(["catalogue","strength"],v,"Stärke",x=>x==="balanced"?"Ausgewogen":"Dezent")),
 h(NewName,{label:"Weitere Grundfarbe",names:colors.flatMap(x=>[x.k,x.name]),add:k=>c.set(["catalogue","base",k],[255,128,64],k,hex)})),
 h("div",{className:"lu-cards"},...colors.map(x=>box(x.name,note(x.bridge?"Brückenfarbe":"Hauptfarbe"),
 strip([x,...x.children.filter(y=>y.on)].map(v=>hex(v.rgb))),
 h("details",null,h("summary",null,"Farbe bearbeiten"),swatch(x,true),...x.children.map(y=>line(check(y.name,y.on,on=>{
 if(on&&!y.auto&&!y.manual)c.set(["catalogue","manual",y.k],y.rgb,y.name,hex)
 c.set(["catalogue","disabled"],toggled(disabled,y.k,!on),"Deaktivierte Nuancen",a=>a.map(id=>colors.flatMap(z=>z.children).find(z=>z.k===id)?.name).join(", ")||"Keine")
 }),y.on&&swatch(y),y.on&&y.manual&&y.auto&&btn("Neu erzeugen",()=>c.ask(y.name,hex(y.rgb)+" → "+hex(y.auto),"Automatische Nuance verwenden",()=>c.set(["catalogue","manual",y.k],undefined,y.name,hex))))))))))
}
function profilesPage(c){
 const ps=c.cfg.colour_profiles||[],write=v=>c.set(["colour_profiles"],v,"Herstellerprofile",xs=>xs.map(x=>x.name).join(", ")||"Keine")
 return stack(box("Herstellerprofile",h(NewName,{label:"Profilname",names:ps.map(p=>p.name),add:name=>write([...ps,{name,lamps:[],locked:[]}])}),btn("Lampen zuordnen",()=>c.go("lamps")),numeric(c,["light_sources","lock_distance"],"Mindestabstand der Farben")),
 grid(...ps.map((p,i)=>box(p.name,textField("Name",p.name,v=>c.set(["colour_profiles",i,"name"],v,"Profilname")),note(namesOf(c)(p.lamps||[])),h("details",null,h("summary",null,"Gesperrte Farben ("+(p.locked||[]).length+")"),
 ...palette(c).map(x=>check(x.name,p.locked?.includes(x.k),on=>c.set(["colour_profiles",i,"locked"],toggled(p.locked||[],x.k,on),p.name+" · Sperren",xs=>xs.map(k=>startColors[k]?.[0]||k).join(", ")||"Keine")))),
 btn("Abgleichen",()=>{c.setScope(":"+i);c.go("balance")}),btn("Profil entfernen",()=>write(ps.filter((_,j)=>i!==j)))))))
}
function xyOf(rgb){
 const [r,g,b]=rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
 const x=.4124564*r+.3575761*g+.1804375*b,y=.2126729*r+.7151522*g+.072175*b,z=.0193339*r+.119192*g+.9503041*b
 return x+y+z?[x,y].map(v=>Number((v/(x+y+z)).toFixed(4))):[.3127,.329]
}
const xyText=v=>v.join(" / ")
function Balance({c}){
 const ps=c.cfg.colour_profiles||[],ids=lampIds(c).filter(k=>c.o.actual?.[k]?.colour)
 const options=[...ps.map((p,i)=>[":"+i,"Profil · "+p.name]),...ids.map(k=>[k,titleOf(c,k)])]
 const [color,choose]=useState("red"),[proposal,propose]=useState(null),[omit,exclude]=useState([])
 const key=options.some(x=>x[0]===c.scope)?c.scope:options[0]?.[0]
 if(!key)return note("Wähle eine erreichbare Farblampe oder lege ein Profil an.")
 const profile=key.startsWith(":"),index=Number(key.slice(1)),p=profile?ps[index]:ps.find(x=>x.lamps?.includes(key))
 const lamps=profile?ids.filter(k=>p.lamps?.includes(k)):[key],selected=lamps.filter(k=>!omit.includes(k))
 const colors=palette(c).flatMap(x=>[x,...x.children.filter(y=>y.on)]),x=colors.find(v=>v.k===color)||colors[0]
 const path=profile?["colour_profiles",index,"xy",x.k]:["lamp_colour","xy",key,x.k]
 const target=xyOf(x.rgb),own=readPath(c.cfg,path),old=own||p?.xy?.[x.k]||target,next=proposal||old
 const change=k=>{choose(k);propose(null)}
 const invalid=next.some(v=>v===""||v<0||v>1)||next[0]+next[1]>1||next[0]+next[1]===0
 return grid(box("Auswahl",picker("Geltungsbereich",key,options,v=>{c.setScope(v);propose(null);exclude([])},c.dirty),picker("Farbe und Nuance",x.k,colors.map(v=>[v.k,v.name]),change,c.dirty),
 ...lamps.map(k=>check(titleOf(c,k),!omit.includes(k),on=>exclude(toggled(omit,k,!on)))),
 note("Vergleiche direkt an der Lampe. Die Helligkeit bestimmt die Lichtregel. Nach einer Stunde ohne Änderung endet der Test."),
 btn("Farbe testen",()=>c.event("test",{action:"colour",colour:x.k,lamps:selected,xy:next},"Farbe testen?"),c.actionHint||!selected.length&&"Keine Lampe ausgewählt. Wähle eine Farblampe."||invalid&&"Prüfe die Farbwerte X und Y."),
 btn("Test beenden",()=>c.event("test",{action:"stop"},"Test beenden?"),c.lockHint)),
 box(x.name,tag(own?profile?"Profil":"Einzellampe":p?.xy?.[x.k]?"Profil":"Standard"),
 h("div",{className:"lu-compare"},...[["Ziel",target],["Vorher",old],["Nachher",next]].map(([label,v])=>stack(bold(label),strip([invalid&&label==="Nachher"?"transparent":lightColor(v)]),note(xyText(v))))),
 ...["X","Y"].map((k,i)=>numberField(k,next[i],v=>propose(next.with(i,v)),0,1,"",.0001)),
 invalid&&warn("Die Summe muss größer als 0 und höchstens 1 sein."),
 btn("Korrektur übernehmen",()=>{c.set(path,next,x.name+" · Korrektur",xyText);propose(null)},invalid?"Prüfe die Farbwerte X und Y.":same(next,old)&&"Noch unverändert. Passe X oder Y an."),
 btn("Übernommenen Wert verwenden",()=>{c.set(path,undefined,x.name+" · Korrektur",xyText);propose(null)},!own),
 btn("Nächste Farbe",()=>change(colors[(colors.indexOf(x)+1)%colors.length].k),c.dirty?saveHint:proposal&&"Dein Vorschlag ist offen. Übernimm zuerst die Korrektur.")))
}
function whitesPage(c){
 const ts=c.cfg.tones||{},add=(name,k=4000)=>c.set(["tones",name],{kind:"static",kelvin:k},name,toneText)
 return stack(h("div",{className:"lu-cards"},...[2700,4000,5000,6500].map(k=>box(k+" K",strip([lightColor(k)]),btn(ts[k+" K"]?"Angelegt":"Als Vorlage anlegen",()=>add(k+" K",k),!!ts[k+" K"])))),
 box("Weißton anlegen",h(NewName,{label:"Eigener Weißton",names:Object.keys(ts),add}),btn("Tagesphasen",()=>c.go("phases"))),grid(...Object.keys(ts).map(k=>box(k,toneStrip(ts[k]),note(toneText(ts[k])),h("details",null,h("summary",null,"Weißton bearbeiten"),toneBox(c,["tones",k],k))))))
}
