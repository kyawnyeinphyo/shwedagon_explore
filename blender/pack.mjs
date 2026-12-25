// Makes the built site small enough to open over the internet: every model in dist/ is packed with meshopt and gzip.
// Shapes stay as they are. The ground is hundreds of metres wide, where packing would move points by a centimetre, so it is only gzipped.
import fs from 'fs';import os from 'os';import path from 'path';import {gzipSync} from 'zlib';import {execFile} from 'child_process';
const dir='dist/models',cli='node_modules/gltfpack/cli.js',files=fs.readdirSync(dir).filter(f=>f.endsWith('.glb')),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'pack-'));let a=0,b=0;
const run=f=>new Promise((ok,no)=>{const src=path.join(dir,f),out=path.join(tmp,f);a+=fs.statSync(src).size;const end=p=>{const z=gzipSync(fs.readFileSync(p),{level:9});fs.writeFileSync(src,z);b+=z.length;ok();};
  if(f==='site.glb')return end(src);execFile(process.execPath,[cli,'-i',src,'-o',out,'-cc','-km','-kv','-vpf','-vp','16','-vtf','-vt','16','-vn','8','-vc','8'],e=>e?no(e):end(out));});
await Promise.all(Array.from({length:4},async()=>{for(let f;f=files.pop();)await run(f);}));fs.rmSync(tmp,{recursive:true});console.log(`models: ${(a/1e6).toFixed(0)} MB -> ${(b/1e6).toFixed(1)} MB`);
