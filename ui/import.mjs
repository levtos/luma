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
export async function importFrames(files) {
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
  if(items.length*2307+1024>=16*1024*1024)throw Error('Die Bildfolge überschreitet 16 MiB.');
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
      ctx.fillStyle='black';ctx.fillRect(0,0,32,18);
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(bitmap,0,0,32,18);
      frames.push(btoa(String.fromCharCode(...rgb(ctx))));
    } catch {throw Error('Bild '+(frames.length+1)+' beschädigt oder größer als 40 Megapixel. Der bisherige Ordner bleibt erhalten.');}
    finally {bitmap?.close();}
  }
  return frames;
}
