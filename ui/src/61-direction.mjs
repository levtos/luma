const directionEdges=["Links","Oben","Rechts","Unten"]
const defaultCrop=[3,3,3,3]
const limitDirection=(value,min,max)=>Math.min(max,Math.max(min,value))
const directionPercent=value=>value*100+"%"
const directionRound=value=>Number(value.toFixed(1))
const rectangularFields=Array(5).fill("rectangle")
const directionShapes=[["rectangle","Rechteck"],["circle","Kreis"],["triangle","Dreieck"]]
const directionAspects={"16:9":16/9,"4:3":4/3,cinema:2.39}
function directionCrop(margins,size,format){
 const [left,top,right,bottom]=margins,width=1-left-right,height=1-top-bottom,ratio=directionAspects[format]
 if(!ratio)return [left,top,1-right,1-bottom]
 const display=size[0]/size[1],edge=Math.max(0,width-height*ratio/display)/2,rim=Math.max(0,height-width*display/ratio)/2
 return [left+edge,top+rim,1-right-edge,1-bottom-rim]
}

function decodeDirection(sample){
 if(typeof sample?.pixels!=="string")return null
 try{
 const raw=atob(sample.pixels)
 return raw.length===32*18*3?Uint8Array.from(raw,char=>char.charCodeAt(0)):null
 }catch{return null}
}

function useDirectionImage(read,source){
 const [image,setImage]=useState(null)
 useEffect(()=>{
 if(!read)return
 let timer,request
 const stop=()=>{clearTimeout(timer);request?.abort();request=null}
 async function poll(){
 const current=new AbortController()
 request=current
 try{
 const sample=await read(source,current.signal)
 if(!current.signal.aborted)setImage({source,state:sample.state,at:sample.captured_at,pixels:decodeDirection(sample)})
 }catch{
 if(!current.signal.aborted)setImage({source,state:"error"})
 }finally{
 if(!current.signal.aborted)timer=setTimeout(poll,1000)
 }
 }
 function visibility(){
 stop()
 if(document.visibilityState==="visible")poll()
 else setImage(null)
 }
 document.addEventListener("visibilitychange",visibility)
 visibility()
 return ()=>{stop();document.removeEventListener("visibilitychange",visibility)}
 },[read,source])
 return image?.source===source?image:null
}

function directionStatus(image,available){
 if(!available)return "Diese Kaleido-Version kann hier noch kein Bild zeigen."
 if(!image)return "Luma wartet auf ein Bild."
 const at=Date.parse(image.at)
 const seconds=Math.max(0,Math.floor((Date.now()-at)/1000))
 const age=Number.isFinite(seconds)?"Bild vor "+seconds+" s":"Zeit des Bildes unbekannt"
 if(image.state==="unlinked")return "Kein Bild. Wähle eine Farbquelle in Kaleido unter Verknüpfungen."
 if(image.state==="inactive")return "Kein Bild. Die Farbquelle liefert noch kein Bild."
 if(image.state==="error")return "Kein Bild. Prüfe die Farbquelle in Kaleido."
 if(image.state==="black")return "Das Bild ist schwarz. "+age+"."
 if(!image.pixels)return "Kein Bild. Warte auf die Farbquelle."
 return seconds>=10?"Das Bild ist alt. "+age+".":age+"."
}

function DirectionCanvas({pixels}){
 const ref=useRef(null)
 useEffect(()=>{
 if(!pixels)return
 const ctx=ref.current.getContext("2d"),image=ctx.createImageData(32,18)
 for(let cell=0;cell<32*18;cell++){
 image.data.set(pixels.subarray(cell*3,cell*3+3),cell*4)
 image.data[cell*4+3]=255
 }
 ctx.putImageData(image,0,0)
 },[pixels])
 return pixels?h("canvas",{ref,width:32,height:18,role:"img","aria-label":"Farbraster vom Bildschirm"}):null
}

