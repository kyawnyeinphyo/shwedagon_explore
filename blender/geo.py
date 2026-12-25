"""Small mesh builder. Metres; x east, y north, z up. UVs are metres unless a strip helper says otherwise."""
import math, numpy as np
V=lambda *a:np.array(a,float)
DETAIL=1                                                # >1: finer curves in every lathe, ball, tube, petal and horn (models named *_hi)
def unit(v): return v/ (np.linalg.norm(v) or 1)
def rotz(a): c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1]],float)
def trans(x,y,z): m=np.eye(4);m[:3,3]=(x,y,z);return m
def scale(x,y=None,z=None): return np.diag([x,y if y is not None else x,z if z is not None else x,1.])
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.M=[np.eye(4)]
    def push(s,M): s.M.append(s.M[-1]@M);return s
    def pop(s): s.M.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def at(s,x=0,y=0,z=0,r=0,k=1): return s.push(trans(x,y,z)@rotz(r)@(scale(k) if np.isscalar(k) else scale(*k)))
    def face(s,pts,mat,uv=None):
        M=s.M[-1];i=len(s.v)
        P=[np.asarray(p,float) for p in pts]
        if uv is None:
            n=np.zeros(3)
            for a in range(len(P)): n+=np.cross(P[a],P[(a+1)%len(P)])
            ax=int(np.argmax(np.abs(n)));uv=[(p[1],p[2]) if ax==0 else (p[0],p[2]) if ax==1 else (p[0],p[1]) for p in P]
        for p in P: s.v.append(M[:3,:3]@p+M[:3,3])
        ids=list(range(i,i+len(P)))
        if np.linalg.det(M[:3,:3])<0: ids=ids[::-1];uv=list(uv)[::-1]
        s.f.append(ids);s.m.append(mat);s.uv.extend(uv)
    def grid(s,P,U,mat,flip=False):                       # P[i][j] points, U[i][j] uvs
        for i in range(len(P)-1):
            for j in range(len(P[0])-1):
                q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
                if flip: q=q[::-1]
                s.face([P[a][b] for a,b in q],mat,[U[a][b] for a,b in q])
    def add(s,o,M=None):
        M=s.M[-1]@(M if M is not None else np.eye(4));i=len(s.v);A=np.array(o.v)@M[:3,:3].T+M[:3,3];s.v.extend(A);s.m.extend(o.m)
        if np.linalg.det(M[:3,:3])>=0: s.f.extend([[k+i for k in f] for f in o.f]);s.uv.extend(o.uv);return
        c=0                                             # mirrored: turn the faces round so they still look outwards
        for f in o.f: s.f.append([k+i for k in f][::-1]);s.uv.extend(list(o.uv[c:c+len(f)])[::-1]);c+=len(f)
    # ---- primitives
    def box(s,x0,y0,z0,x1,y1,z1,mat,top=None,bottom=True):
        a,b,c,d,e,f,g,h=[V(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        for q in([a,b,f,e],[b,c,g,f],[c,d,h,g],[d,a,e,h]): s.face(q,mat)
        s.face([e,f,g,h],top or mat)
        if bottom: s.face([d,c,b,a],mat)
    def lathe(s,prof,n,mat,cap=False,phase=0,uvn=None):
        if n>8: n=round(n*DETAIL)
        rm=max(sum(p[0] for p in prof)/len(prof),.02);w=uvn or 2*math.pi*rm;L=0;P=[];U=[]
        for i,(r,z) in enumerate(prof):
            if i: L+=math.hypot(r-prof[i-1][0],z-prof[i-1][1])
            P.append([V(r*math.cos(phase+t*2*math.pi/n),r*math.sin(phase+t*2*math.pi/n),z) for t in range(n+1)]);U.append([(t/n*w,L) for t in range(n+1)])
        s.grid(P,U,mat)
        if cap: s.face(P[-1][:-1],mat)
    def loft(s,rings,mat,cap=True):                       # rings of equal-length closed polygons
        L=0;R=[list(r)+[r[0]] for r in rings];per=[0]
        for a,b in zip(R[0],R[0][1:]): per.append(per[-1]+float(np.linalg.norm(b-a)))
        U=[]
        for i,r in enumerate(R):
            if i: L+=float(np.mean([np.linalg.norm(a-b) for a,b in zip(r,R[i-1])]))
            U.append([(p,L) for p in per])
        s.grid(R,U,mat)
        if cap: s.face(rings[-1],mat)
    def tube(s,pts,rad,mat,n=6):
        pts=[np.asarray(p,float) for p in pts];P=[];U=[];L=0;n=round(n*DETAIL)
        for i,p in enumerate(pts):
            t=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);a=unit(np.cross(t,V(0,0,1) if abs(t[2])<.95 else V(1,0,0)));b=np.cross(a,t);r=rad[i] if hasattr(rad,'__len__') else rad
            if i: L+=np.linalg.norm(p-pts[i-1])
            P.append([p+r*(a*math.cos(k*2*math.pi/n)+b*math.sin(k*2*math.pi/n)) for k in range(n+1)]);U.append([(k/n,L) for k in range(n+1)])
        s.grid(P,U,mat,True)
    def ball(s,c,r,mat,n=10,m=6):
        r=r if hasattr(r,'__len__') else (r,r,r);c=V(*c);n,m=round(n*DETAIL),round(m*DETAIL)
        P=[[c+V(r[0]*math.sin(b)*math.cos(a),r[1]*math.sin(b)*math.sin(a),-r[2]*math.cos(b)) for a in np.linspace(0,2*math.pi,n+1)] for b in np.linspace(.001,math.pi-.001,m+1)]
        s.grid(P,[[(j/n,i/m) for j in range(n+1)] for i in range(m+1)],mat)
    # ---- ornament
    def band(s,p0,p1,h,out,mat='carved',depth=.08,up=(0,0,1)):  # carved board, strip uv
        p0,p1,up,out=V(*p0),V(*p1),V(*up),unit(V(*out));L=np.linalg.norm(p1-p0);d=out*depth;u=up*h;k=L/(2*h)
        if np.dot(np.cross(p1-p0,up),out)<0: p0,p1=p1,p0
        s.face([p0+d,p1+d,p1+d+u,p0+d+u],mat,[(0,0),(k,0),(k,1),(0,1)])
        s.face([p1,p0,p0+u,p1+u],mat,[(0,0),(k,0),(k,1),(0,1)])
        e=[(0,0),(k,0),(k,.05),(0,.05)]
        s.face([p0+d+u,p1+d+u,p1+u,p0+u],'gold',e);s.face([p0,p1,p1+d,p0+d],'gold',e)
        s.face([p0,p0+d,p0+d+u,p0+u],'gold');s.face([p1+d,p1,p1+u,p1+d+u],'gold')
    def crest(s,p0,p1,h,out,up=(0,0,1),two=True,mat='fret'):
        p0,p1,up,out=V(*p0),V(*p1),V(*up),unit(V(*out))
        if np.dot(np.cross(p1-p0,up),out)<0: p0,p1=p1,p0
        L=np.linalg.norm(p1-p0);k=max(.5,round(L/(2*h)*2)/2);u=up*h*.74
        for o in((0,.07*h) if two else (0,)):
            d=out*o;s.face([p0+d,p1+d,p1+d+u,p0+d+u],mat,[(0,0),(k,0),(k,1),(0,1)])
        n=int(L/(h*4.6)) if h>.12 else 0
        if n:
            sd=unit(p1-p0);fw=np.cross(sd,up)*1.;O=[(-1.25,0),(-1.1,.42),(-.78,.50),(-.66,.92),(-.38,1.0),(-.26,1.42),(0,2.1),(.26,1.42),(.38,1.0),(.66,.92),(.78,.50),(1.1,.42),(1.25,0)]
            for i in range(n):
                c=p0+(p1-p0)*((i+.5)/n)+out*.10*h;F=[c+sd*x*h*.62+up*y*h*.80 for x,y in O];U=[(x*.32,y*.32) for x,y in O];s.face(F[::-1],'carved',U[::-1]);s.face([q-out*.02*h for q in F],'carved',U)
    def horn(s,p,out,h,mat='gold2',th=None,lean=.55):      # upturned flame finial
        p=V(*p);o=unit(V(out[0],out[1],0));n=np.cross(o,V(0,0,1));th=(th or h*.09)/2;L=[];R=[]
        for t in np.linspace(0,1,12 if DETAIL==1 else 20):
            c=p+o*(h*lean*(math.sin(t*2.7)*.62-t*.16))+V(0,0,h*t);w=h*(.15*(1-t)**.8*(1+.30*math.sin(t*11)**2)+.004)
            L.append(c-o*w);R.append(c+o*w)
        rings=[[a-n*th*(1-i/len(L)*.86),b-n*th*(1-i/len(L)*.86),b+n*th*(1-i/len(L)*.86),a+n*th*(1-i/len(L)*.86)] for i,(a,b) in enumerate(zip(L,R))];s.loft([q[::-1] for q in rings],mat)
    def petals(s,r,z,h,n,mat='gold',down=False,out=.35,phase=0):
        g=-1 if down else 1;w=math.pi*r/n*1.04
        for i in range(n):
            a=phase+i*2*math.pi/n;c,q=math.cos(a),math.sin(a);P=[]
            T=((0,0,.8),(.35,.75,1.),(.7,1.05,.72),(1,.75,.06))
            if DETAIL>1: u=np.linspace(0,1,7);T=list(zip(u,*(np.polyval(np.polyfit([q[0] for q in T],[q[j] for q in T],3),u) for j in(1,2))))
            for t,b,ww in T:
                rr=r+b*out*h;P.append([V(rr*c-k*w*ww*q,rr*q+k*w*ww*c,z+g*h*t)+V(c,q,0)*(.16*h*(1-abs(k)**(1 if DETAIL==1 else 2))) for k in((-1,0,1) if DETAIL==1 else (-1,-.5,0,.5,1))])
            s.grid(P,[[(k*.2,t*.2) for k in range(len(P[0]))] for t in range(len(P))],mat,down)
def ngon(n,r,z=0,phase=0): return [V(r*math.cos(phase+i*2*math.pi/n),r*math.sin(phase+i*2*math.pi/n),z) for i in range(n)]
def redent(h,k=3,st=.12):                                   # square with k stepped-back corners
    p=[];s=h*st
    c=[(h,h-k*s)]
    for i in range(k): x,y=c[-1];c+= [(x-s,y),(x-s,y+s)]
    for q in range(4):
        for x,y in c: a=q*math.pi/2;p.append((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)))
    return p
def at_z(poly,k,z): return [V(x*k,y*k,z) for x,y in poly]
