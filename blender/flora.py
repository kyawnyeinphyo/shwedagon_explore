"""Trees with real branching: trunk, limbs, boughs and twigs, and sprigs of leaves on the twigs. Three levels of detail share one skeleton."""
import math, random, numpy as np
from geo import *
UPV=V(0,0,1)
# n: boughs per level, L: their lengths, e: how steeply they leave, up: how much they bend to the light, fork: height of the first limb, q: leaf picture in the atlas
SPEC=dict(
 treea=dict(seed=11,H=5.2,r=.46,fork=.52,n=(8,7,6),L=(5.4,2.7,1.2),e=(.50,.36,.25),up=(.10,.16,.10),lead=.35,q=0,leaf=.60,flat=.42),   # rain tree: wide umbrella
 treeb=dict(seed=23,H=7.6,r=.36,fork=.30,n=(12,6,6),L=(3.7,1.9,1.05),e=(.70,.45,.35),up=(.16,.10,.0),lead=.9,q=1,leaf=.50,flat=.9),      # mango: dense and round
 treec=dict(seed=37,H=10.6,r=.33,fork=.36,n=(14,5,6),L=(3.5,1.8,1.05),e=(.80,.50,.35),up=(.22,.16,.06),lead=1.,q=1,leaf=.52,flat=1.1))    # tall and open
def _path(r,a,d,L,n,up,wob):
    P=[a];d=unit(d)
    for i in range(n): d=unit(d+UPV*up*(1/n)*2.2+V(r.gauss(0,wob),r.gauss(0,wob),r.gauss(0,wob*.7)));P.append(P[-1]+d*L/n)
    return P
def skeleton(s):
    r=random.Random(s['seed']);B=[]                             # (points, radii, level)
    H=s['H'];n=14;P=[V(0,0,-.9)]+_path(r,V(0,0,0),V(r.gauss(0,.05),r.gauss(0,.05),1),H,n,.10,.055);R=[s['r']*1.55]+[s['r']*((1-.62*i/n)*(1+.55*math.exp(-i*H/n/.35))) for i in range(n+1)];B.append((P,R,0))
    def shoot(par,lv):
        Q,q,_=par;N=s['n'][lv];
        for i in range(N):
            f=(i+.5+r.uniform(-.3,.3))/N;t=(s['fork']+(1-s['fork'])*f if lv==0 else .22+.78*f)*(len(Q)-1.001);k=int(t);g=t-k;a=Q[k]*(1-g)+Q[k+1]*g;ra=q[k]*(1-g)+q[k+1]*g;d=unit(Q[k+1]-Q[k]);u=unit(np.cross(d,V(.31,.95,.05)));w=np.cross(d,u);an=i*2.399+r.uniform(-.35,.35)+par[2]
            side=u*math.cos(an)+w*math.sin(an);e=s['e'][lv]*r.uniform(.8,1.2);D=side*math.cos(e*.9)+d*math.sin(e*.9)
            if lv: D=unit(D*V(1,1,s['flat'] if D[2]<0 else 1)+UPV*.12)
            z=(1-.55*(f if s['lead']>.5 else .25*f)) if lv==0 else 1-.45*f;L=s['L'][lv]*z*r.uniform(.8,1.15);m=(9,6,4)[lv];p=_path(r,a,D,L,m,s['up'][lv],(.11,.13,.12)[lv]);r0=min(ra*.72,(.20,.060,.017)[lv]*(.6+.5*z));b=(p,[r0*(1-(.72,.74,.65)[lv]*j/m)*(1.25 if j==0 else 1) for j in range(m+1)],lv+1);B.append(b)
            if lv<2: shoot(b,lv+1)
        if lv==2: return
    shoot(B[0],0);return B
def limb(m,b,n,knots=0.):                                       # tube whose bark keeps its scale: whole turns of the picture round it, metres along it
    P,R,_=b;pts=[np.asarray(p,float) for p in P];rep=max(1,round(2*math.pi*max(R[1:])/.75));G=[];U=[];L=0;a=None
    for i,p in enumerate(pts):
        t=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);a=unit(np.cross(t,V(.2,.98,0)) if a is None else a-t*np.dot(a,t));c=np.cross(a,t)
        if i: L+=np.linalg.norm(p-pts[i-1])
        f=lambda k:R[i]*(1+knots*(.10*math.sin(3*k*6.283/n+L*.8)+.07*math.sin(5*k*6.283/n-L*1.7)+.16*math.exp(-max(0,p[2])/.45)*math.cos(5*k*6.283/n+.6)))
        G.append([p+f(k%n)*(a*math.cos(k*2*math.pi/n)+c*math.sin(k*2*math.pi/n)) for k in range(n+1)]);U.append([(k/n*rep,L/.75) for k in range(n+1)])
    m.grid(G,U,'bark',True)
