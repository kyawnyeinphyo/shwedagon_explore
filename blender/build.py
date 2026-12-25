import bpy, sys, os, math, random, time, numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from geo import *; import parts as K, layout as Y, flora as F
CARDS={'fret','fretr','fretw','lattice','leaf','palmleaf','palmdry','palmcard'}
def twosided(m):
    """A sheet given with both its sides would lose one of them when corners are welded: set the second side back by 3 mm."""
    seen=set()
    for f,mt in zip(m.f,m.m):
        if mt in CARDS: continue
        k=tuple(sorted(tuple(np.round(m.v[i],4)) for i in f))
        if k not in seen: seen.add(k);continue
        P=[np.asarray(m.v[i],float) for i in f];n=sum(np.cross(P[i]-P[0],P[(i+1)%len(P)]-P[0]) for i in range(1,len(P)-1));n=n/(np.linalg.norm(n) or 1)
        for i,p in zip(f,P): m.v[i]=p+n*.003
def heal(bm,names,cards):
    """Closes hairline cracks (a corner of one face lying on the edge of its neighbour) and turns inside-out solids the right way round."""
    import bmesh;from mathutils.kdtree import KDTree
    skip={i for i,k in enumerate(names) if k in cards or k in('person','cW','cO','cY','cG','greenleaf')}
    flat={i for i,k in enumerate(names) if k in('asphalt','water','grass','pave','roof','wood','tin')}      # already the right way up where they are made
    for _ in range(2):
        E=[e for e in bm.edges if len(e.link_faces)==1 and e.link_faces[0].material_index not in skip and e.calc_length()>.004];B=list({v for e in bm.edges if len(e.link_faces)==1 and e.link_faces[0].material_index not in skip for v in e.verts})
        if not B: break
        T=KDTree(len(B));[T.insert(v.co,i) for i,v in enumerate(B)];T.balance();P=[v.co.copy() for v in B];jobs=[]
        for e in E:
            a,b=e.verts;p=a.co.copy();d=b.co-p;L=d.length;C=[]
            for c,i,_r in T.find_range(p+d*.5,L/2+.001):
                t=(c-p).dot(d)/(L*L)
                if .002<t*L<L-.002 and (c-p-d*t).length<.0008: C.append(t)
            if C: jobs.append((e,a,sorted(set(round(t,6) for t in C))))
        new=[]
        for e,a,C in jobs:
            t0=0.
            for t in C:
                if (t-t0)*1.<1e-5: continue
                e2,v=bmesh.utils.edge_split(e,a,(t-t0)/(1-t0));new.append(v);t0=t
                e=next(x for x in v.link_edges if a not in x.verts);a=v
        if not jobs: break
        bmesh.ops.remove_doubles(bm,verts=list(set(new)|{v for v in B if v.is_valid}),dist=.0009)
    bm.normal_update();bm.faces.ensure_lookup_table();seen=set();flip=[]
    for f0 in bm.faces:                                          # solid by solid
        if f0.index in seen: continue
        st=[f0];seen.add(f0.index);S=[]
        while st:
            f=st.pop();S.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index);st.append(g)
        if S[0].material_index in skip: continue
        es={e for f in S for e in f.edges};op=sum(len(e.link_faces)==1 for e in es);bad=[e for e in es if len(e.link_faces)==2 and not e.is_contiguous]
        if bad and not flat&{f.material_index for f in S} and all(len(e.link_faces)<3 for e in es):
            N=[f.normal.copy()*f.calc_area() for f in S];bmesh.ops.recalc_face_normals(bm,faces=S)
            if sum(n.dot(f.normal) for n,f in zip(N,S))<0: bmesh.ops.reverse_faces(bm,faces=S)      # keep the side most of it had
        if op: continue                                          # a pond, a bowl or a floor may well look inwards
        c=sum((f.calc_center_median()*f.calc_area() for f in S),S[0].normal*0)/(sum(f.calc_area() for f in S) or 1);v=sum((f.calc_center_median()-c).dot(f.normal)*f.calc_area() for f in S)
        if v<-.002*sum(f.calc_area() for f in S)**1.5: flip+=S
    if flip: bmesh.ops.reverse_faces(bm,faces=flip)
    print('healed; turned',len(flip),'faces',sorted({names[f.material_index] for f in flip}))
def to_obj(name,m,lim=2.2,angle=38,nolim=()):
    """Mesh -> Blender object; long quads are split so vertex AO has somewhere to live."""
    twosided(m);vs=list(m.v);fs=[];ms=[];uv=[];c=0;names=sorted(set(m.m));ix={k:i for i,k in enumerate(names)}
    for f,mt in zip(m.f,m.m):
        U=m.uv[c:c+len(f)];c+=len(f)
        if len(f)==4 and lim and mt not in CARDS and mt not in ('grass','asphalt','pave'):
            p=[vs[i] for i in f];e=[np.linalg.norm(p[(i+1)%4]-p[i]) for i in range(4)];a=max(1,math.ceil(max(e[0],e[2])/lim));b=max(1,math.ceil(max(e[1],e[3])/lim))
            if a*b>1:
                g=[];gu=[];q=[np.array(u,float) for u in U]
                for j in range(b+1):
                    for i in range(a+1):
                        s,t=i/a,j/b;w=((1-s)*(1-t),s*(1-t),s*t,(1-s)*t);g.append(len(vs));vs.append(sum(k*z for k,z in zip(w,p)));gu.append(sum(k*z for k,z in zip(w,q)))
                for j in range(b):
                    for i in range(a): o=[j*(a+1)+i,j*(a+1)+i+1,(j+1)*(a+1)+i+1,(j+1)*(a+1)+i];fs.append([g[k] for k in o]);uv+=[gu[k] for k in o];ms.append(ix[mt])
                continue
        fs.append(f);uv+=U;ms.append(ix[mt])
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],fs)
    for k in names: me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
    me.polygons.foreach_set('material_index',ms);l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.array(uv,np.float32).ravel())
    if hasattr(m,'uv2'): l=me.uv_layers.new(name='UV2');l.data.foreach_set('uv',np.array(m.uv2,np.float32).ravel())
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.0002);heal(bm,names,CARDS);bm.to_mesh(me);bm.free()
    me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(angle))
    soft={i for i,k in enumerate(names) if k in('bskin','brobe','bhair')}
    if soft and angle<180:                                       # skin and robe of the images are one smooth surface: no hard lines across it
        bm=bmesh.new();bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces)==2 and all(f.material_index in soft for f in e.link_faces) and e.calc_face_angle(0)<1.35: e.smooth=True
        bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob
