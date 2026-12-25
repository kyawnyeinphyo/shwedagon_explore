import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {Occlusion,Lens,Meter} from './post.js';
import {makeMaterials,U,personDepth} from './materials.js';
import {Crowd,MONK,gait} from './crowd.js';
import {Sky,yangonNow} from './sky.js';
import {Images} from './images.js';
import {Sound} from './sound.js';
import {AIR,makeSmoke,makeDust,makeGlare} from './air.js';
import {Walk} from './walk.js';
import {Lod} from './lod.js';
import {floorMap} from './floor.js';
import {Rites} from './rites.js';
import {Trees} from './trees.js';
import {Birds} from './birds.js';
import {Plan} from './map.js';
import {Bounce} from './bounce.js';
import {locate} from './places.js';
const $=s=>document.querySelector(s),mobile=matchMedia('(pointer:coarse)').matches,q=new URLSearchParams(location.search);
const R=new THREE.WebGLRenderer({canvas:$('#c'),antialias:false,powerPreference:'high-performance'});let ratio=Math.min(devicePixelRatio,mobile?1.25:1.5);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.CustomToneMapping;
// film-like response: AgX highlight roll-off, then contrast and colour put back
THREE.ShaderChunk.tonemapping_pars_fragment=THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }','vec3 CustomToneMapping( vec3 color ) { vec3 c=max(AgXToneMapping(color),0.);c=.20*pow(c/.20,vec3(1.32));float l=dot(c,vec3(.2126,.7152,.0722));return clamp(l+(c-l)*1.16,0.,1.); }');
// pictures on surfaces are read half a step finer than the default, which keeps them crisp under the multisampling
THREE.ShaderChunk.map_fragment=THREE.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv )','texture2D( map, vMapUv, -.55 )');
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(62,1,.12,1600);cam.rotation.order='YXZ';
const man=new THREE.LoadingManager();man.onProgress=(u,a,b)=>{$('.bar i').style.width=a/b*100+'%';};man.onError=u=>{$('#msg').textContent='ဖွင့်မရပါ: '+u;};
const M=makeMaterials(R,man,mobile),sky=new Sky(scene,R);if(mobile)sky.sun.shadow.mapSize.set(2048,2048);
const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:mobile?2:4,depthTexture:new THREE.DepthTexture(4,4)}));comp.addPass(new RenderPass(scene,cam));const occ=new Occlusion(cam,mobile?8:12,mobile?8:18);comp.addPass(occ);const meter=new Meter();const bloom=new UnrealBloomPass(new THREE.Vector2(256,256),.22,.55,1.0);comp.addPass(bloom);comp.addPass(new OutputPass());const lens=new ShaderPass(Lens);comp.addPass(lens);
function size(){const w=innerWidth,h=innerHeight;R.setPixelRatio(Math.min(devicePixelRatio,mobile?2:2.5));comp.setPixelRatio(ratio);R.setSize(w,h,false);comp.setSize(w,h);cam.aspect=w/h;if(mir)mir.setSize(Math.round(w*ratio*.4),Math.round(h*ratio*.4));cam.fov=w<h?74:62;cam.updateProjectionMatrix();}addEventListener('resize',size);
// ---------- world
const lamps=[],PG={};const lods=[],far=[],bells=[[],[]],FINE={zedi:[24,10],zediw:[24,4],shrine:[20,6],tazS:[20,2],tazM:[22,2],post:[16,2],stall0:[11,4],stall1:[11,4],stall2:[11,4]};let bounce,birds,W,LY,images,crowd,hero,dust,glare,rites,plan,places;const sound=new Sound();
const sectors=(P,M)=>{const G={};P.forEach((p,i)=>{const r=Math.hypot(p[0],p[1]),k=Math.floor((Math.atan2(p[1],p[0])+Math.PI)/6.2832*7.999)+(r>170?8:0);(G[k]??=[]).push(M[i]);});return Object.values(G);};
// the published site carries the models gzipped (blender/pack.mjs); the working copies are plain
async function model(G,n){const u=`./models/${n}.glb`;man.itemStart(u);try{const r=await fetch(u);if(!r.ok)throw r.status;let b=await r.arrayBuffer();const h=new Uint8Array(b,0,2);if(h[0]===0x1f&&h[1]===0x8b)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();return await G.parseAsync(b,'./models/');}catch(e){man.itemError(u);throw e;}finally{man.itemEnd(u);}}
async function load(){
  const L=await(await fetch('./layout.json')).json(),G=new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder);// incense pots stand on the side the altar light hangs, a step further out from the image
  const im=[...L.inst.bimage,...L.inst.bimagem],pots=L.altar.map(p=>{let b=im[0],d=1e9;for(const i of im){const k=(i[0]-p[0])**2+(i[1]-p[1])**2;if(k<d){d=k;b=i;}}d=Math.sqrt(d)||1;return[p[0]+(p[0]-b[0])/d*.25,p[1]+(p[1]-b[1])/d*.25];});for(const p of L.rites.posts)if(p.pot)pots.push(p.pot);for(const p of pots)L.circles.push([p[0],p[1],.26]);LY=L;L.inst.stupa=[[0,0,0,0,1,1,1],[...L.rites.replica,0,0,.052,.052,.052]];W=new Walk(L);furnish(L);
  const TR={treea:[],treeb:[],treec:[],palm:L.inst.palm};for(const p of L.inst.tree){const h=Math.abs(Math.sin(p[0]*12.9898+p[1]*78.233)*43758.5)%1;TR[h<.34?'treea':h<.74?'treeb':'treec'].push(p);}delete L.inst.tree;delete L.inst.palm;
  const people=['mwalk','mwalk2','wwalk','wwalk2','monk','mpray','wpray','msit','wsit'].flatMap(n=>[n,n+'_hi']),BG={},names=[...Object.keys(L.inst).filter(n=>n!=='bimages'),'bimagelo','site',...Object.keys(TR).flatMap(n=>n==='palm'?[n,'palm_hi']:[n,n+'_hi',n+'_far']),...people,...Object.keys(FINE).map(n=>n+'_hi')],glb=await Promise.all(names.map(n=>model(G,n)));
  const all={};names.forEach((n,i)=>{const meshes=all[n]=[];glb[i].scene.updateMatrixWorld(true);glb[i].scene.traverse(o=>{if(o.isMesh)meshes.push(o);});if(/^(tree|palm)/.test(n))return;if(n.startsWith('bimage')){BG[n]=meshes;return;}if(n.endsWith('_hi')&&FINE[n.slice(0,-3)])return;if(people.includes(n)){PG[n]=meshes[0].geometry;return;}const onTop=!/bay|gate|chinthe|spire|tree|palm|site|bimage/.test(n);
    const place=L.inst[n]||[[0,0,0,0,1,1,1]],mats=place.map(p=>new THREE.Matrix4().compose(new THREE.Vector3(p[0],p[2],-p[1]),new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),p[3]),new THREE.Vector3(p[4],p[6],p[5])));
    if(FINE[n]){lods.push([n,place,mats]);return;}
    for(const o of meshes){const m=M[o.material.name];if(!m)console.warn('material?',o.material.name);const g=o.geometry;const cast=!['grass','glow','marble','asphalt','pave'].includes(m.name);
      if(!g.attributes.color)console.warn('no ao',n,m.name);
      if(place.length>8)for(const grp of sectors(place,mats)){const I=new THREE.InstancedMesh(g,m,grp.length);grp.forEach((x,k)=>I.setMatrixAt(k,x.clone().multiply(o.matrixWorld)));I.castShadow=cast;I.receiveShadow=true;I.computeBoundingSphere();if(onTop)I.layers.enable(1);scene.add(I);}
      else mats.forEach((x,k)=>{const I=new THREE.Mesh(g,m);I.matrixAutoUpdate=false;I.matrix.copy(x).multiply(o.matrixWorld);if(n==='bell'){I.userData.m0=I.matrix.clone();bells[k].push(I);}if(/^a_|rack|bell/.test(n)){I.userData.p=place[k];far.push(I);}I.castShadow=cast;I.receiveShadow=true;if(onTop)I.layers.enable(1);scene.add(I);});}});
  lods.forEach(([n,p,m],i)=>{lods[i]=new Lod(scene,M,all[n],all[n+'_hi'],p,m,...FINE[n],k=>!n.startsWith('stall')&&!['glow','marble'].includes(k));});
  for(const n in TR)lods.push(new Trees(scene,M,[all[n+'_hi'],all[n],all[n+'_far']??all[n]],TR[n],mobile?16:30,mobile?2:6,mobile?45:85,mobile?14:34,k=>k!=='glow'));
  images=new Images(scene,BG,M,L.inst);
  W.S.forEach((t,k)=>{for(let i=0;i<t.nb;i++)for(const u of[3.7,11.2,18.6]){const[x,y]=W.P(k,i*t.bay+u,0);lamps.push([x,W.height(x,y)+5.4,-y]);}for(const u of[2.5,10.5,18.5]){const[x,y]=W.P(k,t.tg-u,0);lamps.push([x,t.zl+4.4,-y]);}for(const[u,v]of[[24,-14],[24,14]]){const[x,y]=W.P(k,t.tg+u,v);lamps.push([x,W.height(x,y)+7.5,-y,2]);}});
  for(const l of lods)l.update(new THREE.Vector3(0,900,0));scene.updateMatrixWorld();W.floor=floorMap(R,scene);bounce=new Bounce(W);
  crowd=new Crowd(scene,PG,M.person,W,mobile?.5:1);hero=makeHero();birds=new Birds(scene,W,crowd.ringP,mobile?20:44);
  for(const p of L.inst.lamp)lamps.push([p[0],6.6,-p[1]]);for(const p of L.altar)lamps.push([p[0],p[2],-p[1],1]);
  const smoke=makeSmoke(scene,pots.map(([x,y])=>[x,W.height(x,y),-y]));rites=new Rites({scene,M,L,W,me,sound,lamps,bells,smoke,images,pots:pots.map(([x,y])=>[x,y,W.height(x,y)]),say});places=locate(L);plan=new Plan(L,places,{me,my,visit,walk:walkTo});dust=makeDust(scene,mobile?350:900);glare=makeGlare(scene,L.inst.lamp.flatMap(p=>[-1.15,1.15].map(k=>[p[0]+k*Math.cos(p[3]),6.76,-p[1]-k*Math.sin(p[3])])));
}
// things people have put in front of the pavilions: plants in glazed pots, donation boxes, drinking water
function furnish(L){let s=17;const R=()=>{s=s*16807%2147483647;return s/2147483647;},I=L.inst,P=I.potplant=[],D=I.donate=[],Q=I.waterpots=[],rg=W.ring();W.shut=true;
  const put=(A,p,a,b,r,k,turn=0)=>{const c=Math.cos(p[3]),n=Math.sin(p[3]),x=p[0]+a*c-b*n,y=p[1]+a*n+b*c;if(p[2]>.1||W.which(x,y))return false;for(let i=0;i<8;i++)if(!W.free(x+Math.cos(i*.785)*r,y+Math.sin(i*.785)*r,false))return false;for(const q of rg)if((q[0]-x)**2+(q[1]-y)**2<(1.9+r)**2)return false;A.push([x,y,0,p[3]+turn,k,k,k]);W.add([x,y,r]);return true;};
  for(const[k,a,b]of[['hall',9.5,9.5],['tazM',8.5,8.5],['tazL',12.5,7],['tazS',5,5]])for(const p of I[k]){const X=a*p[4]+.62,Y=-b*p[5]-.76;for(const q of[-1,1])put(P,p,q*(X-.9),Y,.34,.85+R()*.35,R()*6);if(R()<(k==='tazS'?.3:.75))put(D,p,(a*p[4])*(R()<.5?-.42:.42),Y-.12,.46,1);if(R()<.28)put(Q,p,(a*p[4])*.05,Y-.9,1.25,1);}
  W.shut=false;}
