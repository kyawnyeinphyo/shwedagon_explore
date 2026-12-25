"""Pilgrims: bodies, skins and hair from MakeHuman (CC0), Burmese clothes simulated on them. Small extras are sculpted as signed distance fields (smooth unions), polygonised with surface nets.
uv  = (region/16, limb code/4)   uv2 = head-local x,z in metres (or eye-local) for painting the face in the shader."""
import numpy as np, math, bpy, os, pickle, tempfile
import human as hm
from geo import Mesh,V
RG=dict(skin=0,top=1,lon=2,hair=3,robe=4,shawl=5,face=6,eye=7,topw=8,lonw=9,bag=10,flower=11,tex=12,hair2=13,lash=14,eye2=15)
LIMB=dict(leg1=1,legm=2,arm1=3,armm=4)
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def cut(a,b,k): return -sm(-a,b,k)                             # a minus b
def el(p,c,r,rx=0.,ry=0.,rz=0.):
    q=p-np.array(c)
    for ang,i,j in((rz,0,1),(ry,0,2),(rx,1,2)):
        if ang: c_,s_=math.cos(ang),math.sin(ang);a,b=q[...,i]*c_+q[...,j]*s_,-q[...,i]*s_+q[...,j]*c_;q=q.copy();q[...,i]=a;q[...,j]=b
    r=np.array(r,float);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-9)
def cap(p,a,b,r0,r1=None):
    r1=r0 if r1 is None else r1;a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
def nets(f,lo,hi,h):
    """Naive surface nets on a regular grid."""
    lo=np.array(lo,float);n=np.ceil((np.array(hi)-lo)/h).astype(int)+1
    P=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1);D=f(P);S=D<0
    c=n-1;acc=np.zeros((*c,3));cnt=np.zeros(tuple(c));off=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]
    g=lambda A,o:A[o[0]:o[0]+c[0],o[1]:o[1]+c[1],o[2]:o[2]+c[2]]
    for a in off:
        for ax in range(3):
            if a[ax]: continue
            b=list(a);b[ax]=1;da,db=g(D,a),g(D,b);x=(da<0)!=(db<0);t=np.where(x,da/np.where(x,da-db,1),0)
            for i in range(3): acc[...,i]+=np.where(x,a[i]+(t if i==ax else 0),0)
            cnt+=x
    act=cnt>0;ix=np.full(tuple(c),-1);ix[act]=np.arange(act.sum());v=(acc[act]/cnt[act][:,None]+np.argwhere(act))*h+lo;F=[]
    for ax in range(3):
        u,w=(ax+1)%3,(ax+2)%3;s0=[slice(1,-1)]*3;s1=[slice(1,-1)]*3;s0[ax]=slice(0,-1);s1[ax]=slice(1,None);A,B=S[tuple(s0)],S[tuple(s1)]
        for flip,m in((0,A&~B),(1,~A&B)):
            e=np.argwhere(m);
            if not len(e): continue
            for i in range(3):
                if i!=ax: e[:,i]+=1
            q=[]
            for du,dw in((1,1),(0,1),(0,0),(1,0)): z=e.copy();z[:,u]-=du;z[:,w]-=dw;q.append(ix[z[:,0],z[:,1],z[:,2]])
            F.append(np.stack(q[::-1] if flip else q,1))
    return v,np.concatenate(F)
ATL=dict(short04=(0,0),short02=(1,0),ponytail01=(0,1),eyelashes02=(1,1),eye=(1,1))          # where each picture sits in tex/hair_c
def atlas(n,uv):
    c,r=ATL[n];u=np.array(uv,float)
    if n=='eyelashes02': u=u*.5
    if n=='eye': u=u*.5+(.5,.5)
    return np.stack([(c+u[:,0])/2,1-(r+1-u[:,1])/2],1)
def sub4(A,F):                                                    # split quads in four, averaging every attribute column
    F=np.array(F);E=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);u,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();n=len(A);m=len(F);k=len(u)
    e=[n+inv[i*m:(i+1)*m] for i in range(4)];c=n+k+np.arange(m);A=np.concatenate([A,A[u].mean(1),A[F].mean(1)]);return A,np.concatenate([np.stack([F[:,i],e[i],c,e[i-1]],1) for i in range(4)])
