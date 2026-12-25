import * as THREE from 'three';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {AIR,Beams,airPars,hazeGLSL} from './air.js';
const vs='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const lin='uniform sampler2D tD;uniform vec2 uNF,uP;uniform mat4 uPI;varying vec2 vUv;float dz(vec2 u){float d=texture2D(tD,u).r*2.-1.;return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x));}vec3 pos(vec2 u){float z=dz(u);return vec3((u*2.-1.)*uP*z,-z);}';
// Ambient occlusion from the depth buffer alone, at half size: darkens where feet, columns, steps and mouldings meet.
export class Occlusion extends Pass{
  constructor(cam,n,steps){super();this.cam=cam;this.beams=new Beams(lin,steps);const U={...AIR,uPx:{value:new THREE.Vector2()}};this.U=U;
    this.rt=new THREE.WebGLRenderTarget(4,4,{depthBuffer:false});
    this.a=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:U,vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:lin.replace('uniform mat4 uPI;','')+`uniform vec2 uPx;
void main(){vec3 p=pos(vUv);if(p.z<-140.){gl_FragColor=vec4(1.);return;}
 vec2 e=uPx;vec3 r=pos(vUv+vec2(e.x,0.))-p,l=p-pos(vUv-vec2(e.x,0.)),t=pos(vUv+vec2(0.,e.y))-p,b=p-pos(vUv-vec2(0.,e.y));
 vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
 float an=6.2831*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))),R=mix(.55,1.6,smoothstep(4.,45.,-p.z)),o=0.;
 for(int i=0;i<${n};i++){float k=(float(i)+.5)/float(${n}),a=an+float(i)*2.39996;vec2 q=vUv+vec2(cos(a),sin(a))*k*R/(uP*-p.z)*.5;
  vec3 v=pos(clamp(q,0.,1.))-p;float d=length(v);o+=max(0.,dot(v,n)/(d+1e-4)-.10)*(1.-smoothstep(R*.6,R*1.5,d));}
 gl_FragColor=vec4(clamp(1.-o*2.1/float(${n}),0.,1.));}`}));
    this.b=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{...U,tC:{value:null},tA:{value:this.rt.texture},tB:{value:this.beams.rt.texture}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:lin.replace('uniform mat4 uPI;','')+airPars+hazeGLSL+`uniform vec2 uPx;uniform sampler2D tC,tA,tB;
void main(){vec4 c=texture2D(tC,vUv);float z=dz(vUv),s=0.,w=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 u=vUv+(vec2(x,y)+.5)*uPx;float k=1./(.02+abs(dz(u)-z)/z*6.);s+=texture2D(tA,u).r*k;w+=k;}
 float a=s/w;float L=dot(c.rgb,vec3(.3,.6,.1));a=mix(a,1.,smoothstep(.9,2.5,L)*.8);a=mix(a,1.,smoothstep(90.,140.,z));c.rgb*=mix(vec3(1.),mix(vec3(.10,.075,.06),vec3(1.),a),.92);
 vec3 r=ray(vUv),o=uCam[3].xyz;float rl=length(r);vec3 d=r/rl,h=hazeCol(d);if(z<1500.){float T=hazeT(o,d,z*rl);c.rgb=mix(h,c.rgb,T);}else c.rgb=mix(c.rgb,h,(1.-uNight*.5)*.25*exp(-max(0.,d.y)*13.));
 vec3 b=vec3(0.);w=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 u=vUv+(vec2(x,y)+.5)*uPx*2.;float k=1./(.03+abs(dz(u)-z)/z*3.);b+=texture2D(tB,u).rgb*k;w+=k;}c.rgb+=b/w;gl_FragColor=c;}`}));}
  setSize(w,h){this.rt.setSize(Math.max(1,w>>1),Math.max(1,h>>1));this.U.uPx.value.set(2/w,2/h);this.beams.setSize(w,h);}
  render(R,wb,rb){const c=this.cam,t=Math.tan(c.fov*Math.PI/360);this.U.tD.value=rb.depthTexture;this.U.uNF.value.set(c.near,c.far);this.U.uP.value.set(t*c.aspect,t);
    this.U.uCam.value.copy(c.matrixWorld);R.setRenderTarget(this.rt);this.a.render(R);this.beams.render(R);this.b.material.uniforms.tC.value=rb.texture;if(this.metering)this.metering.draw(R,rb.texture);R.setRenderTarget(this.renderToScreen?null:wb);this.b.render(R);}
}
// Lens, the last step, drawn at the full resolution of the screen whatever size the picture was rendered at: a sharp cubic resize,
// contrast-adaptive sharpening that leaves already hard edges alone, slight corner fall-off and fine grain.
export const Lens={uniforms:{tDiffuse:{value:null},uS:{value:0},uSharp:{value:.75}},vertexShader:vs,fragmentShader:`uniform sampler2D tDiffuse;uniform float uS,uSharp;varying vec2 vUv;
vec3 cubic(vec2 uv,vec2 z){vec2 p=uv*z-.5,f=fract(p),c=floor(p)+.5;vec2 a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),d=f*(.5+f*(2.-1.5*f)),e=f*f*(-.5+.5*f),m=b+d,o=(c+d/m)/z,l=(c-1.)/z,r=(c+2.)/z;
 vec3 s=texture2D(tDiffuse,o).rgb*m.x*m.y+texture2D(tDiffuse,vec2(o.x,l.y)).rgb*m.x*a.y+texture2D(tDiffuse,vec2(l.x,o.y)).rgb*a.x*m.y+texture2D(tDiffuse,vec2(r.x,o.y)).rgb*e.x*m.y+texture2D(tDiffuse,vec2(o.x,r.y)).rgb*m.x*e.y;return s/(m.x*m.y+m.x*a.y+a.x*m.y+e.x*m.y+m.x*e.y);}
void main(){vec2 z=vec2(textureSize(tDiffuse,0)),x=1./z;vec3 c=clamp(cubic(vUv,z),0.,1.),n=texture2D(tDiffuse,vUv+vec2(0.,x.y)).rgb,s=texture2D(tDiffuse,vUv-vec2(0.,x.y)).rgb,e=texture2D(tDiffuse,vUv+vec2(x.x,0.)).rgb,w=texture2D(tDiffuse,vUv-vec2(x.x,0.)).rgb;
 vec3 lo=min(c,min(min(n,s),min(e,w))),hi=max(c,max(max(n,s),max(e,w)));vec3 k=sqrt(clamp(min(lo,1.-hi)/max(hi,vec3(1e-3)),0.,1.))*(-1./mix(8.,5.,uSharp));c=clamp((c+(n+s+e+w)*k)/(1.+4.*k),0.,1.);
 vec2 d=vUv-.5;c*=1.-.34*dot(d,d);float g=fract(sin(dot(gl_FragCoord.xy+uS,vec2(12.9898,78.233)))*43758.5453)-.5;c+=g*.012*(1.-.6*dot(c,vec3(.33)));gl_FragColor=vec4(c,1.);}`};
