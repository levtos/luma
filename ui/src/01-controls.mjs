const stack=(...xs)=>h("div",{className:"lu-stack"},...xs),line=(...xs)=>h("div",{className:"lu-line"},...xs),split=(...xs)=>h("div",{className:"lu-split"},...xs),grid=(...xs)=>h("div",{className:"lu-grid"},...xs)
const note=(...xs)=>h("p",{className:"lu-note"},...xs),bold=t=>h("strong",null,t),box=(title,...xs)=>h("section",{className:"lu-box"},title&&h("h2",null,title),...xs)
const icon=n=>h("svg",{"aria-hidden":true,width:21,height:21,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.75,strokeLinecap:"round",strokeLinejoin:"round"},h("path",{d:icons[n]||icons.lamp}))
const tag=(t,i="info")=>h("span",{className:"lu-tag"},icon(i),t)
const btn=(label,onClick,disabled=false,variant="outline",glyph)=>h(Button,{type:"button",variant,onClick,disabled},glyph&&icon(glyph),label)
const tile=(title,i,description,onClick)=>h(ModuleTile,{title,icon:icon(i),description,onClick})
const warn=t=>h(Alert,{tone:"warning"},t), wait=ms=>new Promise(r=>setTimeout(r,ms))
const labelOf=(items,key,unknown="Unbekannt")=>items.find(x=>x[0]===key)?.[1]??unknown
const yes=v=>v==null?"Unbekannt":v?"Ja":"Nein", when=v=>v?new Date(v).toLocaleString("de-DE"):"Zeit unbekannt"
const PHASES={early_morning:"Frühmorgen",morning:"Morgen",late_morning:"Spätmorgen",forenoon:"Vormittag",midday:"Mittag",afternoon:"Nachmittag",late_afternoon:"Später Nachmittag",early_evening:"Früher Abend",evening:"Abend",late_evening:"Spätabend",early_night:"Frühe Nacht",night:"Nacht"}
const MAIN_NAMES={morning:"Morgen",day:"Tag",evening:"Abend",night:"Nacht"}
const DEVICES={appletv:"Apple TV",tv:"Fernseher",ps5:"PlayStation 5",nintendo:"Nintendo",pc:"PC",homepods:"Musik"}
const EFFECT={standard:"Standard",theater:"Theater-Mode",immersive:"Immersiv",spring:"Frühling",summer:"Sommer",autumn:"Herbst",winter:"Winter",sunrise:"Sonnenaufgang"}
const TERMS={...PHASES,...DEVICES,...EFFECT,home:"Zuhause",parents:"Bei den Eltern",away:"Abwesend",awake:"Wach",waking:"Wecken",pre_sleep:"Vor dem Schlafen",sleep:"Schlaf",playing:"Wiedergabe",paused:"Pause",idle:"Inaktiv",menu:"Menü",stopped:"Beendet",automatic:"Automatisch",manual:"Von Hand",held:"Zuletzt bestätigt",valid:"Bestätigt",unknown:"Unbekannt",stale:"Stand veraltet",not_applicable:"Entfällt"}
const human=v=>typeof v==="boolean"?yes(v):typeof v==="number"?String(v):TERMS[v]||"Unbekannt"
function titleOf(c,key){const found=c.p.devices?.find(d=>d.resource===key)?.name;return found&&found!==key&&!/^[a-z_]+\./i.test(found)?found:"Lampe "+(1+c.all.findIndex(d=>d===key))}
const groupName=k=>"Lichtgruppe "+Number(k.slice(-2))
const field=(label,control,hint)=>h("label",{className:"lu-field"},label,control,hint&&note(hint))
const numberField=(label,value,update,min,max,unit="",step=1,disabled=false)=>field(label+(unit?" ("+unit+")":""),h(Input,{"aria-label":label,type:"number",required:true,min,max,step,value:value??"",disabled,onChange:e=>update(e.target.value===""?"":Number(e.target.value))}))
const picker=(label,value,items,update,disabled=false)=>field(label,h(Select,{"aria-label":label,value:value??"",disabled,onChange:e=>update(e.target.value)},...items.map(([v,t])=>h("option",{key:v,value:v},t))))
const check=(label,checked,update,disabled=false)=>h("label",{className:"lu-check"},h(Checkbox,{"aria-label":label,checked:Boolean(checked),disabled,onCheckedChange:v=>update(v===true)}),label)
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const readPath=(o,path)=>path.reduce((a,k)=>a?.[k],o)
function assign(o,path,value){
 let ref=o
 for(const [i,k] of path.slice(0,-1).entries())ref=ref[k]??=(typeof path[i+1]==="number"?[]:{})
 if(value===undefined)delete ref[path.at(-1)]
 else ref[path.at(-1)]=structuredClone(value)
}
function neutral(c){
 const vals=c.cfg.neutral_wish, spec=c.spec.neutral_wish
 return box("Wenn die Tagesphase fehlt",note("Beim ersten Einschalten ohne bekannte Phase. Brennendes Licht bleibt unverändert."),
 line(...Object.entries(spec.properties).map(([k,s])=>numberField(s.title,vals[k],v=>c.set(["neutral_wish",k],v,"Neutrales Licht · "+s.title,x=>x+" "+s["x-unit"]),s.minimum,s.maximum,s["x-unit"]))),
 btn("Auf Standard zurücksetzen",()=>c.set(["neutral_wish"],spec.default,"Neutrales Licht",x=>x.kelvin+" K · "+x.brightness_percent+" %")))
}
