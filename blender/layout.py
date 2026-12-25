"""Turns OpenStreetMap footprints + SRTM heights into placements. Pure python; writes public/layout.json."""
import json, math, random, os
import numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
E=json.load(open(R+'/data/osm.json',encoding='utf8'))['elements'];D=json.load(open(R+'/data/dem.json'))
LA,LO=16.79835-1.3/110660,96.14955+4.7/(111320*math.cos(math.radians(16.79835)));K=111320*math.cos(math.radians(16.79835))
XY=lambda e:[((p['lon']-LO)*K,(p['lat']-LA)*110660) for p in e['geometry']]
BY={e['id']:e for e in E if e['type']=='way' and 'geometry' in e}
A0=math.radians(15.5);BAY=22.4;GL=27.
class Stair:
    """Axis taken from the OSM stairway line; o = top landing edge; t runs downhill, q to the side."""
    def __init__(s,key,o,to,nb,nst,gl=GL):
        L=math.hypot(to[0]-o[0],to[1]-o[1]);s.key,s.o,s.nb,s.nst=key,o,nb,nst;s.d=((to[0]-o[0])/L,(to[1]-o[1])/L);s.a=math.atan2(s.d[0],-s.d[1]);s.n=(math.cos(s.a),math.sin(s.a))
        s.drop=nst*.17;s.t1=nb*BAY;s.tg=s.t1+gl;s.zl=-s.drop*nb;s.zs=s.zl-2.04
    def P(s,t,q): return (s.o[0]+s.d[0]*t+s.n[0]*q,s.o[1]+s.d[1]*t+s.n[1]*q)
    def TS(s,x,y): x-=s.o[0];y-=s.o[1];return (x*s.d[0]+y*s.d[1],x*s.n[0]+y*s.n[1])
    def z(s,t): u=t/BAY;return 0 if u<=0 else s.zl if u>=s.nb else -s.drop*u
_d=(math.sin(A0),-math.cos(A0));_n=(math.cos(A0),math.sin(A0));_o=(_d[0]*98.4+_n[0]*3.3,_d[1]*98.4+_n[1]*3.3)
# steps: south 104, east 120 (118), north 128, west 168 (166). OSM ends: east 308,66 (runs on over Arzani road), north -52,276, west hall front -279
ST=[Stair('S',_o,(_o[0]+_d[0],_o[1]+_d[1]),8,13),Stair('E',(104.,23.2),(308.,66.),8,15),Stair('N',(-32.5,163.),(-52.,276.),4,32),Stair('W',(-91.5,-24.7),(-256.,-67.),7,24,36.)]
# North forecourt, gate metres (q to the west, k uphill): the small Thwesaykan pond (OSM 1554304857) and the pavement up to the kerb of Arzani road
NPOND=[(9.0,-17.0),(10.2,-17.6),(19.3,-16.3),(20.6,-15.4),(21.1,-13.3),(18.6,3.2),(17.8,4.1),(16.6,4.1),(9.4,1.6),(9.0,.9)]
NPAVE=[(-14,2.6),(-14,-4.3),(-10,-7.9),(-5.5,-12),(0,-16.4),(4,-19.6),(22.8,-19.6),(22.8,5.8),(9.6,5.8),(9.6,2.6)]
UP=(122.6,-19.2)                                             # Arzani road passes under the eastern stairway: t, road level
RECT=[(-65,-127),(135,-66),(59,193),(-145,137)]
def rect_out(x,y):                                            # signed distance outside the terrace compound
    m=-1e9
    for (x0,y0),(x1,y1) in zip(RECT,RECT[1:]+RECT[:1]): L=math.hypot(x1-x0,y1-y0);m=max(m,((x-x0)*(y1-y0)-(y-y0)*(x1-x0))/L)
    return m