const pts=Array.from({length:mobile?2:4},()=>{const l=new THREE.PointLight(0xffc27a,0,24,1.6);scene.add(l);return l;});
function makeHero(){const h={};for(const n of['mwalk','wwalk','msit','wsit']){const g=PG[n+'_hi'].clone(),v=(...a)=>new THREE.InstancedBufferAttribute(new Float32Array(a),a.length);const f=n[0]==='w';g.setAttribute('aTop',v(...(f?[.80,.42,.40]:[.86,.84,.78])));g.setAttribute('aLon',v(...(f?[.30,.05,.12]:[.035,.10,.085])));g.setAttribute('aSkin',v(.55,.30,.165));g.setAttribute('aPh',v(0,0));g.setAttribute('aWm',v(f?1.2:0));const I=new THREE.InstancedMesh(g,M.person,1);I.setMatrixAt(0,new THREE.Matrix4());I.customDepthMaterial=personDepth;I.castShadow=I.receiveShadow=true;I.frustumCulled=false;I.layers.enable(1);I.visible=false;scene.add(I);h[n]=I;}return h;}
// polished marble: the terrace is rendered once more from below at low resolution and blurred by roughness
const mir=mobile?null:new THREE.WebGLRenderTarget(512,320,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter}),mc=new THREE.PerspectiveCamera();mc.layers.set(1);for(const o of[sky.sky,sky.sun,...pts])o.layers.enable(1);
function mirror(){const on=mir&&cam.position.y>.2&&Math.hypot(cam.position.x,cam.position.z)<190;U.uRO.value=on?1:0;if(!on)return;
  mc.fov=cam.fov;mc.aspect=cam.aspect;mc.near=cam.near;mc.far=700;const d=new THREE.Vector3();cam.getWorldDirection(d);const u=new THREE.Vector3(0,1,0).applyQuaternion(cam.quaternion);mc.position.set(cam.position.x,-cam.position.y,cam.position.z);mc.up.set(u.x,-u.y,u.z);mc.lookAt(cam.position.x+d.x,-(cam.position.y+d.y),cam.position.z+d.z);mc.updateMatrixWorld();mc.updateProjectionMatrix();
  U.uRM.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);
  const p=new THREE.Plane(new THREE.Vector3(0,1,0),-.01).applyMatrix4(mc.matrixWorldInverse),c=new THREE.Vector4(p.normal.x,p.normal.y,p.normal.z,p.constant),P=mc.projectionMatrix.elements,q=new THREE.Vector4((Math.sign(c.x)+P[8])/P[0],(Math.sign(c.y)+P[9])/P[5],-1,(1+P[10])/P[14]);c.multiplyScalar(2/c.dot(q));P[2]=c.x;P[6]=c.y;P[10]=c.z+1;P[14]=c.w;
  mc.projectionMatrixInverse.copy(mc.projectionMatrix).invert();U.uRefl.value=null;M.marble.visible=false;R.setRenderTarget(mir);R.clear();R.render(scene,mc);R.setRenderTarget(null);M.marble.visible=true;U.uRefl.value=mir.texture;}
