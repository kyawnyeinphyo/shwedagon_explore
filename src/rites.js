import * as THREE from 'three';
import {DAYS} from './places.js';
// What a visitor does here: light oil lamps, offer incense, pour water over the image of the birthday corner, strike a great bell, pray.
// Each act walks the visitor to the right spot, plays out, and brings them back. Plan metres as elsewhere: x east, y north; three.js z = -y.
const NX=14,NY=3,CUPS=NX*NY,cup=i=>{const r=i/NX|0,k=i%NX;return[-.78+1.56*k/(NX-1),-.17+.17*r,.80+.10*r];};
const ease=t=>{t=Math.min(1,Math.max(0,t));return t*t*(3-2*t);},white=g=>{const n=g.attributes.position.count;g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(n*3).fill(1),3));return g;};
export const PRAYER=['နမော တဿ ဘဂဝတော အရဟတော သမ္မာသမ္ဗုဒ္ဓဿ','ဗုဒ္ဓံ ပူဇေမိ','ဓမ္မံ ပူဇေမိ','သံဃံ ပူဇေမိ','သာဓု သာဓု သာဓု'];
export class Rites{
  constructor({scene,M,L,W,me,sound,lamps,bells,smoke,pots,images,say}){
    Object.assign(this,{scene,M,L,W,me,sound,bells,smoke,pots,images,say});this.t=0;this.now=null;this.count={water:0,lamp:0,incense:0,bell:0,pray:0};this.posts=L.rites.posts;
    // ---- lamp cups and flames
    this.racks=this.posts.filter(p=>p.rack).map((p,i)=>({x:p.rack[0],y:p.rack[1],r:p.r,i,lit:new Array(CUPS).fill(0),day:p.d}));let s=11;const R=()=>(s=s*16807%2147483647)/2147483647;
    for(const k of this.racks)for(let i=0;i<CUPS;i++)if(R()<.42)k.lit[i]=-1-R()*9;
    const g=white(new THREE.LatheGeometry([[0,.002],[.018,.002],[.021,.006],[.030,.030],[.036,.040],[.0365,.043],[.034,.043],[.028,.030],[.024,.027],[0,.027]].map(p=>new THREE.Vector2(...p)),20)),m=new THREE.Matrix4(),n=this.racks.length*CUPS;
    this.cups=new THREE.InstancedMesh(g,M.brass,n);this.wick=new THREE.InstancedMesh(white(new THREE.CylinderGeometry(.0016,.0016,.018,5).translate(0,.033,0)),M.black,n);
    this.racks.forEach((k,j)=>{for(let i=0;i<CUPS;i++){const p=this.cup(k,i);m.makeTranslation(p.x,p.y,p.z);this.cups.setMatrixAt(j*CUPS+i,m);this.wick.setMatrixAt(j*CUPS+i,m);}});this.cups.computeBoundingSphere();this.wick.computeBoundingSphere();this.cups.receiveShadow=true;scene.add(this.cups,this.wick);
    const f=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1);f.index=b.index;f.attributes={...b.attributes};this.fa=new THREE.InstancedBufferAttribute(new Float32Array((n+2)*4),4);this.fb=new THREE.InstancedBufferAttribute(new Float32Array(n+2),1);f.setAttribute('aF',this.fa);f.setAttribute('aB',this.fb);f.instanceCount=0;
    this.fm=new THREE.ShaderMaterial({uniforms:{uT:{value:0},uN:{value:0}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`attribute vec4 aF;attribute float aB;uniform float uT;varying vec2 vU;varying float vS,vA;
void main(){vU=uv;vS=aF.w;vec3 c=cameraPosition-aF.xyz;vec2 r=normalize(vec2(c.z,-c.x)+1e-5);float g=clamp((uT-aB)*1.6,0.,1.);g=g<1.?g*(1.35-.35*g):1.;float b=.86+.09*sin(uT*7.1+vS*40.)+.05*sin(uT*17.3+vS*91.);vA=g*b;
 vec3 p=aF.xyz+vec3(r.x,0.,r.y)*position.x*.085*(.5+.5*g)+vec3(0.,(position.y+.30)*.115*g*b,0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader:`uniform float uT,uN;varying vec2 vU;varying float vS,vA;void main(){vec2 p=vec2(vU.x-.5,vU.y-.20);p.x+=.05*max(0.,p.y)*sin(uT*5.3+vS*30.)+.035*p.y*sin(uT*13.+vS*70.);
 float y=clamp(p.y/.72,0.,1.),w=.105*pow(max(0.,y+.12),.42)*pow(1.-y,.72)*1.55,in_=step(-.09,p.y)*step(p.y,.74),d=abs(p.x)/max(w,.001),core=smoothstep(1.,.35,d)*in_,hot=smoothstep(.75,.0,d)*smoothstep(.62,.05,y)*in_;
 vec3 c=mix(vec3(2.4,.62,.09),vec3(3.6,2.1,.72),hot)*core;c+=vec3(.05,.14,.55)*core*smoothstep(.14,.0,y);float h=length((vU-vec2(.5,.38))*vec2(1.,1.15));c+=vec3(1.,.48,.14)*(.10+.16*uN)*exp(-h*h*22.)*smoothstep(.5,.25,h);gl_FragColor=vec4(c*vA,1.);}`});
    this.fl=new THREE.Mesh(f,this.fm);this.fl.frustumCulled=false;this.fl.renderOrder=6;scene.add(this.fl);
    this.glow=this.racks.map(k=>{const c=Math.cos(k.r),q=Math.sin(k.r),l=[k.x+q*.35,1.45,-(k.y-c*.35),3,0];lamps.push(l);return l;});this.flames();
    // ---- things held in the hand
    const T=new THREE.MeshStandardMaterial({color:0xd8b070,roughness:.8});this.taper=new THREE.Mesh(new THREE.CylinderGeometry(.004,.004,.34,8).translate(0,.17,0),T);
    this.pour=new THREE.Mesh(white(new THREE.LatheGeometry([[0,0],[.028,0],[.034,.006],[.050,.055],[.054,.075],[.051,.075],[.046,.054],[.030,.010],[0,.008]].map(p=>new THREE.Vector2(...p)),32)),M.silver);
    this.sticks=new THREE.Group();const sm=new THREE.MeshStandardMaterial({color:0x5a2a16,roughness:.9}),tm=new THREE.MeshBasicMaterial({color:new THREE.Color(3.4,.6,.12)});for(let i=0;i<3;i++){const o=new THREE.Mesh(new THREE.CylinderGeometry(.0022,.0022,.30,5).translate(0,.15,0),sm),e=new THREE.Mesh(new THREE.SphereGeometry(.0045,6,5),tm);e.position.y=.30;o.add(e);o.position.set((i-1)*.012,0,0);o.rotation.z=(1-i)*.05;this.sticks.add(o);}
    this.offered=[];
    this.wm=new THREE.MeshPhysicalMaterial({color:0xdff0f4,roughness:.04,metalness:0,transparent:true,opacity:.46,envMapIntensity:2.2,clearcoat:1,side:THREE.DoubleSide,depthWrite:false});
    this.sg=new THREE.CylinderGeometry(1,1,1,10,18,true);this.stream=new THREE.Mesh(this.sg,this.wm);this.stream.frustumCulled=false;this.drops=new THREE.InstancedMesh(new THREE.SphereGeometry(.0052,7,5),this.wm,90);this.drops.frustumCulled=false;this.dp=Array.from({length:90},()=>({l:0,p:new THREE.Vector3(),v:new THREE.Vector3()}));
    for(const o of[this.taper,this.pour,this.sticks,this.stream,this.drops]){o.visible=false;o.renderOrder=4;scene.add(o);}
    for(const o of[this.taper,this.pour])o.castShadow=true;
    // ---- striking poles on their forked rests
    this.poles=L.rites.bells.map(B=>{const o=new THREE.Mesh(white(new THREE.CylinderGeometry(.045,.050,1.75,20).rotateZ(Math.PI/2)),M.wood);o.castShadow=o.receiveShadow=true;scene.add(o);const q={o,B,rest:this.at(B,.95*B.k,-1.18*B.k),h:B.z+.665*B.k,sw:0,v:0,mesh:bells[L.rites.bells.indexOf(B)]};this.rest(q);return q;});}
  at(o,a,b){const c=Math.cos(o.r),s=Math.sin(o.r);return[o.x+a*c-b*s,o.y+a*s+b*c];}
  cup(k,i){const[a,b,z]=cup(i),p=this.at(k,a,b);return new THREE.Vector3(p[0],z,-p[1]);}
  rest(q){q.o.position.set(q.rest[0],q.h,-q.rest[1]);q.o.rotation.set(0,q.B.r,0);}
  flames(){let n=0;const A=this.fa.array,B=this.fb.array;this.racks.forEach((k,j)=>{let c=0;for(let i=0;i<CUPS;i++)if(k.lit[i]){const p=this.cup(k,i);A.set([p.x,p.y+.045,p.z,(j*7.31+i*1.713)%9],n*4);B[n++]=k.lit[i];c++;}this.glow[j][4]=c/CUPS;});
    if(this.hot){A.set([this.hot.x,this.hot.y,this.hot.z,3.3],n*4);B[n++]=-9;}this.fa.needsUpdate=this.fb.needsUpdate=true;this.fl.geometry.instanceCount=n;}
  // ---- what can be done from here
  near(){const m=this.me,d=(x,y)=>Math.hypot(x-m.x,y-m.y),out=[],best=(A,r)=>{let b=null;for(const a of A){const q=d(a.x,a.y);if(q<r){r=q;b=a;}}return b;};
    if(m.h<-.5)return out;const P=best(this.posts,3.6),K=best(this.racks,2.4),I=best(this.pots.map(([x,y,h],i)=>({x,y,h,i})),2.2),B=best(this.poles.map(q=>({x:q.B.x,y:q.B.y,q})),4.2);
    if(B)out.push(['bell','ခေါင်းလောင်းထိုးရန်',()=>this.bell(B.q)]);if(P)out.push(['water','ရေသပ္ပါယ်ရန်',()=>this.water(P)]);if(K)out.push(['lamp','ဆီမီးကပ်ရန်',()=>this.lamp(K)]);if(I)out.push(['incense','အမွှေးတိုင်ထွန်းရန်',()=>this.incense(I)]);
    out.push(['pray','ဘုရားရှိခိုးရန်',()=>this.pray()]);return out;}
  begin(kind,x,y,h,fx,fy,dur,run,end,cam=.5){if(this.now)return false;const m=this.me;this.now={kind,t:0,x,y,h,x0:m.x,y0:m.y,h0:m.h,face:Math.atan2(-(fx-x),fy-y),f0:m.face,yaw0:m.yaw,yaw:Math.atan2(-(fx-x),fy-y)+(m.third?cam:0),pitch0:m.pitch,pitch:m.third?-.12:{water:-.60,lamp:-.70,incense:-.42,bell:-.10,pray:.06}[kind],walk:Math.min(1.6,.35+Math.hypot(x-m.x,y-m.y)/1.5),dur,run,end};return true;}
  // a still camera for the act: the first of the offered standpoints with a clear floor and a clear line to the subject
  shot(look,eyes){if(!this.now)return;const ok=e=>{for(let i=0;i<=8;i++){const u=i/8*.62;if(!this.W.free(e[0]+(look[0]-e[0])*u,e[1]+(look[1]-e[1])*u,false))return false;}return true;};const e=eyes.find(ok)??eyes[0];this.now.look=look;this.now.eye=[e[0],e[1],this.W.height(e[0],e[1])+e[2]];}
  get view(){const a=this.now;return a?.eye?Math.min(ease(a.t/Math.max(.9,a.walk)),1-ease((a.t-a.walk-a.dur)/.8)):0;}
  reset(){const m=this.me;this.now=null;m.raise=m.sit=m.bow=0;for(const o of[this.taper,this.pour,this.sticks])o.visible=false;this.flow=0;if(this.hot){this.hot=null;this.flames();}for(const q of this.poles)this.rest(q);}
  cancel(){if(this.now?.kind==='pray'&&this.now.t<this.now.walk+this.now.dur)this.now.t=this.now.walk+this.now.dur;}
  // called every frame before the visitor moves; true while an act holds the visitor
  step(dt){this.t+=dt;this.fm.uniforms.uT.value=this.t;this.swing(dt);this.water_(dt);const a=this.now,m=this.me;if(!a)return false;a.t+=dt;const turn=(p,q,k)=>{let e=q-p;e=Math.atan2(Math.sin(e),Math.cos(e));return p+e*k;};
    const T=a.t,w=a.walk;if(T<w){const k=ease(T/w);m.x=a.x0+(a.x-a.x0)*k;m.y=a.y0+(a.y-a.y0)*k;m.h=a.h0+(a.h-a.h0)*ease((T/w-.55)/.45);m.face=turn(a.f0,a.face,ease(T/w*1.3));m.yaw=turn(a.yaw0,a.yaw,k);m.pitch=a.pitch0+((a.pitch??-.12)-a.pitch0)*k;m.ph+=dt*5.2*(1-k*.5);m.amp=Math.hypot(a.x-a.x0,a.y-a.y0)>.3?.75*Math.sin(Math.PI*Math.min(1,k)):0;m.raise=0;}
    else if(T<w+a.dur){m.amp=0;m.x=a.x;m.y=a.y;m.h=a.h;m.face=turn(m.face,a.face,.2);a.run(T-w,dt,a);}
    else{if(!a.done){a.done=true;a.end?.();m.raise=0;m.sit=0;m.bow=0;a.x1=m.x;a.y1=m.y;a.p1=m.pitch;}const k=ease((T-w-a.dur)/.8);m.pitch=a.p1+(a.pitch0-a.p1)*k;m.x=a.x1+(a.x0-a.x1)*k;m.y=a.y1+(a.y0-a.y1)*k;m.h=a.h+(a.h0-a.h)*k;m.amp=Math.hypot(a.x-a.x0,a.y-a.y0)>.3?.6*Math.sin(Math.PI*k):0;m.ph-=dt*4;if(k>=1){this.now=null;m.vx=m.vy=0;m.amp=0;}}
    return true;}
  hand(lift){const m=this.me,w=m.who[0]==='w',k=w?.945:1,side=w?.17:.205,a=lift+.02,s=Math.sin(m.face),c=Math.cos(m.face),f=(.237*Math.sin(a)+.30*Math.sin(a+.17)-.02)*k,h=(1.318-.237*Math.cos(a)-.30*Math.cos(a+.17))*k;return new THREE.Vector3(m.x-s*f+c*side,m.h+h,-(m.y+c*f+s*side));}
  // ---- oil lamp
  lamp(k){let i=-1,b=9;const m=this.me;for(let j=0;j<CUPS;j++)if(!k.lit[j]){const p=this.cup(k,j),d=Math.hypot(p.x-m.x,p.z+m.y)+(j/NX|0)*.05;if(d<b){b=d;i=j;}}
    if(i<0){let o=0;k.lit.forEach((v,j)=>{if(v<k.lit[o])o=j;});k.lit[o]=0;i=o;this.flames();}
    const p=this.cup(k,i),a=cup(i)[0],s=this.at(k,Math.max(-.7,Math.min(.7,a))-.16,-.66);const flame=p.clone().add(new THREE.Vector3(0,.055,0));let on=false;
    this.begin('lamp',s[0],s[1],0,...this.at(k,a-.16,0),2.3,t=>{const r=ease(t/.7)*(1-ease((t-1.7)/.5));m.raise=.85*r;const h=this.hand(m.raise);this.taper.visible=t<2.15;const u=ease((t-.45)/.55)*(1-ease((t-1.55)/.4)),tip=h.clone().add(new THREE.Vector3(-Math.sin(m.face)*.2,.22,-Math.cos(m.face)*.2)).lerp(flame,u);
      this.taper.position.copy(h);this.taper.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),tip.clone().sub(h).normalize());this.taper.scale.y=tip.distanceTo(h)/.34;this.hot=t<2.05?tip:null;if(t>1.1&&!on){on=true;k.lit[i]=this.t;this.count.lamp++;this.sound.flare();this.say('lamp',this.count.lamp);}this.flames();},()=>{this.taper.visible=false;this.hot=null;this.flames();});this.shot([p.x,-p.z,p.y+.04],[[a+.95,-1.55],[a-1.2,-1.5],[a+.5,-1.9]].map(e=>[...this.at(k,...e),1.62]));}
  // ---- incense
  incense(I){const m=this.me;let dx=m.x-I.x,dy=m.y-I.y,l=Math.hypot(dx,dy)||1;const D=.72;dx/=l;dy/=l;const x=I.x+dx*D,y=I.y+dy*D,h=I.h,j=this.offered.filter(o=>o.i===I.i).length,a=j*2.1+.6,to=new THREE.Vector3(I.x+Math.cos(a)*(.05+.012*(j%8)),h+.70,-(I.y+Math.sin(a)*(.05+.012*(j%8))));let set=false;
    this.begin('incense',x,y,h,I.x,I.y,4.2,t=>{const r=ease(t/.6),bow=Math.sin(Math.PI*Math.min(1,Math.max(0,(t-.7)/1.4)));m.raise=(1.12+.22*bow)*r*(1-ease((t-3.4)/.6));const H=this.hand(m.raise);H.y-=.07;if(t<3.1){this.sticks.visible=true;const u=ease((t-2.3)/.75);this.sticks.position.copy(H).lerp(to,u);this.sticks.rotation.set(-.25*bow*(1-u),m.face,0);}
      else if(!set){set=true;this.sticks.visible=false;const c=this.sticks.clone();c.position.copy(to);c.rotation.set(Math.sin(a)*.14,a,Math.cos(a)*.14);this.scene.add(c);this.offered.push({i:I.i,o:c});if(this.offered.length>40)this.scene.remove(this.offered.shift().o);this.smoke.userData.add(to.x,to.y+.29,to.z);this.count.incense++;this.say('incense',this.count.incense);}},()=>{this.sticks.visible=false;});if(this.now)this.now.face+=.3;this.shot([I.x+dx*.15,I.y+dy*.15,h+1.0],[[1.5,1.25],[1.5,-1.25],[2.4,.5],[.4,1.9],[.4,-1.9]].map(([f,r])=>[I.x+dx*f-dy*r,I.y+dy*f+dx*r,1.62]));}
  // ---- water over the image of the weekday
  water(P){const m=this.me,c=Math.cos(P.r),s=Math.sin(P.r),side=((m.x-P.x)*c+(m.y-P.y)*s)>=0?1:-1,st=this.at(P,side*.56,-.62),im=this.at(P,0,-.05),tr=this.at(P,side*.72,.02),trough=new THREE.Vector3(tr[0],.83,-tr[1]),k=.36,head=new THREE.Vector3(im[0],.62+2.13*k,-im[1]),ax=new THREE.Vector3(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);let snd=false,dip=false,said=false;this.head=head;this.pk=k;
    const top=head.clone().add(new THREE.Vector3(st[0]-im[0],0,im[1]-st[1]).normalize().multiplyScalar(.22)).add(new THREE.Vector3(0,.16,0));
    this.begin('water',st[0],st[1],.2,...im,5.0,t=>{const u=ease((t-1.05)/.85),v=ease((t-4.1)/.7),z=ease(t/.55);m.raise=t<1.05?.52*z:.52+(1.55-.52)*u-1.55*v;const H=this.hand(Math.max(0,m.raise)),pos=H.clone();if(t<1.05)pos.lerp(trough,ease(t/.45)*(1-ease((t-.7)/.35)*.6));pos.lerp(top,u*(1-v));this.pour.visible=true;this.pour.position.copy(pos);
      const tilt=1.75*ease((t-1.95)/.5)*(1-ease((t-3.75)/.35));ax.copy(head).sub(pos).setY(0).normalize();const axis=new THREE.Vector3().crossVectors(Y,ax);q.setFromAxisAngle(axis,tilt);this.pour.quaternion.copy(q);
      if(t>.35&&!dip){dip=true;this.sound.water(.5,.5);}const flow=ease((t-2.2)/.25)*(1-ease((t-3.65)/.25));this.flow=flow;if(flow>.05&&!snd){snd=true;this.sound.water(1.7,1);}
      const lip=pos.clone().add(new THREE.Vector3(.052,.075,0).applyAxisAngle(Y,Math.atan2(-ax.z,ax.x)).applyQuaternion(q));this.lip=lip;if(t>3.6&&!said){said=true;this.count.water++;P.n=(P.n??0)+1;this.say('water',P.n,DAYS[P.d][0]);}},()=>{this.pour.visible=false;this.flow=0;},side*.55);if(this.now)this.now.face+=.3;this.shot([...this.at(P,side*.12,-.2),1.22],[[-side*.62,-2.15],[-side*.2,-2.5],[-side*1.0,-2.3]].map(e=>[...this.at(P,...e),1.68]));}
  water_(dt){const f=this.flow??0,S=this.stream;S.visible=f>.03;if(S.visible){const p=this.sg.attributes.position,L=this.lip,H=this.head,n=10,rows=18;for(let i=0;i<=rows;i++){const u=i/rows,x=L.x+(H.x-L.x)*Math.min(1,u*1.0)*(.35+.65*Math.sqrt(u)),z=L.z+(H.z-L.z)*(.35+.65*Math.sqrt(u))*u,y=L.y+(H.y-L.y)*u*u*.75+(H.y-L.y)*u*.25,r=(.0105-.0045*u)*f*(1+.16*Math.sin(u*21-this.t*34)+.10*Math.sin(u*47-this.t*51));
        for(let k=0;k<=n;k++){const a=k/n*6.2832;p.setXYZ(i*(n+1)+k,x+Math.cos(a)*r,y,z+Math.sin(a)*r);}}p.needsUpdate=true;this.sg.computeVertexNormals();}
    const D=this.dp,k=this.pk??.36;let live=0,born=f>.3?3:0;const m=new THREE.Matrix4();D.forEach((d,i)=>{if(d.l<=0&&born>0){born--;const a=Math.random()*6.283;d.l=.5+Math.random()*.5;d.run=Math.random()<.6;d.a=a;d.p.copy(this.head);d.v.set(Math.cos(a)*(.25+.35*Math.random()),.35+Math.random()*.5,Math.sin(a)*(.25+.35*Math.random()));}
      if(d.l>0){d.l-=dt;live++;if(d.run){const u=1-Math.max(0,d.l),w=(u<.25?.16*u/.25:u<.5?.16+.20*(u-.25)/.25:.36+.42*(u-.5))*k;d.p.set(this.head.x+Math.cos(d.a)*w,this.head.y-u*1.75*k,this.head.z+Math.sin(d.a)*w);}else{d.v.y-=9.8*dt;d.p.addScaledVector(d.v,dt);if(d.p.y<.66)d.l=0;}m.makeTranslation(d.p.x,d.p.y,d.p.z);}else m.makeScale(0,0,0);this.drops.setMatrixAt(i,m);});this.drops.visible=live>0;if(live)this.drops.instanceMatrix.needsUpdate=true;}
  // ---- the great bell: the pole is swung three times by three separate requests, each stroke answered by the bell
  bell(q){const m=this.me,B=q.B,k=B.k,s=this.at(B,.25*k-.23,-1.0*k-.95),h=B.z+.70*k;let struck=false;const rest=new THREE.Vector3(q.rest[0],q.h,-q.rest[1]),far=this.at(B,.25*k,-1.0*k-1.30),near=this.at(B,.25*k,-1.0*k-.86);
    this.begin('bell',s[0],s[1],B.z,B.x,B.y,4.4,t=>{const g=ease(t/.7),b=ease((t-.75)/.75),f=Math.min(1,Math.max(0,(t-1.55)/.24)),e=ease((t-1.80)/.6),back=ease((t-2.8)/.9);m.raise=.10*g-.42*b+.80*f*f-.40*e-.08*back;
      const P=new THREE.Vector3(far[0],h+.04,-far[1]),N=new THREE.Vector3(near[0],h,-near[1]),pos=rest.clone().lerp(N.clone().lerp(P,.55),g).lerp(P,b).lerp(N,f*f).lerp(N.clone().lerp(P,.6),e).lerp(rest,back);q.o.position.copy(pos);q.o.rotation.set(0,B.r+Math.PI/2*Math.min(1,g*1.1)*(1-back),0);
      if(f>=1&&!struck){struck=true;q.v+=.10/k;this.count.bell++;this.sound.strike(B.key==='singu'?112:94,1,B.x,B.y,m);this.say('bell',this.count.bell);}},()=>this.rest(q),-.55);this.shot([...this.at(B,.12*k,-.55*k),B.z+1.28*k],[[-2.1,-3.3],[-1.3,-3.8],[2.6,-3.3],[.6,-4.2],[-2.8,-2.4]].map(([a,b])=>[...this.at(B,a*k,b*k),1.75]));}
  swing(dt){for(const q of this.poles){if(Math.abs(q.sw)+Math.abs(q.v)<1e-5)continue;q.v+=(-3.4*q.sw-.32*q.v)*dt;q.sw+=q.v*dt;for(const o of q.mesh)o.matrix.copy(o.userData.m0).multiply(new THREE.Matrix4().makeRotationX(-q.sw));}}
  // ---- prayer: sit, join hands, bow three times
  pray(){const m=this.me;let t0=null,d=14;for(const i of this.images.a){const q=Math.hypot(i.c.x-m.x,-i.c.z-m.y);if(q<d&&q>1.2){d=q;t0=i.c;}}const f=t0?[t0.x,-t0.z]:[0,0];let line=-1;
    this.begin('pray',m.x,m.y,m.h,...f,24,t=>{const g=t<1.2?0:t>22.8?0:1;m.sit=g;if(this.now)this.now.pitchT=0;const q=t-6.4;m.bow=q>0&&q<13.2?Math.pow(Math.max(0,Math.sin(Math.PI*((q/4.4)%1))),.75):0;const l=t<1.4?-1:t<6.2?0:t<10.8?1:t<15.2?2:t<19.6?3:4;if(l!==line){line=l;if(l>=0)this.say('prayer',PRAYER[l]);}},()=>{m.sit=0;m.bow=0;this.count.pray++;this.say('pray',this.count.pray);},.45);const l=Math.hypot(f[0]-m.x,f[1]-m.y)||1,u=(f[0]-m.x)/l,v=(f[1]-m.y)/l;this.shot([m.x+u*Math.min(l,5),m.y+v*Math.min(l,5),m.h+(t0?1.0:1.9)],[[3.1,1.75],[3.1,-1.75],[2.5,1.5],[2.5,-1.5],[1.9,.8],[2.9,.3]].map(([b,r])=>[m.x-u*b+v*r,m.y-v*b-u*r,1.3]));}
}