function directionHSV([red,green,blue]){
 const top=Math.max(red,green,blue),delta=top-Math.min(red,green,blue)
 if(!delta)return [0,0,top/255]
 const sector=top===red?(green-blue)/delta:top===green?2+(blue-red)/delta:4+(red-green)/delta
 return [(sector/6+1)%1,delta/top,top/255]
}

function directionColour(rgb){
 const [hue,saturation]=directionHSV(rgb)
 const sat=Math.max(.8,Math.round(saturation*255)/255)
 const sector=Math.round(hue*255)/255*6
 return hex([5,3,1].map(offset=>{
 const k=(offset+sector)%6
 return Math.round(255*(1-sat*Math.max(0,Math.min(k,4-k,1))))
 }))
}

// Use the same cell centres, votes and gain as design/live_picture.py for this frame.
function directionMeasure(pixels,[left,top,right,bottom],shape="rectangle"){
 const families=Array.from({length:12},()=>({count:0,sum:0,rgb:[0,0,0]}))
 const midX=(left+right)/2,midY=(top+bottom)/2,radius=Math.min((right-left)*32,(bottom-top)*18)/2
 let count=0,lit=0,total=0
 for(let y=0;y<18;y++){
 const cy=(y+.5)/18
 if(cy<top||cy>=bottom)continue
 for(let x=0;x<32;x++){
 const cx=(x+.5)/32
 if(cx<left||cx>=right)continue
 if(shape==="circle"&&((cx-midX)*32)**2+((cy-midY)*18)**2>radius**2)continue
 if(shape==="triangle"&&Math.abs(cx-midX)*(bottom-top)>(cy-top)*(right-left)/2)continue
 const start=(y*32+x)*3,rgb=pixels.subarray(start,start+3)
 const [hue,saturation,value]=directionHSV(rgb)
 count++;total+=value
 if(value<.12)continue
 lit++
 if(saturation<.2)continue
 const weight=saturation**2*value*(hue*360>=15&&hue*360<=55&&(value<.65||saturation<.6)?.35:1)
 const family=families[Math.round(hue*12)%12]
 family.count++;family.sum+=weight
 rgb.forEach((value,i)=>{family.rgb[i]+=weight*value})
 }
 }
 const valid=families.map(family=>family.sum&&family.count>=.04*count?family:null)
 const scores=valid.map(family=>family?Math.max(1,Math.round(255*family.sum/count))/255:0)
 return {valid,scores,neutral:Math.max(...valid.map(family=>family?.sum||0))/Math.max(1,lit)<.01,mean:total/Math.max(1,count)}
}

function directionLook(pixels,crop,areas,minimum,shapes){
 if(!pixels)return null
 const [left,top,right,bottom]=crop
 const width=right-left,height=bottom-top
 const whole=directionMeasure(pixels,crop)
 const brightness=Math.round(limitDirection(110*Math.sqrt(Math.round(whole.mean*65535)/65535),minimum,100))
 const colours=[[0,0,1,1],...areas].map(([l,t,r,b],i)=>{
 if(whole.neutral)return null
 const local=i?directionMeasure(pixels,[left+l*width,top+t*height,left+r*width,top+b*height],shapes[i-1]):null
 const scores=whole.scores.map((value,j)=>value+(local?.scores[j]||0))
 const topScore=Math.max(...scores),family=scores.indexOf(topScore)
 if(topScore<.01)return null
 const rgb=(local?.valid[family]||whole.valid[family]).rgb
 return directionColour(rgb.map(value=>Math.round(255*value/Math.max(...rgb))))
 })
 return {brightness,colours}
}

function directionBox([left,top,right,bottom]){
 return {left:directionPercent(left),top:directionPercent(top),width:directionPercent(right-left),height:directionPercent(bottom-top)}
}

