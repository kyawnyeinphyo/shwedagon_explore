"""Procedural tileable textures (all generated, no photo content). Run with Blender's bundled python (numpy)."""
import numpy as np, subprocess, math, os, sys
from concurrent.futures import ThreadPoolExecutor
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','tex')
JOBS=[]
def save(name,a,alpha=None):
    a=np.clip(a,0,1)
    if a.ndim==2: a=np.repeat(a[...,None],3,2)
    h,w=a.shape[:2]
    if alpha is not None:
        a=np.dstack([a,np.clip(alpha,0,1)]);fmt='rgba';f=name+'.webp';opt=['-c:v','libwebp','-quality','88']
    else: fmt='rgb24';f=name+'.jpg';opt=['-q:v','3']
    b=(a*255+.5).astype(np.uint8).tobytes()
    def run():
        r=subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',fmt,'-s',f'{w}x{h}','-i','-',*opt,'-frames:v','1','-update','1',os.path.join(OUT,f)],input=b,capture_output=True)
        if r.returncode: # fall back to png when webp is missing
            subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',fmt,'-s',f'{w}x{h}','-i','-','-frames:v','1','-update','1',os.path.join(OUT,name+'.png')],input=b,check=True)
            return name+'.png'
        return f
    JOBS.append(run)
def normal(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return n*.5+.5
def noise(w,h,cells,seed,oct=5,p=.5):
    r=np.random.default_rng(seed);o=np.zeros((h,w));amp=1;tot=0
    for _ in range(oct):
        cy=max(1,round(cells*h/w));g=r.random((cy,cells))
        y=np.arange(h)/h*cy;x=np.arange(w)/w*cells;yi=y.astype(int);xi=x.astype(int);fy=y-yi;fx=x-xi
        fy=(fy*fy*(3-2*fy))[:,None];fx=(fx*fx*(3-2*fx))[None]
        a=g[yi%cy][:,xi%cells];b=g[yi%cy][:,(xi+1)%cells];c=g[(yi+1)%cy][:,xi%cells];d=g[(yi+1)%cy][:,(xi+1)%cells]
        o+=amp*((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy);tot+=amp;amp*=p;cells*=2
    return o/tot
def mix(a,b,t): t=t[...,None];return np.array(a)*(1-t)+np.array(b)*t
class Carve:
    """Height field built by stamping round bumps along strokes: reads as chiselled scrollwork."""
    def __init__(s,w,h,wrap=True,q=1): s.w,s.h,s.wrap,s.q=w*q,h*q,wrap,q;s.z=np.zeros((h*q,w*q))     # q: finer grid for the same drawing
    def dot(s,x,y,r,k=1.):
        k*=min(1,r/14+.35);x*=s.q;y*=s.q;r*=s.q;R=int(r)+2;xs=np.arange(int(x)-R,int(x)+R+1);ys=np.arange(int(y)-R,int(y)+R+1)
        ys=ys[(ys>=0)&(ys<s.h)]
        if not s.wrap: xs=xs[(xs>=0)&(xs<s.w)]
        if len(ys)==0 or len(xs)==0: return
        d=((xs[None]-x)**2+(ys[:,None]-y)**2)/r**2;b=np.sqrt(np.clip(1-d,0,1))*k
        ix=np.ix_(ys,xs%s.w);s.z[ix]=np.maximum(s.z[ix],b)
    def stroke(s,pts,r0,r1,k=1.):
        pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))];n=max(2,int(L[-1]/max(1.2,min(r0,r1)*.3)))
        for u in np.linspace(0,1,n):
            q=u*L[-1];s.dot(np.interp(q,L,pts[:,0]),np.interp(q,L,pts[:,1]),r0+(r1-r0)*u,k)
    def spiral(s,cx,cy,R,a0,turns,sg,r):
        P=[(cx+R*(1-.82*u)*math.cos(a0+sg*u*turns*2*math.pi),cy+R*(1-.82*u)*math.sin(a0+sg*u*turns*2*math.pi)) for u in np.linspace(0,1,46)]
        s.stroke(P,r,r*.55);s.dot(cx,cy,r*1.7)
        for u in np.linspace(.0,.6,7):                     # curling leaves on the outside
            a=a0+sg*u*turns*2*math.pi;q=R*(1-.82*u);l=R*.42*(1-u*.5)
            s.stroke([(cx+(q+l*t)*math.cos(a+sg*.55*t),cy+(q+l*t)*math.sin(a+sg*.55*t)) for t in np.linspace(0,1,6)],r*1.05,r*.3,.9)
