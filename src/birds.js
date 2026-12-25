import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
// Pigeons of the terrace: they walk and peck in small flocks, fly up when somebody comes close, circle and settle somewhere else.
// One instanced mesh; wings open and beat in the vertex shader. aW: 0 body, ±1 wing (left/right), 2 legs. aB: flying 0..1, wing phase, head down 0..1.
const col=(g,c,w=0,fold=null)=>{const n=g.attributes.position.count,C=new Float32Array(n*3),q=new THREE.Color(c);for(let i=0;i<n;i++){C[i*3]=q.r;C[i*3+1]=q.g;C[i*3+2]=q.b;}g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setAttribute('aW',new THREE.BufferAttribute(new Float32Array(n).fill(w),1));g.setAttribute('aF',new THREE.BufferAttribute(fold??new Float32Array(g.attributes.position.array),3));g.deleteAttribute('uv');return g.index?g.toNonIndexed():g;};
function pigeon(){const P=[],ball=(r,x,y,z,sx,sy,sz,c,rx=0)=>P.push(col(new THREE.SphereGeometry(r,14,10).scale(sx,sy,sz).rotateX(rx).translate(x,y,z),c));
  ball(.062,0,.150,0,.95,.92,1.75,'#767c86',.22);ball(.044,0,.178,.075,.9,1.25,1,'#3f5a55',.5);ball(.027,0,.236,.104,.95,1,1.08,'#565d68');       // breast, neck with its green sheen, head
  P.push(col(new THREE.ConeGeometry(.0075,.026,6).rotateX(1.75).translate(0,.232,.142),'#3a3530'));for(const s of[-1,1])P.push(col(new THREE.SphereGeometry(.0052,6,5).translate(s*.0235,.241,.113),'#c8561c'));
  const tail=new THREE.BufferGeometry(),T=[[-.026,.142,-.085],[.026,.142,-.085],[.052,.112,-.225],[0,.116,-.238],[-.052,.112,-.225]];tail.setAttribute('position',new THREE.Float32BufferAttribute([0,3,2,0,2,1,0,4,3].flatMap(i=>T[i]),3));tail.computeVertexNormals();P.push(col(tail,'#4b515b'));
  for(const s of[-1,1]){                                         // wing as a small grid: open shape in position, folded shape in aF
    const U=8,V=4,O=[],F=[],C=[],dark=new THREE.Color('#2f343c'),mid=new THREE.Color('#8b919b'),a=(u,v)=>{const ch=.115*(1-u*u*.62),x=s*(.030+.30*u),z=.052-.05*u*u-ch*v,y=.182+.012*Math.sin(v*3.1)*(1-u);return[x,y,z];},b=(u,v)=>{const z=.075-.245*u-.02*v,w=Math.sin(Math.min(1,u*1.25+.12)*3.1)*.5+.5,y=.196-.058*v*(1-u*.6)-.050*u;return[s*(.030+.034*w*Math.min(1,v*1.6+.25)*(1-u*.72)),y,z];};
    const put=(u,v)=>{O.push(...a(u,v));F.push(...b(u,v));const c=u>.72||Math.abs(v-.62)<.13&&u<.7||v>.95?dark:mid;C.push(c.r,c.g,c.b);};
    for(let i=0;i<U;i++)for(let j=0;j<V;j++){const q=[[i/U,j/V],[(i+1)/U,j/V],[(i+1)/U,(j+1)/V],[i/U,(j+1)/V]],k=s>0?[0,1,2,0,2,3]:[0,2,1,0,3,2];for(const n of k)put(...q[n]);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(O,3));g.computeVertexNormals();const h=col(g,'#fff',s,new Float32Array(F));h.setAttribute('color',new THREE.Float32BufferAttribute(C,3));P.push(h);}
  for(const s of[-1,1]){P.push(col(new THREE.CylinderGeometry(.0042,.0042,.095,5).translate(s*.022,.050,.004),'#b2443c',2));for(const t of[-.6,0,.6])P.push(col(new THREE.BoxGeometry(.005,.004,.036).translate(0,0,.016).rotateY(t).translate(s*.022,.003,.004),'#b2443c',2));}
  return mergeGeometries(P);}