def bake(ob,others=(),floor=None,samples=48,dist=6.,smooth=True,lift=0):    # lift: how light the darkest corner stays
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('THR','4'))
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=dist;me=ob.data;at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');me.color_attributes.active_color=at;me.color_attributes.render_color_index=0
    # cards must not block light: move them into a separate object while baking
    cards=[i for i,mt in enumerate(me.materials) if mt.name in CARDS];tmp=[]
    mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);solid=~np.isin(mi,cards)
    if cards:
        import bmesh;cp=ob.copy();cp.data=me.copy();sc.collection.objects.link(cp);bm=bmesh.new();bm.from_mesh(cp.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in cards],context='FACES_ONLY');bm.to_mesh(cp.data);bm.free();tgt=cp;ob.hide_render=True;tmp.append(cp)
    else: tgt=ob
    for o in others: q=bpy.data.objects.new('dup',tgt.data);q.matrix_world=__import__('mathutils').Matrix(o.tolist());sc.collection.objects.link(q);tmp.append(q)
    if floor is not None: bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,floor-.004));tmp.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT');tgt.select_set(True);bpy.context.view_layer.objects.active=tgt
    for mt in tgt.data.materials: mt.use_nodes=True
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    a=tgt.data.color_attributes['Col'];b=np.empty(len(a.data)*4,np.float32);a.data.foreach_get('color',b);b=b.reshape(-1,4)[:,0]
    if smooth:                                                  # average corners sharing a vertex and a similar normal
        td=tgt.data;vi=np.empty(len(td.loops),np.int32);td.loops.foreach_get('vertex_index',vi);nn=np.empty(len(td.loops)*3,np.float32);td.corner_normals.foreach_get('vector',nn);nn=np.round(nn.reshape(-1,3)*2).astype(np.int64);key=vi.astype(np.int64)*125+(nn[:,0]+2)*25+(nn[:,1]+2)*5+nn[:,2]+2;_,inv=np.unique(key,return_inverse=True);inv=inv.ravel();b=(np.bincount(inv,b)/np.bincount(inv))[inv]
    out=np.ones(len(me.loops),np.float32)*.92
    if cards: lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);out[np.repeat(solid,lt)]=b
    else: out=b
    # hands, neck and arms of the images run into each other: keep the hidden overlap from drawing a black line on the skin
    k=[i for i,mt in enumerate(me.materials) if mt.name=='bskin']
    if k: lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);w=np.repeat(np.isin(mi,k),lt);out=np.where(w,np.maximum(out,.62),out)
    if lift: out=lift+(1-lift)*np.clip(out,0,1)**.7
    at=me.color_attributes['Col'];at.data.foreach_set('color',np.column_stack([out,out,out,np.ones_like(out)]).astype(np.float32).ravel())
    ob.hide_render=False
    for o in tmp: bpy.data.objects.remove(o)
def flat(ob,v=1.):
    me=ob.data;at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');me.color_attributes.active_color=at;at.data.foreach_set('color',np.tile(np.array([v,v,v,1],np.float32),len(me.loops)))
