// Sound made in the browser, no recordings: small hti bells stirred by the wind on the stupa, and now and then one of the
// great bronze bells struck three times. Each sound is panned and faded by where the visitor stands and looks.
const rnd=(a,b)=>a+Math.random()*(b-a);
// the two great bells hang in pavilions at the north-west and north-east of the terrace (approximate places, metres east/north)
const BELLS=[{x:-55,y:52,f:112},{x:58,y:50,f:94}];
export class Sound{
  constructor(){this.on=true;this.t=0;this.next=0;this.strike=6;this.left=3;this.bell=BELLS[0];}
  start(){                                                      // browsers allow audio only after a click
    if(this.c){if(this.on)this.c.resume();return;}
    const A=window.AudioContext||window.webkitAudioContext;if(!A)return;const c=this.c=new A();
    this.out=c.createGain();this.out.gain.value=1.7;const lim=c.createDynamicsCompressor();this.out.connect(lim).connect(c.destination);
    const n=c.sampleRate*3|0,b=c.createBuffer(2,n,c.sampleRate);for(let k=0;k<2;k++){const d=b.getChannelData(k);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3.2);}
    this.rev=c.createConvolver();this.rev.buffer=b;const w=c.createGain();w.gain.value=.35;this.rev.connect(w).connect(this.out);
    document.addEventListener('visibilitychange',()=>{document.hidden||!this.on?c.suspend():c.resume();});}
  toggle(){this.on=!this.on;if(this.c)this.on?this.c.resume():this.c.suspend();else if(this.on)this.start();}
  // one struck piece of metal: partials [ratio, level, decay seconds]
  ring(f,parts,vol,pan,wet,soft){const c=this.c,t=c.currentTime+.01,g=c.createGain(),p=c.createStereoPanner(),s=c.createGain();g.gain.value=vol;p.pan.value=pan;s.gain.value=wet;g.connect(p);p.connect(this.out);p.connect(s).connect(this.rev);let n=parts.length;
    for(const[r,l,d]of parts){const o=c.createOscillator(),e=c.createGain();o.frequency.value=f*r;e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(l,t+soft);e.gain.exponentialRampToValueAtTime(l*1e-3,t+soft+d);o.connect(e).connect(g);o.start(t);o.stop(t+soft+d+.05);o.onended=()=>{e.disconnect();if(!--n){g.disconnect();p.disconnect();s.disconnect();}};}}
  pan(me,x,y){const dx=x-me.x,dy=y-me.y,D=Math.hypot(dx,dy);return[D,D<1?0:.75*(dx*Math.cos(me.yaw)+dy*Math.sin(me.yaw))/D];}
  update(dt,me){
    if(!this.c||!this.on||this.c.state!=='running')return;this.t+=dt;const t=this.t;
    // wind comes in slow gusts; each gust sets off loose clusters of chimes
    const gust=Math.max(0,.45+.35*Math.sin(t*.23)+.30*Math.sin(t*.071+1.7)+.2*Math.sin(t*.61+.4));
    if(t>this.next){this.next=t+Math.min(5,-Math.log(1-Math.random())/(.35+2.6*gust*gust));const a=rnd(0,6.283),[D,p]=this.pan(me,Math.cos(a)*14,Math.sin(a)*14),f=[2093,2349,2637,3136,3520,3951][Math.random()*6|0]*rnd(.988,1.012);
      this.ring(f,[[1,1,rnd(1.4,2.6)],[2.41,.32,.9],[3.93,.14,.45],[1.004,.45,1.8]],.042*rnd(.35,1)*(.5+.5*gust)/(1+D*D/9000),p,.8,.002);}
    // the great bell: three slow strokes, then a long rest
    if(t>this.strike){const B=this.bell,[D,p]=this.pan(me,B.x,B.y);
      this.ring(B.f,[[.5,.55,13],[1,.8,10],[1.003,.5,10],[1.19,.5,7],[1.5,.25,5],[2,.6,5],[2.01,.3,4.5],[2.67,.22,2.6],[3.01,.18,2],[4.1,.12,1.1],[5.4,.07,.6]],.30*rnd(.85,1)/(1+D*D/16000),p,.7,.006);
      if(--this.left>0)this.strike=t+rnd(4.2,5);else{this.left=3;this.strike=t+rnd(40,85);this.bell=BELLS[Math.random()*2|0];}}
  }
}