// ---------- player
const me={x:0,y:0,h:0,yaw:0,pitch:0,vx:0,vy:0,bob:0,face:0,third:true,who:'mwalk',D:3.4},keys={},stick={id:null,x:0,y:0};let auto=null,playing=false;
const DEG=Math.PI/180,EYE=new THREE.PerspectiveCamera();
const top=(p,yaw='c',pitch=22)=>()=>[p,yaw,pitch];
const PLACES=[['တောင်ဘက်မုခ်ဦး',()=>[W.P(0,W.S[0].tg+31,-22),'s0-24',12]],['တောင်စောင်းတန်း',()=>[W.P(0,W.S[0].tg-9,0),'s0',5]],['ရင်ပြင်တော်တောင်',()=>[W.P(0,-20,-17),'c',22]],['အရှေ့မုခ်',()=>[W.P(1,W.S[1].tg+17,0),'s1',12]],['မြောက်မုခ်',()=>[W.P(2,W.S[2].tg+17,0),'s2',12]],['အနောက်မုခ်',()=>[W.P(3,W.S[3].tg+17,0),'s3',12]],['အရှေ့မြောက်ထောင့်',top([62,62])],['အနောက်ဘက်ရင်ပြင်',top([-82,16])]];
let fresh=true;function go([p,yaw,pitch]){rites?.reset();$('#say').classList.remove('on');fresh=true;me.D=3.4;[me.x,me.y]=p;me.vx=me.vy=0;if(!W.free(me.x,me.y))W.step(me,0,0);
  if(typeof yaw==='number')me.yaw=yaw;else if(yaw==='c')me.yaw=Math.atan2(me.x,-me.y);else{const m=yaw.match(/s(\d)(.*)/);me.yaw=W.S[m[1]].a+(+m[2]||0)*DEG;}
  me.pitch=pitch*DEG;me.face=me.yaw;me.h=W.height(me.x,me.y);auto=null;sync();}
