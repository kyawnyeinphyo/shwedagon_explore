// Plan metres (x east, y north); three.js uses z = -y. Each stairway: t metres downhill from the terrace edge, q to the side.
// Obstacles of each gate front in gate metres: k uphill from the front line, a to either side; hw = half width of the front steps.
const FRONT={S:{hw:7,col:[[.6,1.9],[.6,5],[4.4,1.9],[4.4,5]],box:[[-4.1,4.2,6.15,11.65]]},
  E:{hw:3.9,col:[[.6,2.95],[4.4,2.95],[4.4,5.4]],box:[[-3.8,3.7,4.6,9.45],[-5.5,-4.7,3.6,9.4]]},
  // north gate: open pavilion, so its width is a table of [from k, half width]; steps start 1 m inside the gate line (f)
  N:{hw:3.9,f:-1,lim:[[1,5.05],[5.35,8.75],[10,12.45],[19.9,10.05]],col:[[2.4,2.9],[2.4,5.4],[5.7,2.9],[5.7,5.4],[10.3,5.4],[20.2,5.4],[10.3,9.1],[20.2,9.1],[23,5.2],[26.5,5.2]],box:[[-7.1,1.1,4.2,9],[-8.8,-7.8,3.9,9.2]]},
  W:{hw:7,col:[],box:[[-1.3,1.1,2.15,3.45],[1.1,6.3,3.15,11],[-5.2,3.4,8.5,14.1],[-5.6,1.3,7.2,8]]}};
// Pavilions as built in blender/parts.py: half sizes, back line of the altar, walled or open. Their columns, walls and altars are the obstacles.
const PAV={hall:[9,9,5.58,1],tazS:[4.5,4.5,2.475,0],tazM:[8,8,4.4,0],tazL:[12,6.5,3.575,0]};
// Raised court of the elder pagoda (blender/build.py, naungbase): one flight of steps cut into its south side.
const CT={x0:14.2,x1:17.8,d:5.12,n:16,tr:.32,H:3.2,z:6.6};
const CELL=4,key=(i,j)=>(i+512)*1024+j+512;
class Near{                                                     // obstacles by 4 m square, so a test only looks at what is close
  constructor(C,B){this.m=new Map();const put=this.put=(o,x,y,r)=>{for(let i=Math.floor((x-r)/CELL);i<=Math.floor((x+r)/CELL);i++)for(let j=Math.floor((y-r)/CELL);j<=Math.floor((y+r)/CELL);j++){const k=key(i,j);(this.m.get(k)??this.m.set(k,[]).get(k)).push(o);}};
    for(const c of C)put([1,c[0],c[1],(c[2]*1.12+.192)**2],c[0],c[1],c[2]*1.12+.2);for(const b of B)put([0,b[0],b[1],Math.cos(b[2]),Math.sin(b[2]),b[3]+.32,b[4]+.32],b[0],b[1],Math.hypot(b[3]+.32,b[4]+.32));}
  hit(x,y){const l=this.m.get(key(Math.floor(x/CELL),Math.floor(y/CELL)));if(l)for(const o of l){const X=x-o[1],Y=y-o[2];if(o[0]?X*X+Y*Y<o[3]:Math.abs(X*o[3]+Y*o[4])<o[5]&&Math.abs(Y*o[3]-X*o[4])<o[6])return true;}return false;}}