def export(obs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    f=os.path.join(H,'..','public','models',name+'.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_tangents=False)
    for o in obs: o.data.calc_loop_triangles()
    print('EXPORT',name,sum(len(o.data.loop_triangles) for o in obs),'tris',os.path.getsize(f)//1024,'KB')
# ---------------------------------------------------------------- organic pieces
def chinthe(north=False):
    CR='creamy' if north else 'cream'
    parts={}
    def ball(k,c,r,rot=(0,0,0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,location=c,rotation=rot);o=bpy.context.object;o.scale=r;parts.setdefault(k,[]).append(o)
    def caps(k,a,b,r0,r1,n=9):
        for i in range(n): t=i/(n-1);p=[a[j]*(1-t)+b[j]*t for j in range(3)];q=r0*(1-t)+r1*t;ball(k,p,(q,q,q))
    for s in(-1,1):
        ball('body',(s*1.25,2.7,1.65),(1.05,1.95,1.65));ball('body',(s*1.45,1.5,1.3),(.85,1.5,1.05),(.25,0,0));ball('body',(s*1.5,.55,.42),(.72,1.05,.42))
        caps('body',(s*.98,-.55,5.0),(s*1.0,-.72,.75),.86,.66,14);ball('body',(s*1.0,-1.15,.45),(.78,1.0,.45));ball('body',(s*1.05,-.1,4.9),(.9,1.0,1.1))
        for i in range(4): ball('body',(s*1.0+(i-1.5)*.37,-1.95,.34),(.2,.42,.31))
    caps('body',(0,3.0,2.2),(0,.6,4.7),1.5,1.55,12);ball('body',(0,-.15,5.0),(1.25,1.15,1.55));caps('body',(0,0,5.4),(0,-.2,6.8),1.2,1.05,8)
    ball('head',(0,-.35,7.45),(1.28,1.25,1.0));ball('head',(0,-1.45,7.42),(1.0,.85,.42));ball('head',(0,-2.0,7.62),(.55,.42,.32));ball('head',(0,-1.2,6.42),(.86,.95,.26));ball('head',(0,-.35,6.75),(1.1,.9,.6))
    if north: ball('head',(0,-.10,8.0),(1.10,1.15,.88))
    for s in(-1,1): ball('head',(s*.62,-1.35,7.95),(.42,.4,.36));ball('head',(s*.95,-.9,6.95),(.3,.6,.55))
    ball('mouth',(0,-1.0,6.88),(.82,.92,.42));out=[]
    for k,obs in parts.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        if k!='mouth':
            md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=.075;md=o.modifiers.new('s','SMOOTH');md.iterations=9;md.factor=.6;md=o.modifiers.new('d','DECIMATE');md.ratio=.30
        dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m=Mesh();m.v=[np.array(v.co) for v in me.vertices]
        mt={'body':CR,'head':CR,'mouth':'pinkm'}[k]
        for p in me.polygons: m.f.append(list(p.vertices));m.m.append(mt);m.uv+= [(m.v[i][0],m.v[i][2]) for i in p.vertices]
        bpy.data.objects.remove(o);out.append(m)
    m=Mesh()
    for o in out: m.add(o)
    m.box(-2.7,-2.7,-.02,2.7,5.2,.12,'white')
    # black beard falling over the chest
    for i in range(9):
        a=(i-4)/4;m.tube([V(a*.62,-1.75+.35*abs(a),6.42),V(a*.55,-1.95+.35*abs(a),5.9),V(a*.36,-1.85+.2*abs(a),5.2),V(a*.16,-1.72,4.55+.35*abs(a))],[.17,.16,.12,.02],'black',7)
    # gold work: collar scales, ankle rings, chest strap, brows, crown, mane
    def collar(z,rx,ry,cy,h,n,mt='gold',dn=True,ph=0):
        with m.push(trans(0,cy,0)@scale(rx,ry,1)): m.petals(1,z,h,n,mt,down=dn,out=.12/max(rx,.1),phase=ph)
    for i in range(5): z=6.55-.36*i;r=1.17+.10*i;collar(z,r+.03,r+.02,-.12+.03*i,.55,18,('ochre' if north else 'gold') if i%2==0 else CR,True,i*.17)
    collar(4.95 if not north else 5.25,1.92 if not north else 1.75,1.42,-.1,.8 if not north else .5,20,'gold' if not north else 'ochre')
    for s in(-1,1):
        for z,r in((.98,.70),(1.12,.70)):
            with m.at(s*1.0,-.71,0): m.lathe(ring2(r,z),24,'gold')
        for i in range(4):
            x=s*1.0+(i-1.5)*.37;m.lathe_y=None
            with m.push(trans(x,-2.28,.30)@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])): m.lathe([(.19,-.02),(.20,.05),(.165,.08)],12,'gold');m.lathe([(.15,.06),(.12,.2),(.02,.38)],10,'whiteg')
            with m.push(trans(s*1.5+(i-1.5)*.3,-.45,.28)@np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])): m.lathe([(.15,-.1),(.155,-.03),(.12,.0),(.10,.12),(.02,.26)],9,'whiteg')
        # leg edging band, as on the real statues
        P=[V(s*1.78,-.35+.12*math.sin(t*3.1),4.9-4.1*t) for t in np.linspace(0,1,14)];m.tube(P,.085,'gold',7)
        for i in range(12): q=V(s*1.80,-.20,4.7-.32*i);m.horn(q,(s*.2,1),.42,'gold',.1,.4)
        m.ball((s*.62,-1.66,7.98),(.24,.16,.22),'whiteg',14,10);m.ball((s*.62,-1.80,7.97),(.12,.07,.13),'black',10,7);m.tube([V(s*.16,-1.72,8.02),V(s*.38,-1.74,8.33),V(s*.75,-1.62,8.40),V(s*1.08,-1.2,8.20),V(s*1.2,-.8,8.35)],[.07,.10,.10,.08,.03],'gold',8)
        m.tube([V(s*.2,-2.28,7.55),V(s*.45,-2.15,7.72),V(s*.8,-1.85,7.45),V(s*1.02,-1.35,7.15),V(s*1.06,-.95,6.75),V(s*.9,-1.35,6.5)],[.05,.075,.075,.075,.07,.05],'gold',8)
        m.horn((s*1.12,-.45,7.5),(s,.2),1.15,'gold',.16,.6);m.horn((s*1.05,-.1,7.0),(s,.3),1.0,'gold',.14,.6);m.horn((s*.95,.2,6.6),(s,.5),.9,'gold',.14,.6)
        for x,y,h in((.72,-2.0,.34),(.36,-2.22,.2),(.12,-2.27,.2)): m.lathe_dir=None;m.push(trans(s*x,y,7.12)@scale(1,1,-1));m.lathe([(.09,-.05),(.075,.1),(.01,h)],8,'whiteg');m.pop()
        for x,y,h in((.62,-1.85,.36),(.33,-2.02,.18),(.11,-2.08,.18)):
            with m.at(s*x,y,6.58): m.lathe([(.09,-.05),(.07,.1),(.01,h)],8,'whiteg')
        m.ball((s*.2,-2.36,7.66),(.12,.1,.1),'gold',8,6)
    m.ball((0,-1.3,6.68),(.42,.85,.10),'tongue',14,8)
    for i in range(9): z=6.15-.2*i;w=.5*(1-i/9)+.05;m.add(_scale(w),trans(0,-1.38+.03*i-(.12 if i<2 else 0),z))
    if north:                                                # north pair: no crown, layered mane, gilt lozenge and scrolls on the chest
        with m.push(trans(0,-.12,0)@scale(1.0,1.12,1)):
            for i,(r,z,n) in enumerate(((1.10,8.02,17),(1.02,8.32,16),(.84,8.58,13),(.58,8.78,10),(.26,8.90,7))): m.petals(r,z,.52,n,'ochre' if i%2==0 else CR,down=True,out=.10,phase=i*.23)
        F=[V(0,-1.92,4.45),V(0,-1.62,5.45),V(-.85,-1.72,4.5),V(0,-1.74,3.35),V(.85,-1.72,4.5)]
        for a,b in((1,2),(2,3),(3,4),(4,1)): f=[F[0],F[a],F[b]];m.face(f if np.cross(f[1]-f[0],f[2]-f[0])[1]<0 else f[::-1],'gold2');m.tube([F[a],F[b]],.075,'gold',6)
        for q in(.25,.5): m.tube([F[0]+(F[a]-F[0])*q+V(0,-.05,0) for a in(1,2,3,4,1)],.045,'gold',5)
        for s in(-1,1):
            m.tube([V(s*.8,-1.74,4.5),V(s*1.25,-1.58,4.8),V(s*1.7,-1.12,5.05),V(s*2.04,-.45,5.05),V(s*2.1,.3,4.75)],[.10,.15,.17,.15,.05],'gold',8)
            for x,y,z,r in((1.30,-1.42,4.42,.30),(1.68,-1.12,4.5,.34),(1.92,-.6,4.55,.28),(1.52,-1.20,4.0,.22)): m.tube([V(s*(x+r*.5*(1-t)*math.cos(t*9)*.8),y-.06,z+r*(1-t)*math.sin(t*9)) for t in np.linspace(0,.9,12)],.06,'gold',5);m.ball((s*x,y-.02,z),(r*.55,.14,r*.55),'gold2',8,5)
        return tailed(m,CR)
    for i in range(11): a=math.pi*(i/10);m.horn((1.12*math.cos(a),-.55+.95*math.sin(a),7.95+.25*math.sin(a)),(math.cos(a),math.sin(a)*.6),.95,'gold',.13,.35)
    for i,(r,z) in enumerate(((.95,8.2),(.70,8.5),(.45,8.8))):
        with m.at(0,-.4,0): m.lathe([(r,z),(r*1.05,z+.08),(r*.8,z+.32)],20,'gold');m.petals(r*.95,z+.08,.42,12-i*2,'gold')
    with m.at(0,-.4,0): m.lathe([(.32,9.0),(.24,9.2),(.12,9.45),(.02,9.95)],14,'gold')
    return tailed(m,CR)
def tailed(m,CR):
    m.tube([V(0,4.4,1.2),V(.3,4.95,2.4),V(.1,4.7,3.6),V(-.1,4.2,4.5),V(0,4.5,5.2)],[.32,.26,.22,.2,.05],CR,10);m.horn((0,4.35,4.7),(0,1),1.4,'gold',.3)
    return m
def ring2(r,z): return [(r,z),(r+.05,z+.03),(r+.05,z+.09),(r,z+.12)]
def _scale(w): m=Mesh();m.ball((0,0,0),(w,.12,.17),'greenl',10,6);return m
def lamp():
    m=Mesh();m.lathe([(.22,0),(.22,.3),(.12,.4),(.09,.6),(.07,6.2),(.05,6.4)],10,'gold2')
    for s in(-1,1): m.tube([V(0,0,5.9),V(s*.35,0,6.5),V(s*1.0,0,6.85)],.035,'gold2',6);m.ball((s*1.15,0,6.85),(.3,.14,.07),'gold2',10,6);m.ball((s*1.15,0,6.79),(.24,.1,.05),'glow',10,5)
    m.horn((0,.0,6.3),(.01,0),.9,'gold',.06,.02);return m