function DirectionDiagram({image,crop,areas,shapes,selected,mode,changeCrop,changeArea,disabled,size}){
 const panel=useRef(null),held=useRef(null)
 const [left,top,right,bottom]=crop
 const width=right-left,height=bottom-top
 function handle(label,style,update,axes){
 return h("button",{type:"button",className:"lu-direction-handle","aria-label":label,
 "aria-description":disabled||undefined,disabled:!!disabled,style,
 onPointerDown:pointer=>{
 if(pointer.button!==0)return
 pointer.currentTarget.setPointerCapture(pointer.pointerId)
 const rect=panel.current.getBoundingClientRect()
 held.current={id:pointer.pointerId,x:pointer.clientX,y:pointer.clientY,w:rect.width,h:rect.height,update}
 },
 onPointerMove:pointer=>{
 const start=held.current
 if(start?.id===pointer.pointerId)start.update((pointer.clientX-start.x)/start.w,(pointer.clientY-start.y)/start.h)
 },
 onLostPointerCapture:()=>{held.current=null},
 onKeyDown:keypress=>{
 const vector={ArrowLeft:[-1,0],ArrowUp:[0,-1],ArrowRight:[1,0],ArrowDown:[0,1]}[keypress.key]
 if(!vector)return
 keypress.preventDefault()
 update(vector[0]*axes[0],vector[1]*axes[1])
 }})
 }
 const [l,t,r,b]=areas[selected]
 const move=(dx,dy)=>{
 const x=limitDirection(dx/width,-l,1-r),y=limitDirection(dy/height,-t,1-b)
 changeArea([l+x,t+y,r+x,b+y])
 }
 const grow=(dx,dy)=>changeArea([l,t,limitDirection(r+dx/width,l+.001,1),limitDirection(b+dy/height,t+.001,1)])
 const cropPoints=[[left,(top+bottom)/2],[(left+right)/2,top],[right,(top+bottom)/2],[(left+right)/2,bottom]]
 const at=([x,y])=>({left:directionPercent(x),top:directionPercent(y)})
 return h("div",{ref:panel,className:"lu-direction-frame","aria-label":"Bildrand und Messfelder"},
 h(DirectionCanvas,{pixels:image?.pixels}),
 h("div",{className:"lu-direction-crop",style:directionBox(crop)},...areas.map((area,i)=>h("div",{
 key:i,className:"lu-direction-area","data-selected":mode==="field"&&selected===i,
 style:{...directionBox(area),clipPath:shapes[i]==="circle"?"circle(closest-side)":shapes[i]==="triangle"?"polygon(50% 0, 100% 100%, 0 100%)":undefined}
 },h("span",{"aria-hidden":true},i+1)))),
 ...mode==="crop"?cropPoints.map((point,i)=>handle("Bildrand "+directionEdges[i]+" ziehen",at(point),
 (dx,dy)=>changeCrop(i,(i===0?dx:i===1?dy:i===2?-dx:-dy)),size.map(value=>1/value))):[
 handle("Messfeld "+(selected+1)+" ziehen",at([left+l*width,top+t*height]),move,size.map(value=>1/value)),
 handle("Messfeld "+(selected+1)+" größer oder kleiner ziehen",at([left+r*width,top+b*height]),grow,size.map(value=>1/value))
 ])
}

