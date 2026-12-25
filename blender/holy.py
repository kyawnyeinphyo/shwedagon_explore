"""Things people come to the terrace for: great bells, planetary posts with their animals, lamp racks, the hair-relic well,
the Dhammazedi slabs, the footprint, bodhi trees and the victory ground. Every function returns a Mesh, origin on the floor, front to -y."""
import math, random, numpy as np
from geo import *
import parts as K, flora as F
from people import sm,el,cap,nets
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def _s(m,f,lo,hi,h,mat,k=.5,s=2): from_=__import__('image')._put;v,F=nets(f,lo,hi,h);from_(m,v,F,mat,k,s)
def chain(p,P,R,k=.02):
    d=None
    for a,b,r0,r1 in zip(P,P[1:],R,R[1:]): c=cap(p,a,b,r0,r1);d=c if d is None else sm(d,c,k)
    return d
def ab(p): q=p.copy();q[...,0]=np.abs(q[...,0]);return q
# ---------------------------------------------------------------- animals of the eight weekdays, about 0.55 m high
def legs(q,X,ys,zt,r0,r1,foot,k=.03,d=None):
    for y in ys:
        L=sm(cap(q,(X,y,zt),(X*1.05,y+.012,zt*.48),r0,r1),cap(q,(X*1.05,y+.012,zt*.48),(X*1.03,y,.035),r1,r1*.92),.02);L=sm(L,el(q,(X*1.03,y-.022,.024),(foot,foot*1.35,.026)),.015);d=L if d is None else sm(d,L,k)
    return d
def tiger():
    m=Mesh()
    def f(p):
        q=ab(p);d=sm(el(p,(0,-.12,.300),(.098,.135,.115)),el(p,(0,.12,.295),(.090,.150,.100)),.09);d=sm(d,legs(q,.062,(-.15,.19),.25,.046,.030,.034),.035)
        d=sm(d,cap(p,(0,-.17,.35),(0,-.28,.425),.078,.074),.05);d=sm(d,el(p,(0,-.305,.445),(.083,.082,.078)),.03);d=sm(d,el(p,(0,-.375,.420),(.048,.050,.040)),.025);d=sm(d,el(q,(.040,-.335,.425),(.038,.040,.035)),.02)
        d=sm(d,el(q,(.058,-.285,.520),(.026,.013,.030)),.012);d=sm(d,chain(p,[(0,.25,.32),(0,.35,.29),(.02,.41,.36),(.03,.38,.47)],[.026,.021,.018,.015]),.02);return d
    def c(v):
        x,y,z=v
        if y<-.36 and z<.425: return 'gold'
        if z<.215 and abs(y)<.13 or (z<.24 and abs(x)<.03): return 'gold'
        w=math.sin(y*78+math.sin(z*30+abs(x)*24)*1.15);return 'bronze' if w>.62 and y>-.35 else 'gold2'
    _s(m,f,(-.16,-.45,-.01),(.16,.46,.58),.0045,c,.42)
    for s in(-1,1): m.ball((s*.034,-.372,.462),.0105,'cY',10,7);m.ball((s*.0345,-.381,.462),.006,'black',8,5)
    m.ball((0,-.425,.432),(.014,.010,.009),'pinkm',8,5);return m
def lion():
    m=Mesh()
    def f(p):
        q=ab(p);d=sm(cap(p,(0,.17,.13),(0,-.10,.33),.115,.095),el(q,(.075,.12,.10),(.062,.12,.095)),.05);d=sm(d,cap(q,(.062,-.135,.31),(.066,-.155,.04),.044,.033),.03);d=sm(d,el(q,(.066,-.185,.024),(.040,.055,.026)),.02);d=sm(d,el(q,(.105,.00,.022),(.036,.075,.024)),.02)
        r=np.arctan2(p[...,0],p[...,2]-.43);mane=el(p,(0,-.13,.43),(.135,.105,.150))-.008*np.sin(r*15+p[...,1]*40);d=sm(d,mane,.03);d=sm(d,el(p,(0,-.205,.455),(.080,.070,.082)),.02);d=sm(d,el(p,(0,-.270,.425),(.052,.046,.040)),.02);d=sm(d,el(q,(.072,-.165,.548),(.024,.014,.024)),.01)
        return sm(d,chain(p,[(0,.27,.07),(.10,.33,.05),(.15,.27,.12),(.13,.24,.22)],[.022,.018,.016,.026]),.02)
    def c(v): r=(v[1]>-.215 and v[2]>.27 and math.hypot(v[0],v[2]-.43)>.092 and v[1]<-.02);return 'gold' if r or (v[1]>.2 and v[2]>.17) else 'gold2'
    _s(m,f,(-.2,-.35,-.01),(.2,.37,.62),.0058,c,.45)
    for s in(-1,1): m.ball((s*.034,-.268,.470),.0115,'whiteg',10,7);m.ball((s*.035,-.277,.470),.0062,'black',8,5)
    m.ball((0,-.314,.440),(.016,.010,.010),'black',8,5)
    for s in(-1,1):
        with m.at(s*.020,-.300,.398): m.push(scale(1,1,-1));m.lathe([(.006,0),(.004,.012),(.0006,.024)],7,'whiteg');m.pop()
    return m
