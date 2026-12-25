"""Shops along the covered stairways: counter, stepped trays and a shelved cabinet full of offerings. Fronts face -x; 3.3 m long, 2.1 m deep."""
import math, random, numpy as np
from geo import *
import parts as K
PAL=('cR','cY','cG','cB','cP','cW')
# every maker draws one article standing on (x,y,z); g: size, f: fine version, c: colour
def figure(m,x,y,z,g,f,c):                                  # small seated image on a lotus throne
    n=14 if f else 7
    with m.at(x,y,z,-math.pi/2,g):
        m.lathe([(.078,0),(.080,.012),(.062,.024),(.058,.040),(.074,.052),(.070,.062),(.001,.063)] if f else [(.078,0),(.060,.03),(.074,.055),(.001,.063)],n,'gold2')
        m.ball((0,-.012,.080),(.082,.050,.022),'gold2',n,6 if f else 3);m.ball((0,.006,.135),(.036,.026,.058),'gold2',n,8 if f else 4);m.ball((0,.004,.170),(.050,.022,.020),'gold2',n,6 if f else 3)
        m.ball((0,0,.213),(.021,.023,.028),'gold2',n,8 if f else 4)
        if not f: return
        m.lathe([(.013,.236),(.009,.246),(.002,.262)],8,'gold2')
        for s in(-1,1): m.tube([V(s*.046,.004,.172),V(s*.064,-.006,.125),V(s*.052,-.040,.096),V(s*.016,-.056,.094)],[.013,.012,.010,.008],'gold2',7)
        P=[[V(r*math.cos(a)*.052,.030,.205+r*math.sin(a)*.060) for a in np.linspace(-.5,math.pi+.5,15)] for r in(.86,1.10)];m.grid(P,[[(j*.02,i*.02) for j in range(15)] for i in range(2)],'gold2');m.grid(P,[[(j*.02,i*.02) for j in range(15)] for i in range(2)],'gold2',True)
def pagoda(m,x,y,z,g,f,c):
    P=[(.085,0),(.085,.018),(.072,.022),(.072,.036),(.060,.040),(.060,.054),(.050,.060),(.044,.085),(.040,.104),(.032,.116),(.028,.121),(.026,.130),(.022,.133),(.021,.143),(.016,.147),(.015,.158),(.017,.170),(.010,.186),(.006,.200),(.012,.208),(.002,.250)]
    with m.at(x,y,z,0,g): m.lathe(P if f else P[::3]+[P[-1]],14 if f else 6,'gold2')
def bowl(m,x,y,z,g,f,c):                                    # lacquered offering vessel with a tiered lid
    P=[(.050,0),(.054,.010),(.022,.026),(.020,.044),(.060,.062),(.078,.092),(.080,.106),(.082,.112),(.070,.134),(.052,.146),(.054,.152),(.036,.170),(.024,.178),(.026,.184),(.012,.204),(.008,.232),(.012,.240),(.001,.264)]
    with m.at(x,y,z,0,g):
        m.lathe(P if f else P[::2]+[P[-1]],16 if f else 7,'cR')
        if f: [m.lathe([(r-.002,h-.004),(r+.0025,h),(r-.002,h+.004)],16,'gold2') for r,h in((.081,.109),(.053,.149),(.025,.181))]
def candles(m,x,y,z,g,f,c):                                 # a packet of candles
    k=((-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)) if f else ((0,0),)
    for i,j in k:
        r=.0105 if f else .030;m.lathe([(r*g,z),(r*g,z+.17*g),(r*.35*g,z+.178*g)] if 1 else 0,8 if f else 5,c,False) if False else None
        with m.at(x+i*.022*g,y+j*.022*g,z): m.lathe([(r*g,0),(r*g,.17*g),(r*.3*g,.180*g),(.001,.192*g)],8 if f else 5,c)
    m.box(x-.036*g,y-.036*g,z+.05*g,x+.036*g,y+.036*g,z+.085*g,'cY' if c!='cY' else 'cR')
def packet(m,x,y,z,g,f,c):                                  # incense boxes, stacked crosswise
    h=.028*g
    for i in range(4 if f else 1):
        a,b=((.045,.095) if i%2==0 else (.050,.090));t=h*(1 if f else 4);m.box(x-a*g,y-b*g,z+i*h,x+a*g,y+b*g,z+i*h+t*.96,PAL[(PAL.index(c)+i)%6]);
        if f: m.box(x-a*g-.001,y-b*g*.45,z+i*h+.003,x+a*g+.001,y+b*g*.45,z+i*h+t*.96+.001,'gold2')
