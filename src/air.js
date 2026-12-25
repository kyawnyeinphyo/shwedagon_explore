import * as THREE from 'three';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
// The air itself: ground haze that takes the colour of the sky behind it, sunbeams cut by the real shadow map,
// projector beams and a golden glow round the stupa at night. Beams are marched at quarter size and smoothed with the depth buffer.
export const AIR={tD:{value:null},uNF:{value:new THREE.Vector2()},uP:{value:new THREE.Vector2()},uCam:{value:new THREE.Matrix4()},uSun:{value:new THREE.Vector3(0,1,0)},uLd:{value:new THREE.Vector3(0,1,0)},
  uNight:{value:0},uSunC:{value:new THREE.Vector3()},tS:{value:null},uSM:{value:new THREE.Matrix4()},uLamp:{value:Array.from({length:4},()=>new THREE.Vector4())},uT:{value:0},uBeam:{value:1},uHaze:{value:.04}};
export const airPars=`uniform mat4 uCam;uniform vec3 uSun,uLd,uSunC;uniform float uNight,uT,uBeam,uHaze;
vec3 ray(vec2 u){return mat3(uCam)*vec3((u*2.-1.)*uP,-1.);}`;
// colour of the sky at the horizon in this direction (same numbers as the sky dome) and how much haze lies on the way
export const hazeGLSL=`vec3 hazeCol(vec3 d){float el=uSun.y,day=smoothstep(-.10,.22,el),low=exp(-pow((el-.02)/.13,2.));vec3 h=mix(vec3(.0125,.0105,.0100),vec3(.60,.71,.82),day);
 float az=max(dot(normalize(vec3(d.x,.001,d.z)),normalize(vec3(uSun.x,0.,uSun.z))),0.),sd=max(dot(d,uSun),0.);h=mix(h,mix(vec3(.42,.40,.46),vec3(1.05,.62,.34),.35+.65*az),low*.85);
 return h+mix(vec3(1.,.90,.70),vec3(1.,.50,.18),low)*(pow(sd,5.)*.16+pow(sd,40.)*.22)*smoothstep(-.10,.04,el);}
float hazeT(vec3 o,vec3 d,float s){float low=exp(-pow((uSun.y-.02)/.13,2.)),H=16.,y0=o.y+20.,k=d.y*s/H;float g=exp(-max(y0,-14.)/H)*(abs(k)<1e-3?1.:(1.-exp(-clamp(k,-6.,30.)))/k);
 return exp(-s*uHaze*mix(1.,1.7,low)*(.00062+.0030*g)*mix(1.,.55,uNight));}`;