def elephant(tusk):
    m=Mesh();A='gold2'
    def f(p):
        q=ab(p);d=sm(el(p,(0,.06,.335),(.135,.215,.150)),el(p,(0,-.10,.335),(.120,.130,.135)),.07);d=sm(d,legs(q,.078,(-.13,.20),.27,.056,.045,.046),.035)
        d=sm(d,el(p,(0,-.245,.425),(.092,.090,.105)),.045);d=sm(d,el(q,(.036,-.235,.505),(.045,.055,.040)),.03);d=sm(d,chain(p,[(0,-.31,.405),(0,-.375,.31),(0,-.385,.19),(0,-.365,.11),(0,-.395,.075)],[.052,.040,.030,.023,.019])-.0022*np.sin(p[...,2]*190),.025)
        ear=el(q-np.array((.0,.0,.0)),(.135,-.185,.405),(.075,.018,.098));ear=np.maximum(ear,-(q[...,0]-.055));d=sm(d,ear,.012);return sm(d,chain(p,[(0,.27,.38),(0,.30,.27),(0,.285,.17)],[.013,.010,.012]),.015)
    _s(m,f,(-.24,-.43,-.01),(.24,.33,.57),.0062,A,.4)
    for s in(-1,1):
        m.ball((s*.080,-.285,.445),.0085,'black',8,6)
        if tusk: m.tube([V(s*.046,-.315,.365),V(s*.066,-.375,.325),V(s*.064,-.440,.335),V(s*.050,-.485,.375)],[.0145,.0125,.009,.002],'whiteg',12)
        for y in(-.13,.20):
            for i in range(3): m.ball((s*(.082+(i-1)*.022),y-.050-(.004 if i==1 else 0),.018),(.010,.006,.011),'creamy',7,5)
    # saddle cloth, girth and head harness
    P=[];U=[]
    for i,a in enumerate(np.linspace(-1.75,1.75,25)): P.append([V(.141*math.sin(a),y,.335+.156*math.cos(a)) for y in(-.02,.05,.12,.17)]);U.append([(i*.1,j*.2) for j in range(4)])
    m.grid(P,U,'redl',True);m.grid(P,U,'redl')
    for y in(-.02,.17): m.tube([V(.144*math.sin(a),y,.335+.159*math.cos(a)) for a in np.linspace(-1.75,1.75,25)],.0055,'gold',7)
    m.tube([V(.096*math.sin(a),-.262-.03*math.cos(a)**2,.438+.098*math.cos(a)) for a in np.linspace(-1.9,1.9,21)],.0048,'gold',7);m.ball((0,-.331,.475),(.017,.007,.021),'gold',10,6);return m
def rat():
    m=Mesh()
    def f(p):
        q=ab(p);d=sm(el(p,(0,.11,.165),(.110,.165,.140)),el(p,(0,-.09,.165),(.080,.13,.095)),.08);d=sm(d,cap(p,(0,-.18,.19),(0,-.34,.165),.066,.020),.04);d=sm(d,el(q,(.052,-.185,.270),(.040,.011,.044)),.010)
        d=sm(d,el(q,(.085,.15,.075),(.040,.085,.075)),.03);d=sm(d,el(q,(.078,.09,.018),(.022,.070,.018)),.012);d=sm(d,cap(q,(.050,-.13,.12),(.052,-.18,.025),.026,.016),.02);d=sm(d,el(q,(.052,-.20,.016),(.018,.034,.015)),.01)
        return sm(d,chain(p,[(0,.26,.10),(.06,.36,.03),(.16,.34,.02),(.21,.22,.018),(.18,.12,.016)],[.020,.015,.012,.009,.005]),.015)
    _s(m,f,(-.16,-.38,-.01),(.24,.40,.34),.0058,lambda v:'gold' if v[1]>.31 or v[0]>.150 else 'gold2',.45)
    for s in(-1,1):
        m.ball((s*.041,-.255,.212),.0115,'black',10,7)
        for i in range(4): m.tube([V(s*.016,-.335,.168),V(s*(.075+.01*i),-.345+.02*i,.150+.016*i)],.0011,'whiteg',4)
    return m
def guinea():
    m=Mesh()
    def f(p):
        q=ab(p);n=.0030*np.sin(p[...,1]*85+np.sin(p[...,2]*50+p[...,0]*30)*1.4);d=sm(el(p,(0,.09,.165),(.128,.180,.150)),el(p,(0,-.10,.165),(.104,.130,.122)),.10)+n;d=sm(d,el(p,(0,-.215,.180),(.078,.090,.080)),.05);d=sm(d,el(p,(0,-.285,.155),(.044,.040,.042)),.03);d=sm(d,el(q,(.078,-.175,.238),(.034,.012,.026)),.012)
        for y in(-.12,.15): d=sm(d,cap(q,(.062,y,.09),(.066,y-.01,.03),.040,.024),.03);d=sm(d,el(q,(.068,y-.03,.018),(.022,.044,.018)),.02)
        return d
    _s(m,f,(-.17,-.36,-.01),(.17,.30,.34),.0058,lambda v:'gold' if -.10<v[1]+.05*math.sin(v[2]*14)<.045 or (abs(v[0])<.022 and v[1]<-.17) else 'bronze' if v[1]>.045 else 'gold2',.45)
    for s in(-1,1): m.ball((s*.061,-.245,.205),.0115,'black',10,7)
    m.ball((0,-.327,.165),(.013,.007,.009),'pinkm',8,5);return m