def books(m,x,y,z,g,f,c):
    h=.022*g
    for i in range(6 if f else 1): d=(i*37%5-2)*.004;t=h*(1 if f else 6);m.box(x-.075*g+d,y-.052*g-d,z+i*h,x+.075*g+d,y+.052*g-d,z+i*h+t*.92,PAL[(PAL.index(c)+i*2)%6]);f and m.box(x-.070*g+d,y-.053*g-d,z+i*h+.004,x+.077*g+d,y+.049*g-d,z+i*h+t*.92-.004,'cW')
def owl(m,x,y,z,g,f,c):                                     # papier-mache owl that brings luck
    n=12 if f else 6;b='gold2' if c in('cY','cW') else c
    with m.at(x,y,z,-math.pi/2,g):
        m.lathe([(.040,0),(.062,.020),(.068,.055),(.056,.092),(.050,.104),(.056,.122),(.048,.150),(.026,.168),(.001,.172)],n,b)
        if not f: return
        for s in(-1,1):
            m.ball((s*.022,-.046,.130),(.019,.010,.019),'cW',10,6);m.ball((s*.022,-.055,.130),(.008,.005,.008),'black',8,5);m.lathe([(.014,.150),(.001,.188)],6,b) if False else m.tube([V(s*.030,-.01,.155),V(s*.038,-.012,.190)],[.012,.002],b,6);m.ball((s*.060,.004,.066),(.014,.034,.040),'gold2',8,6)
        m.tube([V(0,-.050,.122),V(0,-.066,.108)],[.007,.001],'cY',6);m.ball((0,-.040,.060),(.036,.032,.036),'cW',10,6)
def frame(m,x,y,z,g,f,c):                                   # framed picture leaning back
    w,h=.11*g,.15*g;q=(hash(c)&0)+PAL.index(c)%4*.25;l=.035
    A=[V(x-.01,y+w,z),V(x-.01,y-w,z),V(x-.01+l,y-w,z+2*h),V(x-.01+l,y+w,z+2*h)];o=V(-.012,0,.002)
    m.loft([A[::-1] if 0 else A,[p+o for p in A]],'gold2',True);s=[(p-(A[0]+A[2])/2)*.80+(A[0]+A[2])/2+o*1.15 for p in A];m.face(s,'painting',[(q,0),(q+.25,0),(q+.25,1),(q,1)])
    if f: m.face([V(x+.03,y+w,z),V(x+.03+.0,y-w,z),V(x+.055,y-w,z+h),V(x+.055,y+w,z+h)][::-1],'wood')
def flowers(m,x,y,z,g,f,c,r=None):                          # posy in a vase
    r=random.Random(int((x*91+y*57)*100));n=12 if f else 6
    with m.at(x,y,z,0,g):
        P=[(.030,0),(.034,.006),(.022,.020),(.040,.052),(.042,.075),(.022,.108),(.030,.122),(.026,.121),(.016,.106)];m.lathe(P if f else P[:7:2]+[P[7]],n,'cW')
        for j in range(8 if f else 4):
            a=j*2.4;t=.018+.017*(j%4);p=V(math.cos(a)*t*1.7,math.sin(a)*t*1.7,.205-.018*(j%4)+r.uniform(-.01,.01))
            if f: m.tube([V(0,0,.10),p],.0025,'cG',3);K.blossom(m,p,(math.cos(a)*t*18,math.sin(a)*t*18,.8),.036,(c,'cW','cY')[j%3 if c!='cW' else 0],6,j)
            else: m.ball(p,.030,c if j%2 else 'cW',5,3)
        for j in range(5 if f else 2): a=j*1.3;u=V(math.cos(a),math.sin(a),0);w=V(-math.sin(a),math.cos(a),0)*.014;b=V(0,0,.11);q=[b,b+u*.05+V(0,0,.05)-w,b+u*.095+V(0,0,.055),b+u*.05+V(0,0,.05)+w];m.face(q,'cG');m.face(q[::-1],'cG')
def parasol(m,x,y,z,g,f,c):                                 # small paper parasols offered at the shrines
    n=16 if f else 7
    with m.at(x,y,z,0,g):
        m.tube([V(0,0,0),V(0,0,.26)],.004,'gold2',5 if f else 3);m.lathe([(.034,0),(.034,.012),(.001,.014)],n,'gold2');P=[(.088,.196),(.060,.222),(.028,.240),(.001,.250)];m.lathe(P,n,c);m.lathe([(a,b-.002) for a,b in P[::-1]],n,'cW');m.lathe([(.089,.184),(.090,.198)],n,'gold2');m.lathe([(.088,.198),(.087,.184)],n,'gold2')
        if f: m.lathe([(.006,.250),(.009,.258),(.001,.276)],8,'gold2')
