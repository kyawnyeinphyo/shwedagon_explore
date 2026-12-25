"""Seated Buddha image in the Burmese manner, sculpted as signed distance fields: earth-touching right hand, left hand open in the lap,
robe over the left shoulder with a folded sash, long ears, band below tight curls, lotus-bud finial. Faces -y, seat at z=0, crown near 1.72."""
import numpy as np, math, bpy
from geo import Mesh,V,trans,scale
from people import sm,cut,el,cap,nets
_C={}
SR=np.array((-.302,.055,.905));SL=np.array((.302,.055,.905))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def edge(p): return ((p[...,0]+.285)*.36-(p[...,2]-.74)*.34)/.495+.05*np.clip(p[...,1]-.05,0,1)       # >0 under the robe
def body(p):
    x,y,z=p[...,0],p[...,1],p[...,2];q=p.copy();q[...,0]=np.abs(x)
    d=sm(el(p,(0,.07,.17),(.36,.25,.19)),el(p,(0,.06,.46),(.232,.160,.27)),.09);d=sm(d,el(p,(0,.045,.80),(.282,.170,.215)),.09);d=sm(d,cap(q,(.055,.05,.990),(.292,.055,.905),.066,.092),.07);d=sm(d,el(q,(.115,-.075,.84),(.120,.060,.085)),.07)
    d=sm(d,cap(q,(.15,.02,.17),(.545,-.17,.125),.165,.112),.06)                                 # thighs
    lower=cap(p,(.550,-.18,.100),(-.36,-.31,.076),.106,.074);upper=cap(p,(-.550,-.18,.120),(.17,-.335,.172),.108,.058)
    d=sm(sm(d,lower,.03),upper,.022)
    t=ss(-.012,.012,np.maximum(edge(p),.36-z));r=np.sqrt((x-.30)**2+(z-.98)**2)
    f=np.where(z>.33,.0030*np.sin(r*66+np.sin(x*9)*.8)*ss(.10,.30,r),.0030*np.sin(np.hypot(np.abs(x)*.55,y+.05)*74+z*16))
    return d-t*(.012+f)
def larm(p):
    e=np.array((.436,.080,.560));w=np.array((.205,-.215,.325));d=sm(cap(p,SL,e,.090,.076),cap(p,e,w,.076,.050),.018)
    d=sm(d,cap(p,(.42,.03,.52),(.33,-.10,.26),.045,.06),.04);return d-.010-.0020*np.sin(np.linalg.norm(p-SL,axis=-1)*62)       # sleeve side of the robe
def rarm(p): e=np.array((-.440,.075,.560));w=np.array((-.452,-.262,.318));return sm(cap(p,SR,e,.086,.068),cap(p,e,w,.068,.040),.020)
def full(p):                                                    # trunk and both arms as one skin, so no seams at the shoulders
    k=.008+.032*ss(.42,.62,p[...,2]);return sm(sm(body(p),larm(p),k),rarm(p),k)
def cloth(c):
    c=tbi(np.array(c))[None];b,l,r=float(body(c)[0]),float(larm(c)[0]),float(rarm(c)[0])
    if r<min(b,l): return 'bskin'
    return 'brobe' if l<b or c[0,2]<.36 or edge(c)[0]>0 else 'bskin'
def fingers(p,b0,sd,f0,f1,L,r=.0165):
    d=np.full(p.shape[:-1],9.)
    for i in range(4): b=b0+sd*(i-1.5)*.0365;l=L*(.90,1.,.97,.82)[i];m=b+f0*l*.5;d=np.minimum(d,sm(cap(p,b-f0*.03,m,r,r*.94),cap(p,m,m+f1*l*.52,r*.94,r*.68),.004))
    return d
u=lambda *a:np.array(a,float)/np.linalg.norm(a)
def rhand(p):
    d=sm(np.maximum(rarm(p)+.005*ss(.345,.39,p[...,2]),p[...,2]-.40),cap(p,(-.452,-.255,.322),(-.448,-.345,.280),.034,.042),.012);d=sm(d,el(p,(-.446,-.375,.262),(.060,.050,.034),-.6),.03);d=sm(d,fingers(p,np.array((-.444,-.405,.232)),u(1,0,0),u(0,-.42,-.9),u(0,.06,-1),.185,.0178),.005)
    return sm(d,np.minimum(cap(p,(-.400,-.345,.268),(-.372,-.405,.225),.020,.017),cap(p,(-.372,-.405,.225),(-.366,-.432,.165),.017,.011)),.014)