addEventListener('keydown',e=>{keys[e.code]=1;if(/Arrow|Key[WASD]/.test(e.code))auto=null,sync();});addEventListener('keydown',e=>{if(e.code==='KeyV')$('#view')?.click();});addEventListener('keyup',e=>{keys[e.code]=0;});addEventListener('blur',()=>{for(const k in keys)keys[k]=0;});
const cv=$('#c'),st=$('#stick'),ptr=new Map();
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);if(e.pointerType!=='mouse'&&stick.id===null&&e.clientX<innerWidth*.45){stick.id=e.pointerId;stick.ox=e.clientX;stick.oy=e.clientY;st.style.cssText=`display:block;left:${e.clientX}px;top:${e.clientY}px`;auto=null;sync();}else ptr.set(e.pointerId,[e.clientX,e.clientY]);});
cv.addEventListener('pointermove',e=>{if(e.pointerId===stick.id){let x=(e.clientX-stick.ox)/45,y=(e.clientY-stick.oy)/45,l=Math.hypot(x,y);if(l>1){x/=l;y/=l;}stick.x=x;stick.y=y;st.firstChild.style.transform=`translate(${x*35}px,${y*35}px)`;return;}const p=ptr.get(e.pointerId);if(!p)return;const k=(e.pointerType==='mouse'?-1:1)*.0042*(cam.fov/62);   // mouse: look where it moves; touch: drag the scene
  me.yaw+=(e.clientX-p[0])*k;me.pitch=Math.max(-1.35,Math.min(1.45,me.pitch+(e.clientY-p[1])*k));p[0]=e.clientX;p[1]=e.clientY;});