def bell(m,x,y,z,g,f,c):                                    # hangs from z
    n=14 if f else 6
    with m.at(x,y,z-.17*g,0,g):
        m.tube([V(0,0,.10),V(0,0,.17)],.002,'black',3);m.lathe([(.046,-.002),(.050,0),(.046,.010),(.036,.030),(.031,.062),(.022,.080),(.006,.087),(.008,.096),(.001,.102)],n,'gold2')
        if f: m.lathe([(.044,.010),(.034,.030),(.030,.060)][::-1],n,'gold2');m.tube([V(0,0,.05),V(0,0,-.018)],.002,'black',3);q=V(0,0,-.018);h=[q,q+V(0,.020,-.026),q+V(0,0,-.052),q+V(0,-.020,-.026)];m.face(h,'gold2');m.face(h[::-1],'gold2')
def beads(m,x,y,z,g,f,c):                                   # prayer beads, garlands: a loop hanging from z
    L=.34*g;w=.030*g;n=40 if f else 6;P=[];R=[]
    for i in range(n+1):
        t=i/n;s=math.sin(t*math.pi);P.append(V(x-.012*s,y+(t-.5)*2*w*(1+.35*math.sin(t*math.pi)),z-L*(1-abs(2*t-1)**2.6)));R.append((.0085 if i%2 else .0042) if f else .008)
    m.tube(P,R,c,6 if f else 3)
    if f: m.tube([P[n//2],P[n//2]-V(0,0,.05)],[.004,.010],'cR' if c!='cR' else 'cY',6)
def stool(m,x,y,c,f):
    for i in(-1,1):
        for j in(-1,1): a,b=V(x+i*.115,y+j*.115,.41),V(x+i*.150,y+j*.150,0);m.loft([[p+V(u*.018,v*.018,0) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(b,a)],c)
    m.loft([[V(x+u*k,y+v*k,z) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for k,z in((.150,.36),(.140,.41),(.130,.425))],c)
    if f: m.box(x-.15,y-.15,.19,x+.15,y+.15,.215,c)
def basket(m,x,y,f,k=0):
    n=18 if f else 8;m.push(trans(x,y,0));m.lathe([(.13,0),(.15,.02),(.185,.20),(.195,.25),(.200,.262),(.185,.262),(.170,.19),(.14,.04),(.001,.035)],n,'bark')
    if f: m.tube([V(0,.19*math.cos(a),.25+.20*math.sin(a)) for a in np.linspace(0,math.pi,12)],.009,'bark',6)
    m.pop()
    for i in range(12 if f else 5): a=i*2.4;q=.030*math.sqrt(i)*1.25;K.blossom(m,(x+q*math.cos(a),y+q*math.sin(a),.25+.02*(i%3)),(math.cos(a)*.4,math.sin(a)*.4,1),.045,PAL[(i+k)%6],6,i) if f else m.ball((x+q*1.7*math.cos(a),y+q*1.7*math.sin(a),.24),.05,PAL[(i+k)%6],5,3)
def bucket(m,x,y,c,f,s):                                    # cut flowers standing in water
    n=16 if f else 7;r=random.Random(s);m.push(trans(x,y,0));m.lathe([(.10,0),(.135,.27),(.145,.275),(.145,.287),(.130,.287),(.125,.20),(.001,.20)],n,c);m.pop()
    for j in range(16 if f else 6):
        a=j*2.4;t=.028*math.sqrt(j)*(1 if f else 1.7);p=V(x+math.cos(a)*t*1.7,y+math.sin(a)*t*1.7,.56-.022*math.sqrt(j)*2+r.uniform(-.03,.03));k=('cY','cW','cP','cR')[(s+j//6)%4]
        if f: m.tube([V(x+math.cos(a)*t*.6,y+math.sin(a)*t*.6,.2),p],.0035,'cG',3);K.blossom(m,p,(math.cos(a)*t*5,math.sin(a)*t*5,.7),.052,k,7,j)
        else: m.ball(p,.05,k,5,3)
        if f and j%2: u=V(math.cos(a+1),math.sin(a+1),0);w=V(-u[1],u[0],0)*.022;b=V(x+math.cos(a)*t,y+math.sin(a)*t,.36);q=[b,b+u*.06+V(0,0,.10)-w,b+u*.11+V(0,0,.13),b+u*.06+V(0,0,.10)+w];m.face(q,'cG');m.face(q[::-1],'cG')
WIDE=dict(figure=.20,pagoda=.19,bowl=.19,candles=.10,packet=.22,books=.15,owl=.16,frame=.27,flowers=.17,parasol=.20)
# what each shop sells: images and gilded things, flowers and offerings, beads books and toys
SELL=(('figure','pagoda','figure','bowl','frame','figure'),('flowers','candles','parasol','packet','flowers','candles'),('owl','books','bowl','frame','packet','pagoda'))
def stall(kind,f=True):
    m=Mesh();r=random.Random(40+kind);S=SELL[kind]
    # counter with panelled front, cloth on top
    m.box(-1.0,-1.6,0,-.22,1.6,.74,'wood');m.box(-1.05,-1.65,.74,-.18,1.65,.785,'woodr');m.box(-1.03,-1.62,0,-.99,1.62,.08,'woodr')
    for i in range(4): y=-1.6+.8*i;m.box(-1.018,y+.06,.14,-1.0,y+.74,.68,'woodr');f and m.box(-1.026,y+.13,.21,-1.017,y+.67,.61,'wood')
    cl=('cR','cG','cB')[kind];m.box(-1.056,-1.45,.60,-1.050,1.45,.790,cl);m.box(-1.056,-1.45,.7851,-.20,1.45,.790,cl)
    if f: m.box(-1.058,-1.45,.60,-1.0565,1.45,.625,'gold2')
    for k in range(3): x=-.22+.29*k;z=.99+.21*k;m.box(x,-1.6,.0,x+.29,1.6,z,'wood');m.box(x-.012,-1.6,z-.03,x+.29,1.6,z+.006,('cR','cW','cR')[k] if kind!=0 else 'cR')
    # cabinet
    for y in(-1.6,-.533,.533,1.6): m.box(.66,y-.025,0,.70,y+.025,2.62,'woodr');m.box(.68,y-.012,1.4,1.0,y+.012,2.5,'woodr')
    m.box(.985,-1.62,0,1.02,1.62,2.62,'wood');Z=(1.62,1.93,2.24);[m.box(.66,-1.6,z-.022,1.0,1.6,z,'woodr') for z in Z];m.box(.60,-1.68,2.55,1.04,1.68,2.62,'woodr');m.band(V(.62,-1.68,2.33+.24),V(.62,1.68,2.33+.24),.26,(-1,0,0),'carved',.03)
    # goods stand in blocks of one kind, as a shopkeeper sets them out
    def row(x,z,y0,y1,room,depth,seed):
        q=random.Random(seed);y=y0
        while y<y1-.12:
            k=S[q.randrange(6)];g=min(room/.27,q.uniform(.80,1.15)) if k!='frame' else min(room/.32,q.uniform(.7,.95));w=WIDE[k]*g*(1.04 if f else 1.3);c=PAL[q.randrange(6)];n=max(1,min(int((y1-y)/w),q.randrange(2,6)))
            for i in range(n):
                for d in range(depth): globals()[k](m,x+d*w*.95+q.uniform(-.008,.008),y+w*(i+.5),z,g*q.uniform(.95,1.04),f,c if q.random()<.7 else PAL[q.randrange(6)])
            y+=n*w+.02
    row(-.86,.791,-1.55,1.55,.30,3 if f else 2,1+kind);[row(-.22+.29*k+.14,.996+.21*k,-1.55,1.55,.34,1,11+k+kind) for k in range(3)]
    for j,z in enumerate(Z):
        for i in range(3): row(.83,z,-1.56+1.066*i,-1.56+1.066*i+1.0,.26,1,31+j*7+i+kind*50)
    # front posts, rail and what hangs from it
    for y in(-1.62,1.62): m.box(-1.0,y-.022,.78,-.956,y+.022,2.62,'woodr');m.box(-1.0,y-.02,2.56,.66,y+.02,2.60,'woodr')
    m.box(-1.0,-1.66,2.56,-.956,1.66,2.60,'woodr');n=26 if f else 15
    for i in range(n):
        y=-1.52+3.04*i/(n-1);t=(i//4+kind)%3
        if abs(y)<.62 and kind!=2: continue
        if t==0 and kind!=1: bell(m,-.978,y,2.56,r.uniform(.8,1.3),f,'')
        else: beads(m,-.978,y,2.56,r.uniform(.8,1.5) if kind!=1 else r.uniform(1.1,1.7),f,('bark','gold2','cR','cW','cY')[(i//3+kind)%5] if kind!=1 else ('cW','cY')[i//5%2])
    for y in(-.85,.85): m.tube([V(-.45,y,2.58),V(-.45,y,2.27)],.004,'black',4);m.tube([V(-.45,y,2.28),V(-.45,y,2.23)],[.016,.018],'black',8 if f else 5);m.ball((-.45,y,2.19),.045,'glow',12 if f else 6,8 if f else 4)
    m.tube([V(-.45,-1.6,2.58),V(-.45,1.6,2.58)],.006,'black',4)
    # round the shop: stools, baskets, buckets of flowers
    stool(m,-.45,1.93,('cR','cB','cG')[kind],f)
    if kind==1: bucket(m,-.75,-1.86,'cB',f,1);bucket(m,-.40,-1.90,'cR',f,2);bucket(m,-.05,-1.86,'cG',f,3)
    else: basket(m,-.70,-1.88,f,kind);stool(m,-.15,-1.92,('cP','cR','cY')[kind],f)
    return m