def naga():
    m=Mesh();P=[];R=[]
    for t in np.linspace(0,1,60):                                # two and a half coils, then the neck rises
        a=t*15.2;r=.215-.085*t;P.append(V(r*math.sin(a),.05+r*math.cos(a),.050+.150*t));R.append(.018+.036*min(1,t*3.2))
    for t in np.linspace(.06,1,26): e=P[59];P.append(V(e[0]*(1-ss(0,.45,t))+.0,e[1]*(1-ss(0,.5,t))+(-.055-.10*math.sin(t*2.7)+.02)*ss(0,.5,t),.20+.30*t));R.append(.054-.016*t)
    n=18;Q=[];U=[];L=0
    a=None
    for i,p in enumerate(P):
        t=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);a=unit(np.cross(t,V(0,0,1))) if a is None else unit(a-t*np.dot(a,t));b=np.cross(a,t)
        if i: L+=np.linalg.norm(p-P[i-1])
        Q.append([p+R[i]*(1+.035*math.sin(k*2*math.pi/n*6+(i%2)*math.pi))*(a*math.cos(k*2*math.pi/n)+b*math.sin(k*2*math.pi/n)) for k in range(n+1)]);U.append([(k/n,L*4) for k in range(n+1)])
    m.grid(Q,U,'nagag',True);h=P[-1]
    for i in range(24,len(P),3): m.horn(P[i]+V(0,.01,R[i]*.72 if i<60 else 0)+(V(0,R[i]*.8,0) if i>=60 else 0),(0,1),.055,'gold',.010,.5)
    def f(p):
        q=ab(p)-h;d=sm(el(q,(0,-.015,.018),(.052,.066,.042)),el(q,(0,-.085,.026),(.034,.055,.020)),.025);d=sm(d,el(q,(0,-.070,-.018),(.029,.055,.012)),.008);d=sm(d,el(q,(.030,-.035,.050),(.018,.022,.014)),.012);return d
    _s(m,f,tuple(h-V(.09,.17,.08)),tuple(h+V(.09,.09,.10)),.0038,lambda v:'gold' if v[2]>h[2]+.052 else 'nagag',.6)
    for s in(-1,1):
        m.ball(h+V(s*.034,-.058,.050),.0085,'cR',9,6);m.horn(h+V(s*.030,.025,.045),(s*.5,1),.13,'gold',.014,.7);m.horn(h+V(s*.046,.01,.010),(s,.5),.085,'gold',.012,.7)
        for i in range(4): m.push(trans(*(h+V(s*(.026-.003*i),-.075-.018*i,.010)))@scale(1,1,-1));m.lathe([(.0045,0),(.0008,.014)],6,'whiteg');m.pop()
    m.horn(h+V(0,.0,.055),(0,1),.18,'gold',.016,.45);m.tube([h+V(0,-.10,-.002),h+V(0,-.155,-.010),h+V(0,-.185,.006)],[.007,.005,.001],'cR',6);return m
def garuda():
    m=Mesh()
    def f(p):
        q=ab(p);d=sm(el(p,(0,.0,.325),(.088,.072,.125)),el(p,(0,-.015,.25),(.075,.068,.085)),.04);d=sm(d,cap(q,(.045,0,.22),(.058,-.01,.12),.044,.030),.03);d=sm(d,cap(q,(.058,-.01,.12),(.058,-.005,.03),.024,.017),.015)
        for a in(-.55,0,.55): d=sm(d,cap(q,(.058,-.01,.018),(.058+.055*math.sin(a),-.01-.060*math.cos(a),.010),.012,.006),.008)
        d=sm(d,cap(p,(0,0,.43),(0,-.012,.49),.040,.036),.03);d=sm(d,el(p,(0,-.02,.525),(.052,.056,.052)),.02);d=sm(d,cap(q,(.090,0,.40),(.118,-.055,.31),.030,.022),.03);return sm(d,cap(q,(.118,-.055,.31),(.018,-.092,.355),.021,.015),.015)
    _s(m,f,(-.16,-.13,-.005),(.16,.10,.60),.0052,'gold2',.6)
    m.tube([V(0,-.062,.532),V(0,-.098,.528),V(0,-.118,.500),V(0,-.112,.482)],[.021,.017,.009,.002],'cY',10)
    for s in(-1,1):
        m.ball((s*.028,-.068,.545),.0095,'whiteg',9,6);m.ball((s*.029,-.076,.545),.005,'black',7,5)
        for row,(n,L0,L1,mt,o) in enumerate(((11,.20,.42,'gold',.018),(9,.14,.28,'gold2',.008),(7,.09,.17,'pinkm',-.002))):   # three rows of wing feathers
            for i in range(n):
                t=i/(n-1);a=math.radians(100-150*t);L=L0+(L1-L0)*math.sin(math.pi*(.15+.7*(1-t)));b=V(s*(.075+.035*(1-t)),.035+o,.40-.10*t);e=unit(V(s*math.cos(math.radians(78-118*t)),0,math.sin(math.radians(78-118*t))));w=unit(np.cross(e,V(0,1,0)));P=[];U=[]
                for q in np.linspace(0,1,9): c=b+e*L*q+V(0,.05*q*q,0);ww=.028*max(0,math.sin((.18+.82*q)*math.pi))**.6+.0015;P.append([c-w*ww,c-V(0,.006,0),c+w*ww]);U.append([(0,q),(.5,q),(1,q)])
                m.grid(P,U,mt);m.grid([[v+V(0,.0012,0) for v in q] for q in P],U,mt,True)
    for i in range(7): a=(i-3)*.24;m.tube([V(0,.05,.20),V(.10*math.sin(a),.12,.13),V(.20*math.sin(a),.15,.05)],[.02,.024,.006],'gold',8)      # tail
    with m.at(0,-.015,0): m.lathe([(.050,.555),(.056,.565),(.044,.580),(.040,.600),(.028,.625),(.012,.660),(.001,.700)],24,'gold');m.petals(.046,.560,.045,12,'gold')
    m.lathe([(.060,.222),(.082,.232),(.078,.250),(.064,.258)],28,'gold');m.lathe([(.052,.425),(.066,.432),(.056,.446)],28,'gold');return m