const up=e=>{if(e.pointerId===stick.id){stick.id=null;stick.x=stick.y=0;st.style.display='none';st.firstChild.style.transform='';}ptr.delete(e.pointerId);};cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
const TXT={lamp:n=>`ဆီမီး ${my(n)} ခွက် ကပ်လှူပြီးပါပြီ`,incense:n=>`အမွှေးတိုင် ${my(n*3)} တိုင် ပူဇော်ပြီးပါပြီ`,water:(n,d)=>`${d}ထောင့် ရေသပ္ပါယ်ခြင်း ${my(n)} ကြိမ်`,bell:n=>n%3?`ခေါင်းလောင်း ${my(n%3)} ချက်`:'ခေါင်းလောင်း ၃ ချက် ပြည့်ပါပြီ၊ အမျှ အမျှ အမျှ ယူတော်မူကြပါကုန်လော့',prayer:t=>t,pray:()=>'သာဓု သာဓု သာဓု'};let sayT;
function say(k,...a){const e=$('#say');e.textContent=TXT[k](...a);e.classList.add('on');clearTimeout(sayT);sayT=setTimeout(()=>e.classList.remove('on'),k==='prayer'?4300:3200);}
// a good place to stand for looking at something: free ground near it, on the side of the open walkway
function stand(p){if(p.stair!==undefined)return W.P(p.stair,-15,0);W.shut=true;try{return stand_(p);}finally{W.shut=false;}}
function stand_(p){const d=p.far??Math.min(8,Math.max(4,p.r-1.5));let b=null,c=1e9;for(let k=0;k<45&&(k<6||!b);k++)for(let i=0;i<40;i++){const a=i*Math.PI/20,r=d+k*.8,x=p.x+r*Math.cos(a),y=p.y+r*Math.sin(a);if(!W.free(x,y,false)||W.which(x,y)?.[1]>0||Math.hypot(x,y)<50)continue;let q=1e9;for(const u of crowd.ringP)q=Math.min(q,(u[0]-x)**2+(u[1]-y)**2);q=Math.sqrt(q)+k*2;if(p.post){const e=Math.atan2(y-p.y,x-p.x)-(p.post.r-Math.PI/2);q=Math.abs(Math.atan2(Math.sin(e),Math.cos(e)))*9+k*2;}if([.8,1.5,2.2,2.9,3.6].some(e=>!W.free(x+Math.cos(a)*e,y+Math.sin(a)*e,false)))q+=7;if(q<c){c=q;b=[x,y];}}return b??[p.x,p.y];}
const aim=(a,p)=>p.stair!==undefined?W.S[p.stair].a+Math.PI:Math.atan2(-(p.x-a[0]),p.y-a[1]);
function visit(p){const a=p.id==='naung'?W.courtP(16,-14.5):stand(p);go([a,aim(a,p)+(p.post?.32:0),p.id==='stupa'||p.id==='naung'?24:p.post?-4:4]);me.face=aim(a,p);}
function walkTo(p){const a=p.id==='naung'?W.courtP(16,-14.5):stand(p);auto=W.route([me.x,me.y],a);auto.look=p;sync();}
let doing='';function prompts(){const e=$('#do'),A=rites.now?[]:rites.near(),k=A.map(a=>a[0]).join()+(mobile?'m':'');prompts.a=A;if(k!==doing){doing=k;e.innerHTML='';A.forEach((a,i)=>{const b=document.createElement('button');b.innerHTML=`<kbd>${i+1}</kbd>${a[1]}`;b.onclick=()=>{prompts.a[i]?.[2]();b.blur();};e.append(b);});}
  let h=null,d=1e9;if(me.h>-.5)for(const p of places){const q=Math.hypot(p.x-me.x,p.y-me.y);if(p.id!=='stupa'&&q<p.r&&q/p.r<d){d=q/p.r;h=p;}}if(h!==prompts.h){prompts.h=h;const e=$('#here');e.hidden=!h;e.innerHTML='';if(h){const b=document.createElement('button');b.textContent='ⓘ '+h.n;b.onclick=()=>{const c=e.querySelector('.card');if(c)c.remove();else e.prepend(plan.card(h));};e.append(b);}}}