def lhand(p):
    d=sm(cap(p,(.215,-.205,.315),(.13,-.255,.292),.037,.036),el(p,(.065,-.280,.292),(.080,.066,.030),.36),.03);d=sm(d,fingers(p,np.array((-.005,-.284,.292)),u(0,.93,.36),u(-1,.0,.03),u(-1,.03,.24),.180,.0180),.005)
    return sm(d,np.minimum(cap(p,(.115,-.310,.300),(.055,-.358,.300),.022,.018),cap(p,(.055,-.358,.300),(-.005,-.362,.316),.018,.012)),.012)
def foot(p):                                                    # right sole turned up on the left thigh
    d=sm(el(p,(.235,-.300,.226),(.110,.058,.034),.34,0,.26),el(p,(.155,-.335,.206),(.052,.046,.040)),.03);a=u(.96,.27,.02);s=u(-.26,.90,.34);b=np.array((.322,-.276,.236))
    for i in range(5): c=b+s*(i-2)*.0235;d=sm(d,cap(p,c,c+a*(.058-.006*abs(i-1)),.0140,.0110),.004)
    return d
def head(p):
    q=p.copy();q[...,0]=np.abs(p[...,0]);d=sm(el(p,(0,.012,1.330),(.127,.140,.150)),el(p,(0,-.030,1.245),(.106,.100,.098)),.06)
    d=sm(d,el(q,(.060,-.078,1.250),(.042,.036,.040)),.04);d=sm(d,el(p,(0,-.108,1.180),(.034,.026,.022)),.03);d=cut(d,el(q,(.050,-.172,1.312),(.036,.040,.017)),.022)
    d=sm(d,el(q,(.049,-.106,1.311),(.036,.024,.0165)),.006);d=sm(d,cap(p,(0,-.112,1.345),(0,-.160,1.262),.0085,.0135),.020);d=sm(d,el(p,(0,-.158,1.257),(.0165,.015,.0125)),.008);d=sm(d,el(q,(.0190,-.143,1.254),(.0115,.0135,.0100)),.007)
    d=sm(d,el(p,(0,-.118,1.212),(.046,.016,.026)),.02);d=sm(d,el(q,(.013,-.1330,1.2205),(.0235,.0085,.0062),0,.16),.004);d=sm(d,el(p,(0,-.1315,1.2070),(.0245,.0095,.0075)),.004)
    d=cut(d,cap(q,(0,-.1435,1.2140),(.036,-.127,1.2185),.0018),.003)
    ear=sm(el(q,(.134,.018,1.300),(.013,.034,.050),-.10,0,.22),cap(q,(.134,.010,1.262),(.128,.006,1.128),.0125,.0170),.014);ear=cut(ear,el(q,(.149,.013,1.303),(.010,.020,.034)),.005);ear=cut(ear,cap(q,(.148,.008,1.235),(.146,.006,1.150),.0045),.004);d=sm(d,ear,.008)
    z=p[...,2];nk=cap(p,(0,.045,.97),(0,.022,1.20),.086,.076)-.0035*np.cos((z-1.085)*150)*np.exp(-((z-1.085)/.05)**2);return sm(d,nk,.030)
def hair(p):
    x,y,z=p[...,0],p[...,1],p[...,2];t=np.interp(y,[-.16,-.10,-.05,.0,.03,.06,.16],[1.412,1.404,1.392,1.372,1.352,1.225,1.200]);a=np.arctan2(x,-(y-.02));e=np.arcsin(np.clip((z-1.335)/.17,-1,1))
    c=.0045*np.abs(np.sin(a*15))*np.abs(np.sin(e*17))
    d=sm(el(p,(0,.020,1.338),(.1335,.149,.155)),el(p,(0,.030,1.495),(.072,.076,.062)),.030)-c;d=np.maximum(d,(t-z)*.8);q=p.copy();q[...,0]=np.abs(x);return np.maximum(d,-el(q,(.140,.014,1.285),(.022,.042,.075)))
def surf(f,x,z,y0=-.24):
    y=y0
    for _ in range(90):
        e=float(f(np.array([[x,y,z]]))[0])
        if e<.0004 or y>.10: break                              # the ray missed: stop at the middle plane
        y=min(.10,y+e*.7)
    return y