def sprig(m,r,p,d,s,q,fold=.30,two=True,droop=.25):            # leaf card growing from p along d, creased down the middle; q picks a quarter of the leaf atlas
    d=unit(d);u=unit(np.cross(d,unit(V(r.gauss(0,1),r.gauss(0,1),r.gauss(.6,1)))));w=np.cross(u,d);w=w if w[2]>0 else -w;x,y=q%2,q//2;uv=lambda a,b:((x+.004+.992*a)/2,1-(y+1-(.004+.992*b))/2);T=p+d*s-UPV*s*droop*.6;h=s*.5;f=w*h*fold
    if two: m.face([p-u*h+f,p,T,T-u*h+f],'leaf',[uv(0,0),uv(.5,0),uv(.5,1),uv(0,1)]);m.face([p,p+u*h+f,T+u*h+f,T],'leaf',[uv(.5,0),uv(1,0),uv(1,1),uv(.5,1)])
    else: m.face([p-u*h,p+u*h,T+u*h,T-u*h],'leaf',[uv(0,0),uv(1,0),uv(1,1),uv(0,1)])
def tree(name,lod):                                             # lod 0: close, 1: middle, 2: far
    s=SPEC[name];B=skeleton(s);r=random.Random(5);m=Mesh();sides=((26,12,7,4),(12,7,4,0),(6,4,0,0))[lod]
    for b in B:
        if not sides[b[2]]: continue
        P,R,l=b
        if lod and l: P,R=P[::2]+([P[-1]] if len(P)%2==0 else []),R[::2]+([R[-1]] if len(R)%2==0 else [])
        limb(m,(P,R,l),sides[l],1. if l==0 else 0.)
    for b in B:
        P,_,l=b
        if lod==2:
            if l==2:
                for k in range(4 if name!='treeb' else 3): i=r.randrange(1,len(P));sprig(m,r,P[i]-UPV*.3+V(r.gauss(0,.45),r.gauss(0,.45),r.gauss(0,.3)),unit(P[-1]-P[0])*.5+V(r.gauss(0,.6),r.gauss(0,.6),r.uniform(.1,.9)),r.uniform(1.55,2.0),3,two=False)
            continue
        if l==3:
            n=(9,3)[lod]
            for k in range(n):
                t=(.18+.82*(k+.5)/n)*(len(P)-1.001);i=int(t);p=P[i]*(1-t+i)+P[i+1]*(t-i);d=unit(P[i+1]-P[i]);sd=np.cross(d,UPV)*(1 if k%2 else -1);D=d*r.uniform(.4,1.)+unit(sd+V(0,0,1e-6))*r.uniform(.3,1.1)+UPV*r.uniform(-.25,.65)
                if lod==0: sprig(m,r,p,D,s['leaf']*r.uniform(.8,1.2),s['q'])
                else: sprig(m,r,p-unit(D)*.12,D,r.uniform(.95,1.25),3,two=False)
        elif l==2 and lod==0:
            for k in range(4): i=r.randrange(2,len(P));sprig(m,r,P[i],P[i]-P[i-1]+V(r.gauss(0,.6),r.gauss(0,.6),r.uniform(0,.8)),s['leaf']*r.uniform(.8,1.1),s['q'])
    return m
def palm(lod):                                                  # coconut palm: ringed trunk, arching fronds with separate leaflets, old hanging fronds, nuts
    r=random.Random(2);m=Mesh();P=[V(0,0,-1)];n=30 if lod==0 else 8
    for i in range(n+1): t=i/n;P.append(V(.75*t*t-.50*t,.12*math.sin(t*3),12.4*t))
    rad=lambda z:.155+.17*math.exp(-max(0,z)/.5)+.02*(1-z/12.4);K=16 if lod==0 else 7;G=[];U=[]
    for i,p in enumerate(P):
        for e in((.0,1.05),(.45,.97)) if lod==0 and i and i<len(P)-1 else((0,1.),):
            q=p+(P[min(i+1,len(P)-1)]-p)*e[0];G.append([q+rad(q[2])*e[1]*V(math.cos(k*6.28318/K),math.sin(k*6.28318/K),0) for k in range(K+1)]);U.append([(k/K*2,q[2]/.9) for k in range(K+1)])
    m.grid(G,U,'palmbark');o=P[-1]
    if lod==0:
        for i in range(14): a=i*2.4;m.ball(o+V(math.cos(a)*.27,math.sin(a)*.27,-.30-.12*(i%3)),(.115,.115,.145),'nut',10,8)
        for i in range(16): a=i*2.399;m.tube([o+V(math.cos(a)*.10,math.sin(a)*.10,-.35),o+V(math.cos(a)*.22,math.sin(a)*.22,.10),o+V(math.cos(a)*.30,math.sin(a)*.30,.45)],[.09,.06,.035],'palmbark',6)
    for i in range(30):
        a=i*2.399+r.uniform(-.15,.15);age=i/29;e=1.35-1.75*age+r.uniform(-.1,.1);L=r.uniform(3.7,4.6);h=V(math.cos(a),math.sin(a),0);q=V(-math.sin(a),math.cos(a),0);N=40 if lod==0 else 7;C=[]
        c=o+UPV*.1;an=e
        for k in range(N+1): C.append(c);c=c+(h*math.cos(an)+UPV*math.sin(an))*L/N;an-=(1.05+.75*age)/N*(.5+1.1*k/N)
        mt='palmleaf' if age<.9 else 'palmdry'
        if lod==0:
            m.tube(C[::4],[.034*(1-.85*k/10) for k in range(len(C[::4]))],'greenleaf' if age<.9 else 'palmbark',5)
            for k in range(3,N+1):
                t=k/N;d=unit(C[k]-C[k-1]);up=np.cross(q,d);up=up if up[2]>0 or age>.8 else -up;l=1.02*math.sin(min(1,(t+.08)*2.1)*1.5708)*(1-.62*max(0,t-.45)/.55)
                for g in(-1,1):
                    w=unit(q*g*.86+d*(.35+.55*t)+up*.18+V(r.gauss(0,.05),r.gauss(0,.05),r.gauss(0,.05)));b=C[k]+d*r.uniform(-.02,.02);dr=(.30+.45*age)*l;x=d*.036;p1=b+w*l*.45-UPV*dr*.16;p2=b+w*l*.93-UPV*dr*.85;y0,y1=r.random()*.8,.12
                    uv=[(.02,y0),(.02,y0+y1),(.5,y0+y1),(.5,y0)];m.face([b-x*.5,b+x*.5,p1+x,p1-x],mt,uv);m.face([p1-x,p1+x,p2],mt,[(.5,y0),(.5,y0+y1),(.98,y0+y1*.5)])
        else:
            A=[];Q=[]
            for k,c in enumerate(C): w=.92*math.sin(min(1,(k/N+.12)*2.)*1.5708)*(1-.45*max(0,k/N-.5)/.5);dn=UPV*(.30+.35*age)*w;A.append([c-q*w-dn,c,c+q*w-dn]);Q.append([(.01+.98*k/N,0),(.01+.98*k/N,.5),(.01+.98*k/N,1)])
            m.grid(A,Q,'palmcard')
    return m
