const withAction=(action,body)=>stack(h("div",{className:"lu-action"},action),body)
const stack=(...xs)=>h("div",{className:"lu-stack"},...xs),line=(...xs)=>h("div",{className:"lu-line"},...xs),split=(...xs)=>h("div",{className:"lu-split"},...xs),grid=(...xs)=>h("div",{className:"lu-grid"},...xs)
const note=(...xs)=>h(Text,{component:"p",className:"lu-note",size:"sm",c:"dimmed"},...xs),bold=t=>h("strong",null,t),box=(title,...xs)=>h(Paper,{component:"section",className:"lu-box",withBorder:true},title&&h(Title,{order:2},title),...xs)
const icon=n=>h("svg",{"aria-hidden":true,width:21,height:21,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.75,strokeLinecap:"round",strokeLinejoin:"round"},h("path",{d:icons[n]||icons.lamp}))
const tag=(t,i="info")=>h(Badge,{variant:"default",className:"lu-tag","data-state":i,leftSection:icon(i)},t)
const hints={
 "Vorheriges":"Das ist der Anfang. Gehe vorwärts.",
 "Nächstes":"Das ist das Ende. Gehe zurück.",
 "Helligkeit übernehmen":"Schon übernommen. Ändere zuerst die Helligkeit.",
 "Weißton übernehmen":"Schon übernommen. Wähle zuerst einen eigenen Weißton.",
 "Übernehmen":"Schon übernommen. Ändere zuerst die Freigabe.",
 "Übernommenen Wert verwenden":"Du nutzt schon die Vorgabe. Passe die Farbe zuerst an.",
 "Angelegt":"Schon vorhanden. Ändere die Vorlage weiter unten.",
 "Fernseher übernehmen":"Du nutzt schon die Felder des Fernsehers. Wähle zuerst ein anderes Feld.",
 "Merken":"Luma darf hier nur lesen. Speichere die Auswahl in Prisma.",
 "Bild holen":"Einzelbilder sind noch nicht verfügbar. Verwende eine Vorlage.",
 "Aufnahmetakt je Titel":"Noch nicht verfügbar. Nutze die Vorgabe des Geräts.",
 "Cover":"Prisma liefert noch kein Titelbild. Wähle eine Vorlage.",
 "Offline auswerten":"Der Test ohne Lampen fehlt noch. Warte auf die nächste Erweiterung."
}
const saveHint="Noch nicht gespeichert. Prüfe deine Änderungen und speichere sie."
const waitHint="Luma arbeitet noch. Warte kurz."
function btn(label,onClick,blocked=false,variant="outline",glyph){
 if(label==="Hoch"||label==="Runter")return h(Button,{type:"button",variant:"outline",onClick,disabled:!!blocked,"aria-label":label,"aria-description":blocked?(typeof blocked==="string"?blocked:label==="Hoch"?"Erste Zeile":"Letzte Zeile"):undefined},label==="Hoch"?"↑":"↓")
 const reason=typeof blocked==="string"?blocked:blocked&&hints[label]
 const button=h(Button,{type:"button",variant:variant==="ghost"?"subtle":variant==="default"?"filled":"default",onClick,disabled:!!blocked,"aria-description":blocked?reason||waitHint:undefined,leftSection:glyph?icon(glyph):null},label)
 return blocked?h("div",{className:"lu-blocked"},button,h("small",null,reason||waitHint)):button
}
const tile=(title,i,description,onClick)=>h(UnstyledButton,{type:"button",className:"lu-setting-link",onClick},icon(i),h("span",null,bold(title),note(description)),icon("right"))
const warn=t=>h(Alert,{variant:"light",color:"yellow",title:"Hinweis",icon:icon("alert")},t), wait=ms=>new Promise(r=>setTimeout(r,ms))
const labelOf=(items,key,unknown="Unbekannt")=>items.find(x=>x[0]===key)?.[1]??unknown
const yes=v=>v==null?"Unbekannt":v?"Ja":"Nein", when=v=>v?new Date(v).toLocaleString("de-DE"):"Zeit unbekannt"
const PHASES={early_morning:"Frühmorgen",morning:"Morgen",late_morning:"Spätmorgen",forenoon:"Vormittag",midday:"Mittag",afternoon:"Nachmittag",late_afternoon:"Später Nachmittag",early_evening:"Früher Abend",evening:"Abend",late_evening:"Spätabend",early_night:"Frühe Nacht",night:"Nacht"}
const MAIN_NAMES={morning:"Morgen",day:"Tag",evening:"Abend",night:"Nacht"}
const DEVICES={appletv:"Apple TV",tv:"Fernseher",ps5:"PlayStation 5",nintendo:"Nintendo",pc:"PC",homepods:"Musik"}
const EFFECT={standard:"Standard",theater:"Theater-Mode",immersive:"Immersiv",spring:"Frühling",summer:"Sommer",autumn:"Herbst",winter:"Winter",sunrise:"Sonnenaufgang"}
const TERMS={...PHASES,...DEVICES,...EFFECT,home:"Zuhause",parents:"Bei den Eltern",away:"Abwesend",awake:"Wach",waking:"Wecken",pre_sleep:"Vor dem Schlafen",sleep:"Schlaf",playing:"Wiedergabe",paused:"Pause",idle:"Inaktiv",menu:"Menü",stopped:"Beendet",automatic:"Automatisch",manual:"Von Hand",held:"Zuletzt bestätigt",valid:"Bestätigt",unknown:"Unbekannt",stale:"Stand veraltet",not_applicable:"Entfällt"}
const human=v=>typeof v==="boolean"?yes(v):typeof v==="number"?String(v):TERMS[v]||"Unbekannt"
function titleOf(c,key){const found=c.p.devices?.find(d=>d.resource===key)?.name;return found&&found!==key&&!/^[a-z_]+\./i.test(found)?found:c.all.includes(key)?"Lampe "+(1+c.all.indexOf(key)):"Lampe ohne Namen"}
const groupSlot=(c,k)=>!!c.spec.groups?.items.properties.contract.enum.includes(k)
const groupLink=(c,k)=>groupSlot(c,k)&&c.p.links?.find(x=>x.key===k&&x.status==="connected")
const groupName=(c,k)=>groupLink(c,k)?.displayName||"Gruppe ohne Namen"
const groupMembers=(c,k)=>groupLink(c,k)?.members??c.o.members?.[k]??[]
const groupList=c=>xs=>xs.filter(k=>groupLink(c,k)).map(k=>groupName(c,k)).join(", ")||"Nur Wohnbereich"
const reachability=a=>a?.reachable==null?"Wird geladen …":a.reachable?"Erreichbar":"Nicht erreichbar"
const field=(label,control,hint)=>h("label",{className:"lu-field"},label,control,hint&&note(hint))
const numberField=(label,value,update,min,max,unit="",step=1,disabled=false)=>h(NumberControl,{label,value,update,min,max,unit,step,disabled})
function NumberControl({label,value,update,min,max,unit,step,disabled}){
 const [editing,freeze]=useState(null)
 const minutes=unit==="s"&&(editing??(value>=60))
 const scale=minutes?60:1, suffix=minutes?"Minuten":unit
 const slider=unit==="%"&&/Helligkeit/i.test(label)
 const shown=value===""?"":minutes?Number((value/60).toFixed(6)):value
 const number=h(Input,{"aria-label":label,type:"number",required:true,min:min/scale,max:max/scale,step:minutes?"any":step,value:shown,disabled,
 onFocus:()=>freeze(minutes),onBlur:()=>freeze(null),
 onChange:e=>update(e.target.value===""?"":minutes?Number((Math.round(Number(e.target.value)*60/step)*step).toFixed(3)):Number(e.target.value))})
 if(!slider)return field(label+(suffix?" ("+suffix+")":""),number)
 return h("div",{className:"lu-field"},label+" (%)",h("div",{className:"lu-bright"},
 h("input",{type:"range","aria-label":label+" als Schieber",min,max,step,value:value===""?min:value,disabled,onChange:e=>update(Number(e.target.value))}),number))
}
const timeText=s=>s>=60?Math.floor(s/60)+" min"+(s%60?" "+s%60+" s":""):s+" s"
const picker=(label,value,items,update,disabled=false)=>field(label,h(NativeSelect,{"aria-label":label,value:value??"",disabled,onChange:e=>update(e.target.value)},...items.map(([v,t])=>h("option",{key:v,value:v},t))))
const check=(label,checked,update,disabled=false)=>h(Checkbox,{className:"lu-check",label,checked:Boolean(checked),disabled,onChange:e=>update(e.currentTarget.checked)})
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