export class Walk{
  constructor(L){this.L=L;this.S=L.stairs.map(s=>({...s,f:FRONT[s.key].f??5.6,dx:Math.sin(s.a),dy:-Math.cos(s.a),nx:Math.cos(s.a),ny:Math.sin(s.a),land:s.bay-s.nst*s.tread,drop:s.nst*s.rise}));this.people=[];
    // two sets of obstacles: closed blocks, for laying out the walkway and the crowd, and the real columns, walls and altars for the visitor
    const C=[...L.circles],at=(p,a,b)=>{const c=Math.cos(p[3]),n=Math.sin(p[3]);return[p[0]+a*c-b*n,p[1]+a*n+b*c];},same=(b,p)=>Math.abs(b[0]-p[0])<.02&&Math.abs(b[1]-p[1])<.02;let B=[...L.boxes];
    for(const k in PAV)for(const p of L.inst[k]??[]){const[a,b,yb,wall]=PAV[k],[sx,sy]=[p[4],p[5]],n=B.length;B=B.filter(q=>!same(q,p));if(B.length===n)continue;const nx=Math.max(2,Math.round(2*a/3.6-.01)),ny=Math.max(2,Math.round(2*b/3.6-.01)),box=(x0,y0,x1,y1)=>B.push([...at(p,(x0+x1)/2*sx,(y0+y1)/2*sy),p[3],(x1-x0)/2*sx,(y1-y0)/2*sy]);
      for(let i=0;i<=nx;i++)for(let j=0;j<=ny;j++)if(!i||i===nx||!j||j===ny)C.push([...at(p,(-a+2*a*i/nx)*.95*sx,(-b+2*b*j/ny)*.95*sy),.30*Math.max(sx,sy)]);
      box(-a*.5,yb-3,a*.5,wall?yb:yb-.2);if(wall){const w=a*.62,h=b*.62;box(-w-.15,-h,-w+.15,h);box(w-.15,-h,w+.15,h);box(-w,h-.15,w,h+.15);}}
    this.shutN=new Near(L.circles,L.boxes);const[x,y,a,b]=this.ct=L.naung,r=(L.boxes.find(q=>same(q,[x,y]))??[0,0,0])[2];this.cr=[Math.cos(r),Math.sin(r),r];B=B.filter(q=>!same(q,[x,y]));this.openN=new Near(C,B);this.shut=false;}
  add(c){for(const n of[this.shutN,this.openN])n.put([1,c[0],c[1],(c[2]*1.12+.192)**2],c[0],c[1],c[2]*1.12+.2);}
  court(x,y){const[X,Y,a,b]=this.ct,[c,s]=this.cr;x-=X;y-=Y;const u=x*c+y*s,v=y*c-x*s;return Math.abs(u)<a+1.2&&Math.abs(v)<b+1.2?[u,v]:null;}
  courtP(u,v){const[X,Y]=this.ct,[c,s]=this.cr;return[X+u*c-v*s,Y+u*s+v*c];}
  courtFree(u,v){const[,,a,b]=this.ct,r=.32,e=v+b;
    if(u>CT.x0&&u<CT.x1&&e<CT.d+.6)return u>CT.x0+r+.1&&u<CT.x1-r-.1;
    if(e<.1+r&&e>-.6-r&&(Math.abs(u-CT.x0+.3)<.44+r||Math.abs(u-CT.x1-.3)<.44+r))return false;
    const o=Math.max(Math.abs(u)-a,Math.abs(v)-b);if(o>.22+r)return true;if(o>-.2-r)return false;
    if(e<CT.d+.2+r&&u>CT.x0-.2-r&&u<CT.x1+.2+r)return false;return Math.max(Math.abs(u),Math.abs(v))>CT.z+r;}
  P(i,t,q){const s=this.S[i];return[s.ox+s.dx*t+s.nx*q,s.oy+s.dy*t+s.ny*q];}
  TS(i,x,y){const s=this.S[i];x-=s.ox;y-=s.oy;return[x*s.dx+y*s.dy,x*s.nx+y*s.ny];}
  which(x,y){for(let i=0;i<this.S.length;i++){const[t,q]=this.TS(i,x,y),s=this.S[i],a=Math.abs(q);if(t>-.5&&t<s.tg+36&&a<(t<s.t1?11.3:t<s.tg+5.7?17:i?16:71))return[i,t,q];}return null;}
  inRect(x,y,m){const R=this.L.rect;for(let i=0;i<4;i++){const a=R[i],b=R[(i+1)%4],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(((x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]))/l>-m)return false;}return true;}
  height(x,y){const w=this.which(x,y);if(!w){const c=this.court(x,y);if(c){const[u,v]=c,[,,a,b]=this.ct,e=v+b;if(Math.abs(u)<a&&Math.abs(v)<b)return u>CT.x0&&u<CT.x1&&e<CT.d?CT.H*Math.ceil(e/CT.tr)/CT.n:CT.H;}return this.floor?.(x,y)??0;}const[i,t,q]=w,s=this.S[i];if(t<=0)return 0;
    if(t<s.t1){const k=Math.floor(t/s.bay),r=t-k*s.bay;return-s.drop*(k+Math.min(1,Math.max(0,(r-s.land)/(s.bay-s.land))));}
    if(t<=s.tg+s.f)return s.zl;return Math.max(s.zs,s.zl-(t-s.tg-s.f)*(s.zl-s.zs)/4.32);}
  free(x,y,ppl=true){const L=this.L,r=.32;
    if(ppl)for(const p of this.people)if((x-p[0])**2+(y-p[1])**2<.3)return false;
    const w=this.which(x,y);if(w){const[i,t,q]=w,s=this.S[i],a=Math.abs(q),g=s.tg;
      if(t<=s.t1){if(a>10.4)return false;const u=((t%s.bay)+s.bay)%s.bay,c=(u-1.867)/3.7333,dc=Math.abs(c-Math.round(c))*3.7333;if(Math.hypot(dc,a-5.2)<.5+r)return false;
        if(a>6.5-r&&a<8.7+r)for(let k=0;k<4;k++){const m=2.2+k*4.3;if(s.key!=='W'&&m+1.7<s.land&&Math.abs(u-m)<1.7+r)return false;}return true;}
      const NF=FRONT[s.key];
      if(NF.lim){const k=g-t;for(const[m,n]of NF.col)if(Math.hypot(k-m,a-n)<.52+r)return false;
        for(const[k0,k1,a0,a1]of NF.box)if(k>k0-r&&k<k1+r&&a>a0-r&&a<a1+r)return false;
        if(k>=1){let m=0;for(const[k0,h]of NF.lim)if(k>=k0)m=h;return a<m-r;}
        return k>-3.4?a<NF.hw-.3:q<8.4-r&&q>-13.6&&k>-19.5-.87*Math.min(q,8);}
      if(t<g+5.7){if(a>16.3)return false;const k=g-t;
        if(k>5.6){if(a>10.1&&a<11.3)return false;if(k<6.7&&a>5.2-r&&a<11.3)return false;for(let m=8.5;m<g-s.t1-1;m+=4)if(Math.hypot(k-m,a-5.2)<.62+r)return false;}
        const F=FRONT[s.key];if(k<=5.6)for(const[m,n]of F.col)if(Math.hypot(k-m,a-n)<.52+r)return false;
        for(const[k0,k1,a0,a1]of F.box)if(k>k0-r&&k<k1+r&&a>a0-r&&a<a1+r)return false;
        if(t>g+5.4-r&&a>F.hw-.4)return false;return k<g-s.t1-.1||a<10.1;}
      if(t<g+10.8)return a<FRONT[s.key].hw-.3;return t<g+(i?21:34)&&a<(i?14:70);}
    if(!this.inRect(x,y,.9))return false;
    for(let i=0;i<this.S.length;i++){const[t,q]=this.TS(i,x,y),k=-t,a=Math.abs(q);if(k>0&&k<13&&a<6){for(const m of[.8,4.6,8.4,11.6])if(Math.hypot(k-m,a-5)<.48+r)return false;if(Math.hypot(k-11.6,a-1.9)<.48+r)return false;}}
    if((this.shut?this.shutN:this.openN).hit(x,y))return false;if(!this.shut){const c=this.court(x,y);if(c&&!this.courtFree(c[0],c[1]))return false;}
    let ins=false;const Q=L.plinth,k=1/1.02;for(let i=0,j=Q.length-1;i<Q.length;j=i++){const[x1,y1]=Q[i],[x2,y2]=Q[j];if((y1>y*k)!==(y2>y*k)&&x*k<(x2-x1)*(y*k-y1)/(y2-y1)+x1)ins=!ins;}return!ins;}
  step(p,dx,dy){if(this.free(p.x+dx,p.y+dy)){p.x+=dx;p.y+=dy;return true;}
    if(!this.free(p.x,p.y)){for(let r=.2;r<6;r+=.2)for(let a=0;a<6.28;a+=.4){const x=p.x+r*Math.cos(a),y=p.y+r*Math.sin(a);if(this.free(x,y)){p.x=x;p.y=y;return true;}}}
    for(const k of[.4,-.4,.8,-.8,1.2,-1.2,1.5,-1.5]){const c=Math.cos(k),s=Math.sin(k),m=Math.max(.25,Math.cos(k)),ex=(dx*c-dy*s)*m,ey=(dx*s+dy*c)*m;if(this.free(p.x+ex,p.y+ey)){p.x+=ex;p.y+=ey;return true;}}return false;}
  clear(a,b){const l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(l/.16);for(let i=0;i<=n;i++)if(!this.free(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))return false;return true;}
  // A* on a 0.8 m grid, used when the straight line between two points is blocked
  route(a,b){if(this.clear(a,b))return[b];const g=.8,K=(i,j)=>(i+2048)*4096+j+2048,B=[Math.round((b[0]-a[0])/g),Math.round((b[1]-a[1])/g)],from=new Map(),cost=new Map([[K(0,0),0]]),shut=new Set(),known=new Map(),Q=[];let hit=null,n=0;
    const mid=(p,q,u,v)=>{for(const w of[.5,.25,.75])if(!this.free(a[0]+(p-u*w)*g,a[1]+(q-v*w)*g))return false;return true;};
    const ok=(p,q)=>{const k=K(p,q);let v=known.get(k);if(v===undefined)known.set(k,v=this.free(a[0]+p*g,a[1]+q*g));return v;},put=(i,j,c)=>{const u=Math.abs(i-B[0]),v=Math.abs(j-B[1]);(Q[Math.round((c+Math.max(u,v)+.414*Math.min(u,v))*2)]??=[]).push([i,j]);};put(0,0,0);from.set(K(0,0),null);
    for(let f=0;f<Q.length&&!hit&&n<250000;f++){const o=Q[f];while(o?.length&&!hit){const[i,j]=o.pop(),k0=K(i,j);if(shut.has(k0))continue;shut.add(k0);if(Math.abs(i-B[0])<3&&Math.abs(j-B[1])<3&&(i===B[0]&&j===B[1]||this.clear([a[0]+i*g,a[1]+j*g],b))){hit=[i,j];break;}
      for(const[u,v]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const p=i+u,q=j+v,k=K(p,q),c=cost.get(k0)+(u&&v?1.414:1);n++;if(shut.has(k)||c>=(cost.get(k)??1e9)||!ok(p,q)||!mid(p,q,u,v))continue;cost.set(k,c);from.set(k,[i,j]);put(p,q,c);}}}
    if(!hit)return[b];const P=[b];for(let c=hit;c;c=from.get(K(c[0],c[1])))P.unshift([a[0]+c[0]*g,a[1]+c[1]*g]);const O=[];let c=a,i=0;while(i<P.length){let j=i;for(let h=4;h;h>>=1)while(j+h<P.length&&this.clear(c,P[j+h]))j+=h;O.push(P[j]);c=P[j];i=j+1;}return O;}
  // centre line of the open walkway around the stupa, clockwise (pagoda kept on the right)
  ring(){const n=240,R=[],Wd=[];for(let i=0;i<n;i++){const a=-i*2*Math.PI/n;let best=0,mid=80,st=null;for(let r=58;r<=104;r+=.4){const ok=this.free(r*Math.cos(a),r*Math.sin(a),false);if(ok&&st===null)st=r;if((!ok||r>103.5)&&st!==null){const sc=Math.min(r-st,9)-Math.abs((r+st)/2-76)*.35;if(sc>best){best=sc;mid=Math.min((st+r)/2,st+5);}st=null;}}R.push(mid);Wd.push(best);}
    let Q=R;const ok=(r,i,m)=>{const a=-i*2*Math.PI/n,x=r*Math.cos(a),y=r*Math.sin(a);for(const[u,v]of[[0,0],[m,0],[-m,0],[0,m],[0,-m]])if(!this.free(x+u,y+v,false))return false;return true;};
    for(let k=0;k<30;k++){Q=Q.map((v,i)=>(Q[(i+n-1)%n]+v*2+Q[(i+1)%n])/4);if(k%3===2)Q=Q.map((v,i)=>{if(ok(v,i,.7))return v;for(let d=.4;d<14;d+=.4){if(ok(v+d,i,.7))return v+d;if(ok(v-d,i,.7))return v-d;}return v;});}
    return Q.map((r,i)=>{const a=-i*2*Math.PI/n;return[r*Math.cos(a),r*Math.sin(a)];});}
}