def finish(ob,centre,k=1.):
    """Shade the foliage as a volume: light that reaches each sprig through the crown goes in the vertex colour, normals follow the outside of the crown."""
    me=ob.data;nl=len(me.loops);nv=len(me.vertices);co=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);vi=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',vi);np_=len(me.polygons);lt=np.empty(np_,np.int32);me.polygons.foreach_get('loop_total',lt);mi=np.empty(np_,np.int32);me.polygons.foreach_get('material_index',mi)
    names=[x.name for x in me.materials];leaf=np.isin(mi,[i for i,n in enumerate(names) if n in('leaf','palmleaf','palmdry','palmcard')]);wood=np.isin(mi,[i for i,n in enumerate(names) if n in('bark','palmbark','nut')]);pi=np.repeat(np.arange(np_),lt);pc=np.stack([np.bincount(pi,co[vi,j]) for j in range(3)],1)/lt[:,None];fn=np.empty(np_*3,np.float32);me.polygons.foreach_get('normal',fn);fn=fn.reshape(-1,3)
    cr=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cr);cr=cr.reshape(-1,3).copy();A=pc[leaf];ar=np.empty(np_,np.float32);me.polygons.foreach_get('area',ar);W=ar[leaf];c=np.asarray(centre)
    def light(P):
        o=np.empty(len(P));out=P-c;out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-6;D=out*.5+np.array([0,0,.62]);D/=np.linalg.norm(D,axis=1,keepdims=True)
        for i in range(0,len(P),400):
            v=A[None]-P[i:i+400,None];d=np.linalg.norm(v,axis=2)+1e-4;cs=np.einsum('ijk,ik->ij',v,D[i:i+400])/d;o[i:i+400]=(np.clip(cs-.25,0,1)*(d<3.2)*(d>.15)*W[None]/(d*d+.5)).sum(1)
        return np.exp(-o*.17*k)
    out=np.ones(nl);out[np.repeat(leaf,lt)]=(.20+.80*np.repeat(light(A),lt[leaf]));w=np.repeat(wood,lt);u,inv=np.unique(vi[w],return_inverse=True)
    if len(u): out[w]=(.30+.70*light(co[u]))[inv]
    at=me.color_attributes.get('Col') or me.color_attributes.new('Col','FLOAT_COLOR','CORNER');me.color_attributes.active_color=at
    if 'white' in names: old=np.empty(nl*4,np.float32);at.data.foreach_get('color',old);keep=~np.repeat(leaf|wood,lt);out[keep]=old.reshape(-1,4)[keep,0]
    at.data.foreach_set('color',np.column_stack([out,out,out,np.ones(nl)]).astype(np.float32).ravel())
    o=pc-c;o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-6;s=np.sign((fn*(o+np.array([0,0,.35]))).sum(1,keepdims=True));s[s==0]=1;q=o*.62+np.array([0,0,.28])+fn*s*.62;q/=np.linalg.norm(q,axis=1,keepdims=True);L=np.repeat(leaf,lt);cr[L]=np.repeat(q,lt,axis=0)[L];me.normals_split_custom_set(cr.tolist())