addEventListener('keydown',e=>{if(!playing||e.repeat)return;if(e.code==='KeyH')hideUI(!$('#ui').classList.contains('bare'));else if(e.code==='KeyM')plan.shown?plan.close():plan.open();else if(e.code==='Escape')plan.close();else if(!plan.shown&&/^Digit[1-9]$/.test(e.code))prompts.a?.[+e.code[5]-1]?.[2]();else if(!plan.shown&&e.code==='KeyI')$('#here button')?.click();else if(/Arrow|Key[WASD]/.test(e.code))rites.cancel();});
function move(dt){
  const held=rites.step(dt);if(held)auto=null;
  let f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-stick.y,s=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+stick.x;if(held||plan.shown)f=s=0;const l=Math.hypot(f,s);if(l>1){f/=l;s/=l;}
  let v=keys.ShiftLeft||keys.ShiftRight?4.5:1.4;const fast=stick.id!==null?1.9:1;v*=fast;
  let wx=(-Math.sin(me.yaw)*f+Math.cos(me.yaw)*s)*v,wy=(Math.cos(me.yaw)*f+Math.sin(me.yaw)*s)*v;
  if(auto&&!auto.length){auto=null;sync();}
  if(auto){const g=auto[0],dx=g[0]-me.x,dy=g[1]-me.y,D=Math.hypot(dx,dy);if(D<.6){auto.shift();if(!auto.length){const p=auto.look;auto=null;if(p){me.yaw=aim([me.x,me.y],p);me.pitch=.06;}sync();}}else{wx=dx/D*1.6;wy=dy/D*1.6;auto.t=(auto.t??0)+dt;if(auto.t>2){if(auto.p&&Math.hypot(auto.p[0]-me.x,auto.p[1]-me.y)<.4){const r=W.route([me.x,me.y],g);auto.splice(0,1,...r);if(auto.n===g)auto.shift();auto.n=g;}auto.p=[me.x,me.y];auto.t=0;}const ty=Math.atan2(-dx,dy);let e=ty-me.yaw;e=Math.atan2(Math.sin(e),Math.cos(e));if(!ptr.size)me.yaw+=e*Math.min(1,dt*1.1);}}
  if(!held){const k=1-Math.exp(-dt*9);me.vx+=(wx-me.vx)*k;me.vy+=(wy-me.vy)*k;const sp=Math.hypot(me.vx,me.vy);if(sp>.02&&!W.step(me,me.vx*dt,me.vy*dt)){me.vx=me.vy=0;}
  me.h+=(W.height(me.x,me.y)-me.h)*(1-Math.exp(-dt*14));me.bob+=sp*dt;{const g=gait(sp);me.ph=((me.ph??0)+sp*g[0]*dt)%(Math.PI*2);me.amp=(me.amp??0)+((sp>.08?g[1]*Math.min(1,sp/.5):0)-(me.amp??0))*(1-Math.exp(-dt*7));}
  if(sp>.15){let e=Math.atan2(-me.vx,me.vy)-me.face;e=Math.atan2(Math.sin(e),Math.cos(e));me.face+=e*(1-Math.exp(-dt*7));}}
  me.low=(me.low??0)+((me.sit??0)-(me.low??0))*(1-Math.exp(-dt*3));
  // chase camera: straight behind, orbiting a point just above the head, so the view centre stays clear and the figure stays on the middle line
  if(me.third){const PV=1.92-.55*me.low,sy=Math.sin(me.yaw),cy=Math.cos(me.yaw),sp_=Math.sin(me.pitch),cp=Math.cos(me.pitch),B=3.6;let D=.6;
    for(let r=.6;r<=B;r+=.15){const x=me.x+sy*cp*r,y=me.y-cy*cp*r;if(!W.free(x,y,false)&&r*cp>.7&&(W.which(x,y)||W.inRect(x,y,.9)))break;if(me.h+PV-sp_*r<W.height(x,y)+.35)break;D=r;}
    me.D+=(D-me.D)*(1-Math.exp(-dt*(D<me.D?16:3.5)));D=me.D;cam.position.set(me.x+sy*cp*D,me.h+PV-sp_*D,-(me.y-cy*cp*D));}
  else cam.position.set(me.x,me.h+1.6-.72*me.low-.35*(me.bow??0)+Math.cos(me.ph*2)*.012*me.amp,-me.y);
  cam.rotation.set(me.pitch,me.yaw,0);
  const cine=me.third?rites.view:0;cam.userData.cine=cine>.05;if(cine>0){const{eye:e,look:l}=rites.now;EYE.position.set(e[0],e[2],-e[1]);EYE.lookAt(l[0],l[2],-l[1]);cam.position.lerp(EYE.position,cine);cam.quaternion.slerp(EYE.quaternion,cine);}
  for(const n in hero){const I=hero[n];I.visible=me.third&&n===(me.sit?me.who[0]+'sit':me.who)&&(me.D>.95||cine>.4);if(I.visible){crowd.mat(I,0,me.x,me.y,me.h,me.face+Math.PI,1);I.instanceMatrix.needsUpdate=true;const a=I.geometry.attributes.aPh;a.array[0]=me.ph;a.array[1]=me.sit?-2-(me.bow??0):Math.abs(me.raise??0)>.01?3+me.raise:me.amp;a.needsUpdate=true;}}
}
// ---------- time and interface
let clock=null,shown=-1;const TIMES=[['ယခုအချိန်',null],['အရုဏ်',6.75],['နေ့လယ်',10.5],['ဆည်းဆာ',17.35],['ည',19.6]],my=n=>String(n).replace(/\d/g,d=>'၀၁၂၃၄၅၆၇၈၉'[d]);
let base=.8,eye=1;
// how far the eye opens: nothing changes on the open terrace, where the reference levels were measured
function adjust(dt){if(meter.v===null)return;const n=sky.night,ref=THREE.MathUtils.lerp(-2.1-1.2*sky.low,-5.1,n),k=Math.min(THREE.MathUtils.lerp(2.3,1.5,n),Math.max(.92,2**((ref-meter.v)*.5)));eye+=(k-eye)*(1-Math.exp(-dt*(k<eye?2.6:1.3)));R.toneMappingExposure=base*eye;}
function setTime(h){sky.set(h);const n=sky.night;base=THREE.MathUtils.lerp(.80,1.1,n);R.toneMappingExposure=base*eye;bloom.strength=.04+.10*n;M.glow.emissiveIntensity=1.2+1.6*n;M.glowg.emissiveIntensity=.17*n;U.uFlood.value=1.9*n;shown=h;}
function tick(){const h=clock??yangonNow();if(Math.abs(h-shown)>.05)setTime(h);const m=Math.floor(h*60);$('#clock').textContent=`ရန်ကုန်စံတော်ချိန် ${my(String(m/60|0).padStart(2,0))}:${my(String(m%60).padStart(2,0))}`;}
function sync(){document.querySelectorAll('#time button').forEach((b,i)=>b.classList.toggle('on',TIMES[i][1]===clock));$('#walk')?.classList.toggle('on',!!auto);$('#trav')?.classList.toggle('on',$('#places').classList.contains('open'));}
function hideUI(v){$('#ui').classList.toggle('bare',v);if(v){$('#places').classList.remove('open');sync();}}
cv.addEventListener('dblclick',()=>hideUI(false));let tapT=0;cv.addEventListener('pointerup',e=>{if(e.pointerType==='mouse')return;if(e.timeStamp-tapT<300)hideUI(false);tapT=e.timeStamp;});
function ui(){for(const[t,h]of TIMES){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{clock=h;tick();sync();};$('#time').append(b);}
  for(const[t,f]of PLACES){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{go(f());$('#places').classList.remove('open');sync();};$('#places').append(b);}
  const add=(id,t,f)=>{const b=document.createElement('button');b.id=id;b.textContent=t;b.onclick=()=>{f(b);sync();};$('#act').append(b);};
  add('view','ကိုယ်တိုင်မြင်ကွင်း',b=>{me.third=!me.third;b.textContent=me.third?'ကိုယ်တိုင်မြင်ကွင်း':'နောက်မှမြင်ကွင်း';});
  add('who','အမျိုးသမီး',b=>{me.who=me.who==='mwalk'?'wwalk':'mwalk';b.textContent=me.who==='mwalk'?'အမျိုးသမီး':'အမျိုးသား';});
  add('snd','အသံပိတ်ရန်',b=>{sound.toggle();b.textContent=sound.on?'အသံပိတ်ရန်':'အသံဖွင့်ရန်';});
  add('mapb','မြေပုံ',()=>plan.open());
  add('trav','နေရာကူးရန်',()=>$('#places').classList.toggle('open'));
  add('hide','ခလုတ်များဖျောက်ရန် (H)',()=>hideUI(true));
  add('walk','အလိုအလျောက် လျှောက်ရန်',()=>{if(auto){auto=null;return;}const w=W.which(me.x,me.y);auto=[];let from=[me.x,me.y];if(w&&w[1]>0){const[i,t]=w,s=W.S[i];for(const k of[s.tg+12,s.tg+4,s.tg-10,s.t1-2,4,-15])if(k<t-1)auto.push(W.P(i,k,k<-10?0:.0));from=auto.at(-1)??from;}
    const R=crowd.ringP;let b=0,d=1e9;R.forEach((p,i)=>{const q=(p[0]-from[0])**2+(p[1]-from[1])**2;if(q<d){d=q;b=i;}});for(let i=0;i<=R.length;i+=3)auto.push(R[(b+i)%R.length]);let c=[me.x,me.y];auto=auto.flatMap(p=>{const r=W.route(c,p);c=p;return r;});me.pitch=.1;});sync();}
