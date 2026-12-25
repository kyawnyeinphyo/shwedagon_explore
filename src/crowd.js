import * as THREE from 'three';
import {personDepth} from './materials.js';
// phase per metre and stride amount for a walking speed: slow walkers take shorter steps, runners longer ones
export const gait=v=>v<1.6?[5.3/(.50+.36*v),Math.min(1,.50+.36*v)]:[5.3/(1.08+.45*(v-1.6)),Math.min(1.28,1+.1*(v-1.6))];
const C=h=>new THREE.Color(h),TOPS=['#f3efe6','#efe6d2','#e9c9c4','#c7d8d4','#f2d9a0','#b9c7dd','#d99a8e','#f4f1ea','#e4e0d4','#9fb79a','#c9b0cf','#f4f1ea'].map(C),LON=['#5a1f28','#1f3a34','#2c2f55','#6b3a1e','#3a2338','#7a2f3a','#23424f','#4a3a22','#7b4a1c','#2f2b28'].map(C),SKIN=['#c08a64','#cf9d77','#ad7850','#d8ab86','#b8845c'].map(C);
// which photographed skins each figure may wear: 0 young man, 1 middle-aged man, 2 young woman, 3 old woman, 4 old man
const LAYER={mwalk:[0,0,1],mwalk2:[1,1,4],wwalk:[2],wwalk2:[3,3,2],mpray:[0,1,4],wpray:[2,2,3],msit:[1,0,4],wsit:[2,3],monk:[0,1,1]};
export const MONK=[C('#7a1f16'),C('#7a1f16')];
const blobTex=()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,2,32,32,32);q.addColorStop(0,'rgba(0,0,0,.62)');q.addColorStop(.45,'rgba(0,0,0,.30)');q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);};
export class Crowd{
  constructor(scene,geos,mat,W,k=1){W.shut=true;this.near=k<1?5:16;this.W=W;this.set={};this.t=0;const R=this.rng(7),ring=this.ringP=W.ring();this.len=[0];for(let i=0;i<ring.length;i++){const a=ring[i],b=ring[(i+1)%ring.length];this.len.push(this.len[i]+Math.hypot(b[0]-a[0],b[1]-a[1]));}
    this.lim=ring.map((a,i)=>{const b=ring[(i+1)%ring.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]),e=s=>{let d=0;while(d<2.6&&W.free(a[0]-(b[1]-a[1])/l*s*(d+.2),a[1]+(b[0]-a[0])/l*s*(d+.2),false))d+=.2;return Math.max(0,d-.1);};return[-e(-1),e(1)];});{const l=this.lim,n=l.length;this.lim=l.map((_,i)=>{let a=-9,b=9;for(let k=-3;k<4;k++){const q=l[(i+k+n)%n];a=Math.max(a,q[0]);b=Math.min(b,q[1]);}return[a,b];});}
    const L={mwalk:[],mwalk2:[],wwalk:[],wwalk2:[],monk:[],mpray:[],wpray:[],msit:[],wsit:[]},T=this.len.at(-1);
    const kind=()=>{const r=R();return r<.08?'monk':r<.30?'mwalk':r<.52?'mwalk2':r<.76?'wwalk':'wwalk2';};
    for(let i=0;i<130*k;i++){let s=R()*T;const g=R()<.45?1:0;for(let j=0;j<=g;j++)L[kind()].push({m:0,s:s-j*.35,o:(R()-.5)*3.6+j*.7,v:.62+R()*.4});}
    W.S.forEach((s,i)=>{const n=(i?14:40)*k;for(let j=0;j<n;j++){const up=R()<.6;L[kind()].push({m:1,i,t:R()*(s.tg+4),q:(up?1:-1)*(.6+R()*3.5),v:(up?-1:1)*(.55+R()*.35)});}});
    // devotees on the marble, facing the stupa, clear of the walking line
    const near=(x,y)=>{let d=1e9;for(const p of ring)d=Math.min(d,(p[0]-x)**2+(p[1]-y)**2);return Math.sqrt(d);},put=[];
    const ok=(x,y,g=.95)=>W.free(x,y,false)&&!W.which(x,y)&&near(x,y)>3.1&&put.every(p=>(p[0]-x)**2+(p[1]-y)**2>g*g);
    for(let g=0,tr=0;g<34*k&&tr<900;tr++){const a=R()*6.283,r=64+R()*38,x=r*Math.cos(a),y=r*Math.sin(a);if(!ok(x,y,3))continue;g++;const f=Math.atan2(-x,y),n=1+Math.floor(R()*6);
      for(let j=0;j<n;j++){const lx=(j%3-1)*1.05+(R()-.5)*.3,ly=Math.floor(j/3)*1.15+(R()-.5)*.25,X=x+Math.cos(f)*lx-Math.sin(f)*-ly*-1,Y=y+Math.sin(f)*lx+Math.cos(f)*-ly;if(!ok(X,Y))continue;put.push([X,Y]);const w=R()<.55;L[R()<.82?(w?'wsit':'msit'):(w?'wpray':'mpray')].push({m:2,x:X,y:Y,r:f+(R()-.5)*.25});}}
    W.shut=false;
    // and on the raised court of the elder pagoda and before the altars of the open pavilions
    const sit=(X,Y,f)=>{if(!W.free(X,Y,false)||W.which(X,Y)||near(X,Y)<2.6||put.some(p=>(p[0]-X)**2+(p[1]-Y)**2<.9))return;put.push([X,Y]);const w=R()<.55;L[R()<.86?(w?'wsit':'msit'):(w?'wpray':'mpray')].push({m:2,x:X,y:Y,r:f+(R()-.5)*.25});};
    for(const[u,v]of[[0,-13],[1.3,-13.3],[-1.2,-13.1],[8.4,-11.6],[9.7,-11.1],[-12.6,1],[-12.9,2.4]]){const[X,Y]=W.courtP(u,v),[c,d]=W.ct;sit(X,Y,Math.atan2(c-X,Y-d));}
    for(const n of['tazM','tazL','hall'])for(const p of W.L.inst[n])for(let j=0;j<4*k;j++){if(R()<.42)continue;const u=(j-1.5)*1.25+(R()-.5)*.3,v=(n==='tazM'?1.4:n==='tazL'?.575:2.58)*p[5]-1.5-R()*1.1,c=Math.cos(p[3]),s=Math.sin(p[3]);sit(p[0]+u*c-v*s,p[1]+u*s+v*c,p[3]+Math.PI);}
    W.people=put;this.total=0;
    for(const n in L){const A=L[n];if(!A.length)continue;this.total+=A.length;const g=geos[n].clone(),c=A.length,a=(d,f)=>{const v=new Float32Array(c*d);A.forEach((p,i)=>f(p,v,i*d));return new THREE.InstancedBufferAttribute(v,d);},rgb=P=>(p,v,o)=>{const q=P[Math.floor(R()*P.length)],m=.88+R()*.2;v[o]=q.r*m;v[o+1]=q.g*m;v[o+2]=q.b*m;};
      g.setAttribute('aTop',a(3,rgb(TOPS)));g.setAttribute('aLon',a(3,rgb(LON)));g.setAttribute('aSkin',a(3,rgb(SKIN)));const ph=a(2,(p,v,o)=>{p.ph=R()*6.28;p.k=p.m<2&&R()<.05?.66+R()*.1:.95+R()*.09;p.w=p.k*(.93+R()*.17);v[o]=p.ph;v[o+1]=p.m<2?gait(Math.abs(p.v))[1]:n.endsWith('sit')?-1:-.8;});ph.setUsage(THREE.DynamicDrawUsage);g.setAttribute('aPh',ph);const wm=n==='monk'?-1:n[0]==='w'?1:0;g.setAttribute('aWm',new THREE.InstancedBufferAttribute(new Float32Array(c).map(()=>wm+LAYER[n][Math.floor(R()*LAYER[n].length)]*.1),1));
      const I=new THREE.InstancedMesh(g,mat,c);I.customDepthMaterial=personDepth;I.frustumCulled=false;I.castShadow=true;I.receiveShadow=true;I.layers.enable(1);I.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(I);
      const hg=geos[n+'_hi'].clone(),hc=8,ha={};for(const k of['aTop','aLon','aSkin','aPh','aWm']){const z=g.attributes[k].itemSize;ha[k]=new THREE.InstancedBufferAttribute(new Float32Array(hc*z),z);ha[k].setUsage(THREE.DynamicDrawUsage);hg.setAttribute(k,ha[k]);}
      const J=new THREE.InstancedMesh(hg,mat,hc);J.count=0;J.customDepthMaterial=personDepth;J.frustumCulled=false;J.castShadow=J.receiveShadow=true;J.layers.enable(1);scene.add(J);this.set[n]={A,I,ph,J,ha,g};
      A.forEach((p,i)=>{p.h=p.m===2?W.height(p.x,p.y):0;});}
    const bg=new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2);this.blob=new THREE.InstancedMesh(bg,new THREE.MeshBasicMaterial({map:blobTex(),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),this.total+1);this.blob.frustumCulled=false;this.blob.renderOrder=2;scene.add(this.blob);
  }
  rng(s){return()=>{s=s*16807%2147483647;return s/2147483647;};}
  mat(I,i,x,y,h,r,k,w=k){const c=Math.cos(r)*w,s=Math.sin(r)*w,e=I.instanceMatrix.array,o=i*16;e[o]=c;e[o+1]=0;e[o+2]=-s;e[o+3]=0;e[o+4]=0;e[o+5]=k;e[o+6]=0;e[o+7]=0;e[o+8]=s;e[o+9]=0;e[o+10]=c;e[o+11]=0;e[o+12]=x;e[o+13]=h;e[o+14]=-y;e[o+15]=1;}
  // walkers look two metres ahead and drift aside for the visitor, the camera and one another; what is right in front makes them slow down
  steer(dt,cam,hero){const w=this.walkers??=Object.values(this.set).flatMap(S=>S.A.filter(p=>p.m<2)),n=w.length,q=this.turn=((this.turn??0)+1)%4,Z=[];if(hero)Z.push([hero.x,hero.y,1.15,hero.h]);if(cam)Z.push([cam.position.x,-cam.position.z,1.0,cam.position.y-1.6]);
    for(let i=q;i<n;i+=4){const p=w[i];if(p.x===undefined)continue;let a=0,slow=1;const see=(x,y,g,far)=>{const rx=x-p.x,ry=y-p.y;if(rx*rx+ry*ry>far*far)return;const f=rx*p.dx+ry*p.dy;if(f<-.35)return;const l=ry*p.dx-rx*p.dy,m=Math.abs(l);if(m>=g)return;a-=(l>=0?1:-1)*(g-m)*(1-Math.max(0,f)/far*.55);if(f>0&&f<g&&m<g*.55)slow=Math.min(slow,Math.max(0,(f-.5)/(g-.35)));};
      for(const z of Z)if(Math.abs(z[3]-p.h)<1.6)see(z[0],z[1],z[2],3.4);const hs=slow;for(let j=0;j<n;j++){const o=w[j];if(o===p||o.x===undefined||Math.abs(o.x-p.x)>2.2||Math.abs(o.y-p.y)>2.2||Math.abs(o.h-p.h)>1.2)continue;if(o.dx*p.dx+o.dy*p.dy>.3&&Math.abs(o.v)>=Math.abs(p.v)&&(o.x-p.x)*p.dx+(o.y-p.y)*p.dy>.35)continue;see(o.x,o.y,.62,2.2);}
      p.wait=slow<.2?(p.wait??0)+dt*4:Math.max(0,(p.wait??0)-dt*4);if(p.wait>2.5&&slow<.35)slow=hs<.2&&p.wait<9?hs:.45;p.aim=a?Math.max(-2.6,Math.min(2.6,(p.av??0)+a*1.5)):0;p.go=slow;}
    for(const p of w){const g=p.aim??0,d=g-(p.av??0);p.av=(p.av??0)+Math.sign(d)*Math.min(Math.abs(d),dt*(g?.75:.22));p.sp=(p.sp??1)+((p.go??1)-(p.sp??1))*(1-Math.exp(-dt*5));}}
  update(dt,cam,hero){this.steer(dt,cam,hero);const W=this.W,L=this.len,T=L.at(-1),P=this.ringP,N=P.length;
    for(const n in this.set){const{A,I,ph}=this.set[n];
      A.forEach((p,i)=>{if(p.m===2)return;const v=Math.abs(p.v)*p.sp;let x,y,dx,dy;
        if(p.m===0){p.s=(p.s+v*dt+T)%T;let j=p.j??0;if(p.s<L[j])j=0;while(L[j+1]<p.s)j++;p.j=j;const a=P[j],b=P[(j+1)%N],f=(p.s-L[j])/(L[j+1]-L[j]),c=P[(j+2)%N];dx=(b[0]-a[0])*(1-f)+(c[0]-b[0])*f;dy=(b[1]-a[1])*(1-f)+(c[1]-b[1])*f;const l=Math.hypot(dx,dy);dx/=l;dy/=l;const u=this.lim[j],w=this.lim[(j+1)%N],o=Math.max(u[0]+(w[0]-u[0])*f,Math.min(u[1]+(w[1]-u[1])*f,p.o+p.av));x=a[0]+(b[0]-a[0])*f-dy*o;y=a[1]+(b[1]-a[1])*f+dx*o;}
        else{const s=W.S[p.i];p.t+=p.v*p.sp*dt;if(p.t<-9){p.v=Math.abs(p.v);p.q=-Math.abs(p.q);}if(p.t>s.tg+4){p.v=-Math.abs(p.v);p.q=Math.abs(p.q);}p.qq=(p.qq??p.q)+(p.q-(p.qq??p.q))*dt*.8;const q=p.t>s.tg-1||p.t<-10?Math.sign(p.qq)*Math.min(1.1,Math.abs(p.qq)):p.qq;[x,y]=W.P(p.i,p.t,q);dx=s.dx*Math.sign(p.v);dy=s.dy*Math.sign(p.v);const lx=Math.max(-4.5,Math.min(4.5,q+(s.nx*-dy+s.ny*dx)*p.av))-q;x+=s.nx*lx;y+=s.ny*lx;}
        const h=Math.abs((p.x??x)-x)>2?0:v*gait(v)[0]/p.k;p.x=x;p.y=y;p.dx=dx;p.dy=dy;p.ph+=h*dt;ph.array[i*2]=p.ph;ph.array[i*2+1]=gait(Math.abs(p.v))[1]*Math.min(1,p.sp*1.4);const H=W.height(x,y);p.h=Math.abs(H-p.h)>1.5?H:p.h+(H-p.h)*Math.min(1,dt*9);p.r=Math.atan2(dx,-dy);});}
    // the closest few of all kinds are drawn with the sculpted high-detail bodies
    const C=cam?.position,all=[];for(const n in this.set){const S=this.set[n];S.hc=0;S.A.forEach((p,i)=>{p.hi=p.no=false;if(C){const d=(p.x-C.x)**2+(p.y+C.z)**2+(p.h-C.y)**2;if(cam.userData.cine&&d<5.2){p.no=true;return;}if(d<260)all.push([d,p,S]);}});}
    all.sort((a,b)=>a[0]-b[0]);let c=0;for(const[,p,S]of all){if(c>=this.near)break;if(S.hc>=8)continue;p.hi=true;S.hc++;c++;}
    let b=0;for(const n in this.set){const{A,I,ph,J,ha,g}=this.set[n];let j=0;A.forEach((p,i)=>{if(p.hi){this.mat(J,j,p.x,p.y,p.h,p.r,p.k,p.w);for(const k in ha){const z=ha[k].itemSize,src=g.attributes[k].array;for(let q=0;q<z;q++)ha[k].array[j*z+q]=src[i*z+q];}j++;this.mat(I,i,0,0,-99,0,0);}else if(p.no)this.mat(I,i,0,0,-99,0,0);else this.mat(I,i,p.x,p.y,p.h,p.r,p.k,p.w);
        this.mat(this.blob,b++,p.x,p.y,p.h+.014,p.r,1,p.m===2&&n.endsWith('sit')?1.25:.72);});J.count=j;J.instanceMatrix.needsUpdate=true;for(const k in ha)ha[k].needsUpdate=true;I.instanceMatrix.needsUpdate=true;ph.needsUpdate=true;}
    if(hero?.third)this.mat(this.blob,b++,hero.x,hero.y,hero.h+.014,0,1,.72);this.blob.count=b;this.blob.instanceMatrix.needsUpdate=true;}
}