def rims(F):
    E=np.concatenate([np.array(F)[:,[i,(i+1)%4]] for i in range(4)]);u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);return u[c==1]
def smooth(P,F,n,keep,k=.5):
    E=np.unique(np.sort(np.concatenate([np.array(F)[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);P=P.copy()
    for _ in range(n):
        s=np.zeros_like(P);c=np.zeros(len(P));np.add.at(s,E[:,0],P[E[:,1]]);np.add.at(s,E[:,1],P[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1);q=P+(s/np.maximum(c,1)[:,None]-P)*k;P=np.where(keep[:,None],P,q)
    return P
def normals(P,F):
    F=np.array(F);n=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]);N=np.zeros_like(P)
    for i in range(4): np.add.at(N,F[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def cloth(P,F,cols,pin,frames,keys=None,thick=.004,bend=.25,shrink=0.,mass=.18):
    """Hang cloth P,F on moving bodies. cols=[(list of positions per key, faces)], keys: own positions per key for the pinned part."""
    sc=bpy.context.scene;N=max(len(c[0]) for c in cols);mv=int(frames*.6) if N>1 else 1;tmp=[]
    def ob(ps,F):
        me=bpy.data.meshes.new('c');me.from_pydata(ps[0].tolist(),[],[list(map(int,f)) for f in F]);o=bpy.data.objects.new('c',me);sc.collection.objects.link(o);tmp.append(o)
        if len(ps)>1:
            o.shape_key_add(name='b')
            for i,p in enumerate(ps[1:],1):
                k=o.shape_key_add(name=f'k{i}');k.data.foreach_set('co',p.astype(np.float32).ravel());g=mv/(len(ps)-1)
                for f,v in((1+(i-1)*g,0.),(1+i*g,1.),(1+(i+1)*g,0. if i<len(ps)-1 else 1.)): k.value=v;k.keyframe_insert('value',frame=f)
            try:
                for fc in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
            except Exception as e: print('fc',e)
        return o
    for ps,f in cols: o=ob(ps,f);o.modifiers.new('c','COLLISION');o.collision.thickness_outer=thick;o.collision.cloth_friction=1.5
    o=ob(keys or [P],F);g=o.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0: g.add([i],float(w),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');s=m.settings;s.quality=4;s.mass=mass;s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=bend;s.tension_damping=s.compression_damping=8;s.air_damping=2.5;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=shrink
    m.collision_settings.distance_min=thick;m.collision_settings.collision_quality=2;m.point_cache.frame_start=1;m.point_cache.frame_end=frames;sc.frame_start=1;sc.frame_end=frames
    import time;t0=time.time()
    for f in range(1,frames+1):
        sc.frame_set(f)
        if f in(3,10,30): print('  frame',f,round(time.time()-t0,1),flush=True)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();Q=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',Q);e.to_mesh_clear();Q=Q.reshape(-1,3).astype(float);print('cloth',len(P),'moved',np.abs(Q-P).max().round(3),'z',Q[:,2].min().round(3),Q[:,2].max().round(3))
    for o in tmp: bpy.data.objects.remove(o)
    sc.frame_set(1);return Q
LOOK=dict(mwalk=dict(hair='short04',sl=1.86),mwalk2=dict(hair='short02',sl=.80,old=.45),mpray=dict(hair='short04',sl=1.80,old=.2),msit=dict(hair='short02',sl=1.80,old=.3),monk=dict(sl=1.25,old=.1),
 wwalk=dict(hair='ponytail01',tail=1,sl=1.12),wwalk2=dict(hair='ponytail01',sl=1.80,old=.6),wpray=dict(hair='ponytail01',sl=1.12),wsit=dict(hair='ponytail01',sl=1.12,old=.3))
def parts(kind):
    """Everything at full detail: list of (verts, faces, region, limb-weight per vertex, uv per corner or None, options)."""
    w=kind[0]=='w';sit=kind.endswith('sit');pray=sit or kind.endswith('pray');monk=kind=='monk';C=LOOK[kind];tp='robe' if monk else 'topw' if w else 'top';lo='robe' if monk else 'lonw' if w else 'lon';out=[];mode='pray' if pray else 'stand'
    mix=dict(old=C.get('old',0.))
    if kind in('wwalk2','wsit'): mix['universal-female-young-averagemuscle-maxweight']=.45
    mix['universal-male-young-averagemuscle-minweight' if not w else 'universal-female-young-minmuscle-averageweight']=.35;mix['universal-male-young-minmuscle-averageweight']=0 if w else .75 if not kind.endswith('2') else .4
    V,c=hm.body(kind[0] if not monk else 'm',mix);P=c(V);J={k:(c(np.array(a)),c(np.array(b))) for k,(a,b) in hm.joints(V).items()};B,W=hm.weights();ps=hm.Pose(J);_,vt,F=hm.obj('base');F=[f for f in F if f[0]=='body'];Fq=np.array([f[1] for f in F])
    arm=[i for i,b in enumerate(B) if b.split('0')[0].split('-')[0].split('.')[0].rstrip('12345') in('upperarm','lowerarm','wrist','metacarpal','finger')];aw=W[:,arm].sum(1)
    def along(P):                                                  # 0 shoulder, 1 elbow, 2 wrist
        s=np.zeros(len(P))
        for sd,u in(('L',1),('R',-1)):
            a,b,d=J['upperarm01.'+sd][0],J['lowerarm01.'+sd][0],J['wrist.'+sd][0];l=(P-b)@(d-b)/((d-b)@(d-b));k=(P-a)@(b-a)/((b-a)@(b-a));s=np.where(P[:,0]*u>0,np.where(l>0,1+l,np.minimum(k,1)),s)
        return s
    S=along(P);isarm=(aw>.5)&(np.abs(P[:,0])>.15)
    # ---- garment cut from the body surface
    hem=.955 if w else .87 if monk else .875 if not sit else .90;ny=lambda y:(1.408 if w else 1.425)+.42*(y+.0);sl=C['sl']
    inn=(P[:,2]>hem-.012)&(P[:,2]<ny(P[:,1])+.006)&(~isarm|(S<sl+.02));strap=lambda p:p[:,0]-(-.075+(1.36-p[:,2])*.42)
    if monk: inn&=~((strap(P)<0)&(P[:,2]>1.0))
    sel=inn[Fq].all(1);A=np.hstack([P,W]);used=np.unique(Fq[sel]);mp=np.full(len(P),-1);mp[used]=np.arange(len(used));A=A[used];f=mp[Fq[sel]]
    A,f=sub4(A,f)
    r=np.unique(rims(f));keep=np.zeros(len(A),bool);keep[r]=True;p=A[:,:3];a_=A[:,3:][:,arm].sum(1);sa=along(p);ia=(a_>.5)&(np.abs(p[:,0])>.15)
    for i in r:                                                    # straighten the cut edges
        if ia[i] and sa[i]>sl-.25:
            sd='L' if p[i,0]>0 else 'R';b,d=J['lowerarm01.'+sd][0],J['wrist.'+sd][0];a0=J['upperarm01.'+sd][0];d1=(d-b) if sl>1 else (b-a0);p[i]+=d1*(sl-sa[i])
        elif p[i,2]<hem+.05: p[i,2]=hem
        elif not monk or p[i,0]>.0 and p[i,2]>1.36: p[i,2]=ny(p[i,1])
    p=smooth(p,f,3,keep,.4);nm=smooth(p,f,30 if not w else 26,keep);torso=1-np.clip(a_*1.3,0,1);dn=np.clip((1.36-p[:,2])/.45,0,1)*torso;ax=np.clip(sa,0,2)*np.clip(a_*1.5,0,1)
    of=(.0075 if w else .010)+dn*(.006 if w else .020)+ax*(.006 if w else .009)+(.015 if monk else 0);nk=np.clip((p[:,2]-1.36)/.05,0,1)*torso;of=of*(1-nk)+.0065*nk;q=p*(1-torso[:,None])+nm*torso[:,None];q=q*(1-nk[:,None])+p*nk[:,None]
    nw=q[:,:2].copy()
    lw_=np.clip((1.22-p[:,2])/.14,0,1)*torso*(.55 if w else .95)          # below the chest cloth spans hollows instead of following them
    for i in np.nonzero(lw_>0)[0]:
        b=q[(np.abs(q[:,2]-q[i,2])<.02)&(torso>.6)];a0=np.abs(b[:,0]).max();y0,y1=b[:,1].min(),b[:,1].max();cy=(y0+y1)/2;b0=(y1-y0)/2;x,y=q[i,0]/a0,(q[i,1]-cy)/b0;k=(abs(x)**2.4+abs(y)**2.4)**(1/2.4);h=lw_[i];hq=(x/k*a0,cy+y/k*b0);G=(1-h)*q[i,:2]+h*np.array(hq);nw[i]=G
    q=np.concatenate([nw,q[:,2:]],1);G0=q+normals(q,f)*of[:,None];Wg=A[:,3:];keys=8;tt=[i/keys for i in range(keys+1)]
    Pc=smooth(P[:13380],Fq,26,(aw[:13380]>.3)|(P[:13380,2]<.5)|(P[:13380,2]>1.36)|(np.arange(13380)>=13380))
    gk=[];bk=[]
    for t in tt: ps.solve(mode,t);gk.append(ps.skin(G0,Wg));bk.append(ps.skin(Pc,W[:13380]))
    ps.solve(mode,1.);body=ps.skin(P[:13380],W[:13380])
    # ---- longyi: a wrapped tube with a gathered fold, hung from the waist
    def tube(z0,z1,N,M,reg):
        zs=np.linspace(z0,z1,M);an=np.linspace(0,2*math.pi,N,endpoint=False);fr=-math.pi/2;R=[]
        leg=body[(np.abs(body[:,0])<.23)&(body[:,2]<1.05)&~isarm[:13380]]
        prof=[]
        for z in zs:
            q=leg[np.abs(leg[:,2]-max(z,.12))<.02];bx=np.abs(q[:,0]).max() if len(q) else .1;y0,y1=(q[:,1].min(),q[:,1].max()) if len(q) else(-.1,.1);cy=(y0+y1)/2*np.interp(z,[.3,.8],[.3,1.]);ry=(y1-y0)/2
            prof.append((max(bx+.013,np.interp(z,[.09,.35,.60,.80,.90],[.158,.150,.150,.150,.10])),max(ry+.013,np.interp(z,[.09,.35,.60,.80,.90],[.140,.130,.126,.118,.08])),cy))
        prof=np.array(prof)
        for _ in range(12): prof[1:-1]=np.maximum(prof[1:-1]*.5+(prof[:-2]+prof[2:])*.25,0) if True else 0
        for z,(rx,ry,cy) in zip(zs,prof):
            k=(z0-z)/.92;da=np.arctan2(np.sin(an-fr),np.cos(an-fr))
            fo=k**.7*(.0075*np.sin(an*7+1.3+k*.6)+.0052*np.sin(an*12+.4-k*.8)+.0030*np.sin(an*19+k*2.));fo=fo+(.020*np.exp(-(da/.13)**2)*(1-k*.45)-.007*np.exp(-((np.abs(da)-.27)/.10)**2) if not w and not monk else .012*np.clip((da-.35)/.05,0,1)*np.exp(-np.clip(da-.35,0,3)*2.5)*(.5+k))
            R.append(np.stack([(rx+fo)*np.cos(an),cy+(ry+fo)*np.sin(an),np.full(N,z)],1))
        Pt=np.concatenate(R);i=np.arange(M-1)[:,None]*N+np.arange(N);j=np.arange(M-1)[:,None]*N+(np.arange(N)+1)%N;Ft=np.stack([i+N,j+N,j,i],-1).reshape(-1,4);return Pt,Ft
    lonP=None
    if not sit:
        z1=.20 if monk else .085;lonP,lonF=tube(1.0,z1,132,56,lo);pin=np.clip((lonP[:,2]-.93)/.03,0,1);lonP=cloth(lonP,lonF,[([bk[-1]],Fq[P[Fq][:,:,2].mean(1)<1.04])],pin,20,bend=.6);lonP[:,2]=np.maximum(lonP[:,2],.012);out.append((lonP,lonF,lo,None,None,{}))
    pin=np.clip((G0[:,2]-(1.385 if w else 1.395)-.42*G0[:,1])/.012,0,1)*(np.abs(G0[:,0])<.12)
    if monk: pin=np.maximum(pin,.9*np.clip(1-np.abs(strap(G0))/.03,0,1)*(G0[:,2]>1.0)*0+(np.abs(G0[:,0]-.09)<.06)*(G0[:,2]>1.36)*1.)
    soft=np.clip((G0[:,2]-1.20)/.15,0,1)*.10+.06;soft=np.maximum(soft,np.clip(Wg[:,arm].sum(1),0,1)*.42);pin=np.maximum(pin,soft)
    cz=P[Fq][:,:,2].mean(1);cp=Fq[(cz>.74)&(cz<1.46)&((S[Fq].max(1)<min(sl+.3,2.05))|~isarm[Fq].any(1))]
    cols=[(bk,cp)]+([([lonP],lonF)] if lonP is not None else [])
    g1=cloth(gk[0],f,cols,pin,36,gk,bend=4. if w else 6.);Er=rims(f);bn=[[] for _ in range(len(g1))]
    for a_,b_ in Er: bn[a_].append(b_);bn[b_].append(a_)
    for _ in range(14):
        h=g1.copy()
        for i,n in enumerate(bn):
            if len(n)==2: h[i]=g1[i]*.5+(g1[n[0]]+g1[n[1]])*.25
        g1=h
    g1=smooth(g1,f,2,np.isin(np.arange(len(g1)),Er),.35);la=np.clip(Wg[:,arm].sum(1),0,1)
    if lonP is not None:                                           # keep the shirt outside the longyi: tuck the hidden waist in, lift the hem clear
        L=lonP.copy();u=np.clip((L[:,2]-hem-.012)/.03,0,1);cy=np.interp(L[:,2],np.linspace(.8,1.,9),[L[np.abs(L[:,2]-z)<.02][:,1].mean() for z in np.linspace(.8,1.,9)]);k=1-(.22 if not monk else .05)*u;L[:,0]*=k;L[:,1]=cy+(L[:,1]-cy)*k;lonP[:]=L
        t=np.nonzero((g1[:,2]<hem+.14)&(la<.3))[0];q=L[(L[:,2]>hem-.05)&(L[:,2]<hem+.16)];c0=q[:,1].mean();aq=np.arctan2(q[:,1]-c0,q[:,0]);rq=np.hypot(q[:,0],q[:,1]-c0);ad=np.zeros(len(g1))
        for i in t:
            a=math.atan2(g1[i,1]-c0,g1[i,0]);m=(np.abs(np.angle(np.exp(1j*(aq-a))))<.09)&(np.abs(q[:,2]-g1[i,2])<.022)
            if m.any(): ad[i]=max(0,rq[m].max()+.013-math.hypot(g1[i,0],g1[i,1]-c0))
        d=np.stack([g1[:,0],g1[:,1]-c0,0*la],1);d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6);a1=smooth(np.repeat(ad[:,None],3,1),f,3,np.zeros(len(g1),bool))[:,0];g1=g1+d*np.maximum(ad,a1)[:,None]
    out.append((g1,f,tp,la,None,dict(rim=1)))
    # ---- skin that shows
    cov=(P[:,2]>hem+.03)&(P[:,2]<ny(P[:,1])-.03)&(~isarm|(S<sl-.13))
    if monk: cov&=strap(P)>.075
    hid=cov|((P[:,2]>(.36 if not monk else .48))&(P[:,2]<=hem+.03)&~isarm);keepf=~hid[Fq].any(1)
    if sit: keepf&=(P[Fq].min(1)[:,2]>.36)
    Fk=[F[i] for i in np.nonzero(keepf)[0]];us=np.unique([i for q in Fk for i in q[1]]);mp=np.full(len(P),-1);mp[us]=np.arange(len(us));cen=P[us];leg=cen[:,2]<.5
    bs=body.copy()
    if monk: bs=bs-normals(body,Fq)*(.011*np.clip(strap(P[:13380])/.035+.4,0,1)*np.clip((1.385-P[:13380,2])/.03,0,1)*(P[:13380,2]>.9)*np.where(aw[:13380]>.3,(P[:13380,0]>0)*np.clip((1.15-S[:13380])/.1,0,1),1))[:,None]
    out.append((bs[us],[[int(mp[i]) for i in q[1]] for q in Fk],'tex',np.where(leg&~isarm[us],-1,np.clip(aw[us],0,1)),[vt[i] for q in Fk for i in q[2]],dict(head=1)))
    if sit:
        fk=[q for q in F if P[q[1]][:,2].max()<.13 and P[q[1]][:,0].min()>0];uu=np.unique([i for q in fk for i in q[1]]);mm={int(a):i for i,a in enumerate(uu)};feet=(body[uu],[[mm[i] for i in q[1]] for q in fk],[vt[i] for q in fk for i in q[2]])
    # ---- eyes, lashes, hair follow the head
    Q,v2,F2=hm.fit('high-poly',V);Q=ps.rigid(c(Q));al=None
    par=list(range(len(Q)))
    def root(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    for q in F2:
        for a in q[1][1:]: par[root(a)]=root(q[1][0])
    R=np.array([root(i) for i in range(len(Q))]);sz={r:(R==r).sum() for r in np.unique(R)};F2=[q for q in F2 if sz[R[q[1][0]]]==EYE]
    out.append((Q,[q[1] for q in F2],'eye2',None,atlas('eye',[v2[i] for q in F2 for i in q[2]]),{}))
    Q,v2,F2=hm.fit('eyelashes02',V);Q=c(Q);hi=Q[:,2]>J['eye.L'][0][2]+.001
    if pray: L=[];[L.append(ps.rigid(q[None],'orbicularis03.L' if q[0]>0 else 'orbicularis03.R')[0] if h else ps.rigid(q[None])[0]) for q,h in zip(Q,hi)];Q=np.array(L)
    else: Q=ps.rigid(Q)
    out.append((Q,[q[1] for q in F2],'lash',None,atlas('eyelashes02',[v2[i] for q in F2 for i in q[2]]),dict(hi=1)))
    if not monk:
        hn=C['hair'];Q,v2,F2=hm.fit(hn,V);Q=c(Q)
        if w and not C.get('tail'):                                # keep the combed cap, drop the tail
            bb=np.array([Q[q[1]].mean(0) for q in F2]);par=list(range(len(Q)))
            for q in F2:
                for a in q[1][1:]: par[root(a)]=root(q[1][0])
            R=np.array([root(i) for i in range(len(Q))]);drop={r for r in np.unique(R) if Q[R==r][:,1].min()>.05};F2=[q for q in F2 if R[q[1][0]] not in drop]
        out.append((ps.rigid(Q),[q[1] for q in F2],'hair2',None,atlas(hn,[v2[i] for q in F2 for i in q[2]]),dict(hair=1)))
        if w:
            hz=J['eye.L'][0][2];bc=np.array((0,.105,hz+.030))
            if not C.get('tail'):                                  # coiled bun
                def fb(p):
                    q=p-bc;a=np.arctan2(q[...,2],q[...,0]);r=np.hypot(q[...,0],q[...,2]);d=el(p,bc,(.036,.026,.035));return sm(d,np.hypot(r-.023,q[...,1]-.008)-.0145+.0022*np.sin(a*5+r*300),.006)
                v,Fb=nets(fb,bc-.065,bc+.065,.0040);out.append((ps.rigid(v),Fb,'hair',None,None,dict(dec=.5)))
            fc=np.array((-.047,.088,hz+.045));fn=lambda p:np.minimum.reduce([el(p,fc+np.array((.008*math.cos(a)*(1+j%2),.004*j-.004,.016*math.sin(a)+.004*j)),(.0085,.0060,.0085)) for j,a in enumerate(np.arange(7)*.9)]);v,Fb=nets(fn,fc-.045,fc+.045,.004);out.append((ps.rigid(v),Fb,'flower',None,None,dict(dec=.6)))
    if sit: out.append(feet)
    print(kind,'eye z',J['eye.L'][0].round(3),'shoulder',J['upperarm01.L'][0].round(3),'elbow',ps.G['lowerarm01.L'][2].round(3),'wrist',ps.G['wrist.L'][2].round(3));return out,g1
EYE=276
def cached(kind):
    d=os.path.join(os.environ.get('LOG') or tempfile.gettempdir(),'people');os.makedirs(d,exist_ok=True);here=os.path.dirname(os.path.abspath(__file__));k=int(max(os.path.getmtime(os.path.join(here,f)) for f in('people.py','human.py')));p=os.path.join(d,f'{kind}_{k}.pkl')
    if not os.path.exists(p): r=parts(kind);pickle.dump(r,open(p+str(os.getpid()),'wb'));os.replace(p+str(os.getpid()),p)
    return pickle.load(open(p,'rb'))                              # our own file, written by the line above
def person(kind,ratio=1.):
    w=kind[0]=='w';sit=kind.endswith('sit');pray=sit or kind.endswith('pray');monk=kind=='monk';D=-.70 if sit else 0;H=.945 if w else 1.;low=ratio<.3
    lo='robe' if monk else 'lonw' if w else 'lon';G=Mesh();G.uv2=[];Z=np.array((0,0,D))
    def put(v,F,reg,la=None,uv=None,dec=1.,rim=0,smooth=0):
        me=bpy.data.meshes.new('t');me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,f)) for f in F]);o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
        if uv is not None: l=me.uv_layers.new(name='t');l.data.foreach_set('uv',np.array(uv,np.float32).ravel())
        if la is not None:
            a=o.vertex_groups.new(name='a');b=o.vertex_groups.new(name='l')
            for i,x in enumerate(la): (b if x<0 else a).add([i],1. if x<0 else float(x),'REPLACE')
        if rim: md=o.modifiers.new('r','SOLIDIFY');md.thickness=.012;md.offset=-1;md.use_rim_only=True
        if smooth: md=o.modifiers.new('s','SMOOTH');md.iterations=smooth;md.factor=.5
        if dec<.99: md=o.modifiers.new('d','DECIMATE');md.ratio=dec
        m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));X=np.array([x.co for x in m2.vertices]);i0=len(G.v);G.v+=list((X+Z)*H);gi={g.name:g.index for g in o.vertex_groups};ul=m2.uv_layers[0].data if uv is not None else None
        def vw(i,n):
            for g in m2.vertices[i].groups:
                if g.group==gi.get(n): return g.weight
            return 0.
        aw=[vw(i,'a') for i in range(len(X))] if la is not None else [0.]*len(X);lw=[vw(i,'l') for i in range(len(X))] if la is not None else [0.]*len(X)
        for p in m2.polygons:
            ids=list(p.vertices);mx=X[ids].mean(0);lb=0
            if la is not None and sit and max(aw[i] for i in ids)>.02: lb=3 if mx[0]>0 else 4      # arms leave the chest when the figure bows
            if la is not None and not pray: lb=(1 if mx[0]>0 else 2) if max(lw[i] for i in ids)>.5 else (3 if mx[0]>0 else 4) if reg!='tex' or mx[2]<1.40 else 0
            G.f.append([i+i0 for i in ids]);G.m.append('person');G.uv+=[((RG[reg]+(.45*aw[i] if lb>2 else 0))/16,lb/4) for i in ids];G.uv2+=[tuple(ul[k].uv) for k in p.loop_indices] if ul else [(0.,0.)]*len(ids)
        bpy.data.objects.remove(o)
    P,g1=cached(kind)
    for v,F,reg,la,uv,o in (P[:-1] if sit else P):
        if low and o.get('hi'): continue
        n=len(F);tg=dict(tex=1100 if not monk else 1500,eye2=48,hair2=420,hair=120,flower=60).get(reg,1050 if reg in('lon','lonw') or n>7000 else 900) if low else dict(tex=14000,lon=11000,lonw=11000,robe=13000).get(reg,13000);put(v,F,reg,la,uv,min(1,o.get('dec',1)*(1 if not low else .5) if 'dec' in o and not low else tg/(2*n)),o.get('rim',0))
    k=.08 if low else .6
    if sit:                                                       # kneeling back on the heels: thighs forward, shins under them, soles up behind
        def fl(p):
            x,y,g=p[...,0],p[...,1],p[...,2];d=el(p,(0,.085,.185),(.165 if w else .160,.112,.120))
            for q in(-1,1):
                t=cap(p,(q*.082,.04,.150),(q*.100,-.375,.082),.100 if w else .096,.066);t=sm(t,cap(p,(q*.100,-.375,.060),(q*.075,.07,.052),.057,.048),.03);d=sm(d,t,.045)
            d=sm(d,el(p,(0,-.15,.095),(.105,.255,.062)),.045);d=sm(d,el(p,(0,.012,.265),(.135 if w else .145,.105 if w else .112,.085)),.03);d=sm(d,el(p,(0,.07,.045),(.150,.125,.050)),.04);d=sm(d,el(p,(0,-.15,.010),(.195,.285,.026)),.04)
            d=d+.034*np.clip((g-.185)/.05,0,1)*np.clip((y+.15)/.08,0,1);lo_=np.clip((.20-g)/.10,0,1);k=np.clip((y+.42)/.25,0,1)
            d=d+.0038*np.sin(x*62+y*16+1.5*np.sin(y*9))*lo_*k+.0030*np.sin(y*70-np.abs(x)*45+2*np.sin(x*14))*np.clip((.10-g)/.06,0,1)+.0022*np.sin(y*48+x*22)*np.clip((y+.10)/.12,0,1)*lo_;return np.maximum(d,.004-g)
        v,F=nets(fl,(-.30,-.50,-.012),(.30,.30,.36),.0125 if low else .0095);put(v-Z,F,lo,None,[(.5,.5)]*sum(map(len,F)),k)
        vf,Ff,uf=P[-1];c0,s0=math.cos(.27),math.sin(.27)          # real feet turned over, toes together on the floor behind
        for q in(1,-1):
            f=vf.copy();y=-f[:,1]-.156;z=-f[:,2];f=np.stack([(f[:,0]-.014)*q,y*c0+z*s0*-1+.315,z*c0-y*s0+.026],1);f[:,2]=np.maximum(f[:,2],.004);FF=Ff if q>0 else [t[::-1] for t in Ff];uu=uf
            if q<0:
                uu=[];n0=0
                for t in Ff: uu+=list(uf[n0:n0+len(t)])[::-1];n0+=len(t)
            put(f-Z,FF,'tex',None,uu,.10 if low else .6)
    elif not w and not monk:                                       # the tied front knot
        L=P[0][0];y0=L[(np.abs(L[:,0])<.03)&(np.abs(L[:,2]-.84)<.03)][:,1].min()+.006
        def kn(p): d=el(p,(0,y0,.838),(.034,.020,.024));d=sm(d,el(p,(.020,y0-.006,.815),(.017,.014,.034),0,.35),.012);d=sm(d,el(p,(-.018,y0-.004,.821),(.015,.013,.026),0,-.4),.012);return d+.0016*np.sin(p[...,0]*330)
        v,F=nets(kn,(-.06,y0-.05,.75),(.06,y0+.04,.88),.0058);put(v,F,lo,None,None,k)
    if w and pray:                                                # prayer shawl over the shoulder, laid on the blouse
        path=[];xs=-.100
        for a in np.linspace(-1.25,1.25,46):
            z=1.0+(1.45-1.0)*math.cos(a/1.25*math.pi/2)**.55;path.append((a,z))
        from mathutils.bvhtree import BVHTree;from mathutils import Vector
        T=BVHTree.FromPolygons(g1.tolist(),[list(map(int,q)) for q in P[0 if sit else 1][1]]);rows=[]
        for a in np.linspace(-math.pi*.98,math.pi*.0+.98*0,60):
            row=[]
            for j in range(9):
                x=xs-.045+j*.09/8;d=np.array((0,math.cos(a),-math.sin(a)));o=np.array((x,.01,1.20))+d*.6;h=T.ray_cast(Vector(o),Vector(-d));q=np.array(h[0]) if h[0] else np.array((x,.01,1.20))+d*.15;row.append(q+d*(.006+.0022*math.sin(j*1.9)))
            rows.append(row)
        Q=np.array(rows)
        for _ in range(4): Q[1:-1]=Q[1:-1]*.5+(Q[:-2]+Q[2:])*.25
        m,n=Q.shape[:2];put(Q.reshape(-1,3),[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(m-1) for j in range(n-1)],'shawl',None,None,.25 if low else 1,1)
    if kind in('mwalk','wwalk','wwalk2'):                          # woven Shan shoulder bag (hidden on some by the shader)
        sx=.02 if not w else -.012
        def fb(p):
            d=np.maximum(el(p,(-.235-sx,.085,.86),(.040,.115,.150)),np.abs(p[...,2]-.86)-.125);T=np.array((-.150,.012,1.392))
            for y in(-.01,.175): d=sm(d,cap(p,T,(-.235-sx,y,.96),.0085),.01)
            return d
        v,F=nets(fb,(-.32,-.06,.70),(-.11,.23,1.43),.0085);put(v,F,'bag',None,None,k)
    print('person',kind,sum(len(f)-2 for f in G.f));return G