ANIMALS=dict(sun=garuda,mon=tiger,tue=lion,wed=lambda:elephant(True),rahu=lambda:elephant(False),thu=rat,fri=guinea,sat=naga)
# ---------------------------------------------------------------- planetary post: image and animal are placed by layout.py
def vase(m,x,y,z,k=1.,seed=0,tall=False):
    r=random.Random(seed)
    with m.at(x,y,z,0,k):
        m.lathe([(.075,0),(.078,.012),(.045,.04),(.040,.06),(.082,.14),(.088,.19),(.060,.25),(.050,.28),(.070,.30),(.064,.302),(.045,.27)],24,r.choice(['cW','gold2','cW']))
        for i in range(16):
            a=i*2.4;q=.018*i**.72;h=.42+.20*r.random()-.6*q+(.10 if tall else 0);t=V(q*math.cos(a)*1.3,q*math.sin(a)*1.3,h);m.tube([V(0,0,.27),V(t[0]*.4,t[1]*.4,h*.68),t],.0035,'cG',5);mt=('cY','cW','cR','cP','cW','cY','cO')[(i+seed)%7]
            m.ball(t,.017,'cY',8,5)
            for w in range(2): m.push(trans(*t));m.petals(.016+.005*w,.004-.008*w,.032+.006*w,8,mt,out=.9,phase=w*.4);m.pop()
        for i in range(9): a=i*.7+seed;m.tube([V(0,0,.28),V(.10*math.cos(a),.10*math.sin(a),.36),V(.17*math.cos(a),.17*math.sin(a),.33)],[.004,.014,.001],'cG',5)
def post():                                                     # image seat: (0,-.05,.62); animal stand: (0,-.80,.36); a visitor steps up to (+-.54,-.60) to pour
    m=Mesh()
    for w,y0,y1,z0,z1 in((1.32,-1.30,1.05,0,.10),(1.20,-1.18,.95,.10,.20)): m.box(-w,y0,z0,w,y1,z1,'marble2',bottom=False)
    p=redent(.42,2,.12)
    with m.at(0,-.05,0):                                         # pedestal of the image
        m.loft([at_z(p,a,z) for a,z in((1.06,.20),(1.06,.24),(.98,.27),(.90,.30),(.90,.46),(.97,.49),(1.06,.52),(1.06,.60),(1.0,.62))],'gold2')
        for q in range(4):
            with m.at(0,0,0,q*math.pi/2): m.band(V(-.32,-.378,.31),V(.32,-.378,.31),.14,(0,-1,0),'carved',.014)
    p2=redent(.30,2,.12)
    with m.at(0,-.80,0): m.loft([at_z(p2,a,z) for a,z in((1.05,.20),(1.05,.23),(.95,.25),(.95,.31),(1.04,.33),(1.04,.36))],'gold')
    for s in(-1,1):                                               # marble water troughs with a gilt rim and cups
        x0,x1,y0,y1=s*.86-.27,s*.86+.27,-.26,.42
        for a,b,c,d in((x0,y0,x1,y0+.05),(x0,y1-.05,x1,y1),(x0,y0+.05,x0+.05,y1-.05),(x1-.05,y0+.05,x1,y1-.05)): m.box(a,b,.20,c,d,.84,'whiteg')
        m.box(x0+.04,y0+.04,.70,x1-.04,y1-.04,.775,'water');m.box(x0-.02,y0-.02,.82,x1+.02,y0+.055,.855,'gold');m.box(x0-.02,y1-.055,.82,x1+.02,y1+.02,.855,'gold');m.box(x0-.02,y0+.055,.82,x0+.055,y1-.055,.855,'gold');m.box(x1-.055,y0+.055,.82,x1+.02,y1-.055,.855,'gold')
        m.band(V(x0+.03,y0,.34),V(x1-.03,y0,.34),.30,(0,-1,0),'carved',.015)
        for i in range(3): m.push(trans(x0+.09+.18*i,y1-.02,.855));m.lathe([(.026,0),(.030,.004),(.038,.062),(.040,.066),(.037,.064),(.027,.008),(.001,.006)],22,'silver');m.pop()
        vase(m,s*.46,.60,.20,1.25,3+s,True)
        for y in(-1.05,.86): K.column(m,s*1.08,y,.20,2.30,.075,n=20)
    for y in(-1.05,.86): K.spandrel(m,-1.0,1.0,y,2.50,.40)
    for s in(-1,1): K.spandrel(m,-.97,.79,s*1.08,2.50,.36,'y')
    m.box(-1.17,-1.15,2.48,1.17,.96,2.62,'gold2')
    with m.at(0,-.095,2.62): K.pyatthat(m,1.34,3,.70,1.35,z=0,step=.62)
    for s in(-1,1):                                               # guardian figures in prayer behind the image
        with m.at(s*.86,.68,.20): m.lathe([(.13,0),(.14,.03),(.11,.07),(.13,.30),(.14,.34)],24,'whiteg');K.deva(m,0,.34,.95)
    return m