function LiveDirection({c}){
 const active=c.o.binding?.split(":")[0]
 const [source,chooseSource]=useState(active==="pc"?"pc":"screen"),[scope,chooseScope]=useState("source")
 const [selected,selectField]=useState(0),[mode,chooseMode]=useState("field")
 const title=scope==="title"
 const canTitle=!!(active===source&&c.o.hasTitle&&c.o.canSwitch)
 const draft=c.cfg._title
 const blocked=c.lockHint||c.dirty&&!!draft!==title&&saveHint||title&&(!canTitle||draft&&draft.binding!==c.o.binding)&&"Der Titel läuft nicht mehr. Speichere oder verwirf zuerst deinen Entwurf."
 const base=c.cfg.screens?.[source]||{},size=[base.width_cm??170.5,base.height_cm??95.9]
 const confirmed=c.reasons.findLast(reason=>reason.rule_id==="light_source"&&reason.need?.binding===c.o.binding)?.need
 const saved=canTitle?confirmed||c.o.framing||{}:{}
 const binding=draft?.binding||c.o.binding
 const inheritedCrop=base.cm||defaultCrop,inheritedAreas=base.areas||defaultAreas
 const titleCrop=saved.margins?.map((value,i)=>Math.round(value*size[i%2]))||inheritedCrop
 const cm=title&&draft?.action!=="reset"?draft?.cm||titleCrop:inheritedCrop
 const areas=title&&draft?.action!=="reset"?draft?.areas||saved.areas||inheritedAreas:inheritedAreas
 const inheritedShapes=base.shapes||rectangularFields
 const shapes=title&&draft?.action!=="reset"?draft?.shapes||saved.shapes||(saved.areas?rectangularFields:inheritedShapes):inheritedShapes
 const fractions=title&&draft?.action!=="reset"&&!draft?.cm&&saved.margins?saved.margins:cm.map((value,i)=>value/size[i%2])
 const format=title&&draft?.action!=="reset"?draft?.format||saved.format||base.format:base.format
 const crop=directionCrop(fractions,size,format)
 const inner=[(crop[2]-crop[0])*size[0],(crop[3]-crop[1])*size[1]]
 const image=useDirectionImage(c.p.readLiveColor,source)
 const minimum=c.cfg.light_sources.screen_min_brightness_percent??15
 const look=directionLook(image?.state==="ready"?image.pixels:null,crop,areas,minimum,shapes)
 const restoreTitle={source,action:"reset",binding}
 const describe=change=>change.action==="reset"?"Geräte-Vorgaben":[change.cm?.join(" / ")&&change.cm.join(" / ")+" cm",(change.areas||change.shapes)&&"Messfelder"].filter(Boolean).join(" · ")
 function setTitle(change){
 c.set(["_title"],change,"Laufender Titel",describe)
 }
 function setGeometry(key,value){
 if(blocked)return
 if(title)setTitle({source,action:"save",binding,...draft?.action==="save"&&draft,[key]:value})
 else c.set(["screens",source,key],value,key==="cm"?"Bildrand":"Messfelder",key==="cm"?v=>v.join(" / ")+" cm":key==="shapes"?v=>v.map(shape=>labelOf(directionShapes,shape,"Rechteck")).join(" · "):v=>v.map(field=>field.map(x=>Math.round(x*100)).join("/")).join(" · "))
 }
 const maxCrop=i=>Math.max(0,Math.min(20,Math.ceil(size[i%2]-cm[(i+2)%4])-1))
 const writeCrop=(i,value)=>setGeometry("cm",cm.with(i,limitDirection(Math.round(value),0,maxCrop(i))))
 const writeArea=area=>setGeometry("areas",areas.with(selected,area.map(x=>Number(x.toFixed(6)))))
 const lamps=c.cfg.lamp_colour||{},assignments=source==="pc"&&lamps.pc_fields?.length?lamps.pc_fields:lamps.fields||[]
 const colourLamps=lampIds(c).filter(key=>{
 const colour=c.o.actual?.[key]?.colour
 return !lamps.white_lamps?.includes(key)&&(colour??assignments.some(row=>row.lamp===key))
 })
 const names=index=>colourLamps.filter(key=>(assignments.find(row=>row.lamp===key)?.field||0)===index).map(key=>titleOf(c,key))
 function reset(){
 if(title){
 if(saved.groups!==undefined||draft?.groups!==undefined)setTitle({source,action:"save",binding,cm:inheritedCrop,areas:inheritedAreas,shapes:inheritedShapes,...draft?.groups!==undefined&&{groups:draft.groups}})
 else setTitle(restoreTitle)
 }else{
 setGeometry("cm",defaultCrop)
 setGeometry("areas",defaultAreas)
 setGeometry("shapes",rectangularFields)
 }
 }
 const sizes=mode==="crop"?directionEdges.map((edge,i)=>numberField("Bildrand "+edge,cm[i],v=>{if(v!=="")writeCrop(i,v)},0,maxCrop(i),"cm",1,!!blocked)):
 directionEdges.map((edge,i)=>{
 const area=areas[selected],axis=inner[i%2],value=directionRound(area[i]*axis)
 const min=i<2?0:directionRound(area[i-2]*axis)+.1,max=i<2?directionRound(area[i+2]*axis)-.1:directionRound(axis)
 return numberField("Messfeld "+edge,value,v=>{
 if(v==="")return
 const lower=i<2?0:area[i-2]+.001,upper=i<2?area[i+2]-.001:1
 if(axis>0)writeArea(area.with(i,limitDirection(v/axis,lower,upper)))
 },Math.min(value,min),Math.max(value,max),"cm",.1,!!blocked)
 })
 return box("Bild und Messfelder",
 line(picker("Bildschirm",source,[["screen","Fernseher"],["pc","Monitor"]],v=>{chooseSource(v);chooseScope("source")}),
 picker("Ändern für",scope,[["source","Geräte-Vorgaben"],...canTitle||title?[["title","Laufender Titel"]]:[]],chooseScope)),
 !title&&line(...["width_cm","height_cm"].map((key,i)=>numberField(i?"Bildhöhe":"Bildbreite",size[i],v=>c.set(["screens",source,key],v,i?"Bildhöhe":"Bildbreite"),1,10000,"cm",.1))),
 blocked&&note(blocked),
 note(directionStatus(image,!!c.p.readLiveColor)),
 grid(stack(h(DirectionDiagram,{image,crop,areas,shapes,selected,mode,size,disabled:blocked,changeCrop:(i,delta)=>writeCrop(i,cm[i]+delta*size[i%2]),changeArea:writeArea}),
 note("Zieh die Griffe oder nutze die Pfeiltasten. Die Zahlen darunter zeigen dieselbe Position."),
 line(picker("Bearbeiten",mode,[["field","Messfeld"],["crop","Bildrand"]],chooseMode),
 mode==="field"&&picker("Messfeld",String(selected),fieldNames.slice(1).map((name,i)=>[String(i),(i+1)+" · "+name]),v=>selectField(Number(v)))),
 mode==="field"&&note("Die Zentimeter zählen ab der linken oberen Ecke nach dem Zuschnitt."),
 mode==="field"&&picker("Form des Messfelds",shapes[selected],directionShapes,shape=>setGeometry("shapes",shapes.with(selected,shape)),!!blocked),
 grid(...sizes),
 line(btn("Auf Vorgabe zurücksetzen",reset,blocked),btn("Neue runde Messfelder",()=>{
  if(title)setTitle({source,action:"save",binding,...draft?.action==="save"&&draft,areas:defaultAreas,shapes:Array(5).fill("circle")})
  else{setGeometry("areas",defaultAreas);setGeometry("shapes",Array(5).fill("circle"))}
 },blocked))),
 stack(h("h3",null,"Licht-Vorschau"),note("Die Vorschau zeigt dieses Bild. Beim Schauen gleiten Farben und Helligkeit. Lampen können eigene Korrekturen haben. Änderungen gelten erst nach dem Speichern."),
 h("ul",{className:"lu-direction-swatches"},...fieldNames.map((name,i)=>h("li",{key:i},
 h("span",{className:"lu-direction-colour",style:look?.colours[i]?{backgroundColor:look.colours[i]}:undefined,"aria-hidden":true}),
 h("span",null,bold(i?i+" · "+name:name),note(names(i).join(", ")||"Keine Farblampe")),
 h("span",null,look?look.brightness+" %":"—",look&&!look.colours[i]&&note("Weißton der Tagesphase"))))))))
}
