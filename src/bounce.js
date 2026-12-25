import * as THREE from 'three';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {U} from './materials.js';
import {AIR} from './air.js';
// Sunlight thrown back up by the ground. The hill is looked at from above: where the shadow map says the ground is sunlit it
// sends light back in the colour of the marble, grass or road. The mip levels of that picture are the blurring by distance,
// so a ceiling five metres up picks up the light of the ground some five metres around it, and more faintly of what lies further out.
export const HALF=220;
export class Bounce{
  constructor(W,N=512,n=256){
    const d=new Uint8Array(n*n*4);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=(i+.5)/n*2*HALF-HALF,y=(j+.5)/n*2*HALF-HALF,w=W.which(x,y),t=W.inRect(x,y,0),k=(j*n+i)*4;
      d.set(w||t?[168,162,150]:[62,74,34],k);d[k+3]=Math.round((Math.max(-40,w||t?W.height(x,y):-6)+40)*4.6);}
    const g=this.g=new THREE.DataTexture(d,n,n);g.magFilter=g.minFilter=THREE.LinearFilter;g.needsUpdate=true;
    this.rt=new THREE.WebGLRenderTarget(N,N,{type:THREE.HalfFloatType,depthBuffer:false,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});this.lin=new THREE.Vector3();
    this.q=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{tS:AIR.tS,uSM:AIR.uSM,uLd:AIR.uLd,uSunC:AIR.uSunC,tG:{value:g},uDay:{value:1}},depthTest:false,depthWrite:false,vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader:`precision highp sampler2DShadow;uniform sampler2DShadow tS;uniform sampler2D tG;uniform mat4 uSM;uniform vec3 uLd,uSunC;uniform float uDay;varying vec2 vUv;
float vis(vec3 p){vec4 c=uSM*vec4(p,1.);c.xyz/=c.w;vec2 e=abs(c.xy-.5);if(max(e.x,e.y)>.497||c.z>1.)return .7;return texture(tS,vec3(c.xy,c.z-.0012));}
void main(){vec4 g=texture2D(tG,vUv);vec2 p=(vUv*2.-1.)*${HALF.toFixed(1)};float h=g.a*255./4.6-40.,v=0.;for(int i=0;i<4;i++)v+=vis(vec3(p.x+(float(i&1)-.5)*.43,h+.35,-(p.y+(float(i>>1)-.5)*.43)))*.25;
 gl_FragColor=vec4(g.rgb*g.rgb*(uSunC*max(0.,uLd.y)*v+vec3(.80,.92,1.05)*uDay*(.25+.75*v)),h);}`}));
    U.uGI.value=this.rt.texture;}
  update(R,sky){if(!AIR.tS.value)return;this.q.material.uniforms.uDay.value=1-sky.night;const r=R.getRenderTarget();R.setRenderTarget(this.rt);this.q.render(R);R.setRenderTarget(r);U.uGIk.value=1-.85*sky.night;}
}