def rack():                                                     # three brass steps for oil lamps; the cups are placed by rites.js: x -0.78..0.78 in 14, y -0.17,0,0.17, z 0.83,0.93,1.03
    m=Mesh()
    for i in range(3):
        y=-.17+.17*i;z=.80+.10*i;m.box(-.90,y-.083,z-.02,.90,y+.083,z,'brass');m.box(-.90,y-.085,z-.02,.90,y-.075,z+.022,'brass')
        for s in(-1,1): m.box(s*.90-.006,y-.085,z-.02,s*.90+.006,y+.085,z+.022,'brass')
    m.box(-.92,-.27,.60,.92,.27,.62,'brass');m.box(-.92,-.27,.60,.92,-.262,.68,'brass');m.box(-.92,.262,.60,.92,.27,.68,'brass')
    for x in(-.86,.86):
        for y in(-.22,.22): m.push(trans(x,y,0));m.lathe([(.032,0),(.034,.02),(.018,.05),(.016,.30),(.024,.33),(.016,.36),(.016,.60),(.016,.80 if y<0 else 1.0)],16,'brass');m.pop()
        m.tube([V(x,-.22,.25),V(x,.22,.25)],.010,'brass',10)
    m.tube([V(-.86,0,.25),V(.86,0,.25)],.010,'brass',10);m.box(-.90,.255,1.02,.90,.262,1.34,'brass');m.band(V(-.88,.255,1.06),V(.88,.255,1.06),.24,(0,-1,0),'carved',.008);m.crest(V(-.9,.26,1.33),V(.9,.26,1.33),.14,(0,-1,0))
    return m
# ---------------------------------------------------------------- great bells: 2.13 m high and 2.01 m wide (King Singu's); origin of the bell is its hanging point
def bell():
    m=Mesh();z=lambda h:h-2.13;n=112
    P=[(1.005,0),(1.004,.030),(.985,.075),(.955,.120),(.925,.175),(.895,.24),(.868,.32),(.850,.40)];Q=[(.770,1.02),(.758,1.10),(.748,1.20),(.735,1.28),(.705,1.36),(.640,1.44),(.540,1.50),(.400,1.545),(.220,1.565),(.10,1.57)]
    m.lathe([(.700,.035),(.850,.012),(.930,0),(1.005,0)],n,'bronze');m.lathe([(r,h) for r,h in P],n,'bronze');G=[(.850-(.080*t),.40+.62*t) for t in np.linspace(0,1,7)]
    m.grid([[V(r*math.cos(t),r*math.sin(t),h) for t in np.linspace(0,2*math.pi,n+1)] for r,h in G],[[(k/n*3,(h-.40)/.62) for k in range(n+1)] for r,h in G],'bronzet')   # twelve lines of writing
    m.lathe(Q,n,'bronze');m.lathe([(.700,.035),(.660,.4),(.600,1.0),(.560,1.3),(.36,1.45),(.01,1.47)][::-1],64,'bronze')
    for r,h,w in((.985,.075,.030),(.905,.215,.024),(.852,.385,.026),(.771,1.025,.026),(.759,1.10,.018),(.737,1.27,.024)): m.lathe(K.ring(r-.006,h,w*1.5,w*.8),n,'bronze')
    m.petals(.800,1.02,.16,36,'bronze',True,.05);m.petals(.735,1.13,.13,30,'bronze',False,-.08)
    for i in range(4):                                           # striking bosses between the bands
        with m.at(0,0,0,i*math.pi/2+math.pi/4): m.ball((.935,0,.165),(.030,.085,.040),'bronze',20,12)
    for s in(-1,1):                                              # crown of two crouching guardian beasts, back to back, holding the ring
        m.tube([V(s*.44,0,1.52),V(s*.42,0,1.66),V(s*.30,0,1.80),V(s*.14,0,1.93),V(s*.05,0,2.04)],[.085,.090,.085,.075,.060],'bronze',18);m.ball((s*.46,0,1.67),(.105,.080,.085),'bronze',18,12);m.ball((s*.545,0,1.655),(.055,.050,.042),'bronze',14,9)
        for y in(-1,1): m.ball((s*.50,y*.045,1.71),.016,'gold',9,6);m.tube([V(s*.36,y*.06,1.72),V(s*.42,y*.15,1.60),V(s*.44,y*.16,1.53)],[.045,.034,.030],'bronze',12);m.horn((s*.40,y*.045,1.74),(-s,y*.3),.15,'bronze',.02,.6)
    m.lathe([(.12,1.56),(.13,1.75),(.11,1.95),(.13,2.02),(.10,2.10)],32,'bronze');P=[V(.10*math.cos(a),0,2.10+.075*math.sin(a)) for a in np.linspace(0,2*math.pi,25)];m.tube(P,.028,'iron',12)
    q=Mesh();q.add(m,trans(0,0,-2.13));return q
def bellframe():                                                # the bell hangs from 2.62; the marble step is 0.12 high
    m=Mesh();m.box(-1.95,-1.35,0,1.95,1.35,.12,'marble2',bottom=False)
    for s in(-1,1):
        K.column(m,s*1.55,0,.12,2.44,.17,n=28);m.box(s*1.55-.24,-.20,2.52,s*1.55+.24,.20,2.71,'gold2')
        for y in(-1,1): m.tube([V(s*1.55,y*.85,.14),V(s*1.55,y*.30,1.35),V(s*1.55,y*.13,1.75)],.055,'redl',12)
        m.box(s*1.55-.24,-.95,.12,s*1.55+.24,.95,.26,'redl');m.horn((s*1.98,0,2.95),(s,0),.62,'gold2',.10,.6)
    m.box(-2.0,-.16,2.70,2.0,.16,3.00,'redl');m.band(V(-1.95,-.16,2.74),V(1.95,-.16,2.74),.22,(0,-1,0),'carved',.02);m.band(V(-1.95,.16,2.74),V(1.95,.16,2.74),.22,(0,1,0),'carved',.02);m.crest(V(-1.7,-.16,2.99),V(1.7,-.16,2.99),.26,(0,-1,0))
    for x in(-.12,.12): m.tube([V(x,-.20,3.02),V(x,-.20,2.68),V(x,0,2.60),V(x,.20,2.68),V(x,.20,3.02),V(x,0,3.04),V(x,-.20,3.02)],.030,'iron',12)
    for x in(.55,1.35): m.tube([V(x,-1.18,.12),V(x,-1.18,.62)],.024,'woodr',10);m.tube([V(x,-1.27,.70),V(x,-1.18,.61),V(x,-1.09,.70)],.018,'woodr',10)
    return m
