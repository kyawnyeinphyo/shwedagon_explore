import {CATS,HISTORY,srcs} from './places.js';
// The plan of the hill, drawn on a canvas from the surveyed OpenStreetMap outlines and the same placements the 3D scene uses.
const poly=(g,P,close=true)=>{g.beginPath();P.forEach((p,i)=>i?g.lineTo(p[0],-p[1]):g.moveTo(p[0],-p[1]));if(close)g.closePath();};
function base(g,L,s){                                            // g is already scaled: 1 unit = 1 metre, y down = south
  const I=L.inst,px=1/s;g.lineJoin='round';g.fillStyle='#26301f';g.fillRect(-600,-600,1200,1200);
  g.strokeStyle='#4a463c';g.lineCap='round';for(const[w,q]of L.plan.road){g.lineWidth=w;poly(g,q,false);g.stroke();}
  g.fillStyle='#2f5f6b';for(const q of L.plan.water){poly(g,q);g.fill();}
  g.fillStyle='#3a3a30';for(const[k,q]of L.plan.bld)if(!k){poly(g,q);g.fill();}
  poly(g,L.rect);g.fillStyle='#d8d0c0';g.fill();g.strokeStyle='#8a7a5a';g.lineWidth=1.2;g.stroke();
  for(const t of L.stairs){const dx=Math.sin(t.a),dy=-Math.cos(t.a),nx=Math.cos(t.a),ny=Math.sin(t.a),P=(u,q)=>[t.ox+dx*u+nx*q,t.oy+dy*u+ny*q],e=t.tg+4;poly(g,[P(-13,-6),P(0,-6),P(0,-11),P(e,-11),P(e,11),P(0,11),P(0,6),P(-13,6)]);g.fillStyle='#7d2c20';g.fill();g.strokeStyle='#e0b45a';g.lineWidth=.5;g.stroke();
    poly(g,[P(-12,-4),P(e,-4),P(e,4),P(-12,4)]);g.fillStyle='#b8a888';g.fill();g.strokeStyle='#7a6a50';g.lineWidth=.35;for(let u=2;u<t.t1;u+=2.8){const a=P(u,-4),b=P(u,4);g.beginPath();g.moveTo(a[0],-a[1]);g.lineTo(b[0],-b[1]);g.stroke();}}
  poly(g,L.rites.aung);g.fillStyle='#e8c98a';g.fill();g.strokeStyle='#a8803a';g.lineWidth=.4;g.stroke();
  g.strokeStyle='#5a4020';g.lineWidth=.3;for(const[k,q]of L.plan.bld)if(k){const r=Math.hypot(q[0][0],q[0][1]);poly(g,q);g.fillStyle=r<58?'#d9a53c':'#a86a34';g.fill();g.stroke();}
  // the stupa: plinth, three terraces, octagons, rings
  poly(g,L.plinth);g.fillStyle='#e9d9b8';g.fill();g.strokeStyle='#b08a4a';g.lineWidth=.6;g.stroke();
  const c=['#c98f22','#d9a02c','#e4ae38','#edbc48'];[1.06,.94,.83,.72].forEach((k,i)=>{poly(g,L.plinth.map(p=>[p[0]*k*.82,p[1]*k*.82]));g.fillStyle=c[i];g.fill();g.strokeStyle='#8a5f12';g.lineWidth=.35;g.stroke();});
  for(const[r,f]of[[27,'#f1c556'],[21.5,'#f5cf66'],[16,'#f9da7c'],[9,'#fde598'],[4.4,'#fff0b8'],[1.6,'#fffbe6']]){g.beginPath();g.arc(0,0,r,0,7);g.fillStyle=f;g.fill();g.strokeStyle='#a8781c';g.lineWidth=.3;g.stroke();}
  const dot=(x,y,r,f,st='#6a4a14')=>{g.beginPath();g.arc(x,-y,r,0,7);g.fillStyle=f;g.fill();g.strokeStyle=st;g.lineWidth=.25;g.stroke();};
  for(const n of['zedi','zediw','shrine'])for(const p of I[n]){const r=n==='shrine'?1.7*p[4]:1.55*p[4];dot(p[0],p[1],Math.min(r,11),n==='zediw'?'#f4f0e4':'#f0be48');if(r>.9)dot(p[0],p[1],Math.min(r,11)*.45,'#fff0b0');}
  for(const p of I.hall){g.save();g.translate(p[0],-p[1]);g.rotate(-p[3]);g.fillStyle='#8c2f1f';g.fillRect(-7,-7,14,14);g.fillStyle='#e6b448';g.fillRect(-4.2,-4.2,8.4,8.4);g.strokeStyle='#5a1a10';g.lineWidth=.4;g.strokeRect(-7,-7,14,14);g.restore();}
  for(const k of['foot','well']){const p=I[k][0];g.save();g.translate(p[0],-p[1]);g.rotate(-p[3]);g.fillStyle='#8c2f1f';g.fillRect(-2.7,-2.7,5.4,5.4);g.fillStyle=k==='well'?'#5fb4c4':'#e6b448';g.fillRect(-1.2,-1.2,2.4,2.4);g.restore();}
  for(const p of I.bodhi){dot(p[0],p[1],3.4,'#4f8a3c','#2c5020');dot(p[0],p[1],1.1,'#7a5a34');}
  for(const p of L.rites.posts)dot(p.x,p.y,1.4,'#ff9f5a','#7a3a10');const r=L.rites.replica;dot(r[0],r[1],3,'#f5cf66');dot(r[0],r[1],1,'#fffbe6');
}
const COL=Object.fromEntries(CATS.map(c=>[c[0],c[2]]));
export class Plan{
  constructor(L,places,o){this.L=L;this.P=places;this.o=o;this.v={x:0,y:20,s:3};this.off=new Set();this.sel=null;const c=this.pre=document.createElement('canvas');c.width=c.height=1200;const g=c.getContext('2d');g.scale(2.4,2.4);g.translate(250,250);base(g,L,2.4);
    const el=this.el=document.querySelector('#map');el.innerHTML=`<div class="mh"><b>ရွှေတိဂုံစေတီတော် မြေပုံ</b><div class="tabs"><button data-t="places" class="on">နေရာများ</button><button data-t="hist">သမိုင်း</button></div><button class="x" aria-label="ပိတ်ရန်">✕</button></div><div class="mb"><canvas aria-label="ကုန်းတော်မြေပုံ"></canvas><div class="side"></div></div>`;
    this.cv=el.querySelector('canvas');this.side=el.querySelector('.side');el.querySelector('.x').onclick=()=>this.close();el.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{el.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x===b));b.dataset.t==='hist'?this.history():this.list();});
    this.mini=document.querySelector('#mini');this.mini.onclick=()=>this.open();this.input();this.list();}
  get shown(){return this.el.classList.contains('show');}
  open(id){this.el.classList.add('show');this.size();this.fit();if(id)this.pick(this.P.find(p=>p.id===id));this.draw();this.el.querySelector('.x').focus();}
  close(){this.el.classList.remove('show');}
  size(){const r=this.cv.getBoundingClientRect(),d=Math.min(2,devicePixelRatio);this.cv.width=r.width*d;this.cv.height=r.height*d;this.d=d;this.w=r.width;this.h=r.height;}
  fit(){this.v={x:-3,y:33,s:Math.min(this.w/300,this.h/340)};}
  input(){const c=this.cv,T=new Map();let moved=0;
    c.addEventListener('pointerdown',e=>{c.setPointerCapture(e.pointerId);T.set(e.pointerId,[e.offsetX,e.offsetY]);moved=0;});
    c.addEventListener('pointermove',e=>{const p=T.get(e.pointerId);if(!p){c.style.cursor=this.hit(e.offsetX,e.offsetY)?'pointer':'grab';return;}const q=[e.offsetX,e.offsetY];if(T.size===2){const o=[...T].find(([k])=>k!==e.pointerId)[1],a=Math.hypot(p[0]-o[0],p[1]-o[1]),b=Math.hypot(q[0]-o[0],q[1]-o[1]);this.zoom(b/a,(q[0]+o[0])/2,(q[1]+o[1])/2);}else{this.v.x-=(q[0]-p[0])/this.v.s;this.v.y+=(q[1]-p[1])/this.v.s;}moved+=Math.abs(q[0]-p[0])+Math.abs(q[1]-p[1]);T.set(e.pointerId,q);this.draw();});
    const up=e=>{T.delete(e.pointerId);if(e.type==='pointerup'&&moved<6){const p=this.hit(e.offsetX,e.offsetY);if(p)this.pick(p);}};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
    c.addEventListener('wheel',e=>{e.preventDefault();this.zoom(Math.exp(-e.deltaY*.0015),e.offsetX,e.offsetY);this.draw();},{passive:false});addEventListener('resize',()=>{if(this.shown){this.size();this.draw();}});}
  zoom(k,x,y){const v=this.v,s=Math.max(.9,Math.min(16,v.s*k)),wx=v.x+(x-this.w/2)/v.s,wy=v.y-(y-this.h/2)/v.s;v.s=s;v.x=wx-(x-this.w/2)/s;v.y=wy+(y-this.h/2)/s;}
  sc(p){const v=this.v;return[(p.x-v.x)*v.s+this.w/2,(v.y-p.y)*v.s+this.h/2];}
  hit(x,y){let b=null,d=15;for(const p of this.P){if(this.off.has(p.c))continue;const q=this.sc(p),e=Math.hypot(q[0]-x,q[1]-y);if(e<d){d=e;b=p;}}return b;}
  draw(){if(!this.shown)return;const g=this.cv.getContext('2d'),v=this.v,d=this.d;g.setTransform(1,0,0,1,0,0);g.fillStyle='#26301f';g.fillRect(0,0,this.cv.width,this.cv.height);g.setTransform(v.s*d,0,0,v.s*d,(this.w/2-v.x*v.s)*d,(this.h/2+v.y*v.s)*d);base(g,this.L,v.s);
    g.setTransform(d,0,0,d,0,0);g.textAlign='center';g.textBaseline='middle';const F='"Noto Sans Myanmar","Myanmar Text",Padauk,sans-serif',boxes=[];
    const pr={main:0,hist:1,post:2,gate:3,image:4,tree:5},vis=this.P.filter(p=>!this.off.has(p.c)).sort((a,b)=>(b===this.sel)-(a===this.sel)||pr[a.c]-pr[b.c]);
    for(const p of vis){const[x,y]=this.sc(p);if(x<-20||y<-20||x>this.w+20||y>this.h+20)continue;boxes.push([x-9,y-9,x+9,y+9]);}
    for(const p of[...vis].reverse()){const[x,y]=this.sc(p),r=p===this.sel?10:7;g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=COL[p.c];g.fill();g.lineWidth=p===this.sel?3:1.5;g.strokeStyle=p===this.sel?'#fff':'#1a1207';g.stroke();}
    g.font='500 12px '+F;for(const p of vis){const[x,y]=this.sc(p);let n=p.c==='post'?p.n.replace(' ဂြိုဟ်တိုင်',''):p.n.replace(/ \(.*\)/,'');if(p!==this.sel&&(p.c==='tree'&&v.s<5||p.c==='image'&&v.s<3.2))continue;const w=g.measureText(n).width+8;
      for(const[ox,oy]of[[0,19],[0,-19],[w/2+11,0],[-w/2-11,0]]){const b=[x+ox-w/2,y+oy-9,x+ox+w/2,y+oy+9];if(p!==this.sel&&(b[0]<2||b[2]>this.w-2||boxes.some(o=>b[0]<o[2]&&b[2]>o[0]&&b[1]<o[3]&&b[3]>o[1])))continue;boxes.push(b);g.fillStyle='rgba(18,12,6,.80)';g.beginPath();g.roundRect(b[0],b[1],w,18,4);g.fill();g.fillStyle='#fff3d8';g.fillText(n,x+ox,y+oy+1);break;}}
    this.you(g,...this.sc(this.o.me),11);
    // north arrow and scale
    const X=this.w-34,Y=44;g.fillStyle='rgba(18,12,6,.8)';g.beginPath();g.arc(X,Y,24,0,7);g.fill();g.fillStyle='#e9bf62';g.beginPath();g.moveTo(X,Y-18);g.lineTo(X+6,Y+3);g.lineTo(X,Y-1);g.lineTo(X-6,Y+3);g.fill();g.fillStyle='#fff3d8';g.fillText('မြောက်',X,Y+13);
    const m=[10,20,50,100].find(k=>k*v.s>70)??100,L=m*v.s;g.fillStyle='rgba(18,12,6,.8)';g.beginPath();g.roundRect(12,this.h-40,L+20,30,6);g.fill();g.strokeStyle='#fff3d8';g.lineWidth=2;g.beginPath();g.moveTo(22,this.h-22);g.lineTo(22,this.h-17);g.lineTo(22+L,this.h-17);g.lineTo(22+L,this.h-22);g.stroke();g.fillStyle='#fff3d8';g.fillText(this.o.my(m)+' မီတာ',22+L/2,this.h-28);}
  you(g,x,y,r){g.save();g.translate(x,y);g.rotate(-this.o.me.yaw);g.beginPath();g.moveTo(0,-r);g.lineTo(r*.7,r*.75);g.lineTo(0,r*.35);g.lineTo(-r*.7,r*.75);g.closePath();g.fillStyle='#3fa9ff';g.fill();g.lineWidth=2;g.strokeStyle='#fff';g.stroke();g.restore();}
  tick(){const c=this.mini,n=c.width,g=c.getContext('2d'),m=this.o.me,s=1.25*n/150;g.setTransform(1,0,0,1,0,0);g.fillStyle='#26301f';g.fillRect(0,0,n,n);g.drawImage(this.pre,0,0,1200,1200,n/2-(m.x+250)*s,n/2-(250-m.y)*s,500*s,500*s);
    for(const p of this.P){if(p.c==='image'||p.c==='tree')continue;const x=n/2+(p.x-m.x)*s,y=n/2-(p.y-m.y)*s;if(x<0||y<0||x>n||y>n)continue;g.beginPath();g.arc(x,y,n*.022,0,7);g.fillStyle=COL[p.c];g.fill();g.strokeStyle='#1a1207';g.lineWidth=1;g.stroke();}
    this.you(g,n/2,n/2,n*.06);if(this.shown)this.draw();}
  list(){const s=this.side;s.innerHTML='';for(const[k,n,c]of CATS){const d=document.createElement('section'),h=document.createElement('label');h.innerHTML=`<input type="checkbox" ${this.off.has(k)?'':'checked'}><i style="background:${c}"></i><b>${n}</b>`;h.firstChild.onchange=e=>{e.target.checked?this.off.delete(k):this.off.add(k);this.draw();};d.append(h);
      for(const p of this.P.filter(p=>p.c===k)){const b=document.createElement('button');b.textContent=p.n;b.onclick=()=>{this.pick(p);this.v.x=p.x;this.v.y=p.y;this.v.s=Math.max(this.v.s,3.4);this.draw();};d.append(b);}s.append(d);}}
  history(){this.side.innerHTML='<ol class="tl">'+HISTORY.map(([y,t,s])=>`<li><b>${y}</b><span>${t} ${srcs(s).map(([n,u],i)=>`<a href="${u}" target="_blank" rel="noopener" title="${n}">[${this.o.my(i+1)}]</a>`).join('')}</span></li>`).join('')+'</ol>';}
  pick(p){this.sel=p;const s=this.side;this.el.querySelectorAll('.tabs button').forEach((b,i)=>b.classList.toggle('on',!i));s.innerHTML='';s.append(this.card(p,true));s.scrollTop=0;this.draw();}
  card(p,go){const d=document.createElement('div');d.className='card';d.innerHTML=`<h2>${p.n}</h2><p>${p.t}</p><p class="s">ရင်းမြစ်: ${srcs(p.s).map(([n,u])=>`<a href="${u}" target="_blank" rel="noopener">${n}</a>`).join('၊ ')}</p>`;
    if(go){const r=document.createElement('div');r.className='r';for(const[t,f]of[['ချက်ချင်းသွားရန်',()=>this.o.visit(p)],['လမ်းလျှောက်သွားရန်',()=>this.o.walk(p)],['စာရင်းသို့',()=>{this.sel=null;this.list();this.draw();return true;}]]){const b=document.createElement('button');b.textContent=t;b.onclick=()=>{if(!f())this.close();};r.append(b);}d.append(r);}return d;}
}
