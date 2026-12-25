import * as THREE from 'three';
const LAT=16.79835*Math.PI/180,LON=96.14955;
export function yangonNow(){const d=new Date(Date.now()+6.5*36e5);return d.getUTCHours()+d.getUTCMinutes()/60+d.getUTCSeconds()/3600;}
export function sunDir(h){                                      // solar position for today's date at Yangon clock hour h
  const now=new Date(),doy=(Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate())-Date.UTC(now.getUTCFullYear(),0,0))/864e5;
  const B=2*Math.PI*(doy-81)/364,eot=9.87*Math.sin(2*B)-7.53*Math.cos(B)-1.5*Math.sin(B),dec=23.45*Math.PI/180*Math.sin(B);
  const ha=((h-6.5)+LON/15+eot/60-12)*15*Math.PI/180,al=Math.asin(Math.sin(LAT)*Math.sin(dec)+Math.cos(LAT)*Math.cos(dec)*Math.cos(ha));
  const e=-Math.cos(dec)*Math.sin(ha),n=Math.sin(dec)*Math.cos(LAT)-Math.cos(dec)*Math.sin(LAT)*Math.cos(ha);return new THREE.Vector3(e,Math.sin(al),-n).normalize();
}
// The moon is always shown full: it stands opposite the sun, rises over the eastern hills at dusk and keeps low enough to be seen while walking.
export function moonDir(d){const v=new THREE.Vector3(-d.x,0,-d.z);if(v.lengthSq()<1e-4)v.set(0,0,1);v.normalize();const e=.13+.62*Math.max(0,-d.y);return v.multiplyScalar(Math.sqrt(1-e*e)).setY(e);}
const frag=`uniform vec3 uSun,uMoon;uniform float uNight,uEnv,uT;varying vec3 vD;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
// disc of the moon: dark seas, bright rays and small craters; q runs from -1 to 1 across it
float seas(vec2 q){float s=0.;s+=smoothstep(.36,.16,length((q-vec2(-.30,.36))*vec2(1.,1.15)));s+=smoothstep(.27,.12,length(q-vec2(.20,.36)));s+=smoothstep(.27,.12,length(q-vec2(.36,.10)));s+=smoothstep(.17,.08,length((q-vec2(.70,.24))*vec2(1.3,1.)));s+=smoothstep(.50,.20,length((q-vec2(-.55,.02))*vec2(1.25,.85)));s+=smoothstep(.24,.10,length(q-vec2(-.18,-.34)));s+=smoothstep(.20,.09,length(q-vec2(.56,-.14)));return min(s,1.);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){vec3 d=normalize(vD);float y=max(d.y,0.),el=uSun.y,day=smoothstep(-.10,.22,el),low=exp(-pow((el-.02)/.13,2.));
 vec3 zen=mix(vec3(.0022,.0030,.0068),vec3(.060,.180,.50),day),hor=mix(vec3(.0105,.0095,.0105),vec3(.60,.73,.86),day);
 float az=max(dot(normalize(vec3(d.x,0.001,d.z)),normalize(vec3(uSun.x,0.,uSun.z))),0.);
 hor=mix(hor,vec3(1.08,.60,.30),low*(.35+.65*az));zen=mix(zen,vec3(.20,.22,.42),low*.55);
 vec3 c=mix(hor,zen,pow(smoothstep(-.03,1.,d.y),.62));float sd=max(dot(d,uSun),0.);vec3 sc=mix(vec3(1.,.93,.80),vec3(1.,.48,.16),low);
 c+=sc*(pow(sd,8.)*.16+pow(sd,90.)*.5)*smoothstep(-.12,.02,el);
 if(uEnv<.5)c+=sc*smoothstep(.99985,.99994,sd)*30.*smoothstep(-.02,.0,el);
 vec3 mr=normalize(cross(vec3(0.,1.,0.),uMoon)),mu=cross(uMoon,mr);float ma=acos(clamp(dot(d,uMoon),-1.,1.)),mk=0.;
 if(uNight>.0){vec2 q=vec2(dot(d,mr),dot(d,mu))/.034;float r=length(q);mk=uEnv<.5?smoothstep(1.,.965,r)*step(0.,dot(d,uMoon)):0.;
  c+=uNight*vec3(.62,.70,.86)*(.060*exp(-ma/.050)+.020*exp(-ma/.20)+uEnv*.55*exp(-pow(ma/.10,2.)));
  if(mk>0.){float w=seas(q+(vec2(fb(q*3.+4.),fb(q*3.+9.))-.5)*.30),e=fb(q*5.+20.),t=length(q-vec2(-.10,-.70)),y=smoothstep(.62,.0,t)*(.45+.55*fb(vec2(atan(q.y+.70,q.x+.10)*4.,2.)));vec3 m=mix(vec3(1.,.965,.89),vec3(.40,.41,.44),w*.86)*(.76+.42*e)+.16*y;
   m*=1.-.16*smoothstep(.6,1.,r);m*=mix(vec3(1.,.80,.56),vec3(1.),smoothstep(.10,.36,uMoon.y));c=mix(c,m*.78,mk*smoothstep(.15,.75,uNight));}}
 if(d.y>.0){vec2 p=d.xz/(d.y+.16)*1.25;float f=fb(p+uT*.004+vec2(3.1,7.7)),k=smoothstep(.56,.70,f+(fb(p*5.+uT*.006)-.5)*.13)*smoothstep(.0,.16,d.y);float sh=fb(p+uSun.xz*.22+uT*.004+vec2(3.1,7.7));
  vec3 cl=mix(vec3(.95,.95,.96),vec3(1.25,.60,.34),low)*mix(.006,1.,day)*(1.20-.72*smoothstep(.46,.80,sh));cl+=uNight*(vec3(.0055,.0045,.0035)+vec3(.50,.55,.64)*(.16*exp(-ma/.07)+.030*exp(-ma/.35))*(1.25-.8*smoothstep(.46,.80,sh)));c=mix(c,cl,k*.85*smoothstep(.0,.22,d.y));
  if(uEnv<.5){vec3 q=floor(d*300.),qf=fract(d*300.)-.5;float s=fract(sin(dot(q,vec3(12.98,78.23,37.7)))*43758.5);c+=vec3(.9,.93,1.)*step(.9978,s)*smoothstep(.34,.05,length(qf))*(.3+fract(s*9e3))*uNight*(1.-k)*(1.-mk)*smoothstep(.02,.16,ma)*smoothstep(.02,.3,d.y)*.28;}}
 if(uEnv>.5){vec3 g=mix(vec3(.014,.011,.007),vec3(.40,.37,.31),day);g=mix(g,vec3(.42,.29,.19),low*.7);c=mix(c,g,smoothstep(.01,-.12,d.y));
  // floodlights around the terrace, seen by the gold as warm sources near and below the horizon
  float a=atan(d.z,d.x),b=pow(.5+.5*cos(a*8.),5.);c+=uNight*vec3(1.,.75,.43)*(b*3.2*exp(-pow((d.y+.22)/.16,2.))+.22*exp(-pow((d.y+.1)/.34,2.)));}
 gl_FragColor=vec4(c,1.);if(uEnv<.5){
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }}`;
export class Sky{
  constructor(scene,R){this.scene=scene;this.pm=new THREE.PMREMGenerator(R);const mk=e=>{const m=new THREE.ShaderMaterial({uniforms:{uSun:{value:new THREE.Vector3(0,1,0)},uMoon:{value:new THREE.Vector3(0,1,0)},uNight:{value:0},uEnv:{value:e},uT:{value:0}},vertexShader:'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',fragmentShader:frag,side:THREE.BackSide,depthWrite:false,fog:false});const o=new THREE.Mesh(new THREE.SphereGeometry(10,64,48),m);o.frustumCulled=false;o.renderOrder=-10;return o;};
    this.sky=mk(0);scene.add(this.sky);this.es=new THREE.Scene();this.env=mk(1);this.es.add(this.env);
    this.sun=new THREE.DirectionalLight(0xffffff,3);this.sun.castShadow=true;this.sun.shadow.mapSize.set(4096,4096);const c=this.sun.shadow.camera;c.left=c.bottom=-105;c.right=c.top=105;c.near=10;c.far=620;this.sun.shadow.bias=-.0004;this.sun.shadow.normalBias=.06;this.sun.shadow.autoUpdate=false;scene.add(this.sun,this.sun.target);scene.fog=new THREE.FogExp2(0xffffff,.0011);this.last=new THREE.Vector3();this.d=new THREE.Vector3();}
  set(h){const d=sunDir(h),md=this.md=moonDir(d);this.h=h;this.d.copy(d);const el=d.y,ss=THREE.MathUtils.smoothstep,day=ss(el,-.10,.22),low=Math.exp(-(((el-.02)/.13)**2)),night=this.night=1-ss(el,-.10,.03);
    for(const o of[this.sky,this.env]){o.material.uniforms.uSun.value.copy(d);o.material.uniforms.uMoon.value.copy(md);o.material.uniforms.uNight.value=night;}
    const moon=el<-.03;this.ld=moon?new THREE.Vector3(md.x,Math.max(md.y,.34),md.z).normalize():d.clone();if(!moon&&this.ld.y<.045){this.ld.y=.045;this.ld.normalize();}
    this.sun.color.setRGB(1,.94-.33*low,.84-.50*low);if(moon)this.sun.color.setRGB(.6,.72,1);this.sun.intensity=moon?.42*night:6.0*ss(el,-.03,.16)+.25*low;
    this.scene.fog.color.setRGB(.012+.61*day,.011+.749*day,.012+.888*day).lerp(new THREE.Color(1.0,.52,.26),low*.45);this.scene.fog.density=0;   // the haze is added after rendering, see air.js
    this.low=low;
    if(this.rt)this.rt.dispose();this.rt=this.pm.fromScene(this.es,0,.1,100);this.scene.environment=this.rt.texture;this.scene.environmentIntensity=.62+.45*night;this.dirty=true;}
  follow(p){if(this.dirty||this.last.distanceToSquared(p)>64){this.last.copy(p);const t=this.sun.target.position.copy(p);t.y=Math.max(0,p.y);this.sun.position.copy(t).addScaledVector(this.ld,320);this.sun.shadow.needsUpdate=true;this.dirty=false;}}
}