def topporch():
    m=Mesh();L=12
    for y in(.8,4.6,8.4,11.6): [K.column(m,x,y,0,5.4,.32) for x in(-5,5)]
    [K.column(m,x,11.6,0,5.4,.32) for x in(-1.9,1.9)]
    for a,b in((-4.7,-2.2),(-1.6,1.6),(2.2,4.7)): K.spandrel(m,a,b,11.6,5.4,1.2)
    for s in(-1,1):
        for a,b in((1.1,4.3),(4.9,8.1),(8.7,11.3)): K.spandrel(m,a,b,s*5,5.4,1.1,'y')
    m.box(-5.4,0,5.4,5.4,12,5.9,'wood')
    def ro(w,z,h,y1,b,c):
        for sx in(-1,1):
            A=[V(sx*w,0,z),V(sx*w,y1,z),V(0,y1,z+h),V(0,0,z+h)];U=[(p[1],abs(p[0])*1.3) for p in A]
            if sx<0: A=A[::-1];U=U[::-1]
            K.slab(m,A,U,.12);e=V(sx*w,0,z-.1);m.band(e,e+V(0,y1,0),.36,(sx,0,0));m.crest(e+V(0,0,.32),e+V(0,y1,.32),.66,(sx,0,0))
        K.gablefront(m,w,h,y1,z,b,c,dirn=1);m.crest(V(0,0,z+h),V(0,y1,z+h),.7,(1,0,0))
    ro(6.8,5.2,4.2,13.2,.55,.85);ro(5.8,7.6,3.9,9.8,.5,.8);m.face([V(-7,0,0),V(7,0,0),V(7,13,0),V(-7,13,0)],'marble2') if False else None
    with m.at(0,5.2,10.2): m.box(-1.5,-1.5,-.8,1.5,1.5,.5,'lacq');K.pyatthat(m,2.3,5,z=.5,spire=1.9)
    return m
def scallop(m,p,q,z,out,h=.62,w=.78,mat='creamy'):              # cream wall top of pointed leaves
    p,q=V(*p,z),V(*q,z);L=np.linalg.norm(q-p);t=(q-p)/L;n=max(1,round(L/w));w=L/n;o=V(*out,0)*.09;F=[(-.5,0),(.5,0),(.5,.34),(.36,.40),(.33,.62),(.14,.74),(0,1),(-.14,.74),(-.33,.62),(-.36,.40),(-.5,.34)]
    if np.dot(np.cross(t,V(0,0,1)),o)<0: t=-t;p=q
    for i in range(n):
        c=p+t*w*(i+.5);A=[c+t*x*w*.98+V(0,0,y*h) for x,y in F];m.face([a+o for a in A],mat);m.face([a-o for a in A][::-1],mat)
        for a,b in zip(A[1:],A[2:]+A[:1]): m.face([a-o,b-o,b+o,a+o][::-1],mat)
        with m.push(trans(*(c+o*1.1+V(0,0,h*.42)))): m.ball((0,0,0),.10,'gold',6,4)
def fence(m,p,q,z,h=1.7,gap=.2):                              # dark green iron fence with a gilt heading
    p,q=V(*p,z),V(*q,z);L=np.linalg.norm(q-p);t=(q-p)/L;r=math.atan2(t[1],t[0])
    with m.at(p[0],p[1],z,r):
        n=max(1,round(L/2.4));[m.box(L*i/n-.045,-.045,0,L*i/n+.045,.045,h+.25,'iron',bottom=False) for i in range(n+1)]
        for zz in(.12,h*.68,h-.05): m.box(0,-.02,zz,L,.02,zz+.045,'iron')
        for i in range(int(L/gap)): X=(i+.5)*gap;m.box(X-.011,-.011,.12,X+.011,.011,h+.12,'iron',bottom=False)
        m.band(V(0,-.03,h*.76),V(L,-.03,h*.76),h*.12,(0,-1,0),'carved',.01);m.band(V(0,.03,h*.76),V(L,.03,h*.76),h*.12,(0,1,0),'carved',.01)
def gpost(m,x,y,z,h=1.7,r=.34):                               # cream gate post with a gilt lotus top
    m.box(x-r*1.25,y-r*1.25,z,x+r*1.25,y+r*1.25,z+.25,'cream',bottom=False);m.box(x-r,y-r,z,x+r,y+r,z+h,'cream',bottom=False);m.box(x-r*1.2,y-r*1.2,z+h-.12,x+r*1.2,y+r*1.2,z+h+.05,'gold2')
    for a in range(4):
        with m.at(x,y,0,a*math.pi/2): m.band(V(-r,-r,z+h-.62),V(r,-r,z+h-.62),.46,(0,-1,0),'carved',.03)
    with m.at(x,y,z+h+.05): m.petals(r*.72,0,.34,8,'gold');m.lathe([(r*.8,0),(r*.9,.12),(r*.5,.32),(r*.6,.42),(r*.25,.62),(.02,.95)],10,'gold2')