def openpav(a,b,eave,tiers,tower,sp=1.6): return K.tazaung(a,b,eave,tiers,tower,altar=False,sp=sp)
def well():                                                     # covered well where the hair relics were washed
    m=openpav(2.7,2.7,3.5,4,.50);p=ngon(8,1.02,0,math.pi/8);f=lambda k,z:[V(v[0]*k,v[1]*k,z) for v in p]
    m.loft([f(1.12,.5),f(1.12,.62),f(1.0,.66),f(1.0,1.20),f(1.08,1.24),f(1.08,1.34),f(.80,1.34),f(.80,.72)],'whiteg',False);m.loft([f(.81,.80),f(.40,.80)],'water');m.lathe([(1.10,1.335),(1.12,1.35),(1.0,1.375),(.82,1.36)],8,'gold',phase=math.pi/8)
    for i in range(8):
        a,b=f(1.012,.74)[i],f(1.012,.74)[(i+1)%8];m.band(a+(b-a)*.1,a+(b-a)*.9,.38,(a+b)/2*V(1,1,0),'carved',.015)
        with m.at(p[i][0]*.93,p[i][1]*.93,0): m.lathe([(.035,1.35),(.028,1.40),(.022,1.95),(.040,1.99),(.045,2.04),(.005,2.12)],16,'gold')
    for z in(1.55,1.72,1.89): m.tube([V(v[0]*.93,v[1]*.93,z) for v in p+[p[0]]],.010,'gold',8)
    return m
def slab(m,x,w=1.15,h=2.55,d=.34):                                # inscribed sandstone with a pointed head
    O=[(-w/2,0),(w/2,0),(w/2,h*.80),(w*.36,h*.90),(w*.13,h*.97),(0,h),(-w*.13,h*.97),(-w*.36,h*.90),(-w/2,h*.80)]
    with m.at(x,0,.86):
        U=[((u+w/2)/w,v/h*1.05) for u,v in O];m.face([V(u,-d/2,v) for u,v in O],'slabt',U);m.face([V(u,d/2,v) for u,v in O][::-1],'slabt',U[::-1])
        for (a,b),(c,e) in zip(O,O[1:]+O[:1]): m.face([V(c,-d/2,e),V(a,-d/2,b),V(a,d/2,b),V(c,d/2,e)],'slab')
def inscr():
    m=openpav(4.5,4.5,3.8,4,.45);m.box(-2.6,-.7,.5,2.6,.7,.70,'marble2');m.box(-2.45,-.55,.70,2.45,.55,.86,'redl')
    for x in(-1.6,0,1.6): slab(m,x)
    for y in(-1.25,1.25):
        for x in np.linspace(-2.9,2.9,9):
            with m.at(x,y,.5): m.lathe([(.035,0),(.038,.03),(.018,.06),(.018,.74),(.034,.78),(.002,.86)],14,'gold')
        for z in(.80,1.15): m.tube([V(-2.9,y,z),V(2.9,y,z)],.011,'gold',8)
    return m
def foot():                                                     # the footprint: five equal toes, a wheel on the sole and rows of auspicious signs, holding water
    m=openpav(2.6,2.6,3.5,4,.50);W,L=.62,1.45;m.box(-W-.42,-L-.0+.0,.5,W+.42,L,1.02,'redl');m.box(-W-.5,-L-.08,1.02,W+.5,L+.08,1.10,'gold');m.band(V(-W-.4,-L,.58),V(W+.4,-L,.58),.38,(0,-1,0),'carved',.02)
    for s in(-1,1): m.band(V(s*(W+.42),-L+.05,.58),V(s*(W+.42),L-.05,.58),.38,(s,0,0),'carved',.02)
    nx,ny=96,200;X=np.linspace(-W-.42,W+.42,nx+1);Y=np.linspace(-L,L,ny+1)
    def H(x,y):
        t=(y+L)/(2*L);w=.36+.20*float(ss(.10,.70,t)) ;d=max(abs(x)/w,abs(y+.17)/(1.08))
        r=(abs(x/w)**3.2+abs((y+.17)/1.10)**4)**(1/3.4);in_=float(ss(1.02,.95,r))
        for i in range(5):
            cx=(i-2)*.215;r2=(abs((x-cx)/.098)**2.4+abs((y-1.12)/.245)**3)**.4;in_=max(in_,float(ss(1.04,.90,r2)))
            if in_>.9 and y>.98:
                q=math.hypot(x-cx,y-1.12);
                if q<.085: return 1.105-.075+.010*(math.sin(q*150)>0)
        z=1.105-.075*in_
        if in_>.98 and y<.92:
            q=math.hypot(x,y+.10);a=math.atan2(y+.10,x)
            if q<.34: z+=.012 if .30<q<.335 or .075<q<.10 or q<.03 or (.10<q<.30 and math.cos(a*16)>.35) else 0
            else: u,v=x/.115,y/.135;k=math.hypot((u-round(u)),(v-round(v)));z+=.010 if .24<k<.36 or k<.09 else 0
        return z
    Z=[[V(x,y,H(x,y)) for x in X] for y in Y];m.grid(Z,[[(x,y) for x in X] for y in Y],'gold2');return m
