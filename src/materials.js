import * as THREE from 'three';
const nd=new Uint8Array(32768);{let k=9;for(let i=0;i<32768;i++){k=k*16807%2147483647;nd[i]=k/2147483647*255;}}const n3=new THREE.Data3DTexture(nd,32,32,32);n3.format=THREE.RedFormat;n3.minFilter=n3.magFilter=THREE.LinearFilter;n3.wrapS=n3.wrapT=n3.wrapR=THREE.RepeatWrapping;n3.unpackAlignment=1;n3.needsUpdate=true;
export const U={uN:{value:n3},uFlood:{value:0},uRefl:{value:null},uRM:{value:new THREE.Matrix4()},uRO:{value:0},uTime:{value:0},uSk:{value:null},uHr:{value:null},uGI:{value:null},uGIk:{value:0}};
const NOISE=`float gB=0.,gM=0.;vec2 gT=vec2(0.);uniform sampler2D uGI;uniform float uGIk;
// light coming up from the ground around p (see bounce.js); h: height above it
vec4 gi(vec2 p,float l){return textureLod(uGI,vec2(p.x,-p.y)/440.+.5,l);}
vec3 giUp(vec3 p,vec3 d,out float h){h=clamp(p.y-gi(p.xz,2.).a,.35,60.);vec2 q=p.xz+d.xz*h*.8;float l=clamp(log2(h*1.5),.5,7.),e=exp2(l)*.43;
 return (gi(q+vec2(e,e*.4),l).rgb+gi(q+vec2(-e*.4,e),l).rgb+gi(q-vec2(e,e*.4),l).rgb+gi(q+vec2(e*.4,-e),l).rgb)*.15+gi(q,min(l+2.,7.5)).rgb*.40;}
varying vec3 vWp;uniform float uFlood;uniform sampler2D uRefl;uniform mat4 uRM;uniform float uRO;
uniform highp sampler3D uN;float wn(vec3 x){return texture(uN,x/32.).r;}
float gW;
`;
// Walking people are posed on the graphics card: feet follow a stance/swing path, knees come from two-bone IK, the longyi hangs on both legs,
// pelvis and shoulders turn against each other, elbows bend. aPh=(phase, amount): 0 stands and shifts weight, 1 walks, -1 sits or prays.
const POSE=`uniform float uTime;
vec2 rt(vec2 v,float a){float c=cos(a),s=sin(a);return vec2(v.x*c+v.y*s,v.y*c-v.x*s);}
void legIK(float ph,float A,vec2 hip,out vec2 kn,out vec2 an,out float fp){
 float u=fract(ph/6.28318+.25),z,l,s;
 if(u<.42){s=u/.42;z=mix(-1.,1.,s*s*(3.-2.*s));l=.055*sin(3.1416*s)+.095*(1.-smoothstep(0.,.55,s));fp=mix(.70,-.26,smoothstep(0.,.9,s));}
 else{s=(u-.42)/.58;z=1.-2.*s;l=.095*smoothstep(.66,1.,s);fp=.70*smoothstep(.66,1.,s)-.26*(1.-smoothstep(0.,.16,s));}
 fp*=min(A,1.);vec2 d=vec2(z*.31*A,.075+l*min(A,1.))-hip;float L=min(length(d),.852);d=normalize(d);
 float a=(L*L+.0043)/(2.*L);kn=hip+d*a+vec2(-d.y,d.x)*sqrt(max(0.,.1849-a*a));an=hip+d*L;}
float legZ(float y,vec2 h,vec2 k,vec2 a){return y>k.y?mix(k.x,h.x,clamp((y-k.y)/(h.y-k.y),0.,1.)):mix(a.x,k.x,clamp((y-a.y)/(k.y-a.y),0.,1.));}
float cloth(vec3 p,vec2 h1,vec2 k1,vec2 a1,vec2 h2,vec2 k2,vec2 a2){float l=legZ(p.y,h1,k1,a1),r=legZ(p.y,h2,k2,a2);
 return smoothstep(.93,.70,p.y)*mix(mix(min(l,r)*1.04,max(l,r)*.92,smoothstep(-.07,.09,p.z)),mix(r,l,smoothstep(-.09,.09,p.x)),.12+.24*smoothstep(-.06,.08,p.z));}
void bend(inout vec3 p,inout vec3 N,vec2 c,float g){vec2 q=rt(vec2(p.z,p.y)-c,g);p.z=q.x+c.x;p.y=q.y+c.y;N.zy=rt(N.zy,g);}
// a bow from the heels: the head bends at the neck, the back rounds, the body folds at the hips until the forehead is on the floor
void kneel(inout vec3 p,inout vec3 N,float b){float y=p.y;bend(p,N,vec2(.01,.725),.42*b*smoothstep(.695,.80,y));bend(p,N,vec2(-.01,.45),.27*b*smoothstep(.36,.54,y));bend(p,N,vec2(-.03,.225),1.40*b*smoothstep(.17,.33,y));}
vec3 turn(vec3 a,vec3 b,vec3 v){vec3 k=cross(a,b);return v+cross(k,v)+cross(k,cross(k,v))/(1.+dot(a,b));}
void pose(inout vec3 P,inout vec3 N){
 float H=aWm>.5?.945:1.,rg=floor(uv.x*16.+.5),lb=floor((1.-uv.y)*4.+.5),rz=aPh.y>2.5?aPh.y-3.:0.,A=aPh.y>2.5?0.:max(aPh.y,0.),A1=min(A,1.),I=1.-A1,sd=aSkin.r*40.+aLon.g*70.,t=uTime;
 float hs=fract(aTop.g*91.7+aLon.g*157.3+aSkin.r*43.);if(rg==10.&&hs<.55){P=vec3(0.,1.,0.);return;}if(rg==11.&&hs<.4){P=vec3(0.,1.2,0.);return;}
 vec3 p=P/H;float br=sin(t*1.45+sd);
 if(aPh.y<-.5){float bw=max(0.,-aPh.y-2.);
  if(aPh.y<-.95&&aPh.y>-1.5){float T=52.+fract(sd*.37)*34.,q=mod(t+sd*7.,T);if(q<13.2)bw=pow(max(0.,sin(3.14159*fract(q/4.4))),.75);}       // some of the seated visitors bow three times
  if(bw>0.){float u=lb==3.?1.:-1.,aw=lb>2.?clamp((uv.x*16.-rg)/.45,0.,1.):0.;vec3 r=p,rn=N;kneel(p,N,bw);p.y=max(p.y,.008);
   if(aw>0.){float h=smoothstep(.12,.92,bw);vec3 m=vec3(u,1.,1.),S=vec3(aWm>.5?.162:.198,.620,-.012)*m,E=vec3(aWm>.5?.185:.206,.406,.090)*m,W=vec3(.015,.485,.215)*m,Z=vec3(0.),a0=normalize(E-S),b0=normalize(W-E),f0=vec3(0.,.987,.160),S1=S,E1=E,W1=W;
    float l1=length(E-S),l2=length(W-E);kneel(S1,Z,bw);kneel(E1,Z,bw);kneel(W1,Z,bw);W1=mix(W1,vec3(.135*u,.024,.515),h);W1.y=max(W1.y,.024);
    vec3 d=W1-S1;float L=min(length(d),(l1+l2)*.995);d=normalize(d);W1=S1+d*L;float x=(l1*l1-l2*l2+L*L)/(2.*L);vec3 q=mix(normalize(E1-S1),normalize(vec3(.75*u,.10,-.55)),h);q=normalize(q-d*dot(q,d));E1=S1+d*x+q*sqrt(max(0.,l1*l1-x*x));E1.y=max(E1.y,.05);
    vec3 a1=normalize(E1-S1),b1=normalize(W1-E1);float k1=smoothstep(-.045,.045,dot(r-E,normalize(a0+b0))),k2=smoothstep(-.022,.022,dot(r-W,normalize(b0+f0))),g=mix(1.62*bw,1.42,h);
    vec3 A=S1+turn(a0,a1,r-S),B=E1+turn(b0,b1,r-E),C=r-W,nA=turn(a0,a1,rn),nB=turn(b0,b1,rn),nC=rn;C.zy=rt(C.zy,g);C.xy=rt(C.xy,-u*h*1.5708);nC.zy=rt(nC.zy,g);nC.xy=rt(nC.xy,-u*h*1.5708);C+=W1;
    vec3 o=mix(mix(A,B,k1),C,k2);o.y=max(o.y,.005);float w=smoothstep(.0,.75,aw);p=mix(p,o,w);N=normalize(mix(N,mix(mix(nA,nB,k1),nC,k2),w));}}
  p.z+=(.010*sin(t*.33+sd)+.004*br)*p.y;p.x+=.006*sin(t*.21+sd*2.)*p.y;P=p*H;return;}
 float S=sin(aPh.x)*A1,C=cos(aPh.x)*A1,bob=-.026*S*S;vec2 h1=vec2(.03*S,.925+bob),h2=vec2(-.03*S,.925+bob),k1,a1,k2,a2;float f1,f2;
 if(lb==1.||lb==2.){float f;vec2 k,a;if(lb==1.)legIK(aPh.x,A,h1,k,a,f);else legIK(aPh.x+3.14159,A,h2,k,a,f);
  float in_=smoothstep(.13,.20,p.y)*.45;p.x=mix(p.x,(lb==1.?.068:-.068),in_);p.z=mix(p.z,-.032,in_);vec2 d=k-a;float sh=atan(d.x,d.y),g=mix(sh,f,smoothstep(.15,.055,p.y));vec2 q=rt(vec2(p.z+.032,p.y-.075),g);p.z=a.x-.032+q.x;p.y=a.y+q.y;N.zy=rt(N.zy,g);P=p*H;return;}
 float sg=lb==3.?1.:-1.;
 if(lb>2.){float aw=clamp((uv.x*16.-rg)/.45,0.,1.);
  float sx=aWm>.5?.162:.199,bag=(sg<0.&&hs>=.55&&abs(aWm)<1.5&&aWm>-.5)?1.:0.,mk=aWm<-.5?.55:1.,sw=-sg*S*mk*mix(1.,.45,bag);
  float fl=.17+.05*sin(t*.5+sd)*I+.13*max(0.,sw)+.05*A1+max(0.,A-1.)*2.2,w=smoothstep(1.150,1.015,p.y)*aw;
  vec2 q=rt(vec2(p.z+.030,p.y-1.081),-fl*w);p.z=mix(p.z,q.x-.030,w);p.y=mix(p.y,1.081+q.y,w);N.zy=rt(N.zy,-fl*w);
  float a=-(.33*sw-.05*A1+.02+.02*sin(t*.43+sd)*I+(sg<0.?rz:0.))*aw;q=rt(vec2(p.z+.012,p.y-1.318),a);p.z=q.x-.012;p.y=1.318+q.y;N.zy=rt(N.zy,a);
  float r=sg*mix(.045,-.06,bag)*aw;q=rt(vec2(p.x-sg*sx,p.y-1.318),r);p.x=sg*sx+q.x;p.y=1.318+q.y;N.xy=rt(N.xy,r);
 }
 if(rg==2.||rg==4.||rg==9.||rg==1.||rg==8.){float ks=1.-smoothstep(.1,.9,(uv.x*16.-rg)/.45);if(p.y<1.02){legIK(aPh.x-.12,A,h1,k1,a1,f1);legIK(aPh.x+3.02,A,h2,k2,a2,f2);
  float c0=cloth(p,h1,k1,a1,h2,k2,a2),e=.03;vec3 g=vec3(cloth(p+vec3(e,0.,0.),h1,k1,a1,h2,k2,a2),cloth(p+vec3(0.,e,0.),h1,k1,a1,h2,k2,a2),cloth(p+vec3(0.,0.,e),h1,k1,a1,h2,k2,a2))-c0;g*=ks/e;c0*=ks;
  float low=smoothstep(.75,.1,p.y)*ks;p.z+=c0-.040*abs(S)*smoothstep(.45,.08,p.y)*smoothstep(.03,-.08,p.z);p.x*=1.-.10*abs(S)*low;p.y+=.018*abs(S)*low;N=normalize(N-vec3(g.x,g.y,g.z/(1.+max(g.z,0.)))*N.z);}}
 float w=smoothstep(.12,.93,p.y),hd=(rg==3.||rg==6.||rg==7.||rg==11.||rg>11.5||(rg<.5&&lb<.5))?smoothstep(1.39,1.47,p.y):0.;
 float yaw=mix(mix(.10*S,-.15*S,smoothstep(.95,1.32,p.y)),(.30*I+.07)*sin(t*.37+sd)*sin(t*.19+sd*1.7),hd)*w;
 p.xz=vec2(p.x*cos(yaw)-p.z*sin(yaw),p.z*cos(yaw)+p.x*sin(yaw));N.xz=vec2(N.x*cos(yaw)-N.z*sin(yaw),N.z*cos(yaw)+N.x*sin(yaw));
 float up=max(0.,p.y-.93),idle=sin(t*.41+sd)*I;p.y+=bob*w+p.x*(.045*C*smoothstep(1.2,.9,p.y)-.030*C*smoothstep(1.1,1.35,p.y)*(1.-hd)+.022*idle)*w;
 p.x+=(-.020*C+.020*idle)*w-.045*up*idle;p.z+=up*(.045*A1+max(0.,A-1.)*.5)+.0045*br*smoothstep(1.0,1.22,p.y)*smoothstep(1.42,1.3,p.y)*sign(p.z)+.020*hd*(.4+.6*A1)*(p.y-1.40)*4.;
 P=p*H;}
`;
export const personDepth=new THREE.MeshDepthMaterial();personDepth.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='attribute vec3 aTop,aLon,aSkin;attribute vec2 aPh;attribute float aWm;\n'+POSE+s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position,nn=vec3(0.,1.,0.);pose(transformed,nn);');};
// Vertex colour carries baked ambient occlusion. Every surface also gets world-space wear, dirt in corners and rain streaks.
// o.grime: streak strength, o.flood: how much the night floodlights reach it, o.mirror: polished terrace marble, o.person: walking figure
const ao=(m,o={})=>{const MC=o.person||o.leaf||o.ground||o.mirror||o.micro===0?null:o.micro??(o.metal?[.0010,26,.16]:[.0011,48,.30]),FL=o.flood||o.ground||o.road?0:o.fill??.34;m.vertexColors=true;m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
 s.vertexShader='varying vec3 vWp;\n'+(o.person?`attribute vec3 aTop,aLon,aSkin;attribute vec2 aPh,uv1;varying vec3 vReg,vOp;varying vec4 vPc;varying vec3 vSk;attribute float aWm;varying float vWm,vLy;
${POSE}`:'')+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
 vec4 wq=vec4(transformed,1.);
 #ifdef USE_INSTANCING
 wq=instanceMatrix*wq;
 #endif
 vWp=(modelMatrix*wq).xyz;`);
 if(o.person)s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 pP=position,objectNormal=vec3(normal);pose(pP,objectNormal);').replace('#include <begin_vertex>',`vec3 transformed=pP;
 {float rg=floor(uv.x*16.+.5),hs=fract(aTop.g*91.7+aLon.g*157.3+aSkin.r*43.);
 vReg=(rg<.5||rg==6.)?aSkin:(rg==1.||rg==8.)?aTop:(rg==2.||rg==9.)?aLon:rg==3.?vec3(.013,.010,.009):rg==4.?vec3(.20,.022,.012):rg==5.?mix(vec3(.70,.62,.48),aLon*1.6+.12,step(.6,hs)*.7):rg==10.?mix(vec3(.30,.03,.03),vec3(.05,.09,.22),step(.78,hs)):rg==11.?mix(vec3(.85,.80,.68),vec3(.85,.42,.05),step(.7,hs)):aSkin;
 vPc=vec4(rg,hs,uv1);vWm=floor(aWm+.5);vLy=floor((aWm-vWm)*10.+.5);vOp=position;vSk=aSkin;}`);
 if(o.leaf)s.vertexShader=s.vertexShader.replace('varying vec3 vWp;','varying vec3 vWp;varying float vLf;uniform float uTime;').replace('#include <begin_vertex>',`#include <begin_vertex>
 {vec3 ip=modelMatrix[3].xyz;
 #ifdef USE_INSTANCING
 ip+=instanceMatrix[3].xyz;
 #endif
 float ph=ip.x*.37+ip.z*.61,g=.55+.45*sin(uTime*.31+ph*.2);transformed+=g*(.022*vec3(sin(uTime*1.7+position.x*2.1+position.y*1.3+ph),.6*sin(uTime*2.3+position.z*2.7+ph),sin(uTime*1.9+position.z*2.3+position.y*1.7+ph))+.007*sin(uTime*vec3(5.1,6.3,5.7)+position.zxy*9.));
 vLf=fract(sin(dot(ip.xz,vec2(12.98,78.2)))*437.5)*.6+fract(sin(dot(floor(position*1.1),vec3(12.98,78.2,39.4)))*437.5)*.4;}`);
 let f=(o.leaf?'varying float vLf;\n':'')+(o.person?'varying vec3 vReg,vOp,vSk;varying vec4 vPc;varying float vWm,vLy;float gR=.78,vA=1.;uniform highp sampler2DArray uSk;uniform sampler2D uHr;\n':'')+NOISE+s.fragmentShader;
 f=f.replace('#include <color_fragment>',`float bao=mix(${o.person?'.50':'.13'},1.,clamp(vColor.r,0.,1.));float wA=wn(vWp*.55),wB=wn(vWp*vec3(3.1,2.3,3.1)),wC=wn(vWp*11.);gW=wA*.5+wB*.35+wC*.15;
 ${o.person?`diffuseColor.rgb=vReg;{float rg=floor(vPc.x+.5),hs=vPc.y;vec2 h=vPc.zw;vec3 p=vOp;vec3 c=vReg;float near=1.-smoothstep(5.,16.,length(vViewPosition));
 float ang=atan(p.x,p.z),au=ang*.15;
 if(rg<.5||rg==6.){float mo=wn(p*vec3(60.)),fi=wn(p*420.);c*=.90+.16*mo+.10*(fi-.5)*near;gR=.52+.12*mo;gB=(fi-.5)*.00022+(wn(p*190.)-.5)*.0002;}
 else if(rg>14.5){c=texture2D(uHr,h).rgb;c*=.86;gR=.10;bao=max(bao,.72);}
 else if(rg>13.5){vA=texture2D(uHr,h).a*1.5;c=vec3(.006);gR=.6;}
 else if(rg>12.5){vec4 q=texture2D(uHr,h);float l=dot(q.rgb,vec3(.3,.6,.1));l=pow(clamp(l*(h.x<.5&&h.y<.5?14.:h.y<.5?6.:4.),0.,2.),.75);vA=q.a*(1.+.35*max(0.,log2(length(fwidth(h))*2048.)));vA=smoothstep(.32-fwidth(vA)*.5,.32+fwidth(vA)*.5+.02,vA);float gy=vLy>.5&&vLy<1.5||vLy>2.5?(vLy>3.5?.5:.14)*smoothstep(.35,.8,wn(vec3(h*vec2(900.,260.),1.))):0.;c=mix(vec3(.0125,.0098,.0085),vec3(.16,.155,.15),gy)*(.30+.95*l);gR=.56;gB=l*.0005;}
 else if(rg>11.5){c=texture(uSk,vec3(h,vLy)).rgb;float l=dot(c,vec3(.3,.6,.1)),fi=wn(p*420.);gB=l*.0007+(fi-.5)*.00010*near;gR=.50+.10*wn(p*60.);float sat=clamp((c.r-c.g)/(c.r+.02)*2.2-1.05,0.,1.);gR-=.12*sat;c*=vReg/vec3(.62,.36,.225);
  if(vWm>.5&&hs>.25&&h.x>.80){float br=.45+.55*smoothstep(.25,.7,wn(vec3(h*vec2(500.,3400.),1.))),d=length((h-vec2(.866,.517-.0448*sign(.517-h.y)))*vec2(1.25,1.))+(wn(vec3(h*900.,3.))-.5)*.006;float m=(1.-smoothstep(.0150,.0235,d))*br;c=mix(c,vec3(.72,.58,.32),m*.55);gR=mix(gR,.95,m);}}
 else if(rg==3.){float s=wn(vec3(p.x*260.,p.y*38.,p.z*150.)),t=wn(vec3(p.x*700.,p.y*60.,p.z*420.));c=vec3(.010,.0075,.0065)*(.7+1.1*s);gR=.34+.25*t;gB=(s+t*.6)*.0009;}
 else{float weave=(sin(p.y*2600.)*sin((p.x+p.z)*2600.))*near;mat3 rt3=mat3(.36,.48,-.80,-.80,.60,0.,.48,.64,.60);vec3 fp=rt3*p,fw=vec3(wn(fp*7.),wn(fp*7.+9.),wn(fp*7.+21.))-.5;float cr=wn(fp*13.+fw*1.6),c2=wn(rt3*fp*29.+fw*3.);
  float fo=sin(p.y*46.+p.x*17.+fw.x*15.+fw.y*7.),fm=smoothstep(.42,.75,wn(fp*5.+4.));gB=cr*.0060+c2*.0011+(rg==2.||rg==9.?0.:fo*fo*fo*.0011*fm);c*=.90+.18*cr;c*=1.+.05*weave;gR=.84;
  if(rg==1.){float f=step(0.,p.z);if(hs<.62){c*=1.-.55*f*(1.-smoothstep(.0008,.0024,abs(p.x-.004)));c*=1.-.22*f*(1.-smoothstep(.001,.002,abs(p.x-.022)));float by=fract((p.y-.02)/.085)-.5;float bt=length(vec2(p.x-.012,by*.085));c=mix(c,vec3(.62,.58,.50),f*(1.-smoothstep(.0050,.0064,bt)));c*=1.-.4*f*(1.-smoothstep(.0008,.002,abs(bt-.0066)));}
   else{float q=fract(p.x*16.)-.5,e=fract(p.y*16.)-.5;c*=1.-.30*(step(abs(q),.05)+step(abs(e),.05));}}
  if(rg==8.){vec2 g=vec2(abs(p.x)>.155?p.z:ang*.13,p.y)*46.;g.x+=.5*mod(floor(g.y),2.);vec2 k=fract(g)-.5;float a5=atan(k.y,k.x),fl=1.-smoothstep(.17,.23,length(k)*(1.+.28*cos(a5*5.)));if(hs>.35)c=mix(c,hs>.7?c*.62:min(c*1.35+.06,vec3(.9)),fl*.55);gR=.62;}
  if(rg==2.){vec2 g=vec2(au,p.y);if(hs<.72){vec2 k=abs(fract(g*(hs<.4?20.:34.))-.5);float l1=1.-smoothstep(.05,.10,k.x),l2=1.-smoothstep(.05,.10,k.y);vec2 j=abs(fract(g*(hs<.4?20.:34.)+.28)-.5);float m1=1.-smoothstep(.02,.05,j.x),m2=1.-smoothstep(.02,.05,j.y);c*=.80+.45*l1+.45*l2;c+=(m1+m2)*vec3(.05,.045,.04);}else{c*=.85+.35*step(.5,fract(au*60.));}gR=.72;}
  if(rg==9.){float bd=p.y*(p.y>.2?1.:1.);if(hs<.52){float zg=abs(fract(au*15.)-.5)*.030+sin(au*188.)*.0035;float b=fract((bd+zg)*9.5),id=floor((bd+zg)*9.5);vec3 k1=c*2.6+.05,k2=mix(c,vec3(.55,.36,.10),.7);c=mix(c,k1,step(.55,b)*step(b,.70));c=mix(c,k2,step(.76,b)*step(b,.81));c=mix(c,vec3(.52,.44,.36),step(.88,b)*step(b,.91));c=mix(c,c*.5,step(.20,b)*step(b,.24));}
   else if(hs<.80){vec2 g=vec2(au,bd)*17.;g.x+=.5*mod(floor(g.y),2.);vec2 k=fract(g)-.5;float a5=atan(k.y,k.x),l=length(k);c=mix(c,vec3(.62,.30,.28)*.7+c*.6,(1.-smoothstep(.22,.27,l*(1.+.25*cos(a5*6.)))));c=mix(c,vec3(.62,.46,.12),1.-smoothstep(.06,.09,l));}
   float hb=(1.-smoothstep(.0,.004,abs(p.y-.165)-.028));if(p.y<.4&&vPc.z<.25&&abs(p.z)<.2)c=mix(c,mix(c*.5,vec3(.50,.34,.10),step(.5,fract(au*42.+p.y*20.))),hb*.75);gR=.55;}
  if(rg==4.){float pl=sin((p.x*.8+p.y*1.0+p.z*.3)*95.+cr*5.);gB+=pl*.0009;c*=.96+.05*pl;}
  if(rg==5.){c*=.88+.14*step(.86,fract(p.y*26.));}
  if(rg==10.){float b=fract(p.y*22.);c=mix(c,vec3(.62,.52,.34),step(.72,b)*step(b,.80));c=mix(c,vec3(.05,.22,.12),step(.86,b)*step(b,.92));vec2 k=abs(fract(vec2(p.z*22.,p.y*11.))-.5);c=mix(c,vec3(.68,.50,.12),step(k.x+k.y,.18));}}
 vA*=smoothstep(.42,.70,length(vViewPosition));diffuseColor.rgb=c;diffuseColor.a=vA;if(vA<.02)discard;}`:`
 ${o.leaf?'diffuseColor.rgb*=mix(vec3(.74,.88,.74),vec3(1.24,1.10,.82),vLf);':''}${o.ground?'{float g1=wn(vWp*.045+3.),g2=wn(vWp*.21),g3=wn(vWp*1.7);diffuseColor.rgb*=mix(vec3(.70,.82,.62),vec3(1.65,1.28,.80),smoothstep(.30,.74,g1*.6+g2*.4))*(.72+.5*g3);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.145,.095),smoothstep(.62,.76,g2*.7+g3*.3)*.75);}':''}${o.road?'{float g1=wn(vWp*vec3(.35,.35,.35)),g3=wn(vWp*19.),g4=wn(vWp*47.);diffuseColor.rgb*=.80+.35*g1+.34*(g3-.5)+.30*(g4-.5);}':''}diffuseColor.rgb*=.80+.42*gW;diffuseColor.rgb*=mix(vec3(.62,.52,.40),vec3(1.),smoothstep(.12,.62,bao));
 float st=smoothstep(.50,.86,wn(vec3(vWp.x*2.6,vWp.y*.22,vWp.z*2.6))*.75+wB*.3);diffuseColor.rgb*=mix(vec3(1.),vec3(.52,.48,.40),st*${(o.grime??.12).toFixed(2)});${o.metal?'{float tn=smoothstep(.46,.78,wA*.45+wB*.35+wC*.2);diffuseColor.rgb*=mix(vec3(1.),vec3(.70,.52,.34),tn*.32)*mix(vec3(.50,.32,.17),vec3(1.),smoothstep(.18,.80,bao));}':''}
 ${MC?`gB=0.;gM=0.;{float md=length(vViewPosition),mf=1.-smoothstep(5.,18.,md);if(mf>0.){vec3 q=vWp*${MC[1].toFixed(1)};float a=wn(q),b=wn(q*3.7+5.),c=wn(q*11.3+9.);gB=(a*.55+b*.30+c*.15*(1.-smoothstep(1.5,4.,md)))*${MC[0].toFixed(5)}*mf;gM=(b*.6+c*.4-.5)*mf;diffuseColor.rgb*=1.+gM*${MC[2].toFixed(2)};}}`:''}
 ${o.mirror?`{vec2 sl=floor(vMapUv*12.);gT=vec2(fract(sin(dot(sl,vec2(12.9,78.2)))*437.5),fract(sin(dot(sl,vec2(39.3,11.1)))*617.3))-.5;}`:''}`}`);
 f=f.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
 roughnessFactor=clamp(roughnessFactor+(gW-.5)*${o.person?'.0':'.38'},.05,1.);${o.person?'roughnessFactor=gR;':MC?'roughnessFactor=clamp(roughnessFactor+gM*.30,.05,1.);':''}`);
 if(o.person)f=f.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {float fd=1.-smoothstep(8.,22.,length(vViewPosition));vec3 sp=-vViewPosition,sx=dFdx(sp),sy=dFdy(sp),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(gB)*r1+dFdy(gB)*r2);normal=normalize(abs(dt)*normal-gr*fd*1.5);}`);
 else if(MC)f=f.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {vec3 sp=-vViewPosition,sx=dFdx(sp),sy=dFdy(sp),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(gB)*r1+dFdy(gB)*r2);normal=normalize(abs(dt)*normal-gr+normal*1e-12);}`);
 f=f.replace('#include <aomap_fragment>',`float bs=mix(.30,1.,bao);
 reflectedLight.indirectDiffuse*=bao*mix(vec3(1.),vec3(1.14,1.,.82),1.-bao);reflectedLight.indirectSpecular*=bao*bs;
 if(uGIk>0.){vec3 bN=inverseTransformDirection(normal,viewMatrix),bR=reflect(normalize(vWp-cameraPosition),bN);float bh;vec3 B=giUp(vWp,bN,bh)*uGIk*mix(.50,.40,bao);
  reflectedLight.indirectDiffuse+=B*(.56-.5*bN.y)*BRDF_Lambert(material.diffuseContribution);reflectedLight.indirectSpecular+=B*RECIPROCAL_PI*material.specularColorBlended*smoothstep(.35,-.75,bR.y)*mix(.8,1.,bao);}
 ${o.person?'if(vPc.x<.5||abs(vPc.x-12.)<.5){reflectedLight.directDiffuse*=vec3(1.06,.98,.95);reflectedLight.indirectDiffuse*=vec3(1.16,1.,.93);}':''}reflectedLight.directDiffuse*=mix(.55,1.,bao);reflectedLight.directSpecular*=bs;
 ${o.flood?`if(uFlood>.01){vec3 wN=inverseTransformDirection(normal,viewMatrix),wV=normalize(cameraPosition-vWp),E=vec3(0.),Sp=vec3(0.);float sh=mix(60.,6.,clamp(roughnessFactor,0.,1.));
  // projectors: a ring aimed up at the stupa, and small ones on the pavement in front of everything else
  float far=length(vWp.xz),an=atan(vWp.z,vWp.x)*16./6.28318;
  if(far<46.)for(int i=0;i<3;i++){float k=(floor(an)+float(i)-.5)*6.28318/16.;float jt=.75+.5*fract(sin(floor(mod(k*16./6.28318+16.,16.)+.5)*12.9)*43.7);vec3 L=vec3(cos(k)*50.,7.,sin(k)*50.)-vWp;float d=length(L);L/=d;float da=(an-k*16./6.28318)/1.5;float w=jt*exp(-da*da*2.2)*min(.60,1500./(d*d+1500.));E+=w*max(0.,dot(wN,L));Sp+=w*pow(max(0.,dot(wN,normalize(L+wV))),sh)*(sh*.10);}
  vec2 g=vWp.xz/11.-.5,c=floor(g);for(int i=0;i<4;i++){vec2 q=c+vec2(float(i&1),float(i>>1));float h=fract(sin(dot(q,vec2(12.9,78.2)))*437.5);vec3 L=vec3((q.x+.3+h*.4)*11.+5.5-3.3,.35,(q.y+.7-h*.4)*11.+5.5-3.3)-vWp;float d=length(L),r=max(0.,1.-dot(L.xz,L.xz)/280.);L/=d;float w=(.35+.9*h)*r*r*62./(d*d+60.);E+=w*max(0.,dot(wN,L)*.9+.1);Sp+=w*pow(max(0.,dot(wN,normalize(L+wV))),sh)*(sh*.10);}
  totalEmissiveRadiance+=diffuseColor.rgb*mix(vec3(1.,.82,.58),vec3(1.,.77,.36),metalnessFactor)*uFlood*${o.flood.toFixed(2)}*(E*mix(1.,.62,metalnessFactor)+Sp*mix(.12,1.25,metalnessFactor))*mix(mix(.25,.08,metalnessFactor),1.,bao)*(.85+.3*wB)*smoothstep(-2.5,.2,vWp.y);}`:''}
 ${FL||o.flood?`if(uFlood>.01){vec3 wF=inverseTransformDirection(normal,viewMatrix);vec3 a=vec3(0.,20.,0.)-vWp;float d2=dot(a,a),rr=length(vWp.xz);vec2 ou=vWp.xz/max(rr,1.);float e=.62*900./(d2+900.)*max(0.,dot(wF,a/sqrt(d2))*.75+.25)*smoothstep(30.,52.,rr);e+=.26*max(0.,dot(wF,normalize(vec3(ou.x*.8,.55,ou.y*.8)))*.7+.3)*smoothstep(44.,58.,rr)*(1.-smoothstep(170.,230.,rr));
  totalEmissiveRadiance+=diffuseColor.rgb*mix(vec3(1.,.80,.55),vec3(1.,.77,.38),metalnessFactor)*uFlood*e*${(o.flood?Math.max(.35,o.flood*.8):FL).toFixed(2)}*mix(1.,.62,metalnessFactor)*mix(.15,1.,bao)*smoothstep(-3.,1.,vWp.y);}`:''}
 ${o.mirror?`{vec4 rp=uRM*vec4(vWp,1.);vec2 ru=rp.xy/rp.w+(vec2(wC,wB)-.5)*.006+gT*vec2(.010,.016);float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.),F=.030+.27*pow(1.-nv,4.);
  vec3 rc=textureLod(uRefl,ru,clamp(roughnessFactor*6.5-.4+gT.x*.8,0.,5.)).rgb;reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,rc*F*mix(.5,1.,bao),uRO*smoothstep(-.5,-.05,vWp.y));}`:''}`);
 if(o.leaf){f=f.replace('#include <alphatest_fragment>',`#ifdef USE_MAP
 {vec2 dx=dFdx(vMapUv)*2048.,dy=dFdy(vMapUv)*2048.;diffuseColor.a*=1.+.30*max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))));}
 #endif
 #include <alphatest_fragment>`)
  .replace('#include <normal_fragment_begin>',`#include <normal_fragment_begin>
 #ifdef DOUBLE_SIDED
 normal*=faceDirection;
 #ifdef USE_NORMALMAP_TANGENTSPACE
 tbn[2]=normal;
 #endif
 #endif`)          // normals already follow the crown, whichever side of a leaf is seen
  .replace('float bs=mix(.30,1.,bao);',`float bs=mix(.30,1.,bao);
 #if NUM_DIR_LIGHTS>0
 {vec3 L=directionalLights[0].direction,V=normalize(vViewPosition);reflectedLight.directSpecular*=.30*bao;reflectedLight.indirectSpecular*=.35*bao;reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.45,1.55,.42)*directionalLights[0].color*.3183*bao*(.40*max(0.,dot(-normal,L)*.8+.2)+.40*pow(max(0.,dot(V,-L)),3.));}
 #endif`);}
 s.fragmentShader=f;};m.customProgramCacheKey=()=>'c15'+JSON.stringify(o);return m;};