def northfront(m):
    '''Forecourt of the north gate: steps between the guardians, posts and iron fence, the pond with its scalloped wall.'''
    G=-2.04;w=-.02
    m.box(-5.9,1,-2.6,5.9,5.3,w-.01,'white','marble2',False);m.box(-9.6,5.3,-2.6,9.6,10,w-.01,'white','marble2',False);m.box(-13.3,10,-2.6,13.3,20.6,w-.01,'white','marble2',False);m.box(-11,20.6,-2.6,11,27,w-.01,'white','marble2',False)
    for s in(-1,1):                                          # grey-blue plinth with gilt frieze
        for p,q,o in(((s*5.9,1.0),(s*5.9,5.3),(s,0,0)),((s*5.9,5.3),(s*9.6,5.3),(0,-1,0)),((s*9.6,5.3),(s*9.6,10),(s,0,0)),((s*9.6,10),(s*13.3,10),(0,-1,0)),((s*13.3,10),(s*13.3,20.6),(s,0,0))): m.band(V(*p,-.40),V(*q,-.40),.36,o,'carved',.05)
    for i in range(12): z=-.17*i-.01;yy=1.0-.36*i;m.box(-3.9,yy-.36,-2.6,3.9,yy,z-.17,'stepw',bottom=False)
    for s in(-1,1):
        m.box(min(s*3.9,s*4.25),-3.4,-2.6,max(s*3.9,s*4.25),1.0,-1.35,'white');x0,x1=sorted((s*4.25,s*8.95));m.box(x0,-6.9,-2.6,x1,1.0,-1.55,'plinthg')
        for p,q,o in(((x0,-6.9),(x1,-6.9),(0,-1,0)),((s*8.95,-6.9),(s*8.95,1.0),(s,0,0))): m.band(V(*p,-1.92),V(*q,-1.92),.32,o,'carved',.05)
        gpost(m,s*4.3,-8.3,G);gpost(m,s*8.7,-8.3,G);fence(m,(min(s*4.65,s*8.35),-8.3),(max(s*4.65,s*8.35),-8.3),G,1.15,.16)
    # pavement: a strip triangulated around the pond
    P=[V(*p,G-.02) for p in Y.NPAVE];Q=[V(*p,G-.02) for p in Y.NPOND]
    import mathutils
    v=[mathutils.Vector((p[0],p[1])) for p in P+Q];n=len(P);k=len(Q);ed=[(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%k) for i in range(k)]
    T=mathutils.geometry.delaunay_2d_cdt(v,ed,[],0,1e-5)
    for f in T[2]:
        c=sum((T[0][i] for i in f),mathutils.Vector((0,0)))/len(f)
        if Y.inside(Y.NPAVE,c.x,c.y) and not Y.inside(Y.NPOND,c.x,c.y): m.face([V(T[0][i].x,T[0][i].y,G-.02) for i in f],'pave')
    for a,b in zip(P,P[1:]): d=V(0,0,.6);m.face([a-d,b-d,b,a],'pave')
    # west side: walk to the side steps
    m.box(17.6,13,-2.6,26,17.4,G,'pave',bottom=False)
    c=V(sum(q[0] for q in Q)/k,sum(q[1] for q in Q)/k,0);ins=lambda q,d:(lambda e:V(q[0]+e[0]*d,q[1]+e[1]*d,0))(unit(V(c[0]-q[0],c[1]-q[1],0)))
    R=[(0,G+.30),(0,G-.35),(.45,G-.35),(.45,G-.70),(.9,G-.70),(.9,G-1.05),(1.35,G-1.05),(1.35,G-1.9)];ring=[[ins(q,d)+V(0,0,z) for q in Q] for d,z in R]
    for A,B in zip(ring,ring[1:]):
        for i in range(k): j=(i+1)%k;f=[A[i],A[j],B[j],B[i]];nn=np.cross(f[1]-f[0],f[3]-f[0]);mid=(f[0]+f[2])/2;m.face(f if nn@(V(c[0],c[1],G+2)-mid)>0 else f[::-1],'plinthg')
    wl=[ins(q,1.3)+V(0,0,G-1.35) for q in Q]
    for i in range(k): f=[V(c[0],c[1],G-1.35),wl[i],wl[(i+1)%k]];m.face(f if np.cross(f[1]-f[0],f[2]-f[0])[2]>0 else f[::-1],'water')
    for i in range(k):
        a,b=Q[i],Q[(i+1)%k];t=unit(b-a);o=V(t[1],-t[0],0);o=o if o@(a-c)>0 else -o;L=np.linalg.norm(b-a)
        for u,zz,h in((.16,G-.1,.42),(.20,G+.32,.06)): A=a+o*.16;f=[a-o*(u-.16),b-o*(u-.16),b+o*u,a+o*u];up=V(0,0,1);bz=[V(p[0],p[1],zz) for p in f];tz=[V(p[0],p[1],zz+h) for p in f];sg=np.cross(bz[1]-bz[0],bz[2]-bz[0])[2]>0;bz,tz=(bz,tz) if sg else (bz[::-1],tz[::-1]);m.face(tz,'cream');[m.face([bz[r],bz[(r+1)%4],tz[(r+1)%4],tz[r]],'cream') for r in range(4)]
        if L>1.0: scallop(m,(a+o*.06)[:2],(b+o*.06)[:2],G+.36,o[:2])
        if L>1.0: fence(m,(a+o*.45)[:2],(b+o*.45)[:2],G,1.9)
    with m.at(12.1,2.0,0):                                    # round platform with the praying figure, standing in the pond edge
        m.lathe([(.5,G-1.9),(.5,G-.6),(1.35,G-.35),(1.5,G-.1),(1.5,G+.12),(0,G+.12)],24,'cream');m.petals(1.5,G+.10,.32,28,'gold',down=True,out=.05)
        for i in range(20): a=i*math.pi/10;m.box(1.38*math.cos(a)-.015,1.38*math.sin(a)-.015,G+.1,1.38*math.cos(a)+.015,1.38*math.sin(a)+.015,G+.85,'gold')
        m.lathe([(1.36,G+.82),(1.42,G+.86),(1.36,G+.9)],24,'gold');m.lathe([(.55,G+.12),(.6,G+.3),(.42,G+.5)],16,'gold2',True);K.deva(m,0,G+.45,1.75)
def naungbase(m,a,b,x0=14.2,x1=17.8,n=16,tr=.32,H=3.2):       # raised court of the elder pagoda; one flight of steps is let into its south side
    d=n*tr;m.box(-a,-b,0,x0,b,H,'white','marble2',False);m.box(x1,-b,0,a,b,H,'white','marble2',False);m.box(x0,-b+d,0,x1,b,H,'white','marble2',False)
    for i in range(n): m.box(x0,-b+i*tr,0,x1,-b+d,H*(i+1)/n,'stepw',bottom=False)
    S=[((-a,-b),(x0,-b),(0,-1,0)),((x1,-b),(a,-b),(0,-1,0)),((a,-b),(a,b),(1,0,0)),((a,b),(-a,b),(0,1,0)),((-a,b),(-a,-b),(-1,0,0))]
    for p,q,o in S+[((x0,-b),(x0,-b+d),(1,0,0)),((x1,-b+d),(x1,-b),(-1,0,0))]: m.crest(V(*p,H),V(*q,H),.9,o,mat='fretw')
    def bar(p,q,o,z0,z1,w,mat='white',e=0):                       # moulding along a wall, standing w proud of it
        P=V(*p,0);Q=V(*q,0);O=V(*o);t=(Q-P)/np.linalg.norm(Q-P);c=[P-t*e,Q+t*e,Q+t*e+O*w,P-t*e+O*w];m.box(min(v[0] for v in c),min(v[1] for v in c),z0,max(v[0] for v in c),max(v[1] for v in c),z1,mat)
    for p,q,o in S:
        for z0,z1,w in((0,.42,.20),(.42,.54,.13),(2.62,2.74,.08),(2.88,3.02,.12),(3.02,3.2,.20)): bar(p,q,o,z0,z1,w,e=0)
        P=V(*p,0);Q=V(*q,0);L=np.linalg.norm(Q-P);t=(Q-P)/L;k=max(1,round(L/3.2));O=V(*o)
        m.band(P+O*.01+V(0,0,2.44),Q+O*.01+V(0,0,2.44),.17,o,'carved',.03)
        for i in range(k+1):
            c=P+t*min(max(L*i/k,.24),L-.24);u=c-t*.24;v=c+t*.24;bar(u[:2],v[:2],o,.54,2.62,.12);bar((c-t*.31)[:2],(c+t*.31)[:2],o,2.36,2.5,.17);bar((c-t*.31)[:2],(c+t*.31)[:2],o,.54,.70,.17)
            if i==k: break
            g=P+t*(L*(i+.5)/k);w=t*(L/k/2-.55);z=lambda h:V(0,0,h);bar((g-w)[:2],(g+w)[:2],o,.86,.93,.05,'gold2');bar((g-w)[:2],(g+w)[:2],o,2.13,2.20,.05,'gold2')
            for s in(-1,1): h=g+w*s;bar((h-t*.035)[:2],(h+t*.035)[:2],o,.86,2.20,.05,'gold2')
    for x in(x0-.3,x1+.3): m.box(x-.36,-b-.5,0,x+.36,-b+.02,3.5,'white');m.box(x-.44,-b-.58,3.5,x+.44,-b+.06,3.66,'white');m.add(K.zedi(1.7,False,n=14),trans(x,-b-.24,3.66)@scale(.95))