const POSE=`attribute float aW;attribute vec3 aF,aB;\n`,MOVE=`{float fl=aB.x,sd=sign(aW);
 if(abs(aW)==1.){vec3 o=transformed;float x=abs(o.x)-.03,b=(sin(aB.y)*.95+.18)*fl,tip=(sin(aB.y-.9)*.55)*fl*smoothstep(.12,.33,x);float a=b+tip;o.x=sd*(.03+x*cos(a));o.y+=x*sin(a);transformed=mix(aF,o,fl);}
 else if(aW==2.)transformed=mix(transformed,vec3(transformed.x,.10+transformed.y*.12,-.05+transformed.z*.3),fl);
 else{float h=smoothstep(.10,.24,transformed.y)*smoothstep(-.02,.10,transformed.z)*aB.z;transformed.y-=h*.175;transformed.z+=h*.055;}
 if(abs(aW)!=2.){float t=aB.z*.42*(1.-fl);vec2 c=vec2(transformed.z,transformed.y-.10);transformed.z=c.x*cos(t)+c.y*sin(t);transformed.y=.10+c.y*cos(t)-c.x*sin(t);}}`;
const patch=m=>{m.onBeforeCompile=s=>{s.vertexShader=POSE+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+MOVE);};return m;};
export class Birds{
  constructor(scene,W,ring,n=44){this.W=W;this.n=n;this.t=0;let s=91;const R=this.R=()=>{s=s*16807%2147483647;return s/2147483647;};
    const g=pigeon();this.ab=new THREE.InstancedBufferAttribute(new Float32Array(n*3),3);this.ab.setUsage(THREE.DynamicDrawUsage);g.setAttribute('aB',this.ab);
    this.mat=patch(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.62,side:THREE.DoubleSide}));const I=this.I=new THREE.InstancedMesh(g,this.mat,n);I.customDepthMaterial=patch(new THREE.MeshDepthMaterial({side:THREE.DoubleSide}));I.castShadow=I.receiveShadow=true;I.frustumCulled=false;I.layers.enable(1);I.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(I);
    // resting grounds: open marble a little off the walking line
    this.spots=[];for(let k=0;k<900&&this.spots.length<14;k++){const p=ring[Math.floor(R()*ring.length)],a=R()*6.283,d=2.6+R()*5,x=p[0]+Math.cos(a)*d,y=p[1]+Math.sin(a)*d;let ok=W.height(x,y)===0&&this.spots.every(q=>(q[0]-x)**2+(q[1]-y)**2>300);for(let i=0;i<8&&ok;i++)ok=W.free(x+1.6*Math.cos(i*.785),y+1.6*Math.sin(i*.785))&&!W.which(x,y);if(ok)this.spots.push([x,y]);}
    this.fl=[0,1,2,3].map(i=>({s:i*3%Math.max(1,this.spots.length)}));this.b=Array.from({length:n},(_,i)=>{const f=i%4,q=this.at(this.fl[f].s);return{f,x:q[0],y:q[1],z:0,r:R()*6.28,m:0,w:R()*3,fly:0,ph:R()*6,peck:0,v:0,k:.92+R()*.2};});this.M=new THREE.Matrix4();this.Q=new THREE.Quaternion();this.E=new THREE.Euler(0,0,0,'YXZ');this.V=new THREE.Vector3();this.S=new THREE.Vector3();}
  at(s){const p=this.spots[s];for(let i=0;i<20;i++){const a=this.R()*6.283,d=Math.sqrt(this.R())*2.1,x=p[0]+d*Math.cos(a),y=p[1]+d*Math.sin(a);if(this.W.free(x,y))return[x,y];}return p;}
  leave(b,delay){if(b.m)return;b.m=1;b.w=delay;}
  update(dt,me,night,crowd){if(!this.spots.length)return;const R=this.R;this.t+=dt;
    this.fl.forEach((f,i)=>{const p=this.spots[f.s],d=Math.hypot(p[0]-me.x,p[1]-me.y);f.cool=(f.cool??0)-dt;if(f.cool>0||night>.6&&d>4)return;let up=d<3.6;if(!up&&crowd&&(this.k=(this.k??0)+1)%7===0)up=crowd.some(q=>Math.abs(q.x-p[0])<.9&&Math.abs(q.y-p[1])<.9);if(!up&&R()<dt/70)up=true;if(!up)return;
      let c=[];this.spots.forEach((q,j)=>{if(this.fl.every(o=>o.s!==j)&&Math.hypot(q[0]-me.x,q[1]-me.y)>9)c.push(j);});if(!c.length)return;f.s=c[Math.floor(R()*c.length)];f.cool=14;for(const b of this.b)if(b.f===i)this.leave(b,R()*.55);});
    this.b.forEach((b,i)=>{
      if(b.m===1){b.w-=dt;if(b.w<=0){b.m=2;const e=this.at(this.fl[b.f].s),D=Math.hypot(e[0]-b.x,e[1]-b.y),a=R()*6.283,h=7+R()*5+D*.06;b.p=[[b.x,b.y,0],[b.x+(e[0]-b.x)*.12+Math.cos(a)*5,b.y+(e[1]-b.y)*.12+Math.sin(a)*5,h],[b.x+(e[0]-b.x)*.8+Math.sin(a)*8,b.y+(e[1]-b.y)*.8-Math.cos(a)*8,h*.9],[e[0],e[1],0]];b.u=0;b.T=Math.max(4,D/8.5+2.5);}}
      if(b.m===2){b.u=Math.min(1,b.u+dt/b.T);const u=b.u,v=1-u,c=[v*v*v,3*v*v*u,3*v*u*u,u*u*u],e=[0,1,2].map(k=>b.p.reduce((s,q,j)=>s+q[k]*c[j],0)),dx=e[0]-b.x,dy=e[1]-b.y,dz=e[2]-b.z;if(Math.hypot(dx,dy)>1e-4){const r=Math.atan2(dx,-dy);let t=r-b.r;t=Math.atan2(Math.sin(t),Math.cos(t));b.r+=t*Math.min(1,dt*6);b.bank=(b.bank??0)+(Math.max(-.7,Math.min(.7,t*2.2))-(b.bank??0))*Math.min(1,dt*4);}
        [b.x,b.y,b.z]=e;b.tilt=Math.max(-.6,Math.min(.8,dz/Math.max(dt,.001)*.10));b.ph+=dt*(dz>0||u>.86?46:Math.sin(this.t*.8+i)>.35?6:30);b.fly=Math.min(1,b.fly+dt*7);if(u>=1){b.m=0;b.w=R()*2;b.z=0;}}
      else{b.fly=Math.max(0,b.fly-dt*5);b.tilt=(b.tilt??0)*.9;b.bank=(b.bank??0)*.9;b.z=0;b.w-=dt;
        if(b.w<=0){const q=R();b.act=night>.6?0:q<.45?1:q<.85?2:0;b.w=.5+R()*2.2;b.to=b.r+(R()-.5)*2.6;const p=this.spots[this.fl[b.f].s];if(b.act===2&&Math.hypot(p[0]-b.x,p[1]-b.y)>2)b.to=Math.atan2(p[0]-b.x,-(p[1]-b.y));}
        const g=b.act===1&&!b.m?Math.max(0,Math.sin(this.t*7+i*2.1)):0;b.peck+=(g-b.peck)*Math.min(1,dt*14);
        if(b.act===2){let t=b.to-b.r;t=Math.atan2(Math.sin(t),Math.cos(t));b.r+=t*Math.min(1,dt*4);const st=dt*.24,x=b.x+Math.sin(b.r)*st,y=b.y-Math.cos(b.r)*st;if(this.W.free(x,y)){b.x=x;b.y=y;}else b.w=0;b.peck=.10+.10*Math.sin(this.t*11+i);}}
      this.E.set(-(b.tilt??0),b.r,b.bank??0);this.Q.setFromEuler(this.E);this.I.setMatrixAt(i,this.M.compose(this.V.set(b.x,b.z,-b.y),this.Q,this.S.setScalar(b.k)));this.ab.array.set([b.fly,b.ph,b.m===2?0:b.peck],i*3);});
    this.I.instanceMatrix.needsUpdate=true;this.ab.needsUpdate=true;}
}