def dem(x,y):
    xs,ys,z=D['xs'],D['ys'],D['z'];x=min(max(x,xs[0]),xs[-1]-.01);y=min(max(y,ys[0]),ys[-1]-.01);i=int((x-xs[0])//60);j=int((y-ys[0])//60);f=(x-xs[i])/60;g=(y-ys[j])/60;w=len(xs)
    return (z[j*w+i]*(1-f)+z[j*w+i+1]*f)*(1-g)+(z[(j+1)*w+i]*(1-f)+z[(j+1)*w+i+1]*f)*g
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
LAKE=[XY(e) for e in E if e['type']=='way' and 'geometry' in e and e.get('tags',{}).get('natural')=='water']
def inside(q,x,y):
    r=False
    for (x1,y1),(x2,y2) in zip(q,q[1:]+q[:1]):
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: r=not r
    return r
def base(x,y):
    s=rect_out(x,y);far=min(-15,max(-29,dem(x,y)-66+2));return -4.5+(far+4.5)*ss(0,125,s)
LZ=[min(base(*p) for p in q)-.3 for q in LAKE]
def ground(x,y):
    s=rect_out(x,y)
    if s<-1: return -.6
    h=base(x,y)
    for S in ST:
        t,q=S.TS(x,y);a=abs(q);wide=150 if S.key=='S' else 34;fade=330 if S.key=='S' else 80
        if t<S.t1: k=(1-ss(12.5,30,a))*ss(-9,1,t);h=h*(1-k)+min(h,S.z(t)-.8)*k
        f=ss(S.t1-45,S.t1,t)*(1-ss(wide,fade,a))*(1 if S.key=='S' else 1-ss(S.tg+25,S.tg+75,t));h=h*(1-f)+(S.zs-.5)*f
        if a<20 and t>1: k=1-ss(14,20,a);h=h*(1-k)+min(h,S.z(t)-.8,S.zs-.5 if t>S.t1 else 0)*k
    t,q=ST[1].TS(x,y);k=(1-ss(9,24,abs(t-UP[0])))*(1-ss(26,75,abs(q)));h=h*(1-k)+min(h,UP[1])*k
    for q,z in zip(LAKE,LZ):
        if inside(q,x,y): h=z-1.2
    return h
def obb(q,a=math.radians(14.6)):
    c,s=math.cos(a),math.sin(a);u=[x*c+y*s for x,y in q];v=[-x*s+y*c for x,y in q];cu,cv=(max(u)+min(u))/2,(max(v)+min(v))/2
    return cu*c-cv*s,cu*s+cv*c,(max(u)-min(u))/2,(max(v)-min(v))/2
def area(q): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:])))/2
def face(ox,oy): return math.atan2(ox,-oy)                    # rotation that turns local -y toward (ox,oy)
WID=dict(primary=11,secondary=9,residential=6,service=4.5,primary_link=6,secondary_link=6)
ROADS=[(XY(e),WID[e['tags']['highway']]) for e in E if e['type']=='way' and 'geometry' in e and e.get('tags',{}).get('highway') in WID]
_cell={}
for _q,_w in ROADS:
    for (x0,y0),(x1,y1) in zip(_q,_q[1:]):
        n_=max(1,int(math.hypot(x1-x0,y1-y0)/3))
        for i in range(n_+1): x,y=x0+(x1-x0)*i/n_,y0+(y1-y0)*i/n_;_cell.setdefault((int(x//12),int(y//12)),[]).append((x,y,_w))
def near_road(x,y): return any((x-u)**2+(y-v)**2<(w/2+2.5)**2 for i in(-1,0,1) for j in(-1,0,1) for u,v,w in _cell.get((int(x//12)+i,int(y//12)+j),()))
BRIDGES=[XY(BY[i]) for i in(1553972725,1553972739,444461998)]
def build():
    I={};C=[];B=[];town=[];rnd=random.Random(3)
    def put(k,x,y,z=0,r=0,sx=1,sy=None,sz=None): I.setdefault(k,[]).append([round(v,3) for v in(x,y,z,r,sx,sy or sx,sz or sx)])
    skip={117379705,117389465}
    cor=lambda x,y,m:any(abs(S.TS(x,y)[1])<m+(13 if S.TS(x,y)[0]>0 else 6.5) and -14-m*.6<S.TS(x,y)[0]<S.tg+16+m for S in ST)
    for e in E:
        t=e.get('tags',{})
        if e['type']!='way' or 'geometry' not in e: continue
        q=XY(e)
        if 'building:part' in t and len(q)<9:                  # little stupas that stand on the plinth
            x,y,a,b=obb(q);r=math.hypot(x,y);w=(a+b)
            if 38<r<56 and 1.6<w<11: big=w>6;put('zedi',x,y,6.1,A0,*(lambda k:(k,k,k))((17. if big else 9.6*(w/3.6)**.5)/8))
            continue
        if 'building' not in t or e['id'] in skip or t.get('building')=='roof' and rect_out(*obb(q)[:2])>5: continue
        x,y,a,b=obb(q);r=math.hypot(x,y);out=rect_out(x,y);hh=float((''.join(c for c in t.get('height','0').split(' ')[0] if c in '0123456789.') or 0))
        if out>-2.5:
            if cor(x,y,min(a,b)) or min(a,b)<3.4 and max(a,b)>16: continue
            if area(q)>25 and r<420: town.append(dict(x=x,y=y,a=a*.95,b=b*.95,h=hh or (4+rnd.random()*4 if area(q)<500 else 8),z=ground(x,y)))
            continue
        if r<52: continue
        m=max(a,b)
        if m<2.9:
            if r<72: put('shrine' if rnd.random()<.72 else 'zediw' if rnd.random()<.4 else 'zedi',x,y,0,face(x,y),*(lambda k:(k,k,k))(min(1.35,max(.92,(a+b)/3.0))*1.08))
            else: put('zedi' if rnd.random()<.7 else 'zediw',x,y,0,A0,*(lambda k:(k,k,k))(min(1.4,max(.85,(a+b)/4.2))*1.08))
            C.append([round(x,2),round(y,2),round(max(a,b)+.35,2)]);continue
        if r<84 and 7<m<13: put('hall',x,y,0,face(-x,-y)+math.pi,min(a,b)/9.6);B.append([x,y,face(-x,-y)+math.pi,min(a,b)*.62,min(a,b)*.62,1]);continue
        if cor(x,y,min(a,b)*.8): continue
        zk=lambda k:min(1.4,max(.72,k*(1 if not hh else min(1.3,max(.8,hh/6)))))
        fa=round((face(-x,-y)-A0)/(math.pi/2))*math.pi/2+A0;sw=round((fa-A0)/(math.pi/2))%2
        w,h=(b,a) if sw else (a,b);w*=.93;h*=.93
        if max(w,h)/min(w,h)>1.55:
            if h>w: fa+=math.pi/2;w,h=h,w
            put('tazL',x,y,0,fa,w/12.5,h/7.0,zk((w*h/87)**.5))
        elif m>6.2: put('tazM',x,y,0,fa,w/8.5,h/8.5,zk((w*h/72)**.5))
        else: put('tazS',x,y,0,fa,w/5,h/5,zk((w*h/25)**.5))
        B.append([x,y,fa,w,h,0])
    x,y,a,b=obb(XY(BY[117389465]));put('zedi',x,y,3.2,A0,5.0);B.append([x,y,A0,a,b,0]);naung=[x,y,a,b]
    for i in range(24):
        a=i*math.pi/12+.1;x,y=97*math.cos(a),97*math.sin(a)
        if not cor(x,y,0):
            if all(math.hypot(x-c[0],y-c[1])>c[2]+.6 for c in C) and all(abs((x-c[0])*math.cos(c[2])+(y-c[1])*math.sin(c[2]))>c[3]+1 or abs(-(x-c[0])*math.sin(c[2])+(y-c[1])*math.cos(c[2]))>c[4]+1 for c in B): put('lamp',x,y,0,a+math.pi/2);C.append([x,y,.3])
    for S in ST:
        for i in range(S.nb): x,y=S.P(BAY*i,0);put('bay%d'%S.nst,x,y,-S.drop*i,S.a)
        for i in range(1,S.nb,2): x,y=S.P(BAY*i-3.7,0);put('spire',x,y,-S.drop*(i-.17)+12.4,S.a)
        x,y=S.P(S.tg,0);put('gate'+S.key.replace('S',''),x,y,S.zl,S.a);x,y=S.P(0,0);put('topporchr' if S.key in'EN' else 'topporch',x,y,0,S.a)
        t,w,h,k=dict(S=(1.2,8.9,0,1.),E=(1.0,7.,1.15,.86),N=(4.3,6.6,-1.6,1.04),W=(2.6,11.3,.62,1.))[S.key]
        for q in(-1,1): x,y=S.P(S.tg+t,q*w);put('chinthen' if S.key=='N' else 'chinthe',x,y,S.zl+h,S.a,q*k,k,k)
    # trees on the slopes
    pts=[];tr=0
    while len(pts)<1250 and tr<60000:
        tr+=1;x,y=rnd.uniform(-430,430),rnd.uniform(-520,420);s=rect_out(x,y)
        if s<7 or any((t>-20 and t<S.tg+(46 if S.key=='S' else 20) and abs(q)<20) or (S.key=='S' and (t>S.t1-6 and abs(q)<70 and t<S.tg+45 or t>S.tg and abs(q)<16)) for S in ST for t,q in(S.TS(x,y),)) or any(inside(q,x,y) for q in LAKE) or near_road(x,y): continue
        if s>220 and rnd.random()<.4 or any(abs(x-b['x'])<b['a']+4 and abs(y-b['y'])<b['b']+4 for b in town) or any((x-u)**2+(y-v)**2<34 for u,v in pts): continue
        pts.append((x,y));k=rnd.random();put('palm' if k<.24 else 'tree',x,y,ground(x,y)-.2,rnd.random()*6.28,rnd.uniform(.75,1.25))
    for s,q in((1,24),(-1,-24),(1,33),(-1,-33),(1,43),(-1,-43)): x,y=ST[0].P(ST[0].tg+3+rnd.random()*4,q);put('palm',x,y,ground(x,y),rnd.random()*6,1.15)
    # north gate surroundings: hall with towers east of it (OSM 444334692); no trees in the pond, on the pavement or in that hall
    N=ST[2];E0=XY(BY[444334692])
    def off(p):
        t,q=N.TS(p[0],p[1]);k=N.tg-t;return not(inside(NPAVE,q,k) or (8<q<25 and -20<k<21) or (-44<q<-9 and 0<k<64))
    town=[b for b in town if off((b['x'],b['y'])) and off((b['x']+b['a'],b['y'])) and off((b['x']-b['a'],b['y']))]
    I['tree']=[p for p in I['tree'] if off(p)];I['palm']=[p for p in I['palm'] if off(p)]
    # houses the survey puts against a stairway or the terrace wall end where those begin
    ca,sa=math.cos(math.radians(14.6)),math.sin(math.radians(14.6));keep=[]
    for b in town:
        for _ in range(40):
            hit=None
            for i in range(17):
                for j in range(17):
                    u,v=(i/8-1)*(b['a']+.9),(j/8-1)*(b['b']+.9);x,y=b['x']+u*ca-v*sa,b['y']+u*sa+v*ca
                    if rect_out(x,y)<.5 or any(-5<t<S.tg+30 and abs(q)<(13 if t<S.t1 else 17.5) for S in ST for t,q in(S.TS(x,y),)): hit=hit or [0,0];hit[0]+=u;hit[1]+=v
            if not hit: break
            k=0 if abs(hit[0])/b['a']>abs(hit[1])/b['b'] else 1;s=-1 if hit[k]>0 else 1;d=min(.5,b['ab'[k]]*.2);b['ab'[k]]-=d;b['x']+=s*d*(ca if k==0 else -sa);b['y']+=s*d*(sa if k==0 else ca)
        if not hit and min(b['a'],b['b'])>2: keep.append(b)
        else: print('house left out',b)
    town=keep
    # shops on the landings, the ones across the aisle turned round
    rs=random.Random(12)
    for S in ST:
        if S.key=='W': continue
        for i in range(S.nb):
            for j in range(4):
                u=2.2+4.3*j
                if u+1.7>BAY-S.nst*.35: continue
                for q in(-1,1): x,y=S.P(BAY*i+u,q*7.6);put('stall%d'%rs.randrange(3),x,y,-S.drop*i,S.a+(0 if q>0 else math.pi))
    for k,q,n,a,b in((21,-28.7,'tazM',4.1,3.9),(39,-28.5,'tazL',15.,8.),(56,-29,'tazM',4.4,4.4)): x,y=N.P(N.tg-k,q);u,v=dict(tazM=(9.1,9.1),tazL=(13.1,7.6))[n];put(n,x,y,N.zs-.1,N.a+(math.pi/2 if n=='tazL' else 0),a/u,b/v,.95 if n=='tazL' else .9)
    for k,q in((7.5,12),(7.5,17),(23,15),(33,13.5),(8,-16),(1,-17)): x,y=N.P(N.tg-k,q);put('palm',x,y,N.zs-.2,q,.8)
    # crowns keep clear of houses, stairway roofs and the footbridges
    ca,sa=math.cos(math.radians(14.6)),math.sin(math.radians(14.6))
    def gap(x,y):
        d=min(math.hypot(max(0,abs(u*ca+v*sa)-b['a']-.8),max(0,abs(v*ca-u*sa)-b['b']-.8)) for b in town for u,v in((x-b['x'],y-b['y']),))
        for S in ST: t,q=S.TS(x,y);d=min(d,math.hypot(max(0,-6-t,t-S.tg-4),max(0,abs(q)-11)))
        for w in BRIDGES:
            for (x0,y0),(x1,y1) in zip(w,w[1:]): f=min(1,max(0,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2+1e-9)));d=min(d,max(0,math.hypot(x-x0-f*(x1-x0),y-y0-f*(y1-y0))-3))
        return d
    I['tree']=[p for p in I['tree'] if gap(p[0],p[1])>4.2*p[4]]
    I['palm']=[p for p in I['palm'] if gap(p[0],p[1])>1.2 or abs(p[4]-1.15)<1e-6 or p[4]==.8]
    return I,C,B,town,naung
# ---------------------------------------------------------------- historic places, posts and bells, at their surveyed OpenStreetMap points
NODE={e['id']:((e['lon']-LO)*K,(e['lat']-LA)*110660) for e in E if e['type']=='node' and e.get('tags')}
POSTS=[('sun',4419534529),('mon',4419534526),('mon',4419534527),('tue',4419447860),('wed',4419447861),('wed',4419447864),('sat',4419447863),('thu',4419534530),('thu',4419534531),('rahu',4419534528),('fri',4419534524),('fri',4419534525)]
def rites(I,C,B):
    """Adds what visitors use on the terrace; returns the lists the browser needs."""
    PL=XY(BY[779515064])[:-1];S0=ST
    def edge(x,y):                                              # distance to the plinth outline, negative inside
        d=1e9
        for (x0,y0),(x1,y1) in zip(PL,PL[1:]+PL[:1]):
            L=(x1-x0)**2+(y1-y0)**2;t=min(1,max(0,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/L));d=min(d,math.hypot(x-x0-t*(x1-x0),y-y0-t*(y1-y0)))
        return -d if inside(PL+PL[:1],x,y) else d
    def room(x,y,r):
        if edge(x,y)<r+.1 or rect_out(x,y)>-r-1: return False
        if any(abs(S.TS(x,y)[1])<6.4+r and S.TS(x,y)[0]>-14.5-r for S in S0): return False
        if any(math.hypot(x-c[0],y-c[1])<c[2]+r+.15 for c in C): return False
        for b in B:
            X,Y,c,s=x-b[0],y-b[1],math.cos(b[2]),math.sin(b[2])
            if max(abs(X*c+Y*s)-b[3],abs(-X*s+Y*c)-b[4])<r+.15: return False
        return True
    H=[(p[0],p[1],p[3],10.1*p[4]) for p in I['hall']]
    def steps(x,y): return any(max(abs((x-a)*math.cos(r)+(y-b)*math.sin(r)),abs(-(x-a)*math.sin(r)+(y-b)*math.cos(r)))<w+.3 for a,b,r,w in H)   # on the steps of a devotional hall
    def spot(x,y,r,far=9.):                                     # nearest free place to a surveyed point
        for q in range(int(far/.25)):
            n=max(1,q*5)
            for i in range(n):
                a=i*2*math.pi/n;u,v=x+q*.25*math.cos(a),y+q*.25*math.sin(a)
                if room(u,v,r): return u,v
        raise SystemExit('no room at %.1f %.1f'%(x,y))
    def put(k,x,y,z=0,r=0,sx=1,sy=None,sz=None): I.setdefault(k,[]).append([round(v,3) for v in(x,y,z,r,sx,sy or sx,sz or sx)])
    def take(k,x,y,far=6.):                                     # remove the stand-in pavilion that is nearest to a point
        i=min(range(len(I[k])),key=lambda i:math.hypot(I[k][i][0]-x,I[k][i][1]-y));p=I[k][i];assert math.hypot(p[0]-x,p[1]-y)<far,(k,x,y);del I[k][i];return p
    out=dict(posts=[],bells=[],pots=[],moved=[])
    # the two great bells hang in their own pavilions instead of an altar
    for key,nd,k in(('singu',4419547588,1.),('tharra',4419569939,1.205)):            # 24 t and 42 t: the second is scaled by the cube root of the weights
        x,y=NODE[nd];p=take('tazM',x,y);I.setdefault('tazB',[]).append(p);j=next(j for j,b in enumerate(B) if abs(b[0]-p[0])<.01 and abs(b[1]-p[1])<.01);del B[j]
        c,s=math.cos(p[3]),math.sin(p[3])
        for ix in range(-1,2):
            for iy in range(-1,2):
                if ix or iy: a,b=ix*7.6*p[4],iy*7.6*p[5];C.append([round(p[0]+a*c-b*s,2),round(p[1]+a*s+b*c,2),.38])
        r=p[3];z=.5*p[6];put('bellframe',p[0],p[1],z,r,k);put('bell',p[0],p[1],z+2.62*k,r,k);C.append([p[0],p[1],1.02*k])
        for q in(-1,1): C.append([round(p[0]+q*1.55*k*c,2),round(p[1]+q*1.55*k*s,2),.32])
        out['bells'].append(dict(key=key,x=p[0],y=p[1],z=round(z,3),r=r,k=k))
    x,y=NODE[4419569938];p=take('tazS',x,y);I.setdefault('inscr',[]).append(p)                       # Dhammazedi slabs
    x,y=NODE[3978301045];p=take('tazM',x,y);out['replica']=[round(p[0],2),round(p[1],2)];j=next(j for j,b in enumerate(B) if abs(b[0]-p[0])<.01 and abs(b[1]-p[1])<.01);del B[j];C.append([p[0],p[1],3.1])
    x,y=NODE[4419552356];x,y=spot(x,y,3.4);put('foot',x,y,0,A0);B.append([x,y,A0,2.7,2.7,0]);out['foot']=[round(x,2),round(y,2)]
    q=XY(BY[444474230]);x,y=obb(q)[:2];x,y=spot(x,y,3.2);put('well',x,y,0,A0);B.append([x,y,A0,2.8,2.8,0]);out['well']=[round(x,2),round(y,2)]
    for n in(4419423175,4419423180,4419423186,4419552355,4419569934,4419569935):
        x,y=NODE[n]
        if rect_out(x,y)>-2.5: d=rect_out(x,y)+4.2;x-=d*x/math.hypot(x,y);y-=d*y/math.hypot(x,y)
        try: x,y=spot(x,y,2.9)
        except SystemExit: print('bodhi skipped',n);continue
        put('bodhi',x,y,0,n%7,.86);C.append([round(x,2),round(y,2),2.65]);out.setdefault('bodhi',[]).append([round(x,2),round(y,2)])
    # twelve planetary posts, image facing the visitor, a lamp rack on one side and an incense pot on the other
    for d,n in POSTS:
        x0,y0=NODE[n];x,y=spot(x0,y0,1.45);r=face(x,y);c,s=math.cos(r),math.sin(r);at=lambda a,b:(x+a*c-b*s,y+a*s+b*c);C.append([round(x,2),round(y,2),1.36]);k=.36
        put('post',x,y,0,r);put('a_'+d,*at(0,-.80),.36,r,.74);I.setdefault('bimages',[]).append([round(v,3) for v in(*at(0,-.05),.62,r,k,k,k)]);e=dict(d=d,x=round(x,2),y=round(y,2),r=round(r,4))
        best=None
        for sd in(1,-1):
            for a in(2.55,2.8,3.1,3.5,4.):
                for b in(-.2,.3,.8,-.7,-1.2):
                    q=at(sd*a,b)
                    if best is None and not any(steps(*at(sd*a+t,b)) for t in(-.95,.95)) and all(room(*at(sd*a+t,b),.34) for t in(-.7,0,.7)): best=(sd,*q)
        if best: put('rack',best[1],best[2],0,r);C+= [[round(best[1]+t*c,2),round(best[2]+t*s,2),.34] for t in(-.62,0,.62)];e['rack']=[round(best[1],3),round(best[2],3)]
        sd=-best[0] if best else 1
        for a,b in((1.95,-.7),(2.2,-.3),(2.2,.4),(2.5,0),(3.,0)):
            q=at(sd*a,b)
            if room(*q,.3) and not steps(*q): e['pot']=[round(q[0],2),round(q[1],2)];break
        out['posts'].append(e);print(d,'moved %.1f m'%math.hypot(x-x0,y-y0),'rack' if best else 'NO RACK','pot' if 'pot' in e else 'NO POT')
    q=XY(BY[444477582])[:-1];out['aung']=[[round(a,2) for a in p] for p in q];I['aung']=[[0,0,0,0,1,1,1]]
    return out
def plan():                                                     # surveyed outlines for the visitor's map
    r=lambda q:[[round(a,1) for a in p] for p in q];M=dict(bld=[],water=[],road=[],steps=[])
    for e in E:
        t=e.get('tags',{})
        if e['type']!='way' or 'geometry' not in e: continue
        q=XY(e);x=sum(p[0] for p in q)/len(q);y=sum(p[1] for p in q)/len(q)
        if t.get('natural')=='water': M['water'].append(r(q))
        elif t.get('highway') in WID and min(math.hypot(*p) for p in q)<420: M['road'].append([WID[t['highway']],r(q)])
        elif t.get('building') and math.hypot(x,y)<330 and area(q)>3: M['bld'].append([1 if rect_out(x,y)<0 else 0,r(q)])
    return M
if __name__=='__main__':
    I,C,B,town,naung=build()
    out=dict(inst=I,circles=C,boxes=[[round(v,3) for v in b] for b in B],plinth=[[round(a,2) for a in p] for p in XY(BY[779515064])[:-1]],rect=RECT,naung=naung,
        stairs=[dict(key=S.key,ox=S.o[0],oy=S.o[1],a=S.a,nb=S.nb,nst=S.nst,bay=BAY,t1=S.t1,tg=S.tg,zl=S.zl,zs=S.zs,rise=.17,tread=.35) for S in ST])
    fresh=rites(I,C,B);out['boxes']=[[round(v,3) for v in b] for b in B];out['rites']=fresh;out['plan']=plan();out['nodes']={str(n):[round(a,1) for a in NODE[n]] for n in NODE if math.hypot(*NODE[n])<235}
    alt=[]                                                       # Buddha images on the altars, true to proportion whatever the hall's stretch
    for n,(a,yb,ev) in dict(hall=(9,5.58,6.),tazS=(4.5,2.475,3.8),tazM=(8,4.4,5.),tazL=(12,3.575,5.)).items():
        for x,y,z,r,sx,sy,sz in I[n]:
            k=min(1.4*sy,(ev-1.8)*sz/2.35,.42*a*sx);c,s=math.cos(r),math.sin(r)
            for i,u in((0,0),(-1,.55),(1,.55)):
                X=i*a*.3*sx;Y=(yb-1.42)*sy;w=k*(u or 1);I.setdefault('bimages' if i else 'bimage' if n=='hall' else 'bimagem',[]).append([round(v,3) for v in(x+X*c-Y*s,y+X*s+Y*c,z+1.5*sz,r,w,w,w)])
            Y=(yb-1.42)*sy-2.9;alt.append([round(v,2) for v in(x-Y*s,y+Y*c,z+(ev-1.)*sz)])
    out['altar']=alt
    json.dump(out,open(R+'/public/layout.json','w'));print({k:len(v) for k,v in I.items()},'town',len(town),'circles',len(C),'boxes',len(B))
