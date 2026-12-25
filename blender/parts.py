"""Shwedagon kit: every function returns a Mesh with its origin on the floor."""
import math, random, numpy as np
from geo import *
def ring(r,z,h,b): return [(r,z),(r+b*.7,z+h*.15),(r+b,z+h*.5),(r+b*.7,z+h*.85),(r,z+h)]
def hti(m,z,r,h,n=16):                                     # crown: open umbrella tiers, vane, diamond bud
    for i in range(6):
        t=i/6;q=r*(1-t*.80);zz=z+h*.42*t
        m.lathe([(q*.62,zz+h*.004),(q*.97,zz-h*.008),(q*1.05,zz),(q,zz+h*.012),(q*.72,zz+h*.075)],n,'gold');m.petals(q*1.0,zz+h*.004,h*.05*(1-t*.5),n if i<3 else n//2,'gold',down=True,out=.2)
    m.lathe([(r*.55,z-h*.02),(r*.30,z+h*.2),(r*.16,z+h*.42),(r*.10,z+h*.5),(r*.16,z+h*.53),(r*.05,z+h*.57),(r*.035,z+h*.94)],8,'gold')
    vane=[V(0,0,z+h*.76),V(r*.55,0,z+h*.77),V(r*.70,0,z+h*.82),V(r*.4,0,z+h*.83),V(0,0,z+h*.81)];m.face(vane,'gold2');m.face(vane[::-1],'gold2');m.ball((0,0,z+h*.965),r*.10,'gold',6,4)
def stupa(plinth,pacc):
    m=Mesh();G='plate'
    P0=[V(x,y,0) for x,y in plinth];c=lambda k,z:at_z(plinth,k,z)
    # plinth: white mouldings, pink panels
    m.loft([c(1,0),c(1,.55),c(.994,.7),c(.99,.7)],'white',False);m.loft([c(.988,.7),c(.988,4.7)],'pink',False)
    m.loft([c(.99,4.7),c(1.0,4.95),c(1.004,5.4),c(.998,5.5),c(.998,6.1),c(.90,6.1)],'white');m.loft([c(.90,6.08),c(.60,6.08)],'marble',False)
    n=len(plinth)
    for i in range(n):
        a,b=V(*plinth[i],0),V(*plinth[(i+1)%n],0);L=np.linalg.norm(b-a)
        if L<1.2: continue
        o=np.cross(b-a,V(0,0,1));k=max(1,int(L/2.4))
        for j in range(k):
            q0,q1=a+(b-a)*((j+.14)/k),a+(b-a)*((j+.86)/k);z=V(0,0,1)
            for zz,h in((1.1,.42),(3.9,.42)): m.band(q0*.989+z*zz,q1*.989+z*zz,h,o,'carved',.05)
        m.crest(a*.998+V(0,0,6.1),b*.998+V(0,0,6.1),1.0,o,mat='fretw')
    # three redented terraces (paccaya) then octagonal ones
    def terr(poly,k0,k1,z0,z1):
        h=z1-z0;d=k0-k1;f=lambda k,z:at_z(poly,k,z)
        R=[(k0,0),(k0,.07),(k0-.10*d,.09),(k0-.10*d,.15),(k0-.05*d,.18),(k0-.05*d,.24),(k0-.22*d,.28),(k0-.34*d,.52),(k0-.30*d,.55),(k0-.24*d,.60),(k0-.24*d,.68),(k0-.36*d,.71),(k0-.36*d,.78),(k0-.28*d,.82),(k0-.28*d,.90),(k0-.42*d,.93),(k0-.42*d,1),(k1,1)]
        m.loft([f(k,z0+h*z) for k,z in R],G)
    ks=[1.22,1.075,.945,.83];zs=[6.1,10.6,14.9,19]
    for i in range(3): terr(pacc,ks[i],ks[i+1],zs[i],zs[i+1])
    ph=math.radians(-7.5);oc=[tuple(p[:2]) for p in ngon(8,27.6,0,ph)]
    ot=[]                                                   # split edges so long faces shade well
    for i in range(8):
        a,b=np.array(oc[i]),np.array(oc[(i+1)%8]);ot+=[tuple(a+(b-a)*t) for t in(0,.12,.12001,.88,.88001)]
    k=[1,.955,.912,.872,.838];z=[19,21,23,25,26.9]
    for i in range(4): terr(ot,k[i],k[i+1],z[i],z[i+1])
    # stairs up the cardinal faces
    for q in range(4):
        with m.at(0,0,0,q*math.pi/2+math.radians(-15.5)):
            for s in(-1,1): m.tube([V(s*1.5,-41,6.3),V(s*1.4,-28,19.4),V(s*1.3,-20.6,27.2)],.28,G,6)
            for i in range(44): t=i/44;yy=-40.6+20*t;zz=6.2+20.8*t;m.box(-1.4,yy,zz-.5,1.4,yy+.6,zz+.35,G)
    N=96
    m.lathe([(23.1,26.86),(15,26.86)],64,G)
    rr=[21.3,20.2,19.1,18.0,17.0,16.3]                      # five circular bands
    for i in range(5):
        a,b=rr[i],rr[i+1];z0=26.9+i*1.05;m.lathe([(a,z0),(a+.05,z0+.25),(a-.15,z0+.32),(a-.25,z0+.62),(a-.05,z0+.72),(a-.08,z0+.95),(b,z0+1.05)],N,G)
    s=lambda y:32.15+(1015-y)*(98.6-32.15)/867              # photo row -> height
    m.lathe(ring(16.0,s(1022),1.1,.45),N,G);m.lathe([(17.2,32.1),(15,32.1)],N,G);m.lathe([(12.6,s(934)-.05),(11,s(934)-.05)],N,G);m.lathe([(8.9,s(811)),(6.5,s(811))],N,G)
    m.lathe([(16.1,s(1010)),(15.1,s(998)),(14.05,s(980)),(12.9,s(956)),(12.25,s(934))],N,G)   # bell
    for y,r in((932,12.15),(924,12.05),(905,11.75)): m.lathe(ring(r,s(y),.55,.26),N,G)
    m.lathe([(12.1,s(920)),(11.8,s(905)),(11.2,s(884)),(10.8,s(862)),(10.45,s(846)),(9.9,s(834)),(9.2,s(823)),(8.2,s(812))],N,G)
    for i in range(16):                                     # sixteen shoulder flowers with hanging festoons
        with m.at(0,0,0,i*math.pi/8):
            for dx,y0,y1,w in((0,838,878,.42),(-.95,840,866,.3),(.95,840,866,.3),(-1.75,840,856,.22),(1.75,840,856,.22)):
                def rad(y): return float(np.interp(y,[823,834,846,862,884],[9.2,9.9,10.45,10.8,11.2]))
                P=[]
                for t in np.linspace(0,1,7):
                    y=y0+(y1-y0)*t;r=rad(y)+.10;w2=w*(math.sin(min(1,t*1.35+.25)*math.pi)*.9+.08);P.append([V(r+(.22 if q==0 else 0),dx+q*w2,s(y)) for q in(-1,0,1)])
                m.grid(P,[[(q*.4,t*.5) for q in range(3)] for t in range(7)],'gold',True)
            m.ball((9.75,0,s(836)),(.35,.55,.55),'gold',8,5)
    R=[(808,8.45),(788,7.9),(772,7.3),(756,6.85),(740,6.2),(724,5.75),(708,5.35),(692,4.95),(677,4.75)]
    for i,(y,r) in enumerate(R):                            # turban rings
        m.lathe(ring(r-.18,s(y),.85,.42),N//2*2,G);nx=R[i+1] if i<8 else (662,4.7);m.lathe([(r-.18,s(y)+.8),(nx[1]-.35,s(nx[0])+.05)],N,G)
    m.lathe([(4.45,s(662)),(4.4,s(640)),(4.2,s(618)),(3.9,s(596)),(3.65,s(572)),(3.45,s(545)),(3.3,s(523))],64,G)   # lotus zone
    m.petals(4.42,s(640),1.75,28,'gold',down=True);m.lathe(ring(4.45,s(638),.7,.35),64,G);m.petals(4.2,s(628),1.7,28,'gold')
    m.lathe(ring(3.95,s(600),.6,.3),64,G)
    for i in range(36): a=i*math.pi/18;m.ball((4.0*math.cos(a),4.0*math.sin(a),s(588)),.33,'gold',6,4)
    m.petals(3.7,s(574),1.2,26,'gold');m.lathe(ring(3.5,s(556),.55,.3),64,G);m.lathe(ring(3.4,s(538),.55,.28),64,G)
    m.lathe([(3.12,s(526)),(3.35,s(506)),(3.38,s(490)),(3.2,s(474)),(2.8,s(458)),(2.4,s(440)),(2.0,s(422)),(1.72,s(406)),(1.5,s(392))],64,G)  # banana bud
    for y,r in((398,1.5),(388,1.38),(378,1.25)): m.lathe(ring(r,s(y),.4,.18),32,G)
    z0=s(372)
    for i in range(5): r=1.15+.17*i;zz=z0+.62*i;m.lathe([(r*.86,zz+.5),(r,zz+.3),(r*1.08,zz+.16),(r*1.02,zz)],28,'gold');m.petals(r*1.02,zz+.1,.42,28,'gold',down=True,out=.15)
    m.lathe([(1.05,z0-.2),(1.1,z0+3.4)],20,'gold');zz=z0+3.2
    m.lathe([(1.95,zz),(2.12,zz+.35),(2.1,zz+.8),(1.7,zz+1.4),(1.2,zz+2.1),(.85,zz+2.9)],36,'gold')
    for i in range(18): a=i*math.pi/9;m.horn((2.0*math.cos(a),2.0*math.sin(a),zz+.7),(math.cos(a),math.sin(a)),1.9,'gold',.1,.1)
    for i in range(12): a=i*math.pi/6;m.horn((1.35*math.cos(a),1.35*math.sin(a),zz+1.9),(math.cos(a),math.sin(a)),1.5,'gold',.08,.1)
    m.petals(2.05,zz+.1,.55,36,'gold',down=True,out=.1)
    T=99.4;m.lathe([(.85,zz+2.9),(.66,zz+4),(.5,zz+5.2),(.33,zz+6.4),(.24,zz+7.4),(.12,zz+7.7),(.09,T-1)],16,'gold')
    for i in range(6): m.lathe(ring(.74-.09*i,zz+3.3+.72*i,.3,.16),16,'gold')
    m.face([V(.05,0,T-3.0),V(1.2,0,T-2.9),V(1.75,0,T-2.35),V(1.1,0,T-2.2),V(.05,0,T-2.4)],'gold2');m.lathe(ring(.1,T-1.6,.35,.18),8,'gold');m.ball((0,0,T-.33),.33,'gold',10,7)
    return m
def bellspire(m,z,u,H,n,B):                                 # bell to diamond bud in the proportions of the great stupa; u: radius of the bell mouth, H: height
    L=lambda P,k=n,mt=B:m.lathe([(a*u,z+b*H) for a,b in P],k,mt)
    L([(1.02,0),(1.05,.006),(1.05,.014),(1.0,.022),(.935,.040),(.880,.066),(.838,.100),(.812,.135),(.800,.152)]);L([(.800,.152),(.836,.156),(.846,.164),(.836,.172),(.796,.176)])                # flared mouth, waist band
    L([(.796,.176),(.776,.200),(.744,.226),(.690,.250),(.612,.270),(.545,.280)])
    for i in range(8):                                      # hanging leaves on the shoulder
        a=i*math.pi/4;c,q=math.cos(a),math.sin(a);P=[]
        for t in(0,.35,.7,1): b=.262-.066*t;r=(float(np.interp(b,[.176,.200,.226,.250,.270],[.796,.776,.744,.690,.612]))+.012)*u;w=u*.17*math.sin((.30+.70*t)*math.pi)**.8+.002;P.append([V((r+e*0+.018*u*(1-abs(e)))*c-e*w*q,(r+.018*u*(1-abs(e)))*q+e*w*c,z+b*H) for e in(-1,0,1)])
        m.grid(P,[[(e*.1,t*.1) for e in range(3)] for t in range(4)],'gold',True)
    b0=.280
    for i in range(7):                                       # ringed cone
        r=.520-.040*i;h=.0265-.0012*i;L([(r-.03,b0),(r+.012,b0+h*.18),(r+.026,b0+h*.5),(r+.010,b0+h*.82),(r-.045,b0+h)]);b0+=h
    L([(.235,b0),(.262,b0+.010),(.232,b0+.045),(.216,b0+.060),(.225,b0+.066),(.216,b0+.072),(.205,b0+.110)],max(12,n//2),'gold')
    m.petals(.226*u,z+(b0+.056)*H,.044*H,10,'gold',down=True,out=.30);m.lathe(ring(.212*u,z+(b0+.055)*H,.014*H,.045*u),max(12,n//2),'gold');m.petals(.210*u,z+(b0+.072)*H,.040*H,10,'gold',out=.30);b0+=.108
    L([(.150,b0),(.196,b0+.020),(.212,b0+.046),(.205,b0+.072),(.172,b0+.104),(.132,b0+.132),(.102,b0+.156)],max(12,n//2),'gold');b0+=.150      # banana bud
    hti(m,z+(b0+.006)*H,.235*u,(1-b0-.006)*H,12)
def zedi(H=8.,white=False,seed=0,n=20):                     # small stupa: three redented terraces, an octagon, two rings, then the bell and spire
    m=Mesh();u=H/10;B='white' if white else 'gold2';p=redent(1.52*u,3,.13);z=0
    for k0,k1,h in((1,.875,.80),(.865,.745,.72),(.735,.640,.62)):
        d=k0-k1;h*=u;f=lambda a,q:at_z(p,k0-a*d,z+q*h)
        m.loft([f(0,0),f(0,.13),f(.12,.17),f(.30,.24),f(.30,.30),f(.62,.36),f(.62,.62),f(.36,.68),f(.36,.76),f(.10,.82),f(.10,.95),f(.22,1),f(1.06,1)],B)
        for x in(-1,1):
            for y in(-1,1): m.push(trans(x*1.52*u*(k0-.34*d)*.80,y*1.52*u*(k0-.34*d)*.80,z+h));m.lathe([(.075*u,0),(.085*u,.03*u),(.050*u,.08*u),(.062*u,.12*u),(.030*u,.24*u),(.002,.36*u)],8,B);m.pop()
        z+=h
    for r,h in((1.10,.24),(1.02,.22)): m.lathe([(r*u,z),(r*u,z+.30*h*u),((r-.05)*u,z+.38*h*u),((r-.05)*u,z+.66*h*u),(r*u-.012*u,z+.74*h*u),(r*u-.012*u,z+h*u),((r-.12)*u,z+h*u)],8,B,phase=math.pi/8);z+=h*u
    for r in(.965,.925): m.lathe([(r*u,z),((r+.012)*u,z+.05*u),((r-.03)*u,z+.08*u),((r-.03)*u,z+.12*u),((r-.075)*u,z+.15*u)],n,B);z+=.15*u
    m.lathe([(.90*u,z-.01*u),(.60*u,z-.005*u)],n,B);bellspire(m,z-.01*u,.86*u,H-z+.01*u,n,B);return m
def buddha(k=1.): return __import__('image').buddha(k,.03 if __import__('geo').DETAIL==1 else .22)       # sculpted in image.py
def rosette(m,y,z,r,dirn):
    with m.push(trans(0,y,z)@np.array([[1,0,0,0],[0,0,dirn,0],[0,1,0,0],[0,0,0,1.]])): m.petals(r*.35,.02,r*.5,10,'gold',out=1.3);m.petals(r*.12,.05,r*.4,8,'gold',out=1.0);m.ball((0,0,.05),r*.2,'gold',8,5)
def deva(m,y,z,h):                                          # praying guardian spirit in the gable
    with m.at(0,y,z,0,h):
        m.lathe([(.20,0),(.22,.05),(.15,.09)],16,'gold');m.petals(.15,.04,.09,12,'gold')
        for r,q in((.17,.10),(.155,.20),(.14,.30),(.12,.40)): m.lathe([(r*.8,q+.12),(r,q+.03),(r*.93,q)],14,'gold2')
        m.lathe([(.10,.50),(.13,.62),(.145,.70),(.06,.755),(.045,.79)],14,'gold2');m.ball((0,-.005,.84),(.058,.062,.072),'gold2',14,10)
        m.lathe([(.07,.875),(.075,.895),(.045,.92),(.05,.93),(.022,.96),(.004,1.05)],12,'gold')
        for s in(-1,1): m.tube([V(s*.14,0,.70),V(s*.185,-.03,.60),V(s*.09,-.13,.61),V(s*.012,-.15,.70)],[.036,.032,.026,.014],'gold2',8);m.horn((s*.06,0,.84),(s,0),.11,'gold')
def gablefront(m,w,h,y,z,bh=.5,cr=.7,panel=True,dirn=-1):   # bargeboards + flame cresting, faces dirn*y
    L=V(-w,y,z);R=V(w,y,z);A=V(0,y,z+h);o=(0,dirn,0)
    for a,b in((L,A),(R,A)):
        t=unit(b-a);up=V(-t[2],0,t[0]) if t[0]>0 else V(t[2],0,-t[0]);mid=a*.5+b*.5-V(0,0,h*.05)
        for p,q in((a,mid),(mid,b)):
            m.band(p,q,bh,o,'carved',.14,up);m.crest(p+up*bh*.92+V(0,dirn*.05,0),q+up*bh*.92+V(0,dirn*.05,0),cr,o,up)
        m.horn(a+V(np.sign(a[0])*.1,dirn*.07,bh*.4),(np.sign(a[0]),0),cr*1.7)
    m.horn(A+V(0,dirn*.07,bh*.6),(.01,0),cr*2.3,lean=.02);m.ball(A+V(0,dirn*.12,bh*.55),(bh*.6,.12,bh*.7),'gold',10,6)
    if panel:
        q=[L+V(.1,-dirn*.12,0),R+V(-.1,-dirn*.12,0),A+V(0,-dirn*.12,0)];m.face(q,'wood');m.face(q[::-1],'wood');q=[V(-w*.80,y-dirn*.08,z+bh*.75),V(w*.80,y-dirn*.08,z+bh*.75),V(0,y-dirn*.08,z+h*.90)];m.face(q if dirn<0 else q[::-1],'carved',[(p[0]/2.2*(1 if dirn<0 else -1),p[2]/2.2) for p in(q if dirn<0 else q[::-1])])
        m.band(L+V(.2,0,0),R+V(-.2,0,0),bh*.7,o,'carved',.05);rosette(m,y+dirn*.03,z+h*.44,h*.17,dirn) if h<2.4 else deva(m,y+dirn*.12,z+bh*.7,h*.52)
def slab(m,A,U,th=.14):                                     # roof slope with a wooden underside and closed edges; A looks outwards
    B=[p-V(0,0,th) for p in A];m.face(A,'roof',U);m.face(B[::-1],'wood')
    for i in range(len(A)): j=(i+1)%len(A);m.face([B[i],B[j],A[j],A[i]],'wood')
def hip(m,a,b,a2,b2,z,h,mat='roof',seg=3):                   # concave hipped roof, half sizes
    f=lambda t:(1-t)**1.25
    P=[]
    for i in range(seg+1): t=i/seg;q=f(t);x,y=a2+(a-a2)*q,b2+(b-b2)*q;P.append((x,y,z+h*t))
    for i in range(seg):
        (x,y,q),(X,Y,Q)=P[i],P[i+1]
        for A in([V(-x,-y,q),V(x,-y,q),V(X,-Y,Q),V(-X,-Y,Q)],[V(x,y,q),V(-x,y,q),V(-X,Y,Q),V(X,Y,Q)]): m.face(A,mat,[(p[0],p[2]*1.4) for p in A])
        for A in([V(x,-y,q),V(x,y,q),V(X,Y,Q),V(X,-Y,Q)],[V(-x,y,q),V(-x,-y,q),V(-X,-Y,Q),V(-X,Y,Q)]): m.face(A,mat,[(p[1],p[2]*1.4) for p in A])
    m.face([V(-a,b,z-.02),V(a,b,z-.02),V(a,-b,z-.02),V(-a,-b,z-.02)],'wood');X,Y,Q=P[-1]
    if min(X,Y)>.01: m.face([V(-X,-Y,Q),V(X,-Y,Q),V(X,Y,Q),V(-X,Y,Q)],mat)   # closed on top
def eaves(m,a,b,z,h,cr,corner=True):
    for p,q,o in((V(-a,-b,z),V(a,-b,z),(0,-1,0)),(V(a,-b,z),V(a,b,z),(1,0,0)),(V(a,b,z),V(-a,b,z),(0,1,0)),(V(-a,b,z),V(-a,-b,z),(-1,0,0))):
        m.band(p,q,h,o,'carved',.07);m.crest(p+V(0,0,h*.9),q+V(0,0,h*.9),cr,o)
    if corner:
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): m.horn(V(x*a,y*b,z+h*.3),(x,y),cr*2.2)
def pyatthat(m,e,n,ratio=.80,spire=1.5,z=0,step=.62,first=1.,gab=True,th=None):   # th: even storey height
    e0=e
    for i in range(n):
        d=.10*e+.05;cr=.24*e+.10;hr=th*.56 if th else step*.66*e*(first if i==0 else 1)
        hip(m,e,e,e*.56,e*.56,z,hr,seg=2);eaves(m,e,e,z-d*.3,d,cr)
        if gab and e>.9:
            for q in range(4):
                with m.at(0,0,0,q*math.pi/2): gablefront(m,e*.50,e*.52,-e*1.02,z+d*.4,e*.085+.03,cr*.62)
        k=e*.54;zt=z+hr*.86;hh=th*.52 if th else step*.44*e+.05;m.box(-k,-k,zt,k,k,zt+hh,'lacq',bottom=False)
        for s in(-1,1):
            for t in(-1,0,1): m.box(s*k-.05*e,t*k*.94-.05*e,zt,s*k+.05*e,t*k*.94+.05*e,zt+hh,'gold');m.box(t*k*.94-.05*e,s*k-.05*e,zt,t*k*.94+.05*e,s*k+.05*e,zt+hh,'gold')
        z=zt+hh;e*=ratio
    k=e*.62;H=spire*e0;p=redent(k,2,.16)
    for a,b,h in((1.25,1.0,.05),(.95,.8,.06),(.72,.55,.09)): m.loft([at_z(p,a,z),at_z(p,a,z+H*h*.5),at_z(p,b,z+H*h)],'gold');z+=H*h
    m.lathe([(k*a,z+H*b) for a,b in((.60,0),(.62,.03),(.45,.06),(.36,.20),(.42,.24),(.30,.27),(.34,.33),(.26,.42),(.17,.50))],14,'gold');m.petals(k*.36,z+H*.2,H*.045,10,'gold');hti(m,z+H*.50,k*.36,H*.30,10);return z+H*.8
def column(m,x,y,z,h,r=.32,green=False,n=18,shaft='goldp'):
    with m.at(x,y,0): _column(m,z,h,r,green,n,shaft)
def relief(m,r0,r1,z0,z1,n=18,mat='carved'):                # chased band wrapped round a column
    h=math.hypot(z1-z0,r1-r0);k=max(2,round(2*math.pi*max(r0,r1)/h));P=[[V(r*math.cos(t*2*math.pi/n),r*math.sin(t*2*math.pi/n),z) for t in range(n+1)] for r,z in((r0,z0),(r1,z1))];m.grid(P,[[(t/n*k,v) for t in range(n+1)] for v in(0,1)],mat)
def _column(m,z,h,r,green,n,shaft='goldp'):
    B='greenl' if green else 'redl'
    m.lathe([(r*1.62,z),(r*1.62,z+.12),(r*1.50,z+.15),(r*1.55,z+.21),(r*1.42,z+.27),(r*1.28,z+.30),(r*1.34,z+.35),(r*1.30,z+.40),(r*1.10,z+.44)],n,B)
    N=n*3;fl=lambda q:[V(q*(1.0 if i%3 else .90)*math.cos(i*2*math.pi/N),q*(1.0 if i%3 else .90)*math.sin(i*2*math.pi/N),0) for i in range(N)]
    m.loft([at_z([(p[0],p[1]) for p in fl(r*1.09)],1,z+.42),at_z([(p[0],p[1]) for p in fl(r*1.05)],1,z+1.36)],B,False)          # fluted dado
    m.lathe(ring(r*1.04,z+1.34,.10,.05),n,'gold');relief(m,r*1.09,r*1.06,z+1.43,z+1.82,n);m.lathe(ring(r*1.02,z+1.81,.10,.05),n,'gold')
    m.lathe([(r,z+1.90),(r*.985,z+1.9+(h-2.7)*.5),(r*.92,z+h-.80)],n,shaft);m.lathe(ring(r*.92,z+h-.82,.09,.05),n,'gold');relief(m,r*.98,r*1.40,z+h-.74,z+h-.16,n);m.petals(r*.94,z+h-.72,.40,12,'gold',out=.26);m.lathe([(r*1.40,z+h-.17),(r*1.52,z+h-.12),(r*1.50,z+h-.05),(r*1.62,z+h)],n,'gold')
def spandrel(m,x0,x1,y,z,h,axis='x'):                       # pierced wooden arch between two columns
    P=[];U=[];K=14
    for i in range(K+1):
        t=i/K;x=x0+(x1-x0)*t;d=h*(.28+.72*abs(2*t-1)**2.4)
        f=(lambda x,z:V(x,y,z)) if axis=='x' else (lambda x,z:V(y,x,z));P.append([f(x,z-d),f(x,z)]);U.append([(x/1.6,(z-d)/1.6),(x/1.6,z/1.6)])
    m.grid(P,U,'lattw')
    for a,b in zip(P,P[1:]): m.tube([a[0],b[0]],.045,'gold',4)
RISE=.17;TREAD=.35;NST=13;BAY=22.4;FL=NST*TREAD;LAND=BAY-FL;DROP=NST*RISE
def bayz(t): return 0 if t<=LAND else -RISE*min(NST,math.floor((t-LAND)/TREAD)+1)
def setsteps(n):
    global NST,FL,LAND,DROP
    NST=n;FL=n*TREAD;LAND=BAY-FL;DROP=n*RISE
def bay(seed=1,aisle=11.,nave=5.2,west=False):
    """One 22.4 m module of the covered stairway; downhill is -y."""
    m=Mesh();r=random.Random(seed);W=aisle
    m.face([V(-W,-LAND,0),V(W,-LAND,0),V(W,0,0),V(-W,0,0)],'marble2')
    for i in range(NST):
        y=-LAND-i*TREAD;z=-i*RISE
        for x0,x1,mt in((-W,-3.2,'step'),(-3.2,-2.2,'stepw'),(-2.2,2.2,'step'),(2.2,3.2,'stepw'),(3.2,W,'step')):
            m.face([V(x0,y,z-RISE),V(x1,y,z-RISE),V(x1,y,z),V(x0,y,z)],mt);m.face([V(x0,y-TREAD,z-RISE),V(x1,y-TREAD,z-RISE),V(x1,y,z-RISE),V(x0,y,z-RISE)],mt)
    S=BAY/3;dz=DROP/3
    for j in range(3):
        y0=-j*S;y1=y0-S;k=-dz*j                              # y0 uphill edge, k local roof datum
        for sx in(-1,1):
            for c in(0,1):
                y=y0-S*(.25+.5*c);z=bayz(-y);column(m,sx*nave,y,z,5.0+k-z,green=west);m.box(sx*W-.22,y-.22,z,sx*W+.22,y+.22,4.3+k,'white')
                with m.at(sx*(nave-.18),y,0,-sx*math.pi/2): m.box(-.2,-.06,5.0+k,.2,.12,8.9+k,'goldp');m.petals(.2,7.4+k,.8,6,'gold')
            a,b=(nave-.25)*sx,(nave+.25)*sx;x0,x1=min(a,b),max(a,b)
            m.box(x0,y1,5.0+k,x1,y0,5.5+k,'wood');m.band(V(a,y1,5.02+k),V(a,y0,5.02+k),.46,(-sx,0,0),'carvedw',.05)
            m.box(x0+.08,y1,5.5+k,x1-.08,y0,7.55+k,'white' if west else 'pink');m.band(V(a,y1,7.5+k),V(a,y0,7.5+k),.3,(-sx,0,0),'carved',.06)
            for c in range(4):                               # framed paintings
                yc=y0-S*(c*.25+.125 if False else (c+.5)/4);q=r.randrange(4)*.25;x=(nave-.2)*sx;d=.72
                P=[V(x,yc-d,5.75+k),V(x,yc+d,5.75+k),V(x,yc+d,7.3+k),V(x,yc-d,7.3+k)];U=[(q,0),(q+.25,0),(q+.25,1),(q,1)]
                if sx>0: P=[P[1],P[0],P[3],P[2]]
                m.face(P,'painting',U)
            P=[V(a,y1,7.75+k),V(a,y0,7.75+k),V(a,y0,8.95+k),V(a,y1,8.95+k)];m.face(P,'lattice',[(p[1]/1.4,p[2]/1.4) for p in P])
            for yy in(y0-S*.5,): spandrel(m,y1+S*.25+.3,y0-S*.25-.3,nave*sx,5.0+k,1.15,'y')
            # outer wall: white dado, lattice window, frieze
            z=min(bayz(-y0),bayz(-y1+.01));m.box(sx*W-.12,y1,z-.6,sx*W+.12,y0,1.25+k,'white')
            P=[V(sx*W,y1,1.25+k),V(sx*W,y0,1.25+k),V(sx*W,y0,3.1+k),V(sx*W,y1,3.1+k)];m.face(P,'lattice',[(p[1]/1.4,p[2]/1.4) for p in P]);m.box(sx*W-.1,y1,3.1+k,sx*W+.1,y0,4.4+k,'white')
            # aisle roof
            A=[V(sx*(W+1.3),y1-.5,4.0+k),V(sx*(W+1.3),y0,4.0+k),V(sx*(nave+.2),y0,7.45+k),V(sx*(nave+.2),y1-.5,7.45+k)];U=[(p[1],abs(p[0])*1.2) for p in A]
            if sx<0: A=A[::-1];U=U[::-1]
            slab(m,A,U,.12);o=(sx,0,0)
            e=V(sx*(W+1.3),0,3.85+k);m.band(e+V(0,y1-.5,0),e+V(0,y0,0),.36,o);m.crest(e+V(0,y1-.5,.32),e+V(0,y0,.32),.62,o)
            p,q=V(sx*(W+1.4),y1-.5,3.95+k),V(sx*(nave+.4),y1-.5,7.5+k);t=unit(q-p);up=V(-t[2],0,t[0]) if t[0]>0 else V(t[2],0,-t[0]);m.band(p,q,.42,(0,-1,0),'carved',.12,up);m.crest(p+up*.4,q+up*.4,.72,(0,-1,0),up);m.horn(p+V(0,-.05,.2),(sx,0),1.5)
            # nave roof
            A=[V(sx*6.3,y1-.7,8.6+k),V(sx*6.3,y0,8.6+k),V(0,y0,12.2+k),V(0,y1-.7,12.2+k)];U=[(p[1],abs(p[0])*1.2) for p in A]
            if sx<0: A=A[::-1];U=U[::-1]
            slab(m,A,U,.12)
            e=V(sx*6.3,0,8.45+k);m.band(e+V(0,y1-.7,0),e+V(0,y0,0),.36,o);m.crest(e+V(0,y1-.7,.32),e+V(0,y0,.32),.62,o)
        gablefront(m,6.3,3.6,y1-.7,8.6+k,.5,.8);m.crest(V(0,y1-.7,12.2+k),V(0,y0,12.2+k),.7,(1,0,0))
        for c in range(3): y=y0-S*(c+.5)/3;m.box(-nave,y-.12,8.75+k,nave,y+.12,9.05+k,'wood')
        m.lathe([(.02,8.4+k),(.16,8.35+k),(.24,8.1+k),(.2,8.0+k)],10,'lampw',False) if j==1 else None
        with m.at(0,y0-S/2,0): m.tube([V(0,0,8.8+k),V(0,0,7.3+k)],.015,'gold',4);m.ball((0,0,7.15+k),.17,'glow',10,6)
    if west: return m
    # stalls along both aisles
    pal=['cR','cY','cG','cB','cP','cW','cO'];cl=['redl','cream2','woodr','greenl','whiteg','redl','woodr']
    for sx in(-1,1):
        for i in range(4):
            y=-2.2-i*4.3
            if y-1.7<-LAND: continue
            x=sx*7.6;m.box(x-1.0,y-1.6,0,x+1.0,y+1.6,.78,'wood');m.box(x-1.08,y-1.68,.70,x+1.08,y+1.68,.84,cl[r.randrange(7)])
            for st in range(2):
                X=x+sx*(.45+.5*st);m.box(X-.22,y-1.5,.84,X+.28,y+1.5,1.12+.32*st,'wood')
            for _ in range(64):
                px=x-sx*.6+sx*r.random()*1.3;py=y+r.uniform(-1.45,1.45);d=(px-x)*sx;zz=.84 if d<.2 else 1.12 if d<.7 else 1.44;q=r.random();mt=pal[r.randrange(7)]
                if q<.35: g=r.uniform(.45,.85);m.lathe([(.05*g,zz),(.09*g,zz+.05*g),(.08*g,zz+.12*g),(.035*g,zz+.19*g),(.05*g,zz+.24*g)],8,r.choice(['gold2','whiteg','bark','cW','gold2',mt]))
                elif q<.6:
                    for f in range(7): m.ball((px+r.uniform(-.07,.07),py+r.uniform(-.07,.07),zz+.17+r.random()*.09),.034,mt if f%3 else 'cW',5,4)
                    m.lathe([(.04,zz),(.055,zz+.16)],7,'cW')
                elif q<.75: m.add(TOY,trans(px,py,zz))
                else: g=r.uniform(.04,.08);m.box(px-g,py-g*1.3,zz,px+g,py+g*1.3,zz+r.uniform(.02,.13),r.choice(['woodr','cream2','bark','gold2',mt]))
            m.tube([V(x+sx*.9,y-1.6,2.45),V(x+sx*.9,y+1.6,2.45)],.02,'bark',4)
            for q in range(13):                                    # garlands and beads hanging at the back
                Y0=y-1.5+q*.25;L=r.uniform(.35,.85);mt=r.choice(['cW','cO','cY','bark','cR','gold2']);m.tube([V(x+sx*.88,Y0,2.45),V(x+sx*.86,Y0+.02,2.45-L),V(x+sx*.86,Y0+.07,2.42-L),V(x+sx*.88,Y0+.10,2.45)],.016,mt,4)
            m.tube([V(x,y,4.6),V(x,y,3.0)],.012,'gold',4);m.ball((x,y,2.92),.1,'glow',8,5)
    return m
def _toy():
    m=Mesh();m.lathe([(.11,0),(.11,.04),(.07,.07),(.05,.13),(.02,.2),(.003,.33)],7,'gold2');return m
TOY=_toy()
def shrine(seed=0):                                         # planetary / donor shrine topped by a slender stupa, 3.4 m plan
    m=Mesh();p=redent(1.55,2,.14)
    m.loft([at_z(p,1.1,0),at_z(p,1.1,.3),at_z(p,1.02,.4),at_z(p,1.02,.75),at_z(p,1.08,.85),at_z(p,1.08,1.0)],'gold2');k=1.12
    for a in range(4):
        with m.at(0,0,0,a*math.pi/2):
            for sx in(-1,1): m.box(sx*k-.26,-k-.26,1,sx*k+.26,-k+.26,3.6,'goldp',bottom=False);m.band(V(sx*k+.2,-k-.262,1.05),V(sx*k+.2,-k-.262,3.3),.4,(0,-1,0),'carved',.025,(-1,0,0));m.box(sx*k-.31,-k-.31,3.3,sx*k+.31,-k+.31,3.45,'gold');m.lathe([(.16,1.0),(.14,3.3)],8,'gold') if False else None
            e=.9 if a==0 else .28;P=[V(-k,-k+e,1),V(k,-k+e,1),V(k,-k+e,3.6),V(-k,-k+e,3.6)];m.face(P,'greenp' if a!=0 else 'glowg');a and m.face(P[::-1],'greenp');spandrel(m,-k+.24,k-.24,-k-.05,3.35,.75)
            m.band(V(-1.5,-1.42,3.5),V(1.5,-1.42,3.5),.3,(0,-1,0));m.band(V(-1.3,-1.60,.42),V(1.3,-1.60,.42),.32,(0,-1,0),'carved',.03);m.crest(V(-1.5,-1.6,1.0),V(-.75,-1.6,1.0),.3,(0,-1,0));m.crest(V(.75,-1.6,1.0),V(1.5,-1.6,1.0),.3,(0,-1,0));gablefront(m,1.0,1.15,-1.5,3.75,.16,.36,panel=True)
            m.horn(V(1.45,-1.45,3.7),(1,-1),1.1)
    m.box(-1.45,-1.45,3.45,1.45,1.45,3.75,'gold2');m.add(buddha(.92),trans(0,-.75,1.0))
    z=3.75
    for a,b,h in((.92,.80,.5),(.76,.64,.5),(.60,.50,.45)): m.loft([at_z(p,a,z),at_z(p,a,z+h*.45),at_z(p,b,z+h*.6),at_z(p,b,z+h)],'gold2');[m.horn(V(x*a*1.25,y*a*1.25,z+h*.4),(x,y),.6) for x in(-1,1) for y in(-1,1)];z+=h
    m.lathe([(.80,z-.02),(.80,z+.10),(.75,z+.14),(.75,z+.20),(.70,z+.23),(.30,z+.23)],18,'gold2');bellspire(m,z+.22,.62,4.3,18,'gold2');return m
def blossom(m,c,d,r,mat,n=7,a0=0.):                         # open flower: two rows of cupped petals round a yellow eye, facing d
    d=unit(V(*d));c=V(*c);u=unit(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(1,0,0)));w=np.cross(d,u);at=lambda a,q,h:c+(u*math.cos(a)+w*math.sin(a))*q*r+d*h*r
    for k,l,h in((0,1.,.22),(.5,.66,.52)):
        for i in range(n): a=a0+(i+k)*2*math.pi/n;e=math.pi/n*1.08;A,B,C,D=at(a,.10,.02),at(a-e,l*.62,h*.6),at(a,l,h),at(a+e,l*.62,h*.6);m.face([A,B,C,D],mat);m.face([D,C,B,A],mat)
    m.face([at(j*math.pi/3,.17,.34) for j in range(6)],'cY')
def bouquet(m,x,y,z,s=0):                                  # vase flowers: stems, blossoms and leaves
    r=random.Random(s*7+3);C=('cW','cY','cR','cW','cP','cY')
    for j in range(9):
        a=j*2.4+s;t=.10+.075*(j%3)*(j>0);h=.30-.055*(j%3)+r.uniform(-.02,.03);p=V(x+math.cos(a)*t,y+math.sin(a)*t,z+h);m.tube([V(x,y,z-.02),V(x+math.cos(a)*t*.4,y+math.sin(a)*t*.4,z+h*.55),p],.004,'cG',3);blossom(m,p,(math.cos(a)*t*4,math.sin(a)*t*4-.25,.75),r.uniform(.052,.072),C[(s+j)%6],7,r.random())
    for j in range(7):
        a=j*.9+s*.7;l=r.uniform(.13,.20);u=V(math.cos(a),math.sin(a),0);v=V(-math.sin(a),math.cos(a),0);b=V(x,y,z+.03);P=[b,b+u*l*.55+V(0,0,l*.75)-v*.028,b+u*l*1.1+V(0,0,l*.85),b+u*l*.55+V(0,0,l*.75)+v*.028];m.face(P,'cG');m.face(P[::-1],'cG')
def tazaung(a,b,eave=5.,tiers=5,tower=.42,walls=False,altar=True,sp=1.6):   # pavilion, half sizes a,b
    m=Mesh();m.box(-a-.5,-b-.5,0,a+.5,b+.5,.25,'white','marble2',False);m.box(-a-.1,-b-.1,.25,a+.1,b+.1,.5,'white','marble2',False)
    nx=max(2,round(2*a/3.6));ny=max(2,round(2*b/3.6));q=.5
    for i in range(nx+1):
        for j in range(ny+1):
            if i in(0,nx) or j in(0,ny): column(m,-a*.95+1.9*a*i/nx,-b*.95+1.9*b*j/ny,q,eave-q,.24,n=10)
    for s in(-1,1):
        for i in range(nx): x0,x1=-a*.95+1.9*a*i/nx,-a*.95+1.9*a*(i+1)/nx;spandrel(m,x0+.3,x1-.3,s*b*.95,eave,.95)
        for j in range(ny): y0,y1=-b*.95+1.9*b*j/ny,-b*.95+1.9*b*(j+1)/ny;spandrel(m,y0+.3,y1-.3,s*a*.95,eave,.95,'y')
    m.box(-a,-b,eave,a,b,eave+.35,'wood');A,B=a+1.1,b+1.1;z=eave+.15;h=min(a,b)*.38
    hip(m,A,B,a*.66,b*.66,z,h);eaves(m,A,B,z-.1,.34,.6)
    for r,(w,d) in enumerate(((a,B),(b,A),(a,B),(b,A))):
        with m.at(0,0,0,r*math.pi/2): gablefront(m,min(w*.5,3.4),min(w*.45,3.0),-d-.25,z,.34,.62)
    z+=h*.9;m.box(-a*.64,-b*.64,z,a*.64,b*.64,z+1.3,'lattb',bottom=False);z+=1.3;A,B=a*.76+.3,b*.76+.3;h=min(a,b)*.30
    hip(m,A,B,a*.36,b*.36,z,h);eaves(m,A,B,z-.1,.28,.5);z+=h*.85;e=min(a,b)*tower
    if a>b*1.6:
        for s in(-1,1):
            with m.at(s*a*.42,0,0): pyatthat(m,e*.62,max(3,tiers-2),z=z-.4,spire=sp)
    m.box(-e*.8,-e*.8,z-.6,e*.8,e*.8,z+.3,'lacq');pyatthat(m,e,tiers,z=z+.3,spire=sp)
    if walls:
        k=.62
        for s in(-1,1): m.box(s*a*k-.15,-b*k,q,s*a*k+.15,b*k,eave,'wood')
        for h in(.5,1.0,2.6,4.2): m.band(V(-a*k-.15,-b*k,q+h),V(-a*k-.15,b*k,q+h),.32,(-1,0,0),'carved',.04);m.band(V(a*k+.15,-b*k,q+h),V(a*k+.15,b*k,q+h),.32,(1,0,0),'carved',.04);m.band(V(-a*k,b*k+.15,q+h),V(a*k,b*k+.15,q+h),.32,(0,1,0),'carved',.04)
        m.box(-a*k,b*k-.15,q,a*k,b*k+.15,eave,'wood')
    if altar:
        yb=b*.62 if walls else b*.55
        if walls: Y=b*k-.17;m.face([V(-a*.46,Y,q+.6),V(a*.46,Y,q+.6),V(a*.46,Y,eave-.5),V(-a*.46,Y,eave-.5)],'greenp');m.band(V(-a*.48,Y,eave-.6),V(a*.48,Y,eave-.6),.42,(0,-1,0));[m.box(x-.16,Y-.12,q,x+.16,Y,eave-.4,'goldp') for x in(-a*.48,-a*.2,a*.2,a*.48)]
        m.box(-a*.5,yb-3.0,q,a*.5,yb-.2,q+.6,'mosaic','gold');m.box(-a*.44,yb-2.65,q+.6,a*.44,yb-.2,q+1.0,'gold2')       # the images themselves are placed by layout.py, unstretched
        for i in range(9): x=-a*.45+a*.9*i/8;m.push(trans(x,yb-2.83,0));m.lathe([(.062,q+.6),(.066,q+.612),(.050,q+.632),(.040,q+.65),(.052,q+.672),(.072,q+.705),(.084,q+.745),(.083,q+.785),(.068,q+.825),(.048,q+.858),(.042,q+.875),(.050,q+.895),(.074,q+.918),(.070,q+.916),(.044,q+.88)],16,'whiteg');m.lathe([(.0855,q+.735),(.0870,q+.745),(.0865,q+.755)],16,'gold');m.pop();bouquet(m,x,yb-2.83,q+.90,i)
    return m
def groof(m,w,ez,h,y0,y1,bh,cr,panel=True):                   # gabled roof running back from a decorated front
    for sx in(-1,1):
        A=[V(sx*w,y0,ez),V(sx*w,y1,ez),V(0,y1,ez+h),V(0,y0,ez+h)];U=[(p[1],abs(p[0])*1.3) for p in A]
        if sx<0: A=A[::-1];U=U[::-1]
        slab(m,A,U);e=V(sx*w,0,ez-.1);m.band(e+V(0,y0,0),e+V(0,y1,0),.4,(sx,0,0));m.crest(e+V(0,y0,.36),e+V(0,y1,.36),.72,(sx,0,0))
    gablefront(m,w,h,y0,ez,bh,cr,panel);m.crest(V(0,y0,ez+h),V(0,y1,ez+h),.8,(1,0,0))
def core(m,D=27,wall='white',shaft='goldp',green=False,towers=True,upper=True):
    """Hall behind every gate front: y 5.9 .. D."""
    for y in np.arange(8.5,D-1,4): [column(m,x,y,0,8.2,.42,green,shaft=shaft) for x in(-5.2,5.2)]
    for s in(-1,1):
        m.box(s*10.6-.2,6,0,s*10.6+.2,D,6.2,wall);m.box(min(s*5.6,s*10.8),5.9,0,max(s*5.6,s*10.8),6.3,6.2,wall)
        for y in range(int((D-8.6)/4.6)): P=[V(s*10.83,8+y*4.6,1.5),V(s*10.83,10.6+y*4.6,1.5),V(s*10.83,10.6+y*4.6,4.4),V(s*10.83,8+y*4.6,4.4)];m.face(P if s>0 else P[::-1],'lattb')
        with m.at(s*8.1,(D+5.8)/2,0):
            q=(D-4.2)/2
            hip(m,4.6,q,*((2.6,q-2.4,5.9,2.3) if upper else (.05,q-4.0,5.9,3.3)));eaves(m,4.6,q,5.8,.4,.75);gablefront(m,2.6,2.7,-q-.2,6.0,.4,.7)
            if upper: m.box(-2.6,-q+2.4,7.9,2.6,q-2.4,9.1,'lattb',bottom=False);hip(m,3.5,q-1.6,1.4,q-4.4,9.0,1.9);eaves(m,3.5,q-1.6,8.9,.34,.62);gablefront(m,2.0,2.1,-q+1.4,9.1,.34,.6)
            if towers:
                for yy,e in((-5.5,1.55),(4.5,1.35)):
                    with m.at(-s*.2,yy,10.3): m.box(-1,-1,-.6,1,1,.4,'lacq');pyatthat(m,e,4,z=.4,spire=1.9)
    c=(D+8.2)/2;h=(D-8.2)/2;m.box(-5.4,8,8.2,5.4,D,8.7,'wood')
    with m.at(0,c,0): m.box(-5.2,-h,8.7,5.2,h,10.4,'lattb',bottom=False);hip(m,6.3,h+1,4.4,h-3,10.3,2.0);eaves(m,6.3,h+1,10.2,.42,.8)
    for s in(-1,1):
        o=(-s,0,0)
        for y in np.arange(8.5,D-1,4): m.box(min(s*10.4,s*10.15),y-.28,0,max(s*10.4,s*10.15),y+.28,5.5,shaft)
        for y in np.arange(10.5,D-3,4):
            m.box(min(s*10.4,s*10.32),y-1.45,.9,max(s*10.4,s*10.32),y+1.45,4.7,'redl')
            for q in(.95,4.35): m.band(V(s*10.32,y-1.45,q),V(s*10.32,y+1.45,q),.3,o,'carved',.05)
            m.band(V(s*10.32,y-.75,1.7),V(s*10.32,y+.75,1.7),2.2,o,'carved',.05)
        m.band(V(s*10.4,6.4,5.4),V(s*10.4,D,5.4),.6,o,'carved',.08);m.band(V(s*10.4,6.4,.1),V(s*10.4,D,.1),.5,o,'carvedw',.05)
    for y in np.arange(10.5,D-3,4): m.tube([V(0,y,8.2),V(0,y,6.3)],.02,'gold',4);m.ball((0,y,6.1),.2,'glow',10,6)
def redden(m,zg=1e9,yc=None):
    """Turn gilt woodwork into dark red carved teak, as on the east gate; parts above zg stay gilded."""
    R=dict(carved='carvedr',fret='fretr',gold2='woodr',roof='roof');c=0
    for i,f in enumerate(m.f):
        if m.m[i] in R and min(m.v[k][2] for k in f)<zg: m.m[i]=R[m.m[i]]
    return m
def wing2(m,s,a0,a1,y,z,wall):                               # window panels on the front walls beside the porch
    x0,x1=sorted((s*a0,s*a1));m.band(V(x0,y,1.2),V(x1,y,1.2),.6,(0,-1,0));m.face([V(x0+.3,y+.01,2.1),V(x1-.3,y+.01,2.1),V(x1-.3,y+.01,4.8),V(x0+.3,y+.01,4.8)],'lattb')
def gateE():
    """East gate (Gyar Tawya street): low porch with flattened lower gable, deva in the upper gable, tall red tower with gilded top."""
    m=Mesh();D=27;H=4.6
    m.box(-11,1,-.02,11,D,.0,'marble2');m.box(-9.9,-4.2,-.02,9.9,1,.0,'marble2')
    core(m,D,'wood',towers=False,upper=False)
    for s in(-1,1): wing2(m,s,6.2,10.2,5.85,0,'wood');spandrel(m,.95,4.1,s*2.95,H,2.0,'y');spandrel(m,s*3.3,s*5.0,4.4,H,2.0);column(m,s*5.4,4.4,0,H,.3)
    for y in(.6,4.4): [column(m,x,y,0,H,.38,shaft='carvedr') for x in(-2.95,2.95)]
    spandrel(m,-2.6,2.6,.6,H,2.7);spandrel(m,-2.6,2.6,4.4,H,1.6)
    m.box(-3.3,.3,H,3.3,8,H+.4,'wood');m.band(V(-3.3,.3,H),V(3.3,.3,H),.42,(0,-1,0))
    # lower gable: two sloping boards joined by a flat one above the arch
    y0=-1.0;a,b=V(4.9,y0,4.05),V(1.25,y0,5.75)
    for s in(-1,1):
        p,q=V(s*a[0],y0,a[2]),V(s*b[0],y0,b[2]);t=unit(q-p);up=V(-t[2],0,t[0]) if t[0]>0 else V(t[2],0,-t[0]);m.band(p,q,.62,(0,-1,0),'carved',.16,up);m.crest(p+up*.58,q+up*.58,.8,(0,-1,0),up);m.horn(p+V(s*.1,-.05,.3),(s,0),1.7)
        m.band(p-V(0,-.25,.32),q-V(0,-.25,.32),.34,(0,-1,0),'carved',.08,up)
        A=[p,V(p[0],7.,p[2]),V(q[0],7.,q[2]),q];A=A if s>0 else A[::-1];slab(m,A,[(v[1],abs(v[0])*1.2) for v in A]);e=V(p[0],0,p[2]-.1);m.band(e+V(0,y0,0),e+V(0,7,0),.36,(s,0,0));m.crest(e+V(0,y0,.33),e+V(0,7,.33),.62,(s,0,0))
        m.box(min(s*2.05,s*2.35),y0+.1,5.9,max(s*2.05,s*2.35),y0+.4,7.1,'gold')
        m.horn(V(s*3.2,y0,5.3),(s,0),1.3)
    m.band(V(-1.3,y0,5.72),V(1.3,y0,5.72),.62,(0,-1,0),'carved',.16);m.box(-2.4,y0+.3,5.7,2.4,6,7.2,'wood')
    groof(m,3.35,6.6,2.7,-1.2,6,.55,.8)
    for s in(-1,1):                                          # two low side roofs that show either side of the upper gable
        with m.at(s*5.3,5.2,0): hip(m,2.6,3.2,1.2,1.6,6.3,1.5);eaves(m,2.6,3.2,6.2,.36,.66)
    with m.at(0,7.2,0): m.box(-3,-3,7,3,3,9.2,'lacq',bottom=False);z8=8.9;top=pyatthat(m,3.9,8,.785,1.5,z=z8,th=1.12)
    redden(m,z8+1.12*1.08*5)
    for s in(-1,1):                                          # plinths for the guardians and white newels beside the steps
        m.box(s*7-2.35,-3.7,0,s*7+2.35,3.6,1.15,'white');m.box(s*7-2.45,-3.8,1.0,s*7+2.45,3.7,1.17,'white')
        for x,y in((3.9,-5.1),(5.6,-5.1),(7.3,-5.1),(9.0,-5.1)): m.box(s*x-.34,y-.34,0,s*x+.34,y+.34,1.7,'white');m.box(s*x-.44,y-.44,1.7,s*x+.44,y+.44,1.85,'white');m.lathe_=None;m.push(trans(s*x,y,1.85));m.lathe([(.34,0),(.38,.12),(.2,.3),(.26,.42),(.12,.62),(.02,.85)],10,'white');m.pop()
        m.box(min(s*3.9,s*9.3),-5.25,0,max(s*3.9,s*9.3),-4.95,1.1,'white')
    print('gate top',round(top,1));return m
def lobed(m,w,h,y,z,bh=.8,cr=.95):                           # gilt gable in two swept lobes a side, spirit in a niche; faces -y
    o=(0,-1,0);y2=y-.10
    for s in(-1,1):
        for (x0,z0),(x1,z1),k,yy in(((w,0),(w*.38,h*.40),1.,y),((w*.58,h*.40),(0,h),.92,y2)):
            P=[V(s*(x0+(x1-x0)*t),yy,z+z0+(z1-z0)*t-(z1-z0)*.20*math.sin(math.pi*t)) for t in np.linspace(0,1,5)]
            for p,q in zip(P,P[1:]):
                t=unit(q-p);up=V(-t[2],0,t[0]) if t[0]>0 else V(t[2],0,-t[0]);m.band(p-t*.04,q+t*.04,bh*k,o,'carved',.16,up);m.crest(p+up*bh*k*.92,q+up*bh*k*.92,cr*k,o,up)
                m.band(p-up*bh*.42+V(0,.08,0),q-up*bh*.42+V(0,.08,0),bh*.42,o,'gold2',.06,up)
            m.horn(P[0]+V(s*.1,-.08,bh*.35),(s,0),cr*(2.5 if k==1. else 2.0));m.horn(P[0]+V(-s*.35,-.10,bh*.6),(s,0),cr*1.5);m.ball(P[0]+V(0,-.12,bh*.4),(bh*.42,.1,bh*.42),'gold',10,6)
    A=V(0,y2,z+h);m.horn(A+V(0,-.08,bh*.6),(.01,0),cr*2.7,lean=.02);m.ball(A+V(0,-.12,bh*.5),(bh*.6,.12,bh*.7),'gold',10,6)
    m.face([V(-w+.1,y+.18,z),V(w-.1,y+.18,z),V(w*.45,y+.18,z+h*.45),V(0,y+.18,z+h),V(-w*.45,y+.18,z+h*.45)],'gold2')
    q=[V(-w*.62,y+.14,z+bh*.8),V(w*.62,y+.14,z+bh*.8),V(w*.30,y+.14,z+h*.52),V(0,y+.14,z+h*.86),V(-w*.30,y+.14,z+h*.52)];m.face(q,'gold2')
    for s in(-1,1): m.push(trans(s*w*.30,0,0));rosette(m,y+.06,z+h*.36,h*.15,-1);m.pop();m.push(trans(s*w*.50,0,0));rosette(m,y+.06,z+h*.27,h*.09,-1);m.pop()
    m.band(V(-w+.2,y+.1,z-.12),V(w-.2,y+.1,z-.12),bh*.85,o,'carved',.08)
    n=h*.60;m.box(-n*.27,y-.02,z+bh*.6,n*.27,y+.12,z+bh*.6+n*.92,'gold2');m.face([V(-n*.19,y-.03,z+bh*.7),V(n*.19,y-.03,z+bh*.7),V(n*.19,y-.03,z+bh*.6+n*.72),V(0,y-.03,z+bh*.6+n*.88),V(-n*.19,y-.03,z+bh*.6+n*.72)],'lacq')
    deva(m,y-.14,z+bh*.62,n*.80);gablefront(m,n*.36,n*.34,y-.05,z+bh*.6+n*.80,.10,.22,panel=False)
def balus(m,p,q,z=0,h=.95):                                  # white turned balustrade
    p,q=V(*p,z),V(*q,z);L=np.linalg.norm(q-p);t=(q-p)/L;r=math.atan2(t[1],t[0])
    with m.at(p[0],p[1],z,r):
        m.box(0,-.14,0,L,.14,.16,'white',bottom=False);m.box(0,-.13,h-.13,L,.13,h,'white')
        for i in range(int(L/.27)):
            m.push(trans((i+.5)*L/int(L/.27),0,.16));m.lathe([(.07,0),(.09,.10),(.10,.22),(.05,.40),(.06,h-.29)],6,'white');m.pop()
def pole(m,x,y,z,h=2.2):                                     # thin ridge pole with a small vane
    m.tube([V(x,y,z),V(x,y,z+h)],.028,'black',4);m.ball((x,y,z+h*.70),(.10,.10,.14),'gold',6,4);m.face([V(x,y,z+h*.76),V(x+.28,y,z+h*.80),V(x+.28,y,z+h*.90),V(x,y,z+h*.86)],'gold2');m.face([V(x,y,z+h*.86),V(x+.28,y,z+h*.90),V(x+.28,y,z+h*.80),V(x,y,z+h*.76)],'gold2')
NC=15.2                                                      # crossing of the four arms, metres uphill from the gate line
def gateN():
    """North gate (Arzani road): open cross-shaped pavilion. Plan from OSM way 444334691: porch 11 m, body 19 m, arms 26 m wide."""
    m=Mesh();D=27;H=5.2
    for x,y0,y1 in((5.9,1,5.3),(9.6,5.3,10),(13.3,10,20.6),(11,20.6,D)): m.box(-x,y0,-.02,x,y1,0,'marble2')
    col=lambda x,y,r=.36: column(m,x,y,0,H,r,True,shaft='redl')
    for s in(-1,1):
        for x,y in((2.9,2.4),(5.4,2.4),(2.9,5.7),(5.4,5.7),(9.1,5.7),(9.1,10.3),(12.8,10.3),(12.8,13.2),(12.8,17.2),(12.8,20.2),(9.1,20.2)): col(s*x,y)
        for y in(10.3,20.2): column(m,s*5.4,y,0,H,.42,True,shaft='redl')
        for x0,y0,x1,y1 in((5.4,2.7,5.4,5.4),(5.7,5.7,8.8,5.7),(9.1,6,9.1,10),(9.4,10.3,12.5,10.3),(12.8,10.6,12.8,12.9),(12.8,17.5,12.8,19.9),(9.4,20.2,12.5,20.2)): balus(m,(s*x0,y0),(s*x1,y1))
        if s<0: balus(m,(-12.8,13.5),(-12.8,16.9))
        spandrel(m,s*3.2,s*5.1,2.4,H,1.1);spandrel(m,s*5.7,s*8.8,5.7,H,1.2);spandrel(m,2.7,5.4,s*5.4,H,1.1,'y');spandrel(m,6,10,s*9.1,H,1.3,'y');spandrel(m,s*9.4,s*12.5,10.3,H,1.2)
        for a,b in((10.6,12.9),(13.5,16.9),(17.5,19.9)): spandrel(m,a,b,s*12.8,H,1.2,'y')
        m.box(min(s*5.2,s*5.6),2.1,H-.02,max(s*5.2,s*5.6),6,H+.35,'wood');m.box(min(s*8.9,s*9.3),5.5,H-.02,max(s*8.9,s*9.3),10.5,H+.35,'wood');m.box(min(s*12.6,s*13),10,H-.02,max(s*12.6,s*13),20.5,H+.35,'wood')
        for y in(5.7,10.3,20.2): m.box(min(s*5.2,s*(9.3 if y<6 else 13)),y-.2,H-.02,max(s*5.2,s*(9.3 if y<6 else 13)),y+.2,H+.35,'wood')
        # hall leading to the stairs
        m.box(s*10.6-.2,20.4,0,s*10.6+.2,D,5.6,'white');m.box(min(s*7.6,s*10.8),20.5,0,max(s*7.6,s*10.8),20.9,5.6,'white')
        for y in(23,26.5): column(m,s*5.2,y,0,4.9,.42,True,shaft='redl')
        m.band(V(s*10.4,20.9,4.9),V(s*10.4,D,4.9),.6,(-s,0,0),'carved',.08);m.band(V(s*10.4,20.9,.1),V(s*10.4,D,.1),.5,(-s,0,0),'carvedw',.05)
        P=[V(s*10.83,21.6,1.4),V(s*10.83,25.8,1.4),V(s*10.83,25.8,4.0),V(s*10.83,21.6,4.0)];m.face(P if s>0 else P[::-1],'lattb')
    spandrel(m,-2.6,2.6,2.4,H,1.5);m.box(-5.6,2.2,H-.02,5.6,2.6,H+.35,'wood')
    # wide skirt over the body and the hall
    with m.at(0,12.9,0): hip(m,10.5,8.4,6.0,3.6,H+.15,2.7);eaves(m,10.5,8.4,H,.42,.75)
    with m.at(0,23.4,0): hip(m,11.9,4.0,7.2,2.6,4.9,2.6);eaves(m,11.9,4.0,4.8,.38,.7)
    # telescoped roofs: porch and side arms
    for r,d0,d1,w in((0,NC-1.5,NC-5.2,5.75),(math.pi/2,14.2,10.6,5.7),(-math.pi/2,14.2,10.6,5.7)):
        with m.at(0,NC,0,r):
            groofb(m,w,H+.1,3.5,-d0,-2.5);lobed(m,w,3.5,-d0,H+.1)
            m.box(-3.7,-d1+.5,7.0,3.7,-2,7.75,'lattb',bottom=False);groofb(m,4.3,7.5,2.9,-d1,-1.5);lobed(m,4.3,2.9,-d1,7.5,.62,.8)
            for q in(-1,1): pole(m,q*(w-.3),-d0-.1,H+1.9);pole(m,q*4.0,-d1-.1,8.9,2.4)
            pole(m,0,-d0+2.2,8.7,2.4);pole(m,0,-d1+2.4,10.3,2.2)
    m.box(-3.7,17,7,3.7,D-.2,7.75,'lattb',bottom=False);groofb(m,4.3,7.5,2.9,D,16.5)
    m.box(-6.2,26.7,4.95,6.2,26.95,8.5,'white')
    # tower: masonry pier with gilt corners, three broad storeys, a small stack, spire
    with m.at(0,NC,0):
        m.box(-1.9,-1.9,7,1.9,1.9,10.5,'white',bottom=False)
        for x in(-1,1):
            for y in(-1,1): m.box(x*1.75-.28,y*1.75-.28,7,x*1.75+.28,y*1.75+.28,10.5,'goldp')
        zs=(10.6,13.0,15.1,16.9)
        for i,e in enumerate((3.35,2.75,2.0)):
            z,zn=zs[i],zs[i+1];h=(zn-z)*.50;d=.12*e+.05;cr=.20*e;hip(m,e,e,e*.58,e*.58,z,h,seg=3);eaves(m,e,e,z-d*.3,d,cr)
            for q in range(4):
                with m.at(0,0,0,q*math.pi/2): gablefront(m,e*.40,e*.34,-e*1.02,z+d*.4,e*.09+.03,cr*.6);pole(m,e*.86,-e*.86,z+cr*1.2,1.7)
            k=e*.55;m.box(-k,-k,z+h*.85,k,k,zn+.05,'lacq',bottom=False)
            for q in range(4):
                with m.at(0,0,0,q*math.pi/2): [m.box(t*k-.13,-k-.10,z+h*.85,t*k+.13,-k+.1,zn+.05,'gold') for t in(-1,-.33,.33,1)];m.band(V(-k,-k-.02,zn-.42),V(k,-k-.02,zn-.42),.36,(0,-1,0))
        top=pyatthat(m,1.3,3,.80,5.2,z=16.9,th=.85)
    # small second tower where the hall meets the stairs
    with m.at(0,24.2,0): m.box(-1.1,-1.1,9.4,1.1,1.1,11,'lacq',bottom=False);pyatthat(m,1.6,4,.80,1.9,z=10.9)
    # steps of the west arm with curled gilt parapets
    for i in range(12): m.box(13.3+.36*i,13.4,-2.3,13.3+.36*(i+1),17,-.17*(i+1),'stepw',bottom=False)
    for y in(13.1,17.3):
        P=[V(13.0,y,.95),V(13.6,y,.55),V(14.6,y,-.15),V(15.8,y,-.95),V(16.9,y,-1.35),V(17.8,y,-1.25),V(18.2,y,-.75),V(17.8,y,-.4),V(17.45,y,-.7)]
        for a,b in zip(P[:6],P[1:6]):
            for q in(y-.2,y+.2): F=[V(a[0],q,-2.3),V(b[0],q,-2.3),V(b[0],q,b[2]),V(a[0],q,a[2])];m.face(F if q<y else F[::-1],'cream')
        m.tube(P,[.20,.22,.24,.27,.30,.30,.26,.20,.10],'cream',8);m.tube([p+V(0,0,.24) for p in P[:6]],.06,'gold',5)
    for y in(12.2,18.2,6.6,8.8): m.tube([V(0,y,8.3 if y>10 else H+.1),V(0,y,4.4)],.02,'gold',4);m.ball((0,y,4.25),.2,'glow',10,6)
    print('gate top',round(top,1));return m
def groofb(m,w,ez,h,y0,y1):                                  # roof slopes and eaves only, y0 is the open end
    for sx in(-1,1):
        a,b=min(y0,y1),max(y0,y1);A=[V(sx*w,a,ez),V(sx*w,b,ez),V(0,b,ez+h),V(0,a,ez+h)];U=[(p[1],abs(p[0])*1.3) for p in A]
        if sx<0: A=A[::-1];U=U[::-1]
        slab(m,A,U);e=V(sx*w,0,ez-.1);m.band(e+V(0,a,0),e+V(0,b,0),.4,(sx,0,0));m.crest(e+V(0,a,.36),e+V(0,b,.36),.72,(sx,0,0))
    m.crest(V(0,min(y0,y1),ez+h),V(0,max(y0,y1),ez+h),.8,(1,0,0))
def archwall(m,x0,x1,top,xc,w,zs,za,y,mat,dep=.7,z0=0,n=12):   # wall in the plane y, facing -y, with a pointed arch opening
    A=lambda x:zs+(za-zs)*(1-min(1,abs(x-xc)/w)**1.7)
    xs=sorted({x0,x1,xc-w,xc+w,*[xc+w*i/n for i in range(-n,n+1)],*np.linspace(x0,x1,9)})
    for a,b in zip(xs,xs[1:]):
        if b-a<1e-6: continue
        q=abs((a+b)/2-xc)<w;za_,zb_=(A(a),A(b)) if q else (z0,z0);m.face([V(a,y,za_),V(b,y,zb_),V(b,y,top(b)),V(a,y,top(a))],mat)
        if q: m.face([V(a,y+dep,za_),V(b,y+dep,zb_),V(b,y,zb_),V(a,y,za_)],mat)
    for s in(-1,1): P=[V(xc+s*w,y,z0),V(xc+s*w,y+dep,z0),V(xc+s*w,y+dep,zs),V(xc+s*w,y,zs)];m.face(P[::-1] if s>0 else P,mat)
    for r,k in((.09,1.0),(.06,1.12)): m.tube([V(xc+w*k*i/n,y-.05,A(xc+w*i/n)+(k-1)*2.2) for i in range(-n,n+1)],r,'gold',6)
    return A
def ogee(m,xc,w,zs,za,y,cr,bh=.34):                          # flamed gilt hood over an arch
    f=lambda t:zs+(za-zs)*(1-abs(t))**.72*(1-.16*math.sin(math.pi*abs(t)));N=7
    for s in(-1,1):
        P=[V(xc+s*w*(1-i/N),y,f(1-i/N)) for i in range(N+1)]
        for p,q in zip(P,P[1:]):
            t=unit(q-p);up=V(-t[2],0,t[0]) if t[0]>0 else V(t[2],0,-t[0]);m.band(p,q,bh,(0,-1,0),'carved',.14,up);m.crest(p+up*bh*.9,q+up*bh*.9,cr,(0,-1,0),up)
        m.horn(P[0]+V(s*.05,-.05,.1),(s,0),cr*2.0);m.ball(P[0]+V(0,-.1,.1),(bh*.8,.12,bh*.8),'gold',10,6)
    m.horn(V(xc,y-.06,za+bh*.6),(.01,0),cr*3,lean=.02)
def pilaster(m,x,y,h,w=.32): m.box(x-w,y-.16,0,x+w,y+.1,.9,'redl');m.box(x-w*.8,y-.12,.9,x+w*.8,y+.1,h-.5,'goldp');m.band(V(x-w,y-.1,h-.5),V(x+w,y-.1,h-.5),.5,(0,-1,0),'carved',.1);m.box(x-w*1.15,y-.24,h,x+w*1.15,y+.1,h+.16,'gold')
def naga(m,s,x,y):                                           # green crested dragon running down beside the steps
    P=[V(s*x,y+3.6,2.2),V(s*(x+.1),y+2.4,1.75),V(s*x,y+1.2,1.0),V(s*(x-.1),y+.2,.95),V(s*x,y-.6,1.35),V(s*x,y-.8,2.1),V(s*x,y-1.25,2.45)];Q=[]
    for i in range(len(P)-1):
        for t in(0,.34,.67): Q.append(P[i]*(1-t)+P[i+1]*t)
    Q.append(P[-1]);R=[.10+.22*math.sin(math.pi*min(1,(i+1)/len(Q)*.95)) for i in range(len(Q))];m.tube(Q,R,'nagag',10)
    for i in range(2,len(Q)-2): m.horn(Q[i]+V(0,.05,R[i]*.8),(0,1),.42,'gold',.07)
    h=P[-1];m.ball(h,(.22,.36,.2),'nagag',12,8);m.ball(h+V(0,-.36,-.04),(.15,.24,.1),'gold',10,6);m.horn(h+V(0,.12,.12),(0,1),1.0,'gold',.12);[m.ball(h+V(q*.17,-.12,.1),.06,'whiteg',8,6) for q in(-1,1)]
def gateW():
    """West gate: cream masonry front with one great pointed arch under a steep gilt gable; three gilt towers behind."""
    m=Mesh();D=36;y=.0
    m.box(-11,1,-.02,11,D,.0,'marble2');m.box(-8,-5.5,-.02,8,1,.0,'marble2')
    core(m,D,'cream3',shaft='redl',towers=False,upper=False)
    gt=lambda x:(lambda t:7.62+5.1*(1-t)**.72*(1-.16*math.sin(math.pi*t)))(min(1,abs(x)/3.9))   # follows the gilt hood
    archwall(m,-3.4,3.4,gt,0,2.15,4.9,7.3,y,'cream3',1.1);m.box(-3.4,y,-.02,-2.15,y+.02,.0,'cream3')
    for s in(-1,1):
        m.box(min(s*3.15,s*3.4),y+.02,0,max(s*3.15,s*3.4),6,7.4,'cream3');pilaster(m,s*3.35,y,7.6,.34);pilaster(m,s*2.45,y,5.0,.24)
        with m.at(s*2.9,y-.9,0):                             # little guardian niches at the foot of the piers
            m.box(-.5,-.4,0,.5,.6,.95,'gold2');m.box(-.42,.3,.95,.42,.6,2.6,'gold2');[m.box(q*.36-.07,-.34,.95,q*.36+.07,-.2,2.5,'gold') for q in(-1,1)];deva(m,.05,.95,1.3);m.push(trans(0,-.38,0));ogee(m,0,.5,2.5,3.4,0,.18,.14);m.pop();m.box(-.5,-.36,2.45,.5,.6,2.6,'gold2')
        # receding side walls with an arched window over a door
        x0,x1=sorted((s*3.4,s*7.6));xc=s*5.5;t2=lambda x:7.7
        archwall(m,x0,x1,t2,xc,.95,4.9,6.0,y+1.3,'cream3',.35,z0=3.1);m.box(x0,y+1.3,2.6,x1,y+1.7,3.1,'cream3')
        for u0,u1 in((x0,xc-.8),(xc+.8,x1)): m.box(u0,y+1.3,0,u1,y+1.7,2.6,'cream3')
        m.face([V(xc-.95,y+1.62,3.1),V(xc+.95,y+1.62,3.1),V(xc+.95,y+1.62,6.0),V(xc-.95,y+1.62,6.0)],'greenl');m.face([V(xc-.8,y+1.6,0),V(xc+.8,y+1.6,0),V(xc+.8,y+1.6,2.6),V(xc-.8,y+1.6,2.6)],'black')
        for q in(-1,0,1): m.box(xc+q*.5-.04,y+1.5,3.1,xc+q*.5+.04,y+1.6,5.4,'nagag')
        m.band(V(xc-1.1,y+1.28,2.7),V(xc+1.1,y+1.28,2.7),.45,(0,-1,0));ogee(m,xc,1.45,5.4,7.1,y+1.2,.42,.26);[pilaster(m,xc+q*1.35,y+1.3,5.2,.2) for q in(-1,1)];pilaster(m,s*7.4,y+1.3,7.2,.24)
        m.box(s*7.6-.15,y+1.3,0,s*7.6+.15,6.2,7.7,'cream3');m.band(V(x0,y+1.25,7.5),V(x1,y+1.25,7.5),.6,(0,-1,0),'carved',.18);m.crest(V(x0,y+1.2,8.05),V(x1,y+1.2,8.05),.4,(0,-1,0));m.band(V(s*7.75,y+1.3,7.5),V(s*7.75,6.5,7.5),.6,(s,0,0),'carved',.12)
        A=[V(s*7.7,y+1.2,8.0),V(s*7.7,8,8.0),V(s*2.6,8,10.6),V(s*2.6,y+1.2,10.6)];A=A if s>0 else A[::-1];m.face(A,'roof',[(v[1],abs(v[0])*1.2) for v in A]);P=[V(s*7.6,y+1.35,7.7),V(s*2.6,y+1.35,7.7),V(s*2.6,y+1.35,10.5)];m.face(P if s<0 else P[::-1],'cream3')
        wing2(m,s,8.2,10.2,5.85,0,'cream3');naga(m,s,7.6,-6.4);m.box(min(s*7.25,s*7.95),-6.2,0,max(s*7.25,s*7.95),1.2,.8,'cream3');m.band(V(s*7.2,-6.2,.75),V(s*7.2,1.2,.75),.3,(-s,0,0))
        m.box(s*11.3-2.75,-5.2,0,s*11.3+2.75,3.4,.62,'plinthg');m.band(V(s*11.3-2.75,-5.2,.5),V(s*11.3+2.75,-5.2,.5),.18,(0,-1,0),'gold2',.05)
    ogee(m,0,2.75,5.1,9.0,y-.15,.62,.42);ogee(m,0,3.9,7.5,12.6,y-.3,.85,.6)
    for s in(-1,1): A=[V(s*3.7,y-.3,7.5),V(s*3.7,10,7.5),V(0,10,12.3),V(0,y-.3,12.3)];A=A if s>0 else A[::-1];m.face(A,'roof',[(v[1],abs(v[0])*1.4) for v in A])
    m.crest(V(0,.4,12.4),V(0,10,12.4),.7,(1,0,0))
    for x,yy,e,n,z,th in((0,13.5,3.5,7,12.6,.98),(-4.6,17,1.7,5,11.4,.72),(4.6,17,1.7,5,11.4,.72)):
        with m.at(x,yy,0): m.box(-e*.8,-e*.8,8,e*.8,e*.8,z+.1,'cream3',bottom=False);top=pyatthat(m,e,n,.80,1.45,z=z,th=th);print('gate top',round(top,1)) if x==0 else None
    for z in(5.6,): m.tube([V(0,3.2,7.2),V(0,3.2,z)],.02,'gold',4);m.ball((0,3.2,z-.2),.24,'glow',10,6)
    return m
def gate():
    """Southern gate hall. Origin: front centre on the forecourt; uphill +y; length 27 m."""
    m=Mesh();H=5.5;D=27
    m.box(-11,1,-.02,11,D,.0,'marble2');m.box(-6,-.6,-.02,6,1,.0,'marble2')
    for y in(.6,4.4): [column(m,x,y,0,H,.36) for x in(-5,-1.9,1.9,5)]
    for y in(8.5,12.5,16.5,20.5,24.5): [column(m,x,y,0,8.2 if y>8 else H,.42) for x in(-5.2,5.2)]
    for x0,x1 in((-4.7,-2.2),(-1.55,1.55),(2.2,4.7)): spandrel(m,x0,x1,.6,H,1.5)
    for s in(-1,1): spandrel(m,.95,4.1,s*5,H,1.3,'y')
    m.box(-5.4,.3,H,5.4,4.8,H+.45,'wood');m.band(V(-5.4,.3,H),V(5.4,.3,H),.45,(0,-1,0));m.box(-2.2,-.02,H-.65,2.2,.12,H-.05,'redl')
    m.band(V(-2.0,-.02,H-.52),V(2.0,-.02,H-.52),.36,(0,-1,0),'carved',.02)
    # telescoping gables, lowest in front
    def groof(w,ez,h,y0,y1,bh,cr):
        for sx in(-1,1):
            A=[V(sx*w,y0,ez),V(sx*w,y1,ez),V(0,y1,ez+h),V(0,y0,ez+h)];U=[(p[1],abs(p[0])*1.3) for p in A]
            if sx<0: A=A[::-1];U=U[::-1]
            slab(m,A,U);e=V(sx*w,0,ez-.1);m.band(e+V(0,y0,0),e+V(0,y1,0),.4,(sx,0,0));m.crest(e+V(0,y0,.36),e+V(0,y1,.36),.72,(sx,0,0))
        gablefront(m,w,h,y0,ez,bh,cr);m.crest(V(0,y0,ez+h),V(0,y1,ez+h),.8,(1,0,0))
    groof(7.0,4.7,5.0,-1.4,5.5,.72,1.05);groof(6.0,7.1,4.5,1.6,9,.62,.95);groof(5.0,9.6,3.8,4.4,12,.55,.85)
    # main hall walls and wings
    for s in(-1,1):
        m.box(s*10.6-.2,6,0,s*10.6+.2,D,6.2,'white');m.box(min(s*5.6,s*10.8),5.9,0,max(s*5.6,s*10.8),6.3,6.2,'white')
        for y in range(4): P=[V(s*10.83,8+y*4.6,1.5),V(s*10.83,10.6+y*4.6,1.5),V(s*10.83,10.6+y*4.6,4.4),V(s*10.83,8+y*4.6,4.4)];m.face(P if s>0 else P[::-1],'lattb')
        m.band(V(s*6.2,5.85,1.2),V(s*10.2,5.85,1.2),.6,(0,-1,0));P=[V(s*6.6,5.86,2.1),V(s*9.8,5.86,2.1),V(s*9.8,5.86,4.8),V(s*6.6,5.86,4.8)];m.face(P if s>0 else P[::-1],'lattb')
        with m.at(s*8.1,16.4,0):
            hip(m,4.6,11.4,2.6,9,5.9,2.3);eaves(m,4.6,11.4,5.8,.4,.75)
            gablefront(m,2.6,2.7,-11.6,6.0,.4,.7)
            m.box(-2.6,-9,7.9,2.6,9,9.1,'lattb',bottom=False);hip(m,3.5,9.8,1.4,7,9.0,1.9);eaves(m,3.5,9.8,8.9,.34,.62);gablefront(m,2.0,2.1,-10,9.1,.34,.6)
            with m.at(-s*.2,-5.5,10.3): m.box(-1,-1,-.6,1,1,.4,'lacq');pyatthat(m,1.55,4,z=.4,spire=1.9)
            with m.at(-s*.2,4.5,10.3): m.box(-1,-1,-.6,1,1,.4,'lacq');pyatthat(m,1.35,4,z=.4,spire=1.9)
    m.box(-5.4,8,8.2,5.4,D,8.7,'wood');hip(m,6.2,10.5,3.4,6,10.6,2.0)if False else None
    with m.at(0,17.6,0): m.box(-5.2,-9.4,8.7,5.2,9.4,10.4,'lattb',bottom=False);hip(m,6.3,10.4,4.4,6.4,10.3,2.0);eaves(m,6.3,10.4,10.2,.42,.8)
    # stacked gables climbing towards the tower
    for i in range(5): gablefront(m,3.9-.48*i,3.3-.36*i,6.6+.95*i,11.2+1.15*i,.42-.03*i,.72-.07*i)
    for s in(-1,1):
        o=(-s,0,0)
        for y in np.arange(8.5,25,4): m.box(min(s*10.4,s*10.15),y-.28,0,max(s*10.4,s*10.15),y+.28,5.5,'goldp')
        for y in np.arange(10.5,24,4):
            m.box(min(s*10.4,s*10.32),y-1.45,.9,max(s*10.4,s*10.32),y+1.45,4.7,'redl')
            for q in(.95,4.35): m.band(V(s*10.32,y-1.45,q),V(s*10.32,y+1.45,q),.3,o,'carved',.05)
            m.band(V(s*10.32,y-.75,1.7),V(s*10.32,y+.75,1.7),2.2,o,'carved',.05)
        m.band(V(s*10.4,6.4,5.4),V(s*10.4,D,5.4),.6,o,'carved',.08);m.band(V(s*10.4,6.4,.1),V(s*10.4,D,.1),.5,o,'carvedw',.05)
    # great tower
    with m.at(0,13,0): m.box(-3.6,-3.6,10.8,3.6,3.6,12.0,'lacq',bottom=False);top=pyatthat(m,4.4,7,.805,1.7,z=11.9,step=.54)
    for y in(2.5,10.5,14.5,18.5,22.5): m.tube([V(0,y,8.2 if y>8 else 5.4),V(0,y,6.3 if y>8 else 4.7)],.02,'gold',4);m.ball((0,y,6.1 if y>8 else 4.55),.2,'glow',10,6)
    print('gate top',round(top,1));return m