HS=1.28;hz=lambda z:(z-1.165)*HS+1.000;hs_=lambda v:np.stack([v[...,0]*HS*1.05,(v[...,1]-.02)*HS+.02,hz(v[...,2])],-1)      # the head is modelled small, then set lower and larger
# proportions: shorter trunk, broad level shoulders, slightly narrower lap; everything below the neck goes through this
wx=lambda z:1.03-.06*ss(.40,.90,z)
def tb(v): z=v[...,2];return np.stack([v[...,0]*wx(z),v[...,1],np.where(z>.33,.33+(z-.33)*.84,z)],-1)
def tbi(v): z=v[...,2];z=np.where(z>.33,.33+(z-.33)/.84,z);return np.stack([v[...,0]/wx(z),v[...,1],z],-1)
def _put(m,v,F,mat,k,smooth=0):
    me=bpy.data.meshes.new('t');me.from_pydata(v.tolist(),[],F.tolist());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    if smooth: d=o.modifiers.new('s','SMOOTH');d.iterations=smooth;d.factor=.5
    d=o.modifiers.new('d','DECIMATE');d.ratio=k;e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    X=np.array([a.co for a in e.vertices]);i0=len(m.v);m.v+=list(X)
    for p in e.polygons: i=list(p.vertices);m.f.append([a+i0 for a in i]);m.m.append(mat(X[i].mean(0)) if callable(mat) else mat);m.uv+=[(X[a,0],X[a,2]) for a in i]
def sculpt(q):
    """q: share of triangles kept"""
    if q in _C: return _C[q]
    m=Mesh();S,B='bskin','brobe';g=lambda f,lo,hi,h,mat,k,s=0,T=tb:(lambda r:_put(m,T(r[0]),r[1],mat,k*q,s))(nets(f,lo,hi,h))
    g(full,(-.72,-.50,-.03),(.72,.36,1.11),.0085,cloth,.45,3)
    kh=max(1.,min(.92/q,1.7 if q>.1 else 2.4))/1.;g(rhand,(-.54,-.52,.0),(-.34,-.14,.42),.0048,S,.50*kh);g(lhand,(-.26,-.42,.20),(.28,-.16,.42),.0048,S,.50*kh);g(foot,(.06,-.42,.13),(.44,-.18,.32),.0048,S,.46*kh)
    g(head,(-.175,-.20,.99),(.175,.18,1.50),.0046,S,.5,1,hs_);g(hair,(-.165,-.17,1.18),(.165,.20,1.58),.0052,'bhair',.42,0,hs_)
    def sash(p):                                                 # pleated end of the robe lying over the left shoulder, front and back
        x,y,z=p[...,0],p[...,1],p[...,2];w=x-np.interp(z,[.44,.75,1.05],[.085,.145,.185]);return np.maximum.reduce([np.abs(body(p)-.012)-.016-.0040*np.sin(w*150),np.abs(w)-.062,.47-z+.02*np.sin(w*50)])*.8
    g(sash,(-.02,-.25,.42),(.29,.30,1.14),.0085,B,.40,1)
    E=[]
    for x in np.linspace(-.262,.105,16): z=.74+(x+.285)*.36/.34;E.append(V(x,surf(body,x,z,-.4)-.002,z))
    E=[V(*tb(np.array(e))) for e in E if e[1]<.06]
    m.tube(E,.0125,B,10)
    def fan(p): x,y=p[...,0],p[...,1]+.36;r=np.hypot(x,y*1.35);a=np.arctan2(x,-y);return np.maximum.reduce([np.abs(p[...,2]-.030)-.016-.006*np.sin(a*24),r-.205-.012*np.cos(a*24),y-.02])*.7
    g(fan,(-.24,-.56,-.01),(.24,-.30,.07),.0075,B,.45)
    # painted details follow the sculpted surface
    line=lambda P,r,mt,o=.0012:m.tube([hs_(V(x,surf(head,x,z)-o,z)) for x,z in P],[a*HS for a in r],mt,8)
    for s in(-1,1):
        line([(s*(.014+.078*t),1.334+.026*math.sin(math.pi*min(1,t*.92+.10))) for t in np.linspace(0,1,9)],[.0012,.0024,.003,.0032,.0031,.0028,.0024,.0018,.0008],'bhair')
        line([(s*(.019+.060*t),1.3030-.0055*math.sin(math.pi*t)+.003*t) for t in np.linspace(0,1,9)],[.0008,.0019,.0024,.0026,.0026,.0024,.0021,.0016,.0007],'bhair')
    line([(-.034+.068*t,1.2205+.0014*math.cos((t-.5)*4*math.pi)-.002*math.sin(math.pi*t)) for t in np.linspace(0,1,9)],[.001,.0028,.0036,.0040,.0036,.0040,.0036,.0028,.001],'blip',-.0008);line([(-.026+.052*t,1.2085-.0035*math.sin(math.pi*t)) for t in np.linspace(0,1,7)],[.001,.0035,.0050,.0056,.0050,.0035,.001],'blip',-.0012)
    # band under the curls, flowers over the ears, bud on the crown
    R=[];
    for a in np.linspace(-2.05,2.05,33): x,y=math.sin(a),-math.cos(a);z=float(np.interp(-y,[-.5,0,.4,1],[1.300,1.356,1.384,1.408]));rr=1/math.sqrt(((x/.1365))**2+(y/.151)**2)*math.sqrt(max(.05,1-((z-1.338)/.158)**2));R.append(V(x*rr,.02+y*rr,z))
    m.tube([hs_(v) for v in R],.0085,'gold',10);m.lathe([(a*HS,hz(b)) for a,b in [(.052,1.543),(.056,1.553),(.034,1.566),(.030,1.590),(.036,1.612),(.026,1.650),(.010,1.690),(.002,1.725)]],24,'gold')
    _C[q]=m;return m