def blur(a,r):                                                 # wrapped box blur, three passes
    for _ in range(3):
        for ax in(0,1): c=np.cumsum(np.concatenate([np.take(a,range(-r-1,0),ax),a,np.take(a,range(0,r),ax)],ax),ax);n=a.shape[ax];a=(np.take(c,range(2*r+1,2*r+1+n),ax)-np.take(c,range(0,n),ax))/(2*r+1)
    return a
def carved():
    W,H=1024,512;c=Carve(W,H,q=2)
    for i in range(4):
        x=128+i*256;s=1 if i%2 else -1
        c.stroke([(x-128+t*256,H/2+s*-62*math.sin(t*math.pi)) for t in np.linspace(0,1,20)],19,19)
        c.spiral(x,H/2+s*22,96,-s*math.pi/2,1.6,1,15)
        for k in(-1,1):
            c.stroke([(x+k*110,H/2-s*20),(x+k*96,H/2-s*90),(x+k*50,H/2-s*138)],19,7)
            c.stroke([(x+k*128,H/2+s*10),(x+k*118,H/2+s*80),(x+k*74,H/2+s*142)],19,7)
        c.stroke([(x,H/2-s*96),(x,H/2-s*160)],24,7)
    for y in(34,H-34):
        for i in range(32): c.dot(16+i*32,y,13)
        for q in(-22,22): c.stroke([(0,y+q),(W,y+q)],5,5)
    f=Carve(W,H,q=2);r=np.random.default_rng(61)                # a finer second layer: tendrils, buds and leaves in the gaps
    for i in range(150):
        x,y=r.uniform(0,W),r.uniform(66,H-66);a=r.uniform(0,6.28);sg=r.choice([-1,1]);R=r.uniform(12,21);f.stroke([(x+R*(1-.7*u)*math.cos(a+sg*u*5.2),y+R*(1-.7*u)*math.sin(a+sg*u*5.2)) for u in np.linspace(0,1,14)],3.6,2.2)
        for u in(.0,.22,.45): e=a+sg*u*5.2;q=R*(1-.7*u);f.stroke([(x+(q+R*.7*t)*math.cos(e+sg*.5*t),y+(q+R*.7*t)*math.sin(e+sg*.5*t)) for t in(0,.4,.8,1)],3.8,1.2)
        f.dot(x,y,4.6)
    W*=2;H*=2;yy,xx=np.mgrid[0:H,0:W];z0=c.z;g=noise(W,H,8,3);gr=noise(W,H,96,5,3);mat_=(np.hypot((xx+8*((yy//16)%2))%16-8,yy%16-8)<5.2)*1.      # ring-matted ground between the leaves
    vein=np.clip(1-np.abs(np.gradient(blur(z0,3),axis=1)+np.gradient(blur(z0,3),axis=0))*60,0,1)*(z0>.55);lo=np.maximum(f.z*.42,mat_*.07);z=np.where(z0>.10,z0-.05*vein,lo)
    rec=np.clip(1-z*1.9,0,1);cav=np.clip((blur(z,9)-z)*2.1,0,1);rub=np.clip(noise(W,H,14,62,4)*2.4-1.3,0,1)*(z>.6)
    save('carved_n',normal(blur(z,1)+.035*gr,7))
    save('carved_c',mix([1,.77,.33],[.30,.165,.062],np.clip(rec*.75+cav*.55,0,1))*(.80+.22*g+.14*(gr-.5)*2*.6)[...,None]*(1-.42*cav)[...,None]*(1-rub[...,None]*np.array([.10,.24,.42])))
    save('carved_r',np.dstack([np.clip(1-rec*.75,0,1),np.clip(.27+.5*rec+.16*(g-.5),0,1),np.clip(1-rec*.9,0,1)]))
def fret():
    """Flame cresting (four motifs), alpha cut."""
    W,H=1024,512;c=Carve(W,H,q=2)
    for i in range(4):
        x=128+i*256;tall=i%2==0;top=22 if tall else 150
        c.stroke([(x-128,H-20),(x+128,H-20)],20,20);c.stroke([(x-128,H-62),(x+128,H-62)],9,9)
        for k in(-1,1):
            c.spiral(x+k*56,H-128,40,math.pi/2,1.3,-k,9)
            c.stroke([(x+k*t*70*math.sin(t*2.6)+k*12*(1-t),H-70-(H-70-top)*t) for t in np.linspace(0,1,24)][::-1],5,15)
            for u in(.3,.5,.68):
                y=H-70-(H-70-top)*u
                c.stroke([(x+k*(34*(1.15-u)+a*58*(1.2-u)),y-a*a*60-a*12) for a in np.linspace(0,1,8)],12*(1.3-u),4)
            c.stroke([(x+k*122,H-60),(x+k*118,H-150),(x+k*104,H-205)],13,4)
        c.stroke([(x,H-60),(x,top+(H-top)*.5),(x,top)],17,5);c.dot(x,H-60-(H-60-top)*.42,22)
    W*=2;H*=2;z=c.z;g=noise(W,H,8,8);a=np.clip((z-.06)/.08,0,1)
    rec=np.clip(1-z*1.9,0,1);save('fret_n',normal(blur(z,1)+.03*noise(W,H,96,63,3),7));save('fret_c',mix([1,.76,.31],[.27,.14,.05],rec)*(.82+.3*g[...,None]),a)
def plates():
    N=1024;yy,xx=np.mgrid[0:N,0:N]/N;n=8;r=np.random.default_rng(4)
    row=(yy*n).astype(int);x=xx*n+.5*(row%2);col=x.astype(int)%n;fx=x%1;fy=yy*n%1
    e=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy));seam=np.clip(e/.022,0,1)
    tx=r.normal(0,1,(n,n))[row,col];ty=r.normal(0,1,(n,n))[row,col];b=r.random((n,n))[row,col]
    h=seam*.10+(fx-.5)*tx*.022+(fy-.5)*ty*.022+.05*noise(N,N,10,9,3)
    riv=np.zeros((N,N))
    for cx in(.07,.5,.93):
        for cy in(.07,.93): riv=np.maximum(riv,np.clip(1-((fx-cx)**2+(fy-cy)**2)/.0005,0,1))
    save('plate_n',normal(h+riv*.03,5));g=noise(N,N,6,10)
    save('plate_c',mix([1,.79,.36],[.74,.45,.13],np.clip(1-seam,0,1)*.8)*(.86+.1*b+.16*g)[...,None])
    save('plate_r',np.dstack([.6+.4*seam,np.clip(.19+.10*b+.26*(g-.4)+.35*(1-seam),.08,1),np.ones((N,N))]))
def roof():
    N=1024;yy,xx=np.mgrid[0:N,0:N]/N;f=xx*4%1;rib=np.exp(-((f-.5)/.07)**2);g=noise(N,N,5,12);st=nz(N,N,40,7,13,5,.6)
    lap=((yy*2+.5*(np.floor(xx*2)%2))%1);step=np.clip(lap/.012,0,1)*(1-lap*.35);nail=np.zeros((N,N))      # sheets overlap down the slope and are nailed on the ribs
    for d in(.045,.55): nail=np.maximum(nail,np.clip(1-(((f-.5)/4)**2+((lap-d)/2)**2)/.000022,0,1))
    fine=noise(N,N,150,14,3);save('roof_n',normal(rib*1.1+.09*step+.05*st+.05*nail+.05*fine,9))
    c=mix(mix([.24,.33,.28],[.42,.49,.43],g),[.40,.30,.22],np.clip(st*2.2-1.35,0,1)*.7)*(.72+.5*st[...,None])*(1-.22*np.exp(-((f-.62)/.06)**2))[...,None]
    ru=np.clip(nz(N,N,60,4,15,5,.62)*2.6-1.45,0,1)*np.clip(1.25-lap,0,1)+nail*.6;c=mix(c,[.33,.17,.09],np.clip(ru,0,1)*.62)*(1-.45*np.exp(-lap/.02))[...,None]*(.90+.2*fine)[...,None]
    save('roof_c',c)
def nz(w,h,cx,cy,seed,oct=4,p=.5):                              # stretched noise: cx by cy cells
    r=np.random.default_rng(seed);o=np.zeros((h,w));amp=1;tot=0
    for _ in range(oct):
        g=r.random((cy,cx));y=np.arange(h)/h*cy;x=np.arange(w)/w*cx;yi=y.astype(int);xi=x.astype(int);fy=y-yi;fx=x-xi;fy=(fy*fy*(3-2*fy))[:,None];fx=(fx*fx*(3-2*fx))[None]
        A=g[yi%cy][:,xi%cx];B=g[yi%cy][:,(xi+1)%cx];C=g[(yi+1)%cy][:,xi%cx];D=g[(yi+1)%cy][:,(xi+1)%cx];o+=amp*((A*(1-fx)+B*fx)*(1-fy)+(C*(1-fx)+D*fx)*fy);tot+=amp;amp*=p;cx*=2;cy*=2
    return o/tot
def marble():
    """7.2 m of terrace: worn 0.6 m slabs, each cut from a different block, with a quiet grey-beige diamond lattice."""
    N=2048;yy,xx=np.mgrid[0:N,0:N]/N;S=12;r=np.random.default_rng(5);ix=(xx*S).astype(int);iy=(yy*S).astype(int);b=r.random((S,S))[iy,ix];ox=(r.integers(0,N,(S,S)))[iy,ix];oy=(r.integers(0,N,(S,S)))[iy,ix]
    J,I=np.meshgrid(np.arange(N),np.arange(N));cut=lambda f:f[(I+oy)%N,(J+ox)%N]          # every slab shows its own piece of stone
    n1=noise(N,N,6,14,7,.58);n2=noise(N,N,14,15,6,.6);cl=cut(noise(N,N,9,18,6,.6))
    v1=cut(np.clip(1-np.abs(n1-.5)*46,0,1)*np.clip(n2*3-1.05,0,1));v2=cut(np.clip(1-np.abs(n2-.52)*60,0,1))
    c=mix([.79,.765,.715],[.665,.655,.63],np.clip(cl*1.9-.45,0,1))*(.90+.16*b)[...,None];c*=(1-.34*v1-.12*v2)[...,None]
    X=(xx-.5)*2;Y=(yy-.5)*2;a=np.abs(X);d=np.abs(Y);q=a+d
    m=((np.abs(q-1)<.085)|(q<.17))[...,None]
    st=mix([.50,.445,.385],[.40,.36,.315],np.clip(cl*1.7-.35,0,1))*(.88+.22*b)[...,None]*(1+.30*v1+.1*v2)[...,None];c=np.where(m,st,c)
    e=np.minimum(np.minimum(xx*S%1,1-xx*S%1),np.minimum(yy*S%1,1-yy*S%1));eq=np.minimum(np.abs(np.abs(q-1)-.085),np.abs(q-.17))*N/12;j=np.minimum(np.clip(e/.008,0,1),np.clip(eq/.6,0,1))
    foot=noise(N,N,5,19,5);grime=np.clip(np.exp(-e/.05)*.5*foot,0,1);c*=(1-.18*grime-.10*np.clip(foot*2-.9,0,1))[...,None];c*=(.60+.40*j)[...,None]
    save('marble_c',c);save('marble_r',np.dstack([np.ones((N,N)),np.clip(.20+.42*np.clip(foot*1.6-.35,0,1)+.12*b+.40*(1-j),0,1),np.zeros((N,N))]))
def gilt():
    """Gold leaf over lacquer: overlapping 10 cm leaves, brush marks, rubbed patches."""
    N=1024;yy,xx=np.mgrid[0:N,0:N]/N;w=noise(N,N,9,41,6);f=noise(N,N,64,42,4);r=np.random.default_rng(43);n=8
    u=(xx+(w-.5)*.03)*n;v=(yy+(noise(N,N,9,44,4)-.5)*.03)*n;ix=u.astype(int)%n;iy=v.astype(int)%n;k=r.random((n,n))[iy,ix];e=np.minimum(np.minimum(u%1,1-u%1),np.minimum(v%1,1-v%1));ed=np.clip(e/.05,0,1)
    wr=np.clip(1-np.abs(noise(N,N,20,46,4)-.5)*34,0,1)*np.clip(noise(N,N,8,47,3)*3-1.4,0,1);save('gilt_n',normal(w*1.3+f*.20+ed*.06+k*.05+wr*.10,3.6));g=np.clip(.68+.12*k+.42*(f-.5)+.55*(w-.5)+.12*(1-ed)+.16*wr,0,1);save('gilt_r',np.dstack([np.ones((N,N)),g,np.ones((N,N))]))
    t=np.clip(noise(N,N,6,45,6,.62)*2.6-1.25,0,1);save('gilt_c',mix([1,1,1],[.70,.50,.34],t*.38+.10*(1-ed)+.14*wr)*(.95+.06*k)[...,None])
def plain():
    N=1024;g=noise(N,N,4,20,6);s=noise(N,N,30,21,5,.62);yy,xx=np.mgrid[0:N,0:N]/N
    streak=np.clip(noise(N,N,40,22,2)*1.6-.9,0,1)*g
    ck=np.clip(1-np.abs(noise(N,N,7,25,6,.55)-.5)*150,0,1)*np.clip(noise(N,N,5,26,3)*4-2.2,0,1);chip=np.clip(noise(N,N,26,27,5,.62)*7-4.7,0,1);tr=nz(N,N,9,46,28,3)
    save('plaster_c',mix(mix([1,1,1],[.70,.67,.60],np.clip(g*.5+streak*.6-.12+.12*(s-.5),0,1)),[.52,.47,.40],np.clip(ck*.55+chip*.45,0,1)));save('plaster_n',normal(s*.5+g*.5+tr*.25-ck*.10-chip*.16,2.6))
    pl=xx*6;pi=pl.astype(int)%6;rr0=np.random.default_rng(23);sh=rr0.random(6)[pi];roll=rr0.integers(0,N,6)[pi];g0=nz(N,N,72,3,24,4,.6);J0,I0=np.meshgrid(np.arange(N),np.arange(N));g0=g0[(I0+roll)%N,J0];g1=nz(N,N,170,8,25,2)
    e=np.minimum(pl%1,1-pl%1);but=np.abs(((yy+sh)%1)-.5)*N/2;jn=np.minimum(np.clip(e/.035,0,1),np.clip(but/1.6,0,1));w=np.clip(g0*.75+g1*.35-.05,0,1)
    save('wood_c',mix([.23,.115,.062],[.085,.040,.024],np.clip(w*1.7-.4,0,1))*(.72+.5*sh)[...,None]*(.25+.75*jn)[...,None]);save('wood_n',normal(w*.42+jn*.5+.10*nz(N,N,340,14,29,2),4.0))
    n=16;ix=(xx*n).astype(int);iy=(yy*n).astype(int);r=np.random.default_rng(7);k=r.random((n,n))[iy,ix]
    fx=xx*n%1;fy=yy*n%1;j=np.clip(np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))/.07,0,1)
    q=np.abs(ix%8-3.5)+np.abs(iy%8-3.5);pal=np.array([[.62,.08,.07],[.86,.68,.3],[.05,.42,.30],[.85,.88,.86],[.86,.68,.3]])[np.select([q<1.5,q<2.5,q<4.5,q<6.5],[0,1,2,3],4)]*(.72+.42*k)[...,None]     # mirror glass set in diamonds
    save('mosaic_c',pal*(.35+.65*j)[...,None])
    t1=r.normal(0,1,(n,n))[iy,ix];t2=r.normal(0,1,(n,n))[iy,ix];save('mosaic_n',normal(j*.2+(fx-.5)*t1*.14+(fy-.5)*t2*.14,3))
    # lattice window
    c=Carve(512,512)
    for i in range(4):
        for q in range(4):
            x,y=64+i*128,64+q*128
            c.stroke([(x+52*math.cos(t),y+52*math.sin(t)) for t in np.linspace(0,6.29,40)],7,7)
            for a in range(4): c.stroke([(x,y),(x+64*math.cos(a*1.5708+.785)*1.4,y+64*math.sin(a*1.5708+.785)*1.4)],7,6)
            c.dot(x,y,17)
    save('lattice_c',mix([.95,.72,.30],[.33,.13,.05],np.clip(1-c.z*1.8,0,1)),(c.z>.08).astype(float))
    # ground cover
    G=1024;gb=np.zeros((G,G));rg=np.random.default_rng(64);tone=np.ones((G,G))
    for _ in range(9000):                                       # blades lying every way over dark soil
        x,y,a,L=rg.random()*G,rg.random()*G,rg.random()*6.283,rg.uniform(14,34);h=rg.uniform(.35,1);t=np.linspace(0,1,int(L));px=(x+np.cos(a+t*.6)*t*L).astype(int);py=(y+np.sin(a+t*.6)*t*L).astype(int)
        for w in(0,1): X=(px+w)%G;Y=py%G;m=gb[Y,X]<h*(1-.4*t);gb[Y[m],X[m]]=(h*(1-.4*t))[m];tone[Y[m],X[m]]=h
    g2=noise(N,N,8,31);save('grass_c',mix([.13,.21,.055],[.29,.31,.12],noise(G,G,8,31))*(.62+1.15*gb*tone+.25*noise(G,G,60,32,2))[...,None])
def painting():
    W,H=1024,512;out=np.zeros((H,W,3));r=np.random.default_rng(11)
    for k in range(4):                                             # four framed landscapes with stupas
        w=256;yy,xx=np.mgrid[0:H,0:w];y=yy/H;x=xx/w
        im=mix([.93,.72,.42],[.35,.50,.60],np.clip(1-y*1.5,0,1))
        for lay in range(4):
            hh=.45+.12*lay+.07*np.interp(x,np.linspace(0,1,9),r.random(9));im=np.where((y>hh)[...,None],np.array([[.45,.50,.42],[.27,.38,.22],[.40,.33,.14],[.25,.17,.08]][lay])*(.85+.3*noise(w,H,6,40+k*4+lay)[...,None]),im)
        for _ in range(3):
            cx=r.uniform(.2,.8);b=r.uniform(.6,.72);s=r.uniform(.2,.4);t=(b-y)/s;ww=.13*s/.3*np.clip(1-t,0,1)**1.9+.004
            m=(t>0)&(t<1)&(np.abs(x-cx)<ww);im=np.where(m[...,None],np.array([.93,.72,.25])*(.7+.6*np.clip(.5-(x-cx)/np.maximum(ww,.01)*.5,0,1))[...,None],im)
        e=np.minimum(np.minimum(x,1-x)*w,np.minimum(y,1-y)*H);im=np.where((e<20)[...,None],np.array([.75,.53,.18])*(.55+.5*np.sin(np.clip(e/20,0,1)*3.14))[...,None],im)
        out[:,k*w:(k+1)*w]=im
    save('painting_c',out)
def foliage():
    """Leaf atlas (rain-tree sprig, mango whorl, bodhi leaves, dense spray) with matching normals; bark and palm trunk; palm frond."""
    S=1024;r=np.random.default_rng(71);yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
    def tile(): return [np.zeros((S,S,3),np.float32)+np.array([.20,.27,.10],np.float32),np.zeros((S,S),np.float32),np.zeros((S,S,2),np.float32)]
    W=dict(oval=lambda u:.26*np.sqrt(np.clip(u*(1-u)*4,0,1)),lance=lambda u:.135*np.clip(np.sin(np.clip(u,0,1)**.8*math.pi),0,1)**.8)
    W['heart']=lambda u:np.maximum(.46*np.clip(np.sin(np.clip((u+.04)/.86,0,1)**.55*math.pi),0,1)**.75,.012*(u<.985))
    def leaf(T,x,y,a,L,kind,c,vein=9):
        R=int(L)+3;x0,x1,y0,y1=max(0,int(x)-R),min(S,int(x)+R),max(0,int(y)-R),min(S,int(y)+R)
        if x1<=x0 or y1<=y0: return
        X=xx[y0:y1,x0:x1]-x;Y=yy[y0:y1,x0:x1]-y;ca,sa=math.cos(a),math.sin(a);u=(X*ca+Y*sa)/L;v=(-X*sa+Y*ca)/L;v=v+.10*r.normal()*u*u;w=W[kind](u);cov=np.clip((w-np.abs(v))*L+.5,0,1)*(u>-.03)*(u<1);b=np.abs(v)/np.maximum(w,1e-3)
        ve=np.clip(1-np.abs(((u-np.abs(v)*.75)*vein)%1-.5)*9,0,1)*(b<.9);rib=np.clip(1.4-np.abs(v)*L/1.3,0,1);sh=(.80+.20*u+.13*np.sign(v)-.16*b**3+.10*ve)[...,None]*np.array(c)+rib[...,None]*np.array([.12,.13,.06]);tx,ty=r.normal(0,.34,2);n=np.sign(v)*(.30-.18*b)+ty;q=tx+.45*(u-.5)+.10*ve
        k=cov[...,None];T[0][y0:y1,x0:x1]=T[0][y0:y1,x0:x1]*(1-k)+sh*k;T[1][y0:y1,x0:x1]=np.maximum(T[1][y0:y1,x0:x1],cov);T[2][y0:y1,x0:x1]=T[2][y0:y1,x0:x1]*(1-k)+np.dstack([q*ca-n*sa,q*sa+n*ca])*k
    def stem(T,P,w0,w1,c=(.27,.22,.12)):
        P=np.array(P);n=int(np.hypot(*(P[1:]-P[:-1]).T).sum()/2)+2
        for t in np.linspace(0,1,n):
            f=t*(len(P)-1.0001);i=int(f);p=P[i]*(1-f+i)+P[i+1]*(f-i);w=w0+(w1-w0)*t;R=int(w)+2;a,b=int(p[0]),int(p[1]);s=(slice(max(0,b-R),min(S,b+R+1)),slice(max(0,a-R),min(S,a+R+1)));k=np.clip(w-np.hypot(xx[s]-p[0],yy[s]-p[1])+.5,0,1);T[0][s]=T[0][s]*(1-k[...,None])+np.array(c)*k[...,None];T[1][s]=np.maximum(T[1][s],k)
    def tone(base,sp=.22):
        c=np.array(base)*r.uniform(1-sp,1+sp);k=r.random()
        return c*np.array([1.25,1.12,.80]) if k<.16 else c*np.array([1.75,1.25,.62]) if k<.185 else c
    A=tile();B=tile();C=tile();D=tile();up=-math.pi/2
    stem(A,[(512,1023),(505,700),(520,330),(512,120)],5,2)      # rain tree: feathered leaflets on side stalks
    for i in range(9):
        t=i/8;y=930-690*t;x=512+8*math.sin(t*5)
        for s in(-1,1):
            L=430*(1-.62*t)*r.uniform(.85,1.08);a=up+s*(1.02-.35*t+r.normal(0,.06));bend=-s*.35;P=[(x+math.cos(a+bend*q)*L*q,y+math.sin(a+bend*q)*L*q) for q in np.linspace(0,1,9)];stem(A,P,2.4,1.2)
            for j in range(10):
                q=.13+.87*j/9;p=(x+math.cos(a+bend*q)*L*q,y+math.sin(a+bend*q)*L*q)
                for e in(-1,1): leaf(A,*p,a+bend*q+e*r.uniform(.85,1.15),r.uniform(56,74)*(1-.25*abs(q-.55)),'oval',tone([.235,.325,.115]),7)
    stem(B,[(512,1023),(520,760),(505,470),(512,330)],8,4)      # mango: long leaves in a whorl, the older ones lower down
    for i in range(24):
        t=i/23;y=850-520*t;s=1 if i%2 else -1;leaf(B,512+4*math.sin(t*4),y,up+s*(1.75-1.45*t+r.normal(0,.16)),r.uniform(330,440)*(1-.12*t),'lance',tone([.195,.285,.105] if t<.8 else [.30,.33,.13]),16)
    stem(C,[(512,1023),(500,720),(530,520),(515,380)],7,3)      # bodhi: hanging hearts with a long drip tip
    for i in range(15):
        t=i/14;y=940-560*t;x=512+18*math.sin(t*6);s=1 if i%2 else -1;a=up+s*(1.25-.25*t+r.normal(0,.15));l=r.uniform(95,150);p=(x+math.cos(a)*l,y+math.sin(a)*l);stem(C,[(x,y),p],2.6,1.8,(.42,.42,.20));leaf(C,*p,a+s*r.uniform(.1,.55),r.uniform(235,320),'heart',tone([.215,.325,.125]),10)
    for i in range(15):                                         # dense spray for trees further off
        a=up+(i/14-.5)*2.9;R=r.uniform(330,560);e=(512+math.cos(a)*R*.92,760+math.sin(a)*R*1.15);c=(512+math.cos(a)*R*.35,860+math.sin(a)*R*.5);stem(D,[(512,1015),c,e],4,1.6)
        for j in range(17):
            q=.22+.78*j/16;p=[(1-q)**2*o+2*q*(1-q)*m+q*q*n for o,m,n in zip((512,1015),c,e)];leaf(D,*p,a+(1 if j%2 else -1)*r.uniform(.5,1.25),r.uniform(82,125),'lance' if (i+j)%3 else 'oval',tone([.205,.295,.108],.30),6)
    def fill(T):                                                # leaf colour runs on under the clear parts, so edges do not turn pale from afar
        k=T[1][...,None];c=T[0]*k;q=k.copy()
        for w in(4,16,48): cb=np.dstack([blur(c[...,j],w) for j in range(3)]);qb=blur(q[...,0],w)[...,None];m=q<.02;c=np.where(m,cb,c);q=np.where(m,qb,q)
        return np.where(k>.5,T[0],np.where(q>1e-3,c/np.maximum(q,1e-3),T[0]))
    J=lambda f:np.concatenate([np.concatenate([f(A),f(B)],1),np.concatenate([f(C),f(D)],1)],0);col=J(fill);al=J(lambda t:t[1]);n=J(lambda t:t[2]);n=np.dstack([n[...,0],-n[...,1],np.ones((2*S,2*S))]);n/=np.linalg.norm(n,axis=2,keepdims=True);save('foliage_c',col,al);save('foliage_n',n[::2,::2]*.5+.5)
    N=1024;yn,xn=np.mgrid[0:N,0:N]/N;wob=nz(N,N,5,5,81,4)*.55;f=noise(N,N,11,82,5,.6);ph=(xn*9+wob*2.6);cell=nz(N,N,18,5,83,4,.6);ridge=np.abs(((ph+.9*cell)%1)-.5)*2;crack=np.clip(1-ridge*2.3,0,1)*np.clip(cell*2.2-.35,0,1);cross=np.clip(1-np.abs(nz(N,N,9,30,84,3)-.5)*18,0,1)*.45
    h=ridge*.55+f*.45-crack*.55-cross*.28;mo=np.clip(noise(N,N,5,85,5)*3-1.75,0,1);c=mix([.42,.365,.30],[.155,.12,.09],np.clip(crack+cross*.6+.55*(1-f)-.28,0,1));c=mix(c,[.50,.52,.42],mo*.45)*(.80+.4*f)[...,None];save('bark_c',c);save('bark_n',normal(blur(h,1),7))
    P=512;yp,xp=np.mgrid[0:P,0:P]/P;rg=(yp*9+.10*np.sin(xp*6.283*2)+.08*noise(P,P,6,86))%1;f=nz(P,P,60,10,87,4);g=noise(P,P,8,88);save('palmbark_c',mix([.47,.43,.37],[.20,.17,.14],np.clip(np.exp(-rg/.10)+.5*(1-f)-.15,0,1))*(.75+.45*g)[...,None]);save('palmbark_n',normal(rg*.35+f*.25,6))
    H,Wd=512,1024;ys,xs=np.mgrid[0:H,0:Wd].astype(float);r=np.random.default_rng(72);col=np.zeros((H,Wd,3))+np.array([.19,.27,.10]);al=np.zeros((H,Wd))      # one frond seen flat, for palms further off
    for i in range(74):
        for k in(-1,1):
            x0=20+i*13.2+r.uniform(-3,3);L=232*r.uniform(.86,1.02);d=(ys-H/2)*k;t=d/L;xc=x0+70*t+28*t*t;w=6.4*np.clip(1-t,0,1)**.7*np.clip(t*9+.45,0,1);cv=np.clip(w-np.abs(xs-xc)+.5,0,1)*(d>=0)*(t<1);cc=np.array([.215,.305,.115])*r.uniform(.72,1.25);m=cv>0;col[m]=(cc*(.86+.22*(xs>xc)+.18*(np.abs(xs-xc)<1.1))[...,None])[m];al=np.maximum(al,cv)
    m=np.abs(ys-H/2)<4.5;col[m]=[.40,.40,.20];al[m&(xs<1010)]=1;save('palm_c',col,al)
for f in(carved,fret,plates,roof,marble,gilt,plain,painting,foliage):
    if not sys.argv[1:] or f.__name__ in sys.argv[1:]: f()            # names on the command line rebuild only those
with ThreadPoolExecutor(6) as x: print(list(x.map(lambda j:j(),JOBS)))