def site():
    """Terrain, terrace floor, forecourt, road, distant town."""
    I,C,B,town,naung=Y.build();obs=[];m=Mesh();s=8;xs=np.arange(-640,641,s);ys=np.arange(-760,601,s)
    Zg=np.array([[Y.ground(x,y) for x in xs] for y in ys]);inn=np.array([[Y.rect_out(x,y) for x in xs] for y in ys])
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            if inn[j:j+2,i:i+2].max()<-10: continue
            t,q=Y.ST[2].TS(xs[i]+4,ys[j]+4);k=Y.ST[2].tg-t
            if 2<q<28 and -25<k<12:                          # fine cells here, open over the pond by the north gate
                for a in range(8):
                    for b in range(8):
                        f=lambda u,v:V(xs[i]+u,ys[j]+v,(Zg[j,i]*(8-u)*(8-v)+Zg[j,i+1]*u*(8-v)+Zg[j+1,i]*(8-u)*v+Zg[j+1,i+1]*u*v)/64);c=f(a+.5,b+.5);t,q=Y.ST[2].TS(c[0],c[1])
                        if not Y.inside(Y.NPOND,q,Y.ST[2].tg-t): m.face([f(a,b),f(a+1,b),f(a+1,b+1),f(a,b+1)],'grass')
                continue
            m.face([V(xs[i+a],ys[j+b],min(Zg[j+b,i+a],-.6) if inn[j+b,i+a]<0 else Zg[j+b,i+a]) for a,b in((0,0),(1,0),(1,1),(0,1))],'grass')
    # retaining wall with balustrade
    R=Y.RECT
    for (x0,y0),(x1,y1) in zip(R,R[1:]+R[:1]):
        L=math.hypot(x1-x0,y1-y0);o=((y1-y0)/L,-(x1-x0)/L,0);k=int(L/6)
        for i in range(k):
            a=V(x0+(x1-x0)*i/k,y0+(y1-y0)*i/k,0);b=V(x0+(x1-x0)*(i+1)/k,y0+(y1-y0)*(i+1)/k,0);mid=(a+b)/2;gap=any(abs(S.TS(mid[0],mid[1])[1])<13.5 and S.TS(mid[0],mid[1])[0]>-20 for S in Y.ST) or any(math.hypot(mid[0]-x,mid[1]-y)<4 for q in Y.BRIDGES for x,y in q);z1=-.05 if gap else 1.0;w=V(*o)*.25
            m.face([a+w+V(0,0,-9),b+w+V(0,0,-9),b+w+V(0,0,z1),a+w+V(0,0,z1)],'white')
            if not gap: m.face([a-w,a-w+V(0,0,1),b-w+V(0,0,1),b-w],'white');m.face([a+w+V(0,0,1),b+w+V(0,0,1),b-w+V(0,0,1),a-w+V(0,0,1)],'white');m.crest(a+V(0,0,1),b+V(0,0,1),.7,o,mat='fretw')
    # forecourt, front steps, balustrades, road
    for S in Y.ST:
        k=0;st=Y.BAY/6
        while k*st<S.t1-.1:
            t0,t1=k*st,(k+1)*st;k+=1;a,b=S.P(t0,0),S.P(t1,0);fz=lambda t:-S.drop*(t//Y.BAY)-min(S.nst,max(0,math.ceil((t%Y.BAY-(Y.BAY-S.nst*.35))/.35-1e-6)))*.17;z=fz(t1-.02)-.08;w0=fz(t0+.02)+.35;hole=S.key=='E' and Y.UP[0]-5.2<(t0+t1)/2<Y.UP[0]+5.2
            x,y=S.P(t0,0);g=min(Y.ground(*S.P(t,q)) for t in(t0,t1) for q in(-14,0,14))-1.2
            with m.at(x,y,0,S.a): m.box(-11.4,-(t1-t0),z-1.0 if hole else min(g,z-1.),11.4,0,z,'white');[m.box(min(q*11.12,q*11.4),-(t1-t0),z-.1,max(q*11.12,q*11.4),0,w0,'white') for q in(-1,1)]
    for S in Y.ST:
      x,y=S.P(S.tg,0)
      if S.key=='N':
        with m.at(x,y,S.zl,S.a): northfront(m)
        continue
      with m.at(x,y,S.zl,S.a):
        m.box(-17,-5.6,-2.6,17,27,-.03,'white','marble2',False);n=12;hw=dict(E=3.9).get(S.key,7.);hb=hw+.5
        for i in range(n): z=-.17*i-.03;yy=-5.6-.36*i;m.box(-hw,yy-.36,-2.6,hw,yy,z-.17,'stepw',bottom=False)
        for sx in(-1,1):
            m.box(sx*hb-.4,-10.2,-2.6,sx*hb+.4,-5.6,.75,'white');m.box(sx*hb-.55,-10.6,-2.6,sx*hb+.55,-9.7,1.2,'white')
            m.add(K.zedi(1.5,True,n=10),trans(sx*hb,-10.15,1.2)@scale(1.25))
            for i in range(int((17.2-hw-1.1)/1.8)):
                a=sx*(hw+1.1+i*1.8)
                if S.key=='W' and abs(a)<13: continue
                a=a;m.box(min(a,a+sx*1.5),-5.75,0,max(a,a+sx*1.5),-5.45,.95,'white');m.box(a+sx*1.5-.2,-5.9,0,a+sx*1.5+.2,-5.3,1.35,'white');m.ball((a+sx*1.5,-5.6,1.5),.17,'white',8,6)
            m.box(min(sx*17,sx*16.7),-5.6,0,max(sx*17,sx*16.7),27,1.0,'white')
        if S.key!='S': m.box(-24,-22,-2.5,24,-9.2,-2.06,'pave',bottom=False);continue
        m.box(-150,-16.5,-2.5,150,-9.2,-2.06,'pave',bottom=False);m.face([V(-320,-31,-2.12),V(320,-31,-2.12),V(320,-16.5,-2.12),V(-320,-16.5,-2.12)],'asphalt');m.box(-150,-34.5,-2.5,150,-31,-1.98,'pave',bottom=False)
        m.face([V(-8,-330,-2.09),V(8,-330,-2.09),V(8,-31,-2.09),V(-8,-31,-2.09)],'asphalt')
        for i in range(-24,25): m.box(i*6-1.3,-23.8,-2.13,i*6+1.3,-23.65,-2.10,'white',bottom=False)
        rr=random.Random(8)
        for i in range(14):
            for sx in(-1,1): w=rr.uniform(5,9);h=rr.uniform(6,14);X=sx*(13+w/2+rr.random()*2);yy=-42-i*20;m.box(X-w/2,yy-8,-3,X+w/2,yy+8,h-2,['white','cream2','pink2'][rr.randrange(3)],'tin',False);[m.box(X-sx*w/2-.04,yy-6+q*3.1,z,X-sx*w/2+.04,yy-4.6+q*3.1,z+1.4,'glass') for q in range(5) for z in np.arange(1,h-4,3)]
    # surveyed roads draped on the same terrain grid
    def gz(x,y):
        i=min(len(xs)-2,max(0,int((x-xs[0])//s)));j=min(len(ys)-2,max(0,int((y-ys[0])//s)));f=(x-xs[i])/s;g=(y-ys[j])/s
        return Zg[j,i]*(1-f)*(1-g)+Zg[j,i+1]*f*(1-g)+Zg[j+1,i]*(1-f)*g+Zg[j+1,i+1]*f*g
    S0=Y.ST[0]
    for q,w in Y.ROADS:
        P=[]
        for (x0,y0),(x1,y1) in zip(q,q[1:]):
            k=max(1,int(math.hypot(x1-x0,y1-y0)/4));P+=[(x0+(x1-x0)*i/k,y0+(y1-y0)*i/k) for i in range(k)]
        P.append(q[-1]);E=[]
        for i,(x,y) in enumerate(P):
            a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)];L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1;nx,ny=-(b[1]-a[1])/L*w/2,(b[0]-a[0])/L*w/2;z=max(gz(x+nx,y+ny),gz(x,y),gz(x-nx,y-ny))+.10;E.append((V(x+nx,y+ny,z),V(x-nx,y-ny,z)))
        for i in range(len(E)-1):
            x,y=P[i];t,u=S0.TS(x,y)
            if Y.rect_out(x,y)<4 or abs(x)>600 or abs(y)>590 or any(abs(S.TS(x,y)[1])<15 and 0<S.TS(x,y)[0]<S.tg+9 and not(S.key=='E' and abs(S.TS(x,y)[0]-Y.UP[0])<12) for S in Y.ST) or (t>S0.t1-30 and t<S0.tg+36 and abs(u)<150): continue
            m.face([E[i][1],E[i+1][1],E[i+1][0],E[i][0]],'asphalt')
    for q,z in zip(Y.LAKE,Y.LZ):
        c=V(sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q),z)
        for a,b in zip(q,q[1:]): t=[c,V(*a,z),V(*b,z)];m.face(t if np.cross(t[1]-c,t[2]-c)[2]>0 else t[::-1],'water')
    # covered lift bridges
    for q in Y.BRIDGES:
        if Y.rect_out(*q[0])>Y.rect_out(*q[-1]): q=q[::-1]
        L=0
        for (x0,y0),(x1,y1) in zip(q,q[1:]):
            k=max(1,int(math.hypot(x1-x0,y1-y0)/5));al=math.atan2(x1-x0,-(y1-y0));l=math.hypot(x1-x0,y1-y0)/k
            for i in range(k):
                x,y=x0+(x1-x0)*i/k,y0+(y1-y0)*i/k
                with m.at(x,y,0,al):
                    g=min(-3,gz(x,y) if Y.rect_out(x,y)>0 else -3);m.box(-2.2,-l,-.5,2.2,0,-.02,'white','marble2');[m.box(u-.18,-.4,g-1,u+.18,-.04,3.4,'white') for u in(-2,2)]
                    for u in(-1,1):
                        m.box(min(u*2.1,u*2.2),-l,0,max(u*2.1,u*2.2),0,1.05,'white');A=[V(u*3,-l,3.3),V(u*3,0,3.3),V(0,0,4.7),V(0,-l,4.7)];U=[(p[1],abs(p[0])*1.2) for p in A];m.face(A if u>0 else A[::-1],'roof',U if u>0 else U[::-1]);m.band(V(u*3,-l,3.15),V(u*3,0,3.15),.28,(u,0,0));m.crest(V(u*3,-l,3.4),V(u*3,0,3.4),.42,(u,0,0))
                    m.face([V(-3,0,3.28),V(3,0,3.28),V(3,-l,3.28),V(-3,-l,3.28)],'wood')
    for b in town:
        with m.at(b['x'],b['y'],b['z'],math.radians(14.6)): m.box(-b['a'],-b['b'],-6,b['a'],b['b'],b['h'],['cream2','white','pink2'][int(abs(b['x']))%3],bottom=False);_win(m,b);K.hip(m,b['a']+.8,b['b']+.8,b['a']*.4,b['b']*.15,b['h'],min(min(b['a'],b['b'])*.55,3.2+min(b['a'],b['b'])*.06),'tin',1);e=(b['a']+.8,b['b']+.8);m.box(-e[0]+.02,-e[1]+.02,b['h']-.34,e[0]-.02,e[1]-.02,b['h']-.01,'white')
    x,y,a,b=naung
    with m.at(x,y,0,math.radians(14.6)): naungbase(m,a,b)
    g=to_obj('ground',m,4.0);bake(g,samples=24,dist=8,lift=.45);obs.append(g)
    # terrace floor, baked with every building standing on it
    f=Mesh();u=1.5
    (ax,ay),(bx,by),_,(dx,dy)=R;L=math.hypot(bx-ax,by-ay);W=math.hypot(dx-ax,dy-ay);nx,ny=int(L/u),int(W/u)
    pt=lambda i,j:V(ax+(bx-ax)*i/nx+(dx-ax)*j/ny,ay+(by-ay)*i/nx+(dy-ay)*j/ny,-.012)
    for i in range(nx):
        for j in range(ny): f.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],'marble',[(a*L/nx,b*W/ny) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    fo=to_obj('floor',f,None);import mathutils;prox=[]
    proto=dict(zedi=K.zedi(8,n=10),shrine=K.shrine(),hall=K.tazaung(9,9,6,4,.44,True),tazS=K.tazaung(4.5,4.5,3.8,3,cn=8),tazM=K.tazaung(8,8,5,4,cn=8),tazL=K.tazaung(12,6.5,5,4),topporch=topporch())
    proto['zediw']=proto['zedi'];proto['topporchr']=proto['topporch']
    for k,ms in proto.items():
        o=to_obj('px_'+k,ms,None)
        for t in I.get(k,[]):
            if t[2]>.1: continue
            q=bpy.data.objects.new('p',o.data);q.matrix_world=mathutils.Matrix((trans(*t[:3])@rotz(t[3])@scale(*t[4:])).tolist());bpy.context.scene.collection.objects.link(q);prox.append(q)
        prox.append(o);o.location=(0,0,-500)
    pl=Mesh();q=[V(*p,0) for p in _rm(Y.XY(Y.BY[779515064])[:-1])];pl.loft([q,[p+V(0,0,6) for p in q]],'white');prox.append(to_obj('px_pl',pl,None))
    bake(fo,samples=48,dist=7);[bpy.data.objects.remove(o) for o in prox];obs.append(fo);return obs
JOB={**{k+x:(lambda k=k,r=r:(__import__('people').person(k,r),dict(lim=None,angle=180),dict(floor=0,dist=.35,samples=48))) for k in('mwalk','mwalk2','wwalk','wwalk2','mpray','wpray','msit','wsit','monk') for x,r in(('',.06),('_hi',.45))},'chinthe':lambda:(chinthe(),dict(lim=None,angle=55),dict(floor=0)),'chinthen':lambda:(chinthe(True),dict(lim=None,angle=55),dict(floor=0)),'gate':lambda:(K.gate(),{},dict(floor=0)),'gateE':lambda:(K.gateE(),{},dict(floor=0)),'gateN':lambda:(K.gateN(),{},dict(floor=0)),'gateW':lambda:(K.gateW(),{},dict(floor=0)),'topporchr':lambda:(K.redden(topporch()),{},dict(floor=0)),
 **{'bay%d'%n:(lambda n=n:(K.setsteps(n),(K.bay(n,west=n==24),{},dict(others=[trans(0,-K.BAY*s,-K.DROP*s) for s in(-1,1)])))[1]) for n in(13,15,24,32)},
 **{n:(lambda q=q:(__import__('image').buddha(1.,q),dict(lim=None),dict(floor=0,dist=.5))) for n,q in dict(bimage=.9,bimagem=.30,bimagelo=.025).items()},'zedi':lambda:(K.zedi(8),dict(lim=None),dict(floor=0,dist=3)),'zediw':lambda:(K.zedi(8,True),dict(lim=None),dict(floor=0,dist=3)),'shrine':lambda:(K.shrine(),dict(lim=None),dict(floor=0,dist=3)),
 'hall':lambda:(K.tazaung(9,9,6,7,.50,True,cn=24),{},dict(floor=0)),'tazS':lambda:(K.tazaung(4.5,4.5,3.8,4,.45),{},dict(floor=0)),'tazM':lambda:(K.tazaung(8,8,5,5,.40),{},dict(floor=0)),'tazL':lambda:(K.tazaung(12,6.5,5,6,.5,cn=24),{},dict(floor=0)),
 'topporch':lambda:(topporch(),{},dict(floor=0)),'lamp':lambda:(lamp(),dict(lim=None),dict(dist=1)),
 'spire':lambda:(_spire(),{},dict(dist=3)),'stupa':lambda:(K.stupa(_rm(Y.XY(Y.BY[779515064])[:-1]),[p for p in _rm(Y.XY(Y.BY[539300472])[:-1])]),dict(lim=3.5),dict(floor=0,dist=9))}
import holy as Q, geo as _geo
def _fine(f,k=2.):                                              # same model with finer curves
    def g():
        _geo.DETAIL=k
        try: return f()
        finally: _geo.DETAIL=1
    return g
_L=dict(floor=0,lift=.45)
for _n,_f,_a,_b in(('zedi',lambda:K.zedi(8),dict(lim=None),dict(dist=3)),('zediw',lambda:K.zedi(8,True),dict(lim=None),dict(dist=3)),('shrine',K.shrine,{},dict(dist=3)),('tazS',lambda:K.tazaung(4.5,4.5,3.8,4,.45),{},{}),('tazM',lambda:K.tazaung(8,8,5,5,.40),{},{}),('tazL',lambda:K.tazaung(12,6.5,5,6,.5,cn=24),{},{})):
    JOB[_n]=lambda f=_f,a=_a,b=_b:(f(),a,{**_L,**b})
    if _n!='tazL': JOB[_n+'_hi']=lambda f=_f,a=_a,b=_b,n=_n:(_fine(f,2.6 if n[0]=='z' else 1.8)(),a,{**_L,**b,'samples':32})
JOB.update({'a_'+k:(lambda f=f:(f(),dict(lim=None),dict(floor=0,dist=.4,lift=.35))) for k,f in Q.ANIMALS.items()})
JOB.update(potplant=lambda:(Q.potplant(),{},{**_L,'dist':1}),donate=lambda:(Q.donate(),{},{**_L,'dist':1}),waterpots=lambda:(Q.waterpots(),{},{**_L,'dist':1}),post=lambda:(Q.post(),{},{**_L,'dist':2}),post_hi=lambda:(_fine(Q.post,1.5)(),{},{**_L,'dist':2}),rack=lambda:(Q.rack(),dict(lim=.4),{**_L,'dist':1}),bell=lambda:(Q.bell(),dict(lim=None,angle=50),dict(dist=1,lift=.5)),bellframe=lambda:(Q.bellframe(),{},{**_L,'dist':2}),
 tazB=lambda:(Q.openpav(8,8,5,5,.40),{},_L),well=lambda:(Q.well(),{},_L),inscr=lambda:(Q.inscr(),{},_L),foot=lambda:(Q.foot(),{},_L),bodhi=lambda:(Q.bodhi(),dict(lim=None),{**_L,'dist':4}),aung=lambda:(Q.aung(Y.XY(Y.BY[444477582])[:-1]),dict(lim=None),None))
for _k in range(3): JOB['stall%d'%_k]=lambda k=_k:(__import__('stalls').stall(k,False),{},{**_L,'dist':1.2});JOB['stall%d_hi'%_k]=lambda k=_k:(__import__('stalls').stall(k,True),dict(lim=None),{**_L,'dist':1.2,'samples':32})
def _rm(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))>0 else q[::-1]
def _win(m,b):
    A,B,H=b['a'],b['b'],b['h'];near=math.hypot(b['x'],b['y'])<330
    def fr(at,z):                                              # painted frame, glazing bar and sill
        if not near: return
        for u0,u1,z0,z1,o in((-.78,.78,-.13,1.53,.015),(-.035,.035,0,1.4,.055),(-.65,.65,.86,.92,.055)): m.face([at(u0,o,z+z0),at(u1,o,z+z0),at(u1,o,z+z1),at(u0,o,z+z1)],'white')
        a,c=at(-.9,.16,z-.13),at(.9,.16,z-.13);e,g=at(-.9,0,z-.13),at(.9,0,z-.13);t=V(0,0,.09);m.face([a-t,c-t,c,a],'white');m.face([a,c,g,e],'white')
    if near:
        for z in list(np.arange(3.75,H-1.8,3.2))+[.5]:           # string courses between the floors
            m.box(-A-.09,-B-.09,z-.14,A+.09,B+.09,z,'white')
    for z in np.arange(1.0,H-1.8,3.2):
        for s in(-1,1):
            for x in np.arange(-A+1.6,A-1.2,3.0): fr(lambda u,o,h,x=x,s=s:V(x-s*u,s*(B+o),h),z);m.face([V(x-s*q,s*(B+.04),z+h) for q,h in((-.65,0),(.65,0),(.65,1.4),(-.65,1.4))],'glass')
            for y in np.arange(-B+1.6,B-1.2,3.0): fr(lambda u,o,h,y=y,s=s:V(s*(A+o),y+s*u,h),z);m.face([V(s*(A+.04),y+s*q,z+h) for q,h in((-.65,0),(.65,0),(.65,1.4),(-.65,1.4))],'glass')
FLORA={**{n+x:(lambda n=n,i=i:F.tree(n,i),c,(1.,1.,.75)[i]) for n,c in dict(treea=(0,0,5.4),treeb=(0,0,5.2),treec=(0,0,6.8)).items() for i,x in enumerate(('_hi','','_far'))},'palm_hi':(lambda:F.palm(0),(.25,0,11.6),.55),'palm':(lambda:F.palm(1),(.25,0,11.6),.35)}
def _spire(): m=Mesh();m.box(-1.9,-1.9,-2.2,1.9,1.9,.2,'lacq');K.pyatthat(m,2.9,5,.8,2.0,z=.2);return m
name=sys.argv[sys.argv.index('--')+1];t0=time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if name=='site': export(site(),'site')
elif name in FLORA:
    f,c,k=FLORA[name];ob=to_obj(name,f(),None,180);flat(ob);F.finish(ob,c,k);export([ob],name)
else:
    m,a,b=JOB[name]();ob=to_obj(name,m,**a);t1=time.time();bake(ob,**b) if b is not None else flat(ob);name=='bodhi' and F.finish(ob,(0,0,6.6),.8);print('t geom',round(t1-t0,1),'bake',round(time.time()-t1,1));export([ob],name)