def buddha(k=1.,q=None):
    q=q or (.28 if k<1.2 else .50);o=Mesh();o.push(scale(k))
    P=[(.82,0),(.82,.045),(.77,.060),(.75,.085),(.70,.095),(.62,.13),(.585,.20),(.585,.27),(.63,.345),(.70,.375),(.73,.395),(.73,.425),(.70,.45)]
    for _ in range(2): P=[P[0]]+[tuple(a[i]*w+b[i]*(1-w) for i in(0,1)) for a,b in zip(P,P[1:]) for w in(.75,.25)]+[P[-1]]      # rounded mouldings
    o.lathe(P+[(0,.45)],80 if q>.5 else 56 if q>.05 else 28,'brobe')
    T=(0,.3,.62,.85,1);fb=np.polyfit(T,(.010,.052,.088,.118,.140),4);fw=np.polyfit(T,(.62,.96,.88,.46,.04),4);nt,ne=(10,7) if q>.05 else (4,3)
    for dn,z,r in((True,.215,.600),(False,.225,.600)):
        n=20
        for j in range(2):                                         # two overlapping rows of pointed petals
            for i in range(n):
                a=(i+.5*j)*2*math.pi/n;c,sn=math.cos(a),math.sin(a);P=[]
                for t in np.linspace(0,1,nt):
                    b=np.polyval(fb,t);w=max(.03,np.polyval(fw,t))
                    rr=r+b-(.018 if j else 0);g=(-1 if dn else 1)*(.135 if not j else .150)*t;P.append([V(rr*c-e*w*.098*sn,rr*sn+e*w*.098*c,z+g)+V(c,sn,0)*(.020*(1-e*e)) for e in np.linspace(-1,1,ne)])
                o.grid(P,[[(e*.05,t*.1) for e in range(ne)] for t in range(nt)],'brobe',dn)
    with o.push(trans(0,.06,.45)): o.add(sculpt(q))
    # gilded aureole standing behind the head
    zc=1.21+.45;yb=.36
    for r0,r1,mt,y in((.30,.345,'gold',yb-.02),(.345,.47,'carved',yb),(.47,.50,'gold',yb-.02)):
        n=96 if q>.05 else 32;P=[[V(r*math.sin(i*2*math.pi/n),y,zc+r*math.cos(i*2*math.pi/n)) for i in range(n+1)] for r in(r0,r1)];U=[[(i/n*10,v) for i in range(n+1)] for v in(0,1)];o.grid(P,U,mt);o.grid(P,U,mt,True)
    for i in range(32):
        a=i*2*math.pi/32;L=.13 if i%2 else .20;c,sn=math.sin(a),math.cos(a);A=V(.49*c-.035*sn,yb,zc+.49*sn+.035*c);B=V(.49*c+.035*sn,yb,zc+.49*sn-.035*c);T=V((.49+L)*c,yb-.01,zc+(.49+L)*sn);M=V(.53*c,yb-.03,zc+.53*sn)
        for f in((A,M,T),(M,B,T)): o.face(list(f),'gold');o.face(list(f)[::-1],'gold')
    o.box(-.035,yb,.45,.035,yb+.04,zc-.30,'gold')
    return o