def bodhi(seed=4):                                              # old bodhi tree in a tiled planter with a small altar
    r=random.Random(seed);m=Mesh();p=ngon(8,3.1,0,math.pi/8);f=lambda k,z:[V(v[0]*k,v[1]*k,z) for v in p];m.loft([f(1.04,0),f(1.04,.12),f(1,.15),f(1,.80),f(1.05,.84),f(1.05,.95),f(.90,.95),f(.90,.80)],'white',False);m.loft([f(.91,.84),f(.3,.92)],'bark')
    for i in range(8): a,b=f(1.0,.26)[i],f(1.0,.26)[(i+1)%8];m.band(a+(b-a)*.06,a+(b-a)*.94,.42,(a+b)/2*V(1,1,0),'mosaic',.02)
    def limb(a,b,r0,r1,w=.18,n=9,k=14,kn=.5):
        P=[a+(b-a)*t+V(r.gauss(0,w),r.gauss(0,w),r.gauss(0,w*.5))*math.sin(math.pi*t) for t in np.linspace(0,1,n)];F.limb(m,(P,[r0+(r1-r0)*t for t in np.linspace(0,1,n)],0),k,kn);return P
    T=[]
    for i in range(9): a=i*.698+r.random()*.3;limb(V(.16*math.cos(a),.16*math.sin(a),2.6+r.random()*1.6),V(1.25*math.cos(a),1.25*math.sin(a),.80),.30,.12,.12,10,14)             # buttressed, many-stemmed trunk
    P=limb(V(0,0,.8),V(.3,.1,5.2),.74,.46,.10,12,28,1.)
    for i in range(11):
        a=i*2.399;b=P[5+i%7];e=b+V(math.cos(a)*r.uniform(2.6,4.8),math.sin(a)*r.uniform(2.6,4.8),r.uniform(1.8,5.4));Q=limb(b,e,.27,.08,.22,10,12,.3)
        for j in range(7):
            c=Q[3+j%7];g=c+V(r.gauss(0,1.25),r.gauss(0,1.25),r.uniform(.3,1.9));R=limb(c,g,.075,.022,.10,7,7,0)
            for q in range(5): h=R[2+q]+V(r.gauss(0,.62),r.gauss(0,.62),r.uniform(-.1,.75));T.append(limb(R[2+q],h,.018,.007,.04,5,4,0))
    for S in T:                                                  # hearts hang from the twigs
        for k in range(10): t=.5+3.45*k/9;i=int(t);p=S[i]*(1-t+i)+S[i+1]*(t-i) if i<4 else S[-1];F.sprig(m,r,p,V(r.gauss(0,1),r.gauss(0,1),r.uniform(-.55,.55)),r.uniform(.46,.68),2,droop=.55)
    for s in(-1,1): vase(m,s*.55,-2.95,.95,1.2,5+s)
    for i in range(10): a=i*.628;z=1.7+.12*math.sin(i*2);m.tube([V(.80*math.cos(a+t),.80*math.sin(a+t),1.75-.10*math.sin(t/.628*math.pi)) for t in np.linspace(0,.628,6)],.035,('cY','cO')[i%2],8)      # saffron sash round the trunk
    return m
def aung(poly):                                                 # victory ground: inlaid marble in the surveyed outline, world coordinates
    m=Mesh();c=np.mean(poly,0);at=lambda k,z:[V(c[0]+(x-c[0])*k,c[1]+(y-c[1])*k,z) for x,y in poly];q=at(1,.018)
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))<0: poly=poly[::-1]
    m.face(at(1,.018),'pink2');m.face(at(.95,.024),'marble2');R=min(math.hypot(x-c[0],y-c[1]) for x,y in poly)*.80
    m.face([V(c[0]+R*(1 if i%2==0 else .62)*math.cos(i*math.pi/8+.27),c[1]+R*(1 if i%2==0 else .62)*math.sin(i*math.pi/8+.27),.030) for i in range(16)],'ochre');m.face([V(c[0]+R*(.93 if i%2==0 else .57)*math.cos(i*math.pi/8+.27),c[1]+R*(.93 if i%2==0 else .57)*math.sin(i*math.pi/8+.27),.035) for i in range(16)],'marble2')
    P=lambda r,a,z:V(c[0]+R*r*math.cos(a),c[1]+R*r*math.sin(a),z);N=96
    def ring(r0,r1,z,mat):                                      # flat inlaid band
        for i in range(N): a,b=i*2*math.pi/N,(i+1)*2*math.pi/N;m.face([P(r0,a,z),P(r1,a,z),P(r1,b,z),P(r0,b,z)],mat)
    for i in range(8):                                          # rays between the points, and a petal rosette round the middle
        a=(i+.5)*math.pi/4+.27;m.face([P(.40,a-.10,.038),P(.62,a,.038),P(.40,a+.10,.038),P(.36,a,.038)],'pink2')
        a=i*math.pi/4+.27;m.face([P(.40,a-.12,.038),P(.80,a,.038),P(.40,a+.12,.038),P(.36,a,.038)],'plinthg');m.face([P(.43,a-.06,.041),P(.72,a,.041),P(.43,a+.06,.041),P(.41,a,.041)],'white')
    ring(.31,.345,.041,'ochre');ring(.155,.31,.040,'marble2')
    for i in range(16):
        a=i*math.pi/8;m.face([P(.16,a,.043),P(.235,a-.10,.043),P(.295,a,.043),P(.235,a+.10,.043)],'pink2' if i%2 else 'plinthg')
    ring(.135,.158,.043,'ochre');ring(0.001,.135,.042,'whiteg')
    for i in range(8): a=i*math.pi/4;m.face([P(.01,a-.4,.045),P(.07,a-.24,.045),P(.125,a,.045),P(.07,a+.24,.045)],'ochre')
    return m
