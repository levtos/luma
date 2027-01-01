const startColors={red:["Rot",255,0,0],orange:["Orange",255,128,0],yellow:["Gelb",255,215,0],lime:["Gelbgrün",160,230,0],green:["Grün",0,200,60],teal:["Petrol",0,170,170],blue:["Blau",0,90,255],indigo:["Indigo",75,40,220],violet:["Violett",150,50,255],magenta:["Magenta",235,30,170]}
const hex=rgb=>"#"+rgb.map(v=>v.toString(16).padStart(2,"0")).join("")
function variants(rgb,strength){
 // Keep the operations and half-to-even rounding in sync with design/catalogue.py.
 const round=x=>x%1===.5?2*Math.round(x/2):Math.round(x)
 const [r,g,b]=rgb.map(v=>v/255),v=Math.max(r,g,b),d=v-Math.min(r,g,b),sat=d?d/v:0
 const [rc,gc,bc]=d?[(v-r)/d,(v-g)/d,(v-b)/d]:[0,0,0]
 const h=(v===r?bc-gc:v===g?2+rc-bc:4+gc-rc)/6
 const mod1=x=>x<0?x%1+1:x%1
 const turn=degrees=>{
  const sector=mod1(mod1(h)+degrees/360)*6,i=Math.floor(sector),f=sector-i
  const p=v*(1-sat),q=v*(1-sat*f),t=v*(1-sat*(1-f))
  return [[v,t,p],[q,v,p],[p,v,t],[p,q,v],[t,p,v],[v,p,q]][i%6].map(c=>round(c*255))
 }
 const [degrees,white]=strength==="subtle"?[6,.18]:[12,.3]
 return [turn(-degrees),turn(degrees),rgb.map(c=>round(c+(255-c)*white))]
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
function NewName({c,label,add,names}){
 const [v,set]=useState(""),name=v.trim()
 return split(textField(label,v,set),btn("Hinzufügen",()=>{add(name);set("")},!name?"Gib zuerst einen Namen ein.":(names.includes(name)||name in Object.prototype||/[.]/.test(name))&&"Der Name ist belegt oder enthält einen Punkt. Wähle einen anderen Namen.",primary(c)))
}
function catalogPage(c){
 const cat=c.cfg.catalogue||{},colors=palette(c),disabled=cat.disabled||[]
 const swatch=(x,base=false)=>field(x.name,h("input",{type:"color","aria-label":x.name,value:hex(x.rgb),onChange:e=>c.set(["catalogue",base?"base":"manual",x.k],e.target.value.slice(1).match(/../g).map(a=>parseInt(a,16)),x.name,hex)}))
 return stack(box("Referenzfarben",note("Die Vorschau zeigt Referenzen. Von Hand geänderte Nuancen bleiben erhalten."),
 picker("Stärke",cat.strength||"balanced",[["balanced","Ausgewogen"],["subtle","Dezent"]],v=>c.set(["catalogue","strength"],v,"Stärke",x=>x==="balanced"?"Ausgewogen":"Dezent")),
 h(NewName,{c,label:"Weitere Grundfarbe",names:colors.flatMap(x=>[x.k,x.name]),add:k=>c.set(["catalogue","base",k],[255,128,64],k,hex)})),
 h("div",{className:"lu-cards"},...colors.map(x=>box(x.name,note(x.bridge?"Brückenfarbe":"Hauptfarbe"),
 strip([x,...x.children.filter(y=>y.on)].map(v=>hex(v.rgb))),
 h("details",null,h("summary",null,"Farbe bearbeiten"),swatch(x,true),...x.children.map(y=>line(check(y.name,y.on,on=>{
 if(on&&!y.auto&&!y.manual)c.set(["catalogue","manual",y.k],y.rgb,y.name,hex)
 c.set(["catalogue","disabled"],toggled(disabled,y.k,!on),"Deaktivierte Nuancen",a=>a.map(id=>colors.flatMap(z=>z.children).find(z=>z.k===id)?.name).join(", ")||"Keine")
 }),y.on&&swatch(y),y.on&&y.manual&&y.auto&&btn("Neu erzeugen",()=>c.ask(y.name,hex(y.rgb)+" → "+hex(y.auto),"Automatische Nuance verwenden",()=>c.set(["catalogue","manual",y.k],undefined,y.name,hex))))))))))
}
function profilesPage(c){
 const ps=c.cfg.colour_profiles||[],write=v=>c.set(["colour_profiles"],v,"Herstellerprofile",xs=>xs.map(x=>x.name).join(", ")||"Keine")
 return stack(box("Herstellerprofile",h(NewName,{c,label:"Profilname",names:ps.map(p=>p.name),add:name=>write([...ps,{name,lamps:[],locked:[]}])}),btn("Lampen zuordnen",()=>c.go("lamps")),numeric(c,["light_sources","lock_distance"],"Mindestabstand der Farben")),
 grid(...ps.map((p,i)=>box(p.name,textField("Name",p.name,v=>c.set(["colour_profiles",i,"name"],v,"Profilname")),note(namesOf(c)(p.lamps||[])),h("details",null,h("summary",null,"Gesperrte Farben ("+(p.locked||[]).length+")"),
 ...palette(c).map(x=>check(x.name,p.locked?.includes(x.k),on=>c.set(["colour_profiles",i,"locked"],toggled(p.locked||[],x.k,on),p.name+" · Sperren",xs=>xs.map(k=>startColors[k]?.[0]||k).join(", ")||"Keine")))),
 btn("Abgleichen",()=>{c.setScope(":"+i);c.go("balance")}),btn("Profil entfernen",()=>write(ps.filter((_,j)=>i!==j)))))))
}
function xyOf(rgb){
 const [r,g,b]=rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
 const x=.4124564*r+.3575761*g+.1804375*b,y=.2126729*r+.7151522*g+.072175*b,z=.0193339*r+.119192*g+.9503041*b
 return x+y+z?[x,y].map(v=>Number((v/(x+y+z)).toFixed(4))):[.3127,.329]
}
function rgbOf([x,y]){
 const z=1-x-y,linear=[3.2404542*x-1.5371385*y-.4985314*z,-.969266*x+1.8760108*y+.041556*z,.0556434*x-.2040259*y+1.0572252*z]
 return linear.map(v=>Math.max(0,v)/Math.max(...linear,.00001)).map(v=>Math.round(255*(v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055)))
}
function hueSat(rgb){
 const [r,g,b]=rgb,v=Math.max(...rgb),d=v-Math.min(...rgb)
 return d?[(360+60*(v===r?(g-b)/d:v===g?2+(b-r)/d:4+(r-g)/d))%360,d/v]:[0,0]
}
function tint(hue,sat){
 return [5,3,1].map(n=>{const k=(hue/60+n)%6;return Math.round(255*(1-sat*Math.max(0,Math.min(k,4-k,1))))})
}
function liveQueue(send,delay=300){
 let pending,busy=false,last=-Infinity,closed=false,timer,flight
 async function drain(){
 if(closed||busy||!pending)return
 const ms=last+delay-performance.now()
 if(ms>0){clearTimeout(timer);timer=setTimeout(drain,ms);return}
 const value=pending;pending=null;busy=true;last=performance.now()
 try{await (flight=send(value))}finally{busy=false;drain()}
 }
 // Closing hands back the send on its way, so that a stop can follow it.
 return {push:value=>{pending=value;drain()},close:()=>{closed=true;clearTimeout(timer);return Promise.resolve(flight).catch(()=>{})}}
}
function Balance({c}){
 // Saving empties the decision for a moment. Keep the last answer until the next one.
 const known=useRef([])
 if(c.p.lastDecision)known.current=lampIds(c).filter(k=>c.o.actual?.[k]?.colour)
 const ps=c.cfg.colour_profiles||[],ids=known.current
 const options=[...ps.map((p,i)=>[":"+i,"Profil · "+p.name]),...ids.map(k=>[k,titleOf(c,k)])]
 const [color,choose]=useState("red"),[proposal,propose]=useState(null),[omit,exclude]=useState([])
 const [intent,setIntent]=useState(null),[input,type]=useState(null),queue=useRef(null),current=useRef(c),hueRef=useRef(0)
 const seen=useRef(false),starting=useRef(false),runs=useRef(false),liveRef=useRef(false)
 current.current=c
 // The core says whether a test runs. `intent` is a start or stop it has not reported yet.
 const test=c.reasons.find(x=>x.rule_id==="test_mode")?.need
 if(c.p.state!=="active")seen.current=false
 else if(c.p.lastDecision)seen.current=test?.kind==="colour"&&!test.folder
 const core=seen.current,running=intent??core,live=running&&!c.forbidden
 runs.current=running;liveRef.current=live
 const cancel=()=>{const old=queue.current;queue.current=null;return old?.close()}
 // A save changes revision and session: the host refuses once, then the view knows both.
 async function deliver(value,quiet=true){
 try{await current.current.send("test",value,quiet)}
 catch{await wait(700);await current.current.send("test",value,quiet)}
 }
 async function end(quiet=true){
 await cancel();setIntent(false)
 try{await deliver({action:"stop"},quiet)}catch(error){setIntent(null);throw error}
 }
 function push(value){
 queue.current??=liveQueue(async latest=>{
 const mine=queue.current
 while(current.current.busy){await wait(100);if(queue.current!==mine)return}
 if(current.current.unknown||current.current.forbidden)return
 try{await deliver(latest)}catch{current.current.notify("Die letzte Änderung kam nicht an. Bewege den Schieber erneut.")}
 })
 queue.current.push(value)
 }
 useEffect(()=>()=>{if(runs.current||starting.current)end().catch(()=>{})},[])
 useEffect(()=>{if(c.forbidden&&running)end().catch(()=>{})},[c.forbidden,core])
 useEffect(()=>{if(intent===core)setIntent(null)},[intent,core])
 useEffect(()=>{if(!live)cancel()},[live])
 const key=options.some(x=>x[0]===c.scope)?c.scope:options[0]?.[0]
 if(!key)return note("Wähle eine erreichbare Farblampe oder lege ein Profil an.")
 const profile=key.startsWith(":"),index=Number(key.slice(1)),p=profile?ps[index]:ps.find(x=>x.lamps?.includes(key))
 const lamps=profile?ids.filter(k=>p.lamps?.includes(k)):[key],selected=lamps.filter(k=>!omit.includes(k))
 const columns=palette(c).map(x=>[x,...x.children.filter(y=>y.on)]),colors=columns.flat(),x=colors.find(v=>v.k===color)||colors[0]
 const pathFor=k=>profile?["colour_profiles",index,"xy",k]:["lamp_colour","xy",key,k]
 const reviewPath=profile?["colour_profiles",index,"reviewed"]:["lamp_colour","reviewed",key]
 const reviewed=readPath(c.cfg,reviewPath)||[]
 const path=pathFor(x.k),correction=k=>readPath(c.cfg,pathFor(k)),saved=v=>correction(v.k)||p?.xy?.[v.k]||xyOf(v.rgb)
 const target=xyOf(x.rgb),own=correction(x.k),old=saved(x),next=proposal||old
 const valid=v=>v.every(n=>n!==""&&n>=0&&n<=1)&&v[0]+v[1]<=1&&v[0]+v[1]>0
 const invalid=!valid(next)||input!==null&&!/^#[a-f0-9]{6}$/i.test(input)
 const rgb=rgbOf(valid(next)?next:old),[angle,sat]=hueSat(rgb),hue=sat?angle:hueRef.current
 const payload=(v,xy)=>({action:"colour",colour:v.k,lamps:selected,xy})
 const update=(xy,text=null)=>{type(text);propose(xy);if(live&&valid(xy))push(payload(x,xy))}
 const settle=()=>{propose(null);type(null)}
 const reset=()=>c.store(path,undefined,()=>{settle();if(liveRef.current)push(payload(x,!profile&&p?.xy?.[x.k]||target))})
 const change=v=>{
 const apply=()=>{choose(v.k);settle();if(liveRef.current)push(payload(v,saved(v)))}
 if(input!==null||proposal&&!same(proposal,old))c.ask("Änderung verwerfen?","Du hast die Farbe noch nicht übernommen.","Verwerfen und wechseln",apply)
 else apply()
 }
 const begin=()=>c.ask("Farbe testen?","Die gewählten Lampen folgen deinen Farben und Schiebern.","Jetzt bestätigen",async()=>{
 await cancel()
 starting.current=true
 try{await current.current.send("test",payload(x,next));setIntent(true)}finally{starting.current=false}
 })
 const slider=(label,value,max,background,set)=>field(label,h("input",{type:"range","aria-label":label,min:0,max,value:Math.round(value),style:{background},className:"lu-tint",onChange:e=>set(Number(e.target.value))}))
 const feedback=k=>{
 const actual=c.o.actual?.[k]
 if(!actual?.xy)return "Kein Farbwert gemeldet"
 if(actual.on&&actual.xy.every((value,i)=>Math.abs(value-next[i])<=.015))return "✓ Farbe gemeldet"
 return "Warte auf die gewählte Farbe"
 }
 return withAction(live?btn("Test beenden",()=>c.perform(()=>end(false)),c.lockHint,primary(c)):btn("Farbe testen",begin,c.actionHint||!selected.length&&"Wähle eine Farblampe."||invalid&&"Prüfe die Farbe.",primary(c)),
 stack(box("Auswahl",picker("Geltungsbereich",key,options,v=>{c.setScope(v);propose(null);type(null);exclude([])},live||c.dirty||!!proposal),
 line(...lamps.map(k=>check(titleOf(c,k),!omit.includes(k),on=>exclude(toggled(omit,k,!on)),live))),
 note("Tippe auf eine Farbe. Ein Haken zeigt, welche Farben schon abgeglichen sind."),
 h("div",{className:"lu-palette"},...columns.map(col=>stack(...col.map(v=>h("button",{type:"button",title:v.name+((correction(v.k)||reviewed.includes(v.k))?" · Geprüft":""),"aria-label":v.name,"aria-pressed":v.k===x.k,onClick:()=>change(v),style:{background:hex(v.rgb)}},correction(v.k)||reviewed.includes(v.k)?h("span",null,"✓"):null)))))),
 live&&!invalid&&h("ul",{role:"status"},...selected.map(k=>h("li",{key:k},titleOf(c,k)+": "+feedback(k)))),
 grid(box(x.name,tag(own?profile?"Profil":"Einzellampe":p?.xy?.[x.k]?"Profil":"Standard"),
 note("Ziel ist deine Wunschfarbe. Vorher zeigt, was Luma heute sendet. Nachher zeigt deine Änderung."),
 h("div",{className:"lu-compare"},...[["Ziel",target],["Vorher",old],["Nachher",next]].map(([label,v])=>stack(bold(label),strip([valid(v)?hex(rgbOf(v)):"transparent"]))))),
 box("Farbe anpassen",slider("Farbton",hue,360,"linear-gradient(to right,red,yellow,lime,cyan,blue,magenta,red)",v=>{hueRef.current=v;update(xyOf(tint(v,sat)))}),
 slider("Sättigung",sat*100,100,"linear-gradient(to right,white,"+hex(tint(hue,1))+")",v=>{hueRef.current=hue;update(xyOf(tint(hue,v/100)))}),
 field("Hex",h(Input,{"aria-label":"Hex",value:input??hex(rgb),onChange:e=>{
 const text=e.target.value;type(text)
 if(/^#[a-f0-9]{6}$/i.test(text))update(xyOf(String(text).slice(1).match(/../g).map(v=>parseInt(v,16))))
 }})),note("Zum Beispiel #ff8000. Die Helligkeit bleibt bei der Lichtregel."),
 h("details",null,h("summary",null,"Mehr"),...["X","Y"].map((k,i)=>numberField(k,next[i],v=>update(next.with(i,v)),0,1,"",.0001))),
 invalid&&warn("Prüfe den Hex-Wert und die Werte X und Y."),
 btn("Korrektur übernehmen",()=>c.store(path,next,settle),c.lockHint||c.otherDraft||(invalid?"Prüfe die Farbe.":same(next,old)&&"Noch unverändert. Bewege einen Schieber.")),
 btn("Passt",()=>c.store(reviewPath,[...reviewed,x.k],settle),c.lockHint||c.otherDraft||reviewed.includes(x.k)&&"Schon abgehakt."||(!same(next,old)||invalid)&&"Übernimm zuerst deine Korrektur."),
 btn("Übernommenen Wert verwenden",reset,c.lockHint||c.otherDraft||!own),
 btn("Nächste Farbe",()=>change(colors[(colors.indexOf(x)+1)%colors.length]))))))
}
function whitesPage(c){
 const ts=c.cfg.tones||{},add=(name,k=4000)=>c.set(["tones",name],{kind:"static",kelvin:k},name,toneText)
 return stack(box("Weißton anlegen",h(NewName,{c,label:"Eigener Weißton",names:Object.keys(ts),add}),btn("Tagesphasen",()=>c.go("phases"))),
 h("div",{className:"lu-cards"},...[2700,4000,5000,6500].map(k=>box(k+" K",h("div",{className:"lu-white",style:{background:lightColor(k)}}),btn(ts[k+" K"]?"Angelegt":"Als Vorlage anlegen",()=>add(k+" K",k),!!ts[k+" K"])))),
 grid(...Object.keys(ts).map(k=>box(k,toneStrip(ts[k]),note(toneText(ts[k])),h("details",null,h("summary",null,"Weißton bearbeiten"),toneBox(c,["tones",k],k))))))
}