const vs='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Beams{
  constructor(lin,steps){this.rt=new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,depthBuffer:false});
    this.q=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:AIR,vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:`precision highp sampler2DShadow;uniform sampler2DShadow tS;uniform mat4 uSM;uniform vec4 uLamp[4];
`+lin.replace('uniform mat4 uPI;','')+airPars+`
float vis(vec3 p){vec4 c=uSM*vec4(p,1.);c.xyz/=c.w;vec2 e=abs(c.xy-.5);if(max(e.x,e.y)>.497||c.z>1.)return 1.;return texture(tS,vec3(c.xy,c.z-.0006));}
float girth(float y){return y<20.?mix(46.,23.,clamp(y/20.,0.,1.)):y<45.?mix(23.,10.,(y-20.)/25.):y<72.?mix(10.,3.,(y-45.)/27.):mix(3.,.2,clamp((y-72.)/26.,0.,1.));}
void main(){vec3 r=ray(vUv),o=uCam[3].xyz;float z=dz(vUv),L=length(r);vec3 d=r/L;float s=min(z,1500.)*L,j=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));vec3 c=vec3(0.);
 if(uNight<.6){                                                  // sunlit air; the shaded parts of it are what makes a beam visible
  float m=min(s,90.),a=0.;for(int i=0;i<${steps};i++){float u=(float(i)+j)/float(${steps}),t=m*u*u;vec3 p=o+d*t;float dt=2.*m*u/float(${steps});a+=vis(p)*exp(-t*.030-max(0.,p.y)*.045)*dt;}
  float mu=dot(d,uLd),g=.50,ph=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.62+.10;c+=uSunC*a*ph*uBeam*.0030;c/=1.+dot(c,vec3(.3,.6,.1))*1.7;}
 if(uNight>.05){                                                 // projector light hanging in the air round the stupa
  float A=dot(d.xz,d.xz),B=dot(o.xz,d.xz),C=dot(o.xz,o.xz)-78.*78.,D=B*B-A*C;if(D>0.){D=sqrt(D);float t0=max(0.,(-B-D)/A),t1=min(s,(-B+D)/A);if(d.y<-.001)t1=min(t1,(-4.-o.y)/d.y);if(d.y>.001)t1=min(t1,(120.-o.y)/d.y);
   if(t1>t0){float dt=(t1-t0)/float(${steps}),e=0.;for(int i=0;i<${steps};i++){vec3 p=o+d*(t0+dt*(float(i)+j));float q=length(p.xz),y=p.y;if(y<0.)continue;
     float k=clamp((y-3.)/62.,0.,1.),n=16./6.28318,an=(fract(atan(p.z,p.x)*n)-.5)/n*max(q,1.),ln=length(vec2(an,(q-mix(51.,7.,k))*.82)),w=1.1+k*5.5;
     e+=(exp(-ln*ln/(w*w))*2.6/w*step(3.,y)*(1.-k*.7)*smoothstep(84.,50.,y)*1.5+.10*exp(-max(0.,q-girth(y))/9.)*smoothstep(118.,60.,y))*dt;}
    c+=vec3(1.,.74,.40)*e*.0003*uNight;}}
  for(int i=0;i<4;i++){vec4 l=uLamp[i];if(l.w<=0.)continue;vec3 v=l.xyz-o;float b=dot(v,d),h=sqrt(max(.02,dot(v,v)-b*b));c+=vec3(1.,.66,.30)*l.w*(atan((s-b)/h)-atan(-b/h))/h*.00040*uNight;}}
 gl_FragColor=vec4(min(c,vec3(4.)),1.);}`}));}
  setSize(w,h){this.rt.setSize(Math.max(1,w>>2),Math.max(1,h>>2));}
  render(R){R.setRenderTarget(this.rt);this.q.render(R);}
}
// ---------- incense smoke: one twisting ribbon per pot, always turned to the viewer
export function makeSmoke(scene,spots){
  const n=spots.length,pot=new THREE.LatheGeometry([[0,0],[.20,0],[.17,.05],[.06,.12],[.05,.42],[.09,.50],[.20,.56],[.23,.66],[.22,.74],[.19,.75],[.18,.70],[0,.69]].map(p=>new THREE.Vector2(...p)),20),mp=new THREE.MeshStandardMaterial({color:0xa9752c,metalness:.9,roughness:.42}),P=new THREE.InstancedMesh(pot,mp,n);
  const st=new THREE.CylinderGeometry(.0022,.0022,.30,4).translate(0,.15,0),ms=new THREE.MeshStandardMaterial({color:0x5a2a16,roughness:.9}),K=new THREE.InstancedMesh(st,ms,n*9),tip=new THREE.InstancedMesh(new THREE.SphereGeometry(.0042,5,4),new THREE.MeshBasicMaterial({color:new THREE.Color(3.2,.55,.12)}),n*9),m=new THREE.Matrix4(),e=new THREE.Euler(),q=new THREE.Quaternion(),one=new THREE.Vector3(1,1,1);
  spots.forEach(([x,y,z],i)=>{P.setMatrixAt(i,m.makeTranslation(x,y,z));for(let k=0;k<9;k++){const a=k*2.4,r=.03+.011*k;q.setFromEuler(e.set(Math.sin(a)*.16,0,Math.cos(a)*-.16));const o=new THREE.Vector3(x+Math.cos(a)*r,y+.68,z+Math.sin(a)*r);K.setMatrixAt(i*9+k,m.compose(o,q,one));o.add(new THREE.Vector3(0,.30,0).applyQuaternion(q));tip.setMatrixAt(i*9+k,m.compose(o,q,one));}});
  P.castShadow=P.receiveShadow=true;scene.add(P,K,tip);
  const g=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1,1,1);g.index=b.index;g.attributes=b.attributes;const a=new Float32Array((n*2+40)*4);for(let i=0;i<n*2;i++){const s=spots[i>>1];a.set([s[0]+(i&1?.04:-.04),s[1]+.96,s[2],i*7.31],i*4);}g.setAttribute('aS',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=n*2;
  const M=new THREE.ShaderMaterial({uniforms:{...AIR},transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`attribute vec4 aS;varying vec2 vU;varying float vI,vF;
void main(){vU=uv;vI=aS.w;vec3 c=cameraPosition-aS.xyz;float D=length(c.xz);vF=smoothstep(.35,1.1,D)*smoothstep(46.,24.,D);vec2 r=normalize(vec2(c.z,-c.x)+1e-5);vec3 p=aS.xyz+vec3(r.x,0.,r.y)*position.x*1.3+vec3(0.,uv.y*2.9,0.);gl_Position=vF<=0.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`.replace('void main','uniform float uT;void main'),
    fragmentShader:`uniform float uT,uNight;uniform vec3 uSunC;varying vec2 vU;varying float vI,vF;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float y=clamp(vU.y,1e-4,.9999),x=(vU.x-.5)*1.3,a=0.,t=uT*.42;for(int i=0;i<3;i++){float s=vI+float(i)*3.7,amp=.016+.62*pow(y,1.25);float c=(n(vec2(s,y*3.2-t))-.5)*amp*1.5+(n(vec2(s+9.,y*8.-t*2.3))-.5)*amp*.42,w=.0045+.085*pow(y,1.25);float d=(x-c)/w;a+=exp(-d*d)*(.40+.9*n(vec2(s+x*9.,y*10.-t*2.6)))*.011/(w+.011);}
 a+=.035*exp(-pow(x/(.04+.30*y),2.))*y*n(vec2(x*5.+vI,y*4.-t));a*=smoothstep(0.,.03,y)*pow(1.-y,1.2)*vF*.50*smoothstep(.65,.42,abs(x));
 vec3 c=mix(vec3(.30,.32,.35)+uSunC*.055,vec3(.115,.082,.045),uNight);gl_FragColor=vec4(c,min(a,.55));}`});
  const S=new THREE.Mesh(g,M);S.frustumCulled=false;S.renderOrder=5;scene.add(S);let more=0;S.userData.add=(x,y,z)=>{const i=n*2+more++%40;a.set([x,y,z,i*7.31],i*4);g.attributes.aS.needsUpdate=true;g.instanceCount=n*2+Math.min(40,more);};return S;
}
// ---------- lamp glare: a small hot core with a soft halo on every lamp post, hidden when something stands in front
export function makeGlare(scene,spots){
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(spots.flat(),3));
  const M=new THREE.ShaderMaterial({uniforms:{uNight:AIR.uNight,uPx:{value:900}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`uniform float uPx,uNight;
void main(){vec4 p=viewMatrix*vec4(position,1.);p.xyz*=1.-.45/max(1.,length(p.xyz));gl_Position=uNight<.05?vec4(2.,2.,2.,1.):projectionMatrix*p;gl_PointSize=clamp(uPx*2.4/max(.5,-p.z),10.,260.);}`,
    fragmentShader:`uniform float uNight;void main(){float d=length(gl_PointCoord-.5)*2.,f=smoothstep(1.,.5,d);gl_FragColor=vec4((vec3(1.,.86,.62)*9.*exp(-d*d*90.)+vec3(1.,.70,.36)*.30*exp(-d*5.))*f*uNight,1.);}`});
  const P=new THREE.Points(g,M);P.frustumCulled=false;P.renderOrder=7;scene.add(P);return P;
}
// ---------- dust: specks in a box that travels with the viewer; each one looks itself up in the shadow map, so only those in the sun shine
export function makeDust(scene,n){
  const g=new THREE.BufferGeometry(),a=new Float32Array(n*3);for(let i=0;i<n*3;i++)a[i]=Math.random();g.setAttribute('position',new THREE.BufferAttribute(a,3));
  const M=new THREE.ShaderMaterial({uniforms:{...AIR,uPx:{value:900}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`precision highp sampler2DShadow;uniform sampler2DShadow tS;uniform mat4 uSM;uniform vec3 uLd,uSunC;uniform float uT,uPx,uNight;varying vec3 vC;
void main(){vec3 B=vec3(11.,6.,11.),q=position*B+vec3(sin(uT*.21+position.y*40.)*.25+uT*.035,sin(uT*.17+position.x*50.)*.22-uT*.012,cos(uT*.19+position.z*40.)*.25);vec3 p=mod(q-cameraPosition,B)-B*.5+cameraPosition;vec3 r=p-cameraPosition;float d=length(r);
 vec4 c=uSM*vec4(p,1.);vec3 s=c.xyz/c.w;float v=texture(tS,vec3(s.xy,s.z-.0006)),mu=max(0.,dot(r/d,uLd)),tw=.55+.45*sin(uT*(1.+position.x*2.)+position.z*60.);
 vC=uSunC*v*(1.-smoothstep(.6,1.,uNight))*(.14+1.1*pow(mu,4.))*tw*smoothstep(5.4,3.2,d)*smoothstep(.35,.9,d);float k=uPx*.0046*(.5+position.y)/d;vC*=min(1.,k*k/1.4);gl_Position=v<.02||uNight>.95?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.);gl_PointSize=clamp(k,1.2,5.);}`,fragmentShader:`varying vec3 vC;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vC*smoothstep(.5,.1,d),1.);}`});
  const P=new THREE.Points(g,M);P.frustumCulled=false;P.renderOrder=6;scene.add(P);return P;
}