function air(t){const s=sky.sun,l=THREE.MathUtils.smoothstep(sky.d.y,-.06,.06);AIR.uT.value=t;AIR.uSun.value.copy(sky.d);AIR.uLd.value.copy(sky.ld);AIR.uNight.value=sky.night;AIR.uSunC.value.set(s.color.r,s.color.g,s.color.b).multiplyScalar(s.intensity*l);AIR.uBeam.value=.08+.35*sky.low;
  AIR.tS.value=s.shadow.map?.depthTexture??null;AIR.uSM.value.copy(s.shadow.matrix);pts.forEach((p,i)=>AIR.uLamp.value[i]?.set(p.position.x,p.position.y,p.position.z,p.userData.k===2?0:p.intensity*(p.userData.k?.5:1)));if(dust)dust.material.uniforms.uPx.value=glare.material.uniforms.uPx.value=innerHeight*ratio;}
function lights(){const n=sky.night,ws=W.which(cam.position.x,-cam.position.z),inside=!!ws&&ws[1]>-10;const s=lamps.map(l=>[(l[0]-cam.position.x)**2+(l[1]-cam.position.y)**2+(l[2]-cam.position.z)**2,l]).sort((a,b)=>a[0]-b[0]);pts.forEach((p,i)=>{p.userData.k=s[i][1][3];p.position.set(s[i][1][0],s[i][1][1],s[i][1][2]);p.intensity=(s[i][1][3]===2?70*n:s[i][1][3]===3?s[i][1][4]*(5+8*n)*(.92+.05*Math.sin(cnt*.19+i)+.03*Math.sin(cnt*.43)):s[i][1][3]?9+5*n:inside?16+16*n:11*n)*Math.max(0,1-Math.sqrt(s[i][0])/46);});}
// graphics time of whole frames, read back a little later; undefined where the browser does not allow it
const gl=R.getContext(),tq=gl.getExtension('EXT_disjoint_timer_query_webgl2');let gq=null,gwait=0,gms=0,gn=0,roof=9;const rmax=mobile?ratio:Math.max(ratio,Math.min(1.25,ratio*1.25));
function clockStart(){if(!tq||gq||cnt%6)return false;gq=gl.createQuery();gl.beginQuery(tq.TIME_ELAPSED_EXT,gq);return true;}
function clockRead(){if(!gq||gwait++<2)return;if(!gl.getQueryParameter(gq,gl.QUERY_RESULT_AVAILABLE)){if(gwait>90){gl.deleteQuery(gq);gq=null;gwait=0;}return;}const v=gl.getQueryParameter(gq,gl.QUERY_RESULT)/1e6;if(!gl.getParameter(tq.GPU_DISJOINT_EXT)&&v>0&&v<120&&ft<60){gms=gn?gms+(v-gms)*.2:v;gn++;}gl.deleteQuery(gq);gq=null;gwait=0;}
function adapt(){const old=ratio;roof=Math.min(9,roof*1.012);if(tq&&gn>12){if(gms>14.5||ft>24&&gms>12){roof=Math.min(roof,ratio*.99);ratio=Math.max(.75,ratio*Math.max(.8,Math.sqrt(12.5/gms)));}else if(gms<10&&ft<19&&ratio<Math.min(rmax,roof)-.02)ratio=Math.min(rmax,roof,ratio*Math.min(1.12,Math.sqrt(12/gms)));}else if(!tq&&ft>21&&ft<150)ratio=Math.max(.8,ratio*.85);
  if(ratio!==old){size();gn=0;}}
