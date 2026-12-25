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
    def __init__(s,w,h,wrap=True): s.w,s.h,s.wrap=w,h,wrap;s.z=np.zeros((h,w))
    def dot(s,x,y,r,k=1.):
        R=int(r)+2;xs=np.arange(int(x)-R,int(x)+R+1);ys=np.arange(int(y)-R,int(y)+R+1)
        ys=ys[(ys>=0)&(ys<s.h)]
        if not s.wrap: xs=xs[(xs>=0)&(xs<s.w)]
        if len(ys)==0 or len(xs)==0: return
        d=((xs[None]-x)**2+(ys[:,None]-y)**2)/r**2;b=np.sqrt(np.clip(1-d,0,1))*k*min(1,r/14+.35)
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
def carved():
    W,H=1024,512;c=Carve(W,H)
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
    z=c.z;g=noise(W,H,8,3)
    rec=np.clip(1-z*2.2,0,1)
    save('carved_n',normal(z+.03*noise(W,H,64,5,2),9))
    save('carved_c',mix([1,.77,.33],[.22,.115,.045],rec)*(.82+.3*g[...,None]))
    save('carved_r',np.dstack([np.clip(1-rec*.75,0,1),np.clip(.27+.5*rec+.16*(g-.5),0,1),np.clip(1-rec*.9,0,1)]))
def fret():
    """Flame cresting (four motifs), alpha cut."""
    W,H=1024,512;c=Carve(W,H)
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
    z=c.z;g=noise(W,H,8,8);a=(z>.10).astype(float)
    rec=np.clip(1-z*1.9,0,1);save('fret_n',normal(z,8));save('fret_c',mix([1,.76,.31],[.27,.14,.05],rec)*(.82+.3*g[...,None]),a)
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
    N=512;xx=np.mgrid[0:N,0:N][1]/N;f=xx*4%1;rib=np.exp(-((f-.5)/.07)**2);g=noise(N,N,5,12);st=noise(N,N,24,13,3)
    save('roof_n',normal(rib*.55+.03*st,6))
    c=mix(mix([.24,.33,.28],[.42,.49,.43],g),[.40,.30,.22],np.clip(st*2.2-1.35,0,1)*.7)*(.72+.5*st[...,None])*(1-.22*np.exp(-((f-.62)/.06)**2))[...,None]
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
    N=512;yy,xx=np.mgrid[0:N,0:N]/N;w=noise(N,N,9,41,5);f=noise(N,N,64,42,3);r=np.random.default_rng(43);n=8
    u=(xx+(w-.5)*.03)*n;v=(yy+(noise(N,N,9,44,4)-.5)*.03)*n;ix=u.astype(int)%n;iy=v.astype(int)%n;k=r.random((n,n))[iy,ix];e=np.minimum(np.minimum(u%1,1-u%1),np.minimum(v%1,1-v%1));ed=np.clip(e/.05,0,1)
    save('gilt_n',normal(w*1.3+f*.16+ed*.05+k*.05,2.2));g=np.clip(.68+.12*k+.42*(f-.5)+.55*(w-.5)+.12*(1-ed),0,1);save('gilt_r',np.dstack([np.ones((N,N)),g,np.ones((N,N))]))
    t=np.clip(noise(N,N,6,45,6,.62)*2.6-1.25,0,1);save('gilt_c',mix([1,1,1],[.70,.50,.34],t*.38+.10*(1-ed))*(.95+.06*k)[...,None])
