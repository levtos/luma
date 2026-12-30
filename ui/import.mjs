// LH §4.3/R34. Offline import only. The caller uploads the complete result.
const supported = /\.(png|jpe?g|webp|bmp)$/i;
const limit = 32 * 1024 * 1024;
function checksum(bytes) {
  let n = -1;
  for (const byte of bytes) {
    n ^= byte;
    for (let i=0; i<8; i++) n = n >>> 1 ^ (n & 1 ? 0xedb88320 : 0);
  }
  return ~n >>> 0;
}
async function archive(file) {
  const view = new DataView(await file.arrayBuffer());
  const u16 = at => view.getUint16(at,true);
  const u32 = at => view.getUint32(at,true);
  let e = view.byteLength - 22;
  while (e>=0 && e>=view.byteLength-65557 && u32(e)!==0x06054b50) e--;
  if (e<0 || u32(e)!==0x06054b50 || u16(e+20)+22+e!==view.byteLength || u32(e+4)) throw Error();
  let dir=u32(e+16);
  const list=[];
  for(let i=0; i<u16(e+10); i++) {
    if (u32(dir)!==0x02014b50 || u16(dir+8)&1) throw Error();
    const length=u16(dir+28), method=u16(dir+10), crc=u32(dir+16);
    const packed=u32(dir+20), size=u32(dir+24), at=u32(dir+42);
    const name=new TextDecoder().decode(new Uint8Array(view.buffer,dir+46,length));
    dir+=46+length+u16(dir+30)+u16(dir+32);
    if (name.endsWith('/') || name.startsWith('__MACOSX/') || name.endsWith('.DS_Store')) continue;
    if (!supported.test(name) || size>limit || u32(at)!==0x04034b50 || ![0,8].includes(method)) throw Error();
    const start=at+30+u16(at+26)+u16(at+28);
    list.push({name,read:async()=>{
      const blob=file.slice(start,start+packed);
      const stream=method===8?blob.stream().pipeThrough(new DecompressionStream('deflate-raw')):blob.stream();
      const reader=stream.getReader(), data=new Uint8Array(size);
      let offset=0;
      try {
        for (;;) {
          const {value,done}=await reader.read();
          if(done)break;
          data.set(value,offset);
          offset+=value.length;
        }
      } finally {await reader.cancel();}
      if(offset!==size || checksum(data)!==crc)throw Error();
      return new Blob([data]);
    }});
  }
  return list;
}
function rgb(ctx) {
  const rgba=ctx.getImageData(0,0,32,18).data;
  const bytes=new Uint8Array(1728);
  for(let i=0,j=0;i<rgba.length;i+=4) {
    bytes[j++]=rgba[i]; bytes[j++]=rgba[i+1]; bytes[j++]=rgba[i+2];
  }
  return bytes;
}
// LH §4.3 / R34. Match image-colors raster.py, including the row boundaries.
const linear=Float32Array.from({length:256},(_,i)=>{
  const c=i/255;
  return c<=0.04045?c/12.92:((c+0.055)/1.055)**2.4;
});
function even(n) {
  return n%1===0.5 ? 2*Math.round((n-1)/2) : Math.round(n);
}
function srgb(v) {
  return even(255*(v<=0.0031308?v*12.92:1.055*v**(1/2.4)-0.055));
}
function raster(ctx,bitmap) {
  const w=Math.min(bitmap.width,Math.max(1,even(bitmap.height*16/9)));
  const h=Math.min(bitmap.height,Math.max(1,even(bitmap.width*9/16)));
  const left=Math.floor((bitmap.width-w)/2), top=Math.floor((bitmap.height-h)/2);
  const bytes=new Uint8Array(1728);
  ctx.canvas.width=w;
  ctx.canvas.height=Math.ceil(h/18);
  for(let row=0;row<18;row++) {
    const y=Math.floor(row*h/18), rows=Math.max(1,Math.floor((row+1)*h/18)-y);
    ctx.fillStyle='black';ctx.fillRect(0,0,w,rows);
    ctx.drawImage(bitmap,left,top+y,w,rows,0,0,w,rows);
    const data=ctx.getImageData(0,0,w,rows).data;
    for(let col=0;col<32;col++) {
      const start=w<32?Math.floor((col+0.5)*w/32):Math.floor(col*w/32+0.5);
      const end=w<32?start+1:Math.floor((col+1)*w/32+0.5);
      for(let channel=0;channel<3;channel++) {
        let sum=0;
        for(let r=0;r<rows;r++) {
          let line=0;
          for(let x=start;x<end;x++)line+=linear[data[4*(r*w+x)+channel]];
          sum+=Math.fround(line/(end-start));
        }
        bytes[3*(row*32+col)+channel]=srgb(Math.fround(sum/rows));
      }
    }
  }
  return bytes;
}
// Keep the cover separate from the measured 32 × 18 light grids.
// Drawing to a new canvas also removes filenames and camera metadata.
async function coverOf(bitmap) {
  const canvas=document.createElement("canvas")
  canvas.width=256;canvas.height=144
  const ctx=canvas.getContext("2d")
  const scale=Math.max(256/bitmap.width,144/bitmap.height)
  const w=bitmap.width*scale,h=bitmap.height*scale
  ctx.drawImage(bitmap,(256-w)/2,(144-h)/2,w,h)
  const image=await new Promise(resolve=>canvas.toBlob(resolve,"image/jpeg",.8))
  if(!image||image.type!=="image/jpeg"||image.size>65536)throw Error()
  return btoa(String.fromCharCode(...new Uint8Array(await image.arrayBuffer())))
}
export async function importFrames(files,cover) {
  const items=[];
  for(const file of files) {
    if(file.size>128*1024*1024)throw Error('Die Datei ist größer als 128 MiB.');
    if(/\.zip$/i.test(file.name)) {
      try {items.push(...await archive(file));}
      catch {throw Error('ZIP unlesbar. Verwende ein unverschlüsseltes ZIP mit PNG, JPEG, BMP oder WebP.');}
    } else if(supported.test(file.name) && file.size<=limit)items.push({name:file.name,read:()=>file});
    else throw Error('Verwende PNG, JPEG, BMP oder WebP bis 32 MiB je Bild.');
  }
  if(!items.length)throw Error('Keine Bilder gefunden.');
  if(items.length*2307+1024+(cover?87000:0)>=16*1024*1024)throw Error('Die Bildfolge überschreitet 16 MiB.');
  const canvas=document.createElement('canvas');
  canvas.width=32;canvas.height=18;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  ctx.fillStyle='rgb(27,65,123)';ctx.fillRect(0,0,32,18);
  if(rgb(ctx).some((n,i)=>n!==[27,65,123][i%3]))throw Error('Der Browser verändert die Bildfarben. Prüfe den Schutz vor Fingerprinting.');
  const frames=[];
  const collator=new Intl.Collator('de',{numeric:true});
  for(const item of items.sort((a,b)=>collator.compare(a.name,b.name))) {
    let bitmap;
    try {
      bitmap=await createImageBitmap(await item.read());
      if(bitmap.width*bitmap.height>40000000)throw Error();
      if(cover&&!frames.length)cover(await coverOf(bitmap));
      frames.push(btoa(String.fromCharCode(...raster(ctx,bitmap))));
    } catch {throw Error('Bild '+(frames.length+1)+' beschädigt oder größer als 40 Megapixel. Der bisherige Ordner bleibt erhalten.');}
    finally {bitmap?.close();}
  }
  return frames;
}