let prev=0,ft=16,cnt=0;function frame(t){requestAnimationFrame(frame);const dt=Math.min(.05,(t-prev)/1000);ft+=((t-prev)-ft)*.05;prev=t;if(!W)return;clockRead();if(playing){move(dt);sound.update(dt,me);if(cnt%12===0||fresh)prompts();if(cnt%10===0)plan.tick();}sky.sky.material.uniforms.uT.value=t/1000;U.uTime.value=t/1000%3600;lens.uniforms.uS.value=t%977;crowd.update(dt,cam,me);birds.update(dt,me,sky.night,crowd.walkers);if(cnt%8===0||fresh){fresh=false;images.update(cam.position);for(const l of lods)l.update(cam.position);for(const I of far)I.visible=(I.userData.p[0]-cam.position.x)**2+(I.userData.p[1]+cam.position.z)**2<4900;}rites.fm.uniforms.uN.value=sky.night;sky.follow(cam.position);if(cnt%3===0)sky.sun.shadow.needsUpdate=true;lights();air(t/1000%3600);if(cnt%12===1)bounce.update(R,sky);const tm=clockStart();mirror();if(cnt++%60===0)tick();
  if(playing&&cnt%150===0&&!q.has('fix'))adapt();occ.metering=cnt%15===0?meter:null;comp.render();if(occ.metering)meter.read(R);adjust(dt);if(tm)gl.endQuery(tq.TIME_ELAPSED_EXT);}
size();await load();ui();setTime(yangonNow());go(PLACES[0][1]());move(.016);await R.compileAsync(scene,cam);requestAnimationFrame(frame);$('#msg').hidden=true;$('.bar').hidden=true;$('#go').hidden=false;
$('#go').onclick=()=>{playing=true;sound.start();$('#load').classList.add('off');$('#ui').hidden=false;};
window.__S={meter,occ,adjust,eye:v=>{if(v)eye=v;return eye;},bounce,air,lights,far,birds,rites,plan,places,visit,walkTo,lods,prompts,sound,images,THREE,lamps,AIR,comp,mirror,crowd,hero,U,M,me,go,W,R,scene,cam,sky,PLACES,move,setClock:h=>{clock=h;tick();},view(x,y,z,yaw,pitch){playing=false;cam.position.set(x,z,-y);cam.rotation.set(pitch*DEG,yaw*DEG,0);},ft:()=>ft,perf:()=>({ft,gms,gn,ratio,tq:!!tq})};