// Exposure meter: how bright the picture is before tone mapping, read back a few frames later. The eye opens under a roof and closes in the sun.
export class Meter{
  constructor(){this.v=null;this.busy=false;this.rt=new THREE.WebGLRenderTarget(16,12,{type:THREE.HalfFloatType,depthBuffer:false});this.b=new Uint16Array(16*12*4);
    this.q=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{tC:{value:null}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:`uniform sampler2D tC;varying vec2 vUv;
void main(){float s=0.;for(int i=0;i<36;i++){vec2 u=vUv+(vec2(float(i%6),float(i/6))-2.5)/6./vec2(16.,12.);s+=log2(clamp(dot(texture2D(tC,u).rgb,vec3(.2126,.7152,.0722)),.0005,4.));}gl_FragColor=vec4(s/36.);}`}));}
  draw(R,t){this.q.material.uniforms.tC.value=t;const o=R.getRenderTarget();R.setRenderTarget(this.rt);this.q.render(R);R.setRenderTarget(o);}
  sum(){let s=0,w=0;for(let j=0;j<12;j++)for(let i=0;i<16;i++){const k=1.2-Math.hypot((i-7.5)/8,(j-5.5)/6)*.6;s+=THREE.DataUtils.fromHalfFloat(this.b[(j*16+i)*4])*k;w+=k;}return this.v=s/w;}
  read(R){if(this.busy)return;this.busy=true;R.readRenderTargetPixelsAsync(this.rt,0,0,16,12,this.b).then(()=>{this.sum();this.busy=false;},()=>{this.busy=false;});}
  now(R){R.readRenderTargetPixels(this.rt,0,0,16,12,this.b);return this.sum();}
}