def plain():
    N=512;g=noise(N,N,4,20);s=noise(N,N,30,21,3);yy,xx=np.mgrid[0:N,0:N]/N
    streak=np.clip(noise(N,N,40,22,2)*1.6-.9,0,1)*g
    save('plaster_c',mix([1,1,1],[.70,.67,.60],np.clip(g*.5+streak*.6-.12,0,1)));save('plaster_n',normal(s*.4+g*.5,1.6))
    pl=xx*6;pi=pl.astype(int)%6;rr0=np.random.default_rng(23);sh=rr0.random(6)[pi];roll=rr0.integers(0,N,6)[pi];g0=nz(N,N,72,3,24,4,.6);J0,I0=np.meshgrid(np.arange(N),np.arange(N));g0=g0[(I0+roll)%N,J0];g1=nz(N,N,170,8,25,2)
    e=np.minimum(pl%1,1-pl%1);but=np.abs(((yy+sh)%1)-.5)*N;jn=np.minimum(np.clip(e/.035,0,1),np.clip(but/1.6,0,1));w=np.clip(g0*.75+g1*.35-.05,0,1)
    save('wood_c',mix([.23,.115,.062],[.085,.040,.024],np.clip(w*1.7-.4,0,1))*(.72+.5*sh)[...,None]*(.25+.75*jn)[...,None]);save('wood_n',normal(w*.32+jn*.5,2.4))
    n=16;ix=(xx*n).astype(int);iy=(yy*n).astype(int);r=np.random.default_rng(7);k=r.random((n,n))[iy,ix]
    fx=xx*n%1;fy=yy*n%1;j=np.clip(np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))/.07,0,1)
    pal=np.array([[.85,.88,.86],[.86,.68,.3],[.05,.42,.30],[.62,.08,.07],[.85,.88,.86]])[(k*4.99).astype(int)]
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
    # ground cover, leaves, frond
    g2=noise(N,N,8,31);save('grass_c',mix([.13,.21,.055],[.29,.31,.12],g2)*(.7+.6*noise(N,N,60,32,2)[...,None]))
    rr=np.random.default_rng(9);col=np.zeros((N,N,3))+np.array([.08,.16,.04]);al=np.zeros((N,N))
    for _ in range(430):
        a=rr.random()*6.283;q=math.sqrt(rr.random())*205;x,y=256+q*math.cos(a),256+q*math.sin(a);th=rr.random()*6.283;L=rr.uniform(17,34)
        X=int(x);Y=int(y);R=int(L)+1;ys,xs=np.mgrid[max(0,Y-R):min(N,Y+R),max(0,X-R):min(N,X+R)]
        u=((xs-x)*math.cos(th)+(ys-y)*math.sin(th))/L;w=(-(xs-x)*math.sin(th)+(ys-y)*math.cos(th))/(L*.36)
        m=(np.abs(u)<1)&(np.abs(w)<(1-u*u));cc=np.array([.12,.25,.055])*rr.uniform(.6,1.55)+np.array([.06,.04,0])*rr.random()
        col[ys[m],xs[m]]=cc*(.82+.25*(np.abs(w[m])<.1))[:,None];al[ys[m],xs[m]]=1
    save('leaf_c',col,al)
    col=np.zeros((256,N,3))+np.array([.10,.18,.05]);al=np.zeros((256,N));ys,xs=np.mgrid[0:256,0:N]
    for i in range(46):
        for k in(-1,1):
            x0=14+i*10.6;L=112*math.sin(min(1,(i+4)/22)*1.57)*(1-.55*(i/46)**2);d=(ys-128)*k;t=d/max(L,1);xc=x0+t*46
            m=(d>=0)&(t<1)&(np.abs(xs-xc)<5.2*(1-t*.85));col[m]=np.array([.13,.25,.06])*(.75+.5*((i*7)%5)/5);al[m]=1
    m=np.abs(ys-128)<3;col[m]=[.35,.30,.12];al[m&(xs<505)]=1;save('palm_c',col,al)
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
def leaves():
    """One spray of about ninety small leaves on twigs, ragged outline."""
    N=1024;r=np.random.default_rng(31);col=np.zeros((N,N,3))+np.array([.13,.21,.07]);al=np.zeros((N,N));yy,xx=np.mgrid[0:N,0:N]
    def leaf(x,y,a,L,c):
        R=int(L)+3;x0,x1,y0,y1=max(0,int(x)-R),min(N,int(x)+R),max(0,int(y)-R),min(N,int(y)+R)
        if x1<=x0 or y1<=y0: return
        X=xx[y0:y1,x0:x1]-x;Y=yy[y0:y1,x0:x1]-y;u=(X*math.cos(a)+Y*math.sin(a))/L;v=(-X*math.sin(a)+Y*math.cos(a))/L;w=.30*np.sin(np.clip(u,0,1)**.8*math.pi);m=(u>0)&(u<1)&(np.abs(v)<w)
        sh=(.78+.35*u+.22*(v>0)-.35*(np.abs(v)<.018))[...,None]*np.array(c);col[y0:y1,x0:x1][m]=sh[m];al[y0:y1,x0:x1][m]=1
    for b in range(9):
        a=b*.7+r.random()*.5;q=r.uniform(.55,1.)*N*.40
        for k in range(13):
            t=.16+.84*k/12;x=N/2+math.cos(a+t*.35)*q*t;y=N/2+math.sin(a+t*.35)*q*t;g=r.uniform(.7,1.25);c=np.array([.20,.32,.09])*g+np.array([.07,.05,0])*r.random()
            leaf(x,y,a+(1 if k%2 else -1)*r.uniform(.5,1.1),r.uniform(58,92),c)
    save('leaf_c',col,al)
for f in(carved,fret,plates,roof,marble,gilt,plain,painting,leaves): f()
with ThreadPoolExecutor(6) as x: print(list(x.map(lambda j:j(),JOBS)))
