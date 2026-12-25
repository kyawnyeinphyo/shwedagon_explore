"""Human bodies from the MakeHuman base mesh (CC0, see mh/LICENSE.CC0.md): shape targets, fitted eyes/brows/lashes/hair, posing by the MakeHuman skeleton.
Metres, z up, facing -y, +x is the person's left."""
import numpy as np, os, json, functools
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh')
T=lambda v:np.stack([v[...,0],-v[...,2],v[...,1]],-1)*.1
@functools.lru_cache(None)
def obj(name):
    v=[];vt=[];F=[];g=None
    for l in open(os.path.join(D,name+'.obj')):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(a) for a in p[1:4]])
        elif p[0]=='vt': vt.append([float(a) for a in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': q=[a.split('/') for a in p[1:]];F.append((g,[int(a[0])-1 for a in q],[int(a[1])-1 for a in q]))
    return np.array(v),np.array(vt),F
def shape(mix):
    v=obj('base')[0].copy()
    for n,k in mix.items():
        for l in open(os.path.join(D,n+'.target')):
            if l[0]=='#': continue
            p=l.split()
            if len(p)==4: v[int(p[0])]+=k*np.array([float(a) for a in p[1:]])
    return v
def fit(name,V):
    """Place a MakeHuman garment/hair/eye mesh on body V (native units)."""
    S=np.ones(3);R=[];on=False
    for l in open(os.path.join(D,name+'.mhclo')):
        p=l.split()
        if not p or l[0]=='#': continue
        if p[0] in('x_scale','y_scale','z_scale'): a='xyz'.index(p[0][0]);S[a]=abs(V[int(p[1])][a]-V[int(p[2])][a])/float(p[3])
        elif p[0]=='verts': on=True
        elif on:
            if not p[0].lstrip('-').isdigit(): on=p[0]=='material';continue
            if len(p)==1: R.append(V[int(p[0])])
            else: i=[int(a) for a in p[:3]];w=[float(a) for a in p[3:6]];d=np.array([float(a) for a in p[6:9]]) if len(p)>8 else np.zeros(3);R.append(sum(V[a]*b for a,b in zip(i,w))+d*S)
    _,vt,F=obj(name);return np.array(R),vt,F
@functools.lru_cache(None)
def skel():
    K=json.load(open(os.path.join(D,'default.mhskel')));W=json.load(open(os.path.join(D,'default_weights.mhw')))['weights'];return K,W
def joints(V):
    K,_=skel();J={k:V[i].mean(0) for k,i in K['joints'].items()};return {b:(J[d['head']],J[d['tail']]) for b,d in K['bones'].items()}
def rot(a,b):                                                      # shortest rotation taking direction a to b
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)
def axis(u,t): u=u/np.linalg.norm(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def body(sex,mix={},H=1.668):
    """Shaped body. Returns native verts (for fitting) and the converter to metres: feet on z=0, shoulder joints on y=.012."""
    g={'m':'male','w':'female'}[sex];o=mix.get('old',0.);x={f'asian-{g}-young':1-o,f'asian-{g}-old':o,f'universal-{g}-young-averagemuscle-averageweight':1.,f'{g}-young-averagemuscle-averageweight-idealproportions':.55};x.update({k:v for k,v in mix.items() if k!='old'})
    V=shape({k:v for k,v in x.items() if abs(v)>1e-3});n=13380;lo=V[:n,1].min();k=H/((V[:n,1].max()-lo)*.1);c=lambda v:T(v-np.array((0,lo,0)))*k
    dy=.012-c(joints(V)['upperarm01.L'][0])[1];return V,(lambda v:c(v)+np.array((0,dy,0)))
@functools.lru_cache(None)
def weights(n=19158):
    K,W=skel();B=list(K['bones']);M=np.zeros((n,len(B)))
    for i,b in enumerate(B):
        for v,w in W.get(b,[]): M[v,i]=w
    s=M.sum(1,keepdims=True);M[s[:,0]==0,B.index('head')]=1;s[s==0]=1;return B,M/s
def frame(f,s): f=f/np.linalg.norm(f);s=s-f*(s@f);s/=np.linalg.norm(s);return np.stack([s,f,np.cross(s,f)],1)
def slerp(R,t):                                                   # fraction t of rotation R
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-5: return np.eye(3)
    u=np.array((R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]));return axis(u,a*t)
class Pose:
    """Global bone transforms: x' = R(x-h)+h'. t=0 is the modelling pose (arms out), t=1 the wanted one."""
    def __init__(s,J): s.J=J;s.K=skel()[0]['bones']
    def solve(s,kind,t=1.):
        J=s.J;O={};pray=kind in('pray','sit')
        for sd,u in(('L',1),('R',-1)):
            j=lambda b,e=0:J[f'{b}.{sd}'][e]
            sh,el,wr=j('upperarm01'),j('lowerarm01'),j('wrist');a,b=np.linalg.norm(el-sh),np.linalg.norm(wr-el)
            if pray:
                w=np.array((u*.015,-.215,1.185));d=w-sh;L=np.linalg.norm(d);d/=L;k=(a*a-b*b+L*L)/(2*L);h=np.sqrt(max(0,a*a-k*k));n=np.array((u*.75,.15,-1.));n-=d*(n@d);n/=np.linalg.norm(n);e=sh+d*k+n*h;fd=np.array((-u*.02,-.16,1.));th=np.array((0,1.,.1))
            else: e=sh+np.array((u*.045,.022,-.24))/.2452*a;w=np.array((u*.004,-.062,-.235));w=e+w/np.linalg.norm(w)*b;fd=np.array((-u*.02,-.13,-1.));th=np.array((u*.25,-1.,0))
            Ru=rot(el-sh,e-sh);Rl=rot(Ru@(wr-el),w-e)@Ru;Rh=frame(fd,th)@frame(j('finger3-1')-wr,j('finger2-1')-j('finger5-1')).T
            Ru=slerp(Ru,t);Rl=slerp(Rl,t);Rh=slerp(Rh,t);e=sh+Ru@(el-sh);m=j('lowerarm02');q=e+Rl@(m-el);w=e+Rl@(wr-el);Rm=slerp(Rh@Rl.T,.55)@Rl
            O[f'upperarm01.{sd}']=(Ru,sh,sh);O[f'lowerarm01.{sd}']=(Rl,el,e);O[f'lowerarm02.{sd}']=(Rm,m,q);O[f'wrist.{sd}']=(Rh,wr,w)
            f0=frame(fd,th);f0=slerp(f0@frame(j('finger3-1')-wr,j('finger2-1')-j('finger5-1')).T,t)@frame(j('finger3-1')-wr,j('finger2-1')-j('finger5-1'));side,fwd=f0[:,0],f0[:,1]
            for i in range(2,6):
                p=w+Rh@(j(f'finger{i}-1')-wr)
                for g in(1,2,3):
                    hd,tl=j(f'finger{i}-{g}'),j(f'finger{i}-{g}',1);cu=0. if pray else (.18,.50,.72)[g-1]+.07*(i-2);sg=1. if (np.cross(side,fwd)@np.array((-u*1.,0,0)))>0 else -1.
                    tg=axis(side,cu if (axis(side,.3)@fwd)@np.array((-u*1.,0,0))>0 else -cu)@fwd+side*(3.4-i)*(.0 if pray else .035);R=rot(Rh@(tl-hd),tg)@Rh;R=slerp(R@Rh.T,t)@Rh;O[f'finger{i}-{g}.{sd}']=(R,hd,p);p=p+R@(tl-hd)
            p=w+Rh@(j('finger1-1')-wr);h1=j('finger1-1');cu=.42 if pray else .30
            for g in(1,2,3):
                hd,tl=j(f'finger1-{g}'),j(f'finger1-{g}',1);dr=Rh@(tl-hd);dr/=np.linalg.norm(dr);R=slerp(rot(dr,dr*(1-cu)+fwd*cu),t)@Rh;O[f'finger1-{g}.{sd}']=(R,hd,p);p=p+R@(tl-hd)
            kn,an,hp=j('lowerleg01'),j('foot'),j('upperleg01');A=an+(np.array((u*.068,.032,an[2]))-an)*t;Rk=slerp(rot(kn-an,np.array((u*.012,-.012,1.))),t);kk=A+Rk@(kn-an);toe=j('foot',1)-an;ta=np.arctan2(toe[0],-toe[1]);Rf=axis(np.array((0,0,1.)),(u*.10-ta)*t)
            O[f'upperleg01.{sd}']=(slerp(rot(kn-hp,kk-hp),1),hp,hp);O[f'lowerleg01.{sd}']=(Rk,kn,kk);O[f'foot.{sd}']=(Rf,an,A)
            if pray: O[f'orbicularis03.{sd}']=('lid',.42*t)
        if pray:
            p=J['neck01'][0]
            for b,a in(('neck01',.06),('neck02',.12),('neck03',.17),('head',.24)): O[b]=(axis(np.array((1.,0,0)),a*t),J[b][0],None)
        G={}
        def get(b):
            if b in G: return G[b]
            par=s.K[b]['parent'];g=get(par) if par else (np.eye(3),np.zeros(3),np.zeros(3))
            if b in O:
                o=O[b]
                if isinstance(o[0],str): h0=J[b][0];g=(g[0]@axis(np.array((1.,0,0)),o[1]),h0,g[0]@(h0-g[1])+g[2])
                elif o[2] is None: g=(o[0],o[1],g[0]@(o[1]-g[1])+g[2])
                else: g=o
            G[b]=g;return g
        for b in s.K: get(b)
        s.G=G;return s
    def skin(s,P,W):
        B,_=weights();out=np.zeros_like(P)
        for i,b in enumerate(B):
            w=W[:,i];m=w>1e-5
            if m.any(): R,h,q=s.G[b];out[m]+=w[m,None]*((P[m]-h)@R.T+q)
        return out
    def rigid(s,P,b='head'): R,h,q=s.G[b];return (P-h)@R.T+q