def potplant():                                                # glazed pot with a broad-leaved plant and a few flowers
    m=Mesh();r=random.Random(21);m.lathe([(.17,0),(.20,.02),(.19,.05),(.23,.12),(.285,.24),(.30,.36),(.275,.46),(.255,.50),(.30,.53),(.31,.56),(.29,.575),(.255,.56),(.245,.50)],28,'nagag');m.lathe([(.246,.50),(0.001,.505)],20,'bark')
    for z,q in((.115,.232),(.40,.297)): m.lathe([(q-.004,z-.012),(q+.007,z),(q-.004,z+.012)],28,'gold')
    for i in range(64):
        a=i*2.399;t=i/64;l=r.uniform(.42,.62)*(1.15-.40*t);e=.25+1.05*t+r.uniform(-.12,.12);b=V(math.cos(a)*.05,math.sin(a)*.05,.52+.42*t);o=V(math.cos(a),math.sin(a),0);w=V(-math.sin(a),math.cos(a),0);P=[]
        for k in range(6): s=k/5;c=b+o*l*s*math.cos(e*(1-.55*s))+V(0,0,l*(s*math.sin(e)-.42*s*s));h=.085*math.sin(min(1,s*1.02+.06)*math.pi)**.8*(1 if k<5 else 0);P.append([c-w*h+V(0,0,h*.35),c,c+w*h+V(0,0,h*.35)])
        mt='greenleaf' if i%5 else 'cR';m.grid(P,[[(j,k) for j in range(3)] for k in range(6)],mt);m.grid(P,[[(j,k) for j in range(3)] for k in range(6)],mt,True)
        if i%9==4: m.tube([b,b+V(0,0,.12)],.008,'greenleaf',5)
    m.tube([V(0,0,.45),V(.015,.01,.98)],[.022,.012],'bark',7)
    for i in range(7): a=i*2.4;K.blossom(m,(math.cos(a)*.16,math.sin(a)*.16,.98+.05*(i%3)),(math.cos(a),math.sin(a),.8),.055,('cP','cW','cR')[i%3],6,i)
    return m
def donate():                                                  # lacquered donation box with a glass top and gilt mouldings
    m=Mesh();a,b=.36,.27;m.box(-a-.05,-b-.05,0,a+.05,b+.05,.07,'gold2')
    for x in(-a+.03,a-.03):
        for y in(-b+.03,b-.03): m.box(x-.03,y-.03,.07,x+.03,y+.03,1.12,'goldp')
    m.box(-a,-b,.07,a,b,.62,'lacq');m.box(-a-.02,-b-.02,.62,a+.02,b+.02,.66,'gold')
    for s in(-1,1): m.band(V(-a+.07,s*b,.22),V(a-.07,s*b,.22),.26,(0,s,0),'carved',.012);m.band(V(s*a,-b+.07,.22),V(s*a,b-.07,.22),.26,(s,0,0),'carved',.012)
    r=random.Random(5)
    for i in range(60):                                         # folded notes lying in the glass part
        x,y=r.uniform(-a+.09,a-.09),r.uniform(-b+.07,b-.07);z=.665+.13*r.random()*(1-(x/a)**2);t=r.random()*6.28;u=V(math.cos(t),math.sin(t),r.uniform(-.2,.2))*.062;v=V(-math.sin(t),math.cos(t),r.uniform(-.2,.2))*.028;c=V(x,y,z);P=[c-u-v,c+u-v,c+u+v,c-u+v];mt=('noteg','noteb','noter')[i%3];m.face(P,mt);m.face(P[::-1],mt)
    m.box(-a+.02,-b+.02,.66,a-.02,b-.02,1.08,'pane',bottom=False);m.box(-a-.02,-b-.02,1.08,a+.02,b+.02,1.13,'gold2');m.box(-.11,-.012,1.13,.11,.012,1.133,'black')
    m.loft([[V(x*k,y*k,z) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))] for k,z in((.92,1.13),(.80,1.17),(.42,1.19))],'gold');m.box(-.11,-.014,1.189,.11,.014,1.193,'black');return m
def waterpots():                                               # drinking-water stand: earthen pots with cups under a little roof
    m=Mesh();w=.98
    for x in(-w,w):
        for y in(-.26,.26): m.box(x-.045,y-.045,0,x+.045,y+.045,1.95,'wood')
    m.box(-w-.1,-.36,.62,w+.1,.36,.68,'wood');m.box(-w,-.03,.22,w,.03,.30,'wood');K.hip(m,w+.36,.62,w*.75,.08,1.95,.42,'roof',2);m.box(-w-.2,-.45,1.90,w+.2,.45,1.95,'wood')
    for x in(-.62,0,.62):
        m.push(trans(x,.03,0));m.lathe([(.08,.68),(.15,.70),(.225,.80),(.245,.90),(.225,1.00),(.15,1.08),(.115,1.11),(.112,1.14),(.145,1.17),(.142,1.18),(.11,1.165)],26,'clay');m.lathe([(.16,1.18),(.155,1.195),(.05,1.21),(.02,1.235),(.028,1.255),(.0,1.27)],20,'wood');m.pop()
        m.push(trans(x+.30,-.20,0));m.lathe([(.030,.68),(.034,.685),(.042,.775),(.039,.775),(.030,.69)],14,'silver');m.pop()
    return m