// rows of writing cast on the bell and cut in the slabs: the opening lines of homage, repeated
function script(rows,w,h,size){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),T='နမော တဿ ဘဂဝတော အရဟတော သမ္မာသမ္ဗုဒ္ဓဿ ။ ဗုဒ္ဓံ သရဏံ ဂစ္ဆာမိ ။ ဓမ္မံ သရဏံ ဂစ္ဆာမိ ။ သံဃံ သရဏံ ဂစ္ဆာမိ ။ ';g.fillStyle='#000';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.strokeStyle='#777';g.textBaseline='middle';const q=h/rows;g.font=`500 ${Math.min(size,q*.58)}px "Noto Sans Myanmar","Myanmar Text",Padauk,sans-serif`;
  for(let i=0;i<rows;i++){g.fillText(T.repeat(4),-i*137%900,q*(i+.52));g.beginPath();g.moveTo(0,q*i);g.lineTo(w,q*i);g.stroke();}const x=new THREE.CanvasTexture(c);x.wrapS=x.wrapT=THREE.RepeatWrapping;x.anisotropy=8;return x;}
export function makeMaterials(R,manager,mobile){
  const L=new THREE.TextureLoader(manager),an=Math.min(mobile?8:16,R.capabilities.getMaxAnisotropy());
  const t=(f,srgb,k=1,ky=k)=>{const x=L.load('./tex/'+f);x.wrapS=x.wrapT=THREE.RepeatWrapping;x.repeat.set(k,ky);x.anisotropy=an;x.flipY=false;if(srgb)x.colorSpace=THREE.SRGBColorSpace;return x;};
  const S=(o,x)=>ao(new THREE.MeshStandardMaterial(o),x),v2=(a)=>new THREE.Vector2(a,a),D=THREE.DoubleSide;
  const plate=.42,gold=0xffc65a;
  const carvedN=t('carved_n.jpg'),carvedR=t('carved_r.jpg'),carvedC=t('carved_c.jpg',1),fretN=t('fret_n.jpg'),fretC=t('fret_c.webp',1),lat=t('lattice_c.png',1),wn=t('wood_n.jpg',0,.6),wc=t('wood_c.jpg',1,.6),pn=t('plaster_n.jpg',0,.35),pc=t('plaster_c.jpg',1,.22),pr=t('plate_r.jpg',0,1.1),mc=t('mosaic_c.jpg',1,2.6),mn=t('mosaic_n.jpg',0,2.6),gc=t('gilt_c.jpg',1,1.1),gn=t('gilt_n.jpg',0,1.1),gr=t('gilt_r.jpg',0,1.1);
  for(const x of[fretN,fretC]){x.wrapT=THREE.ClampToEdgeWrapping;}
  const col=(c,r=.6,m=0)=>S({color:c,roughness:r,metalness:m});
  U.uHr.value=t('hair_c.png',1);{const n=mobile?1024:1536,q=5,d=new Uint8Array(n*n*4*q),x=new THREE.DataArrayTexture(d,n,n,q);x.colorSpace=THREE.SRGBColorSpace;x.generateMipmaps=true;x.minFilter=THREE.LinearMipmapLinearFilter;x.magFilter=THREE.LinearFilter;x.anisotropy=4;U.uSk.value=x;let c=0;const I=new THREE.ImageLoader(manager);
   for(let i=0;i<q;i++)I.load(`./tex/skin${i}.jpg`,m=>{const e=document.createElement('canvas');e.width=e.height=n;const g=e.getContext('2d',{willReadFrequently:true});g.drawImage(m,0,0,n,n);d.set(g.getImageData(0,0,n,n).data,i*n*n*4);if(++c===q)x.needsUpdate=true;});}
  const M={
    plate:S({color:0xffdc8e,map:t('plate_c.jpg',1,plate),normalMap:t('plate_n.jpg',0,plate),normalScale:v2(.8),roughnessMap:t('plate_r.jpg',0,plate),metalnessMap:null,metalness:1,roughness:1.65},{flood:.42,grime:.2}),
    gold:S({color:0xf2c257,map:gc,normalMap:gn,normalScale:v2(.55),roughnessMap:gr,metalness:1,roughness:.62},{flood:.8,metal:1}),gold2:S({color:0xe9bb50,metalness:1,roughness:.86,normalMap:t('plate_n.jpg',0,1.6),normalScale:v2(.5),roughnessMap:pr},{flood:.6,grime:.35,metal:1}),goldp:S({color:0xe2b04a,map:gc,normalMap:gn,normalScale:v2(.7),roughnessMap:gr,metalness:.95,roughness:.66},{flood:.35,grime:.3,metal:1}),
    carved:S({map:carvedC,color:0xf0d08e,normalMap:carvedN,normalScale:v2(1.2),roughnessMap:carvedR,metalnessMap:carvedR,metalness:.92,roughness:1.25},{flood:.95}),
    carvedw:S({map:carvedC,color:0x7a4a30,normalMap:carvedN,normalScale:v2(1.2),roughness:.75,metalness:.1}),
    fret:S({map:fretC,color:0xe8c682,normalMap:fretN,metalness:.9,roughness:.55,alphaTest:.45,side:D},{flood:.95}),fretw:S({color:0xf4efe4,alphaMap:null,map:null,roughness:.8,side:D}),
    carvedr:S({map:carvedC,color:0xb0603c,normalMap:carvedN,normalScale:v2(1.3),roughness:.55,metalness:.38},{flood:.6}),fretr:S({map:fretC,color:0x8a3f28,normalMap:fretN,metalness:.35,roughness:.6,alphaTest:.45,side:D},{flood:.2}),woodr:S({color:0x5e2417,normalMap:wn,roughness:.6}),
    cream3:S({color:0xcdbb90,map:pc,normalMap:pn,roughness:.8},{grime:.3}),nagag:col(0x127a6c,.35),iron:col(0x14281f,.5),ochre:col(0xb08a4e,.5),plinthg:col(0x5a6670,.7),
    lattice:S({map:lat,metalness:.6,roughness:.5,alphaTest:.45,side:D}),lattb:S({map:lat,color:0xb98a5a,metalness:.35,roughness:.6}),lattw:S({color:0x6b3a22,map:lat,metalness:.1,roughness:.65,side:D}),
    roof:S({color:0xe6ffc8,map:t('roof_c.jpg',1,.5),normalMap:t('roof_n.jpg',0,.5),roughness:.78,metalness:.08}),tin:S({color:0x7d6a5e,normalMap:t('roof_n.jpg',0,.8),roughness:.7},{grime:.7}),
    white:S({color:0xc4beb0,map:pc,normalMap:pn,roughness:.82},{grime:.36,flood:.3}),whiteg:col(0xe9e3d4,.6),pink:S({color:0xcfa891,map:pc,normalMap:pn,roughness:.8},{grime:.4,flood:.3}),pink2:col(0xae9080,.85),cream2:col(0xb9aa84,.85),
    creamy:S({color:0xe2c68c,map:t('plaster_c.jpg',1,.15),normalMap:t('plaster_n.jpg',0,.3),normalScale:v2(.4),roughness:.72},{grime:.22}),cream:S({color:0xeadcb6,map:t('plaster_c.jpg',1,.15),normalMap:t('plaster_n.jpg',0,.3),normalScale:v2(.4),roughness:.72},{grime:.3}),pinkm:col(0xc8545c,.45),tongue:col(0xd9727a,.4),black:col(0x0b0a0a,.2),
    wood:S({map:wc,normalMap:wn,color:0xffffff,roughness:.62}),lacq:S({color:0x5e1a12,map:null,roughness:.5}),redl:S({color:0x7c1b13,roughness:.62}),greenl:S({color:0x0f3a2a,roughness:.62}),greenp:col(0x1f5a48,.7),
    mosaic:S({map:mc,normalMap:mn,normalScale:v2(1.5),metalness:.45,roughness:.42}),
    marble:S({map:t('marble_c.jpg',1,1/7.2),roughnessMap:t('marble_r.jpg',0,1/7.2),color:0xddd8cf,roughness:1.15},{mirror:1,grime:.05,flood:.22}),marble2:S({color:0xbdb8ad,map:t('marble_c.jpg',1,1/7.2),roughnessMap:t('marble_r.jpg',0,1/7.2),roughness:.9}),
    step:S({color:0x858b80,map:pc,roughness:.78}),stepw:S({color:0xbdb9ae,map:pc,roughness:.78}),painting:S({map:t('painting_c.jpg',1),color:0x8d7c66,roughness:.42}),
    grass:S({color:0xffffff,map:t('grass_c.jpg',1,.42),roughness:1},{ground:1,grime:0}),asphalt:S({color:0x64605b,map:pc,normalMap:pn,roughness:.93},{road:1,grime:0}),pave:S({color:0xa39a8e,map:pc,roughness:.9},{road:1}),bark:S({map:t('bark_c.jpg',1),normalMap:t('bark_n.jpg'),normalScale:v2(1.2),color:0xffffff,roughness:.95},{grime:.2,micro:[.0016,34,.3]}),palmbark:S({map:t('palmbark_c.jpg',1),normalMap:t('palmbark_n.jpg'),color:0xffffff,roughness:.92},{grime:.2}),nut:col(0x5c6a2c,.55),
    leaf:S({map:t('foliage_c.webp',1),normalMap:t('foliage_n.jpg'),normalScale:v2(.8),color:0xffffff,alphaTest:.45,alphaToCoverage:!0,side:D,envMapIntensity:.5,roughness:.68},{leaf:1,grime:0,fill:.16}),palmleaf:S({color:0x4a6426,side:D,envMapIntensity:.6,roughness:.48},{leaf:1,grime:0,fill:.16}),palmdry:S({color:0x7d6440,side:D,roughness:.8},{leaf:1,grime:0,fill:.16}),palmcard:S({map:t('palm_c.webp',1),color:0xffffff,alphaTest:.40,alphaToCoverage:!0,side:D,envMapIntensity:.6,roughness:.55},{leaf:1,grime:0,fill:.16}),
    water:S({color:0x23403c,roughness:.12,metalness:.1}),person:S({color:0xffffff,roughness:.78,side:D,alphaToCoverage:true},{person:1,flood:.34}),glass:col(0x26323a,.15,.3),glow:S({color:0xfff0cf,emissive:0xffd08a,emissiveIntensity:1}),glowg:S({color:0x2c8a6a,emissive:0x2fd6a0,emissiveIntensity:0,roughness:.5}),lampw:col(0xf4f0e6,.5),
    bskin:S({emissive:0x7a4a14,emissiveIntensity:.16,color:0xe8bd6c,roughnessMap:gr,normalMap:gn,normalScale:v2(.10),metalness:.72,roughness:.60},{flood:.12,grime:0,micro:[.00012,30,.05]}),brobe:S({emissive:0x5a3808,emissiveIntensity:.14,color:0xd8a848,roughnessMap:gr,normalMap:gn,normalScale:v2(.08),metalness:.92,roughness:.62},{flood:.12,grime:.05,micro:[.0004,26,.08]}),bhair:col(0x15110f,.7),blip:col(0x9c3a2c,.55),
    greenleaf:S({color:0x2f6a34,roughness:.5},{micro:[.0008,60,.3]}),clay:S({color:0x9a5534,roughness:.86},{micro:[.0012,40,.35]}),pane:S({color:0xcfe0dc,roughness:.06,metalness:0,transparent:true,opacity:.22,depthWrite:false},{micro:0,grime:0}),noteg:col(0x6d8a62,.8),noteb:col(0x6a7fa6,.8),noter:col(0xb58a7a,.8),silver:col(0xd4d6d8,.28,1),brass:S({color:0xc08c3a,metalness:1,roughness:.62,roughnessMap:gr,normalMap:gn,normalScale:v2(.12)},{flood:.3,metal:1}),bronze:S({color:0x8a6a3c,metalness:1,roughness:.78,roughnessMap:gr,normalMap:gn,normalScale:v2(.22)},{flood:.3,grime:.45,metal:1}),
    bronzet:S({color:0x8a6a3c,metalness:1,roughness:.62,bumpMap:script(12,2048,768,58),bumpScale:2.2},{flood:.3,grime:.3,metal:1}),slab:S({color:0x8d8270,map:pc,normalMap:pn,roughness:.86},{grime:.4}),slabt:S({color:0x9a8f7c,roughness:.84,bumpMap:script(34,1024,2048,50),bumpScale:-3},{grime:.35}),
    cR:col(0xb3261e),cY:col(0xe6a817),cG:col(0x2c7a3f),cB:col(0x2b5fa0),cP:col(0xc95b93),cW:col(0xf0ece2),cO:col(0xd8641c)};
  M.fretw.map=null;const fa=t('fret_c.webp',0);fa.wrapT=THREE.ClampToEdgeWrapping;
  // white cresting reuses the flame alpha without its gold
  const o0=M.fretw.onBeforeCompile;M.fretw.map=fretC;M.fretw.normalMap=fretN;M.fretw.alphaTest=.45;M.fretw.onBeforeCompile=s=>{o0(s);s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','diffuseColor.a*=texture2D(map,vMapUv).a;');};M.fretw.customProgramCacheKey=()=>'baow4';
  M.grass.color.setRGB(1.35,1.3,1.1);M.wood.color.setRGB(2.1,1.8,1.6);M.leaf.color.setRGB(1.9,1.85,1.7);M.palmcard.color.setRGB(1.35,1.3,1.25);for(const[k,m]of Object.entries(M))m.name=k;return M;
}
